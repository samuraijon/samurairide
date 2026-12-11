#!/usr/bin/env python3
"""
stats19_junction.py - DT-047: pedal-cycle casualties by junction detail, 2023.

Sources: Department for Transport, road safety open data (OGL v3), casualty and
collision tables for 2023.
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-casualty-2023.csv
  https://data.dft.gov.uk/road-accidents-safety-data/dft-road-casualty-statistics-collision-2023.csv

Why `junction_detail_historic` and not `junction_detail`
--------------------------------------------------------
From 2015 the new `junction_detail` puts roundabouts, mini-roundabouts and slip
roads under code 0 ("not at junction"), so a filter on it moves about a fifth of
the junction collisions into the non-junction group. `junction_detail_historic`
keeps the 2011 specification's ten codes for years up to 2023 (DfT data guide
2025; ropensci/stats19 issue 328). This table is 2023 only, so the historic
variable is complete: every collision in the join carries 0, 1, 2, 3, 5, 6, 7,
8, 9 or 99.

Labels are the DfT data guide's own, not a paraphrase.

Writes data/derived/cycling-junction.csv. Raw files live in data/raw/stats19 and are not
committed; pass local paths as argv[1..2] to avoid the download.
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
}
OUT = ROOT / "data" / "derived" / "cycling-junction.csv"

SEV = {"1": "fatal", "2": "serious", "3": "slight"}
# DfT data guide, junction detail (2011 specification).
JUNCTIONS = [
    ("0", "Not at or within 20 m of a junction"),
    ("1", "Roundabout"),
    ("2", "Mini-roundabout"),
    ("3", "T or staggered junction"),
    ("5", "Slip road"),
    ("6", "Crossroads"),
    ("7", "More than four arms (not a roundabout)"),
    ("8", "Private drive or entrance"),
    ("9", "Other junction"),
    ("99", "Unknown (self-reported only)"),
]


def main() -> int:
    paths = dict(DEFAULT)
    for name, arg in zip(paths, sys.argv[1:3]):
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
    if len(junctions) != len(keys):
        raise SystemExit(f"{len(keys) - len(junctions)} casualty collisions have no collision row")

    counts = {code: {"fatal": 0, "serious": 0, "slight": 0} for code, _ in JUNCTIONS}
    unknown_code = 0
    for row in casualties:
        code = junctions.get(row["collision_index"], "")
        if code not in counts:
            unknown_code += 1
            continue
        counts[code][SEV[row["casualty_severity"]]] += 1

    total = sum(sum(c.values()) for c in counts.values())
    rows = []
    for code, label in JUNCTIONS:
        c = counts[code]
        n = sum(c.values())
        rows.append({
            "junction_code": code,
            "junction": label,
            "fatal": c["fatal"],
            "serious": c["serious"],
            "slight": c["slight"],
            "casualties": n,
            "share_pct": round(n / total * 100, 2),
            "ksi": c["fatal"] + c["serious"],
            "ksi_pct": round((c["fatal"] + c["serious"]) / n * 100, 2) if n else 0.0,
        })
    rows.sort(key=lambda r: -r["casualties"])

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    ksi_total = sum(r["ksi"] for r in rows)
    meta = {
        "id": "DT-047",
        "path": "data/derived/cycling-junction.csv",
        "recipe": "scripts/stats19_junction.py",
        "inputs": [
            {"id": "SRC-030", "path": "https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data"},
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "Open Government Licence v3.0",
        "generated": "2026-12-10",
        "rules": [
            "2023 only: junction_detail_historic is complete to that year and -1 from 2024",
            "pedal-cycle casualties are casualty_type 1; every one is joined to its collision",
            "junction codes and labels are the DfT data guide's own (2011 specification)",
            "ksi_pct is (fatal + serious) / casualties for that junction type, not a risk rate",
        ],
        "coverage": {
            "casualties": total,
            "collisions": len(junctions),
            "junction_codes": len(rows),
            "casualties_without_a_known_code": unknown_code,
            "ksi_total": ksi_total,
            "ksi_share_pct": round(ksi_total / total * 100, 2),
        },
    }
    (ROOT / "data" / "derived" / "cycling-junction.meta.json").write_text(
        json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    lines = [
        "DT-047 pedal-cycle casualties by junction detail - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"casualties {total} of {len(casualties)} pedal-cycle casualties",
        f"collisions {len(junctions)}",
        f"unknown junction code {unknown_code}",
        f"ksi {ksi_total} ({meta['coverage']['ksi_share_pct']}%)",
    ]
    for r in rows:
        lines.append(f"{r['junction_code']:>2} {r['junction'][:40]:<40} {r['casualties']:>5} {r['ksi_pct']:>5}%")
    lines.append("RESULT: PASS" if total == len(casualties) else "RESULT: FAIL")
    (ROOT / "verification" / "cycling-junction.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"wrote {len(rows)} junction rows, {total} casualties, sha256 {digest[:16]}...")
    print(f"KSI share {meta['coverage']['ksi_share_pct']}%, unknown code {unknown_code}")
    return 0 if total == len(casualties) else 1


if __name__ == "__main__":
    sys.exit(main())
