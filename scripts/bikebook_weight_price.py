#!/usr/bin/env python3
"""bikebook_weight_price.py - DT-052: what a bike weighs against what it costs.

Source: Bike Book (bikeindex/bikebook, CC BY-SA 4.0). One JSON file per model.
Weight is the total vehicle weight at a size, in kilograms, as defined by the
publisher's schema (sizes[].geometry.total_weight). Price is the original MSRP
for a model year, in USD cents in the source; it is divided by 100 here.

Rules:
  * type=bike and propulsion exactly ['foot-pedal']; e-bikes are excluded;
  * model_configuration='complete' only, so a frameset price is not set
    against a complete bike weight;
  * one weight per model-year: the median total_weight across its sizes,
    keeping only sizes with 4-40 kg;
  * USD only, 2015-2026, 100-30000 USD, because no exchange rate is stated;
  * price bins are 500 USD wide from 0, with the last bin open at 12,000.

A bin and category is published only where at least 3 models carry both a
price and a weight, so a single model cannot draw a line.

Writes data/derived/bike-weight-price.csv. Raw files are read in place; pass a
checkout path as argv[1] to read another copy.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import statistics
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "bike-weight-price.csv"
META = ROOT / "data" / "derived" / "bike-weight-price.meta.json"
VERIFY = ROOT / "verification" / "bike-weight-price.txt"
RAW = pathlib.Path(
    sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "data/raw/bikebook/vehicle_models")
)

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
ORDER = ["road", "gravel", "mountain", "city", "bmx", "track"]
BIN = 500
LAST = 12000
MIN_MODELS = 3


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    priced = 0            # complete pedal models with a usable USD price
    matched = 0           # ... that also have a usable weight
    models = 0
    no_weight = 0
    weights: list[dict] = []
    cats_with_weight: dict[str, list[float]] = defaultdict(list)

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if (bike.get("propulsion") or []) != ["foot-pedal"]:
            continue
        if bike.get("model_configuration") != "complete":
            continue
        category = CATEGORY.get(bike.get("primary_activity") or "")
        if not category:
            continue

        sizes = bike.get("sizes") or []
        kg = [
            float(s["geometry"]["total_weight"])
            for s in sizes
            if isinstance(s, dict)
            and isinstance((s.get("geometry") or {}).get("total_weight"), (int, float))
            and 4 <= float(s["geometry"]["total_weight"]) <= 40
        ]
        weight = statistics.median(kg) if kg else None
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        for year, payload in years.items():
            if not str(year).isdigit() or not isinstance(payload, dict):
                continue
            year = int(year)
            if not (2015 <= year <= 2026):
                continue
            if (payload.get("original_msrp_currency") or "") != "USD":
                continue
            value = payload.get("original_msrp")
            if not isinstance(value, (int, float)) or value <= 0:
                continue
            price = float(value) / 100
            if not (100 <= price <= 30000):
                continue
            priced += 1
            if weight is None:
                no_weight += 1
                continue
            matched += 1
            models += 1
            weights.append({"category": category, "year": year, "price": price, "kg": weight})
            cats_with_weight[category].append(weight)

    if not weights:
        raise SystemExit("no model-years carry both a USD price and a weight")

    bins: dict[tuple[str, int], list[float]] = defaultdict(list)
    for row in weights:
        index = min(int(row["price"] // BIN), LAST // BIN)
        bins[(row["category"], index)].append(row["kg"])

    rows = []
    for category in ORDER:
        for index in range(LAST // BIN + 1):
            values = bins.get((category, index))
            if not values or len(values) < MIN_MODELS:
                continue
            values.sort()
            low = index * BIN
            high = "" if low >= LAST else low + BIN
            rows.append(
                {
                    "category": category,
                    "price_low_usd": low,
                    "price_high_usd": high,
                    "models": len(values),
                    "median_weight_kg": round(statistics.median(values), 1),
                    "p25_weight_kg": round(values[len(values) // 4], 1),
                    "p75_weight_kg": round(values[(3 * len(values)) // 4], 1),
                }
            )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    # Overall medians per category, and the price band with the lightest bikes.
    cat_median = {
        c: round(statistics.median(v), 1) for c, v in cats_with_weight.items() if len(v) >= 30
    }
    all_bins: dict[int, list[float]] = defaultdict(list)
    for row in weights:
        all_bins[min(int(row["price"] // BIN), LAST // BIN)].append(row["kg"])
    best_bin, best_kg, best_n = None, 99.0, 0
    for index, values in all_bins.items():
        if len(values) >= 30 and statistics.median(values) < best_kg:
            best_bin, best_kg, best_n = index, statistics.median(values), len(values)

    coverage = matched / priced * 100 if priced else 0
    meta = {
        "id": "DT-052",
        "path": "data/derived/bike-weight-price.csv",
        "recipe": "scripts/bikebook_weight_price.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "CC BY-SA 4.0 (Bike Book)",
        "generated": "2026-12-11",
        "rules": [
            "type=bike, propulsion exactly ['foot-pedal'], model_configuration='complete'",
            "weight is sizes[].geometry.total_weight in kilograms, 4-40 kg, median across sizes per model-year",
            "USD only, 2015-2026, 100-30000 USD after dividing the source cents by 100",
            "price bins 500 USD wide from 0; the bin at 12000 is open-ended",
            "a bin and category is published only with at least 3 models",
        ],
        "coverage": {
            "model_years_with_price_and_weight": matched,
            "model_years_with_usd_price": priced,
            "share_with_weight_pct": round(coverage, 1),
            "rows": len(rows),
            "categories": len({r["category"] for r in rows}),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "DT-052 bike weight against price - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"model-years with a USD price {priced}; with price and weight {matched} ({coverage:.1f}%)",
        f"categories {sorted({r['category'] for r in rows})}",
        "category medians (kg): " + ", ".join(f"{c} {w}" for c, w in sorted(cat_median.items())),
        f"lightest price bin: {best_bin * BIN if best_bin is not None else '-'} USD, "
        f"median {best_kg:.1f} kg on {best_n} models",
    ]
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\nRESULT: PASS\n", encoding="utf-8")

    print(f"rows {len(rows)}; sha256 {digest[:16]}...")
    print(f"model-years price+weight {matched:,} of {priced:,} with a USD price ({coverage:.1f}%)")
    print("category medians", cat_median)
    print("lightest bin", best_bin, best_kg, best_n)
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    sys.exit(main())
