#!/usr/bin/env python3
"""Fetch the per-year STATS19 series (2021-2023), all three tables.

The site held only the 2023 casualty and collision tables. The DfT endpoint
serves one CSV per year per table from 2021. (2019 and 2020 return 404 at this
path; those years sit in the older DfT bundle and are recorded as a gap.) This
script fetches the full per-file series so the ingest states its coverage
instead of a single year.

Files land in data/raw/stats19/ (gitignored). The ingest records their size,
hash and row count; `make fetch` can restore them from the URLs in
data/derived/tier0-inventory.meta.json.

Run: python3 scripts/fetch_stats19_series.py
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "stats19"
BASE = "https://data.dft.gov.uk/road-accidents-safety-data"
YEARS = range(2021, 2024)
TABLES = ("casualty", "collision", "vehicle")
UA = "cycling-measured/1.0 (handbook data build)"


def fetch(url: str, path: Path) -> str:
    if path.exists() and path.stat().st_size > 1_000_000:
        return "present"
    tmp = path.with_suffix(".part")
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=240) as r, open(tmp, "wb") as fh:
            while True:
                block = r.read(1 << 20)
                if not block:
                    break
                fh.write(block)
        if tmp.stat().st_size < 1_000_000:
            tmp.unlink()
            return "too-small"
        tmp.replace(path)
        return "downloaded"
    except Exception as exc:  # network is optional; the ingest records the gap
        if tmp.exists():
            tmp.unlink()
        print(f"  FAIL {url}: {exc}")
        return "failed"


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    ok = failed = 0
    for year in YEARS:
        for table in TABLES:
            name = f"dft-road-casualty-statistics-{table}-{year}.csv"
            url = f"{BASE}/{name}"
            state = fetch(url, OUT / name)
            print(f"{state:<10} {name}")
            if state in ("downloaded", "present"):
                ok += 1
            else:
                failed += 1
    print(f"{ok} file(s) held, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
