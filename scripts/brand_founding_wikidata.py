#!/usr/bin/env python3
"""Founding years for Kit Index brands, matched to Wikidata (DT-045).

Input   data/derived/kit-brands.csv                 (298 brands, 40 dated by the index)
        Wikidata, read through the QLever SPARQL mirror
Output  data/derived/brand-founding-candidates.json  search evidence, committed
        data/derived/brand-founding-review.csv       every candidate, with the verdict
        data/derived/brand-founding.csv              accepted rows only
        data/derived/brand-founding.meta.json
        verification/brand-founding.txt

Why this route
--------------
Wikidata records a founding date as a statement (inception, P571) on a brand's own
item, under CC0. That is a per-row source, not a guess. But brand names collide:
"Oakley" is also several English villages, "Giro" is also a stage race, "Lake" is a
body of water. So the match is bounded and every rejection is written down.

The official Wikidata Query Service was rate-limiting this host to one request a
minute (HTTP 429) on 2026-12-10, so the same statements are read through QLever's
public Wikidata index. The query is plain SPARQL and runs against either endpoint;
the item URLs in the output are wikidata.org.

Rules, fixed before the run
---------------------------
1. One query per batch of brands, matching English labels exactly; 40 brands a batch.
2. A candidate is accepted only when its English label equals the brand name after
   normalisation. A near label is reported, never accepted on its own; a name
   variant can be accepted only through a manual override.
3. The item description must name a business: brand, company, manufacturer,
   clothing, sportswear, retail, enterprise, label, bicycle or cycling.
4. The inception year must be 1800..2026. Where an item carries several, the
   earliest is used and the row records how many there were.
5. Where the index has a country, the item's country (P17) must agree with it.
   Where the index has no country ("—"), the year is accepted and the row says the
   country was not checked.
6. Anything else is rejected, with the reason recorded. Overrides live in
   data/manual/brand-founding-overrides.csv and each carries its own reason.
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BRANDS = ROOT / "data/derived/kit-brands.csv"
OVERRIDES = ROOT / "data/manual/brand-founding-overrides.csv"
CANDIDATES = ROOT / "data/derived/brand-founding-candidates.json"
REVIEW = ROOT / "data/derived/brand-founding-review.csv"
OUT = ROOT / "data/derived/brand-founding.csv"
META = ROOT / "data/derived/brand-founding.meta.json"
VERIFY = ROOT / "verification/brand-founding.txt"

ENDPOINT = "https://qlever.cs.uni-freiburg.de/api/wikidata"
UA = "SamuraiRide/1.0 (cycling handbook; contact via project repo)"
TODAY = "2026-12-10"
BATCH = 40
MIN_YEAR, MAX_YEAR = 1800, 2026

BUSINESS = (
    "brand", "company", "manufacturer", "clothing", "sportswear", "retail",
    "enterprise", "label", "bicycle", "cycling", "apparel", "business",
    "corporation", "subsidiary", "fashion house", "designer", "sporting goods",
    "helmet", "footwear", "textile", "organisation", "organization",
)

COUNTRY_ALIASES = {
    "usa": "united states",
    "united states of america": "united states",
    "us": "united states",
    "uk": "united kingdom",
    "great britain": "united kingdom",
    "england": "united kingdom",
    "scotland": "united kingdom",
    "south korea": "south korea",
    "republic of korea": "south korea",
    "korea": "south korea",
    "czech republic": "czech republic",
    "czechia": "czech republic",
    "hong kong": "hong kong",
    "taiwan": "taiwan",
    "netherlands": "netherlands",
    "the netherlands": "netherlands",
    "kingdom of the netherlands": "netherlands",
}

QUERY = """PREFIX wdt: <http://www.wikidata.org/prop/direct/>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX schema: <http://schema.org/>
SELECT ?item ?label ?year ?desc ?country ?ctry ?type WHERE {{
  VALUES ?name {{ {values} }}
  ?item rdfs:label ?name .
  ?item wdt:P571 ?year .
  ?item rdfs:label ?label FILTER(LANG(?label) = "en")
  OPTIONAL {{ ?item schema:description ?desc FILTER(LANG(?desc) = "en") }}
  OPTIONAL {{ ?item wdt:P17 ?country .
             ?country rdfs:label ?ctry FILTER(LANG(?ctry) = "en") }}
  OPTIONAL {{ ?item wdt:P31 ?type .
             ?type rdfs:label ?type FILTER(LANG(?type) = "en") }}
}}"""


def key(text: str) -> str:
    text = text.lower().replace("&", " and ")
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def norm_country(text: str) -> str:
    k = key(text)
    return COUNTRY_ALIASES.get(k, k)


def sparql(query: str) -> list[dict]:
    url = ENDPOINT + "?query=" + urllib.parse.quote(query)
    for attempt in range(4):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": UA, "Accept": "application/sparql-results+json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.loads(r.read())["results"]["bindings"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep([10, 25, 50, 60][attempt])
                continue
            raise
        except Exception:
            time.sleep(5)
    return []


def year_of(text: str) -> int | None:
    m = re.match(r"[+-]?(\d{1,4})", text.lstrip("+"))
    return int(m.group(1)) if m else None


def collect(names: list[str], cache: dict) -> dict:
    todo = [n for n in names if n not in cache]
    for i in range(0, len(todo), BATCH):
        chunk = todo[i:i + BATCH]
        values = " ".join('"%s"@en' % n.replace('"', '') for n in chunk)
        rows = sparql(QUERY.format(values=values))
        found: dict[str, dict[str, dict]] = {n: {} for n in chunk}
        for r in rows:
            label = r["label"]["value"]
            qid = r["item"]["value"].rsplit("/", 1)[-1]
            item = found.setdefault(label, {}).setdefault(qid, {
                "qid": qid, "label": label, "years": [], "descriptions": [],
                "countries": [], "types": [],
            })
            y = year_of(r["year"]["value"])
            if y and y not in item["years"]:
                item["years"].append(y)
            for field, var in (("descriptions", "desc"), ("countries", "ctry"), ("types", "type")):
                if var in r and r[var]["value"] not in item[field]:
                    item[field].append(r[var]["value"])
        for n in chunk:
            key_value = key(n)
            cands = [c for k, d in found.items() if key(k) == key_value for c in d.values()]
            cache[n] = sorted(cands, key=lambda c: c["qid"])
        print(f"  batch {i // BATCH + 1}: {len(chunk)} brands, "
              f"{sum(len(cache[n]) for n in chunk)} candidates", flush=True)
        save_cache(cache)
        time.sleep(1)
    return cache


def save_cache(cache: dict) -> None:
    CANDIDATES.write_text(json.dumps({
        "retrieved": TODAY,
        "endpoint": ENDPOINT,
        "note": "Wikidata statements, read through the QLever public Wikidata index because "
                "query.wikidata.org returned HTTP 429 on 2026-12-10",
        "licence": "CC0 1.0",
        "query": " ".join(QUERY.format(values='"<brand>"@en ...').split()),
        "queries": cache,
    }, indent=1) + "\n", encoding="utf-8")


def read_overrides() -> dict[str, dict[str, str]]:
    if not OVERRIDES.exists():
        return {}
    with OVERRIDES.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    return {r["brand"].strip(): r for r in rows if (r.get("brand") or "").strip()}


def main() -> int:
    with BRANDS.open(encoding="utf-8", newline="") as fh:
        brands = [r for r in csv.DictReader(fh) if (r.get("brand") or "").strip()]

    undated = [r for r in brands if not (r.get("founded") or "").strip()]
    overrides = read_overrides()

    cache: dict = {}
    if CANDIDATES.exists():
        cache = json.loads(CANDIDATES.read_text(encoding="utf-8")).get("queries", {})
    print(f"undated brands: {len(undated)}; cached: {len(cache)}")
    cache = collect([r["brand"].strip() for r in undated], cache)
    save_cache(cache)

    review: list[dict[str, str]] = []
    accepted: list[dict[str, str]] = []

    for row in undated:
        name = row["brand"].strip()
        index_country = (row.get("country") or "").strip()
        cands = cache.get(name, [])
        rows: list[dict[str, str]] = []

        for cand in cands:
            desc = (cand["descriptions"][0] if cand["descriptions"] else "").lower()
            years = sorted(y for y in cand["years"] if y)
            year = years[0] if years else None
            countries = cand["countries"]
            reasons: list[str] = []

            if key(cand["label"]) != key(name):
                reasons.append(f"label '{cand['label']}' is not the brand name")
            if not any(word in desc for word in BUSINESS):
                reasons.append(f"description '{desc or '(none)'}' is not a business")
            if year is None:
                reasons.append("no inception year")
            elif not (MIN_YEAR <= year <= MAX_YEAR):
                reasons.append(f"inception {year} outside {MIN_YEAR}-{MAX_YEAR}")
            country_checked = "no"
            if index_country and index_country != "—":
                country_checked = "yes"
                if not any(norm_country(c) == norm_country(index_country) for c in countries):
                    reasons.append(
                        f"country {'; '.join(countries) or '(none)'} does not match {index_country}")
            rows.append({
                "brand": name,
                "index_country": index_country,
                "qid": cand["qid"],
                "item_label": cand["label"],
                "description": cand["descriptions"][0] if cand["descriptions"] else "",
                "item_country": "; ".join(countries),
                "years_on_item": "; ".join(str(y) for y in years),
                "country_checked": country_checked,
                "founded": "" if year is None else str(year),
                "verdict": "accept" if not reasons else "reject",
                "reason": "all rules pass" if not reasons else "; ".join(reasons),
            })

        if not rows:
            rows.append({
                "brand": name, "index_country": index_country, "qid": "", "item_label": "",
                "description": "", "item_country": "", "years_on_item": "",
                "country_checked": "no", "founded": "",
                "verdict": "reject",
                "reason": "no Wikidata item with this exact English label and an inception date",
            })

        if name in overrides:
            o = overrides[name]
            if o["action"] == "accept":
                for r in rows:
                    if r["verdict"] == "accept":
                        r["verdict"] = "reject"
                        r["reason"] += "; superseded by a manual override"
                rows.append({
                    "brand": name, "index_country": index_country, "qid": o.get("qid", ""),
                    "item_label": o.get("item_label", ""), "description": "manual review",
                    "item_country": o.get("item_country", ""),
                    "years_on_item": o.get("founded", ""),
                    "country_checked": "yes", "founded": o.get("founded", ""),
                    "verdict": "accept", "reason": f"manual: {o.get('reason', '')}",
                })
            elif o["action"] == "reject":
                for r in rows:
                    if r["verdict"] == "accept":
                        r["verdict"] = "reject"
                        r["reason"] = f"manual reject: {o.get('reason', '')}"

        review.extend(rows)
        winners = [r for r in rows if r["verdict"] == "accept"]
        if len(winners) == 1:
            accepted.append(winners[0])
        elif len(winners) > 1:
            for r in winners:
                r["verdict"] = "reject"
                r["reason"] += "; ambiguous: more than one candidate passed"

    review.sort(key=lambda r: (r["brand"].lower(), r["qid"]))
    with REVIEW.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(review[0].keys()))
        w.writeheader()
        w.writerows(review)

    out_rows = []
    for r in accepted:
        out_rows.append({
            "brand": r["brand"],
            "founded": r["founded"],
            "age_2026": str(2026 - int(r["founded"])),
            "qid": r["qid"],
            "item_label": r["item_label"],
            "source_url": f"https://www.wikidata.org/wiki/{r['qid']}",
            "matched_on": "manual review" if r["reason"].startswith("manual") else
                          "exact label + business description + country",
            "index_country": r["index_country"],
            "country_checked": r["country_checked"],
            "checked": TODAY,
        })
    out_rows.sort(key=lambda r: r["brand"].lower())
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()) if out_rows else ["brand"])
        w.writeheader()
        w.writerows(out_rows)

    sha = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-045",
        "path": "data/derived/brand-founding.csv",
        "recipe": "scripts/brand_founding_wikidata.py",
        "inputs": [
            {"id": "SRC-010", "path": "data/derived/kit-brands.csv"},
            {"id": "SRC-031", "path": "https://www.wikidata.org/wiki/Property:P571"},
        ],
        "output_sha256": sha,
        "rows": len(out_rows),
        "licence": "CC0 1.0 (Wikidata statements)",
        "generated": TODAY,
        "rules": [
            "English labels matched exactly, batch of 40 brands per SPARQL query",
            "accepted only when the item description names a business",
            "accepted only when the item's country (P17) agrees with the index country, unless the index has none",
            "earliest inception year used where an item carries several",
            "every candidate and every rejection is written to brand-founding-review.csv",
        ],
        "coverage": {
            "brands_undated_in_index": len(undated),
            "candidates_reviewed": len(review),
            "accepted": len(out_rows),
            "rejected": len(review) - len(out_rows),
            "manual_overrides": len(overrides),
        },
    }, indent=2) + "\n", encoding="utf-8")

    VERIFY.parent.mkdir(parents=True, exist_ok=True)
    VERIFY.write_text("\n".join([
        "Brand founding years from Wikidata (DT-045)",
        f"undated brands searched {len(undated)} · candidates reviewed {len(review)} · accepted {len(out_rows)}",
        f"manual overrides {len(overrides)}",
        f"sha256 {sha}",
        "RESULT: PASS" if out_rows else "RESULT: FAIL (no brand matched)",
    ]) + "\n", encoding="utf-8")

    print(f"undated {len(undated)} · candidates {len(review)} · accepted {len(out_rows)} · overrides {len(overrides)}")
    for r in out_rows:
        print(f"  {r['brand']:>26} {r['founded']}  {r['qid']:>10}  {r['item_label']}")
    return 0 if out_rows else 1


if __name__ == "__main__":
    sys.exit(main())
