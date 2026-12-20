# PREREG — pre-analysis registration

> Owner: Methods Reviewer · effective 2026-12-11 · status: prospective
> Applies to every analysis that tests a relationship. Read with `data/variables.csv`.

## Why this file exists

The plan's Phase 4 asks for analysis with a pre-registration, matched models and a stated
uncertainty. The order matters: a hypothesis written after the result is a description, not a test.
This file freezes the fields before the data is read for that test.

It does not retroactively bless work done before it. The published charts and the charted studies are
**retrospective**: they carry a method, an n, a source, a licence and limits, and the modelled ones
carry an uncertainty measure, but they were not pre-registered. They are not relabelled here.

## The rule

1. A new analysis that tests a relationship gets a section in this file, committed **before** the
   test is run. The commit hash is the proof of order.
2. A purely descriptive chart whose unit is a complete population — every edition of one race, every
   route in a deposit — does not need a hypothesis, but it must say in its record that it is
   descriptive and name the population.
3. No predictor marked banned in `data/variables.csv` may appear in a registered model.
4. A failed falsifier still publishes. The failure goes in the title, not in a footnote.
5. An `exploratory` label is allowed. An unlabelled exploratory test is not.

## The entry template

```markdown
### PR-00N — <short name>

- **Question:** one sentence, in the reader's words.
- **Unit:** what one row is.
- **Data:** source and derived-table IDs, with the retrieval hash.
- **n rule:** the inclusion rule and the expected n, written before the count.
- **Outcome:** the variable, its unit and its source column.
- **Predictors:** each with a mechanism note.
- **Banned:** the predictors excluded by `variables.csv`, and why.
- **Model:** the test or model, including the within-unit or between-unit statement.
- **Uncertainty:** the interval and its name (Wilson, Greenwood, posterior, IQR, R²).
- **Falsifier:** the result that would make the claim fail, with a direction.
- **Decision rule:** what ships on a pass, a fail and an inconclusive result.
- **Registered:** date, commit, author role.
```

## The precedent already in the repository

The Soup (`CH-071`) is the one run that followed this order. Its 73-pair dictionary was committed
at `1a450f3` before the screen ran, the test is Spearman with Benjamini–Hochberg at q = 0.05 and a
10,000-shuffle permutation null, and the nulls are published beside the hits (`DT-082`). That is the
standard a new registration is held to.

## What is registered now

**PR-002 (H2 durability)** is registered below, before any outcome aggregate was computed from
`DT-119`. **PR-003 (H3 20 km time-trial pacing)** is registered at the end of this file, before any
per-second pacing outcome was read: a re-check of the held GoldenCheetah `activities` table found that
its free-text `sport` field often holds the activity title, including explicit time-trial terms, so
an explicit proxy rule can select rides for H3. The Soup (`CH-071`) remains the retrospective
precedent described above. The next analysis fills an entry here first, then writes its recipe.

### PR-002 — H2 durability after 3,000 kJ

- **Question:** In long rides that reach 3,000 kJ of integrated work, how much lower is time-weighted
  mean power after 3,000 kJ than in the opening 1,000 kJ?
- **Unit:** one ride (one activity) for the paired early-versus-late contrast; `athlete_id` is the
  resampling cluster because athletes contribute more than one ride.
- **Data:** GoldenCheetah OpenData `SRC-027` (`DS-027`), 92 timeseries shards streamed one at a time
  and deleted under `LIM-016`; derived table `DT-119`
  (`data/derived/goldencheetah-activity-work.csv`, sha256
  `2406ce7bb06ec4e8ef282089171750cc6f84bb0fc5c32e0d9b8158a9f36ac8e0`), which holds every activity
  with recorded power and integrated work of at least 3,000 kJ. No raw shard is held, re-downloaded
  or committed by this test.
- **n rule:** include every `DT-119` row that satisfies all of these thresholds before any outcome
  value is inspected: integrated `work_kj >= 3000` (already the `DT-119` inclusion threshold),
  `early_time_s >= 600` and `late_time_s >= 600` (both buckets have at least 10 minutes of observed
  time), `power_coverage_pct >= 95.0` (at least 95% of samples carry finite power), and non-empty
  finite `early_power_w > 0`, `late_power_w >= 0` and `power_change_pct`. Expected n is all
  `work_ge_3000kj_complete` rows recorded in the `DT-119` metadata (27,585 of 31,729 rides, from up to
  2,600 athletes). No row is dropped for the size or sign of `power_change_pct`.
- **Outcome:** `power_change_pct`, the within-ride percentage change in time-weighted mean power:
  `100 * (late_power_w - early_power_w) / early_power_w` (negative means late-ride power is lower).
  The early bucket is every sample whose cumulative work before that sample is below 1,000 kJ; the late
  bucket is every sample whose cumulative work before that sample is at least 3,000 kJ; the 1,000–3,000
  kJ gap is excluded as a washout. Bucket power is `sum(power_w * dt) / sum(dt)` over samples with
  finite time and power, where `dt` is the time since the previous sample clamped to 0–5 s; missing
  power contributes no work. `work_kj = sum(power_w * dt) / 1000`; `power_coverage_pct` is its
  percentage of all samples.
- **Predictors:** primary predictor is the within-ride accumulated-work contrast (late bucket at
  >=3,000 kJ against early bucket at <1,000 kJ), paired inside each activity; mechanism: glycogen
  depletion, neuromuscular fatigue and pacing drift reduce sustainable power as work accumulates.
  Secondary predictor is `work_kj` (total integrated work), mechanism: longer or harder rides should
  show greater depletion; tested only as a descriptive rank association.
- **Banned:** `early_power_w`, `late_power_w` and `power_change_pct` are definitional terms of the
  outcome; `power_coverage_pct`, `n_samples`, `n_power`, `early_time_s` and `late_time_s` are
  selection or measurement-quality fields; `distance_m` and `duration_s` are not used as predictors
  because they are consequences of work and duration, not independent mechanisms. No predictor
  marked banned in `data/variables.csv` is used.
- **Model:** no regression and no imputation. Primary estimate: median `power_change_pct` across
  eligible rides (a paired within-ride contrast). Secondary estimates: Spearman rank correlation
  between `work_kj` and `power_change_pct`, and medians of `power_change_pct` by sample tertiles of
  `work_kj` (tertile cut points computed from eligible rides and reported). Repeated rides per
  athlete are retained; clustering is handled in the uncertainty, not by collapsing to one row per
  athlete.
- **Uncertainty:** 95% athlete-cluster bootstrap percentile interval with 10,000 resamples of
  `athlete_id` clusters (all rides of a resampled athlete move together), fixed seed `20261220`, for
  the median `power_change_pct` and for the secondary Spearman correlation. No normal-theory
  approximation. The chart prints the median, its interval, the share of rides that decline, and the
  secondary work association.
- **Falsifier:** the directional hypothesis is falsified if median `power_change_pct >= 0`, or if the
  95% interval upper bound is `>= 0` (the decline is not distinguishable from zero). A **material**
  fade is pre-defined as a median at or below `-10%`; if the interval upper bound is below 0 but the
  lower bound is above `-10%`, the result is a measurable decline smaller than the material
  threshold. The secondary association is falsified if the 95% interval for Spearman rho includes 0
  or lies above 0.
- **Decision rule:** with at least 1,000 eligible rides and 100 athletes, if the 95% interval upper
  bound is below 0, publish the chart and title the fade, adding "more than 10%" only when the lower
  bound is at or below -10%; if the median is at or above 0 or the interval reaches 0, still publish
  the chart with the failed falsifier in its title (no measurable fade). Below 1,000 rides or 100
  athletes, publish descriptively only and make no population claim. Report the secondary work
  association beside the primary result regardless of its sign, and do not add further subgroup
  tests.
- **Registered:** 2026-12-20, author role Methods Reviewer; first committed at `73688ad`
  ("Register H2 durability test PR-002 before reading the outcome"), before any outcome aggregate was
  computed from `DT-119`. This commit records that hash, and the analysis recipe follows.

### PR-003 — H3 20 km time-trial pacing

- **Question:** In rides labelled as a 20 km time trial, does the opening half start above the
  athlete's recorded threshold power, and how much lower is power in the second half?
- **Unit:** one ride (one activity); `athlete_id` is the resampling cluster because athletes
  contribute more than one ride.
- **Data:** GoldenCheetah OpenData `SRC-027` (`DS-027`). Selection uses the held `activities` table
  (9 shards, `DS-027`, hash-verified against `DT-095`): `sport` is free text and in this deposit often
  holds the activity title. Per-second samples come from the unheld 92-shard `timeseries` table
  (46.95 GB, accepted limit `LIM-016`), streamed shard by shard, each verified by size and SHA-256
  against `DT-095` and deleted after reading; no raw shard is held or committed. Derived table
  `DT-121` (`data/derived/goldencheetah-tt-pacing.csv`).
- **n rule:** include an activity from the held `activities` table when all of these hold, fixed
  before any pacing outcome was read:
  - the `sport` text matches a time-trial term, case-insensitive, as a whole word or token:
    `time trial`, `ITT`, `TT`, `CLM`, `contre-la-montre` or `zeitfahren`; and the title does not
    contain a session modifier that marks a ride which is not itself a time trial: `recovery`,
    `easy`, `warmup`/`warm-up`, `WU`, `pre ride`/`pre-ride`, `recce`, `test`/`testing`,
    `workout`, `drill`, `bike fit`, `commute`, `cooldown`/`cool down`;
  - recorded `total_distance` is between 18.0 and 22.0 km inclusive (20 km ± 10%);
  - `has_timeseries` is true, and `cp_setting` is finite and greater than 0 (the activity's recorded
    critical-power threshold setting in watts; not imputed);
  - from the timeseries: `power_coverage_pct >= 95.0`, `first_half_time_s >= 600` and
    `second_half_time_s >= 600` (both halves have at least 10 minutes of valid power), and finite
    `first_half_power_w > 0` and `second_half_power_w > 0`.
  Expected n from the held `activities` metadata before streaming: 19 rides from 8 athletes (21
  label and distance matches in the band, minus one recovery-titled ride and one ride without
  `cp_setting`); the timeseries quality thresholds can only remove rides. No ride is dropped for the
  size or sign of its pacing.
- **Outcome:** primary `first_half_cp_pct = 100 * first_half_power_w / cp_setting`; a value above 100
  means the opening half averaged more than the recorded threshold power. Halves split by valid
  riding time: samples are read in recorded order; `dt` is the `time_s` difference from the previous
  sample, clamped to 0–5 s, with the first sample 0; a sample is valid when time and power are
  finite; total valid time `T = sum(dt)` over valid samples; an interval is in the first half when
  the cumulative valid time before it is below `T / 2`, otherwise in the second half. Half power is
  `sum(power_w * dt) / sum(dt)` over valid intervals in that half. `power_coverage_pct` is the
  percentage of all samples that are valid (the same convention as `DT-119`). Secondary outcomes:
  `half_diff_w = first_half_power_w - second_half_power_w`, the mean of the two half powers for the
  Bland–Altman view, and `start_above_cp` = 1 when `first_half_power_w > cp_setting`, else 0.
- **Predictors:** primary contrast is the within-ride opening half against the recorded `cp_setting`;
  mechanism: riders begin a short time trial above sustainable threshold and fade in the closing
  half. Secondary contrast is opening half minus closing half power, paired inside each ride;
  mechanism: an above-threshold start produces a positive first-minus-second difference. No
  between-rider predictor is used.
- **Banned:** `first_half_power_w`, `second_half_power_w`, `first_half_cp_pct`, `half_diff_w` and
  `start_above_cp` are definitional terms of the outcome; `power_coverage_pct`, `n_samples`,
  `n_power`, `first_half_time_s` and `second_half_time_s` are selection or measurement-quality
  fields; `workout_time`, `total_work`, `total_distance` and duration are not used as predictors. No
  predictor marked banned in `data/variables.csv` is used.
- **Model:** no regression and no imputation. Primary estimate: median `first_half_cp_pct` across
  eligible rides and the share with `first_half_power_w > cp_setting`. Secondary estimates: median
  `half_diff_w` and a descriptive Bland–Altman summary of first-half against second-half power (mean
  difference and 95% limits of agreement). Repeated rides per athlete are retained; clustering is
  handled in the uncertainty, not by collapsing to one row per athlete.
- **Uncertainty:** 95% athlete-cluster bootstrap percentile interval with 10,000 resamples of
  `athlete_id` clusters (all rides of a resampled athlete move together), fixed seed `20261220`, for
  the median `first_half_cp_pct`, the share above threshold and the median `half_diff_w`. No
  normal-theory approximation.
- **Falsifier:** the directional hypothesis is falsified if median `first_half_cp_pct <= 100`, or if
  the 95% interval lower bound is `<= 100` (opening-half power is not distinguishable from the
  recorded threshold). A **material** above-threshold start is pre-defined as a median of at least
  105% of `cp_setting`; if the lower bound is above 100 but below 105, the result is a start above
  threshold smaller than the material margin. The secondary contrast is falsified as a positive
  split if the 95% interval for median `half_diff_w` includes 0 or lies below 0.
- **Decision rule:** with at least 30 eligible rides from 5 athletes, if the 95% interval lower
  bound is above 100, publish the chart and say the opening half is above threshold, adding
  "materially" only when the lower bound is at least 105; if the median is at or below 100 or the
  interval reaches 100, still publish the chart with the failed falsifier in its title. Below 30
  rides or 5 athletes, publish descriptively only and make no population claim. Report the secondary
  half difference and Bland–Altman summary beside the primary result regardless of its sign, and do
  not add further subgroup tests.
- **Registered:** 2026-12-20, author role Methods Reviewer; first committed at `3bdda55`
  ("Register H3 20 km TT pacing test PR-003 before reading the outcome"), before any per-second
  pacing outcome was read. This commit records that hash, and the analysis recipe follows.
