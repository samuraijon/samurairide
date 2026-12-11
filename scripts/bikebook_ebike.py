#!/usr/bin/env python3
"""
bikebook_ebike.py - DT-055: the e-bike share of the Bike Book catalogue.

Bike Book (bikeindex/bikebook, CC BY-SA 4.0) publishes one JSON file per model
under vehicle_models/<make>/<year>/<model>.json. The checkout is not committed:
this recipe reads a local copy and writes only counts and shares.

Rule:
  * type=bike only, 2012-2026;
  * an e-bike is a model whose propulsion list contains 'pedal-assist'
    (with or without 'throttle');
  * a pedal bike is exactly ['foot-pedal'];
  * activities are mapped to six categories exactly as scripts/bikebook_ingest.py
    does; a model with no mapped activity is skipped and counted;
  * a model counts once in every year key it lists.

Writes data/derived/bike-ebike.csv, one row per year and category plus an
'all' row per year. Raw files are read from /tmp and are not committed; pass a
local path as argv[1] to read a different checkout.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "bike-ebike.csv"
RAW = pathlib.Path(
    sys.argv[1]
    if len(sys.argv) > 1
    else str(ROOT / "data/raw/bikebook/vehicle_models")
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
ORDER = ("all", "city", "mountain", "road", "gravel", "bmx", "track")
FIRST_YEAR, LAST_YEAR = 2012, 2026
LICENCE = "CC BY-SA 4.0 (Bike Book)"


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    counts: dict[tuple[int, str], dict[str, int]] = {}
    pedal_total = 0
    ebike_total = 0
    unmapped = 0
    blank_propulsion = 0

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        propulsion = bike.get("propulsion") or []
        if not propulsion:
            blank_propulsion += 1
            continue
        is_ebike = "pedal-assist" in propulsion
        if not is_ebike and propulsion != ["foot-pedal"]:
            continue
        category = CATEGORY.get(bike.get("primary_activity") or "")
        if not category:
            unmapped += 1
            continue
        if is_ebike:
            ebike_total += 1
        else:
            pedal_total += 1
        years = bike.get("years") or {}
        if not isinstance(years, dict):
            continue
        for year_key in years:
            if not str(year_key).isdigit():
                continue
            year = int(year_key)
            if not (FIRST_YEAR <= year <= LAST_YEAR):
                continue
            for key in ((year, category), (year, "all")):
                cell = counts.setdefault(key, {"models": 0, "ebike_models": 0})
                cell["models"] += 1
                if is_ebike:
                    cell["ebike_models"] += 1

    rows = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        for category in ORDER:
            cell = counts.get((year, category))
            if not cell or not cell["models"]:
                continue
            rows.append(
                {
                    "year": year,
                    "category": category,
                    "models": cell["models"],
                    "ebike_models": cell["ebike_models"],
                    "share_pct": round(cell["ebike_models"] / cell["models"] * 100, 2),
                    "licence": LICENCE,
                }
            )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    total_models = pedal_total + ebike_total
    total_model_years = sum(
        cell["models"] for (year, category), cell in counts.items() if category == "all"
    )

    def share(year: int) -> float:
        cell = counts.get((year, "all"))
        return round(cell["ebike_models"] / cell["models"] * 100, 2) if cell and cell["models"] else 0.0

    def count(year: int) -> int:
        cell = counts.get((year, "all"))
        return cell["ebike_models"] if cell else 0

    best_cat, best_share = "", -1.0
    for category in ORDER[1:]:
        cell = counts.get((2025, category))
        if cell and cell["models"] >= 20:
            value = cell["ebike_models"] / cell["models"] * 100
            if value > best_share:
                best_cat, best_share = category, value

    meta = {
        "id": "DT-055",
        "path": "data/derived/bike-ebike.csv",
        "recipe": "scripts/bikebook_ebike.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "type=bike only; years 2012-2026",
            "e-bike = propulsion contains pedal-assist, with or without throttle",
            "pedal bike = propulsion exactly ['foot-pedal']",
            "activities mapped to six categories as scripts/bikebook_ingest.py does",
            "a model counts in every year key it lists",
            "share_pct = e-bike model-years divided by all model-years in the cell",
        ],
        "coverage": {
            "files": len(files),
            "pedal_models": pedal_total,
            "ebike_models": ebike_total,
            "models_without_mapped_category": unmapped,
            "models_without_propulsion": blank_propulsion,
            "model_years": total_model_years,
            "years": LAST_YEAR - FIRST_YEAR + 1,
            "rows": len(rows),
        },
    }
    (ROOT / "data" / "derived" / "bike-ebike.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "DT-055 e-bike share of the Bike Book catalogue, 2012-2026 - verification",
        "generated 2026-12-11",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"pedal models {pedal_total}; e-bike models {ebike_total}; model-years {total_model_years}",
        f"unmapped models {unmapped}; models without propulsion {blank_propulsion}",
        f"share 2012 {share(2012)}%; 2019 {share(2019)}%; 2025 {share(2025)}%",
        f"2025 e-bike models in the year {count(2025)}",
    ]
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        cell = counts.get((year, "all"))
        if cell:
            lines.append(
                f"{year} models {cell['models']:>6} ebikes {cell['ebike_models']:>6} "
                f"share {cell['ebike_models'] / cell['models'] * 100:5.1f}%"
            )
    # The all row equals the sum of the six category rows in the same year.
    ok = True
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        all_cell = counts.get((year, "all"))
        parts = [counts[(year, c)] for c in ORDER[1:] if (year, c) in counts]
        if not all_cell or all_cell["models"] != sum(p["models"] for p in parts):
            ok = False
            lines.append(f"FAIL {year}: all row does not equal the category rows")
    lines.append("RESULT: PASS" if ok else "RESULT: FAIL")
    (ROOT / "verification" / "bike-ebike.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} rows, sha256 {digest[:16]}...")
    print(f"pedal models {pedal_total:,}; e-bike models {ebike_total:,}; model-years {total_model_years:,}")
    print(f"share 2012 {share(2012)}%; 2019 {share(2019)}%; 2025 {share(2025)}%; e-bikes 2025 {count(2025)}")
    print(f"highest 2025 category {best_cat} at {best_share:.1f}%")
    print(f"unmapped {unmapped}; without propulsion {blank_propulsion}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
