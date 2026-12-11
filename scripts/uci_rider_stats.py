#!/usr/bin/env python3
"""Derive three rider tables from the UCI race-results deposit (SRC-012).

Input  data/raw/uci/results_2021_10_08.csv   (727 MB, semicolon-delimited, CC BY 4.0)
Input  data/derived/rider-careers.csv        (DT-011, one row per rider)
Input  data/derived/uci-road-coverage.csv    (DT-008, distinct riders per season)
Output data/derived/rider-wins.csv           (DT-060) share of ranked riders who won
       data/derived/peloton-age.csv          (DT-061) median age of ranked riders
       data/derived/early-win.csv            (DT-062) first-win age against career length

One pass. Road rows only, 2010-2020. Rows outside that window are counted and
excluded, never dropped silently. Rider identity is (fullname, country): the
deposit has no rider id, so a nationality change or a second spelling splits one
rider in two, and two compatriots with the same name merge. That limit ships
with every chart built here.

Age. The `age` column is NOT the rider's age in the race season: it is constant
for a rider across every season in the file, which is the age at the extraction
date (2021-10-08). Season age is therefore `age - (2021 - season)`. The file's own
label is kept in coverage as `age_reference_year` so a later pass can re-check it.
After that correction, 16-60 is kept; anything else is counted as excluded. Age is
still a season figure, not a birth date, so the median describes the field.
"""

from __future__ import annotations

import csv
import hashlib
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data/raw/uci/results_2021_10_08.csv"
CAREERS = ROOT / "data/derived/rider-careers.csv"
COVERAGE = ROOT / "data/derived/uci-road-coverage.csv"
OUT_WINS = ROOT / "data/derived/rider-wins.csv"
OUT_AGE = ROOT / "data/derived/peloton-age.csv"
OUT_EARLY = ROOT / "data/derived/early-win.csv"

FIRST_YEAR, LAST_YEAR = 2010, 2020
AGE_REFERENCE_YEAR = 2021  # age column is age at 2021-10-08, not season age
AGE_MIN, AGE_MAX = 16, 60


def quantile(values: list[int], q: float) -> float:
    """Linear-interpolated quantile, the same convention pandas uses by default."""
    if not values:
        return 0.0
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(ordered) - 1)
    frac = pos - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * frac


def meta(dt_id: str, path: str, rows: int, digest: str, rules: list[str], coverage: dict) -> dict:
    return {
        "id": dt_id,
        "path": path,
        "recipe": "scripts/uci_rider_stats.py",
        "inputs": [
            {"id": "SRC-012", "path": "https://doi.org/10.17632/mkzht8948x.2"},
            {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
            {"id": "DT-011", "path": "data/derived/rider-careers.csv"},
            {"id": "DT-008", "path": "data/derived/uci-road-coverage.csv"},
        ],
        "output_sha256": digest,
        "rows": rows,
        "licence": "CC BY 4.0 (inherited)",
        "generated": "2026-12-11",
        "rules": rules,
        "coverage": coverage,
    }


def write_csv(path: Path, fieldnames: list[str], rows: list[dict]) -> str:
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    csv.field_size_limit(10**7)

    rows_read = road_rows = in_window = ranked_rows = 0
    out_of_window: dict[str, int] = defaultdict(int)
    not_road: dict[str, int] = defaultdict(int)

    season_riders: dict[int, set[tuple[str, str]]] = defaultdict(set)
    season_winners: dict[int, set[tuple[str, str]]] = defaultdict(set)
    season_ages: dict[int, list[int]] = defaultdict(list)
    season_age_excluded: dict[int, int] = defaultdict(int)

    rider_wins: dict[tuple[str, str], int] = defaultdict(int)
    rider_first_win_age: dict[tuple[str, str], int] = {}

    with RAW.open(encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh, delimiter=";")
        for r in reader:
            rows_read += 1
            sport = (r.get("sport") or "").strip().lower()
            if sport != "road":
                not_road[sport] += 1
                continue
            road_rows += 1
            year_text = (r.get("year") or "").strip()
            if not year_text.isdigit() or not (FIRST_YEAR <= int(year_text) <= LAST_YEAR):
                out_of_window[year_text] += 1
                continue
            in_window += 1
            year = int(year_text)
            rank_text = (r.get("rank") or "").strip()
            if not rank_text.isdigit():
                continue
            ranked_rows += 1
            name = (r.get("fullname") or "").strip()
            if not name or name == "NA":
                continue
            country = (r.get("country") or "").strip() or "NA"
            key = (name, country)
            season_riders[year].add(key)

            age_text = (r.get("age") or "").strip()
            season_age = None
            if age_text.isdigit():
                season_age = int(age_text) - (AGE_REFERENCE_YEAR - year)
            if season_age is not None and AGE_MIN <= season_age <= AGE_MAX:
                season_ages[year].append(season_age)
            else:
                season_age_excluded[year] += 1

            if int(rank_text) == 1:
                season_winners[year].add(key)
                rider_wins[key] += 1
                if season_age is not None and AGE_MIN <= season_age <= AGE_MAX:
                    prior = rider_first_win_age.get(key)
                    rider_first_win_age[key] = season_age if prior is None else min(prior, season_age)

    dt008 = {int(r["year"]): int(r["distinct_riders"])
            for r in csv.DictReader(COVERAGE.open(encoding="utf-8"))}

    # ---- DT-060: winners share -------------------------------------------------
    all_rider_keys: set[tuple[str, str]] = set()
    for keys in season_riders.values():
        all_rider_keys |= keys
    all_winners = set(rider_wins)
    wins_rows = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        riders = len(season_riders[year])
        won = len(season_winners[year])
        wins_rows.append(
            {
                "season": year,
                "ranked_riders": riders,
                "riders_won": won,
                "share_pct": round(100 * won / riders, 2) if riders else 0.0,
                "wins_total": sum(rider_wins[k] for k in season_winners[year]),
            }
        )
    wins_digest = write_csv(
        OUT_WINS,
        ["season", "ranked_riders", "riders_won", "share_pct", "wins_total"],
        wins_rows,
    )
    (OUT_WINS.with_suffix(".meta.json")).write_text(
        json.dumps(
            meta(
                "DT-060",
                "data/derived/rider-wins.csv",
                len(wins_rows),
                wins_digest,
                [
                    "road rows only, years 2010-2020 inclusive; other sports and years counted and excluded",
                    "a ranked rider is a row with a numeric rank; winner = rank 1",
                    "rider identity is (fullname, country); the deposit has no rider id",
                    "riders_won counts distinct winners in the season, not wins: a rider who wins twice counts once",
                    "ranked_riders here counts (fullname, country) pairs; DT-008 counts full names only, so this pass is equal or larger by the number of same-name riders in different countries",
                ],
                {
                    "rows_read": rows_read,
                    "road_rows": road_rows,
                    "road_rows_in_window": in_window,
                    "ranked_rows": ranked_rows,
                    "distinct_riders": len(all_rider_keys),
                    "distinct_winners_2010_2020": len(all_winners),
                    "share_pct_2010_2020": round(100 * len(all_winners) / len(all_rider_keys), 2),
                    "age_reference_year": AGE_REFERENCE_YEAR,
                    "distinct_riders_by_year": {str(y): len(season_riders[y]) for y in range(FIRST_YEAR, LAST_YEAR + 1)},
                    "mismatch_vs_DT008": [
                        {"season": y, "this_pass": len(season_riders[y]), "dt008": dt008.get(y)}
                        for y in range(FIRST_YEAR, LAST_YEAR + 1)
                        if dt008.get(y) != len(season_riders[y])
                    ],
                },
            ),
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # ---- DT-061: peloton age ---------------------------------------------------
    age_rows = []
    for year in range(FIRST_YEAR, LAST_YEAR + 1):
        ages = season_ages[year]
        usable = len(ages)
        excluded = season_age_excluded[year]
        age_rows.append(
            {
                "season": year,
                "ranked_rows": usable + excluded,
                "ages_used": usable,
                "ages_excluded": excluded,
                "coverage_pct": round(100 * usable / (usable + excluded), 1) if (usable + excluded) else 0.0,
                "median_age": round(quantile(ages, 0.5), 1),
                "p25_age": round(quantile(ages, 0.25), 1),
                "p75_age": round(quantile(ages, 0.75), 1),
                "mean_age": round(sum(ages) / usable, 2) if usable else 0.0,
            }
        )
    age_digest = write_csv(
        OUT_AGE,
        ["season", "ranked_rows", "ages_used", "ages_excluded", "coverage_pct",
         "median_age", "p25_age", "p75_age", "mean_age"],
        age_rows,
    )
    (OUT_AGE.with_suffix(".meta.json")).write_text(
        json.dumps(
            meta(
                "DT-061",
                "data/derived/peloton-age.csv",
                len(age_rows),
                age_digest,
                [
                    "road rows only, 2010-2020; ranked rows only, because an unranked row has no finish",
                    "the `age` column is age at 2021-10-08, constant per rider; season age = age - (2021 - season)",
                    "season age kept only when 16-60; everything else counted in ages_excluded",
                    "median, p25 and p75 use linear interpolation between order statistics",
                    "age is the rider's age in that season, not a birth date, so the line is a season figure",
                    "coverage_pct = ages_used / ranked rows with a name",
                ],
                {
                    "rows_read": rows_read,
                    "ranked_rows": ranked_rows,
                    "ages_used": sum(len(v) for v in season_ages.values()),
                    "ages_excluded": sum(season_age_excluded.values()),
                    "line_median_2010": age_rows[0]["median_age"],
                    "line_median_2020": age_rows[-1]["median_age"],
                },
            ),
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # ---- DT-062: early win against career length ------------------------------
    careers = list(csv.DictReader(CAREERS.open(encoding="utf-8", newline="")))
    groups: dict[str, list[dict]] = {
        "won at 23 or younger": [],
        "won at 24 or older": [],
        "never won": [],
    }
    unjoined_winners = 0
    for c in careers:
        key = (c["fullname"], c["country"])
        first_age = rider_first_win_age.get(key)
        if key in rider_wins and first_age is None:
            # won, but the winning row's age was missing or out of range
            group = "won, age unknown"
            groups.setdefault(group, []).append(c)
            continue
        if first_age is None:
            group = "never won"
        elif first_age <= 23:
            group = "won at 23 or younger"
        else:
            group = "won at 24 or older"
        groups[group].append(c)
    unjoined_winners = sum(1 for k in rider_wins if k not in {(c["fullname"], c["country"]) for c in careers})

    early_rows = []
    for label in ("won at 23 or younger", "won at 24 or older", "never won", "won, age unknown"):
        members = groups.get(label, [])
        if not members:
            continue
        durations = [int(c["duration_years"]) for c in members]
        censored = sum(1 for c in members if c["censored"] == "1")
        early_rows.append(
            {
                "group": label,
                "riders": len(members),
                "median_career_years": round(quantile(durations, 0.5), 1),
                "p25_career_years": round(quantile(durations, 0.25), 1),
                "p75_career_years": round(quantile(durations, 0.75), 1),
                "share_5plus_pct": round(100 * sum(1 for d in durations if d >= 5) / len(durations), 1),
                "still_active_2020_pct": round(100 * censored / len(members), 1),
            }
        )
    early_digest = write_csv(
        OUT_EARLY,
        ["group", "riders", "median_career_years", "p25_career_years", "p75_career_years",
         "share_5plus_pct", "still_active_2020_pct"],
        early_rows,
    )
    (OUT_EARLY.with_suffix(".meta.json")).write_text(
        json.dumps(
            meta(
                "DT-062",
                "data/derived/early-win.csv",
                len(early_rows),
                early_digest,
                [
                    "group is set by the rider's first rank-1 finish inside 2010-2020, not by a career first win before the window",
                    "winner age is corrected to season age: age at 2021-10-08 minus (2021 - season)",
                    "career length is duration_years from DT-011: last_year - first_year + 1 within the window",
                    "a rider first seen in 2010 is left-truncated; a rider still active in 2020 is right-censored",
                    "riders whose winning row carried no usable age are kept as a separate group, never guessed into a band",
                    "descriptive only: no model, no causal reading",
                ],
                {
                    "careers": len(careers),
                    "winners_in_window": len(rider_wins),
                    "winners_not_in_DT011": unjoined_winners,
                    "groups": {r["group"]: r["riders"] for r in early_rows},
                },
            ),
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    # ---- cross-check against DT-008 -----------------------------------------
    mismatches = [
        {"season": y, "this_pass": r["ranked_riders"], "dt008": dt008.get(y)}
        for y, r in zip(range(FIRST_YEAR, LAST_YEAR + 1), wins_rows)
        if dt008.get(y) != r["ranked_riders"]
    ]
    print(f"rows read {rows_read:,}; road {road_rows:,}; in window {in_window:,}; ranked {ranked_rows:,}")
    print(f"excluded by sport: {dict(sorted(not_road.items()))}")
    print(f"excluded by year: {dict(sorted(out_of_window.items()))}")
    print(f"DT-060 {len(wins_rows)} seasons, distinct riders {len(all_rider_keys):,}, "
          f"winners {len(all_winners):,} ({100 * len(all_winners) / len(all_rider_keys):.2f}%)")
    for r in wins_rows:
        print(f"  {r['season']}  riders {r['ranked_riders']:>6,}  won {r['riders_won']:>5,}  "
              f"share {r['share_pct']:>5.2f}%")
    print(f"DT-061 {len(age_rows)} seasons, ages used {sum(len(v) for v in season_ages.values()):,}, "
          f"excluded {sum(season_age_excluded.values()):,}")
    for r in age_rows:
        print(f"  {r['season']}  median {r['median_age']:>4}  p25 {r['p25_age']:>4}  p75 {r['p75_age']:>4}  "
              f"coverage {r['coverage_pct']:>5.1f}%")
    print(f"DT-062 groups: {[(r['group'], r['riders'], r['median_career_years']) for r in early_rows]}")
    print(f"winners not found in DT-011: {unjoined_winners}")
    print(f"DT-008 rider-count mismatches: {mismatches or 'none'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
