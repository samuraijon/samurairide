#!/usr/bin/env python3
"""Article lengths from the English Wikipedia cycling census.

Reads `data/derived/wiki-cycling-pages.csv` and writes
`data/derived/article-lengths.csv` for CH-076. The source is the same census
that feeds DT-031: 7,304 articles, wikitext bytes from prop=info, no article
text stored or read.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/derived/wiki-cycling-pages.csv"
OUT = ROOT / "data/derived/article-lengths.csv"
META = ROOT / "data/derived/article-lengths.meta.json"

rows = list(csv.DictReader(open(SRC, newline="", encoding="utf-8")))
fields = ["pageid", "title", "category", "is_list", "bytes"]
with open(OUT, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in fields})

digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
meta = {
    "id": "DT-099",
    "path": "data/derived/article-lengths.csv",
    "recipe": "scripts/article_length.py",
    "inputs": [{"id": "SRC-020", "path": "data/derived/wiki-cycling-pages.csv"}],
    "output_sha256": digest,
    "rows": len(rows),
    "coverage": {"articles": len(rows)},
    "licence": "CC BY-SA 4.0",
    "rules": [
        "one row per article in the Category:Cycling census, three levels deep",
        "bytes are wikitext bytes from prop=info, not rendered size",
        "the census is a floor because the 1,200-category cap was hit",
    ],
}
META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
print(f"wrote {len(rows)} rows to {OUT.relative_to(ROOT)}; sha256 {digest}")
