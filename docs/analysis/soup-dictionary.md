# The Soup — variable dictionary, frozen before the run

> `D1` / `§16`. Committed 2026-12-11 **before** `scripts/soup.py` was run. Under §16 no
> variable may be added after the results are seen; if one is added later, it is a new
> dictionary and a new run, recorded as such.

## Unit

One row is one **race-edition**, 2017–2023, from the UGent corpus (`DT-003`). Rider-race rows are
banned for cross-topic pairs because they are pseudo-replication. The screen runs on the 5,791
editions that carry both a course (GPX) and a winning time.

## Variables

| # | Name | Unit | Definition | Column | Mechanism note |
|---|---|---|---|---|---|
| 1 | `distance_km` | km | As-ran route length | `DT-003.distance_km` | Longer races have more time for fatigue and weather |
| 2 | `vertical_gain_m` | m | Summed positive elevation from the DEM | `DT-003.vertical_gain_m` | Climbing is the main cost in a road race |
| 3 | `climb_per_km` | m/km | `vertical_gain_m / distance_km` | `DT-014.climb_m_per_km` | The same climb over a longer route is easier |
| 4 | `lowest_m` | m | Lowest point on the trace | `DT-003.lowest_m` | Low courses are coastal or valley routes |
| 5 | `highest_m` | m | Highest point on the trace | `DT-003.highest_m` | A summit finish sits high |
| 6 | `pct_paved` | % | Share of distance on paved surface | `DT-003.pct_paved` | Paving changes rolling resistance |
| 7 | `pct_cobbles` | % | Share of distance on cobbles | `DT-003.pct_cobbles` | Cobbles slow the race and select riders |
| 8 | `starters` | count | Riders who started | `DT-003.starters` | Field size sets the depth of the race |
| 9 | `finishers` | count | Riders classified as finishing | `DT-003.finishers` | Survival through the route |
| 10 | `finish_rate` | % | `100 × finishers / starters` | derived | A hard route removes more of the field |
| 11 | `speed_kmh` | km/h | Winner's distance ÷ finishing time | `DT-027.speed_kmh` | The outcome every parcours variable is meant to move |
| 12 | `share_ge6` | fraction | Share of distance at 6% or steeper | `DT-027.share_ge6` | Steep ramps matter more than mean gradient |
| 13 | `steepest_1km_pct` | % | Steepest 1 km window | `DT-027.steepest_1km_pct` | One wall can decide a race |

`season` is carried as a **control**, not a screened variable.

## Exclusions, fixed in advance (tautology filter)

A pair is excluded when one side is a definition of the other:

- `distance_km` × `speed_kmh` — speed is distance divided by time.
- `starters` × `finishers` — a finisher is a starter who finished.
- `starters` × `finish_rate` — the rate is their ratio.
- `finishers` × `finish_rate` — same.
- `vertical_gain_m` × `climb_per_km` — the rate is the total over the same distance.

That leaves **73 testable pairs** from 13 variables.

## Test, fixed in advance

1. Spearman ρ on the complete pairs of each pair; n printed per row.
2. Benjamini–Hochberg at q = 0.05 across all 73 tests.
3. 10,000-shuffle permutation null for every pair that passes BH, and for the ten largest
   absolute ρ whether or not it passes. A pair that looks large but sits inside the null is
   published as a null.
4. Partial Spearman controlling for `season` (rank-residual method), so the screen cannot
   rediscover "later seasons were different".
5. Split-half by era: 2017–2019 against 2020–2023. A pair whose sign flips, or which passes in
   one half only, carries an **unstable** badge.

## Output

`data/derived/soup.csv` (DT-082), a page at `/charts/soup/` (CH-071) showing the 20 largest positive
and 20 largest negative pairs, and a nulls panel. No causal language. This is a screen, and the
page will say so in the same place it shows the numbers.
