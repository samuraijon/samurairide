#!/usr/bin/env python3
"""DT-071: the 2025 grand tour prize funds, with each special pot kept apart.

Input  data/raw/regulations/tdf25-reglement-fr-en.pdf                    (ASO)
       data/raw/regulations/giro25-regolamento.pdf                       (RCS)
       data/raw/regulations/12-lv25-reglamento-ingles-tecnico-v6.pdf     (ASO)
Output data/derived/grand-tour-prizes.csv

The three organisers do not print their money the same way. ASO prints one Tour
total that already contains a small special bonus line. RCS prints the Giro as
"regolamentari" plus "speciali", with a summary that totals both. The Vuelta has
one fund and no special layer.

So the table splits every race in two: the core prize fund and a separately
published special pot. Tour: 2,281,250 + 24,000 = 2,305,250. Giro: 867,510 +
768,950 = 1,636,460. Vuelta: 1,115,775 + 0 = 1,115,775. The recipe checks each
sum against the total printed in the same document, and stops on a mismatch.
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
TDF = RAW / "tdf25-reglement-fr-en.pdf"
GIRO = RAW / "giro25-regolamento.pdf"
VUELTA = RAW / "12-lv25-reglamento-ingles-tecnico-v6.pdf"
OUT = ROOT / "data/derived/grand-tour-prizes.csv"
META = ROOT / "data/derived/grand-tour-prizes.meta.json"
LICENCE = "ASO and RCS copyright; official facts (figures cited, PDFs not republished)"

TOUR_LINES = [
    ("stages", "Stage classifications", "CLASSEMENT DES ÉTAPES"),
    ("gc", "Final general classification", "CLASSEMENT GÉNÉRAL INDIVIDUEL"),
    ("teams", "Team classification", "CLASSEMENT PAR ÉQUIPES"),
    ("points", "Points classification", "CLASSEMENT PAR POINTS"),
    ("climber", "Best climber", "CLASSEMENT DU MEILLEUR GRIMPEUR"),
    ("young", "Young rider", "CLASSEMENT DES JEUNES"),
    ("combativity", "Combativity", "PRIX DE LA COMBATIVITÉ"),
    ("bonus", "Special bonus prizes", "PRIMES EXCEPTIONNELLES"),
]


def text_of(path: pathlib.Path) -> str:
    return "\n".join((page.extract_text() or "") for page in PdfReader(str(path)).pages)


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def tour() -> dict[str, object]:
    text = text_of(TDF)
    start = text.find("PRIX ET PRIMES / PRIZE MONEY AND BONUSES")
    end = text.find("RÉCAPITULATIF GÉNÉRAL")
    block = text[start:end]
    lines = {}
    for key, _, label in TOUR_LINES:
        match = re.search(rf"{re.escape(label)}.{{0,160}}?([\d][\d\s]{{5,}})\s*€", block, re.S)
        if not match:
            raise SystemExit(f"Tour line not found: {label}")
        lines[key] = euro(match.group(1))
    printed = re.search(r"PRIZES AND BONUSES.{0,140}?([\d][\d\s]{6,})\s*€", text[end:], re.S)
    total = euro(printed.group(1))
    core = sum(v for k, v in lines.items() if k != "bonus")
    special = lines["bonus"]
    if core + special != total:
        raise SystemExit(f"Tour parts do not sum to printed total: {core}+{special} != {total}")
    if "500 000 €" not in text or "11 000 €" not in text:
        raise SystemExit("Tour winner or stage prize not found in the PDF")
    return {
        "race": "Tour de France",
        "edition": "112th, 2025",
        "core_eur": core,
        "special_eur": special,
        "total_eur": total,
        "winner_eur": 500_000,
        "stage_win_eur": 11_000,
        "stages": 21,
    }


def giro() -> dict[str, object]:
    text = text_of(GIRO)
    tail = text[text.find("RIEPILOGO DEI PREMI"):]
    totals = [euro(m) for m in re.findall(r"Totale €\s*([\d.]+)", tail)]
    if len(totals) < 3:
        raise SystemExit("Giro summary totals not found")
    regular, special, total = totals[0], totals[1], totals[2]
    if regular + special != total:
        raise SystemExit(f"Giro parts do not sum: {regular}+{special} != {total}")
    winner = re.search(r"1° classificato €\s*115\.668", text)
    special_winner = re.search(r"Vincitore 108° Giro d.Italia €\s*150\.000", text)
    stage = re.search(r"1° classificato €\s*11\.010", text)
    if not (winner and special_winner and stage):
        raise SystemExit("Giro winner or stage prize not found")
    return {
        "race": "Giro d'Italia",
        "edition": "108th, 2025",
        "core_eur": regular,
        "special_eur": special,
        "total_eur": total,
        "winner_eur": 115_668 + 150_000,
        "stage_win_eur": 11_010,
        "stages": 21,
    }


def vuelta() -> dict[str, object]:
    text = text_of(VUELTA)
    start = text.find("PRIZE SUMMARY")
    end = text.find("Article 15", start)
    block = text[start:end]
    amounts = [euro(m) for m in re.findall(r"([\d,]{4,})€", block)]
    if len(amounts) < 10:
        raise SystemExit("Vuelta summary not found")
    total = amounts[-1]
    parts = amounts[:-1]
    if sum(parts) != total:
        raise SystemExit(f"Vuelta parts do not sum: {sum(parts)} != {total}")
    if "1st 150,000€" not in text or "1st 11,000€" not in text:
        raise SystemExit("Vuelta winner or stage prize not found")
    return {
        "race": "Vuelta a España",
        "edition": "80th, 2025",
        "core_eur": total,
        "special_eur": 0,
        "total_eur": total,
        "winner_eur": 150_000,
        "stage_win_eur": 11_000,
        "stages": 21,
    }


def main() -> int:
    rows = [tour(), giro(), vuelta()]
    for row in rows:
        if row["core_eur"] + row["special_eur"] != row["total_eur"]:
            raise SystemExit(f"row does not add up: {row['race']}")
        row["special_share"] = round(100 * row["special_eur"] / row["total_eur"], 1) if row["total_eur"] else 0
        row["total_per_stage"] = round(row["total_eur"] / row["stages"])

    rows.sort(key=lambda r: -r["total_eur"])

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["race", "edition", "core_eur", "special_eur", "total_eur", "winner_eur", "stage_win_eur", "stages", "special_share", "total_per_stage"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    def sha(path: pathlib.Path) -> str:
        return hashlib.sha256(path.read_bytes()).hexdigest()

    meta = {
        "id": "DT-071",
        "path": "data/derived/grand-tour-prizes.csv",
        "recipe": "scripts/grand_tour_prizes.py",
        "inputs": [{"id": "DS-011", "path": str(p.relative_to(ROOT))} for p in (TDF, GIRO, VUELTA)],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "Tour: 7 core summary lines plus the special bonus line, which must sum to the printed total",
            "Giro: 'regolamentari' and 'speciali' totals from the RIEPILOGO, which must sum to its printed total",
            "Vuelta: the 13 summary lines must sum to the printed TOTAL PRIZES",
            "special pot = a separately published prize layer; the Vuelta has none",
        ],
        "coverage": {
            "editions": [r["edition"] for r in rows],
            "total_eur": sum(r["total_eur"] for r in rows),
            "special_eur": sum(r["special_eur"] for r in rows),
            "sha256": {p.name: sha(p) for p in (TDF, GIRO, VUELTA)},
            "note": "Giro winner = 115,668 regular + 150,000 special; Tour winner takes 500,000 and the 24,000 bonus is not winner-specific.",
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    for row in rows:
        print(f"{row['race']:<16} core {row['core_eur']:>9,}  special {row['special_eur']:>9,}  "
              f"total {row['total_eur']:>9,}  winner {row['winner_eur']:>7,}")
    print(f"three funds {meta['coverage']['total_eur']:,} €; special pots {meta['coverage']['special_eur']:,} €")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
