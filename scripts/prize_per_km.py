#!/usr/bin/env python3
"""DT-078: prize money per kilometre of route (study E3).

Input   data/derived/prize-series.csv   (DT-072, seven official regulations)
        data/derived/tour-winners.csv   (DT-001, Tour de France distances)
        data/derived/grand-tours.csv    (DT-024, Giro and Vuelta distances)
Output  data/derived/prize-per-km.csv
        data/derived/prize-per-km.meta.json
        verification/prize-per-km.txt

Every prize row must find its own edition's distance, and the fund must equal
the DT-072 value; a missing join stops the recipe rather than dropping a row.
Distances are the published route totals. The Tour's 2019 and 2021 rows are
`as_reported` (Wikipedia's list), while 2025 is `as_ran`; the basis is printed
on every row so the two are never silently mixed.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIZES = ROOT / "data/derived/prize-series.csv"
TOUR = ROOT / "data/derived/tour-winners.csv"
GT = ROOT / "data/derived/grand-tours.csv"
OUT = ROOT / "data/derived/prize-per-km.csv"
META = ROOT / "data/derived/prize-per-km.meta.json"
VERIFY = ROOT / "verification/prize-per-km.txt"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def distances() -> dict[tuple[str, int], tuple[float, str]]:
    held: dict[tuple[str, int], tuple[float, str]] = {}
    for r in csv.DictReader(TOUR.open(encoding="utf-8")):
        held[("Tour de France", int(r["year"]))] = (
            float(r["distance_km"]),
            r.get("distance_basis") or "as_reported",
        )
    for r in csv.DictReader(GT.open(encoding="utf-8")):
        held[(r["tour"], int(r["year"]))] = (float(r["distance_km"]), "as_reported")
    return held


def main() -> None:
    held = distances()
    rows = []
    for r in csv.DictReader(PRIZES.open(encoding="utf-8")):
        race, year, total = r["race"], int(r["year"]), int(r["total_eur"])
        if (race, year) not in held:
            raise SystemExit(f"no distance held for {race} {year}")
        km, basis = held[(race, year)]
        if km <= 0:
            raise SystemExit(f"non-positive distance for {race} {year}")
        rows.append(
            {
                "race": race,
                "year": year,
                "total_eur": total,
                "distance_km": km,
                "eur_per_km": round(total / km, 1),
                "distance_basis": basis,
            }
        )

    rows.sort(key=lambda r: (r["race"], r["year"]))
    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["race", "year", "total_eur", "distance_km", "eur_per_km", "distance_basis"],
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)

    years = {(r["race"], r["year"]) for r in rows}
    expected = {(r["race"], int(r["year"])) for r in csv.DictReader(PRIZES.open(encoding="utf-8"))}
    if years != expected:
        raise SystemExit("a prize edition did not reach the per-kilometre table")

    meta = {
        "id": "DT-078",
        "path": "data/derived/prize-per-km.csv",
        "recipe": "scripts/prize_per_km.py",
        "inputs": [
            {"id": "DT-072", "path": "data/derived/prize-series.csv"},
            {"id": "DT-001", "path": "data/derived/tour-winners.csv"},
            {"id": "DT-024", "path": "data/derived/grand-tours.csv"},
        ],
        "output_sha256": sha(OUT),
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "ASO and RCS copyright; derived figures",
        "rules": [
            "prize fund = the printed total in DT-072, checked against the document there",
            "distance = the published route total for the same race and edition",
            "euro per km = fund / distance, rounded to one decimal",
            "every prize edition must find a distance; a missing join stops the recipe",
            "distance_basis is printed on every row (Tour 2019/2021 as_reported, 2025 as_ran)",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = [f"rows: {len(rows)} editions"]
    for r in rows:
        lines.append(
            f"{r['race']} {r['year']}: {r['total_eur']} / {r['distance_km']:.1f} km "
            f"= {r['eur_per_km']:.1f} EUR/km ({r['distance_basis']})"
        )
    by = {(r["race"], r["year"]): r["eur_per_km"] for r in rows}
    if ("Tour de France", 2025) in by and ("Vuelta a España", 2025) in by:
        lines.append(
            f"2025 Tour / Vuelta per km = {by[('Tour de France', 2025)] / by[('Vuelta a España', 2025)]:.2f}"
        )
    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
