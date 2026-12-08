#!/usr/bin/env python3
"""Derive DT-011 rider careers and the career-survival estimate (CH-008).

Input  data/raw/uci/results_2021_10_08.csv  (727 MB, semicolon-delimited, CC BY 4.0)
Output data/derived/rider-careers.csv       (DT-011) one row per rider
       data/derived/rider-survival.json     Kaplan-Meier step, at-risk table, caveats

Identity. The deposit has NO rider identifier: the columns are sport, discipline,
classification, competition, location, jr_u23_elite_masters, year, class_code,
rank, fullname, last_name, first_name, country, team, gender, age, result, points.
A rider is therefore a (fullname, country) pair. That is the best key the source
supports and it is not perfect: a rider who changes nationality, or whose name is
spelled two ways, becomes two riders, and two riders who share a name and country
become one. The card says so; nothing here claims otherwise.

Window. Road rows only, 2010-2020. The file also carries 2009 and 2021 rows; they
are counted and excluded, never silently dropped.

Careers. duration = last_year - first_year + 1, in years. Two things follow:
  * a rider whose last_year is 2020 is right-censored — still active when the
    window closes, so the career is at least this long;
  * a rider who first appears in 2010 is LEFT-TRUNCATED — the career may have
    started years earlier, which the window cannot see. The median is therefore a
    within-window estimate, not the length of a professional career.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/uci/results_2021_10_08.csv"
OUT = ROOT / "data/derived/rider-careers.csv"
OUT_JSON = ROOT / "data/derived/rider-survival.json"
META = ROOT / "data/derived/rider-careers.meta.json"

FIRST_YEAR, LAST_YEAR = 2010, 2020


def main() -> int:
    csv.field_size_limit(10**7)
    riders: dict[tuple[str, str], dict] = {}
    comp_ids: dict[str, int] = {}

    rows = road = used = 0
    out_of_range: dict[str, int] = defaultdict(int)

    with open(RAW, encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for r in reader:
            rows += 1
            if (r.get("sport") or "").strip().lower() != "road":
                continue
            road += 1
            year_text = (r.get("year") or "").strip()
            if not year_text.isdigit() or not (FIRST_YEAR <= int(year_text) <= LAST_YEAR):
                out_of_range[year_text] += 1
                continue
            name = (r.get("fullname") or "").strip()
            if not name or name == "NA":
                continue
            country = (r.get("country") or "").strip() or "NA"
            key = (name, country)
            year = int(year_text)
            comp = (r.get("competition") or "").strip()
            comp_id = comp_ids.setdefault(comp, len(comp_ids))

            rec = riders.get(key)
            if rec is None:
                rec = {
                    "name": name,
                    "country": country,
                    "gender": (r.get("gender") or "").strip() or "NA",
                    "first": year,
                    "last": year,
                    "years": set(),
                    "races": set(),
                    "placements": 0,
                }
                riders[key] = rec
            rec["first"] = min(rec["first"], year)
            rec["last"] = max(rec["last"], year)
            rec["years"].add(year)
            rec["races"].add(year * 1_000_000 + comp_id)
            rec["placements"] += 1
            used += 1

    # Deterministic ids: sorted by (name, country), not by insertion order.
    ordered = sorted(riders.values(), key=lambda r: (r["name"], r["country"]))
    table = []
    for i, rec in enumerate(ordered, start=1):
        table.append(
            {
                "rider_id": f"R{i:06d}",
                "fullname": rec["name"],
                "country": rec["country"],
                "gender": rec["gender"],
                "first_year": rec["first"],
                "last_year": rec["last"],
                "years_seen": len(rec["years"]),
                "race_years": len(rec["races"]),
                "placements": rec["placements"],
                "duration_years": rec["last"] - rec["first"] + 1,
                "censored": 1 if rec["last"] >= LAST_YEAR else 0,
            }
        )

    with open(OUT, "w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(table[0].keys()))
        writer.writeheader()
        writer.writerows(table)

    # ---- Kaplan-Meier over career length ------------------------------------
    n = len(table)
    durations = sorted({row["duration_years"] for row in table})
    step = []
    survival = 1.0
    greenwood = 0.0
    at_risk = n
    for t in durations:
        events = sum(1 for r in table if r["duration_years"] == t and not r["censored"])
        censored = sum(1 for r in table if r["duration_years"] == t and r["censored"])
        at_risk_here = sum(1 for r in table if r["duration_years"] >= t)
        if at_risk_here > 0 and events:
            survival *= 1 - events / at_risk_here
            greenwood += events / (at_risk_here * (at_risk_here - events)) if at_risk_here > events else 0.0
        se = survival * math.sqrt(greenwood) if greenwood > 0 else 0.0
        step.append(
            {
                "t": t,
                "s": round(survival, 5),
                "lo": round(max(0.0, survival - 1.96 * se), 5),
                "hi": round(min(1.0, survival + 1.96 * se), 5),
                "at_risk": at_risk_here,
                "events": events,
                "censored": censored,
            }
        )

    median = next((row["t"] for row in step if row["s"] <= 0.5), None)
    censored_total = sum(1 for r in table if r["censored"])

    payload = {
        "n": n,
        "censored": censored_total,
        "events": n - censored_total,
        "median_years": median,
        "max_duration": max(r["duration_years"] for r in table),
        "window": f"{FIRST_YEAR}-{LAST_YEAR}",
        "step": step,
        "caveats": [
            "A rider whose last recorded year is 2020 is right-censored: the career is at least as long as observed, not over.",
            "A rider who first appears in 2010 is left-truncated: the career may have begun before the window, so the curve understates how long careers last.",
            "Identity is (fullname, country) because the deposit carries no rider id; nationality changes and name variants split one rider into two, and same-name compatriots merge.",
            "One appearance is not necessarily one season: a rider who raced once in 2013 and never again may have retired, switched discipline, or simply not been in this file.",
            "Road rows only; a rider who moved to track or cyclocross looks like a retirement here.",
        ],
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    meta = {
        "id": "DT-011",
        "path": "data/derived/rider-careers.csv",
        "recipe": "scripts/rider_careers.py",
        "inputs": [
            {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
            {"id": "DT-007", "path": "data/derived/uci-road-race-years.csv"},
        ],
        "output_sha256": digest,
        "rows": len(table),
        "generated": "2026-12-08",
        "licence": "CC BY 4.0 (inherited)",
        "rules": [
            "road rows only, years 2010-2020 inclusive; 2009 and 2021 counted and excluded",
            "rider identity is (fullname, country); the deposit has no rider id",
            "duration_years = last_year - first_year + 1; last_year 2020 is right-censored",
            "rider_id is deterministic: sorted by (fullname, country), then R000001 upward",
        ],
    }
    META.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")

    print(f"rows read {rows:,}; road {road:,}; road rows in window used {used:,}")
    print(f"excluded by year: {dict(sorted(out_of_range.items()))}")
    print(f"DT-011 {len(table):,} riders sha256 {digest}")
    print(f"censored {censored_total:,}; median career {median} years; max {payload['max_duration']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
