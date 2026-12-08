# Grand-tour speed by decade — 285 editions, 36 race-decades

> `DT-025` / `CH-016`. Study A4. Built 2026-12-08 from the two winner tables already held:
> `DT-001` (Tour de France, 98 editions) and `DT-024` (Giro and Vuelta, 187 usable editions).
> A4 was blocked on the second and third races' distances; that gap closed with `SRC-015`, so this
> is a drawing and distribution task, not an acquisition.

## What is held

`data/derived/decade-speed.csv` has one row per race and decade that was actually run: 36 rows
covering 285 editions. Each row carries `n`, `p10`, `p25`, `median`, `p75` and `p90` of winning
speed, computed by `scripts/decade_speed.py`.

| Race | Decades | Editions | 2020s median | 2010s median |
|---|---|---|---|---|
| Tour de France | 13 | 98 | 41.82 | 40.06 |
| Giro d'Italia | 13 | 107 | 40.08 | 39.78 |
| Vuelta a España | 10 | 80 | 40.75 | 39.56 |

The Vuelta has ten rows because it did not run in the 1900s and has gaps in the 1930s–1950s; those
decades are absent from the table, not zero. The 1912 Giro is excluded for the reason `CH-015`
excludes it: decided by team classification, no individual winner.

## Method

Percentiles are linear-interpolated order statistics over the editions inside each decade. They are
a description of the sample, not a fitted distribution: with one edition the p10, median and p90 all
equal that edition, and the chart draws a point. No smoothing, no model and no imputation is applied.

Speed is as-ran distance divided by the winner's finishing time, exactly as in `DT-001` and `DT-024`.
It is not a power estimate and not a field average.

## What the chart says

- The 2020s are the fastest decade on record for all three races at the median: 41.82 km/h at the
  Tour, 40.08 at the Giro, 40.75 at the Vuelta.
- The move from the 2010s is smallest at the Giro (+0.30 km/h) and largest at the Tour (+1.76).
- Within-decade spread is often wider than the between-decade move. The Tour's 2020s run from a p10
  of 40.66 to a p90 of 43.62 km/h, which is a bigger range than the whole 2010s-to-2020s shift.
- The early rows are anecdotes: the Tour's 1900s hold two editions (median 25.48 km/h) and the
  Giro's 1900s one (27.26).

## What it cannot say

It cannot rank difficulty across the three races, compare riders across eras, or separate route
design from equipment and training. A decade can be fast because its routes were short and flat.
The 2020s also cover 2020–2026, include the COVID-shortened 2020 season, and rest on six or seven
editions per race, so the latest decade is the least settled row in the table.

## Reproduction

```
python3 scripts/decade_speed.py     # rewrites DT-025, its payload, its manifest and the verification line
node scripts/qms-check.mjs          # hashes DT-025 and checks CH-016 in the registry and both axes
```
