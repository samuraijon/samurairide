#!/usr/bin/env python3
"""Recover STATS19 2019 and 2020 from the complete 1979-latest files.

The DfT per-year path starts at 2021. The complete files carry every year from
1979, so 2019 and 2020 are not missing — they sit in a 0.9-1.8 GB file per table.
This recipe streams each complete file once, hashes every byte, keeps only the
2019 and 2020 rows, and writes both to data/raw/stats19/.

The full files are not kept: 4.3 GB would not survive the workspace limit, and
only two years are needed by this project. The hash, byte count and row count of
the whole response are recorded, so the extraction can be checked.

Outputs
  data/raw/stats19/dft-road-casualty-statistics-<table>-2019-2020.csv
  data/raw/stats19/complete-retrieval.json

Run: python3 scripts/ingest_stats19_complete.py [--only collision]
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "stats19"
BASE = "https://data.dft.gov.uk/road-accidents-safety-data"
UA = "cycling-measured/1.0 (handbook data build)"
YEARS = {"2019", "2020"}
TABLES = ("collision", "vehicle", "casualty")
NAME = "dft-road-casualty-statistics-{table}-1979-latest-published-year.csv"


class HashingReader(io.RawIOBase):
    """A read-only stream that hashes every byte it hands out."""

    def __init__(self, fh) -> None:
        self.fh = fh
        self.digest = hashlib.sha256()
        self.bytes = 0

    def readable(self) -> bool:
        return True

    def readinto(self, buffer) -> int:
        data = self.fh.read(len(buffer))
        if not data:
            return 0
        buffer[: len(data)] = data
        self.digest.update(data)
        self.bytes += len(data)
        return len(data)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    only = None
    if "--only" in sys.argv:
        only = sys.argv[sys.argv.index("--only") + 1]
    meta_path = OUT / "complete-retrieval.json"
    meta = json.loads(meta_path.read_text()) if meta_path.exists() else {}

    for table in TABLES:
        if only and table != only:
            continue
        url = f"{BASE}/{NAME.format(table=table)}"
        target = OUT / f"dft-road-casualty-statistics-{table}-2019-2020.csv"
        rows = kept = 0

        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=1800) as response:
            length = response.headers.get("Content-Length", "")
            hashed = HashingReader(response)
            raw = io.BufferedReader(hashed, buffer_size=1 << 20)
            text = io.TextIOWrapper(raw, encoding="utf-8", errors="replace", newline="")
            reader = csv.reader(text)
            header = next(reader)
            if "collision_year" not in header:
                raise SystemExit(f"{table}: no collision_year column")
            field = header.index("collision_year")
            with open(target, "w", encoding="utf-8", newline="") as out:
                writer = csv.writer(out, lineterminator="\r\n")
                writer.writerow(header)
                for row in reader:
                    rows += 1
                    if len(row) > field and row[field].strip() in YEARS:
                        writer.writerow(row)
                        kept += 1
            # Reading to the end is what proves the hash covers the response.
            text.read()

        meta[table] = {
            "url": url,
            "content_length": length,
            "response_sha256": hashed.digest.hexdigest(),
            "response_bytes": hashed.bytes,
            "rows": rows,
            "kept": kept,
            "extract": str(target.relative_to(ROOT)),
            "extract_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
            "extract_bytes": target.stat().st_size,
            "retrieved": "2026-12-11",
        }
        meta_path.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")
        print(
            f"{table}: {rows:,} rows, {kept:,} kept, "
            f"{hashed.bytes:,} bytes read, sha256 {hashed.digest.hexdigest()[:12]}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
