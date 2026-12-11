#!/usr/bin/env python3
"""DT-065: where the peloton's kit makers come from (CH-057).

Input  data/derived/kit-team-suppliers.csv  one row per team and supplier, 2026 season
       data/derived/kit-brands.csv          brand register with a country where known
       data/derived/kit-national-deals.csv  fallback country per brand
Output data/derived/kit-supplier-country.csv

The Kit Index is owner-authored (SRC-010). A supplier's country is the country
recorded for that brand, not the country of the team it dresses. Every supplier
in the season table matches a brand row; nothing is assigned by hand and no
supplier is guessed. Four of the 44 teams have no supplier recorded (GR-003) and
are absent, not filled.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SUPPLIERS = ROOT / "data/derived/kit-team-suppliers.csv"
BRANDS = ROOT / "data/derived/kit-brands.csv"
DEALS = ROOT / "data/derived/kit-national-deals.csv"
OUT = ROOT / "data/derived/kit-supplier-country.csv"
META = ROOT / "data/derived/kit-supplier-country.meta.json"

LICENCE = "owner-authored (SRC-010)"


def main() -> int:
    country: dict[str, str] = {}
    for row in csv.DictReader(DEALS.open(encoding="utf-8")):
        brand = (row.get("brand") or "").strip()
        name = (row.get("country") or "").strip()
        if brand and name and brand not in country:
            country[brand] = name
    for row in csv.DictReader(BRANDS.open(encoding="utf-8")):
        brand = (row.get("brand") or "").strip()
        name = (row.get("country") or "").strip()
        if brand and name:
            country[brand] = name

    teams: dict[str, set[str]] = defaultdict(set)
    suppliers: dict[str, set[str]] = defaultdict(set)
    unmapped: set[str] = set()
    rows = 0
    with SUPPLIERS.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            supplier = (row.get("supplier") or "").strip()
            team = (row.get("team") or "").strip()
            if not supplier or not team:
                continue
            rows += 1
            name = country.get(supplier)
            if not name:
                unmapped.add(supplier)
                continue
            suppliers[name].add(supplier)
            teams[name].add(team)

    total_suppliers = len({s for names in suppliers.values() for s in names})
    total_teams = len({t for names in teams.values() for t in names})
    table = []
    for name in sorted(suppliers, key=lambda n: (-len(teams[n]), -len(suppliers[n]), n)):
        table.append(
            {
                "country": name,
                "suppliers": len(suppliers[name]),
                "teams": len(teams[name]),
                "supplier_share_pct": round(100 * len(suppliers[name]) / total_suppliers, 2),
                "team_share_pct": round(100 * len(teams[name]) / total_teams, 2),
            }
        )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-065",
        "path": "data/derived/kit-supplier-country.csv",
        "recipe": "scripts/kit_supplier_country.py",
        "inputs": [
            {"id": "SRC-010", "path": "data/derived/kit-team-suppliers.csv"},
            {"id": "SRC-010", "path": "data/derived/kit-brands.csv"},
            {"id": "SRC-010", "path": "data/derived/kit-national-deals.csv"},
        ],
        "output_sha256": digest,
        "rows": len(table),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "a supplier's country is the country recorded for that brand; the team's country is never used",
            "one supplier counts once per country even when it dresses several teams",
            "a team counts once per country of its supplier",
            "a supplier with no recorded country is counted as unmapped, never guessed",
            "the four teams with no recorded supplier (GR-003) are absent from the season table",
        ],
        "coverage": {
            "supplier_team_rows": rows,
            "suppliers": total_suppliers,
            "teams": total_teams,
            "countries": len(table),
            "unmapped_suppliers": sorted(unmapped),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"{OUT.name}: {rows} team-supplier rows, {total_suppliers} suppliers, "
          f"{total_teams} teams, {len(table)} countries; unmapped {len(unmapped)}")
    for row in table:
        print(f"  {row['country']:<16} suppliers {row['suppliers']:>2}  teams {row['teams']:>2}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
