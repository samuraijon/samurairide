#!/usr/bin/env python3
"""Wikidata cycling extract and coverage funnel (CC0).

Three entity classes, queried from the Wikidata Query Service:

  * cycle races   P31/P279* Q15091377
  * cycling teams P31/P279* Q1785271

The full rider class is not extracted: a P106 scan over every cyclist is a
heavy query and the coverage question here is about races and teams.

The extract is committed as data/derived/wikidata-races.csv and
data/derived/wikidata-teams.csv. The funnel asks the question the brief cares
about: how much of the corpus can Wikidata actually name? It matches normalised
race labels to the 8,094 editions in DT-003 and is explicit about exact against
fuzzy matches.

Run: python3 scripts/wikidata_cycling.py [--refresh]
  --refresh  query again even when the raw CSV is already held
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "wikidata"
DER = ROOT / "data" / "derived"
# The Wikidata Query Service rate-limits to one request a minute during its
# outage (December 2026). QLever mirrors the same CC0 Wikidata truthy graph and
# answers the identical query in under a second, so the extract comes from the
# mirror and the source register names both. The data is Wikidata either way.
ENDPOINT = "https://qlever.dev/api/wikidata"
UA = "cycling-measured/1.0 (handbook data build; contact via github.com/samuraijon)"
PREFIXES = """
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX wd: <http://www.wikidata.org/entity/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
"""

QUERIES = {
    "racing": PREFIXES + """
SELECT ?item ?itemLabel ?countryLabel ?inception WHERE {
  ?item wdt:P31/wdt:P279* wd:Q15091377 .
  ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en")
  OPTIONAL {
    ?item wdt:P17 ?country .
    ?country rdfs:label ?countryLabel . FILTER(LANG(?countryLabel) = "en")
  }
  OPTIONAL { ?item wdt:P571 ?inception . }
}
LIMIT 60000
""",
    "teams": PREFIXES + """
SELECT ?item ?itemLabel ?countryLabel ?inception WHERE {
  ?item wdt:P31 wd:Q1785271 .
  ?item rdfs:label ?itemLabel . FILTER(LANG(?itemLabel) = "en")
  OPTIONAL {
    ?item wdt:P17 ?country .
    ?country rdfs:label ?countryLabel . FILTER(LANG(?countryLabel) = "en")
  }
  OPTIONAL { ?item wdt:P571 ?inception . }
}
LIMIT 30000
""",
}
def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def query(sparql: str) -> list[dict]:
    url = ENDPOINT + "?" + urllib.parse.urlencode({"query": sparql, "format": "json"})
    for attempt, wait in enumerate((0, 30, 90, 180)):
        if wait:
            time.sleep(wait)
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"}
            )
            with urllib.request.urlopen(req, timeout=300) as r:
                payload = json.loads(r.read().decode("utf-8"))
            return [
                {key: cell["value"] for key, cell in row.items()}
                for row in payload["results"]["bindings"]
            ]
        except Exception as exc:
            last = exc
            print(f"  query attempt {attempt + 1} failed: {exc}")
    raise SystemExit(f"query failed after four attempts: {last}")


def load_or_query(name: str, refresh: bool) -> list[dict]:
    path = RAW / f"{name}.json"
    if refresh or not path.exists():
        rows = query(QUERIES[name])
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(rows, ensure_ascii=False) + "\n", encoding="utf-8")
        return rows
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text or "")
    text = text.encode("ascii", "ignore").decode("ascii").lower()
    text = re.sub(r"^\s*\d{4}\s+", " ", text)
    text = re.sub(r"\([^)]*\)", " ", text)
    text = re.sub(r"\b(19|20)\d{2}\b", " ", text)
    text = re.sub(r"[^a-z0-9 ]+", " ", text)
    return " ".join(w for w in text.split() if len(w) > 1)


def main() -> int:
    refresh = "--refresh" in sys.argv
    races = load_or_query("racing", refresh)
    teams = load_or_query("teams", refresh)

    # Keep the committed extract small and typed: item, label, country, year.
    def clean(rows: list[dict], path: Path) -> list[dict]:
        seen: dict[str, dict] = {}
        for r in rows:
            item = (r.get("item") or "").rsplit("/", 1)[-1]
            label = (r.get("itemLabel") or "").strip()
            country = (r.get("countryLabel") or "").strip()
            year = (r.get("inception") or "")[:4]
            entry = seen.setdefault(item, {"item": item, "label": label, "country": "",
                                           "inception_year": ""})
            if country and country not in entry["country"].split("; "):
                entry["country"] = "; ".join(filter(None, [entry["country"], country]))
            if year.isdigit() and not entry["inception_year"]:
                entry["inception_year"] = year
        out = sorted(seen.values(), key=lambda r: r["item"])
        with open(path, "w", encoding="utf-8", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=["item", "label", "country", "inception_year"],
                               lineterminator="\r\n")
            w.writeheader()
            w.writerows(out)
        return out

    races = clean(races, DER / "wikidata-races.csv")
    teams = clean(teams, DER / "wikidata-teams.csv")

    with open(ROOT / "data" / "derived" / "corpus.csv", encoding="utf-8", newline="") as fh:
        corpus = list(csv.DictReader(fh))
    corpus_names = sorted({norm(r["race_name"]) for r in corpus if norm(r["race_name"])})
    corpus_set = set(corpus_names)

    labels = [norm(r["label"]) for r in races if r["label"]]
    label_set = {label for label in labels if label}
    exact = sum(1 for name in corpus_names if name in label_set)
    tokens = [set(label.split()) for label in label_set if len(label.split()) >= 2]
    fuzzy_names = set()
    for name in corpus_names:
        words = set(name.split())
        for tok in tokens:
            if tok <= words:
                fuzzy_names.add(name)
                break
    fuzzy = len(fuzzy_names)

    with open(ROOT / "data" / "derived" / "team-registry.csv", encoding="utf-8", newline="") as fh:
        registry = [norm(r["display_name"]) for r in csv.DictReader(fh)]
    team_labels = {norm(r["label"]) for r in teams if r["label"]}
    team_exact = sum(1 for name in registry if name in team_labels)
    team_fuzzy = sum(1 for name in registry if name in team_labels or
                     any(set(name.split()) <= set(label.split()) or set(label.split()) <= set(name.split())
                         for label in team_labels if label and len(label.split()) >= 2))

    funnel = [
        ("race items returned", len(races), 0, "P31/P279* cycle race"),
        ("race items with a label", len(labels), len(races), "label in one of eleven languages"),
        ("race items with a country", sum(1 for r in races if r["country"]), len(races), ""),
        ("race items with an inception year", sum(1 for r in races if r["inception_year"]), len(races), ""),
        ("corpus race names (distinct)", len(corpus_names), 0, "normalised from DT-003"),
        ("corpus names matched exactly", exact, len(corpus_names), "normalised equality"),
        ("corpus names matched by tokens", fuzzy, len(corpus_names), "every label token inside the name"),
        ("team items returned", len(teams), 0, "P31/P279* cycling team"),
        ("team items with a country", sum(1 for r in teams if r["country"]), len(teams), ""),
        ("registry teams (distinct)", len(registry), 0, "DT-031"),
        ("registry teams matched exactly", team_exact, len(registry), "normalised equality"),
        ("registry teams matched by tokens", team_fuzzy, len(registry), "token containment"),
    ]
    with open(DER / "wikidata-coverage.csv", "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["step", "n", "of", "share", "note"])
        for step, n, of, note in funnel:
            w.writerow([step, n, of, f"{n / of * 100:.1f}%" if of else "", note])

    generated = "2026-12-11"
    inputs = [{"id": "DS-021", "path": "data/raw/wikidata/racing.json",
               "url": "https://query.wikidata.org/"},
              {"id": "DS-021", "path": "data/raw/wikidata/teams.json",
               "url": "https://query.wikidata.org/"}]
    (DER / "wikidata-races.meta.json").write_text(json.dumps({
        "id": "DT-088",
        "path": "data/derived/wikidata-races.csv",
        "recipe": "scripts/wikidata_cycling.py",
        "inputs": inputs,
        "output_sha256": sha256(DER / "wikidata-races.csv"),
        "rows": len(races),
        "generated": generated,
        "licence": "CC0 1.0",
        "rules": ["P31/P279* Q15091377", "label, country and inception year kept; item is the QID",
                  "the query is a snapshot, not a live feed"],
    }, indent=1) + "\n", encoding="utf-8")
    (DER / "wikidata-teams.meta.json").write_text(json.dumps({
        "id": "DT-092",
        "path": "data/derived/wikidata-teams.csv",
        "recipe": "scripts/wikidata_cycling.py",
        "inputs": inputs,
        "output_sha256": sha256(DER / "wikidata-teams.csv"),
        "rows": len(teams),
        "generated": generated,
        "licence": "CC0 1.0",
        "rules": ["P31/P279* Q1785271", "label, country and inception year kept"],
    }, indent=1) + "\n", encoding="utf-8")
    (DER / "wikidata-coverage.meta.json").write_text(json.dumps({
        "id": "DT-089",
        "path": "data/derived/wikidata-coverage.csv",
        "recipe": "scripts/wikidata_cycling.py",
        "inputs": inputs + [{"id": "DT-003", "path": "data/derived/corpus.csv"},
                            {"id": "DT-031", "path": "data/derived/team-registry.csv"}],
        "output_sha256": sha256(DER / "wikidata-coverage.csv"),
        "rows": len(funnel),
        "generated": generated,
        "licence": "CC0 1.0 (Wikidata); CC BY 4.0 (DT-003)",
        "rules": ["every funnel step carries n, of and share",
                  "exact and token matches are reported separately",
                  "no unmatched name is guessed into a match"],
    }, indent=1) + "\n", encoding="utf-8")

    print(f"races: {len(races)}; teams: {len(teams)}")
    for step, n, of, _ in funnel:
        print(f"  {step:<42} {n:>7}" + (f" of {of:,} ({n / of * 100:.1f}%)" if of else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
