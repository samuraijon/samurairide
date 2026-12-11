#!/usr/bin/env python3
"""DT-072: the grand tour prize funds over time, from the organisers' own PDFs.

Input  data/raw/regulations/  (six PDFs, DS-011 and DS-012)
Output data/derived/prize-series.csv

Held editions, all official:

  Tour    2019, 2021, 2025   ASO regulations
  Vuelta  2019, 2025         ASO regulations
  Giro    2014, 2025         RCS regulations (2014 hosted by Gazzetta)

The Giro's 2019 and 2021 regulations were not found, so those years are absent
and the Giro line joins 2014 to 2025. No figure is estimated.

Every document is checked against its own printed total: the Tour's eight lines,
the Vuelta's thirteen lines, the Giro's regular plus special summary. A mismatch
stops the recipe.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/regulations"
OUT = ROOT / "data/derived/prize-series.csv"
META = ROOT / "data/derived/prize-series.meta.json"
LICENCE = "ASO and RCS copyright; official facts (figures cited, PDFs not republished)"

TOUR_FILES = {
    2019: "rules-reglement-tour-de-france-2019.pdf",
    2021: "tdf-2021-reglement.pdf",
    2025: "tdf25-reglement-fr-en.pdf",
}
VUELTA_FILES = {2019: "ve19-reglamento-fr.pdf", 2025: "12-lv25-reglamento-ingles-tecnico-v6.pdf"}
GIRO_FILES = {2014: "giro14-regolamento-ing.pdf", 2025: "giro25-regolamento.pdf"}

TOUR_LINES = [
    "CLASSEMENT DES ÉTAPES",
    "CLASSEMENT GÉNÉRAL INDIVIDUEL",
    "CLASSEMENT PAR POINTS",
    "CLASSEMENT DU MEILLEUR GRIMPEUR",
    "CLASSEMENT DES JEUNES",
    "CLASSEMENT PAR ÉQUIPES",
    "PRIX DE LA COMBATIVITÉ",
    "PRIMES EXCEPTIONNELLES",
]


def text_of(path: pathlib.Path) -> str:
    return "\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def tour(year: int) -> dict[str, object]:
    path = RAW / TOUR_FILES[year]
    text = text_of(path)
    start = re.search(r"PRIX ET PRIMES\s*[/|]\s*PRIZE MONEY AND BONUSES", text)
    end = text.find("RÉCAPITULATIF", start.end() if start else 0)
    if not start or end < 0:
        raise SystemExit(f"Tour {year}: summary block not found")
    block = text[start.end():end]
    lines = []
    for label in TOUR_LINES:
        match = re.search(rf"{re.escape(label)}.{{0,200}}?(\d{{1,3}}(?:[ \u00a0]\d{{3}})*)[ \u00a0]*€", block, re.S)
        if not match:
            raise SystemExit(f"Tour {year}: line not found: {label}")
        lines.append(euro(match.group(1)))
    printed = re.search(r"PRIZES AND BONUSES.{0,160}?(\d{1,3}(?:[ \u00a0]\d{3})*)[ \u00a0]*€", text[end:], re.S)
    total = euro(printed.group(1))
    if sum(lines) != total:
        raise SystemExit(f"Tour {year}: lines sum {sum(lines):,} != printed {total:,}")
    return {"race": "Tour de France", "year": year, "total_eur": total,
            "special_eur": lines[-1], "file": path.name}


def vuelta(year: int) -> dict[str, object]:
    path = RAW / VUELTA_FILES[year]
    text = text_of(path)
    if year == 2019:
        start = text.find("RÉCAPITULATIF DES PRIX")
        end = text.find("TOTAL DES PRIX", start)
        block = text[start:end]
        amounts = [euro(m) for m in re.findall(r"(\d{1,3}(?:[ \u00a0]\d{3})*)[ \u00a0]*€", block)]
        printed = re.search(r"TOTAL DES PRIX[ \u00a0]*(\d{1,3}(?:[ \u00a0]\d{3})*)[ \u00a0]*€", text[end:])
        total = euro(printed.group(1))
        if sum(amounts) != total:
            raise SystemExit(f"Vuelta {year}: lines sum {sum(amounts):,} != printed {total:,}")
        return {"race": "Vuelta a España", "year": year, "total_eur": total,
                "special_eur": 0, "file": path.name}
    start = text.find("PRIZE SUMMARY")
    end = text.find("Article 15", start)
    block = text[start:end]
    amounts = [euro(m) for m in re.findall(r"(\d{1,3}(?:,\d{3})*)€", block)]
    total = amounts[-1]
    if sum(amounts[:-1]) != total:
        raise SystemExit(f"Vuelta {year}: lines do not sum to {total:,}")
    return {"race": "Vuelta a España", "year": year, "total_eur": total,
            "special_eur": 0, "file": path.name}


def giro(year: int) -> dict[str, object]:
    path = RAW / GIRO_FILES[year]
    text = text_of(path)
    if "RIEPILOGO DEI PREMI" in text:
        tail = text[text.find("RIEPILOGO DEI PREMI"):]
        totals = [euro(m) for m in re.findall(r"Totale €\s*([\d.]+)", tail)]
        regular, special, total = totals[0], totals[1], totals[2]
    else:
        block = text[text.find("Riders’ Regular Prizes"):][:400]
        amounts = [euro(m) for m in re.findall(r"€\s*([\d,]+)", block)]
        if len(amounts) < 4:
            raise SystemExit(f"Giro {year}: overall block not parsed")
        regular, total = amounts[0], amounts[-1]
        special = amounts[1] + amounts[2]
    if regular + special != total:
        raise SystemExit(f"Giro {year}: {regular}+{special} != {total}")
    return {"race": "Giro d'Italia", "year": year, "total_eur": total,
            "special_eur": special, "file": path.name}


def main() -> int:
    rows = [tour(y) for y in TOUR_FILES] + [vuelta(y) for y in VUELTA_FILES] + [giro(y) for y in GIRO_FILES]
    rows.sort(key=lambda r: (r["race"], r["year"]))

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["race", "year", "total_eur", "special_eur", "file"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    files = sorted({r["file"] for r in rows})

    meta = {
        "id": "DT-072",
        "path": "data/derived/prize-series.csv",
        "recipe": "scripts/prize_series.py",
        "inputs": [{"id": "DS-011" if "25" in f else "DS-012", "path": f"data/raw/regulations/{f}"} for f in files],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "one row per race and edition, read from the organiser's regulation",
            "each document's lines must sum to the total printed in the same document",
            "no Giro 2019 or 2021: no official PDF found, so the gap is left open",
        ],
        "coverage": {
            "editions": {r["race"]: [x["year"] for x in rows if x["race"] == r["race"]] for r in rows},
            "files": {f: hashlib.sha256((RAW / f).read_bytes()).hexdigest() for f in files},
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    for r in rows:
        print(f"{r['race']:<16} {r['year']}  {r['total_eur']:>9,} €  special {r['special_eur']:>8,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
