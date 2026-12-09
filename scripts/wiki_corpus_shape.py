#!/usr/bin/env python3
"""Shape of the English Wikipedia cycling corpus: concentration curve and size histogram.

Reads data/derived/wiki-cycling-pages.csv (census of 2026-12-09) and writes
data/derived/wiki-cycling-shape.json for CH-023. No article text is read or stored.
"""
import csv
import hashlib
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data/derived/wiki-cycling-pages.csv")
OUT = os.path.join(ROOT, "data/derived/wiki-cycling-shape.json")

rows = list(csv.DictReader(open(SRC)))
sizes = sorted((int(r["bytes"]) for r in rows), reverse=True)
total = sum(sizes)
n = len(sizes)

curve = []
for pct in range(0, 101, 2):
    k = max(1, round(pct / 100 * n))
    curve.append({"pct_pages": pct, "share": round(sum(sizes[:k]) / total * 100, 2)})

bins = [0, 2000, 4000, 8000, 16000, 32000, 64000, 10 ** 9]
labels = ["<2k", "2–4k", "4–8k", "8–16k", "16–32k", "32–64k", "64k+"]
hist = []
for i in range(len(bins) - 1):
    lo, hi = bins[i], bins[i + 1]
    hist.append({"bin": labels[i], "pages": sum(1 for s in sizes if lo <= s < hi)})

lists = sum(1 for r in rows if r["is_list"] == "true")
median = sizes[n // 2] if n % 2 else (sizes[n // 2 - 1] + sizes[n // 2]) / 2
top10 = round(sum(sizes[: max(1, round(n * 0.1))]) / total * 100, 1)

payload = {
    "retrieved": "2026-12-09",
    "licence": "CC BY-SA 4.0",
    "pages": n,
    "lists": lists,
    "bytes": total,
    "median": median,
    "mean": round(total / n),
    "max": sizes[0],
    "top10_share": top10,
    "curve": curve,
    "hist": hist,
}
open(OUT, "w").write(json.dumps(payload, indent=2) + "\n")
meta = {
    "id": "DT-031",
    "name": "English Wikipedia cycling corpus shape",
    "source_id": "SRC-020",
    "licence": "CC BY-SA 4.0",
    "retrieved": "2026-12-09",
    "rows": n,
    "pages": n,
    "sha256": hashlib.sha256(open(OUT, "rb").read()).hexdigest(),
    "source_sha256": hashlib.sha256(open(SRC, "rb").read()).hexdigest(),
    "script": "scripts/wiki_corpus_shape.py",
    "note": "Derived from the 7,304-page census. Bytes are wikitext bytes from prop=info. The census "
            "stopped at a 1,200-category cap, so page totals are a floor.",
}
open(os.path.join(ROOT, "data/derived/wiki-cycling-shape.meta.json"), "w").write(json.dumps(meta, indent=2) + "\n")
print(f"{n} pages, {total/1e6:.1f} MB, median {median}, top10 {top10}%, lists {lists}")
print(hist)
