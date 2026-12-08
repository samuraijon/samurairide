#!/usr/bin/env python3
"""Edition dates from the raw results file — the one field DT-003 does not carry.

Input   data/raw/uci/../.. (DS-003)  data/raw/ugent/race_results_2017_2023.csv
Output  data/derived/edition-dates.csv
        data/derived/edition-dates.meta.json
        verification/edition-dates.txt

DT-003 aggregates results but never keeps the date, and a race page without a date
is a table of numbers with no place in the calendar. This table puts the dates
back without re-deriving the corpus: one row per race-name (which in this deposit
is one edition, e.g. "2019 Amstel Gold Race"), carrying the first and last result
date and the number of result rows seen.

The date range is not a stage count: a one-day race has first = last, a stage race
spans them, and a cancelled or single-rider entry can produce a single date.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/ugent/race_results_2017_2023.csv"
OUT = ROOT / "data/derived/edition-dates.csv"
META = ROOT / "data/derived/edition-dates.meta.json"
VERIFY = ROOT / "verification/edition-dates.txt"


def main() -> int:
    seen: dict[str, dict] = {}
    with RAW.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            name = (row.get("Race Name") or "").strip()
            date = (row.get("Date") or "").strip()
            if not name:
                continue
            entry = seen.setdefault(name, {"first": date, "last": date, "rows": 0})
            entry["rows"] += 1
            if date:
                if not entry["first"] or date < entry["first"]:
                    entry["first"] = date
                if not entry["last"] or date > entry["last"]:
                    entry["last"] = date

    rows = [
        {"race_name": name, "first_date": e["first"], "last_date": e["last"], "result_rows": e["rows"]}
        for name, e in sorted(seen.items())
    ]
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["race_name", "first_date", "last_date", "result_rows"], lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(
        json.dumps(
            {
                "id": "DT-018",
                "path": "data/derived/edition-dates.csv",
                "recipe": "scripts/edition_dates.py",
                "inputs": [{"id": "DS-003", "path": "data/raw/ugent/race_results_2017_2023.csv"}],
                "output_sha256": digest,
                "rows": len(rows),
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-003)",
                "rules": [
                    "one row per race-name in DS-003, which in this deposit is one edition",
                    "first_date/last_date are the minimum and maximum result dates for that name",
                    "result_rows counts result lines, not starters: a DNF rides but does not appear",
                    "the range is not a stage count; a one-day race has first = last",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    dated = sum(1 for r in rows if r["first_date"])
    lines = [
        "# Edition dates from DS-003",
        "",
        f"editions with a date   {dated} of {len(rows)}",
        f"date span              {min(r['first_date'] for r in rows if r['first_date'])} to {max(r['last_date'] for r in rows if r['last_date'])}",
        f"result rows covered    {sum(r['result_rows'] for r in rows):,}",
        "",
        f"sha256 {digest}  (edition-dates.csv, the registered table)",
        "",
    ]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
