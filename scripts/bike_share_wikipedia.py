#!/usr/bin/env python3
"""DT-069: bicycle-sharing systems launched per year, from the Wikipedia list.

Input  data/raw/wikipedia/bike-share-list.json  (page wikitext, CC BY-SA 4.0, DS-010/SRC-035)
Output data/derived/bike-share-launches.csv

The Wikipedia list "List of bicycle-sharing systems" has one row per system, with
a launch year and, for many rows, a "Discontinued" marker. This recipe counts rows
by launch year and splits each year into systems still listed as running and
systems marked discontinued.

It is a list, not a census. A system with no citation and no editor does not
appear, and a dead system is often deleted from the page instead of marked. So the
counts are a floor for every year, and the decline after 2018 is the page's own
record of what closed, not a count of every closure in the world.
"""

from __future__ import annotations

import csv
import hashlib
import json
import pathlib
import re
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/wikipedia/bike-share-list.json"
OUT = ROOT / "data/derived/bike-share-launches.csv"
META = ROOT / "data/derived/bike-share-launches.meta.json"
PAGE = "List of bicycle-sharing systems"
API = (
    "https://en.wikipedia.org/w/api.php?action=parse&page="
    + urllib.parse.quote(PAGE.replace(" ", "_"))
    + "&prop=wikitext&format=json&formatversion=2"
)
LICENCE = "CC BY-SA 4.0 (Wikipedia contributors)"

START_YEAR = 2001
END_YEAR = 2025


def wikitext() -> str:
    if not RAW.exists():
        RAW.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(API, headers={
            "User-Agent": "cycling-measured/1.0 (data handbook; contact via site)"
        })
        with urllib.request.urlopen(request) as response:
            RAW.write_bytes(response.read())
    payload = json.loads(RAW.read_text(encoding="utf-8"))
    return payload["parse"]["wikitext"]


def clean(text: str) -> str:
    text = re.sub(r"<ref[^>]*/>", "", text)
    text = re.sub(r"<ref.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", text)
    text = re.sub(r"\{\{[^}]*\}\}", "", text)
    return text.strip().strip("|").strip()


def launch_year(cell: str) -> int | None:
    # {{dts|format=dmy|2011|3|}} and {{dts|2013}} both occur.
    years = re.findall(r"\{\{\s*dts\s*(?:\|[^|}]*)*\|(\d{4})", cell, re.I)
    if years:
        return int(years[-1])
    plain = re.fullmatch(r"\s*(?:\[\[)?(\d{4})(?:\]\])?\s*", clean(cell))
    if plain:
        return int(plain.group(1))
    return None


def main() -> int:
    text = wikitext()
    chunks = text.split("\n|-\n")[1:]
    rows = [c for c in chunks if "! colspan" not in c and "! width" not in c]
    country = None
    systems: list[dict[str, object]] = []
    no_year = 0

    for chunk in rows:
        head = re.search(r'colspan="2"[^|]*\|\s*([^\n|]+)', chunk)
        if head:
            country = clean(head.group(1))
        cells = [c for c in re.split(r"\n\|(?!\|)", chunk) if c.strip()]
        # Rows under a rowspan country cell carry fewer cells; only the year matters.
        year = None
        for cell in reversed(cells):
            year = launch_year(cell)
            if year:
                break
        if not year:
            no_year += 1
            continue
        closed = bool(re.search(r"\{\{\s*Terminated|\|\s*Discontinued", chunk, re.I))
        systems.append({"country": country or "Unknown", "year": year, "closed": closed})

    by_year: dict[int, Counter[str]] = defaultdict(Counter)
    by_country: Counter[str] = Counter()
    for s in systems:
        by_year[int(s["year"])]["total"] += 1
        by_year[int(s["year"])]["closed"] += 1 if s["closed"] else 0
        by_country[str(s["country"])] += 1

    first = min(int(s["year"]) for s in systems)
    table = []
    for year in range(first, END_YEAR + 1):
        c = by_year.get(year, Counter())
        total = c["total"]
        table.append(
            {
                "year": year,
                "launched": total,
                "closed": c["closed"],
                "running": total - c["closed"],
                "countries": len({
                    s["country"] for s in systems if int(s["year"]) == year
                }),
            }
        )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    raw_digest = hashlib.sha256(RAW.read_bytes()).hexdigest()
    meta = {
        "id": "DT-069",
        "path": "data/derived/bike-share-launches.csv",
        "recipe": "scripts/bike_share_wikipedia.py",
        "inputs": [{"id": "DS-010", "path": "data/raw/wikipedia/bike-share-list.json"}],
        "output_sha256": digest,
        "input_sha256": raw_digest,
        "rows": len(table),
        "licence": LICENCE,
        "generated": "2026-12-11",
        "rules": [
            "one row per row of the Wikipedia list table; launch year from {{dts}} or a plain year",
            "closed = the row carries {{Terminated|Discontinued}} or the word discontinued",
            "rows with no readable launch year are counted and left out, never guessed",
            "a year with no row is written as zero; the list is not a census",
        ],
        "coverage": {
            "rows_in_table": len(rows),
            "charted_from": first,
            "rows_with_year": len(systems),
            "rows_without_year": no_year,
            "countries": len(by_country),
            "closed_total": sum(1 for s in systems if s["closed"]),
            "first_year": min(int(s["year"]) for s in systems),
            "last_year": max(int(s["year"]) for s in systems),
            "top_countries": by_country.most_common(12),
        },
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"{len(systems)} systems with a year, {no_year} without; "
          f"{len(by_country)} countries; {meta['coverage']['closed_total']} marked closed")
    for row in table:
        if row["launched"]:
            print(f"  {row['year']}  launched {row['launched']:>3}  of which closed {row['closed']:>3}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
