#!/usr/bin/env python3
"""Distance, climbing and winning speed — catalogue study A3.

Input   data/derived/corpus.csv   (DT-003: editions joined to DS-003 results and DS-004 courses)
        data/raw/ugent/structured_course_data.csv (DS-004, the course half of the join)
Output  data/derived/course-speed.csv
        data/derived/course-speed.json      (chart payload: binned medians + regression)
        data/derived/course-speed.meta.json
        verification/course-speed.txt

The question: does a longer race slow the winner down, and how much of the
apparent effect is really the climbing that longer races contain?

Join rule, stated plainly:

* DT-003 already carries the DS-003 result join and the DS-004 course join, keyed
  by (race_name, season). A3 does not re-derive that join; it filters and
  computes on top of it, and the register records DT-003 as the input.
* speed_kmh = distance_km / (winner_time_s / 3600). It is a winning average, not
  a rider's power, and the course distance is the organiser's published distance
  as recorded in DS-004.

Exclusions, each counted in the output:

* no winner time, no distance, or no vertical gain;
* distance below 40 km — prologues and short time trials are a different event;
* implied speed outside 20–60 km/h, which is where transcription errors and
  neutralised processions show up.

Everything else is kept, stages and one-day races together, and the page says so.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "data/derived/corpus.csv"
DS004 = ROOT / "data/raw/ugent/structured_course_data.csv"
OUT = ROOT / "data/derived/course-speed.csv"
PAYLOAD = ROOT / "data/derived/course-speed.json"
META = ROOT / "data/derived/course-speed.meta.json"
VERIFY = ROOT / "verification/course-speed.txt"

MIN_KM = 40.0
SPEED_LO, SPEED_HI = 20.0, 60.0
BANDS = [(40, 65), (65, 90), (90, 115), (115, 140), (140, 165), (165, 190), (190, 215), (215, 400)]
CLASSES = ["flat", "mixed", "hilly"]


def num(value: str | None) -> float | None:
    try:
        return float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def band_for(km: float) -> str:
    for lo, hi in BANDS:
        if lo <= km < hi:
            return f"{lo}–{hi}"
    return "other"


def ols(rows: list[tuple[float, float, float, float]]) -> dict:
    """speed ~ 1 + log(distance) + climb per km, by normal equations."""
    X = [[1.0, math.log(r[0]), r[2]] for r in rows]
    y = [r[3] for r in rows]
    n, k = len(X), 3
    A = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] + [sum(X[i][a] * y[i] for i in range(n))] for a in range(k)]
    for c in range(k):
        pivot = max(range(c, k), key=lambda r: abs(A[r][c]))
        A[c], A[pivot] = A[pivot], A[c]
        for r in range(k):
            if r == c:
                continue
            factor = A[r][c] / A[c][c]
            for j in range(c, k + 1):
                A[r][j] -= factor * A[c][j]
    beta = [A[i][k] / A[i][i] for i in range(k)]
    pred = [sum(beta[j] * X[i][j] for j in range(k)) for i in range(n)]
    ss_res = sum((y[i] - pred[i]) ** 2 for i in range(n))
    mean = sum(y) / n
    ss_tot = sum((v - mean) ** 2 for v in y)
    return {
        "intercept": round(beta[0], 3),
        "log_distance": round(beta[1], 3),
        "climb_per_km": round(beta[2], 4),
        "r2": round(1 - ss_res / ss_tot, 3),
        "resid_sd_kmh": round(math.sqrt(ss_res / n), 2),
        "n": n,
    }


def main() -> int:
    rows = list(csv.DictReader(CORPUS.open(encoding="utf-8")))
    dropped = {"no_time_or_distance": 0, "no_vertical_gain": 0, "under_40km": 0, "speed_out_of_range": 0}
    kept: list[dict] = []
    for r in rows:
        distance = num(r.get("distance_km"))
        time_s = num(r.get("winner_time_s"))
        gain = num(r.get("vertical_gain_m"))
        if not distance or not time_s:
            dropped["no_time_or_distance"] += 1
            continue
        if gain is None:
            dropped["no_vertical_gain"] += 1
            continue
        if distance < MIN_KM:
            dropped["under_40km"] += 1
            continue
        speed = distance / (time_s / 3600)
        if not (SPEED_LO <= speed <= SPEED_HI):
            dropped["speed_out_of_range"] += 1
            continue
        kept.append(
            {
                "race_name": r["race_name"].strip(),
                "season": r["season"],
                "distance_km": round(distance, 3),
                "vertical_gain_m": round(gain, 1),
                "climb_m_per_km": round(gain / distance, 2),
                "speed_kmh": round(speed, 2),
                "is_stage": r.get("is_stage", ""),
            }
        )

    climb_rates = sorted(k["climb_m_per_km"] for k in kept)
    cut1 = climb_rates[len(climb_rates) // 3]
    cut2 = climb_rates[2 * len(climb_rates) // 3]
    for k in kept:
        k["climb_class"] = "flat" if k["climb_m_per_km"] < cut1 else ("mixed" if k["climb_m_per_km"] < cut2 else "hilly")
        k["distance_band"] = band_for(k["distance_km"])

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\r\n")
        writer.writerow(["race_name", "season", "distance_km", "vertical_gain_m", "climb_m_per_km", "speed_kmh", "climb_class", "distance_band"])
        for k in sorted(kept, key=lambda r: (r["season"], r["race_name"])):
            writer.writerow([k["race_name"], k["season"], k["distance_km"], k["vertical_gain_m"], k["climb_m_per_km"], k["speed_kmh"], k["climb_class"], k["distance_band"]])

    bands = []
    for lo, hi in BANDS:
        label = f"{lo}–{hi}"
        entry = {"band": label, "lo": lo}
        for cls in CLASSES:
            vals = [k["speed_kmh"] for k in kept if k["distance_band"] == label and k["climb_class"] == cls]
            entry[cls] = {"n": len(vals), "median": round(statistics.median(vals), 1)} if vals else {"n": 0, "median": None}
        bands.append(entry)

    regression = ols([(k["distance_km"], k["vertical_gain_m"], k["climb_m_per_km"], k["speed_kmh"]) for k in kept])
    payload = {
        "n": len(kept),
        "corpus_rows": len(rows),
        "excluded": dropped,
        "cut1_m_per_km": round(cut1, 2),
        "cut2_m_per_km": round(cut2, 2),
        "bands": bands,
        "regression": regression,
        "median_speed": round(statistics.median(k["speed_kmh"] for k in kept), 2),
        "stages": sum(1 for k in kept if k.get("is_stage") == "1"),
    }
    PAYLOAD.write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()

    META.write_text(
        json.dumps(
            {
                "id": "DT-014",
                "path": "data/derived/course-speed.csv",
                "recipe": "scripts/course_speed.py",
                "inputs": [
                    {"id": "DT-003", "path": "data/derived/corpus.csv"},
                    {"id": "DS-004", "path": "data/raw/ugent/structured_course_data.csv"},
                ],
                "output_sha256": digest,
                "rows": len(kept),
                "generated": "2026-12-08",
                "licence": "CC BY 4.0 (inherited from DS-003/DS-004)",
                "chart_payload": {"path": "data/derived/course-speed.json", "sha256": hashlib.sha256(PAYLOAD.read_bytes()).hexdigest()},
                "rules": [
                    "join is DT-003's (race_name, season) key; A3 filters and computes, it does not re-join the deposits",
                    f"excluded: no time or distance, no vertical gain, distance < {MIN_KM:g} km, implied speed outside {SPEED_LO:g}-{SPEED_HI:g} km/h ({dropped})",
                    "speed is the winner's average over the organiser's published distance; it is not a rider's power",
                    f"climbing terciles are cut on climb_m_per_km at {cut1:.2f} and {cut2:.2f} m/km over the kept rows",
                    f"regression speed ~ log(distance) + climb_m_per_km: R2 {regression['r2']}, residual sd {regression['resid_sd_kmh']} km/h",
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    lines = [
        "# A3 distance, climbing and winning speed",
        "",
        f"corpus rows          {len(rows)}",
        f"kept after filters   {len(kept)}  (stages {payload['stages']})",
        f"excluded             {dropped}",
        f"median winning speed {payload['median_speed']} km/h",
        f"climb tercile cuts   {cut1:.2f} / {cut2:.2f} m per km",
        f"regression           speed = {regression['intercept']} + {regression['log_distance']}·ln(km) {regression['climb_per_km']:+}·climb, R2 {regression['r2']}, resid sd {regression['resid_sd_kmh']} km/h",
        "",
        "band      flat (n / med)   mixed (n / med)   hilly (n / med)",
    ]
    for b in bands:
        cells = "   ".join(f"{b[c]['n']:>4} / {b[c]['median'] if b[c]['median'] is not None else '--':<5}" for c in CLASSES)
        lines.append(f"{b['band']:<9} {cells}")
    lines += ["", f"sha256 {digest}  (course-speed.csv, the registered table)", ""]
    VERIFY.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
