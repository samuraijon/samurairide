# A3 — Distance, climbing and the winner's average speed

**Chart** `CH-010` · **Table** `DT-014` · **Source** `SRC-013` (Figshare `10.6084/m9.figshare.24566542`, CC BY 4.0)
**Script** `scripts/course_speed.py` · **Verification** `verification/course-speed.txt`

## The question

Long races are slower than short ones — or so the intuition goes. A3 asks whether that is a distance
effect at all, or whether the climbing that long races contain is doing the work. The data can
separate the two because each edition carries both its distance and its vertical gain.

## Join rule

`DT-003` (the corpus) is the join: `DS-003`'s results give a winner's finishing time, `DS-004`'s
course rows give distance and vertical gain, and the two are matched on `(race_name, season)`. A3
does **not** re-join the deposits — it filters and computes on top of `DT-003`, which is recorded as
the input alongside `DS-004`. Re-deriving the join itself is `pipeline/derive/corpus.py`'s job and is
covered by its own manifest (`data/derived/corpus.meta.json`, added 2026-12-08).

`speed_kmh = distance_km / (winner_time_s / 3600)`. It is the winning average over the organiser's
published distance, not a rider's power and not a field average.

## Exclusions, counted

| Excluded | n | Why |
|---|---|---|
| No winner time or no distance | 1,812 | can't compute a speed |
| No vertical gain | 13 | can't separate the two effects |
| Distance under 40 km | 463 | prologues and short time trials are a different event |
| Implied speed outside 20–60 km/h | 15 | transcription errors and neutralised processions |

Kept: **5,791 editions** (4,349 of them stages), 2017–2023, stages and one-day races together.

## Findings

| Measure | Value |
|---|---|
| Median winning speed | 41.61 km/h |
| Regression | speed = 42.347 + 0.541·ln(km) − 0.313·(m per km) |
| R² | 0.318 |
| Residual sd | 3.11 km/h |
| Climbing tercile cuts | 8.04 / 13.42 m per km |

Read the coefficients together: doubling a race's length adds **0.54 km/h**, while adding 10 m of
climbing per kilometre removes about **3.1 km/h**. Over any realistic range, the road's shape matters
several times more than its length.

The bands show a second pattern the regression hides: short races are the most stratified (40–65 km:
49.4 km/h flat against 39.5 hilly) and everything past 140 km converges on 40–44 km/h whatever its
profile.

## Caveats

- **Winner's average, not field average.** A defensive race and an aggressive one can produce the
  same number; R² of 0.318 says two thirds of the variation is weather, field strength, tactics,
  surface and luck.
- **Small first band.** The 40–65 km band holds 107 editions, 53 of them flat, which is why its
  median is drawn with smaller markers.
- **Distance is the organiser's figure**, as recorded in `DS-004`; where the course row was missing,
  the edition is dropped rather than imputed.
- **No time-trial exclusion flag** survives into the corpus beyond the 40 km floor; a 45 km time
  trial would be included, and there are few.

## Falsification

Field-average speed, or time spent at threshold, would test whether this is the road or the racing.
Neither is in this deposit. If, holding climb per km fixed, the distance coefficient vanished on a
field-average measure, the finding would be about how races are ridden rather than how hard they are.
