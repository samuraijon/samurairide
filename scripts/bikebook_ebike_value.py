#!/usr/bin/env python3
"""bikebook_ebike_value.py - DT-102: price per kilogram, e-bike against pedal bike.

Source: Bike Book (bikeindex/bikebook, CC BY-SA 4.0), SRC-023. One JSON file per
model under vehicle_models/<make>/<year>/<model>.json.

Rules:
  * type=bike, model_configuration='complete';
  * pedal bike is propulsion exactly ['foot-pedal'];
  * e-bike is any propulsion list containing 'pedal-assist';
  * weight is the median total_weight across sizes, 4-40 kg;
  * USD only, 2015-2026, 100-30000 USD;
  * one price per kilogram per model-year;
  * a group is published only with at least 30 model-years.

Writes data/derived/bike-ebike-value.csv and .meta.json.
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
OUT = ROOT / "data" / "derived" / "bike-ebike-value.csv"
META = ROOT / "data" / "derived" / "bike-ebike-value.meta.json"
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
ORDER = ["all", "city", "mountain", "road", "gravel", "bmx", "track"]
MIN_MODELS = 30


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    groups: dict[tuple[str, str], list[float]] = defaultdict(list)
    prices: dict[tuple[str, str], list[float]] = defaultdict(list)
    weights: dict[tuple[str, str], list[float]] = defaultdict(list)

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if bike.get("model_configuration") != "complete":
            continue
        propulsion = bike.get("propulsion") or []
        if propulsion == ["foot-pedal"]:
            kind = "pedal"
        elif "pedal-assist" in propulsion:
            kind = "e-bike"
        else:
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
        if not kg:
            continue
        weight = statistics.median(kg)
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
            for key in ((category, kind), ("all", kind)):
                groups[key].append(price / weight)
                prices[key].append(price)
                weights[key].append(weight)

    rows = []
    for category in ORDER:
        for kind in ("pedal", "e-bike"):
            vals = sorted(groups.get((category, kind), []))
            if len(vals) < MIN_MODELS:
                continue
            q1, q2, q3 = statistics.quantiles(vals, n=4, method="inclusive")
            rows.append(
                {
                    "category": category,
                    "kind": kind,
                    "model_years": len(vals),
                    "median_usd_per_kg": f"{q2:.2f}",
                    "p25_usd_per_kg": f"{q1:.2f}",
                    "p75_usd_per_kg": f"{q3:.2f}",
                    "median_price_usd": f"{statistics.median(prices[(category, kind)]):.0f}",
                    "median_kg": f"{statistics.median(weights[(category, kind)]):.2f}",
                    "licence": "CC BY-SA 4.0 (Bike Book)",
                }
            )
    if not rows:
        raise SystemExit("no group has 30 model-years with price and weight")

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-102",
        "path": "data/derived/bike-ebike-value.csv",
        "recipe": "scripts/bikebook_ebike_value.py",
        "inputs": [{"id": "SRC-023", "path": "data/raw/bikebook/vehicle_models"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"groups": len(rows), "model_years": sum(r["model_years"] for r in rows)},
        "licence": "CC BY-SA 4.0",
        "rules": [
            "one price per kilogram per model-year",
            "pedal is exactly ['foot-pedal']; e-bike contains 'pedal-assist'",
            "weight is the median total_weight across sizes, 4-40 kg",
            "USD only, 2015-2026, 100-30000 USD",
            "a group needs at least 30 model-years",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} groups; sha256 {digest}")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
