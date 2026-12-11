"""STATS19 2023: what the other vehicle was in a pedal-cycle casualty.

Sources: Department for Transport, road safety open data (OGL v3), casualty,
collision and vehicle tables for 2023.
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-vehicle-2023.csv

Each casualty row names its own vehicle row through (collision_index,
vehicle_reference). Every other vehicle row in the same collision is "the other
vehicle", except pedal cycles: a bike-bike crash therefore counts as no motor
vehicle. Groups follow the DfT vehicle_type codes.

Writes data/derived/cycling-other-vehicle.csv. The raw files are fetched to data/raw/stats19
and are not committed; pass local paths as argv[1..3] to avoid the download.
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
    "vehicle": RAW_DIR / "vehicle2023.csv",
}
OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "derived" / "cycling-other-vehicle.csv"

SEV = {"1": "fatal", "2": "serious", "3": "slight"}


def group(vehicle_type: str) -> str:
    if vehicle_type in ("8", "9"):
        return "car or taxi"
    if vehicle_type in ("19", "20", "21", "98"):
        return "van or lorry"
    if vehicle_type in ("2", "3", "4", "5", "97"):
        return "motorcycle"
    if vehicle_type == "11":
        return "bus or coach"
    return "other or unknown"


def main() -> None:
    paths = dict(DEFAULT)
    for name, arg in zip(paths, sys.argv[1:4]):
        paths[name] = pathlib.Path(arg)
    for name, path in paths.items():
        if not path.exists():
            urllib.request.urlretrieve(BASE.format(name), path)

    casualties = [r for r in csv.DictReader(paths["casualty"].open(encoding="utf-8"))
                  if r["casualty_type"] == "1"]
    keys = {r["collision_index"] for r in casualties}

    vehicles: dict[str, dict[str, str]] = {}
    for row in csv.DictReader(paths["vehicle"].open(encoding="utf-8")):
        if row["collision_index"] in keys:
            vehicles.setdefault(row["collision_index"], {})[row["vehicle_reference"]] = row["vehicle_type"]

    counts: dict[str, dict[str, int]] = {}
    unmatched = 0
    for row in casualties:
        own = vehicles.get(row["collision_index"], {})
        others = [t for ref, t in own.items()
                  if ref != row["vehicle_reference"] and t != "1"]
        if row["vehicle_reference"] not in own:
            unmatched += 1
        if not others:
            label = "no motor vehicle"
        elif len(others) > 1:
            label = "two or more vehicles"
        else:
            label = group(others[0])
        counts.setdefault(label, {"fatal": 0, "serious": 0, "slight": 0})[SEV[row["casualty_severity"]]] += 1

    rows = []
    for label, c in counts.items():
        total = c["fatal"] + c["serious"] + c["slight"]
        rows.append({"other_vehicle": label, **c, "total": total,
                     "ksi": c["fatal"] + c["serious"]})
    rows.sort(key=lambda r: -r["total"])

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    total = sum(r["total"] for r in rows)
    ksi = sum(r["ksi"] for r in rows)
    print(f"{OUT.name}: {len(rows)} groups, {total} casualties, {ksi} KSI ({ksi / total:.1%})")
    print(f"casualties without a matching vehicle row: {unmatched}")
    for r in rows:
        print(f"  {r['other_vehicle']:>22}  n {r['total']:>5}  fatal {r['fatal']:>3}  "
              f"serious {r['serious']:>4}  KSI {r['ksi'] / r['total']:>5.1%}")


if __name__ == "__main__":
    main()
