"""STATS19 2023: pedal-cycle casualties by the posted speed limit.

Sources: Department for Transport, road safety open data (OGL v3), casualty and
collision tables for 2023.
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv

The collision table carries speed_limit, the posted limit at the collision site.
Every pedal-cycle casualty is joined to its collision on collision_index. No
casualty in 2023 has a missing or unknown limit, so nothing is dropped.

Writes data/derived/cycling-speed-limit.csv. Raw files live in data/raw/stats19 and are not
committed; pass local paths as argv[1..2] to avoid the download.
"""
from __future__ import annotations

import csv
import pathlib
import sys
import urllib.request

BASE = ("https://data.dft.gov.uk/road-accidents-safety-data/"
        "dft-road-casualty-statistics-{}-2023.csv")
ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data/raw/stats19"

DEFAULT = {
    "casualty": RAW_DIR / "cas2023.csv",
    "collision": RAW_DIR / "collision2023.csv",
}
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "derived" / "cycling-speed-limit.csv"

SEV = {"1": "fatal", "2": "serious", "3": "slight"}
LIMITS = ["20", "30", "40", "50", "60", "70"]


def main() -> None:
    paths = dict(DEFAULT)
    for name, arg in zip(paths, sys.argv[1:3]):
        paths[name] = pathlib.Path(arg)
    for name, path in paths.items():
        if not path.exists():
            urllib.request.urlretrieve(BASE.format(name), path)

    casualties = [r for r in csv.DictReader(paths["casualty"].open(encoding="utf-8"))
                  if r["casualty_type"] == "1"]
    keys = {r["collision_index"] for r in casualties}
    limits = {r["collision_index"]: r["speed_limit"]
              for r in csv.DictReader(paths["collision"].open(encoding="utf-8"))
              if r["collision_index"] in keys}

    counts = {lim: {"fatal": 0, "serious": 0, "slight": 0} for lim in LIMITS}
    other = 0
    for row in casualties:
        lim = limits.get(row["collision_index"])
        if lim not in counts:
            other += 1
            continue
        counts[lim][SEV[row["casualty_severity"]]] += 1

    rows = []
    for lim in LIMITS:
        c = counts[lim]
        total = c["fatal"] + c["serious"] + c["slight"]
        rows.append({"speed_limit_mph": int(lim), **c, "total": total,
                     "ksi": c["fatal"] + c["serious"]})

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    total = sum(r["total"] for r in rows)
    ksi = sum(r["ksi"] for r in rows)
    print(f"{OUT.name}: {len(rows)} limits, {total} casualties, {ksi} KSI ({ksi / total:.1%})")
    print(f"casualties outside the six limits: {other}")
    for r in rows:
        print(f"  {r['speed_limit_mph']:>2} mph  n {r['total']:>5}  fatal {r['fatal']:>3}  "
              f"serious {r['serious']:>4}  KSI {r['ksi'] / r['total']:>5.1%}")


if __name__ == "__main__":
    main()
