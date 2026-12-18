#!/usr/bin/env python3
"""Grand-tour road-stage lengths by decade, from the cyclingdata stage table.

Reads DT-108 (`data/derived/cyclingdata-stages.csv`) and keeps the three grand
tours and road-race stages with a positive distance. Each stage is a published
stage fact from the cyclingdata 0.2.0 package (SRC-053, MIT). The output is one
row per decade: stage count, median length and the 10th-90th percentile band.

Input  data/derived/cyclingdata-stages.csv   (DT-108)
Output data/derived/grand-tour-stage-length.csv         (DT-111)
       data/derived/grand-tour-stage-length.meta.json

Run: python3 scripts/grand_tour_stages.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/derived/cyclingdata-stages.csv"
OUT = ROOT / "data/derived/grand-tour-stage-length.csv"
META = ROOT / "data/derived/grand-tour-stage-length.meta.json"
GRAND_TOURS = ("Tour de France", "Giro d'Italia", "La Vuelta ciclista a España")
COLUMNS = ["decade", "decade_label", "first_year", "last_year", "stages", "median_km", "p10_km", "p90_km"]


def quantile(sorted_values: list[float], p: float) -> float:
    """Linear interpolation between order statistics (R type 7)."""
    if not sorted_values:
        return float("nan")
    pos = (len(sorted_values) - 1) * p
    lo = math.floor(pos)
    hi = math.ceil(pos)
    if lo == hi:
        return sorted_values[lo]
    return sorted_values[lo] + (sorted_values[hi] - sorted_values[lo]) * (pos - lo)


def main() -> int:
    rows = list(csv.DictReader(open(SRC, newline="", encoding="utf-8")))
    kept: list[dict] = []
    zero_distance = 0
    for r in rows:
        if r["race"] not in GRAND_TOURS:
            continue
        if r["stage_type"] != "Road race":
            continue
        distance = float(r["distance"]) if (r["distance"] or "").strip() else 0.0
        if distance <= 0:
            zero_distance += 1
            continue
        kept.append({"race": r["race"], "year": int(r["year"]), "distance": distance})

    by_decade: dict[int, list[float]] = defaultdict(list)
    years: dict[int, list[int]] = defaultdict(list)
    for r in kept:
        decade = (r["year"] // 10) * 10
        by_decade[decade].append(r["distance"])
        years[decade].append(r["year"])

    out_rows: list[dict] = []
    for decade in sorted(by_decade):
        values = sorted(by_decade[decade])
        out_rows.append({
            "decade": decade,
            "decade_label": f"{decade}s",
            "first_year": min(years[decade]),
            "last_year": max(years[decade]),
            "stages": len(values),
            "median_km": f"{quantile(values, 0.5):.1f}",
            "p10_km": f"{quantile(values, 0.1):.1f}",
            "p90_km": f"{quantile(values, 0.9):.1f}",
        })

    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(out_rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    first, last = out_rows[0], out_rows[-1]
    meta = {
        "id": "DT-111",
        "path": "data/derived/grand-tour-stage-length.csv",
        "recipe": "scripts/grand_tour_stages.py",
        "inputs": [
            {"id": "SRC-053", "path": "https://github.com/will-ball/cyclingdata"},
            {"id": "DT-108", "path": "data/derived/cyclingdata-stages.csv"},
        ],
        "output_sha256": digest,
        "rows": len(out_rows),
        "licence": "MIT (cyclingdata package); published facts",
        "generated": "2026-12-18",
        "rules": [
            "one row per decade, 1900s-2020s, for the Tour de France, Giro d'Italia and Vuelta a Espana",
            "only stage_type = Road race is kept; individual and team time trials and prologues are excluded",
            "distance is the published stage distance in km; stages with zero distance are dropped",
            "median and the 10th-90th percentiles use linear interpolation between order statistics (R type 7)",
            "the 2020s cover 2020-2024 only, the last season in the cyclingdata 0.2.0 package",
        ],
        "coverage": {
            "road_stages": len(kept),
            "decades": len(out_rows),
            "excluded_zero_distance": zero_distance,
            "first_year": first["first_year"],
            "last_year": last["last_year"],
        },
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"decades {len(out_rows)}; road stages {len(kept)}; zero-distance dropped {zero_distance}")
    for r in out_rows:
        print(f"  {r['decade_label']} n={r['stages']:4d} median={r['median_km']:>5s} km  p10={r['p10_km']:>5s}  p90={r['p90_km']:>5s}")
    print(f"wrote {len(out_rows)} rows to {OUT.relative_to(ROOT)}; sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
