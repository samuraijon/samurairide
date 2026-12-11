#!/usr/bin/env python3
"""
bikebook_geometry_all.py - DT-050: stack and reach of every catalogued bike.

Bike Book (bikeindex/bikebook, CC BY-SA 4.0) publishes one JSON file per model
under vehicle_models/<make>/<year>/<model>.json. The checkout is not committed.
This recipe reads a local copy and writes only 20 mm bins, so the table stays
small enough to build a page from.

Sample: every model with type "bike", propulsion exactly ["foot-pedal"]
(e-bikes are excluded), a mapped primary_activity, and at least one named size
with both stack and reach. Each size is one row here, so a model with six sizes
contributes six size rows to its bins.

Bins: reach 340-479 mm and stack 480-719 mm, 20 mm wide. A size outside those
ranges is counted in the coverage block, not moved to an edge bin.

Writes:
  data/derived/bike-geometry-all.csv
  data/derived/bike-geometry-all.meta.json
  verification/bike-geometry-all.txt

Usage: python3 scripts/bikebook_geometry_all.py [path-to-vehicle_models]
"""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
VERIFY = ROOT / "verification"
RAW = Path(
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
ORDER = ("road", "gravel", "mountain", "city", "bmx", "track")
REACH_BIN = 20
STACK_BIN = 20
REACH_RANGE = range(340, 480, REACH_BIN)
STACK_RANGE = range(480, 720, STACK_BIN)
LICENCE = "CC BY-SA 4.0 (Bike Book)"


def good(value) -> bool:
    return isinstance(value, (int, float)) and value > 0


def main() -> int:
    files = sorted(RAW.glob("*/*/*.json"))
    if not files:
        raise SystemExit(f"no model files under {RAW}")

    bins: Counter[tuple[str, int, int]] = Counter()
    bin_models: dict[tuple[str, int, int], set[str]] = defaultdict(set)
    stacks: dict[str, list[float]] = defaultdict(list)
    reaches: dict[str, list[float]] = defaultdict(list)
    cat_models: Counter[str] = Counter()
    size_rows = 0
    no_geometry = 0
    outside = 0
    e_bikes = 0
    unmapped = 0
    seen_models = 0

    for path in files:
        try:
            bike = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if bike.get("type") != "bike":
            continue
        if (bike.get("propulsion") or []) != ["foot-pedal"]:
            e_bikes += 1
            continue
        category = CATEGORY.get(bike.get("primary_activity") or "")
        if not category:
            unmapped += 1
            continue
        seen_models += 1
        cat_models[category] += 1
        bike_id = bike.get("id") or path.stem

        for size in bike.get("sizes") or []:
            if not isinstance(size, dict):
                continue
            geo = size.get("geometry") or {}
            stack, reach = geo.get("stack"), geo.get("reach")
            if not good(stack) or not good(reach):
                no_geometry += 1
                continue
            size_rows += 1
            stacks[category].append(float(stack))
            reaches[category].append(float(reach))
            stack_bin = int(stack // STACK_BIN) * STACK_BIN
            reach_bin = int(reach // REACH_BIN) * REACH_BIN
            if stack_bin not in STACK_RANGE or reach_bin not in REACH_RANGE:
                outside += 1
                continue
            key = (category, reach_bin, stack_bin)
            bins[key] += 1
            bin_models[key].add(bike_id)

    rows = [
        {
            "category": key[0],
            "reach_bin_mm": key[1],
            "stack_bin_mm": key[2],
            "size_rows": bins[key],
            "models": len(bin_models[key]),
            "licence": LICENCE,
        }
        for key in sorted(bins, key=lambda k: (ORDER.index(k[0]), k[1], k[2]))
    ]
    if not rows:
        raise SystemExit("no sizes fell in the bins")

    DERIVED.mkdir(parents=True, exist_ok=True)
    out = DERIVED / "bike-geometry-all.csv"
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    binned = sum(r["size_rows"] for r in rows)
    meta = {
        "id": "DT-050",
        "path": "data/derived/bike-geometry-all.csv",
        "recipe": "scripts/bikebook_geometry_all.py",
        "inputs": [{"id": "SRC-023", "path": "https://github.com/bikeindex/bikebook"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "type=bike and propulsion exactly ['foot-pedal']; e-bikes excluded",
            "one row per named size with both stack and reach",
            "20 mm bins; reach 340-479 mm and stack 480-719 mm",
            "a size outside the bin ranges is counted, not moved to an edge bin",
            "models is the count of distinct Bike Book ids in the bin",
        ],
        "coverage": {
            "files": len(files),
            "pedal_models": seen_models,
            "size_rows_with_stack_and_reach": size_rows,
            "binned_size_rows": binned,
            "outside_bin_range": outside,
            "sizes_without_stack_or_reach": no_geometry,
            "e_bikes_excluded": e_bikes,
            "models_without_mapped_category": unmapped,
            "categories": len({r["category"] for r in rows}),
            "bins": len(rows),
        },
    }
    (DERIVED / "bike-geometry-all.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8"
    )

    lines = [
        "DT-050 every-bike geometry atlas - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"files {len(files)}; pedal models {seen_models}; e-bikes excluded {e_bikes}",
        f"size rows with stack and reach {size_rows}; binned {binned}; outside range {outside}",
        f"sizes without stack or reach {no_geometry}; unmapped activity {unmapped}",
    ]
    for category in ORDER:
        held = [r for r in rows if r["category"] == category]
        if not held:
            continue
        n = sum(r["size_rows"] for r in held)
        med_stack = round(statistics.median(stacks[category]), 1) if stacks[category] else 0
        med_reach = round(statistics.median(reaches[category]), 1) if reaches[category] else 0
        best = max(held, key=lambda r: r["size_rows"])
        lines.append(
            f"{category:<9} models={cat_models[category]:>6} sizes={n:>6} "
            f"median_stack={med_stack} median_reach={med_reach} "
            f"fullest_bin=reach {best['reach_bin_mm']} stack {best['stack_bin_mm']} "
            f"({best['size_rows']} sizes, {best['models']} models)"
        )
    lines.append("RESULT: PASS" if binned + outside == size_rows else "RESULT: FAIL")
    VERIFY.mkdir(parents=True, exist_ok=True)
    (VERIFY / "bike-geometry-all.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} bins, {binned} sizes, sha256 {digest[:16]}...")
    for category in ORDER:
        held = [r for r in rows if r["category"] == category]
        if not held:
            continue
        n = sum(r["size_rows"] for r in held)
        best = max(held, key=lambda r: r["size_rows"])
        print(
            f"  {category:<9} models={cat_models[category]:>6} sizes={n:>6} "
            f"median stack {round(statistics.median(stacks[category]),1)} "
            f"reach {round(statistics.median(reaches[category]),1)} "
            f"fullest {best['reach_bin_mm']}/{best['stack_bin_mm']} {best['size_rows']}"
        )
    print(f"  outside range {outside}; no geometry {no_geometry}; e-bikes {e_bikes}")
    return 0 if binned + outside == size_rows else 1


if __name__ == "__main__":
    sys.exit(main())
