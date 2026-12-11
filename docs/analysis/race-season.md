# DT-063 / DT-064 — who wins, and how big a season is

**Charts:** CH-055 `/charts/wins-by-nation/`, CH-056 `/charts/race-days/`.
**Recipe:** `scripts/race_season.py`. **Licence:** CC BY 4.0 (inherited).

## Questions

1. Which country's riders win the most road races in the UCI calendar?
2. How many race editions does a season hold, and how many are stage races?

## Data

- `DT-007`, `data/derived/uci-road-race-years.csv`: 9,749 road race-years, 2010–2020, from the
  UCI results deposit (`SRC-012`, Mendeley `mkzht8948x`, CC BY 4.0). One row is one competition in
  one season; the deposit has no stage field, so a grand tour is one row with its stages pooled.
- `DT-003`, `data/derived/corpus.csv`: 8,094 editions, 2017–2023, from the Janssens Figshare deposit
  (`SRC-013`, CC BY 4.0), each with an `is_stage` flag.

## Results

**Wins by nation.** 9,745 race-years carry a winner's country; 4 do not and are excluded.
119 countries appear. Italy leads with 829 (8.5%), then the Netherlands 800 (8.2%), France 614
(6.3%) and Belgium 611 (6.3%). The top twelve take 5,162 race-years, 53.0% of the total. The other
107 countries share 4,583.

**Season size.** 8,094 editions: 5,594 stage races (69.1%) and 2,500 one-day races. Totals run from
624 in 2020 to 1,623 in 2019. Stage races are 66.7%–72.4% of every season.

## What the numbers do not say

- A race-year is a race, not a stage. Eight stage wins and one overall win both count once.
- No starter list is held, so the page cannot give a win rate by nation. A country with a dense
  calendar has more chances to win.
- The corpus has no stage count and no date, so race *days* cannot be counted. DT-064 counts
  editions, and the page says so.
- Corpus coverage grows: 728 editions in 2017 against 1,481 in 2018. The early step is the deposit,
  not the sport.

## Reproduce

```
python3 scripts/race_season.py
```

Writes `wins-by-nation.csv` (119 rows) and `race-days.csv` (7 rows) with sha256 in each meta file.
