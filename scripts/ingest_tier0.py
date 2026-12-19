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


def blob_row(dataset: str, rid: str, rel: str, note: str, url: str = "") -> dict:
    row = missing_row(dataset, rid, rel, note, url)
    path = ROOT / rel
    if path.exists():
        row.update(kind="blob", files=1, bytes=path.stat().st_size,
                   sha256=sha256(path), status="present")
    return row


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
        if "2019-2020" in path.name:
            continue
        m = re.match(r"dft-road-casualty-statistics-(casualty|collision|vehicle)-(\d{4})\.csv", path.name)
        table, year = (m.group(1), m.group(2)) if m else ("table", "")
        rows.append(file_row(
            f"STATS19 {year} — {table}", "DS-019", f"data/raw/stats19/{path.name}", "file",
            f"DfT casualty statistics, {table} table, {year}",
            f"{STATS_BASE}/{path.name}",
        ))
    if not stats:
        rows.append(missing_row("STATS19 series", "DS-019", "data/raw/stats19", "No STATS19 CSV held", STATS_BASE))

    # 2019 and 2020, cut from the complete 1979-latest file. The full response
    # hash is in data/raw/stats19/complete-retrieval.json and in DT-094.
    complete_meta = ROOT / "data" / "raw" / "stats19" / "complete-retrieval.json"
    if complete_meta.exists():
        for table in ("collision", "vehicle", "casualty"):
            rel = f"data/raw/stats19/dft-road-casualty-statistics-{table}-2019-2020.csv"
            path = ROOT / rel
            if not path.exists():
                continue
            entry = json.loads(complete_meta.read_text()).get(table, {})
            row = file_row(
                f"STATS19 2019-2020 — {table}", "DS-025", rel, "file",
                f"{entry.get('kept', '')} rows cut from the complete 1979-latest file; "
                f"whole response sha256 {entry.get('response_sha256', '')[:12]}",
                entry.get("url", ""),
            )
            rows.append(row)

    # GoldenCheetah: manifest, the two small files, and the tables that fit the
    # workspace. The activities, raw_json and timeseries_exceptions tables are
    # held and hash-checked against the manifest; the 46.95 GB timeseries table
    # does not fit the 32 GB workspace and is an accepted limit for release 1.
    for rel, label, note, url in (
        ("data/raw/goldencheetah/README.md", "GoldenCheetah OpenData — README", "Deposit description, CC0",
         "https://huggingface.co/datasets/GoldenCheetah/opendata-test/resolve/main/README.md"),
        ("data/raw/goldencheetah/athletes.parquet", "GoldenCheetah OpenData — athletes table", "6,613 athletes per the README; parquet held and hashed",
         "https://huggingface.co/datasets/GoldenCheetah/opendata-test/resolve/main/data/athletes/athletes.parquet"),
    ):
        rows.append(blob_row(label, "DS-022", rel, note, url))
    deposit = ROOT / "data" / "derived" / "goldencheetah-deposit.csv"
    if deposit.exists():
        with open(deposit, encoding="utf-8", newline="") as fh:
            manifest = list(csv.DictReader(fh))
        rows.append({
            "dataset": "GoldenCheetah OpenData — full manifest", "register_id": "DT-095",
            "path": "data/derived/goldencheetah-deposit.csv", "kind": "manifest",
            "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test",
            "files": len(manifest), "bytes": sum(int(x["bytes"]) for x in manifest),
            "sha256": sha256(deposit), "rows": len(manifest), "columns": 5,
            "header": "path;kind;bytes;sha256;held", "status": "present-manifest",
            "note": "Every file with its size and LFS sha256; the README, athletes, activities, raw_json and timeseries_exceptions tables are held",
        })
        for group, label in (
            ("activities", "activities table"),
            ("raw_json", "raw_json table"),
            ("timeseries_exceptions", "timeseries_exceptions table"),
        ):
            members = [m for m in manifest if m["path"].startswith(f"data/{group}/")]
            if not members:
                continue
            held = 0
            total_bytes = 0
            bad: list[str] = []
            for m in members:
                local = ROOT / "data" / "raw" / "goldencheetah" / m["path"][len("data/"):]
                if local.exists():
                    held += 1
                    total_bytes += local.stat().st_size
                    if sha256(local) != m["sha256"]:
                        bad.append(m["path"])
            single = len(members) == 1
            rel_path = (
                f"data/raw/goldencheetah/{members[0]['path'][len('data/'):]}" if single
                else f"data/raw/goldencheetah/{group}"
            )
            url = f"https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/{group}"
            if held == len(members) and not bad:
                rows.append({
                    "dataset": f"GoldenCheetah OpenData — {label}", "register_id": "DS-027",
                    "path": rel_path, "kind": "file" if single else "directory",
                    "url": url, "files": len(members), "bytes": total_bytes,
                    "sha256": members[0]["sha256"] if single else "",
                    "rows": "", "columns": 0, "header": "",
                    "status": "present" if single else "present-directory",
                    "note": f"{len(members)} file(s); every file sha256 matches the LFS sha256 in DT-095",
                })
            else:
                rows.append(missing_row(
                    f"GoldenCheetah OpenData — {label}", "DS-027", rel_path,
                    f"{held} of {len(members)} files held; {len(bad)} hash mismatch; "
                    "the manifest DT-095 holds every file name, size and LFS sha256",
                    url,
                ))
        ts = [m for m in manifest if m["path"].startswith("data/timeseries/")]
        rows.append({
            "dataset": "GoldenCheetah OpenData — timeseries table", "register_id": "SRC-027",
            "path": "data/raw/goldencheetah/timeseries", "kind": "missing",
            "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/timeseries",
            "files": len(ts), "bytes": sum(int(m["bytes"]) for m in ts),
            "sha256": "", "rows": "", "columns": 0, "header": "", "status": "missing",
            "note": f"{sum(int(m['bytes']) for m in ts) / 1e9:.2f} GB of {len(ts)} parquet shards, "
                    "larger than this 32 GB workspace (22 GB free on 2026-12-18); accepted "
                    "out-of-scope limit for release 1 (LIM-016); the activities, raw_json and "
                    "timeseries_exceptions tables are held and release charts use them; no "
                    "release step depends on the remaining 92 files. The manifest DT-095 holds "
                    "every file name, size and LFS sha256.",
        })
    else:
        rows.append(missing_row(
            "GoldenCheetah OpenData — activities, raw_json and timeseries_exceptions tables",
            "DS-027", "data/raw/goldencheetah", "Manifest DT-095 not present",
            "https://huggingface.co/datasets/GoldenCheetah/opendata-test",
        ))

    # Eco-Counter, via the official MobiData BW annual distribution.
    eco = sorted((ROOT / "data" / "raw" / "ecocounter").glob("*.json.gz"))
    for path in eco:
        year = re.search(r"_(\d{4})", path.name)
        rows.append(blob_row(
            f"Eco-Counter daily counts {year.group(1) if year else ''}", "DS-023",
            f"data/raw/ecocounter/{path.name}",
            "MobiData BW annual daily file, Dl-de/by-2-0; parsed to DT-096",
            f"https://mobidata-bw.de/daten/eco-counter/v2/{path.name}",
        ))
    if not eco:
        rows.append(missing_row("Eco-Counter daily counts", "DS-023", "data/raw/ecocounter",
                                "No annual file held", "https://mobidata-bw.de/dataset/eco-counter-fahrradzahler"))

    # GBFS: one snapshot per system, not a time series.
    gbfs = sorted((ROOT / "data" / "raw" / "gbfs").glob("*.json"))
    for path in gbfs:
        label = "feed discovery" if path.name.endswith("-gbfs.json") else "station information"
        rows.append(blob_row(
            f"GBFS snapshot — {path.name.split('-')[0]} {label}", "DS-024",
            f"data/raw/gbfs/{path.name}",
            "One retrieval of an official GBFS feed; no historical archive exists",
            "https://github.com/MobilityData/gbfs/blob/master/systems.csv",
        ))
    if not gbfs:
        rows.append(missing_row("GBFS snapshot", "DS-024", "data/raw/gbfs",
                                "No feed held", "https://github.com/MobilityData/gbfs"))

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
        "generated": "2026-12-18",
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
