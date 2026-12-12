#!/usr/bin/env python3
"""Count Wikipedia articles about cyclists by language edition.

Query: Wikidata Query Service, 2026-12-12:
  ?item wdt:P106 wd:Q2309784 (occupation cyclist)
  ?article schema:about ?item ; schema:isPartOf ?wiki
  filter to *.wikipedia.org
  group by wiki

Output: data/derived/wikipedia-cyclists-by-language.csv
"""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "derived" / "wikidata-cyclist-languages.raw.json"
OUT = ROOT / "data" / "derived" / "wikipedia-cyclists-by-language.csv"
META = ROOT / "data" / "derived" / "wikipedia-cyclists-by-language.meta.json"
QUERY = """SELECT ?lang (COUNT(DISTINCT ?item) AS ?count) WHERE {
  ?item wdt:P106 wd:Q2309784 .
  ?article schema:about ?item ; schema:isPartOf ?wiki .
  FILTER(CONTAINS(STR(?wiki), ".wikipedia.org"))
  BIND(REPLACE(STR(?wiki), "https://", "") AS ?lang)
} GROUP BY ?lang ORDER BY DESC(?count) LIMIT 25"""


def fetch() -> dict:
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode(
        {"query": QUERY, "format": "json"}
    )
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "cycling-measured/1.0 (samuraijon@users.noreply.github.com)",
            "Accept": "application/sparql-results+json",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    RAW.write_text(json.dumps(payload, indent=1) + "\n")
    return payload


def main() -> int:
    payload = json.loads(RAW.read_text(encoding="utf-8")) if RAW.exists() else fetch()
    rows = []
    for binding in payload["results"]["bindings"]:
        lang = binding["lang"]["value"].replace(".wikipedia.org/", "")
        rows.append({"lang": lang, "articles": int(binding["count"]["value"])})
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=["lang", "articles"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-104",
        "path": "data/derived/wikipedia-cyclists-by-language.csv",
        "recipe": "scripts/wikidata_cyclist_languages.py",
        "inputs": [{"id": "SRC-044", "path": "data/derived/wikidata-cyclist-languages.raw.json"}],
        "output_sha256": digest,
        "rows": len(rows),
        "coverage": {"languages": len(rows)},
        "licence": "CC0 1.0",
        "rules": [
            "counts Wikipedia articles about people with occupation cyclist (Q2309784)",
            "one article per item and language",
            "not a count of all cycling articles",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n")
    print(f"wrote {len(rows)} rows; sha256 {digest}")
    for row in rows[:12]:
        print(row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
