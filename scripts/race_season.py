#!/usr/bin/env python3
"""DT-063 wins by winner nationality, DT-064 editions per season and class.

Input  data/derived/uci-road-race-years.csv  (DT-007, 9,749 race-years 2010-2020)
       data/derived/corpus.csv               (DT-003, 8,094 editions 2017-2023)
Output data/derived/wins-by-nation.csv       (DT-063) one row per winner country
       data/derived/race-days.csv            (DT-064) one row per season

Two limits are built into the numbers, and both are stated on the pages:

* A race-year is not a race in the everyday sense. The UCI deposit has no stage
  field, so a grand tour appears once with every stage's finishers pooled. A
  national tour therefore contributes one win, not eight.
* The corpus has no stage count and no date, so a season's "race days" cannot be
  counted. DT-064 counts race editions, split into one-day and stage races.

Only rows with a winner country enter DT-063; 4 race-years carry no country and
are counted, not guessed.
"""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RACE_YEARS = ROOT / "data/derived/uci-road-race-years.csv"
CORPUS = ROOT / "data/derived/corpus.csv"
OUT_WINS = ROOT / "data/derived/wins-by-nation.csv"
OUT_SEASON = ROOT / "data/derived/race-days.csv"
META_WINS = ROOT / "data/derived/wins-by-nation.meta.json"
META_SEASON = ROOT / "data/derived/race-days.meta.json"

# The twelve countries the page names. Everything else is grouped as "Other".
TOP = ["ITA", "NED", "FRA", "BEL", "GER", "AUS", "USA", "ESP", "DEN", "GBR", "RUS", "POL"]
NAMES = {
    "ITA": "Italy",
    "NED": "Netherlands",
    "FRA": "France",
    "BEL": "Belgium",
    "GER": "Germany",
    "AUS": "Australia",
    "USA": "United States",
    "ESP": "Spain",
    "DEN": "Denmark",
    "GBR": "Great Britain",
    "RUS": "Russia",
    "POL": "Poland",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    rows = list(csv.DictReader(RACE_YEARS.open(encoding="utf-8")))
    counts = Counter(r["winner_country"] for r in rows if r["winner_country"])
    missing = sum(1 for r in rows if not r["winner_country"])
    placed = sum(counts.values())
    countries = len(counts)

    table = []
    running = 0
    for rank, (code, wins) in enumerate(counts.most_common(), start=1):
        running += wins
        table.append(
            {
                "rank": rank,
                "country_code": code,
                "country": NAMES.get(code, code),
                "wins": wins,
                "share_pct": round(wins / placed * 100, 2),
                "cum_share_pct": round(running / placed * 100, 2),
            }
        )

    with OUT_WINS.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(table[0]))
        w.writeheader()
        w.writerows(table)

    corpus = list(csv.DictReader(CORPUS.open(encoding="utf-8")))
    seasons = sorted({r["season"] for r in corpus})
    season_rows = []
    for season in seasons:
        held = [r for r in corpus if r["season"] == season]
        one_day = sum(1 for r in held if r["is_stage"] == "0")
        stage = sum(1 for r in held if r["is_stage"] == "1")
        total = one_day + stage
        season_rows.append(
            {
                "season": season,
                "one_day": one_day,
                "stage_race": stage,
                "total": total,
                "stage_share_pct": round(stage / total * 100, 1) if total else 0.0,
            }
        )

    with OUT_SEASON.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(season_rows[0]))
        w.writeheader()
        w.writerows(season_rows)

    META_WINS.write_text(
        json.dumps(
            {
                "id": "DT-063",
                "path": "data/derived/wins-by-nation.csv",
                "recipe": "scripts/race_season.py",
                "inputs": [
                    {"id": "DT-007", "path": "data/derived/uci-road-race-years.csv"},
                    {"id": "DS-006", "path": "data/raw/uci/results_2021_10_08.csv"},
                ],
                "output_sha256": sha256(OUT_WINS),
                "rows": len(table),
                "licence": "CC BY 4.0 (inherited)",
                "generated": "2026-12-11",
                "rules": [
                    "road race-years 2010-2020 from DT-007; a grand tour is one race-year because the deposit has no stage field",
                    "wins counted once per race-year, not per stage",
                    "rows without a winner country are counted and excluded, never imputed",
                    "share_pct = wins / race-years with a country; rank follows the count",
                ],
                "coverage": {
                    "race_years": len(rows),
                    "with_country": placed,
                    "without_country": missing,
                    "countries": countries,
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    META_SEASON.write_text(
        json.dumps(
            {
                "id": "DT-064",
                "path": "data/derived/race-days.csv",
                "recipe": "scripts/race_season.py",
                "inputs": [
                    {"id": "DT-003", "path": "data/derived/corpus.csv"},
                    {"id": "DS-004", "path": "data/raw/ugent/gpx_files.zip"},
                ],
                "output_sha256": sha256(OUT_SEASON),
                "rows": len(season_rows),
                "licence": "CC BY 4.0 (inherited)",
                "generated": "2026-12-11",
                "rules": [
                    "one row per season 2017-2023 from the corpus",
                    "one_day = is_stage 0; stage_race = is_stage 1",
                    "counts race editions, not race days: the corpus has no stage count or date field",
                ],
                "coverage": {
                    "editions": len(corpus),
                    "seasons": len(seasons),
                    "first": seasons[0],
                    "last": seasons[-1],
                },
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    top_wins = sum(counts[c] for c in TOP)
    print(f"DT-063 {countries} countries, {placed:,} race-years, {missing} without country")
    print(f"  top 12 = {top_wins:,} ({top_wins / placed:.1%}); leader {table[0]['country']} {table[0]['wins']}")
    print("  " + ", ".join(f"{NAMES[c]} {counts[c]}" for c in TOP))
    print(f"DT-064 {len(season_rows)} seasons, {len(corpus):,} editions")
    for r in season_rows:
        print(f"  {r['season']}  one-day {r['one_day']:>4}  stage {r['stage_race']:>4}  total {r['total']:>4}")
    print(f"  sha256 DT-063 {sha256(OUT_WINS)[:16]}  DT-064 {sha256(OUT_SEASON)[:16]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
