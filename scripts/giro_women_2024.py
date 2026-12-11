#!/usr/bin/env python3
"""DT-077: where the 2024 Giro d'Italia Women prize money goes.

Input  data/raw/regulations/giro-women24-quadri.pdf   (RCS, SRC-041/DS-018)
       data/derived/giro-women-prizes.csv             (DT-075, 2025 lines)
Output data/derived/giro-women-prizes-2024.csv

The 2024 roadbook prints article 28, "Premi regolamentari e speciali", then a
summary: fourteen lines and a printed "TOTALE € 250.000". The recipe reads the
last euro amount on each summary line, requires the fourteen amounts in the
document's order, and stops unless they sum to the printed total. It then
compares them with the 2025 lines in DT-075, so "unchanged" is a checked fact
and not an impression.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/regulations/giro-women24-quadri.pdf"
PREV = ROOT / "data/derived/giro-women-prizes.csv"
OUT = ROOT / "data/derived/giro-women-prizes-2024.csv"
META = ROOT / "data/derived/giro-women-prizes-2024.meta.json"
LICENCE = "RCS copyright; official facts (figures cited, PDF not republished)"

# The 2024 summary, in the order the document prints it.
LINES = [
    ("stages", "Stage arrivals (8 x 10,000)", 80000),
    ("gc_final", "Final general classification", 100000),
    ("gc_daily", "Daily general classification", 4000),
    ("points_daily", "Daily points classification", 2000),
    ("points_final", "Final points classification", 10000),
    ("mountains_daily", "Daily mountains classification", 1750),
    ("mountains_final", "Final mountains classification", 10000),
    ("young_daily", "Daily young rider", 2000),
    ("young_final", "Final young rider", 10000),
    ("teams_final", "Final team classification (time)", 10000),
    ("sprints_daily", "Daily intermediates (7 x 175)", 1225),
    ("sprints_final", "Final intermediates", 9025),
    ("combative_daily", "Daily combative", 3500),
    ("combative_final", "Final combative", 6500),
]

EXPECTED_TOTAL = 250000
EXPECTED_PAGES = 170


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def main() -> int:
    pages = list(PdfReader(str(PDF)).pages)
    if len(pages) != EXPECTED_PAGES:
        raise SystemExit(f"page count changed: {len(pages)}")

    start_page = None
    for number, page in enumerate(pages, 1):
        if "Riepilogo PREMI" in (page.extract_text() or ""):
            start_page = number
            break
    if start_page is None:
        raise SystemExit("prize summary page not found")

    text = "\n".join((page.extract_text() or "") for page in pages)
    start = text.find("Riepilogo PREMI")
    total_match = re.search(r"TOTALE\s*€\s*([\d.]+)", text[start:])
    if not total_match:
        raise SystemExit("printed total not found")
    printed_total = euro(total_match.group(1))
    if printed_total != EXPECTED_TOTAL:
        raise SystemExit(f"printed total changed: {printed_total:,}")

    block = text[start + len("Riepilogo PREMI"):start + total_match.start()]
    amounts = []
    for line in block.splitlines():
        found = re.findall(r"€\s*([\d.]+)", line)
        if found:
            amounts.append(euro(found[-1]))

    expected = [value for _, _, value in LINES]
    if len(amounts) != len(LINES):
        raise SystemExit(f"summary has {len(amounts)} lines, expected {len(LINES)}: {amounts}")
    if amounts != expected:
        raise SystemExit(f"summary lines changed: {amounts}")

    total = sum(amounts)
    if total != printed_total:
        raise SystemExit(f"lines {total:,} != printed total {printed_total:,}")

    previous = {r["key"]: int(r["eur"])
                for r in csv.DictReader(PREV.open(encoding="utf-8"))}
    if previous != dict((key, value) for key, _, value in LINES):
        raise SystemExit(f"2024 and 2025 lines differ: {previous}")

    rows = [
        {
            "rank": 0,
            "key": key,
            "category": name,
            "eur": value,
            "share": round(100 * value / printed_total, 2),
        }
        for key, name, value in LINES
    ]
    rows.sort(key=lambda r: -r["eur"])
    for i, row in enumerate(rows, 1):
        row["rank"] = i

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["rank", "key", "category", "eur", "share"],
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "id": "DT-077",
        "path": "data/derived/giro-women-prizes-2024.csv",
        "recipe": "scripts/giro_women_2024.py",
        "inputs": [
            {"id": "DS-018", "path": "data/raw/regulations/giro-women24-quadri.pdf"},
            {"id": "DT-075", "path": "data/derived/giro-women-prizes.csv"},
        ],
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "fourteen prize lines from article 28 of the 2024 RCS roadbook",
            "the lines must match the printed amounts in order and sum to the printed 250,000, or the recipe stops",
            "the fourteen amounts must equal the 2025 lines in DT-075, or the recipe stops",
        ],
        "coverage": {
            "edition": "Giro d'Italia Women 2024, 8 stages",
            "summary_page": start_page,
            "total_eur": printed_total,
            "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "identical_to_2025": True,
            "note": "No separate union tax line is printed; the fund is the total the organiser states.",
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"printed total {printed_total:,}; {len(rows)} lines sum to {total:,}; "
          f"identical to DT-075")
    for row in rows:
        print(f"  {row['rank']:>2}. {row['category']:<34} {row['eur']:>8,}  {row['share']:>5.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
