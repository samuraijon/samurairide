#!/usr/bin/env python3
"""Build the race corpus from the UGent deposit.

The corpus is defined by a rule that cannot be lost, because it is a property
of two hashed files rather than of somebody's memory:

    Every course row in `structured_course_data.csv` is an edition.
    An edition has results if its Race Name also appears in
    `race_results_2017_2023.csv`.

That replaces the 945-trace subset of the previous build, whose selection
rule died with the repository (NC-004, AUD-002 F3, and the A1 finding). The
new corpus is 8,094 editions and 6,378 with results, and anyone holding the
two files reproduces it exactly.

Inputs:  DS-004 (structured_course_data.csv), DS-003 (race_results csv)
Output:  data/derived/corpus.csv

Geometry source is `community` for every row: the deposit's GPX are community
traces scraped from La Flamme Rouge, not organiser files.
"""

from __future__ import annotations

import argparse
import csv
import re
import statistics
from pathlib import Path

SURFACE_COLS = [
    "Street", "Road", "Paved", "Asphalt", "Path", "Cycleway", "Unpaved",
    "State Road", "Cobblestones", "Unknown", "Compacted Gravel",
    "Off-grid (unknown)", "Singletrack", "Access Road", "Alpine",
]

FIELDS = [
    "race_name", "season", "is_stage", "distance_km", "vertical_gain_m",
    "lowest_m", "highest_m", "pct_paved", "pct_unpaved", "pct_cobbles",
    "pct_unknown", "starters", "finishers", "winner_time_s",
    "geometry_source", "source_id",
]

YEAR_RE = re.compile(r"^(\d{4})\b")
TIME_RE = re.compile(r"^(\d+):(\d{2}):(\d{2})$")


def num(value: str) -> float | None:
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def season_of(name: str) -> int | None:
    m = YEAR_RE.match(name)
    return int(m.group(1)) if m else None


def seconds(value: str) -> int | None:
    m = TIME_RE.match((value or "").strip())
    if not m:
        return None
    h, mi, s = (int(g) for g in m.groups())
    return h * 3600 + mi * 60 + s


def surface_shares(row: dict) -> tuple[float | None, float | None, float | None, float | None]:
    parts = {c: num(row.get(c, "")) or 0.0 for c in SURFACE_COLS}
    total = sum(parts.values())
    if total <= 0:
        return None, None, None, None
    paved = parts["Paved"] + parts["Asphalt"] + parts["Road"] + parts["Street"]
    unpaved = parts["Unpaved"] + parts["Compacted Gravel"] + parts["Singletrack"] + parts["Path"]
    cobbles = parts["Cobblestones"]
    known = total - parts["Unknown"] - parts["Off-grid (unknown)"]
    return (
        round(100 * paved / total, 1),
        round(100 * unpaved / total, 1),
        round(100 * cobbles / total, 1),
        round(100 * (total - known) / total, 1),
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", default="data/raw/ugent")
    ap.add_argument("--out", default="data/derived/corpus.csv")
    args = ap.parse_args()
    raw = Path(args.raw)

    courses: dict[str, dict] = {}
    with (raw / "structured_course_data.csv").open(encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            courses[row["Race Name"]] = row

    starters: dict[str, int] = {}
    finishers: dict[str, int] = {}
    winner: dict[str, int] = {}
    with (raw / "race_results_2017_2023.csv").open(encoding="utf-8", errors="replace") as f:
        for row in csv.DictReader(f):
            name = row["Race Name"]
            starters[name] = starters.get(name, 0) + 1
            if row.get("Time"):
                finishers[name] = finishers.get(name, 0) + 1
            if row.get("Rank") in ("1", "1.0") and name not in winner:
                t = seconds(row.get("Time", ""))
                if t:
                    winner[name] = t

    out = []
    for name, row in courses.items():
        paved, unpaved, cobbles, unknown = surface_shares(row)
        out.append(
            {
                "race_name": name,
                "season": season_of(name) or "",
                "is_stage": 1 if "stage" in name.lower() else 0,
                "distance_km": row.get("Distance", ""),
                "vertical_gain_m": row.get("Vertical Gain", ""),
                "lowest_m": row.get("Lowest Elevation", ""),
                "highest_m": row.get("Highest Elevation", ""),
                "pct_paved": "" if paved is None else paved,
                "pct_unpaved": "" if unpaved is None else unpaved,
                "pct_cobbles": "" if cobbles is None else cobbles,
                "pct_unknown": "" if unknown is None else unknown,
                "starters": starters.get(name, ""),
                "finishers": finishers.get(name, ""),
                "winner_time_s": winner.get(name, ""),
                "geometry_source": "community",
                "source_id": "DS-004",
            }
        )

    out.sort(key=lambda r: r["race_name"])
    dest = Path(args.out)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)

    with_results = sum(1 for r in out if r["starters"] != "")
    with_winner = sum(1 for r in out if r["winner_time_s"] != "")
    dist = [float(r["distance_km"]) for r in out if num(r["distance_km"])]
    gain = [float(r["vertical_gain_m"]) for r in out if num(r["vertical_gain_m"])]
    seasons = sorted({r["season"] for r in out if r["season"]})

    print(f"wrote {len(out)} editions -> {dest}")
    print(f"  with results: {with_results} | with winner time: {with_winner}")
    print(f"  seasons: {seasons[0]}-{seasons[-1]} | stages: {sum(r['is_stage'] for r in out)}")
    print(f"  distance km median {statistics.median(dist):.1f} (n={len(dist)})")
    print(f"  vertical gain m median {statistics.median(gain):.0f} (n={len(gain)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
