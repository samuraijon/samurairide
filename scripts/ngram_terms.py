#!/usr/bin/env python3
"""
ngram_terms.py - DT-048: seven cycling words in English printed books, 1900-2019.

Source: Google Books Ngram Viewer, corpus en-2019, CC BY 3.0 Unported.
  https://books.google.com/ngrams/json?content=...&year_start=1900&year_end=2019
  &corpus=en-2019&smoothing=0&case_insensitive=true

The term list is frozen in docs/analysis/ngram-terms.md BEFORE this fetch, as
PLAN-GRAPHS section 5 requires. It is not edited by this script.

Case-insensitive queries return one series per case variant plus an "(All)" sum.
Only "(All)" is used, so the series is the word whatever its capitalisation.

The value is the term's share of all words printed that year; multiplying by one
million gives appearances per million words. It is a share, not a count.

Writes data/derived/ngram-cycling.csv, a payload for the chart and a verification
note. The raw response is cached under data/raw/ngram/ and not committed.

Run: python3 scripts/ngram_terms.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import pathlib
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
DERIVED = ROOT / "data" / "derived"
CACHE = ROOT / "data" / "raw" / "ngram"
CACHE_FILE = CACHE / "en-2019-cycling.json"
OUT = DERIVED / "ngram-cycling.csv"

TERMS = ["velocipede", "bicycle", "bike", "cycling", "cyclist", "bicycling", "bicyclist"]
YEAR_START, YEAR_END = 1900, 2019
CORPUS = "en-2019"
URL = "https://books.google.com/ngrams/json"


def fetch() -> list:
    if CACHE_FILE.exists():
        return json.loads(CACHE_FILE.read_text(encoding="utf8"))
    query = urllib.parse.urlencode(
        {
            "content": ",".join(TERMS),
            "year_start": YEAR_START,
            "year_end": YEAR_END,
            "corpus": CORPUS,
            "smoothing": 0,
            "case_insensitive": "true",
        }
    )
    req = urllib.request.Request(f"{URL}?{query}", headers={"User-Agent": "cycling-measured/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf8"))
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(json.dumps(payload), encoding="utf8")
    return payload


def main() -> int:
    raw = fetch()
    series = {}
    for item in raw:
        name = item["ngram"]
        if not name.endswith("(All)"):
            continue
        term = name.rsplit(" (All)", 1)[0].strip().lower()
        series[term] = [round(v * 1_000_000, 4) for v in item["timeseries"]]

    missing = [t for t in TERMS if t not in series]
    if missing:
        print(f"missing series: {missing}")

    years = list(range(YEAR_START, YEAR_END + 1))
    rows = []
    for term in TERMS:
        if term not in series:
            continue
        for year, value in zip(years, series[term]):
            rows.append({"term": term, "year": year, "per_million": value})

    with OUT.open("w", encoding="utf8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["term", "year", "per_million"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    def crossover(a: str, b: str):
        """First year a stays above b for good, and the year they cross."""
        sa, sb = series.get(a), series.get(b)
        if not sa or not sb:
            return None
        last_above = None
        for i, (va, vb) in enumerate(zip(sa, sb)):
            if va > vb:
                last_above = i
        if last_above is None:
            return None
        # Walk back to the first year of the final run above.
        first = last_above
        while first > 0 and sa[first - 1] > sb[first - 1]:
            first -= 1
        return {"first_year_above": YEAR_START + first, "year": YEAR_START + last_above}

    summary = {
        "id": "DT-048",
        "terms": [t for t in TERMS if t in series],
        "missing": missing,
        "years": {"start": YEAR_START, "end": YEAR_END, "points": len(years)},
        "corpus": CORPUS,
        "smoothing": 0,
        "unit": "appearances per million words",
        "series": {t: series[t] for t in TERMS if t in series},
        "crossovers": {
            "bike_above_bicycle": crossover("bike", "bicycle"),
            "cyclist_above_bicyclist": crossover("cyclist", "bicyclist"),
            "bicycle_peak_year": YEAR_START + series["bicycle"].index(max(series["bicycle"])),
            "bike_peak_year": YEAR_START + series["bike"].index(max(series["bike"])),
        },
    }
    (DERIVED / "ngram-cycling.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf8")

    meta = {
        "id": "DT-048",
        "path": "data/derived/ngram-cycling.csv",
        "recipe": "scripts/ngram_terms.py",
        "inputs": [{"id": "SRC-033", "path": "https://books.google.com/ngrams/datasets"}],
        "output_sha256": digest,
        "rows": len(rows),
        "licence": "CC BY 3.0 Unported",
        "generated": "2026-12-10",
        "rules": [
            "term list frozen in docs/analysis/ngram-terms.md before the fetch",
            "case-insensitive query; only the (All) series is used",
            "corpus en-2019, 1900-2019, smoothing 0",
            "value is the share of all words in that year, times one million",
        ],
        "coverage": {
            "terms": len(summary["terms"]),
            "terms_missing": len(missing),
            "years": len(years),
            "values": len(rows),
        },
    }
    (DERIVED / "ngram-cycling.meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf8")

    lines = [
        "DT-048 seven cycling words in Google Books - verification",
        f"generated {meta['generated']}",
        f"rows {len(rows)}",
        f"sha256 {digest}",
        f"corpus {CORPUS}, {YEAR_START}-{YEAR_END}, smoothing 0, case-insensitive (All)",
        f"terms {len(summary['terms'])}; missing {len(missing)}",
    ]
    for term in summary["terms"]:
        s = series[term]
        peak = YEAR_START + s.index(max(s))
        lines.append(f"{term:<12} 1900 {s[0]:>7.2f}  2019 {s[-1]:>7.2f}  peak {max(s):>7.2f} in {peak}")
    for name, value in summary["crossovers"].items():
        lines.append(f"{name}: {value}")
    lines.append("RESULT: PASS" if len(rows) == len(summary["terms"]) * len(years) else "RESULT: FAIL")
    (ROOT / "verification" / "ngram-cycling.txt").write_text("\n".join(lines) + "\n", encoding="utf8")

    print(f"wrote {len(rows)} rows, sha256 {digest[:16]}...")
    for term in summary["terms"]:
        s = series[term]
        print(f"  {term:<12} 1900 {s[0]:>7.2f}  2019 {s[-1]:>7.2f}  peak {max(s):>7.2f} in {YEAR_START + s.index(max(s))}")
    print("  crossovers", summary["crossovers"])
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
