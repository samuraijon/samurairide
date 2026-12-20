#!/usr/bin/env python3
"""Stream the GoldenCheetah timeseries table and keep a compact long-ride summary.

The full timeseries table is 92 parquet shards, 46,950,388,626 bytes (46.95 GB),
which does not fit this workspace. This recipe never stores the whole table: it
downloads one shard at a time into the gitignored ``tmp/`` directory, verifies
its size and SHA-256 against DT-095, streams it row group by row group, writes a
small per-shard summary, and deletes the raw shard. Only the derived table is
kept.

Output
  DT-119  data/derived/goldencheetah-activity-work.csv
          One row per activity whose recorded power reaches at least 3,000 kJ.
  data/derived/goldencheetah-activity-work.meta.json

Method
  - Samples are streamed in recorded order. dt is the difference in ``time_s``
    from the previous sample of the same activity, clamped to 0-5 s. The first
    sample of an activity contributes no interval.
  - Work is the integral of power over dt: sum(power_w * dt) / 1000 kJ.
  - early bucket: samples while work before the sample is below 1,000 kJ.
  - late bucket: samples while work before the sample is at least 3,000 kJ.
  - Bucket power is time-weighted mean power. power_change_pct is
    (late - early) / early * 100, so negative means power fell late in the ride.
  - Rows with total work >= 3,000 kJ are kept. No activity is imputed.

Requires: pyarrow, numpy and curl (network fetch). Inputs are DS-027, SRC-027
and DT-095; the source is CC0 (GoldenCheetah OpenData).

Run:
  python3 scripts/goldencheetah_timeseries.py --all --workers 3
  python3 scripts/goldencheetah_timeseries.py --merge-only
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/derived/goldencheetah-deposit.csv"
OUT = ROOT / "data/derived/goldencheetah-activity-work.csv"
META = ROOT / "data/derived/goldencheetah-activity-work.meta.json"
REGISTER = ROOT / "data/register.csv"
TMP = ROOT / "tmp/goldencheetah-timeseries"
RAW_DIR = TMP / "raw"
SUM_DIR = TMP / "summary"
BASE_URL = "https://huggingface.co/datasets/GoldenCheetah/opendata-test/resolve/main/"
DAY = "2026-12-20"
WORK_THRESHOLD_KJ = 3000.0
EARLY_THRESHOLD_KJ = 1000.0
LATE_THRESHOLD_KJ = 3000.0
SUMMARY_COLUMNS = [
    "athlete_id", "activity_id", "n_samples", "n_power", "power_coverage_pct",
    "duration_s", "distance_m", "work_kj", "early_time_s", "early_power_w",
    "late_time_s", "late_power_w", "power_change_pct",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def load_parts() -> list[dict]:
    with MANIFEST.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh))
    parts = []
    for row in rows:
        if row.get("kind") != "timeseries":
            continue
        name = Path(row["path"]).name
        index = int(name.split("-")[-1].split(".")[0])
        parts.append({
            "index": index,
            "name": name,
            "path": row["path"],
            "bytes": int(row["bytes"]),
            "sha256": row["sha256"],
            "url": BASE_URL + row["path"],
        })
    parts.sort(key=lambda p: p["index"])
    if len(parts) != 92:
        raise SystemExit(f"expected 92 timeseries shards in DT-095, found {len(parts)}")
    return parts


def fetch_shard(part: dict) -> Path:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    dest = RAW_DIR / part["name"]
    if dest.exists() and dest.stat().st_size == part["bytes"] and sha256_file(dest) == part["sha256"]:
        return dest
    partial = RAW_DIR / (part["name"] + ".part")
    if partial.exists():
        partial.unlink()
    cmd = [
        "curl", "--fail", "--location", "--silent", "--show-error",
        "--retry", "5", "--retry-delay", "3", "--retry-all-errors",
        "--output", str(partial), part["url"],
    ]
    print(f"fetch {part['name']} ({part['bytes'] / 1e6:.1f} MB)", flush=True)
    subprocess.run(cmd, check=True)
    size = partial.stat().st_size
    if size != part["bytes"]:
        raise RuntimeError(f"{part['name']}: size {size} != manifest {part['bytes']}")
    digest = sha256_file(partial)
    if digest != part["sha256"]:
        raise RuntimeError(f"{part['name']}: sha256 {digest} != manifest {part['sha256']}")
    partial.replace(dest)
    return dest


def summarize_shard(raw: Path) -> tuple[list[dict], dict]:
    """Stream one shard and return (long-ride rows, counts)."""
    parquet = pq.ParquetFile(raw)
    cols = ["athlete_id", "activity_id", "time_s", "power_w", "distance_m"]
    acts: dict[tuple[str, str], dict] = {}
    current = None
    total_rows = 0

    for rg in range(parquet.num_row_groups):
        tbl = parquet.read_row_group(rg, columns=cols)
        n = tbl.num_rows
        total_rows += n
        a = tbl.column("athlete_id")
        b = tbl.column("activity_id")
        ts = tbl.column("time_s").to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
        ps = tbl.column("power_w").to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
        ds = tbl.column("distance_m").to_numpy(zero_copy_only=False).astype(np.float64, copy=False)
        if n > 1:
            chg = pc.or_(
                pc.not_equal(a.slice(1), a.slice(0, n - 1)),
                pc.not_equal(b.slice(1), b.slice(0, n - 1)),
            )
            bounds = [0] + (np.flatnonzero(chg.to_numpy(zero_copy_only=False)) + 1).tolist() + [n]
        else:
            bounds = [0, n]

        for i in range(len(bounds) - 1):
            s, e = bounds[i], bounds[i + 1]
            key = (a[s].as_py(), b[s].as_py())
            if current != key:
                current = key
                st = acts.get(key)
                if st is None:
                    st = acts[key] = {
                        "n": 0, "n_power": 0,
                        "dur_min": np.inf, "dur_max": -np.inf,
                        "dist_max": -np.inf, "work": 0.0,
                        "early_pt_sum": 0.0, "early_t": 0.0,
                        "late_pt_sum": 0.0, "late_t": 0.0,
                        "last_t": None,
                    }
            tsg = ts[s:e]
            psg = ps[s:e]
            dsg = ds[s:e]
            valid = np.isfinite(tsg) & np.isfinite(psg)
            dt = np.zeros(e - s)
            if e - s > 1:
                delta = np.diff(tsg)
                delta = np.where(np.isfinite(delta), delta, 0.0)
                dt[1:] = np.clip(delta, 0.0, 5.0)
            # An activity can cross a row-group boundary; add the interval from
            # the last sample of the previous row group.
            if st["n"] and st["last_t"] is not None and np.isfinite(tsg[0]):
                first_dt = tsg[0] - st["last_t"]
                if np.isfinite(first_dt):
                    dt[0] = min(max(first_dt, 0.0), 5.0)
            dw = np.where(valid, psg * dt / 1000.0, 0.0)
            before = st["work"] + np.concatenate(([0.0], np.cumsum(dw[:-1])))
            early = valid & (before < EARLY_THRESHOLD_KJ)
            late = valid & (before >= LATE_THRESHOLD_KJ)

            st["n"] += e - s
            st["n_power"] += int(valid.sum())
            finite_t = tsg[np.isfinite(tsg)]
            if finite_t.size:
                st["dur_min"] = min(st["dur_min"], float(finite_t.min()))
                st["dur_max"] = max(st["dur_max"], float(finite_t.max()))
                st["last_t"] = float(finite_t[-1])
            finite_d = dsg[np.isfinite(dsg)]
            if finite_d.size:
                st["dist_max"] = max(st["dist_max"], float(finite_d.max()))
            st["work"] += float(dw.sum())
            st["early_pt_sum"] += float((psg[early] * dt[early]).sum())
            st["early_t"] += float(dt[early].sum())
            st["late_pt_sum"] += float((psg[late] * dt[late]).sum())
            st["late_t"] += float(dt[late].sum())

    rows: list[dict] = []
    for (athlete_id, activity_id), st in acts.items():
        if st["work"] < WORK_THRESHOLD_KJ or st["n"] == 0:
            continue
        early_power = st["early_pt_sum"] / st["early_t"] if st["early_t"] > 0 else None
        late_power = st["late_pt_sum"] / st["late_t"] if st["late_t"] > 0 else None
        change = None
        if early_power and early_power > 0 and late_power is not None:
            change = (late_power - early_power) / early_power * 100.0
        rows.append({
            "athlete_id": athlete_id,
            "activity_id": activity_id,
            "n_samples": st["n"],
            "n_power": st["n_power"],
            "power_coverage_pct": round(100.0 * st["n_power"] / st["n"], 1),
            "duration_s": round(st["dur_max"] - st["dur_min"], 1) if st["dur_max"] >= st["dur_min"] else "",
            "distance_m": round(st["dist_max"], 1) if st["dist_max"] > -np.inf else "",
            "work_kj": round(st["work"], 1),
            "early_time_s": round(st["early_t"], 1),
            "early_power_w": round(early_power, 1) if early_power is not None else "",
            "late_time_s": round(st["late_t"], 1),
            "late_power_w": round(late_power, 1) if late_power is not None else "",
            "power_change_pct": round(change, 1) if change is not None else "",
        })

    rows.sort(key=lambda r: (r["athlete_id"], r["activity_id"]))
    counts = {
        "index": int(raw.name.split("-")[-1].split(".")[0]),
        "timeseries_rows": total_rows,
        "activities": len(acts),
        "work_ge_3000kj": len(rows),
        "work_ge_3000kj_late_ge_600s": sum(1 for r in rows if r["late_time_s"] >= 600),
        "work_ge_3000kj_power_cov_ge_95": sum(1 for r in rows if r["power_coverage_pct"] >= 95.0),
        "work_ge_3000kj_complete": sum(
            1 for r in rows
            if r["late_time_s"] >= 600
            and r["early_time_s"] >= 600
            and r["power_coverage_pct"] >= 95.0
            and r["power_change_pct"] != ""
        ),
    }
    return rows, counts


def write_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=SUMMARY_COLUMNS, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    tmp.replace(path)


def process_one(part: dict) -> dict:
    t0 = time.time()
    SUM_DIR.mkdir(parents=True, exist_ok=True)
    out = SUM_DIR / (part["name"].replace(".parquet", ".csv"))
    stats_path = SUM_DIR / (part["name"].replace(".parquet", ".json"))
    if out.exists() and stats_path.exists():
        return {"index": part["index"], "status": "skipped", "seconds": 0.0}
    raw = fetch_shard(part)
    rows, counts = summarize_shard(raw)
    write_rows(out, rows)
    stats_path.write_text(json.dumps(counts, indent=1) + "\n", encoding="utf-8")
    raw.unlink()
    counts["status"] = "done"
    counts["seconds"] = round(time.time() - t0, 1)
    print(
        f"done {part['name']}: {counts['activities']:,} activities, "
        f"{counts['work_ge_3000kj']:,} >= 3,000 kJ in {counts['seconds']} s",
        flush=True,
    )
    return counts


def merge(parts: list[dict]) -> int:
    rows: list[dict] = []
    shard_stats: list[dict] = []
    for part in parts:
        out = SUM_DIR / (part["name"].replace(".parquet", ".csv"))
        stats_path = SUM_DIR / (part["name"].replace(".parquet", ".json"))
        if not out.exists() or not stats_path.exists():
            raise SystemExit(f"missing summary for {part['name']}; run --all first")
        with out.open(encoding="utf-8", newline="") as fh:
            rows.extend(csv.DictReader(fh))
        shard_stats.append(json.loads(stats_path.read_text(encoding="utf-8")))
    rows.sort(key=lambda r: (r["athlete_id"], r["activity_id"]))
    write_rows(OUT, rows)
    digest = sha256_file(OUT)
    coverage = {
        "shards": len(parts),
        "timeseries_rows": sum(s["timeseries_rows"] for s in shard_stats),
        "activities_with_samples": sum(s["activities"] for s in shard_stats),
        "work_ge_3000kj": len(rows),
        "work_ge_3000kj_late_ge_600s": sum(s["work_ge_3000kj_late_ge_600s"] for s in shard_stats),
        "work_ge_3000kj_power_cov_ge_95": sum(s["work_ge_3000kj_power_cov_ge_95"] for s in shard_stats),
        "work_ge_3000kj_complete": sum(s["work_ge_3000kj_complete"] for s in shard_stats),
        "athletes": len({r["athlete_id"] for r in rows}),
    }
    meta = {
        "id": "DT-119",
        "path": "data/derived/goldencheetah-activity-work.csv",
        "recipe": "scripts/goldencheetah_timeseries.py",
        "inputs": [
            {
                "id": "DT-095",
                "path": "data/derived/goldencheetah-deposit.csv",
                "url": "https://huggingface.co/api/datasets/GoldenCheetah/opendata-test/tree/main?recursive=true",
            },
            {
                "id": "DS-027",
                "path": "data/timeseries/part-*.parquet (streamed shard by shard; not held)",
                "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/timeseries",
            },
        ],
        "output_sha256": digest,
        "rows": len(rows),
        "generated": DAY,
        "licence": "CC0 (GoldenCheetah OpenData)",
        "rules": [
            "one row per activity with recorded power and integrated work >= 3,000 kJ",
            "each of the 92 shards is verified by size and SHA-256 against DT-095 before use, streamed in row groups and deleted; the raw table is never held",
            "dt is the time_s difference from the previous sample of the same activity, clamped to 0-5 s; the first sample has no interval",
            "work_kj = sum(power_w * dt) / 1000; missing power contributes no work",
            "early bucket = samples with work before the sample < 1,000 kJ",
            "late bucket = samples with work before the sample >= 3,000 kJ",
            "early_power_w and late_power_w are time-weighted mean power in each bucket; power_change_pct = (late - early) / early * 100",
            "duration_s and distance_m are the observed span and maximum cumulative distance; rows are not imputed",
            "raw timeseries remains unheld under LIM-016; this table does not change release-1 charts",
        ],
        "coverage": coverage,
    }
    META.write_text(json.dumps(meta, indent=1) + "\n", encoding="utf-8")

    with REGISTER.open(encoding="utf-8", newline="") as fh:
        register = list(csv.DictReader(fh))
    fields = list(register[0].keys())
    by_id = {r["id"]: r for r in register}
    row = {
        "id": "DT-119",
        "kind": "derived",
        "name": "GoldenCheetah timeseries long-ride summary (>= 3,000 kJ)",
        "url": "data/derived/goldencheetah-activity-work.csv",
        "licence": "CC0 (GoldenCheetah OpenData)",
        "class": "B",
        "retrieved": DAY,
        "sha256": digest,
        "coverage": (
            f"{coverage['work_ge_3000kj']:,} rides >= 3,000 kJ from "
            f"{coverage['activities_with_samples']:,} timeseries activities in 92 shards; "
            f"{coverage['work_ge_3000kj_complete']:,} complete early/late with power coverage >= 95%"
        ),
        "notes": (
            "Produced by scripts/goldencheetah_timeseries.py from DS-027 and DT-095. Streams each "
            "verified shard (92 files, 46.95 GB total) from Hugging Face row group by row group and "
            "deletes it; raw timeseries remains unheld under LIM-016. One row per activity with "
            "work >= 3,000 kJ; early/late buckets before 1,000 kJ and after 3,000 kJ; dt clamped 0-5 s. "
            "Plan and storage decision in docs/data/goldencheetah-timeseries-plan.md."
        ),
        "refresh_grade": "R3",
        "last_verified": DAY,
        "next_due": "",
        "usage_basis": "open-licence",
    }
    full = {k: row.get(k, "") for k in fields}
    if "DT-119" in by_id:
        by_id["DT-119"].update(full)
    else:
        register.append(full)
    with REGISTER.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(register)

    print(
        f"DT-119 {len(rows):,} rows, sha256 {digest[:12]}...; "
        f"{coverage['activities_with_samples']:,} timeseries activities, "
        f"{coverage['timeseries_rows']:,} samples; register {len(register)} rows",
        flush=True,
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--all", action="store_true", help="fetch and summarise all 92 shards, then merge")
    ap.add_argument("--merge-only", action="store_true", help="merge completed per-shard summaries")
    ap.add_argument("--shards", default="", help="comma-separated shard indices (default: all)")
    ap.add_argument("--workers", type=int, default=3, help="parallel shard workers (default: 3)")
    ap.add_argument("--force", action="store_true", help="ignore existing per-shard summaries")
    args = ap.parse_args()
    if not (args.all or args.merge_only or args.shards):
        ap.print_help()
        return 2

    parts = load_parts()
    selected = parts
    if args.shards:
        wanted = {int(s) for s in args.shards.split(",") if s.strip()}
        selected = [p for p in parts if p["index"] in wanted]
    if args.force:
        for p in selected:
            for suffix in (".csv", ".json"):
                path = SUM_DIR / p["name"].replace(".parquet", suffix)
                if path.exists():
                    path.unlink()

    if args.all or args.shards:
        for d in (RAW_DIR, SUM_DIR):
            d.mkdir(parents=True, exist_ok=True)
        if args.workers <= 1 or len(selected) == 1:
            for part in selected:
                process_one(part)
        else:
            with mp.Pool(processes=args.workers) as pool:
                for result in pool.imap_unordered(process_one, selected):
                    if result["status"] == "skipped":
                        print(f"skip {result['index']:05d} (already summarised)", flush=True)

    if args.all or args.merge_only:
        return merge(parts)
    if len(selected) == len(parts):
        return merge(parts)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
