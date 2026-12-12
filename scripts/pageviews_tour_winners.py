#!/usr/bin/env python3
"""Collapse the 2025 pageviews fetch to one row per Tour winner.

Input: data/derived/pageviews-tour-winners.raw.json, fetched 2026-12-12 from
Wikimedia REST per-article pageviews, en.wikipedia, all-access, user agent,
monthly 20250101-20251231.

Output: data/derived/pageviews-tour-winners.csv, winners by 2025 views.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "derived" / "pageviews-tour-winners.raw.json"
OUT = ROOT / "data" / "derived" / "pageviews-tour-winners.csv"
META = ROOT / "data" / "derived" / "pageviews-tour-winners.meta.json"


def main() -> int:
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    by_rider: dict[str, dict] = {}
    for row in raw:
        if row.get("status") != "ok":
            continue
        current = by_rider.get(row["rider"])
        if current is None:
            by_rider[row["rider"]] = {
                "rider": row["rider"],
                "country": row["country"],
                "article": row["article"],
                "wins": 1,
                "views_2025": row["views"],
            }
        else:
            current["wins"] += 1
            current["views_2025"] = max(current["views_2025"], row["views"])
    rows = sorted(by_rider.values(), key=lambda r: (-r["views_2025"], r["rider"]))
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(
            fh, fieldnames=["rider", "country", "article", "wins", "views_2025"], lineterminator="\n"
        )
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-105",
        "path": "data/derived/pageviews-tour-winners.csv",
        "recipe": "scripts/pageviews_tour_winners.py",
        "inputs": [{"id": "SRC-026", "path": "data/derived/pageviews-tour-winners.raw.json"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"winners": len(rows), "year": 2025},
        "licence": "CC0 1.0",
        "rules": [
            "one row per unique Tour de France winner",
            "views are en.wikipedia all-access user views, 2025-01-01 to 2025-12-31",
            "a winner with several titles keeps the same page total and a win count",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    for row in rows[:10]:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
