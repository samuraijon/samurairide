#!/usr/bin/env python3
"""H3 20 km time-trial pacing from GoldenCheetah activities and timeseries.

PR-003 (docs/analysis/PREREG.md, first committed at 3bdda55) selects rides
labelled as a 20 km time trial from the held activities table and measures the
opening half against the activity's recorded threshold (``cp_setting``).

The held ``activities`` table has a free-text ``sport`` field that often holds
the activity title. The rule takes titles with a time-trial term, removes
session-modifier titles, keeps 18.0-22.0 km rides with a positive
``cp_setting``, and then streams only the timeseries shards holding those
athletes. Each shard is verified by size and SHA-256 against DT-095 and deleted
after the candidate samples are read; no raw shard is held or committed.

Output
  DT-121  data/derived/goldencheetah-tt-pacing.csv
          One row per eligible ride, with the first/second-half power contrast.
  data/derived/goldencheetah-tt-pacing.meta.json

Eligibility (fixed before outcomes were read)
  - activities.sport text matches a time-trial term and no session modifier
  - total_distance 18.0-22.0 km inclusive, has_timeseries true, cp_setting > 0
  - timeseries power_coverage_pct >= 95.0, both halves >= 600 s, finite
    positive power in both halves; no outcome-based trimming

Primary estimate
  Median first_half_cp_pct = 100 * first_half_power_w / cp_setting with a 95%
  athlete-cluster bootstrap percentile interval (10,000 resamples of athlete_id
  clusters, seed 20261220), and the share of rides whose first-half power is
  above cp_setting.

Secondary estimates
  Median half_diff_w (first-half minus second-half power) with the same
  interval, and a descriptive Bland-Altman summary (mean difference and 95%
  limits of agreement).

Run:
  python3 scripts/goldencheetah_tt_pacing.py --check-candidates
  python3 scripts/goldencheetah_tt_pacing.py --all --workers 4
  python3 scripts/goldencheetah_tt_pacing.py --shards 7,17,21,37,56,66,79,91 --workers 4
  python3 scripts/goldencheetah_tt_pacing.py --merge-only
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import multiprocessing as mp
import re
import subprocess
import time
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data/derived/goldencheetah-deposit.csv"
ACT_DIR = ROOT / "data/raw/goldencheetah/activities"
OUT = ROOT / "data/derived/goldencheetah-tt-pacing.csv"
META = ROOT / "data/derived/goldencheetah-tt-pacing.meta.json"
REGISTER = ROOT / "data/register.csv"
TMP = ROOT / "tmp/goldencheetah-tt-pacing"
RAW_DIR = TMP / "raw"
SAMPLES = TMP / "samples.json"
BASE_URL = "https://huggingface.co/datasets/GoldenCheetah/opendata-test/resolve/main/"
DAY = "2026-12-20"
PREREG_COMMIT = "3bdda55"
BOOTSTRAPS = 10000
SEED = 20261220
MATERIAL_PCT = 105.0
MIN_KM, MAX_KM = 18.0, 22.0
MIN_COVERAGE_PCT = 95.0
MIN_HALF_S = 600.0
TT_PATTERN = re.compile(
    r"(time\s*trial|\bITT\b|\bTT\b|\bCLM\b|contre[- ]?la[- ]?montre|zeitfahren)", re.I
)
MODIFIER = re.compile(
    r"(\brecovery\b|\beasy\b|\bwarm[- ]?up\b|\bWU\b|\bpre[- ]?ride\b|\brecce\b|"
    r"\btest(?:ing|ed)?\b|\bworkout\b|\bdrill\b|\bbike fit\b|\bcommute\b|\bcool[- ]?down\b)",
    re.I,
)
COLUMNS = [
    "athlete_id", "activity_id", "start_time_utc", "activity_title", "total_distance_km",
    "cp_setting_w", "n_samples", "n_power", "power_coverage_pct", "duration_s", "distance_m",
    "whole_power_w", "first_half_time_s", "first_half_power_w", "first_half_cp_pct",
    "second_half_time_s", "second_half_power_w", "second_half_cp_pct", "half_diff_w",
    "half_mean_w", "start_above_cp",
]


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_candidates() -> tuple[dict[tuple[str, str], dict], dict]:
    """Apply the PR-003 title, distance and threshold rules to held activities."""
    files = sorted(ACT_DIR.glob("*.parquet"))
    if not files:
        raise SystemExit(f"no held activities parquet files in {ACT_DIR}")
    cols = ["athlete_id", "activity_id", "start_time_utc", "sport", "total_distance",
            "has_timeseries", "cp_setting"]
    candidates: dict[tuple[str, str], dict] = {}
    counts = {
        "activities_scanned": 0,
        "tt_label_in_band": 0,
        "excluded_modifier": 0,
        "excluded_no_timeseries": 0,
        "excluded_no_cp_setting": 0,
    }
    for f in files:
        t = pq.read_table(f, columns=cols)
        d = t.to_pydict()
        for i in range(t.num_rows):
            counts["activities_scanned"] += 1
            title = d["sport"][i]
            if not title or not TT_PATTERN.search(title):
                continue
            dist = d["total_distance"][i]
            if not isinstance(dist, (int, float)) or isinstance(dist, bool):
                continue
            dist = float(dist)
            if not (MIN_KM <= dist <= MAX_KM):
                continue
            counts["tt_label_in_band"] += 1
            if MODIFIER.search(title):
                counts["excluded_modifier"] += 1
                continue
            if not d["has_timeseries"][i]:
                counts["excluded_no_timeseries"] += 1
                continue
            cp = d["cp_setting"][i]
            if (not isinstance(cp, (int, float)) or isinstance(cp, bool)
                    or not math.isfinite(float(cp)) or float(cp) <= 0):
                counts["excluded_no_cp_setting"] += 1
                continue
            key = (str(d["athlete_id"][i]), str(d["activity_id"][i]))
            candidates[key] = {
                "athlete_id": key[0],
                "activity_id": key[1],
                "start_time_utc": str(d["start_time_utc"][i]),
                "activity_title": str(title),
                "total_distance_km": round(dist, 3),
                "cp_setting_w": round(float(cp), 1),
            }
    return candidates, counts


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


def extract_one(job: tuple[dict, dict[str, list[str]]]) -> dict:
    """Fetch, verify, extract candidate samples and delete one timeseries shard."""
    part, keys_by_athlete = job
    t0 = time.time()
    raw = fetch_shard(part)
    parquet = pq.ParquetFile(raw)
    wanted = {a: set(ids) for a, ids in keys_by_athlete.items()}
    athlete_set = pa.array(sorted(wanted.keys()), type=pa.string())
    out: dict[str, dict[str, list[float]]] = {}
    total_rows = 0
    for rg in range(parquet.num_row_groups):
        tbl = parquet.read_row_group(rg, columns=["athlete_id", "activity_id", "time_s", "power_w", "distance_m"])
        total_rows += tbl.num_rows
        mask = pc.is_in(tbl.column("athlete_id"), value_set=athlete_set)
        if not pc.any(mask).as_py():
            continue
        sub = tbl.filter(mask)
        acts = sub.column("activity_id").to_pylist()
        aths = sub.column("athlete_id").to_pylist()
        idxs = [j for j in range(sub.num_rows) if acts[j] in wanted.get(aths[j], ())]
        if not idxs:
            continue
        ts = sub.column("time_s").to_numpy(zero_copy_only=False)
        ps = sub.column("power_w").to_numpy(zero_copy_only=False)
        ds = sub.column("distance_m").to_numpy(zero_copy_only=False)
        for j in idxs:
            key = f"{aths[j]}|{acts[j]}"
            st = out.setdefault(key, {"t": [], "p": [], "d": []})
            st["t"].append(float(ts[j]))
            st["p"].append(float(ps[j]))
            st["d"].append(float(ds[j]))
    raw.unlink()
    seconds = round(time.time() - t0, 1)
    print(
        f"done {part['name']}: {total_rows:,} rows, {len(out)} candidate ride(s) sampled in {seconds} s",
        flush=True,
    )
    return {"index": part["index"], "rows": total_rows, "seconds": seconds, "samples": out}


def half_metrics(samples: dict[str, list[float]]) -> dict | None:
    """Compute first/second-half power and the threshold contrast for one ride."""
    ts = np.asarray(samples["t"], dtype=float)
    ps = np.asarray(samples["p"], dtype=float)
    ds = np.asarray(samples["d"], dtype=float)
    n = len(ts)
    if n == 0:
        return None
    valid = np.isfinite(ts) & np.isfinite(ps)
    dt = np.zeros(n, dtype=float)
    if n > 1:
        delta = np.diff(ts)
        delta = np.where(np.isfinite(delta), delta, 0.0)
        dt[1:] = np.clip(delta, 0.0, 5.0)
    valid_dt = np.where(valid, dt, 0.0)
    total_valid_t = float(valid_dt.sum())
    cum_before = np.concatenate(([0.0], np.cumsum(valid_dt)[:-1]))
    first = valid & (cum_before < total_valid_t / 2.0)
    second = valid & ~first
    first_t = float(dt[first].sum())
    second_t = float(dt[second].sum())
    finite_t = ts[np.isfinite(ts)]
    finite_d = ds[np.isfinite(ds)]
    finite_p = ps[valid & np.isfinite(ps)]
    out = {
        "n_samples": n,
        "n_power": int(valid.sum()),
        "power_coverage_pct": round(100.0 * int(valid.sum()) / n, 1),
        "duration_s": round(float(finite_t.max() - finite_t.min()), 1) if finite_t.size else None,
        "distance_m": round(float(finite_d.max()), 1) if finite_d.size else None,
        "first_half_time_s": round(first_t, 1),
        "second_half_time_s": round(second_t, 1),
    }
    if first_t > 0:
        out["first_half_power_w"] = round(float((ps[first] * dt[first]).sum() / first_t), 1)
    else:
        out["first_half_power_w"] = None
    if second_t > 0:
        out["second_half_power_w"] = round(float((ps[second] * dt[second]).sum() / second_t), 1)
    else:
        out["second_half_power_w"] = None
    if total_valid_t > 0:
        out["whole_power_w"] = round(float((ps[valid] * dt[valid]).sum() / total_valid_t), 1)
    else:
        out["whole_power_w"] = None
    return out


def weighted_median(sorted_values: np.ndarray, sorted_clusters: np.ndarray,
                    cluster_counts: np.ndarray) -> float:
    w = cluster_counts[sorted_clusters]
    total = int(w.sum())
    if total <= 0:
        return float("nan")
    cum = np.cumsum(w)
    if total % 2 == 1:
        k = total // 2
        return float(sorted_values[np.searchsorted(cum, k, side="right")])
    k1 = total // 2 - 1
    k2 = total // 2
    v1 = sorted_values[np.searchsorted(cum, k1, side="right")]
    v2 = sorted_values[np.searchsorted(cum, k2, side="right")]
    return float((v1 + v2) / 2.0)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check-candidates", action="store_true", help="print the PR-003 candidate count and exit")
    ap.add_argument("--all", action="store_true", help="fetch and extract candidate samples from all 92 shards")
    ap.add_argument("--shards", default="", help="comma-separated shard indices to stream")
    ap.add_argument("--workers", type=int, default=4, help="parallel shard workers (default 4)")
    ap.add_argument("--merge-only", action="store_true", help="reuse saved candidate samples in tmp/")
    args = ap.parse_args()

    candidates, counts = collect_candidates()
    athletes = sorted({a for a, _ in candidates})
    print(
        f"candidates: {len(candidates)} rides from {len(athletes)} athletes; "
        f"label+distance matches {counts['tt_label_in_band']}, "
        f"excluded modifier {counts['excluded_modifier']}, "
        f"no timeseries {counts['excluded_no_timeseries']}, "
        f"no cp_setting {counts['excluded_no_cp_setting']}"
    )
    if args.check_candidates:
        return 0

    parts = load_parts()
    selected = parts
    if args.shards:
        wanted = {int(s) for s in args.shards.split(",") if s.strip()}
        selected = [p for p in parts if p["index"] in wanted]

    samples: dict[str, dict[str, list[float]]] = {}
    shard_log: list[dict] = []
    if args.merge_only:
        if not SAMPLES.exists():
            raise SystemExit(f"no saved samples at {SAMPLES}; run --all or --shards first")
        saved = json.loads(SAMPLES.read_text(encoding="utf-8"))
        samples = saved["samples"]
        shard_log = saved.get("shards", [])
    else:
        keys_by_athlete: dict[str, list[str]] = {}
        for athlete, activity in candidates:
            keys_by_athlete.setdefault(athlete, []).append(activity)
        jobs = [(part, keys_by_athlete) for part in selected]
        if args.workers <= 1 or len(jobs) == 1:
            results = [extract_one(job) for job in jobs]
        else:
            with mp.Pool(processes=args.workers) as pool:
                results = list(pool.imap_unordered(extract_one, jobs))
        for res in results:
            shard_log.append({
                "index": res["index"],
                "rows": res["rows"],
                "seconds": res["seconds"],
                "candidate_rides": len(res["samples"]),
            })
            for key, st in res["samples"].items():
                if key in samples:
                    raise SystemExit(f"candidate ride {key} appeared in more than one shard")
                samples[key] = st
        TMP.mkdir(parents=True, exist_ok=True)
        SAMPLES.write_text(
            json.dumps({"shards": sorted(shard_log, key=lambda s: s["index"]), "samples": samples}),
            encoding="utf-8",
        )

    missing = [f"{a}|{b}" for (a, b) in candidates if f"{a}|{b}" not in samples]
    if missing:
        raise SystemExit(
            f"{len(missing)} candidate ride(s) not found in the processed shards: "
            + ", ".join(missing)
            + "; add the shards that hold them"
        )

    rows: list[dict] = []
    rejected = {
        "excluded_coverage_lt_95": 0,
        "excluded_half_time_lt_600": 0,
        "excluded_invalid_half_power": 0,
    }
    for key, meta in sorted(candidates.items()):
        ride = half_metrics(samples[f"{key[0]}|{key[1]}"])
        if ride is None:
            rejected["excluded_invalid_half_power"] += 1
            continue
        if ride["power_coverage_pct"] < MIN_COVERAGE_PCT:
            rejected["excluded_coverage_lt_95"] += 1
            continue
        if ride["first_half_time_s"] < MIN_HALF_S or ride["second_half_time_s"] < MIN_HALF_S:
            rejected["excluded_half_time_lt_600"] += 1
            continue
        first_p = ride["first_half_power_w"]
        second_p = ride["second_half_power_w"]
        if (first_p is None or first_p <= 0 or second_p is None or second_p <= 0
                or ride["whole_power_w"] is None or ride["whole_power_w"] <= 0):
            rejected["excluded_invalid_half_power"] += 1
            continue
        cp = float(meta["cp_setting_w"])
        first_pct = round(100.0 * first_p / cp, 1)
        second_pct = round(100.0 * second_p / cp, 1)
        half_diff = round(first_p - second_p, 1)
        half_mean = round((first_p + second_p) / 2.0, 1)
        rows.append({
            "athlete_id": meta["athlete_id"],
            "activity_id": meta["activity_id"],
            "start_time_utc": meta["start_time_utc"],
            "activity_title": meta["activity_title"],
            "total_distance_km": meta["total_distance_km"],
            "cp_setting_w": meta["cp_setting_w"],
            "n_samples": ride["n_samples"],
            "n_power": ride["n_power"],
            "power_coverage_pct": ride["power_coverage_pct"],
            "duration_s": ride["duration_s"],
            "distance_m": ride["distance_m"],
            "whole_power_w": ride["whole_power_w"],
            "first_half_time_s": ride["first_half_time_s"],
            "first_half_power_w": first_p,
            "first_half_cp_pct": first_pct,
            "second_half_time_s": ride["second_half_time_s"],
            "second_half_power_w": second_p,
            "second_half_cp_pct": second_pct,
            "half_diff_w": half_diff,
            "half_mean_w": half_mean,
            "start_above_cp": 1 if first_p > cp else 0,
        })

    rows.sort(key=lambda r: (r["athlete_id"], r["activity_id"]))
    if not rows:
        raise SystemExit("no eligible rides after the PR-003 thresholds")
    n = len(rows)
    if n > len(candidates):
        raise SystemExit("row count exceeds candidate count")

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    out_sha = sha256_file(OUT)

    athlete_list = [r["athlete_id"] for r in rows]
    unique_athletes = sorted(set(athlete_list))
    k_clusters = len(unique_athletes)
    cluster_index = {a: i for i, a in enumerate(unique_athletes)}
    cluster = np.array([cluster_index[a] for a in athlete_list], dtype=np.int32)

    first_pct = np.array([float(r["first_half_cp_pct"]) for r in rows], dtype=float)
    second_pct = np.array([float(r["second_half_cp_pct"]) for r in rows], dtype=float)
    half_diff = np.array([float(r["half_diff_w"]) for r in rows], dtype=float)
    start_above = np.array([float(r["start_above_cp"]) for r in rows], dtype=float)
    first_power = np.array([float(r["first_half_power_w"]) for r in rows], dtype=float)
    second_power = np.array([float(r["second_half_power_w"]) for r in rows], dtype=float)
    whole_power = np.array([float(r["whole_power_w"]) for r in rows], dtype=float)
    cp_values = np.array([float(r["cp_setting_w"]) for r in rows], dtype=float)
    distance_km = np.array([float(r["total_distance_km"]) for r in rows], dtype=float)
    duration = np.array([float(r["duration_s"]) for r in rows], dtype=float)
    first_time = np.array([float(r["first_half_time_s"]) for r in rows], dtype=float)
    second_time = np.array([float(r["second_half_time_s"]) for r in rows], dtype=float)
    years = [int(r["start_time_utc"][:4]) for r in rows]

    point_cp_med = float(np.median(first_pct))
    point_share = 100.0 * float(start_above.mean())
    point_diff_med = float(np.median(half_diff))

    order_cp = np.argsort(first_pct, kind="stable")
    sorted_cp = first_pct[order_cp]
    sorted_cp_cluster = cluster[order_cp]
    order_diff = np.argsort(half_diff, kind="stable")
    sorted_diff = half_diff[order_diff]
    sorted_diff_cluster = cluster[order_diff]
    cluster_n = np.bincount(cluster, minlength=k_clusters).astype(float)
    cluster_yes = np.bincount(cluster, weights=start_above, minlength=k_clusters).astype(float)

    rng = np.random.default_rng(SEED)
    p = np.full(k_clusters, 1.0 / k_clusters, dtype=float)
    boot_cp = np.empty(BOOTSTRAPS, dtype=float)
    boot_share = np.empty(BOOTSTRAPS, dtype=float)
    boot_diff = np.empty(BOOTSTRAPS, dtype=float)
    for b in range(BOOTSTRAPS):
        counts_b = rng.multinomial(k_clusters, p).astype(float)
        boot_cp[b] = weighted_median(sorted_cp, sorted_cp_cluster, counts_b)
        boot_diff[b] = weighted_median(sorted_diff, sorted_diff_cluster, counts_b)
        boot_share[b] = 100.0 * float((counts_b * cluster_yes).sum() / (counts_b * cluster_n).sum())

    cp_lo, cp_hi = [float(x) for x in np.percentile(boot_cp, [2.5, 97.5])]
    share_lo, share_hi = [float(x) for x in np.percentile(boot_share, [2.5, 97.5])]
    diff_lo, diff_hi = [float(x) for x in np.percentile(boot_diff, [2.5, 97.5])]

    ba_mean = float(np.mean(half_diff))
    ba_sd = float(np.std(half_diff, ddof=1)) if n > 1 else float("nan")
    loa_low = ba_mean - 1.96 * ba_sd
    loa_high = ba_mean + 1.96 * ba_sd

    coverage = {
        **counts,
        "candidate_rides_expected": len(candidates),
        "candidate_athletes_expected": len(athletes),
        "timeseries_shards_processed": len(shard_log),
        "timeseries_shards_total": len(parts),
        "timeseries_rows_scanned": sum(int(s["rows"]) for s in shard_log),
        **rejected,
        "eligible_rides": n,
        "athletes": k_clusters,
        "median_first_half_cp_pct": round(point_cp_med, 2),
        "ci_low_first_half_cp_pct": round(cp_lo, 2),
        "ci_high_first_half_cp_pct": round(cp_hi, 2),
        "share_above_cp_pct": round(point_share, 2),
        "share_above_cp_ci_low_pct": round(share_lo, 2),
        "share_above_cp_ci_high_pct": round(share_hi, 2),
        "material_threshold_pct": MATERIAL_PCT,
        "median_half_diff_w": round(point_diff_med, 2),
        "ci_low_half_diff_w": round(diff_lo, 2),
        "ci_high_half_diff_w": round(diff_hi, 2),
        "median_first_half_power_w": round(float(np.median(first_power)), 1),
        "median_second_half_power_w": round(float(np.median(second_power)), 1),
        "median_whole_power_w": round(float(np.median(whole_power)), 1),
        "median_second_half_cp_pct": round(float(np.median(second_pct)), 2),
        "median_cp_setting_w": round(float(np.median(cp_values)), 1),
        "median_distance_km": round(float(np.median(distance_km)), 3),
        "median_duration_s": round(float(np.median(duration)), 1),
        "median_first_half_time_s": round(float(np.median(first_time)), 1),
        "median_second_half_time_s": round(float(np.median(second_time)), 1),
        "bland_altman_mean_diff_w": round(ba_mean, 2),
        "bland_altman_sd_w": round(ba_sd, 2) if math.isfinite(ba_sd) else 0,
        "bland_altman_loa_low_w": round(loa_low, 2) if math.isfinite(loa_low) else 0,
        "bland_altman_loa_high_w": round(loa_high, 2) if math.isfinite(loa_high) else 0,
        "first_year": min(years),
        "last_year": max(years),
        "bootstrap_resamples": BOOTSTRAPS,
        "bootstrap_seed": SEED,
    }

    meta = {
        "id": "DT-121",
        "path": "data/derived/goldencheetah-tt-pacing.csv",
        "recipe": "scripts/goldencheetah_tt_pacing.py",
        "inputs": [
            {
                "id": "DT-095",
                "path": "data/derived/goldencheetah-deposit.csv",
                "url": "https://huggingface.co/api/datasets/GoldenCheetah/opendata-test/tree/main?recursive=true",
            },
            {
                "id": "DS-027",
                "path": (
                    "data/raw/goldencheetah/activities/part-*.parquet (held); "
                    "data/timeseries/part-*.parquet (streamed shards; not held)"
                ),
                "url": "https://huggingface.co/datasets/GoldenCheetah/opendata-test/tree/main/data/timeseries",
            },
        ],
        "output_sha256": out_sha,
        "rows": n,
        "generated": DAY,
        "licence": "CC0 (GoldenCheetah OpenData)",
        "preregistration": {
            "id": "PR-003",
            "path": "docs/analysis/PREREG.md",
            "commit": PREREG_COMMIT,
        },
        "rules": [
            "PR-003 registered in docs/analysis/PREREG.md at commit 3bdda55 before any per-second pacing outcome was read",
            "selection from the held activities table: activities.sport free text matches a time-trial term (time trial, ITT, TT, CLM, contre-la-montre, zeitfahren), contains no session modifier, total_distance 18.0-22.0 km, has_timeseries true, finite cp_setting > 0",
            "timeseries shards holding the selected athletes are verified by size and SHA-256 against DT-095, streamed, and deleted; no raw shard is held or committed",
            "halves split by cumulative valid riding time; dt is the time_s difference from the previous sample clamped 0-5 s; power = sum(power_w * dt) / sum(dt) over valid samples in each half",
            "quality thresholds fixed before outcomes: power_coverage_pct >= 95.0, first_half_time_s >= 600, second_half_time_s >= 600, finite positive half power; no outcome-based trimming",
            "primary: first_half_cp_pct = 100 * first_half_power_w / cp_setting; 95% athlete-cluster bootstrap percentile interval, 10,000 resamples, seed 20261220; share with first_half_power_w > cp_setting",
            "secondary: half_diff_w = first_half_power_w - second_half_power_w with the same cluster bootstrap; descriptive Bland-Altman mean difference and 95% limits of agreement",
        ],
        "coverage": coverage,
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    with REGISTER.open(encoding="utf-8", newline="") as fh:
        register = list(csv.DictReader(fh))
    fields = list(register[0].keys())
    by_id = {r["id"]: r for r in register}
    row = {
        "id": "DT-121",
        "kind": "derived",
        "name": "GoldenCheetah 20 km time-trial pacing analysis table (title-labelled rides, 18-22 km)",
        "url": "data/derived/goldencheetah-tt-pacing.csv",
        "licence": "CC0 (GoldenCheetah OpenData)",
        "class": "B",
        "retrieved": DAY,
        "sha256": out_sha,
        "coverage": (
            f"{n:,} title-labelled 20 km time-trial rides from {k_clusters:,} athletes; "
            f"median first-half power {point_cp_med:.2f}% of recorded CP "
            f"(95% athlete-cluster bootstrap CI {cp_lo:.2f}% to {cp_hi:.2f}%); "
            f"{point_share:.2f}% start above CP"
        ),
        "notes": (
            "Produced by scripts/goldencheetah_tt_pacing.py under PR-003 (docs/analysis/PREREG.md, "
            "first committed 3bdda55). Selection: activities.sport free text matches a time-trial term "
            "with no session modifier, total_distance 18.0-22.0 km, finite cp_setting > 0. Only the "
            "timeseries shards holding the candidate athletes were streamed, verified against DT-095 "
            "and deleted; no raw shard is held (LIM-016). Halves split by cumulative valid riding time; "
            "quality thresholds power coverage >= 95% and both halves >= 600 s. Extra coverage keys "
            "carry the preregistered median, cluster-bootstrap interval, above-CP share and "
            "Bland-Altman summary."
        ),
        "refresh_grade": "R3",
        "last_verified": DAY,
        "next_due": "",
        "usage_basis": "open-licence",
    }
    full = {k: row.get(k, "") for k in fields}
    if "DT-121" in by_id:
        by_id["DT-121"].update(full)
    else:
        register.append(full)
    with REGISTER.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(register)

    print(
        f"DT-121 {n} rows, {k_clusters} athletes, sha256 {out_sha[:12]}...; "
        f"median first-half power {point_cp_med:.2f}% CP (95% CI {cp_lo:.2f}% to {cp_hi:.2f}%); "
        f"above CP {point_share:.2f}% (CI {share_lo:.2f}% to {share_hi:.2f}%); "
        f"median half diff {point_diff_med:.2f} W (CI {diff_lo:.2f} to {diff_hi:.2f}); "
        f"register {len(register)} rows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
