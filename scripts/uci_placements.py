#!/usr/bin/env python3
"""Derive road placements from the UCI race-results deposit (Mendeley mkzht8948x).

Input  data/raw/uci/results_2021_10_08.csv   (727 MB, semicolon-delimited, CC BY 4.0)
Output data/derived/uci-road-race-years.csv  one row per race-year 2010-2020
       data/derived/uci-road-coverage.csv    one row per year, chart-ready

The deposit covers every UCI discipline from 2009 to 2021. Only `sport == road`
is used: the corpus here is road racing, and mixing track or BMX placements into
a road coverage figure would inflate it.

A "race-year" is the tuple (year, competition, location, discipline,
classification, class_code, gender, category). It is NOT one stage: the deposit
carries no stage or date field, so a three-week grand tour appears as one
race-year with every stage's finishers pooled. That is why `ranked_rows` for the
Giro runs to five figures. `ranked_rows` is also the nearest thing to a field
size the deposit offers, and it is not a starter list: riders who did not finish
have no rank.

Rows outside 2010-2020 are counted and reported, never silently dropped.
"""

from __future__ import annotations

import csv
import sys
from collections import Counter, defaultdict

RAW = "data/raw/uci/results_2021_10_08.csv"
EDITIONS = "data/derived/uci-road-race-years.csv"
COVERAGE = "data/derived/uci-road-coverage.csv"
SOURCE = "DS-006"
LICENCE = "CC BY 4.0"

FIRST_YEAR, LAST_YEAR = 2010, 2020


def main() -> int:
    csv.field_size_limit(10**7)
    editions: dict[tuple, dict] = {}
    year_rows = Counter()
    year_ranked = Counter()
    year_women = Counter()
    year_riders: dict[str, set] = defaultdict(set)
    out_of_range = Counter()
    rows = 0
    road = 0

    with open(RAW, encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for r in reader:
            rows += 1
            if (r.get("sport") or "").strip().lower() != "road":
                continue
            road += 1
            year = (r.get("year") or "").strip()
            if not year.isdigit() or not (FIRST_YEAR <= int(year) <= LAST_YEAR):
                out_of_range[year] += 1
                continue

            key = (
                year,
                (r.get("competition") or "").strip(),
                (r.get("location") or "").strip(),
                (r.get("discipline") or "").strip(),
                (r.get("classification") or "").strip(),
                (r.get("class_code") or "").strip(),
                (r.get("gender") or "").strip(),
                (r.get("jr_u23_elite_masters") or "").strip(),
            )
            e = editions.get(key)
            rank_raw = (r.get("rank") or "").strip()
            rank = int(rank_raw) if rank_raw.isdigit() else None

            if e is None:
                e = editions[key] = {
                    "rows": 0, "ranked": 0, "best": None, "winner": "",
                    "winner_team": "", "winner_country": "", "winner_age": "", "winner_result": "",
                }
            e["rows"] += 1
            if rank is None:
                continue
            e["ranked"] += 1
            year_ranked[year] += 1
            year_rows[year] += 1
            name = (r.get("fullname") or "").strip()
            if name:
                year_riders[year].add(name)
            if (r.get("gender") or "").strip().upper() == "F":
                year_women[year] += 1
            if e["best"] is None or rank < e["best"]:
                e["best"] = rank
                if rank == 1:
                    e["winner"] = name
                    e["winner_team"] = (r.get("team") or "").strip()
                    e["winner_country"] = (r.get("country") or "").strip()
                    e["winner_age"] = (r.get("age") or "").strip()
                    e["winner_result"] = (r.get("result") or "").strip()

    order = sorted(editions)
    with open(EDITIONS, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["year", "competition", "location", "discipline", "classification", "class_code",
                    "gender", "category", "ranked_rows", "all_rows", "winner", "winner_team",
                    "winner_country", "winner_age", "winner_result", "source_id", "licence"])
        for k in order:
            e = editions[k]
            w.writerow([k[0], k[1], k[2], k[3], k[4], k[5], k[6], k[7], e["ranked"], e["rows"],
                        e["winner"], e["winner_team"], e["winner_country"], e["winner_age"],
                        e["winner_result"], SOURCE, LICENCE])

    year_editions = Counter(k[0] for k in order)
    with open(COVERAGE, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\r\n")
        w.writerow(["year", "race_years", "ranked_rows", "distinct_riders", "women_ranked_rows",
                    "source_id", "licence"])
        for year in sorted(year_editions):
            w.writerow([year, year_editions[year], year_ranked[year], len(year_riders[year]),
                        year_women[year], SOURCE, LICENCE])

    total_ranked = sum(year_ranked.values())
    print(f"read {rows:,} rows, {road:,} road")
    print(f"race-years 2010-2020: {len(order):,}   ranked placements: {total_ranked:,}")
    print(f"distinct riders: {len(set().union(*year_riders.values())) if year_riders else 0:,}")
    print("road rows per year:", dict(sorted(year_rows.items())))
    print("excluded road rows by year (outside 2010-2020):", dict(sorted(out_of_range.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
