#!/usr/bin/env python3
"""Kit suppliers and teams in the men's and women's WorldTeam tiers.

Input: data/derived/kit-team-suppliers.csv, one kit supplier per team.
Output: data/derived/kit-supplier-tiers.csv.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "derived" / "kit-team-suppliers.csv"
OUT = ROOT / "data" / "derived" / "kit-supplier-tiers.csv"
META = ROOT / "data" / "derived" / "kit-supplier-tiers.meta.json"
TIERS = ["Men's WorldTeam", "Women's WorldTeam"]


def main() -> int:
    teams: dict[str, set[str]] = defaultdict(set)
    suppliers: dict[str, set[str]] = defaultdict(set)
    with open(SRC, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            tier = row["tier"]
            if tier not in TIERS:
                continue
            teams[tier].add(row["team"])
            suppliers[tier].add(row["supplier"])
    rows = []
    for tier in TIERS:
        n_teams = len(teams[tier])
        n_suppliers = len(suppliers[tier])
        rows.append(
            {
                "tier": tier,
                "teams": n_teams,
                "suppliers": n_suppliers,
                "teams_per_supplier": f"{n_teams / n_suppliers:.2f}" if n_suppliers else "0.00",
            }
        )
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["tier", "teams", "suppliers", "teams_per_supplier"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-107",
        "path": "data/derived/kit-supplier-tiers.csv",
        "recipe": "scripts/kit_supplier_tiers.py",
        "inputs": [{"id": "SRC-021", "path": "data/derived/kit-team-suppliers.csv"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"tiers": len(rows)},
        "licence": "CC BY-SA 4.0",
        "rules": [
            "one kit supplier per team in the source table",
            "only the men's and women's WorldTeam tiers",
            "teams per supplier is teams divided by distinct suppliers",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    for row in rows:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
