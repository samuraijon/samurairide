#!/usr/bin/env python3
"""Phase 1 — inventory and validate the Tier 0 data already held.

The brief asks for the Tier 0 ingest "in full". This script does not copy the
raw data into git (it is 2 GB and gitignored); it records what is held, proves
the bytes with a hash, and counts the rows and columns a chart could use. A
source that is not held is a row with status `missing` and a written reason,
never a silent omission.

Covered: Korf UCI results, the Janssens deposit (results, course data, GPX
archive), Bike Book, the STATS19 series, OSM EuroVelo extracts, the team
universe and the route archive. Blocked sources are recorded at the end.

Outputs
  data/derived/tier0-inventory.csv   one row per held file or directory
  data/derived/tier0-inventory.meta.json

Run: python3 scripts/ingest_tier0.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "derived" / "tier0-inventory.csv"
META = ROOT / "data" / "derived" / "tier0-inventory.meta.json"
STATS_BASE = "https://data.dft.gov.uk/road-accidents-safety-data"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def csv_shape(path: Path) -> tuple[int, int, str]:
    with open(path, encoding="utf-8", errors="replace", newline="") as fh:
        header = fh.readline().strip()
        rows = sum(1 for _ in fh)
    return rows, len(next(csv.reader([header]))), header


def dir_shape(path: Path, sample: int = 250) -> tuple[int, int, str]:
    files = [p for p in path.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    keys: set[str] = set()
    for p in files[:sample]:
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(obj, dict):
            keys.update(obj.keys())
            for v in obj.values():
                if isinstance(v, dict):
                    keys.update(f"{k}.*" for k in v.keys())
    return len(files), size, ";".join(sorted(keys))


def file_row(dataset: str, rid: str, rel: str, kind: str, note: str, url: str = "") -> dict:
    path = ROOT / rel
    row = {
        "dataset": dataset,
        "register_id": rid,
        "path": rel,
        "kind": kind,
        "url": url,
        "files": 0,
        "bytes": 0,
        "sha256": "",
        "rows": "",
        "columns": "",
        "header": "",
        "status": "missing",
        "note": note,
    }
    if not path.exists():
        return row
    if kind == "directory":
        files, size, keys = dir_shape(path)
        row.update(files=files, bytes=size, sha256="", columns=len(keys.split(";")) if keys else 0,
                   header=keys[:400], status="present-directory")
        return row
    if kind == "zip":
        with zipfile.ZipFile(path) as z:
            names = z.namelist()
        row.update(files=len(names), bytes=path.stat().st_size, sha256=sha256(path),
                   rows=len(names), columns=1, header="zip members", status="present-zip")
        return row
    rows, columns, header = csv_shape(path)
    row.update(files=1, bytes=path.stat().st_size, sha256=sha256(path), rows=rows,
               columns=columns, header=header[:400], status="present")
    return row


def missing_row(dataset: str, rid: str, rel: str, note: str, url: str = "") -> dict:
    return {
        "dataset": dataset, "register_id": rid, "path": rel, "kind": "missing",
        "url": url, "files": 0, "bytes": 0, "sha256": "", "rows": "", "columns": "",
        "header": "", "status": "missing", "note": note,
    }


def main() -> int:
    rows: list[dict] = []

    rows.append(file_row(
        "Korf 2023 — UCI race results 2010-2020", "DS-006",
        "data/raw/uci/results_2021_10_08.csv", "file",
        "4.4 M rows over every UCI discipline; 3.3 M ranked road placements 2010-2020",
        "https://doi.org/10.17632/mkzht8948x.2",
    ))
    rows.append(file_row(
        "Janssens 2023 — race results 2017-2023", "DS-003",
        "data/raw/ugent/race_results_2017_2023.csv", "file",
        "One row per rider-race; 8,094 editions in DT-003",
        "https://doi.org/10.6084/m9.figshare.24566542",
    ))
    rows.append(file_row(
        "Janssens 2023 — structured course data", "DS-004",
        "data/raw/ugent/structured_course_data.csv", "file",
        "Course shape and surface fields joined to DT-003",
        "https://doi.org/10.6084/m9.figshare.24566542",
    ))
    rows.append(file_row(
        "Janssens 2023 — GPX route archive", "DS-005",
        "data/raw/ugent/gpx_files.zip", "zip",
        "8,092 GPX members; the route archive behind DT-017 and DT-081",
        "https://doi.org/10.6084/m9.figshare.24566542",
    ))
    rows.append(file_row(
        "Bike Book (Bike Index) model catalogue", "DS-007",
        "data/raw/bikebook/vehicle_models", "directory",
        "80,413 JSON model files; geometry, price and component fields per size",
        "https://github.com/bikeindex/bikebook",
    ))
    rows.append(file_row(
        "OSM EuroVelo route extracts", "DS-004",
        "data/raw/osm-eurovelo", "directory",
        "OSM route relations and parts behind the EuroVelo charts",
        "https://www.openstreetmap.org",
    ))
    registry = ROOT / "data" / "derived" / "team-registry.csv"
    rows.append(file_row(
        "Team universe — registry", "DT-031",
        "data/derived/team-registry.csv", "file",
        "72 team ids; built from the UCI and kit sources, not a new retrieval",
    ))

    stats = sorted((ROOT / "data" / "raw" / "stats19").glob("dft-road-casualty-statistics-*.csv"))
    for path in stats:
        m = re.match(r"dft-road-casualty-statistics-(casualty|collision|vehicle)-(\d{4})\.csv", path.name)
        table, year = (m.group(1), m.group(2)) if m else ("table", "")
        rows.append(file_row(
            f"STATS19 {year} — {table}", "DS-019", f"data/raw/stats19/{path.name}", "file",
            f"DfT casualty statistics, {table} table, {year}",
            f"{STATS_BASE}/{path.name}",
        ))
    if not stats:
        rows.append(missing_row("STATS19 series", "DS-019", "data/raw/stats19", "No STATS19 CSV held", STATS_BASE))

    rows.append(missing_row(
        "GoldenCheetah OpenData — full deposit", "SRC-027", "data/raw/goldencheetah",
        "Full 107 GB deposit is not held. One 300,448-activity shard was read for DT-040, not kept.",
        "https://huggingface.co/datasets/GoldenCheetah/opendata-test",
    ))
    rows.append(missing_row(
        "Eco-Counter / EuroVelo usage barometer", "", "data/raw/eco-counter",
        "No open bulk export. The EuroVelo Data Hub publishes a summary, not per-counter rows. Needs an owner request.",
        "https://pro.ecovelodatahub.org/",
    ))
    rows.append(missing_row(
        "GBFS bike-share feeds", "", "data/raw/gbfs",
        "Live feeds only; no open historical archive. A snapshot would be one day, not a time series. Not ingested.",
        "https://github.com/MobilityData/gbfs",
    ))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = ["dataset", "register_id", "path", "kind", "url", "files", "bytes", "sha256",
              "rows", "columns", "header", "status", "note"]
    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        w.writeheader()
        w.writerows(rows)

    present = [r for r in rows if r["status"].startswith("present")]
    missing = [r for r in rows if r["status"] == "missing"]
    digest = sha256(OUT)
    inputs = [{"id": r["register_id"] or "tier0", "path": r["path"], "url": r["url"]}
              for r in rows if r["status"].startswith("present") and r["kind"] != "directory"]
    meta = {
        "id": "DT-090",
        "path": "data/derived/tier0-inventory.csv",
        "recipe": "scripts/ingest_tier0.py",
        "inputs": inputs,
        "output_sha256": digest,
        "rows": len(rows),
        "generated": "2026-12-11",
        "licence": "Mixed: CC BY 4.0 (Korf, Janssens), CC BY-SA 4.0 (Bike Book), OGL v3.0 (STATS19), ODbL (OSM), CC0 (GoldenCheetah)",
        "rules": [
            "one row per raw file or top-level directory",
            "rows counts data rows, not the header",
            "missing sources are rows, never omissions",
            "hashes are recomputed from the bytes on disk",
        ],
    }
    META.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")

    print(f"{len(rows)} dataset row(s): {len(present)} present, {len(missing)} missing")
    for r in rows:
        print(f"  {r['status']:<17} {r['dataset'][:62]:<62} {r['rows'] or ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
