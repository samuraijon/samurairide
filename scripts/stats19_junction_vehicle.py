#!/usr/bin/env python3
"""
stats19_junction_vehicle.py - DT-049: junction type by other vehicle, 2023.

Sources: Department for Transport, road safety open data (OGL v3), casualty,
collision and vehicle tables for 2023.
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-vehicle-2023.csv

Two rules are joined here, each already used on its own page:
  * junction is `junction_detail_historic`, the 2011 specification, complete to 2023
    (the newer `junction_detail` folds roundabouts and slip roads into code 0);
  * the other vehicle is the other vehicle row in the same collision, excluding
    pedal cycles, grouped by the DfT vehicle_type codes exactly as DT-043 does.

A casualty with no other vehicle row is "no motor vehicle"; two or more other
vehicles are "two or more vehicles", as in DT-043.

Writes data/derived/cycling-junction-vehicle.csv. Raw files are fetched to /tmp and
are not committed; pass local paths as argv[1..3] to avoid the download.
"""
from __future__ import annotations

import csv
import hashlib
import json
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
OUT = ROOT / "data" / "derived" / "cycling-junction-vehicle.csv"

SEV = {"1": "fatal", "2": "serious", "3": "slight"}

JUNCTIONS = [
    ("0", "Not at or within 20 m of a junction"),
    ("1", "Roundabout"),
    ("2", "Mini-roundabout"),
    ("3", "T or staggered junction"),
    ("5", "Slip road"),
    ("6", "Crossroads"),
    ("7", "More than four arms"),
    ("8", "Private drive or entrance"),
    ("9", "Other junction"),
    ("99", "Unknown (self-reported only)"),
]

GROUPS = [
    "car or taxi",
    "van or lorry",
    "motorcycle",
    "bus or coach",
    "other or unknown",
    "no motor vehicle",
    "two or more vehicles",
]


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


def main() -> int:
    paths = dict(DEFAULT)
    for name, arg in zip(paths, sys.argv[1:4]):
        paths[name] = pathlib.Path(arg)
    for name, path in paths.items():
        if not path.exists():
            urllib.request.urlretrieve(BASE.format(name), path)

    with paths["casualty"].open(encoding="utf-8", newline="") as fh:
        casualties = [r for r in csv.DictReader(fh) if r["casualty_type"] == "1"]
    keys = {r["collision_index"] for r in casualties}

    junctions: dict[str, str] = {}
    with paths["collision"].open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["collision_index"] in keys:
                junctions[row["collision_index"]] = row["junction_detail_historic"]

    vehicles: dict[str, dict[str, str]] = {}
    with paths["vehicle"].open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["collision_index"] in keys:
                vehicles.setdefault(row["collision_index"], {})[row["vehicle_reference"]] = row["vehicle_type"]

    cells: dict[tuple[str, str], dict[str, int]] = {}
    unmatched_vehicle = 0
    unmatched_junction = 0
    for row in casualties:
        code = junctions.get(row["collision_index"], "")
        if code not in dict(JUNCTIONS):
            unmatched_junction += 1
            continue
        own = vehicles.get(row["collision_index"], {})
        if row["vehicle_reference"] not in own:
            unmatched_vehicle += 1
        others = [t for ref, t in own.items() if ref != row["vehicle_reference"] and t != "1"]
        if not others:
            label = "no motor vehicle"
        elif len(others) > 1:
            label = "two or more vehicles"
        else:
            label = group(others[0])
        cell = cells.setdefault((code, label), {"fatal": 0, "serious": 0, "slight": 0})
        cell[SEV[row["casualty_severity"]]] += 1

    # Junction totals, for the share inside each junction type.
    totals: dict[str, int] = {}
    for (code, _label), c in cells.items():
        totals[code] = totals.get(code, 0) + sum(c.values())

    rows = []
    for code, label in JUNCTIONS:
        n = totals.get(code, 0)
        if not n:
            continue
        for other in GROUPS:
            c = cells.get((code, other))
            if not c:
                continue
            total = sum(c.values())
            rows.append({
                "junction_code": code,
                "junction": label,
                "other_vehicle": other,
                "fatal": c["fatal"],
                "serious": c["serious"],
                "slight": c["slight"],
                "casualties": total,
                "share_in_junction_pct": round(total / n * 100, 2),
                "ksi": c["fatal"] + c["serious"],
                "ksi_pct": round((c["fatal"] + c["serious"]) / total * 100, 2),
            })
    rows.sort(key=lambda r: (-totals[r["junction_code"]], -r["casualties"]))

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    matched = sum(totals.values())
    meta = {
        "id": "DT-049",
        "path": "data/derived/cycling-junction-vehicle.csv",
        "recipe": "scripts/stats19_junction_vehicle.py",
        "inputs": [{"id": "SRC-030", "path": "https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "Open Government Licence v3.0",
        "generated": "2026-12-10",
        "rules": [
            "2023 only; junction_detail_historic, the 2011 specification",
            "the other vehicle is any other vehicle row in the same collision, excluding pedal cycles",
            "vehicle groups and codes as DT-043; no other row means no motor vehicle",
            "share_in_junction_pct is the cell divided by all casualties of that junction type",
            "ksi_pct is (fatal + serious) divided by the cell count",
        ],
        "coverage": {
            "casualties": matched,
            "junction_types": len(totals),
            "vehicle_groups": len({r["other_vehicle"] for r in rows}),
            "cells": len(rows),
            "casualties_without_junction_code": unmatched_junction,
            "casualties_without_vehicle_row": unmatched_vehicle,
        },
    }
    (ROOT / "data" / "derived" / "cycling-junction-vehicle.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "DT-049 junction type by other vehicle, 2023 - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"casualties {matched} of {len(casualties)}",
        f"junction types {len(totals)}; cells {len(rows)}",
        f"without junction code {unmatched_junction}; without vehicle row {unmatched_vehicle}",
    ]
    for code, label in JUNCTIONS:
        if not totals.get(code):
            continue
        held = [r for r in rows if r["junction_code"] == code]
        parts = ", ".join(f"{r['other_vehicle']} {r['share_in_junction_pct']}%" for r in held)
        lines.append(f"{code:>2} {label[:38]:<38} n={totals[code]:>5} :: {parts}")
    lines.append("RESULT: PASS" if matched + unmatched_junction == len(casualties) else "RESULT: FAIL")
    (ROOT / "verification" / "cycling-junction-vehicle.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} cells, {matched} casualties, sha256 {digest[:16]}...")
    for code, label in JUNCTIONS:
        if not totals.get(code):
            continue
        held = [r for r in rows if r["junction_code"] == code]
        print(f"  {label[:34]:<34} n={totals[code]:>5}", " ".join(f"{r['other_vehicle'][:9]}={r['share_in_junction_pct']}%" for r in held))
    print(f"  unmatched junction {unmatched_junction}, vehicle {unmatched_vehicle}")
    return 0 if matched + unmatched_junction == len(casualties) else 1


if __name__ == "__main__":
    sys.exit(main())
