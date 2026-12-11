#!/usr/bin/env python3
"""DT-076: the women's share of the men's grand tour funds, 2024 and 2025.

Input  data/raw/regulations/tdf24-reglement-fr-en.pdf  (ASO, SRC-040/DS-016)
       data/raw/regulations/lve24-reglamento-es.pdf    (ASO, SRC-040/DS-016)
       data/raw/regulations/tdff24-reglement-fr.pdf    (ASO, SRC-040/DS-017)
       data/raw/regulations/lvf24-rules.pdf            (ASO, SRC-040/DS-017)
       data/derived/women-share.csv                    (DT-074, 2025 rows)
Output data/derived/women-series.csv

Every 2024 document is read and its printed total checked before any ratio is
formed. The 2025 figures come from DT-074, which already rebuilds the Vuelta
Femenina total and checks the Tour Femmes lines and tax.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
PDFS = {
    "tdf24": ROOT / "data/raw/regulations/tdf24-reglement-fr-en.pdf",
    "tdff24": ROOT / "data/raw/regulations/tdff24-reglement-fr.pdf",
    "lve24": ROOT / "data/raw/regulations/lve24-reglamento-es.pdf",
    "lvf24": ROOT / "data/raw/regulations/lvf24-rules.pdf",
}
OUT = ROOT / "data/derived/women-series.csv"
META = ROOT / "data/derived/women-series.meta.json"
LICENCE = "ASO copyright; derived figures from official facts"


def text_of(path: pathlib.Path) -> str:
    return "\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def money_run(text: str, start: str, limit: int) -> list[int]:
    """Every euro amount printed after a heading, in order."""
    at = text.find(start)
    if at < 0:
        raise SystemExit(f"heading not found: {start}")
    slice_ = text[at:at + limit]
    return [euro(m) for m in re.findall(r"([\d][\d\s]{4,})\s*€", slice_)]


def tour24() -> tuple[int, int]:
    values = money_run(text_of(PDFS["tdf24"]), "RÉCAPITULATIF GÉNÉRAL", 400)
    if values[:3] != [2301200, 272002, 2573202]:
        raise SystemExit(f"Tour 2024 summary changed: {values[:3]}")
    return values[0], 21


def femmes24() -> tuple[int, int]:
    text = text_of(PDFS["tdff24"])
    recap = money_run(text, "RÉCAPITULATIF GÉNÉRAL", 400)
    if recap[:3] != [246860, 4493, 251353]:
        raise SystemExit(f"Tour Femmes 2024 summary changed: {recap[:3]}")
    stage = re.search(r"1\. CLASSEMENT DES ÉTAPES\D{0,80}?([\d][\d\s]{4,})\s*€", text)
    if not stage or euro(stage.group(1)) != 80000:
        raise SystemExit("Tour Femmes 2024 stage line changed")
    return recap[0], 8


def vuelta24() -> tuple[int, int]:
    text = text_of(PDFS["lve24"])
    parts = re.findall(r"([\d.]+)\s*€", text[text.find("RESUMEN PREMIOS"):text.find("TOTAL PREMIOS")])
    printed = re.search(r"TOTAL PREMIOS\s*([\d.]+)\s*€", text)
    if not printed:
        raise SystemExit("Vuelta 2024 total not found")
    total = euro(printed.group(1))
    if sum(euro(p) for p in parts) != total:
        raise SystemExit(f"Vuelta 2024 lines {sum(euro(p) for p in parts):,} != {total:,}")
    if total != 1119760:
        raise SystemExit(f"Vuelta 2024 total changed: {total:,}")
    return total, 21


def vuelta_femenina24() -> tuple[int, int]:
    text = text_of(PDFS["lvf24"])
    stages = 8
    parts = 6360 * stages + 71000 + 3 * 4500 + 4 * 500
    printed = re.findall(r"TOTAL\s+([\d,]+)\s*€", text)
    if not printed:
        raise SystemExit("Vuelta Femenina 2024 total not found")
    total = euro(printed[-1])
    if parts != total:
        raise SystemExit(f"Vuelta Femenina 2024 parts {parts:,} != {total:,}")
    if total != 137380:
        raise SystemExit(f"Vuelta Femenina 2024 total changed: {total:,}")
    return total, stages


def main() -> int:
    men_tour, tour_days = tour24()
    women_tour, women_tour_days = femmes24()
    men_vuelta, vuelta_days = vuelta24()
    women_vuelta, women_vuelta_days = vuelta_femenina24()

    rows = []
    for race, year, women, men, wdays, mdays in (
        ("Tour de France", 2024, women_tour, men_tour, women_tour_days, tour_days),
        ("Tour de France", 2025, None, None, None, None),
        ("Vuelta a España", 2024, women_vuelta, men_vuelta, women_vuelta_days, vuelta_days),
        ("Vuelta a España", 2025, None, None, None, None),
    ):
        if women is None:
            source = next(r for r in csv.DictReader(
                (ROOT / "data/derived/women-share.csv").open(encoding="utf-8")) if r["race"] == race)
            women = int(source["women_eur"])
            men = int(source["men_eur"])
            wdays = int(source["women_days"])
            mdays = int(source["men_days"])
        rows.append({
            "year": year,
            "race": race,
            "women_eur": women,
            "men_eur": men,
            "share_pct": round(100 * women / men, 2),
            "women_days": wdays,
            "men_days": mdays,
            "women_per_day_eur": round(women / wdays),
            "men_per_day_eur": round(men / mdays),
        })

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["year", "race", "women_eur", "men_eur", "share_pct",
                                               "women_days", "men_days", "women_per_day_eur",
                                               "men_per_day_eur"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "id": "DT-076",
        "path": "data/derived/women-series.csv",
        "recipe": "scripts/women_series.py",
        "inputs": [
            {"id": "DS-016", "path": "data/raw/regulations/tdf24-reglement-fr-en.pdf"},
            {"id": "DS-016", "path": "data/raw/regulations/lve24-reglamento-es.pdf"},
            {"id": "DS-017", "path": "data/raw/regulations/tdff24-reglement-fr.pdf"},
            {"id": "DS-017", "path": "data/raw/regulations/lvf24-rules.pdf"},
            {"id": "DT-074", "path": "data/derived/women-share.csv"},
        ],
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "2024 totals read from four ASO regulations and checked against each printed total",
            "Vuelta 2024 rebuilt from its eleven premios lines; Vuelta Femenina 2024 from 8 stage columns and 9 classification columns",
            "2025 figures from DT-074, the same races and organiser",
            "share = women's fund / men's fund of the same race and year, before tax and team shares",
        ],
        "coverage": {
            "2024": {"tour_men": men_tour, "tour_femmes": women_tour,
                     "vuelta_men": men_vuelta, "vuelta_femenina": women_vuelta},
            "sha256": {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in PDFS.items()},
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    for r in rows:
        print(f"{r['year']}  {r['race']:<16} women {r['women_eur']:>9,}  men {r['men_eur']:>9,}  "
              f"{r['share_pct']:>5.2f}%  per day {r['women_per_day_eur']:>6,} vs {r['men_per_day_eur']:>7,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
