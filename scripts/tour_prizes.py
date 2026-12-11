#!/usr/bin/env python3
"""DT-070: where the 2025 Tour de France prize money goes.

Input  data/raw/regulations/tdf25-reglement-fr-en.pdf   (ASO, SRC-036/DS-011)
       data/raw/regulations/giro25-regolamento.pdf      (RCS, held, not charted)
       data/raw/regulations/12-lv25-reglamento-ingles-tecnico-v6.pdf (ASO, held)
Output data/derived/tour-prizes.csv

The ASO regulation prints a summary ("RÉCAPITULATIF GÉNÉRAL") before article 1:
eight prize lines and the total. This recipe reads the eight lines from the PDF
text, sums them, and refuses to write the table when the sum does not equal the
total printed on the same page.

The total is 2 305 250 € of prizes and bonuses. ASO adds a conversion and union
tax of 11.82% (272 481 €), so the regulation's "MONTANT TOTAL DES PRIX" is
2 577 731 €. The chart uses the prize money, not the tax.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
TDF = ROOT / "data/raw/regulations/tdf25-reglement-fr-en.pdf"
GIRO = ROOT / "data/raw/regulations/giro25-regolamento.pdf"
VUELTA = ROOT / "data/raw/regulations/12-lv25-reglamento-ingles-tecnico-v6.pdf"
OUT = ROOT / "data/derived/tour-prizes.csv"
META = ROOT / "data/derived/tour-prizes.meta.json"
LICENCE = "ASO copyright; official facts (figures cited, PDF not republished)"

LINES = [
    ("stages", "Stage classifications", "CLASSEMENT DES ÉTAPES"),
    ("gc", "Final general classification", "CLASSEMENT GÉNÉRAL INDIVIDUEL"),
    ("teams", "Team classification", "CLASSEMENT PAR ÉQUIPES"),
    ("points", "Points classification", "CLASSEMENT PAR POINTS"),
    ("climber", "Best climber", "CLASSEMENT DU MEILLEUR GRIMPEUR"),
    ("young", "Young rider", "CLASSEMENT DES JEUNES"),
    ("combativity", "Combativity", "PRIX DE LA COMBATIVITÉ"),
    ("bonus", "Special bonus prizes", "PRIMES EXCEPTIONNELLES"),
]


def pdf_text(path: pathlib.Path) -> str:
    reader = PdfReader(str(path))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def amount(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def main() -> int:
    text = pdf_text(TDF)
    start = text.find("PRIX ET PRIMES / PRIZE MONEY AND BONUSES")
    end = text.find("RÉCAPITULATIF GÉNÉRAL")
    if start < 0 or end < start:
        raise SystemExit("summary block not found")
    block = text[start:end]

    rows = []
    for key, name, label in LINES:
        match = re.search(rf"{re.escape(label)}.{{0,160}}?([\d][\d\s]{{5,}})\s*€", block, re.S)
        if not match:
            raise SystemExit(f"label not found: {label}")
        rows.append({"key": key, "category": name, "eur": amount(match.group(1))})

    printed = re.search(r"PRIZES AND BONUSES.{0,140}?([\d][\d\s]{6,})\s*€", text[end:], re.S)
    if not printed:
        raise SystemExit("printed total not found")
    total = amount(printed.group(1))
    summed = sum(r["eur"] for r in rows)
    if summed != total:
        raise SystemExit(f"sum {summed:,} does not match printed total {total:,}")

    tax = re.search(r"coureurs \(11,82 %\).{0,80}?([\d][\d\s]{5,})\s*€", text, re.S)
    grand = re.search(r"MONTANT TOTAL DES PRIX.{0,80}?([\d][\d\s]{6,})\s*€", text, re.S)

    for r in rows:
        r["share"] = round(100 * r["eur"] / total, 2)
    rows.sort(key=lambda r: -r["eur"])
    for r in rows:
        r["rank"] = rows.index(r) + 1

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["rank", "key", "category", "eur", "share"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    def sha(path: pathlib.Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    meta = {
        "id": "DT-070",
        "path": "data/derived/tour-prizes.csv",
        "recipe": "scripts/tour_prizes.py",
        "inputs": [
            {"id": "DS-011", "path": "data/raw/regulations/tdf25-reglement-fr-en.pdf"},
            {"id": "DS-011", "path": "data/raw/regulations/giro25-regolamento.pdf"},
            {"id": "DS-011", "path": "data/raw/regulations/12-lv25-reglamento-ingles-tecnico-v6.pdf"},
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "amounts read from the 2025 ASO regulation, general summary before article 1",
            "the eight lines must sum to the total printed on the same page, or the recipe stops",
            "prize money only; the 11.82% conversion and union tax is reported, not charted",
        ],
        "coverage": {
            "edition": "112th Tour de France, 2025",
            "total_eur": total,
            "sum_of_lines": summed,
            "tax_eur": amount(tax.group(1)) if tax else None,
            "grand_total_eur": amount(grand.group(1)) if grand else None,
            "pdf_pages": len(PdfReader(str(TDF)).pages),
            "sha256": {
                TDF.name: sha(TDF),
                GIRO.name: sha(GIRO),
                VUELTA.name: sha(VUELTA),
            },
            "note": "Giro and Vuelta regulations are held; their prize lines are not charted because the Giro lists special prizes in a separate article.",
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"total {total:,} €; tax {meta['coverage']['tax_eur']:,} €; "
          f"grand total {meta['coverage']['grand_total_eur']:,} €")
    for r in rows:
        print(f"  {r['rank']}. {r['category']:<30} {r['eur']:>9,} €  {r['share']:>5.1f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
