#!/usr/bin/env python3
"""Parse the frozen Ngram fetch for gravel bike and Tour de France.

Input: data/derived/ngram-gravel-tour.raw.json, fetched 2026-12-12 from
https://books.google.com/ngrams/json with corpus en-2019, smoothing 0,
case-insensitive true, 1900-2019.

Output: data/derived/ngram-gravel-tour.csv, one row per term and year.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "derived" / "ngram-gravel-tour.raw.json"
OUT = ROOT / "data" / "derived" / "ngram-gravel-tour.csv"
META = ROOT / "data" / "derived" / "ngram-gravel-tour.meta.json"
TERMS = ["gravel bike", "Tour de France"]
START, END = 1900, 2019


def main() -> int:
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    series = {}
    for item in raw:
        name = item["ngram"].strip()
        if name.endswith("(All)"):
            term = name.rsplit(" (All)", 1)[0].strip()
        elif name in TERMS:
            term = name
        else:
            continue
        if term.lower() in series and not name.endswith("(All)"):
            continue
        series[term.lower()] = [round(v * 1_000_000, 6) for v in item["timeseries"]]
    rows = []
    for term in TERMS:
        values = series.get(term.lower())
        if not values:
            raise SystemExit(f"missing series: {term}")
        for year, value in zip(range(START, END + 1), values):
            rows.append({"term": term, "year": year, "per_million": value})
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["term", "year", "per_million"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-103",
        "path": "data/derived/ngram-gravel-tour.csv",
        "recipe": "scripts/ngram_gravel_tour.py",
        "inputs": [{"id": "SRC-033", "path": "data/derived/ngram-gravel-tour.raw.json"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"terms": len(TERMS), "years": END - START + 1},
        "licence": "CC BY 3.0 Unported",
        "rules": [
            "English 2019 corpus, case-insensitive, smoothing 0",
            "only the (All) case sum is used",
            "value is appearances per million words, not a count",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
