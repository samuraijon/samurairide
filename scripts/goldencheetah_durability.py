#!/usr/bin/env python3
"""H2 durability: early (< 1,000 kJ) against late (>= 3,000 kJ) power.

Reads DT-119 (data/derived/goldencheetah-activity-work.csv), applies the
eligibility thresholds registered in PR-002 (docs/analysis/PREREG.md, first
committed at 73688ad) and writes the complete-case analysis table DT-120.
No raw GoldenCheetah shard is fetched, held or read by this recipe.

Output
  DT-120  data/derived/goldencheetah-durability.csv
          One row per eligible activity; columns and values copied from DT-119.
  data/derived/goldencheetah-durability.meta.json

Eligibility (fixed before outcomes were read)
  - work_kj >= 3,000 (already the DT-119 inclusion rule)
  - early_time_s >= 600 and late_time_s >= 600
  - power_coverage_pct >= 95.0
  - finite early_power_w > 0, late_power_w >= 0 and power_change_pct
  - no outcome-based trimming; every row is kept

Primary estimate
  Median within-ride power_change_pct across eligible rides, with a 95%
  athlete-cluster bootstrap percentile interval (10,000 resamples of athlete_id
  clusters, seed 20261220).

Secondary estimate
  Spearman rank correlation between work_kj and power_change_pct, with the same
  cluster bootstrap interval, and median power_change_pct by sample tertiles of
  work_kj.

Requires: numpy (already required by scripts/goldencheetah_timeseries.py).

Run:
  python3 scripts/goldencheetah_durability.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
IN_TABLE = ROOT / "data/derived/goldencheetah-activity-work.csv"
IN_META = ROOT / "data/derived/goldencheetah-activity-work.meta.json"
OUT = ROOT / "data/derived/goldencheetah-durability.csv"
META = ROOT / "data/derived/goldencheetah-durability.meta.json"
REGISTER = ROOT / "data/register.csv"
DAY = "2026-12-20"
PREREG_COMMIT = "73688ad"
BOOTSTRAPS = 10000
SEED = 20261220
MATERIAL_FADE_PCT = -10.0
COLUMNS = [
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


def finite(value: str) -> float | None:
    try:
        x = float(value)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def median(values: np.ndarray) -> float:
    return float(np.median(values))


def average_ranks(values: np.ndarray) -> tuple[np.ndarray, np.ndarray, int]:
    """Return (average ranks, inverse index into sorted unique values, groups)."""
    uniq, inv = np.unique(values, return_inverse=True)
    counts = np.bincount(inv).astype(float)
    cum = np.cumsum(counts)
    avg = cum - (counts - 1.0) / 2.0
    return avg[inv], inv, len(uniq)


def weighted_ranks(inv: np.ndarray, groups: int, row_weight: np.ndarray) -> np.ndarray:
    """Average ranks of the expanded sample, given integer row weights."""
    counts = np.bincount(inv, weights=row_weight, minlength=groups)
    cum = np.cumsum(counts)
    avg = cum - (counts - 1.0) / 2.0
    return avg[inv]


def weighted_median(sorted_values: np.ndarray, sorted_clusters: np.ndarray,
                    cluster_counts: np.ndarray) -> float:
    """Median of the expanded sample from cluster multiplicities."""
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


def weighted_corr(a: np.ndarray, b: np.ndarray, w: np.ndarray) -> float:
    total = float(w.sum())
    if total <= 0:
        return float("nan")
    ma = float((w * a).sum() / total)
    mb = float((w * b).sum() / total)
    da = a - ma
    db = b - mb
    cov = float((w * da * db).sum())
    va = float((w * da * da).sum())
    vb = float((w * db * db).sum())
    if va <= 0 or vb <= 0:
        return float("nan")
    return cov / math.sqrt(va * vb)


def main() -> int:
    in_meta = json.loads(IN_META.read_text(encoding="utf-8"))
    in_sha = sha256_file(IN_TABLE)
    if in_meta.get("output_sha256") != in_sha:
        raise SystemExit(
            f"DT-119 hash {in_sha} does not match its meta record {in_meta.get('output_sha256')}"
        )

    with IN_TABLE.open(encoding="utf-8", newline="") as fh:
        source_rows = list(csv.DictReader(fh))

    rows: list[dict[str, str]] = []
    checks = {
        "work_kj_lt_3000": 0,
        "early_time_lt_600": 0,
        "late_time_lt_600": 0,
        "power_coverage_lt_95": 0,
        "missing_or_invalid_power_change": 0,
    }
    for row in source_rows:
        work = finite(row.get("work_kj", ""))
        early_t = finite(row.get("early_time_s", ""))
        late_t = finite(row.get("late_time_s", ""))
        cov = finite(row.get("power_coverage_pct", ""))
        early_p = finite(row.get("early_power_w", ""))
        late_p = finite(row.get("late_power_w", ""))
        change = finite(row.get("power_change_pct", ""))
        if work is None or work < 3000.0:
            checks["work_kj_lt_3000"] += 1
            continue
        if early_t is None or early_t < 600.0:
            checks["early_time_lt_600"] += 1
            continue
        if late_t is None or late_t < 600.0:
            checks["late_time_lt_600"] += 1
            continue
        if cov is None or cov < 95.0:
            checks["power_coverage_lt_95"] += 1
            continue
        if (early_p is None or early_p <= 0 or late_p is None or late_p < 0
                or change is None):
            checks["missing_or_invalid_power_change"] += 1
            continue
        rows.append({col: row.get(col, "") for col in COLUMNS})

    expected = int(in_meta.get("coverage", {}).get("work_ge_3000kj_complete", -1))
    if expected >= 0 and len(rows) != expected:
        raise SystemExit(f"eligible rows {len(rows)} != DT-119 complete count {expected}")
    if len(rows) < 1000:
        raise SystemExit(f"eligible rides {len(rows)} below the PR-002 adequacy floor of 1,000")

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)
    out_sha = sha256_file(OUT)

    athletes = [r["athlete_id"] for r in rows]
    unique_athletes = sorted(set(athletes))
    if len(unique_athletes) < 100:
        raise SystemExit(f"eligible athletes {len(unique_athletes)} below the PR-002 floor of 100")
    cluster_index = {a: i for i, a in enumerate(unique_athletes)}
    cluster = np.array([cluster_index[a] for a in athletes], dtype=np.int32)
    k_clusters = len(unique_athletes)

    change = np.array([float(r["power_change_pct"]) for r in rows], dtype=float)
    work = np.array([float(r["work_kj"]) for r in rows], dtype=float)
    early_power = np.array([float(r["early_power_w"]) for r in rows], dtype=float)
    late_power = np.array([float(r["late_power_w"]) for r in rows], dtype=float)
    duration = np.array([float(r["duration_s"]) for r in rows], dtype=float)

    point_median = median(change)
    rank_w, inv_w, groups_w = average_ranks(work)
    rank_c, inv_c, groups_c = average_ranks(change)
    point_rho = float(np.corrcoef(rank_w, rank_c)[0, 1])

    # Sample tertiles of work_kj: linear-interpolated 1/3 and 2/3 cut points.
    cut1, cut2 = [float(x) for x in np.quantile(work, [1 / 3, 2 / 3])]
    t1 = work < cut1
    t2 = (work >= cut1) & (work < cut2)
    t3 = work >= cut2
    tertiles = [
        {
            "n": int(mask.sum()),
            "median_change_pct": round(median(change[mask]), 3),
            "min_kj": round(float(work[mask].min()), 2),
            "max_kj": round(float(work[mask].max()), 2),
        }
        for mask in (t1, t2, t3)
    ]

    # Athlete-cluster bootstrap: resample athletes uniformly, keep all rides of
    # each selected athlete. A multinomial draw gives the multiplicity of every
    # cluster; weighted medians and weighted ranks equal the expanded sample.
    sorted_values = change[np.argsort(change, kind="stable")]
    sorted_clusters = cluster[np.argsort(change, kind="stable")]
    rng = np.random.default_rng(SEED)
    p = np.full(k_clusters, 1.0 / k_clusters, dtype=float)
    boot_medians = np.empty(BOOTSTRAPS, dtype=float)
    boot_rhos = np.empty(BOOTSTRAPS, dtype=float)
    for b in range(BOOTSTRAPS):
        counts = rng.multinomial(k_clusters, p).astype(float)
        row_weight = counts[cluster]
        boot_medians[b] = weighted_median(sorted_values, sorted_clusters, counts)
        rw = weighted_ranks(inv_w, groups_w, row_weight)
        rc = weighted_ranks(inv_c, groups_c, row_weight)
        boot_rhos[b] = weighted_corr(rw, rc, row_weight)

    med_lo, med_hi = [float(x) for x in np.percentile(boot_medians, [2.5, 97.5])]
    rho_lo, rho_hi = [float(x) for x in np.percentile(boot_rhos, [2.5, 97.5])]

    n = len(rows)
    coverage = {
        "source_rows": len(source_rows),
        "excluded_work_lt_3000": checks["work_kj_lt_3000"],
        "excluded_early_time_lt_600": checks["early_time_lt_600"],
        "excluded_late_time_lt_600": checks["late_time_lt_600"],
        "excluded_power_coverage_lt_95": checks["power_coverage_lt_95"],
        "excluded_invalid_power_change": checks["missing_or_invalid_power_change"],
        "eligible_rides": n,
        "athletes": k_clusters,
        "median_power_change_pct": round(point_median, 3),
        "ci_low_power_change_pct": round(med_lo, 3),
        "ci_high_power_change_pct": round(med_hi, 3),
        "share_declining_pct": round(100.0 * float((change < 0).sum()) / n, 2),
        "share_no_fade_pct": round(100.0 * float((change >= 0).sum()) / n, 2),
        "share_material_fade_pct": round(100.0 * float((change <= MATERIAL_FADE_PCT).sum()) / n, 2),
        "material_fade_threshold_pct": MATERIAL_FADE_PCT,
        "median_early_power_w": round(median(early_power), 2),
        "median_late_power_w": round(median(late_power), 2),
        "work_min_kj": round(float(work.min()), 1),
        "work_median_kj": round(median(work), 1),
        "work_max_kj": round(float(work.max()), 1),
        "duration_median_s": round(median(duration), 1),
        "work_tertile_1_cut_kj": round(cut1, 1),
        "work_tertile_2_cut_kj": round(cut2, 1),
        "work_tertile_1_n": tertiles[0]["n"],
        "work_tertile_2_n": tertiles[1]["n"],
        "work_tertile_3_n": tertiles[2]["n"],
        "work_tertile_1_median_change_pct": tertiles[0]["median_change_pct"],
        "work_tertile_2_median_change_pct": tertiles[1]["median_change_pct"],
        "work_tertile_3_median_change_pct": tertiles[2]["median_change_pct"],
        "work_tertile_1_min_kj": tertiles[0]["min_kj"],
        "work_tertile_1_max_kj": tertiles[0]["max_kj"],
        "work_tertile_2_min_kj": tertiles[1]["min_kj"],
        "work_tertile_2_max_kj": tertiles[1]["max_kj"],
        "work_tertile_3_min_kj": tertiles[2]["min_kj"],
        "work_tertile_3_max_kj": tertiles[2]["max_kj"],
        "spearman_rho": round(point_rho, 4),
        "spearman_ci_low": round(rho_lo, 4),
        "spearman_ci_high": round(rho_hi, 4),
        "bootstrap_resamples": BOOTSTRAPS,
        "bootstrap_seed": SEED,
    }

    meta = {
        "id": "DT-120",
        "path": "data/derived/goldencheetah-durability.csv",
        "recipe": "scripts/goldencheetah_durability.py",
        "inputs": [
            {
                "id": "DT-119",
                "path": "data/derived/goldencheetah-activity-work.csv",
                "sha256": in_sha,
            }
        ],
        "output_sha256": out_sha,
        "rows": len(rows),
        "generated": DAY,
        "licence": "CC0 (GoldenCheetah OpenData)",
        "preregistration": {
            "id": "PR-002",
            "path": "docs/analysis/PREREG.md",
            "commit": PREREG_COMMIT,
        },
        "rules": [
            "PR-002 registered in docs/analysis/PREREG.md at commit 73688ad before any outcome aggregate was computed",
            "one row per DT-119 activity with work_kj >= 3000, early_time_s >= 600, late_time_s >= 600, power_coverage_pct >= 95.0 and finite early_power_w > 0, late_power_w >= 0, power_change_pct",
            "values copied from DT-119; no outcome-based trimming or imputation; raw timeseries remains unheld under LIM-016",
            "median power_change_pct across rides; 95% athlete-cluster bootstrap percentile interval from 10,000 resamples of athlete_id clusters, seed 20261220",
            "secondary: Spearman rho between work_kj and power_change_pct with the same cluster bootstrap; medians by work_kj sample tertiles (numpy linear quantile cut points)",
        ],
        "coverage": coverage,
    }
    META.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    with REGISTER.open(encoding="utf-8", newline="") as fh:
        register = list(csv.DictReader(fh))
    fields = list(register[0].keys())
    by_id = {r["id"]: r for r in register}
    row = {
        "id": "DT-120",
        "kind": "derived",
        "name": "GoldenCheetah long-ride durability analysis table (complete early/late rides >= 3,000 kJ)",
        "url": "data/derived/goldencheetah-durability.csv",
        "licence": "CC0 (GoldenCheetah OpenData)",
        "class": "B",
        "retrieved": DAY,
        "sha256": out_sha,
        "coverage": (
            f"{n:,} complete rides from {k_clusters:,} athletes; {len(source_rows):,} DT-119 rides; "
            f"median change {point_median:.2f}% (95% athlete-cluster bootstrap CI {med_lo:.2f}% to {med_hi:.2f}%)"
        ),
        "notes": (
            "Produced by scripts/goldencheetah_durability.py from DT-119 under PR-002 "
            "(docs/analysis/PREREG.md, first committed 73688ad). Complete-case filter: work_kj >= 3,000, "
            "early_time_s >= 600, late_time_s >= 600, power_coverage_pct >= 95.0, finite positive early "
            "power and finite late power/change. No raw GoldenCheetah shard is fetched or held; LIM-016 "
            "still covers the unheld timeseries table. Extra coverage keys carry the preregistered "
            "median, cluster-bootstrap interval, work tertiles and Spearman association."
        ),
        "refresh_grade": "R3",
        "last_verified": DAY,
        "next_due": "",
        "usage_basis": "open-licence",
    }
    full = {k: row.get(k, "") for k in fields}
    if "DT-120" in by_id:
        by_id["DT-120"].update(full)
    else:
        register.append(full)
    with REGISTER.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(register)

    print(
        f"DT-120 {n:,} rows, {k_clusters:,} athletes, sha256 {out_sha[:12]}...; "
        f"median change {point_median:.2f}% (95% CI {med_lo:.2f}% to {med_hi:.2f}%); "
        f"declining {coverage['share_declining_pct']:.2f}%; "
        f"rho {point_rho:.4f} ({rho_lo:.4f} to {rho_hi:.4f}); register {len(register)} rows"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
