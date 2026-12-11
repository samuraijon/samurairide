#!/usr/bin/env python3
"""DT-080: a career survival curve read from the end backwards (study B3).

Input   data/derived/rider-careers.csv   (DT-011, one row per rider)
Output  data/derived/career-reverse.csv  (DT-080)
        data/derived/career-reverse.meta.json

CH-008 runs Kaplan-Meier forward from a rider's first season, treating a rider
still active in 2020 as censored. That curve is left-truncated: a career that
began before 2010 is invisible, and long careers are over-represented among the
riders the window does see.

The reverse curve anchors each rider on the last season and runs backwards. Its
event is an observed debut inside the window (first_year > 2010); a rider whose
first season is 2010 is censored because the career may have started earlier.
Comparing the two on one axis shows the size of the truncation, not a new fact
about riders.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "data/derived/rider-careers.csv"
OUT = ROOT / "data/derived/career-reverse.csv"
META = ROOT / "data/derived/career-reverse.meta.json"
FIRST_YEAR, LAST_YEAR = 2010, 2020


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def km(rows: list[dict], event_key: str, censor_key: str) -> list[dict]:
    """Kaplan-Meier over duration_years; returns a step per integer year."""
    n = len(rows)
    max_t = max(r["duration_years"] for r in rows)
    step = []
    survival = 1.0
    greenwood = 0.0
    for t in range(1, max_t + 1):
        at_risk = sum(1 for r in rows if r["duration_years"] >= t)
        events = sum(1 for r in rows if r["duration_years"] == t and r[event_key])
        censored = sum(1 for r in rows if r["duration_years"] == t and r[censor_key])
        if at_risk and events:
            survival *= 1 - events / at_risk
            if at_risk > events:
                greenwood += events / (at_risk * (at_risk - events))
        se = survival * math.sqrt(greenwood) if greenwood > 0 else 0.0
        step.append(
            {
                "t": t,
                "s": round(survival, 5),
                "lo": round(max(0.0, survival - 1.96 * se), 5),
                "hi": round(min(1.0, survival + 1.96 * se), 5),
                "at_risk": at_risk,
                "events": events,
                "censored": censored,
            }
        )
    return step, n


def main() -> None:
    rows = []
    for r in csv.DictReader(SRC.open(encoding="utf-8")):
        rows.append(
            {
                "duration_years": int(r["duration_years"]),
                "first_year": int(r["first_year"]),
                "last_year": int(r["last_year"]),
            }
        )
    if not rows:
        raise SystemExit("DT-011 is empty")

    # Forward: event = retired inside the window, censored = still active in 2020.
    for r in rows:
        r["f_event"] = r["last_year"] < LAST_YEAR
        r["f_censor"] = r["last_year"] == LAST_YEAR
        # Reverse: event = debut observed, censored = career already running in 2010.
        r["r_event"] = r["first_year"] > FIRST_YEAR
        r["r_censor"] = r["first_year"] == FIRST_YEAR

    forward, n = km(rows, "f_event", "f_censor")
    reverse, _ = km(rows, "r_event", "r_censor")
    by_t = {s["t"]: s for s in forward}
    table = []
    for s in reverse:
        f = by_t[s["t"]]
        table.append(
            {
                "t": s["t"],
                "forward_s": f["s"],
                "forward_lo": f["lo"],
                "forward_hi": f["hi"],
                "forward_at_risk": f["at_risk"],
                "forward_events": f["events"],
                "reverse_s": s["s"],
                "reverse_lo": s["lo"],
                "reverse_hi": s["hi"],
                "reverse_at_risk": s["at_risk"],
                "reverse_events": s["events"],
            }
        )

    with OUT.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(table)

    def median(step: list[dict]) -> int | None:
        return next((s["t"] for s in step if s["s"] <= 0.5), None)

    forward_median = median(forward)
    reverse_median = median(reverse)
    if reverse_median is None:
        raise SystemExit("reverse curve never reaches 0.5; the comparison has no median")

    meta = {
        "id": "DT-080",
        "path": "data/derived/career-reverse.csv",
        "recipe": "scripts/reverse_survival.py",
        "inputs": [{"id": "DT-011", "path": "data/derived/rider-careers.csv"}],
        "output_sha256": sha(OUT),
        "rows": len(table),
        "generated": "2026-12-11",
        "licence": "CC BY 4.0 (inherited from DS-006)",
        "rules": [
            "rider identity, window and duration_years are exactly DT-011's; this table adds no riders",
            "forward curve: event = last_year < 2020, censored = last_year == 2020",
            "reverse curve: event = first_year > 2010, censored = first_year == 2010",
            "Kaplan-Meier on integer years, Greenwood 95% interval, no smoothing",
            "the two curves are the same riders read from opposite ends, not two samples",
        ],
    }
    META.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    first = next(t for t in table if t["t"] == 1)
    print(f"riders {n:,}; forward median {forward_median}; reverse median {reverse_median}")
    print(f"at t=1 forward {first['forward_s']:.5f} reverse {first['reverse_s']:.5f}")
    print(f"at t=3 forward {table[2]['forward_s']:.5f} reverse {table[2]['reverse_s']:.5f}")
    print(f"DT-080 {len(table)} rows sha {meta['output_sha256']}")


if __name__ == "__main__":
    main()
