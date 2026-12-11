#!/usr/bin/env python3
"""DT-075: where the 2025 Giro d'Italia Women prize money goes.

Input  data/raw/regulations/giro-women25-quadri.pdf   (RCS, SRC-039/DS-015)
Output data/derived/giro-women-prizes.csv

The roadbook prints article 30, "Premi regolamentari e speciali", then a
summary: fourteen lines and a printed "TOTALE € 250.000". The recipe reads the
last euro amount on each summary line, requires the fourteen amounts in the
document's order, and stops unless they sum to the printed total.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/regulations/giro-women25-quadri.pdf"
OUT = ROOT / "data/derived/giro-women-prizes.csv"
META = ROOT / "data/derived/giro-women-prizes.meta.json"
LICENCE = "RCS copyright; official facts (figures cited, PDF not republished)"

# The summary, in the order the document prints it.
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


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def main() -> int:
    pages = list(PdfReader(str(PDF)).pages)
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
        "id": "DT-075",
        "path": "data/derived/giro-women-prizes.csv",
        "recipe": "scripts/giro_women_prizes.py",
        "inputs": [{"id": "DS-015", "path": "data/raw/regulations/giro-women25-quadri.pdf"}],
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "fourteen prize lines from article 30 of the 2025 RCS roadbook",
            "the lines must match the printed amounts in order and sum to the printed 250,000, or the recipe stops",
        ],
        "coverage": {
            "edition": "Giro d'Italia Women 2025, 8 stages",
            "summary_page": start_page,
            "total_eur": printed_total,
            "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
            "note": "No separate union tax line is printed; the fund is the total the organiser states.",
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"printed total {printed_total:,}; {len(rows)} lines sum to {total:,}")
    for row in rows:
        print(f"  {row['rank']:>2}. {row['category']:<34} {row['eur']:>8,}  {row['share']:>5.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
