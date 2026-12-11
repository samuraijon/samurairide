#!/usr/bin/env python3
"""Ingest Eco-Counter bike-count data from the official MobiData BW distribution.

Source: MobiData BW, "Gebündelte Daten Eco-Counter Fahrradzählstellen
Baden-Württemberg", Datenlizenz Deutschland Namensnennung 2.0. The annual daily
files carry every counter in the state, with IN/OUT/ALL channels.

The Eco-Counter API itself needs an OAuth token (Eco-Visio); the public
`publicwebpageplus` path returned 404 for the organisation id tried. MobiData BW
is the official open redistribution of the same counter data, so it is the
ingest route. One row per counter-year is committed; the raw .json.gz files stay
in data/raw/ecocounter with their hashes.

Output
  data/derived/ecocounter-daily.csv
  data/derived/ecocounter-daily.meta.json

Run: python3 scripts/ecocounter_ingest.py [--years 2019 2020 2021 2022 2023 2024]
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "ecocounter"
OUT = ROOT / "data" / "derived" / "ecocounter-daily.csv"
META = ROOT / "data" / "derived" / "ecocounter-daily.meta.json"
BASE = "https://mobidata-bw.de/daten/eco-counter/v2/fahrradzaehler_tageswerten_{year}.json.gz"
UA = "cycling-measured/1.0 (handbook data build)"
LICENCE = "Datenlizenz Deutschland - Namensnennung 2.0"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(year: int) -> Path:
    path = RAW / f"fahrradzaehler_tageswerten_{year}.json.gz"
    if path.exists() and path.stat().st_size > 1000:
        return path
    RAW.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(BASE.format(year=year), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as fh:
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            fh.write(block)
    return path


def main() -> int:
    years = [2019, 2020, 2021, 2022, 2023, 2024]
    if "--years" in sys.argv:
        start = sys.argv.index("--years") + 1
        years = [int(y) for y in sys.argv[start:] if y.isdigit()]

    rows: list[dict] = []
    inputs: list[dict] = []
    for year in years:
        path = fetch(year)
        data = json.load(gzip.open(path, "rt", encoding="utf-8"))
        inputs.append({"id": "DS-023", "path": str(path.relative_to(ROOT)),
                       "url": BASE.format(year=year)})
        for site in data:
            channels = [c for c in site.get("channels", []) if (c.get("direction") or "").upper() == "ALL"]
            if not channels:
                continue
            total = sum(int(c.get("counts") or 0) for c in channels)
            days = {str(c.get("iso_timestamp", ""))[:10] for c in channels if c.get("iso_timestamp")}
            rows.append({
                "year": year,
                "counter_site_id": site.get("counter_site_id", ""),
                "counter_site": site.get("counter_site", ""),
                "domain_name": site.get("domain_name", ""),
                "domain_id": site.get("domain_id", ""),
                "latitude": site.get("latitude", ""),
                "longitude": site.get("longitude", ""),
                "days": len(days),
                "total_counts": total,
                "mean_daily": f"{total / len(days):.1f}" if days else "",
                "source_id": "DS-023",
                "licence": LICENCE,
            })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-096",
        "path": "data/derived/ecocounter-daily.csv",
        "recipe": "scripts/ecocounter_ingest.py",
        "inputs": inputs,
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": LICENCE,
        "rules": [
            "one row per counter and year",
            "only the ALL direction is summed, so IN and OUT are not double-counted",
            "a counter with no ALL channel is skipped, not halved",
            "days is the count of distinct daily timestamps with data",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    print(f"{len(rows)} counter-year rows over {len(years)} year(s)")
    for year in years:
        got = [r for r in rows if r["year"] == year]
        print(f"  {year}: {len(got)} counters, {sum(r['total_counts'] for r in got):,} counts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
