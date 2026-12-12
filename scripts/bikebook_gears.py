#!/usr/bin/env python3
"""bikebook_gears.py - DT-101: rear cog count by bike category.

Source: Bike Book (bikeindex/bikebook, CC BY-SA 4.0), SRC-023. One JSON file per
model under vehicle_models/<make>/<year>/<model>.json.

Rules:
  * type=bike, propulsion exactly ['foot-pedal'], model_configuration='complete';
  * a rear cog count is the integer in a drivetrain item like '11-rear';
  * one count per model, using the last rear count in the drivetrain list;
  * a model is counted if any model year is 2012-2026;
  * a category is published only with at least 30 models.

Writes data/derived/bike-gears.csv and .meta.json.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re
import statistics
import sys
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "bike-gears.csv"
META = ROOT / "data" / "derived" / "bike-gears.meta.json"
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
MIN_MODELS = 30


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    values: dict[str, list[int]] = defaultdict(list)
    seen: set[str] = set()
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
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        if not any(str(y).isdigit() and 2012 <= int(y) <= 2026 for y in years):
            continue
        bike_id = str(bike.get("id") or path.stem)
        if bike_id in seen:
            continue
        rear = None
        for part in bike.get("drivetrain") or []:
            if isinstance(part, str):
                match = re.match(r"^(\d+)-rear$", part)
                if match:
                    rear = int(match.group(1))
        if rear is None or not (1 <= rear <= 14):
            continue
        seen.add(bike_id)
        values[category].append(rear)

    rows = []
    for category in ORDER:
        vals = sorted(values.get(category, []))
        if len(vals) < MIN_MODELS:
            continue
        q1, q2, q3 = statistics.quantiles(vals, n=4, method="inclusive")
        rows.append(
            {
                "category": category,
                "models": len(vals),
                "median_cogs": f"{q2:.1f}",
                "p25_cogs": f"{q1:.1f}",
                "p75_cogs": f"{q3:.1f}",
                "min_cogs": vals[0],
                "max_cogs": vals[-1],
                "licence": "CC BY-SA 4.0 (Bike Book)",
            }
        )
    if not rows:
        raise SystemExit("no category has 30 models with a rear cog count")

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-101",
        "path": "data/derived/bike-gears.csv",
        "recipe": "scripts/bikebook_gears.py",
        "inputs": [{"id": "SRC-023", "path": "data/raw/bikebook/vehicle_models"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"categories": len(rows), "models": sum(r["models"] for r in rows)},
        "licence": "CC BY-SA 4.0",
        "rules": [
            "one rear cog count per complete pedal bike model",
            "counted if any model year is 2012-2026",
            "a category needs at least 30 models",
            "cog count is the integer in a drivetrain item like '11-rear'",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} categories; sha256 {digest}")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
