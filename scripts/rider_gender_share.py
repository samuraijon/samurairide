#!/usr/bin/env python3
"""Share of new ranked road riders who are women, by first season.

Input: data/derived/rider-careers.csv (DT-011), UCI ranked road results.
Output: data/derived/rider-gender-share.csv, 2010-2020.

A rider enters a year once, in the first season they appear in the ranked table.
This is ranked riders, not a federation registration count.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "derived" / "rider-careers.csv"
OUT = ROOT / "data" / "derived" / "rider-gender-share.csv"
META = ROOT / "data" / "derived" / "rider-gender-share.meta.json"


def main() -> int:
    counts: dict[int, Counter] = defaultdict(Counter)
    with open(SRC, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            year = row.get("first_year", "")
            if not year.isdigit() or not (2010 <= int(year) <= 2020):
                continue
            counts[int(year)][row["gender"]] += 1
    rows = []
    for year in range(2010, 2021):
        men, women = counts[year]["M"], counts[year]["F"]
        total = men + women
        rows.append(
            {
                "year": year,
                "men": men,
                "women": women,
                "total": total,
                "women_pct": f"{100 * women / total:.2f}" if total else "0.00",
            }
        )
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["year", "men", "women", "total", "women_pct"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-106",
        "path": "data/derived/rider-gender-share.csv",
        "recipe": "scripts/rider_gender_share.py",
        "inputs": [{"id": "DT-011", "path": "data/derived/rider-careers.csv"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"years": "2010-2020"},
        "licence": "CC BY 4.0 (inherited)",
        "rules": [
            "a rider counts once, in the first season they appear",
            "gender is the source field M or F",
            "ranked riders, not federation registrations",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
