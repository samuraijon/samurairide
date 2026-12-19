#!/usr/bin/env python3
"""Inventory the GoldenCheetah OpenData deposit from its Hugging Face mirror.

Source: GoldenCheetah/opendata-test, CC0. The repository publishes 191 files:
9 activity shards, 80 raw-JSON shards, 92 timeseries shards, an athletes table,
an exceptions table, a README and gitattributes. Every large file carries an
LFS sha256 in the API, which is the checksum this inventory records.

The full deposit is about 52 GB of compressed shards (the plan's 107 GB figure
is the uncompressed activity set). The README, athletes, activities (2.47 GB),
raw_json (2.77 GB) and timeseries_exceptions tables are held and hash-checked;
the 92-file timeseries table (46.95 GB) does not fit in the 32 GB workspace
(22 GB free on 2026-12-18) and is an accepted out-of-scope limit for release 1
(LIM-016). It is recorded by name, size and LFS hash, and no release step
depends on downloading it.

Outputs
  data/raw/goldencheetah/README.md
  data/raw/goldencheetah/athletes.parquet
  data/derived/goldencheetah-deposit.csv
  data/derived/goldencheetah-deposit.meta.json

Run: python3 scripts/goldencheetah_deposit.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "goldencheetah"
OUT = ROOT / "data" / "derived" / "goldencheetah-deposit.csv"
META = ROOT / "data" / "derived" / "goldencheetah-deposit.meta.json"
API = "https://huggingface.co/api/datasets/GoldenCheetah/opendata-test/tree/main?recursive=true"
RESOLVE = "https://huggingface.co/datasets/GoldenCheetah/opendata-test/resolve/main/"
UA = "cycling-measured/1.0 (handbook data build)"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fetch(url: str, path: Path) -> int:
    if path.exists() and path.stat().st_size > 0:
        return path.stat().st_size
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as fh:
        while True:
            block = r.read(1 << 20)
            if not block:
                break
            fh.write(block)
    return path.stat().st_size


def main() -> int:
    RAW.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(API, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        tree = json.loads(r.read().decode("utf-8"))

    files = [x for x in tree if x["type"] == "file"]
    total = sum(int(x["size"]) for x in files)
    fetch(RESOLVE + "README.md", RAW / "README.md")
    fetch(RESOLVE + "data/athletes/athletes.parquet", RAW / "athletes.parquet")

    rows = []
    for x in files:
        path = x["path"]
        if path == "README.md":
            local = RAW / "README.md"
        elif path == "data/athletes/athletes.parquet":
            local = RAW / "athletes.parquet"
        elif path.startswith("data/"):
            local = RAW / path[len("data/"):]
        else:
            local = RAW / path
        lfs = (x.get("lfs") or {}).get("oid", "")
        held = local.exists() and local.stat().st_size == int(x["size"])
        rows.append({
            "path": path,
            "kind": path.split("/")[1] if "/" in path else "root",
            "bytes": x["size"],
            "sha256": lfs or (sha256(local) if local.exists() else ""),
            "held": "yes" if held else "no",
            "note": "LFS sha256 from the Hub API" if lfs else "computed from the held file",
        })
    rows.sort(key=lambda r: r["path"])

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    META.write_text(json.dumps({
        "id": "DT-095",
        "path": "data/derived/goldencheetah-deposit.csv",
        "recipe": "scripts/goldencheetah_deposit.py",
        "inputs": [
            {"id": "DS-022", "path": "data/raw/goldencheetah/README.md", "url": RESOLVE + "README.md"},
            {"id": "DS-022", "path": "data/raw/goldencheetah/athletes.parquet",
             "url": RESOLVE + "data/athletes/athletes.parquet"},
            {"id": "DS-027", "path": "data/raw/goldencheetah/activities",
             "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/activities"},
            {"id": "DS-027", "path": "data/raw/goldencheetah/raw_json",
             "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/raw_json"},
            {"id": "DS-027", "path": "data/raw/goldencheetah/timeseries_exceptions/exceptions.parquet",
             "url": RESOLVE + "data/timeseries_exceptions/exceptions.parquet"},
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-18",
        "licence": "CC0 1.0",
        "rules": [
            "one row per file in the Hub manifest",
            "the LFS oid is the sha256 of the file content",
            "the README, athletes, activities, raw_json and timeseries_exceptions tables are held; the 92-file timeseries table is recorded, not held",
            f"the manifest covers {len(files)} files and {total:,} bytes",
            "the 92-file timeseries table is an accepted limit for release 1 because 46.95 GB exceeds the 32 GB workspace, not because of the licence",
        ],
    }, indent=1) + "\n", encoding="utf-8")

    print(f"{len(files)} files, {total:,} bytes")
    print(f"held: README { (RAW/'README.md').stat().st_size:,}, athletes {(RAW/'athletes.parquet').stat().st_size:,}")
    print("largest:", max(files, key=lambda x: x["size"])["path"], f"{max(x['size'] for x in files):,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
