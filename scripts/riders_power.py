#!/usr/bin/env python3
"""Build a power-duration profile from one GoldenCheetah OpenData activity file.

Source: GoldenCheetah OpenData (CC0), Hugging Face mirror
GoldenCheetah/opendata-test, activities table, first parquet shard
(300,448 activities of 2.61 M; about 11.5% of the full activity table).
https://huggingface.co/datasets/GoldenCheetah/opendata-test

For every athlete, take their best W/kg at 5 s, 1 min, 5 min, 20 min and 60 min
across bike activities, then report the median and the 10th-90th percentile
across athletes at each duration.

Requires pyarrow. Output: data/derived/rider-power.csv
"""
from __future__ import annotations

import csv
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data" / "raw" / "goldencheetah" / "activities" / "part-00000.parquet"
OUT = ROOT / "data" / "derived" / "rider-power.csv"
URL = "https://huggingface.co/datasets/GoldenCheetah/opendata-test"

DURATIONS = [
    ("5 s", "5s_peak_wpk", 5),
    ("1 min", "1m_peak_wpk", 60),
    ("5 min", "5m_peak_wpk", 300),
    ("20 min", "20m_peak_wpk", 1200),
    ("60 min", "60m_peak_wpk", 3600),
]
COLS = ["athlete_id", "sport"] + [c for _, c, _ in DURATIONS]


def pct(values: list[float], q: float) -> float:
    values = sorted(values)
    pos = (len(values) - 1) * q
    low = int(pos)
    high = min(low + 1, len(values) - 1)
    frac = pos - low
    return values[low] + (values[high] - values[low]) * frac


def main() -> None:
    table = pq.read_table(SRC, columns=COLS).to_pylist()
    best: dict[str, dict[str, float]] = {}
    for row in table:
        if row["sport"] not in ("Bike", "VirtualRide"):
            continue
        athlete = row["athlete_id"]
        if not athlete:
            continue
        current = best.setdefault(athlete, {})
        for _, column, _ in DURATIONS:
            value = row[column]
            if isinstance(value, (int, float)) and value > 0:
                if value > current.get(column, 0):
                    current[column] = float(value)

    rows = []
    for label, column, seconds in DURATIONS:
        values = [a[column] for a in best.values() if column in a]
        rows.append(
            {
                "duration_s": seconds,
                "duration_label": label,
                "athletes": len(values),
                "median_wkg": round(pct(values, 0.5), 2),
                "p10_wkg": round(pct(values, 0.1), 2),
                "p90_wkg": round(pct(values, 0.9), 2),
                "source_url": URL,
                "licence": "CC0 (GoldenCheetah OpenData)",
            }
        )

    with OUT.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"athletes with any peak: {len(best):,}")
    for r in rows:
        print(
            f"{r['duration_label']:>6}: median {r['median_wkg']} W/kg, "
            f"p10 {r['p10_wkg']}, p90 {r['p90_wkg']}, n {r['athletes']:,}"
        )


if __name__ == "__main__":
    main()
