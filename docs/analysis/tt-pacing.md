# 20 km time-trial pacing — H3

> `DT-121` / `CH-090`, built 2026-12-20. PR-003 was registered in `docs/analysis/PREREG.md` at
> `3bdda55` before any per-second pacing outcome was read. H3 carried a written disposition while
> the source was said to have no time-trial label; a re-check found that the held `activities` table's
> free-text `sport` field often holds the activity title, including explicit time-trial terms, so an
> explicit proxy rule was registered and tested. Only the eight timeseries shards holding the
> selected athletes were streamed and deleted; no raw shard is held or committed.

## Question and preregistration

- **Question:** in rides labelled as a 20 km time trial, does the opening half start above the
  athlete's recorded threshold power, and how much lower is power in the second half?
- **Registration:** PR-003 in `docs/analysis/PREREG.md`, first committed at `3bdda55`; the hash is
  recorded in the entry by the next commit (`38d5c2b`) before the analysis ran.
- **Selection rule:** from the held `activities` table, `sport` free text matches a time-trial term
  (`time trial`, `ITT`, `TT`, `CLM`, `contre-la-montre`, `zeitfahren`) with no session modifier
  (`recovery`, `easy`, warm-up/`WU`, pre-ride, `recce`, test/testing, workout, drill, bike fit,
  commute, cooldown); `total_distance` 18.0–22.0 km; `has_timeseries` true; finite `cp_setting > 0`.
  Timeseries quality thresholds: power coverage >= 95%, at least 600 s valid power in each half,
  finite positive half power. No ride was dropped for its pacing.
- **Outcome:** primary `first_half_cp_pct = 100 * first_half_power_w / cp_setting`. Halves split by
  cumulative valid riding time: `dt` is the `time_s` difference from the previous sample, clamped
  0–5 s, first sample 0; valid = finite time and power; first half = intervals before cumulative
  valid time reaches half of total valid time; half power = `sum(power_w * dt) / sum(dt)` over valid
  intervals. Secondary: `half_diff_w = first_half_power_w - second_half_power_w`, the mean of the two
  halves, and `start_above_cp` = 1 if the first half exceeds `cp_setting`.
- **Uncertainty and decision rule:** 95% athlete-cluster bootstrap percentile interval with 10,000
  resamples of `athlete_id` clusters (all rides of an athlete move together), seed `20261220`.
  Directional claim requires median > 100% of `cp_setting` and CI lower bound > 100; a material start
  is a median of at least 105%. Below 30 rides or 5 athletes, publish descriptively only. Secondary:
  median `half_diff_w` with the same interval and a descriptive Bland–Altman summary.

## Method

- Source: GoldenCheetah OpenData `SRC-027` (`DS-027`). Selection from the held `activities` table
  (9 shards under `DS-027`, hash-verified against `DT-095`); per-second samples from the unheld
  92-shard `timeseries` table (46.95 GB, `LIM-016`, accepted not held).
- Candidate counts from the held metadata: 21 rides match a time-trial term and the 18.0–22.0 km
  band; one recovery-titled ride and one ride without `cp_setting` are excluded, leaving 19
  candidates from 8 athletes. One candidate failed the 95% power-coverage floor, leaving 18 rides
  from 7 athletes in `DT-121`.
- Recipe `scripts/goldencheetah_tt_pacing.py` streamed the 8 timeseries shards that hold those
  athletes (`part-00007`, `part-00017`, `part-00021`, `part-00037`, `part-00056`, `part-00066`,
  `part-00079`, `part-00091`), verified each by size and SHA-256 against `DT-095`, read the
  candidate rows in parquet row groups, and deleted each raw shard. No raw shard is held.
- Point estimates are computed from the rounded table values; repeated rides per athlete are kept
  and handled by the athlete-cluster bootstrap.

## Result

| Quantity | Value |
|---|---:|
| Eligible rides | 18 |
| Athletes | 7 |
| Years | 2013–2019 |
| Median `first_half_cp_pct` | 54.35% of recorded CP |
| 95% athlete-cluster bootstrap CI | 53.40% to 107.90% |
| Rides starting above CP | 27.78% (95% CI 8.57% to 85.71%) |
| Median first half / second half power | 166.4 W / 183.6 W |
| Median whole-ride power | 171.2 W |
| Median recorded threshold (`cp_setting`) | 292.5 W |
| Median first minus second half | +2.35 W (95% CI -22.20 to +19.10 W) |
| Bland–Altman mean difference (first minus second) | -9.67 W (SD 30.12 W) |
| Bland–Altman 95% limits of agreement | -68.71 to +49.37 W |
| Median distance / duration | 19.98 km / 2,390.5 s (39.8 min) |

- **Primary result fails as registered:** the median is 54.35% of recorded CP, and the 95% interval
  lower bound (53.40%) is below 100%, so the above-threshold claim is falsified. Only 27.78% of
  rides put the opening half above the recorded threshold. Under PR-003 the chart is published with
  the failure in its title, and with fewer than 30 rides it is descriptive only and makes no
  population claim.
- **Secondary pacing contrast is uncertain:** median first-minus-second-half power is +2.35 W with
  an interval from -22.20 to +19.10 W; the Bland–Altman mean difference is -9.67 W with wide limits
  (-68.71 to +49.37 W). A positive split is not established.
- The chart `CH-090` at `/charts/tt-pacing/` prints the opening-half threshold scatter with the
  median and its interval, the above-threshold share, and the Bland–Altman panel.

## Limits

- The time-trial label is free text from `activities.sport` (often the activity title). It matches
  race titles (TT, CLM, Zeitfahren) but also easier rides on a time-trial bike; several rides here
  average roughly half their recorded threshold, so the label does not guarantee a race effort. No
  post-hoc effort filter was added; that would be a new preregistered study.
- Small self-selected sample: 18 rides from 7 athletes, below the registered 30-ride descriptive
  floor; repeated rides by two athletes dominate, and every cluster resample moves only seven
  clusters, so intervals are wide.
- `cp_setting` is the athlete's recorded threshold setting in GoldenCheetah at the activity, not a
  laboratory threshold test; it can be stale.
- Road and virtual rides (Zwift, SZR) are mixed; terrain, weather, body mass and W′ are not held;
  power meters are not laboratory-calibrated.
- Only 8 of the 92 timeseries shards were needed and were streamed and deleted; the raw table is not
  held (`LIM-016`, accepted).

## Files

- Preregistration: `docs/analysis/PREREG.md` (PR-003, first commit `3bdda55`).
- Recipe: `scripts/goldencheetah_tt_pacing.py`.
- Table: `data/derived/goldencheetah-tt-pacing.csv` (`DT-121`, 18 rows, sha256
  `d17948b8645860cd819764d9e6d1abccca518611fbde995492abdfaeddbdba1b`) and `.meta.json`.
- Chart: `src/pages/charts/tt-pacing.astro`; results: `analysis/tt-pacing/results.json`.
- Catalogue row: H3 moved from Disposition to Executed on 2026-12-20.
