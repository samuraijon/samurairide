#!/usr/bin/env python3
"""Aggregate the Bike Book model files into two small, chart-ready tables.

Bike Book (bikeindex/bikebook, CC BY-SA 4.0) publishes one JSON file per model
under vehicle_models/<make>/<year>/<model>.json. The checkout is not committed:
this recipe reads a local copy and writes only counts and medians, so the two
tables stay small enough to build a page from.

What it does not do:
  - no bike mass: the schema carries weight limits and occasional frame weight,
    not a complete build mass, so no price-vs-mass claim is made;
  - no currency conversion: prices are not used in these two tables;
  - a size with neither stack nor reach is dropped, and the count is reported.

Outputs:
  data/derived/bike-fit.csv    2D bins of stack against reach, by category
  data/derived/bike-tyres.csv  median widest factory tyre, by model year
  data/derived/bike-prices.csv median original MSRP in USD, by category and year
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
RAW = Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else "/tmp/bikebook-src/bikebook-main/vehicle_models"
)

# Bike Book's activity names, grouped so a chart can say what it compares.
CATEGORY = {
    "road-biking": "road",
    "road-endurance-sportive": "road",
    "road-aero": "road",
    "road-climbing": "road",
    "road-all-road": "road",
    "road-triathlon": "road",
    "road-time-trial": "road",
    "atb-gravel": "gravel",
    "atb-cyclocross": "gravel",
    "road-bike-touring": "gravel",
    "road-randonneuring": "gravel",
    "atb-bike-touring": "gravel",
    "atb": "gravel",
    "mtb": "mountain",
    "mtb-cross-country": "mountain",
    "mtb-trail-all-mountain": "mountain",
    "mtb-enduro": "mountain",
    "mtb-downhill": "mountain",
    "mtb-freeride": "mountain",
    "mtb-bikepacking": "mountain",
    "commuting": "city",
    "cargo": "city",
    "bmx": "bmx",
    "bmx-race": "bmx",
    "bmx-freestyle": "bmx",
    "bmx-cruiser": "bmx",
    "dj": "bmx",
    "dirt-travel": "bmx",
    "track-racing": "track",
}
FIT_CATEGORIES = ("road", "gravel")
REACH_BIN = 20
STACK_BIN = 20
REACH_RANGE = range(340, 481, REACH_BIN)
STACK_RANGE = range(480, 721, STACK_BIN)

LICENCE = "CC BY-SA 4.0 (Bike Book)"


def good(value) -> bool:
    return isinstance(value, (int, float)) and value > 0


def main() -> None:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    bins: Counter[tuple[str, int, int]] = Counter()
    bin_models: dict[tuple[str, int, int], set[str]] = defaultdict(set)
    tyres: dict[tuple[int, str], list[float]] = defaultdict(list)
    prices: dict[tuple[int, str], list[float]] = defaultdict(list)
    sizes = Counter()
    dropped = 0
    models = 0
    with_tyre = 0

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if (bike.get("propulsion") or []) != ["foot-pedal"]:
            continue  # e-bikes are a separate machine question
        activity = bike.get("primary_activity") or ""
        category = CATEGORY.get(activity)
        if not category:
            continue
        models += 1
        bike_id = bike.get("id") or path.stem
        years = bike.get("years") or {}
        year_list = sorted(int(y) for y in years if str(y).isdigit()) if isinstance(years, dict) else []
        year = bike.get("final_year") or (year_list[-1] if year_list else bike.get("first_year"))
        if not year:
            continue
        year = int(year)

        if isinstance(years, dict):
            for y, payload in years.items():
                if not isinstance(payload, dict) or not str(y).isdigit():
                    continue
                value = payload.get("original_msrp")
                currency = (payload.get("original_msrp_currency") or "").strip()
                # USD only: mixing currencies would put a yen figure on a dollar axis.
                # Bike Book stores the amount in cents, so 280000 is $2,800.
                if currency == "USD" and good(value) and 2010 <= int(y) <= 2026:
                    prices[(int(y), category)].append(float(value) / 100)

        widths = [w.get("tire_width") for w in (bike.get("wheels") or []) if isinstance(w, dict)]
        widths = [float(w) for w in widths if good(w)]
        if widths and 1990 <= year <= 2026:
            tyres[(year, category)].append(max(widths))
            with_tyre += 1

        for size in bike.get("sizes") or []:
            if not isinstance(size, dict):
                continue
            geo = size.get("geometry") or {}
            stack, reach = geo.get("stack"), geo.get("reach")
            if not good(stack) or not good(reach):
                dropped += 1
                continue
            if category not in FIT_CATEGORIES:
                continue
            stack_bin = int(stack // STACK_BIN) * STACK_BIN
            reach_bin = int(reach // REACH_BIN) * REACH_BIN
            if stack_bin not in STACK_RANGE or reach_bin not in REACH_RANGE:
                continue
            key = (category, reach_bin, stack_bin)
            bins[key] += 1
            bin_models[key].add(bike_id)
            sizes[category] += 1

    DERIVED.mkdir(parents=True, exist_ok=True)
    fit_rows = [
        {
            "category": key[0],
            "reach_bin_mm": key[1],
            "stack_bin_mm": key[2],
            "size_rows": bins[key],
            "models": len(bin_models[key]),
            "licence": LICENCE,
        }
        for key in sorted(bins)
    ]
    with (DERIVED / "bike-fit.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(fit_rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(fit_rows)

    tyre_rows = []
    for (year, category), values in sorted(tyres.items()):
        if len(values) < 5:
            continue
        values.sort()
        tyre_rows.append(
            {
                "year": year,
                "category": category,
                "models": len(values),
                "median_tyre_mm": round(statistics.median(values), 1),
                "p25_tyre_mm": round(values[len(values) // 4], 1),
                "p75_tyre_mm": round(values[(3 * len(values)) // 4], 1),
                "licence": LICENCE,
            }
        )
    with (DERIVED / "bike-tyres.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(tyre_rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(tyre_rows)

    price_rows = []
    for (year, category), values in sorted(prices.items()):
        if len(values) < 10:
            continue
        values.sort()
        price_rows.append(
            {
                "year": year,
                "category": category,
                "models": len(values),
                "median_usd": round(statistics.median(values)),
                "p25_usd": round(values[len(values) // 4]),
                "p75_usd": round(values[(3 * len(values)) // 4]),
                "licence": LICENCE,
            }
        )
    with (DERIVED / "bike-prices.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(price_rows[0]), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(price_rows)

    print(f"models read: {models:,}")
    print(f"bike-fit.csv: {len(fit_rows):,} bins; size rows {sum(sizes.values()):,} {dict(sizes)}")
    print(f"bike-tyres.csv: {len(tyre_rows):,} rows; models with a tyre width {with_tyre:,}")
    print(f"bike-prices.csv: {len(price_rows):,} year-category rows")
    print(f"sizes dropped for missing stack or reach: {dropped:,}")


if __name__ == "__main__":
    main()
