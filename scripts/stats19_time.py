#!/usr/bin/env python3
"""STATS19 2023: pedal-cycle casualties by hour, month and rural/urban area.

Sources: Department for Transport, road safety open data (OGL v3), casualty and
collision tables for 2023.
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv

The collision table carries `time` (HH:MM), `date` (DD/MM/YYYY) and
`urban_or_rural_area` (1 urban, 2 rural, 3 unallocated, -1 missing). Every
pedal-cycle casualty (casualty_type == 1) is joined to its collision on
collision_index. Severity is the reported severity (1 fatal, 2 serious,
3 slight); the adjusted severity columns are not used.

Only 2023 is held, so a three-year mean cannot be drawn. The month table is one
year, and every page says so.

Writes:
  data/derived/cycling-hour.csv    DT-057
  data/derived/cycling-month.csv   DT-058
  data/derived/cycling-rural.csv   DT-059
Each with a .meta.json carrying its sha256.

Raw files live in data/raw/stats19/ (gitignored) and are downloaded there if
absent; pass local paths as argv[1] casualty, argv[2] collision.
"""
from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "stats19"
BASE = ("https://data.dft.gov.uk/road-accidents-safety-data/"
        "dft-road-casualty-statistics-{}-2023.csv")
URLS = {
    "casualty": BASE.format("casualty"),
    "collision": BASE.format("collision"),
}
DEFAULT = {
    "casualty": RAW_DIR / "cas2023.csv",
    "collision": RAW_DIR / "collision2023.csv",
}
LICENCE = "Open Government Licence v3.0"
GENERATED = "2026-12-11"
SEV = {"1": "fatal", "2": "serious", "3": "slight"}
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
AREAS = {"1": "Urban", "2": "Rural", "3": "Unallocated"}

OUTS = {
    "hour": ROOT / "data/derived/cycling-hour.csv",
    "month": ROOT / "data/derived/cycling-month.csv",
    "rural": ROOT / "data/derived/cycling-rural.csv",
}


def load_rows() -> tuple[list[dict], dict[str, dict]]:
    paths = dict(DEFAULT)
    for name, arg in zip(paths, sys.argv[1:3]):
        paths[name] = pathlib.Path(arg)
    for name, path in paths.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            print(f"downloading {name} to {path}")
            urllib.request.urlretrieve(URLS[name], path)
    collisions = {}
    with paths["collision"].open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            collisions[row["collision_index"]] = row
    casualties = [r for r in csv.DictReader(paths["casualty"].open(encoding="utf-8", newline=""))
                  if r["casualty_type"] == "1"]
    return casualties, collisions


def empty() -> dict:
    return {"fatal": 0, "serious": 0, "slight": 0}


def finish(counts: dict, keys: list) -> list[dict]:
    total = sum(sum(c.values()) for c in counts.values())
    rows = []
    for key in keys:
        c = counts[key]
        n = sum(c.values())
        ksi = c["fatal"] + c["serious"]
        rows.append({
            "bucket": key,
            "fatal": c["fatal"],
            "serious": c["serious"],
            "slight": c["slight"],
            "casualties": n,
            "ksi": ksi,
            "ksi_pct": round(100 * ksi / n, 2) if n else 0.0,
            "share_pct": round(100 * n / total, 2) if total else 0.0,
        })
    return rows


def write(name: str, dt_id: str, columns: list[str], rows: list[dict],
          rules: list[str], coverage: dict, title: str) -> None:
    out = OUTS[name]
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(out.read_bytes()).hexdigest()
    meta = {
        "id": dt_id,
        "path": f"data/derived/{out.name}",
        "recipe": "scripts/stats19_time.py",
        "inputs": [
            {"id": "SRC-029", "path": URLS["casualty"]},
            {"id": "SRC-030", "path": URLS["collision"]},
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": GENERATED,
        "rules": rules,
        "coverage": coverage,
    }
    out.with_suffix(".meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    print(f"{title}: {len(rows)} rows sha256 {digest}")


def main() -> int:
    casualties, collisions = load_rows()
    hours = {h: empty() for h in range(24)}
    months = {m: empty() for m in range(1, 13)}
    areas = {k: empty() for k in AREAS}
    unknown = {"hour": 0, "month": 0, "area": 0, "collision": 0}

    for row in casualties:
        coll = collisions.get(row["collision_index"])
        sev = SEV.get(row["casualty_severity"])
        if coll is None or sev is None:
            unknown["collision"] += 1
            continue
        time_text = (coll.get("time") or "").strip()
        hour = None
        if len(time_text) >= 5 and time_text[2] == ":" and time_text[:2].isdigit():
            hour = int(time_text[:2])
        if hour is None or not 0 <= hour <= 23:
            unknown["hour"] += 1
        else:
            hours[hour][sev] += 1

        date_text = (coll.get("date") or "").strip()
        month = None
        if len(date_text) == 10 and date_text[2] == "/" and date_text[5] == "/":
            month = int(date_text[3:5])
        if month is None or not 1 <= month <= 12:
            unknown["month"] += 1
        else:
            months[month][sev] += 1

        area = (coll.get("urban_or_rural_area") or "").strip()
        if area not in AREAS:
            unknown["area"] += 1
        else:
            areas[area][sev] += 1

    total = len(casualties)
    base_coverage = {
        "casualties": total,
        "missing_hour": unknown["hour"],
        "missing_month": unknown["month"],
        "unknown_area": unknown["area"],
        "no_collision_row": unknown["collision"],
        "year": 2023,
    }

    hour_rows = finish(hours, list(range(24)))
    month_rows = finish(months, list(range(1, 13)))
    for row, name in zip(month_rows, MONTHS):
        row["month_name"] = name
    area_rows = finish(areas, list(AREAS))
    for row, key in zip(area_rows, AREAS):
        row["bucket"] = AREAS[key]

    write("hour", "DT-057", ["bucket", "fatal", "serious", "slight", "casualties",
                             "ksi", "ksi_pct", "share_pct"], hour_rows,
          ["casualty_type == 1 (pedal cycle); every casualty joined to its collision row",
           "hour is the collision time HH:MM, read as the hour only",
           "severity is reported severity, not adjusted severity",
           "KSI = fatal + serious; share_pct is of all 2023 pedal-cycle casualties"],
          base_coverage, "DT-057 hour")

    write("month", "DT-058", ["bucket", "month_name", "fatal", "serious", "slight",
                              "casualties", "ksi", "ksi_pct", "share_pct"], month_rows,
          ["casualty_type == 1 (pedal cycle); every casualty joined to its collision row",
           "month is the collision date DD/MM/YYYY, read as the month",
           "one year only (2023), so this is a monthly count, not a three-year mean",
           "severity is reported severity, not adjusted severity"],
          base_coverage, "DT-058 month")

    write("rural", "DT-059", ["bucket", "fatal", "serious", "slight", "casualties",
                              "ksi", "ksi_pct", "share_pct"], area_rows,
          ["casualty_type == 1 (pedal cycle); every casualty joined to its collision row",
           "area is urban_or_rural_area: 1 urban, 2 rural, 3 unallocated",
           "missing area (-1) is counted and excluded, never assigned",
           "severity is reported severity, not adjusted severity"],
          base_coverage, "DT-059 area")

    print(f"pedal-cycle casualties 2023: {total}")
    print(f"unknown hour {unknown['hour']}, month {unknown['month']}, "
          f"area {unknown['area']}, no collision row {unknown['collision']}")
    top = max(hour_rows, key=lambda r: r["casualties"])
    print(f"peak hour {top['bucket']:02d}: {top['casualties']} casualties, "
          f"KSI {top['ksi_pct']}%")
    for r in area_rows:
        print(f"  {r['bucket']:<11} n {r['casualties']:>5}  KSI {r['ksi_pct']:>5}%  "
              f"share {r['share_pct']:>5}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
