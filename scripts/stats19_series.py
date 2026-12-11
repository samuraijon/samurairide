#!/usr/bin/env python3
"""Build the STATS19 coverage table, including the recovered 2019-2020 rows.

Reads every held STATS19 CSV: the per-year files (2021-2023) and the two-year
extracts cut from the complete 1979-latest files. Writes one row per table and
year with the row count, the pedal-cycle casualty count where the table is the
casualty table, the file hash and the basis.

Output
  data/derived/stats19-series.csv
  data/derived/stats19-series.meta.json

Run: python3 scripts/stats19_series.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "stats19"
OUT = ROOT / "data" / "derived" / "stats19-series.csv"
META = ROOT / "data" / "derived" / "stats19-series.meta.json"
BASE = "https://data.dft.gov.uk/road-accidents-safety-data"
PER_YEAR = re.compile(r"dft-road-casualty-statistics-(casualty|collision|vehicle)-(\d{4})\.csv$")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def scan(path: Path, table: str, year: str, basis: str, url: str, response_sha: str = "") -> dict:
    rows = pedal = 0
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            rows += 1
            if table == "casualty" and (row.get("casualty_type") or "").strip() == "1":
                pedal += 1
    return {
        "table": table,
        "year": year,
        "rows": rows,
        "pedal_cycle_casualties": pedal if table == "casualty" else "",
        "file": str(path.relative_to(ROOT)),
        "bytes": path.stat().st_size,
        "sha256": sha256(path),
        "basis": basis,
        "source_url": url,
        "response_sha256": response_sha,
    }


def main() -> int:
    out: list[dict] = []

    # Per-year files, 2021 onwards.
    for path in sorted(RAW.glob("dft-road-casualty-statistics-*.csv")):
        m = PER_YEAR.search(path.name)
        if not m:
            continue
        table, year = m.group(1), m.group(2)
        out.append(scan(path, table, year, "per-year file", f"{BASE}/{path.name}"))

    # The complete-file extracts. One file can hold two years, so count each.
    meta_path = RAW / "complete-retrieval.json"
    if meta_path.exists():
        meta = json.loads(meta_path.read_text())
        for table, entry in sorted(meta.items()):
            path = ROOT / entry["extract"]
            if not path.exists():
                continue
            with open(path, encoding="utf-8", errors="replace", newline="") as fh:
                reader = csv.DictReader(fh)
                by_year: dict[str, dict] = {}
                for row in reader:
                    year = (row.get("collision_year") or "").strip()
                    if not year:
                        continue
                    d = by_year.setdefault(year, {"rows": 0, "pedal": 0})
                    d["rows"] += 1
                    if table == "casualty" and (row.get("casualty_type") or "").strip() == "1":
                        d["pedal"] += 1
            for year, d in sorted(by_year.items()):
                out.append({
                    "table": table,
                    "year": year,
                    "rows": d["rows"],
                    "pedal_cycle_casualties": d["pedal"] if table == "casualty" else "",
                    "file": str(path.relative_to(ROOT)),
                    "bytes": path.stat().st_size,
                    "sha256": entry["extract_sha256"],
                    "basis": "complete-file extract",
                    "source_url": entry["url"],
                    "response_sha256": entry["response_sha256"],
                })

    out.sort(key=lambda r: (r["table"], int(r["year"])))
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(out)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    inputs = [{"id": "DS-019", "path": "data/raw/stats19"}]
    if meta_path.exists():
        inputs.append({"id": "DS-025", "path": "data/raw/stats19/complete-retrieval.json",
                       "url": f"{BASE}/dft-road-casualty-statistics-collision-1979-latest-published-year.csv"})
    META.write_text(json.dumps({
        "id": "DT-094",
        "path": "data/derived/stats19-series.csv",
        "recipe": "scripts/stats19_series.py",
        "inputs": inputs,
        "output_sha256": digest,
        "rows": len(out),
        "generated": "2026-12-11",
        "licence": "Open Government Licence v3.0",
        "rules": [
            "one row per table and year",
            "pedal-cycle casualties are casualty_type 1",
            "2019 and 2020 come from the complete 1979-latest file, cut to those years",
            "the response hash of the complete file is recorded beside the extract hash",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    years = sorted({r["year"] for r in out})
    print(f"{len(out)} table-year rows, years {years[0]}-{years[-1]}")
    for table in ("casualty", "collision", "vehicle"):
        got = {r["year"]: int(r["rows"]) for r in out if r["table"] == table}
        print(f"  {table}: " + ", ".join(f"{y}={n:,}" for y, n in sorted(got.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
