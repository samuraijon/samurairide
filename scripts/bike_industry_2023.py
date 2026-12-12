#!/usr/bin/env python3
"""Filter the Eurostat bicycle manufacturing table to 2023.

Output
  data/derived/bike-industry-2023.csv
  data/derived/bike-industry-2023.meta.json

Run: python3 scripts/bike_industry_2023.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "derived" / "bike-industry.csv"
OUT = ROOT / "data" / "derived" / "bike-industry-2023.csv"
META = ROOT / "data" / "derived" / "bike-industry-2023.meta.json"


def main() -> int:
    with open(SRC, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        fields = reader.fieldnames or []
        rows = [r for r in reader if r["year"] == "2023"]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-100",
        "path": "data/derived/bike-industry-2023.csv",
        "recipe": "scripts/bike_industry_2023.py",
        "inputs": [{"id": "DT-041", "path": "data/derived/bike-industry.csv"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"countries": len(rows) - 1, "year": 2023},
        "licence": "Eurostat, free reuse with attribution",
        "rules": [
            "one row per geo for 2023",
            "10 countries plus the EU27_2020 total",
            "enterprises are legal units, not sites; employed is persons, not FTE",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
