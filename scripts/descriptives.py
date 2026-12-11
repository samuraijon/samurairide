#!/usr/bin/env python3
"""Phase 3 — table-level descriptives.

One row per committed derived table: its size, the year range of its time
column, the share of cells that are empty, its join keys and its licence. The
numbers are read from `data/variables.csv`, so the page that renders this table
cannot disagree with the variable audit.

Output
  data/descriptives.csv
  data/descriptives.meta.json

Run: python3 scripts/descriptives.py
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VAR = ROOT / "data" / "variables.csv"
OUT = ROOT / "data" / "descriptives.csv"
META = ROOT / "data" / "derived" / "descriptives.meta.json"


def main() -> int:
    with open(VAR, encoding="utf-8", newline="") as fh:
        variables = list(csv.DictReader(fh))

    tables: dict[str, list[dict]] = defaultdict(list)
    for row in variables:
        tables[row["table"]].append(row)

    out: list[dict] = []
    for name, cols in tables.items():
        rows = int(cols[0]["rows"] or 0)
        non_null = sum(int(c["non_null"] or 0) for c in cols)
        cells = rows * len(cols)
        missing = (cells - non_null) / cells * 100 if cells else 0
        years = [c for c in cols if c["variable"] in ("year", "season") and c["type"] == "int"]
        low = min((c["min"] for c in years if c["min"]), default="")
        high = max((c["max"] for c in years if c["max"]), default="")
        keys = sorted({c["join_key"] for c in cols if c["join_key"]})
        out.append({
            "table": name,
            "dataset_id": cols[0]["dataset_id"],
            "rows": rows,
            "variables": len(cols),
            "year_min": low,
            "year_max": high,
            "missing_pct": f"{missing:.1f}",
            "join_keys": "; ".join(keys),
            "licence": cols[0]["licence"],
        })

    out.sort(key=lambda r: (r["dataset_id"] or "zzz", r["table"]))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(out)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-093",
        "path": "data/descriptives.csv",
        "recipe": "scripts/descriptives.py",
        "inputs": [{"id": "DT-091", "path": "data/variables.csv"}],
        "output_sha256": digest,
        "rows": len(out),
        "generated": "2026-12-11",
        "licence": "Mixed; the licence column repeats each table's own licence",
        "rules": [
            "one row per committed derived table",
            "rows and variables are read from DT-091",
            "missing_pct is empty cells over all cells, never an imputation",
            "year range is the min and max of the table's year or season column",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    print(f"{len(out)} tables written")
    print(f"largest: {max(out, key=lambda r: r['rows'])['table']} ({max(r['rows'] for r in out):,} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
