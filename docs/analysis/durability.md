# Durability after 3,000 kJ — H2

> `DT-119` → `DT-120` / `CH-089`, built 2026-12-20. PR-002 was registered in
> `docs/analysis/PREREG.md` at `73688ad` before any outcome aggregate was computed from `DT-119`.
> H2 carried a written disposition while the raw 46.95 GB timeseries table was unheld under
> `LIM-016`; the 92-shard stream now provides one early/late power contrast per long ride without
> holding, re-downloading or committing any raw shard.

## Question and preregistration

- **Question:** in rides that reach 3,000 kJ of integrated work, how much lower is time-weighted mean
  power after 3,000 kJ than in the opening 1,000 kJ?
- **Registration:** PR-002 in `docs/analysis/PREREG.md`, first committed at `73688ad`; the hash is
  recorded in the entry by the next commit (`d315769`) before the analysis ran.
- **Outcome:** `power_change_pct = 100 * (late_power_w - early_power_w) / early_power_w`.
  Early bucket = samples whose cumulative work before the sample is below 1,000 kJ; late bucket =
  samples whose cumulative work before the sample is at least 3,000 kJ; the 1,000–3,000 kJ gap is a
  washout. Bucket power is time-weighted mean power (`sum(power_w * dt) / sum(dt)`, `dt` clamped
  0–5 s; missing power contributes no work).
- **Inclusion thresholds:** all fixed before reading outcomes: `work_kj >= 3000`, `early_time_s >= 600`,
  `late_time_s >= 600`, `power_coverage_pct >= 95.0`, finite `early_power_w > 0`,
  `late_power_w >= 0` and `power_change_pct`. No ride was dropped for the size or sign of its change.
- **Uncertainty and decision rule:** 95% athlete-cluster bootstrap percentile interval with 10,000
  resamples of `athlete_id` clusters (all rides of an athlete move together), seed `20261220`.
  Directional claim requires median < 0 and CI upper bound < 0; a material fade is median <= -10%.
  Secondary test: Spearman rank correlation of `power_change_pct` with `work_kj`, same cluster
  bootstrap, plus medians by sample work tertiles.

## Method

- Source: GoldenCheetah OpenData `SRC-027` (`DS-027`), 92 timeseries shards streamed one at a time
  and deleted; derived table `DT-119` (`data/derived/goldencheetah-activity-work.csv`, 31,729 rides,
  sha256 `2406ce7bb06ec4e8ef282089171750cc6f84bb0fc5c32e0d9b8158a9f36ac8e0`).
- Recipe `scripts/goldencheetah_durability.py` verifies the `DT-119` hash, applies the PR-002 filter
  and writes `DT-120` (`data/derived/goldencheetah-durability.csv`, 27,585 rows, 2,476 athletes,
  sha256 `c4b0f0bf7aa85a5b7bddb957806719adf8438d770d41a93237ce5f43feb6680d`).
  Exclusions from `DT-119`: 15 rides with an early window under 600 s and 4,129 with a late window
  under 600 s; no rows failed the work floor, power coverage or finite-change check after those.
- Point estimate is the median across rides (a paired early-versus-late contrast inside each ride);
  repeated rides by one athlete are kept and handled by the athlete-cluster bootstrap. Tertile cut
  points are linear-interpolated sample tertiles of `work_kj`.

## Result

| Quantity | Value |
|---|---:|
| Eligible rides | 27,585 |
| Athletes | 2,476 |
| Median `power_change_pct` | -12.4% |
| 95% athlete-cluster bootstrap CI | -13.1% to -11.7% |
| Rides with lower late power | 76.31% |
| Rides at or below -10% | 55.92% |
| Median early power | 191.0 W |
| Median late power | 166.9 W |
| Work range | 3,001.6–50,073.6 kJ (median 3,563.1 kJ) |
| Median duration | 22,112 s (6.1 h) |
| Spearman rho, work vs change | +0.1588 (95% CI +0.1388 to +0.1790) |
| Work tertile medians | -16.9% · -10.1% · -11.1% |

- **Primary result passes:** the whole 95% interval lies below -10%, so under PR-002 the fall is
  both distinguishable from zero and material.
- **Secondary result fails as registered:** PR-002 expected a negative rank association with total
  work (more work, deeper fall). The observed association is positive and the tertile medians are not
  monotone: the lowest work third fades most (-16.9%), the middle third least (-10.1%), the highest
  third -11.1%. This is reported as a failed secondary hypothesis, not reinterpreted after the fact.
- The chart `CH-089` at `/charts/durability/` prints the median, cluster-bootstrap interval, histogram
  of `power_change_pct`, work-tertile medians and the secondary association.

## Limits

- Observational, self-selected GoldenCheetah rides that already reached 3,000 kJ; not a random sample
  of cyclists and not a controlled depletion test.
- No sport, terrain, temperature, body mass, threshold or W′ fields; early and late windows have
  different lengths; power meters are not laboratory-calibrated; pacing, fuelling and stops are
  uncontrolled.
- Repeated rides by one athlete are clustered in the bootstrap, but confounding and selection remain.
- Raw timeseries shards are not held, re-downloaded or committed (`LIM-016`, accepted).

## Files

- Preregistration: `docs/analysis/PREREG.md` (PR-002, first commit `73688ad`).
- Recipe: `scripts/goldencheetah_durability.py`.
- Tables: `data/derived/goldencheetah-activity-work.csv` (`DT-119`),
  `data/derived/goldencheetah-durability.csv` (`DT-120`), and their `.meta.json` files.
- Chart: `src/pages/charts/durability.astro`; results: `analysis/durability/results.json`.
- Catalogue row: H2 moved from Disposition to Executed on 2026-12-20.
