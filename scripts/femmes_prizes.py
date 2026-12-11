#!/usr/bin/env python3
"""DT-073: where the 2025 Tour de France Femmes prize money goes.

Input  data/raw/regulations/tdff25-reglement-en.pdf   (ASO, SRC-037/DS-013)
Output data/derived/femmes-prizes.csv

The regulation prints a "PRIZE MONEY" summary: seven lines, a general summary,
the 1.82% union tax and the total. The recipe reads the seven lines, checks that
they sum to the printed general summary, and checks that the summary plus the tax
equals the printed total.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDF = ROOT / "data/raw/regulations/tdff25-reglement-en.pdf"
OUT = ROOT / "data/derived/femmes-prizes.csv"
META = ROOT / "data/derived/femmes-prizes.meta.json"
LICENCE = "ASO copyright; official facts (figures cited, PDF not republished)"

LINES = [
    ("gc", "Individual general classification", "INDIVIDUAL GENERAL CLASSIFICATION"),
    ("stages", "Stage classifications", "STAGE CLASSIFICATION"),
    ("teams", "Team classification", "TEAM CLASSIFICATION"),
    ("climber", "Best climber", "BEST CLIMBER CLASSIFICATION"),
    ("points", "Points classification", "POINTS CLASSIFICATION"),
    ("young", "Young rider", "YOUNG RIDER CLASSIFICATION"),
    ("aggressive", "Most aggressive rider", "MOST AGGRESSIVE RIDER CLASSIFICATION"),
]


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def main() -> int:
    text = "\n".join((page.extract_text() or "") for page in PdfReader(str(PDF)).pages)
    start = text.find("8. PRIZE MONEY")
    end = text.find("4. BEST CLIMBER CLASSIFICATION", start + 300)
    if end < 0:
        end = start + 900
    if start < 0 or end < start:
        raise SystemExit("prize block not found")
    block = text[start:end]

    rows = []
    for key, name, label in LINES:
        match = re.search(rf"{re.escape(label)}.{{0,200}}?(\d{{1,3}}(?:,\d{{3}})*)€", block, re.S)
        if not match:
            raise SystemExit(f"line not found: {label}")
        rows.append({"key": key, "category": name, "eur": euro(match.group(1))})

    summary = re.search(r"GENERAL SUMMARY.{0,300}?(\d{1,3}(?:,\d{3})*)€", block, re.S)
    tax = re.search(r"\(1\.82%\).{0,300}?(\d{1,3}(?:,\d{3})*)€", block, re.S)
    total = re.search(r"TOTAL.{0,300}?(\d{1,3}(?:,\d{3})*)€", block[block.find("GENERAL SUMMARY"):], re.S)
    if not (summary and tax and total):
        raise SystemExit("summary, tax or total not found")

    printed_summary = euro(summary.group(1))
    printed_tax = euro(tax.group(1))
    printed_total = euro(total.group(1))
    if sum(r["eur"] for r in rows) != printed_summary:
        raise SystemExit(f"lines {sum(r['eur'] for r in rows):,} != summary {printed_summary:,}")
    if printed_summary + printed_tax != printed_total:
        raise SystemExit(f"summary + tax != total {printed_total:,}")

    for r in rows:
        r["share"] = round(100 * r["eur"] / printed_summary, 2)
    rows.sort(key=lambda r: -r["eur"])
    for i, r in enumerate(rows, 1):
        r["rank"] = i

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["rank", "key", "category", "eur", "share"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-073",
        "path": "data/derived/femmes-prizes.csv",
        "recipe": "scripts/femmes_prizes.py",
        "inputs": [{"id": "DS-013", "path": "data/raw/regulations/tdff25-reglement-en.pdf"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "seven prize lines from the 2025 ASO regulation, section 8",
            "the lines must sum to the printed general summary, or the recipe stops",
            "summary plus the 1.82% union tax must equal the printed total",
        ],
        "coverage": {
            "edition": "Tour de France Femmes 2025, 9 stages",
            "summary_eur": printed_summary,
            "tax_eur": printed_tax,
            "total_eur": printed_total,
            "sha256": hashlib.sha256(PDF.read_bytes()).hexdigest(),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"summary {printed_summary:,} + tax {printed_tax:,} = {printed_total:,}")
    for r in rows:
        print(f"  {r['rank']}. {r['category']:<34} {r['eur']:>8,}  {r['share']:>5.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
