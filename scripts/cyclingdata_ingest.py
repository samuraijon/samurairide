#!/usr/bin/env python3
"""Convert the cyclingdata R package data to a committed CSV table.

Input  data/raw/cyclingdata/cyclingdata-master/data/cyclingdata.rda
       (cyclingdata 0.2.0, Jens Lemb, MIT; copy at will-ball/cyclingdata)
Output data/derived/cyclingdata-stages.csv   (DT-108)
       data/derived/cyclingdata-stages.meta.json
       data/raw/cyclingdata/cyclingdata.csv  (same rows, gitignored)

The package stores the data frame `cyclingdata`: 11,125 stages, 1903-2024,
18 columns. The R `date` column is a Date stored as days since 1970-01-01;
this recipe converts it to ISO YYYY-MM-DD and writes `year` and `stage_num`
as integers. No value is imputed or changed.

Run: /tmp/pqvenv/bin/python scripts/cyclingdata_ingest.py
     (needs the `rdata` and `pandas` packages)
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd
import rdata

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/cyclingdata/cyclingdata-master/data/cyclingdata.rda"
RAW_CSV = ROOT / "data/raw/cyclingdata/cyclingdata.csv"
OUT = ROOT / "data/derived/cyclingdata-stages.csv"
META = ROOT / "data/derived/cyclingdata-stages.meta.json"

COLUMNS = [
    "race", "year", "stage", "stage_id", "stage_num", "stage_type", "date",
    "departure", "arrival", "parcours_type", "distance", "vertical_meters",
    "profile_score", "startlist_quality", "avg_speed_winner", "won_how",
    "win_type", "km_solo",
]


def main() -> int:
    obj = rdata.read_rda(str(RAW))
    df = obj["cyclingdata"].copy()
    if list(df.columns) != COLUMNS:
        raise SystemExit(f"unexpected columns: {list(df.columns)}")
    df["year"] = df["year"].astype("Int64")
    df["stage_num"] = df["stage_num"].astype("Int64")
    df["date"] = pd.to_datetime(df["date"], unit="D", origin="1970-01-01").dt.strftime("%Y-%m-%d")
    # A few `stage` values carry embedded newlines from the source page. Collapse
    # every run of whitespace to one space so the CSV has one line per row.
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
    # Keep empty cells empty; write integers without a trailing .0.
    for col in ("year", "stage_num"):
        df[col] = df[col].astype("Int64")
    df.to_csv(OUT, index=False, lineterminator="\r\n")
    df.to_csv(RAW_CSV, index=False, lineterminator="\r\n")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-108",
        "path": "data/derived/cyclingdata-stages.csv",
        "recipe": "scripts/cyclingdata_ingest.py",
        "inputs": [
            {"id": "SRC-053", "path": "https://github.com/will-ball/cyclingdata"},
            {"id": "DS-030", "path": "data/raw/cyclingdata/cyclingdata-master/data/cyclingdata.rda"},
        ],
        "output_sha256": digest,
        "rows": len(df),
        "licence": "MIT (cyclingdata package); published facts",
        "generated": "2026-12-18",
        "rules": [
            "one row per stage in the cyclingdata 0.2.0 package data frame",
            "R Date converted from days since 1970-01-01 to ISO YYYY-MM-DD",
            "year and stage_num written as integers; no value imputed or changed",
            "embedded newlines and repeated whitespace in text fields collapsed to single spaces",
            "stage characteristics only: the package carries no rider-level result rows",
        ],
        "coverage": {
            "rows": len(df),
            "columns": len(df.columns),
            "years": [int(df["year"].min()), int(df["year"].max())],
            "distinct_years": int(df["year"].nunique()),
            "races": int(df["race"].nunique()),
            "race_names": sorted(df["race"].dropna().unique().tolist()),
            "stage_types": {str(k): int(v) for k, v in df["stage_type"].value_counts(dropna=False).items()},
            "missing": {c: int(df[c].isna().sum()) for c in df.columns},
        },
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.name}: {len(df):,} rows x {len(df.columns)} columns, sha256 {digest}")
    print(f"years {meta['coverage']['years']}, races {meta['coverage']['races']}, dates {df['date'].min()} to {df['date'].max()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
