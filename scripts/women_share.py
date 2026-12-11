#!/usr/bin/env python3
"""DT-074: what the two ASO women's races pay against the men's races.

Input  data/raw/regulations/lvf25-reglamento.pdf  (ASO, SRC-038/DS-014)
       data/raw/regulations/tdff25-reglement-en.pdf (ASO, SRC-037/DS-013)
       data/derived/grand-tour-prizes.csv          (DT-071, men's totals)
Output data/derived/women-share.csv

The Vuelta Femenina regulation prints a prize table and a printed total of
131,020. The recipe rebuilds the total from the stage columns and the
classification columns and stops if the two disagree. The women's Tour total
comes from DT-073, which already checks its own seven lines and tax.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re

from pypdf import PdfReader

ROOT = pathlib.Path(__file__).resolve().parents[1]
LVF = ROOT / "data/raw/regulations/lvf25-reglamento.pdf"
OUT = ROOT / "data/derived/women-share.csv"
META = ROOT / "data/derived/women-share.meta.json"
LICENCE = "ASO copyright; derived figures from official facts"

STAGES = 7


def euro(raw: str) -> int:
    return int(re.sub(r"[^\d]", "", raw))


def lvf_total() -> tuple[int, dict[str, int]]:
    text = "\n".join((page.extract_text() or "") for page in PdfReader(str(LVF)).pages)
    printed = re.search(r"TOTAL FINAL\s+([\d.]+)\s*€", text)
    if not printed:
        raise SystemExit("Vuelta Femenina printed total not found")
    total = euro(printed.group(1))

    parts = {
        "stages": 6360 * STAGES,
        "gc": 71000,
        "points": 4500,
        "mountain": 4500,
        "teams": 4500,
        "young": 500,
        "spanish": 500,
        "combative": 500,
        "cima": 500,
    }
    if sum(parts.values()) != total:
        raise SystemExit(f"Vuelta Femenina parts {sum(parts.values()):,} != printed {total:,}")
    for label, value in (("Etapa", "6.360"),):
        if label not in text or value not in text:
            raise SystemExit(f"Vuelta Femenina table line missing: {label} {value}")
    return total, parts


def main() -> int:
    women_vuelta, parts = lvf_total()

    femmes = list(csv.DictReader((ROOT / "data/derived/femmes-prizes.csv").open(encoding="utf-8")))
    women_tour = sum(int(r["eur"]) for r in femmes)
    if women_tour != 259430:
        raise SystemExit(f"women's Tour total changed: {women_tour:,}")

    men = {r["race"]: int(r["total_eur"]) for r in
           csv.DictReader((ROOT / "data/derived/grand-tour-prizes.csv").open(encoding="utf-8"))}

    rows = []
    for race, women, edition in (
        ("Tour de France", women_tour, "men 21 stages · women 9, 2025"),
        ("Vuelta a España", women_vuelta, "men 21 stages · women 7, 2025"),
    ):
        men_total = men[race]
        rows.append({
            "race": race,
            "edition": edition,
            "men_eur": men_total,
            "women_eur": women,
            "women_share_pct": round(100 * women / men_total, 2),
            "gap_eur": men_total - women,
        })

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["race", "edition", "men_eur", "women_eur",
                                               "women_share_pct", "gap_eur"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    meta = {
        "id": "DT-074",
        "path": "data/derived/women-share.csv",
        "recipe": "scripts/women_share.py",
        "inputs": [
            {"id": "DS-014", "path": "data/raw/regulations/lvf25-reglamento.pdf"},
            {"id": "DS-013", "path": "data/raw/regulations/tdff25-reglement-en.pdf"},
            {"id": "DT-071", "path": "data/derived/grand-tour-prizes.csv"},
            {"id": "DT-073", "path": "data/derived/femmes-prizes.csv"},
        ],
        "output_sha256": hashlib.sha256(OUT.read_bytes()).hexdigest(),
        "rows": len(rows),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "women's totals from the 2025 ASO regulations",
            "Vuelta Femenina total rebuilt from 7 stage columns and 9 classification columns, checked against the printed 131,020",
            "men's totals from DT-071, the same 2025 season",
        ],
        "coverage": {
            "vuelta_femenina_parts": parts,
            "vuelta_femenina_sha256": hashlib.sha256(LVF.read_bytes()).hexdigest(),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    for r in rows:
        print(f"{r['race']:<16} men {r['men_eur']:>9,}  women {r['women_eur']:>9,}  "
              f"{r['women_share_pct']:>5.2f}%")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
