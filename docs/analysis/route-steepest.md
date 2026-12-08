# C5 — The steepest kilometre on each sampled race route

**Chart** `CH-011` · **Table** `DT-015` · **Source** `SRC-013` (Figshare `10.6084/m9.figshare.24566542`, CC BY 4.0)
**Script** `scripts/route_steepest.py` · **Verification** `verification/route-steepest.txt`

## The question

C1 measured how much a route climbs in total. C5 asks the sharper question a rider would ask: what is
the hardest single kilometre on this route, and how does that compare across the calendar? Average
gradient is a poor proxy — 150 km of valley road dilutes a 3 km wall to nothing.

## Method

1. The same deterministic sample as R2 and C1: every 40th `.gpx` member in sorted order (203 routes).
2. Points parsed to (lat, lon, ele); a route is kept when at least half its points carry an elevation.
3. Elevation smoothed over 5 points before differencing, because raw GPS noise manufactures 12%
   "climbs" on flat roads.
4. Every 1 km window along the route is measured: from each point, walk forward to the first point at
   least 1.0 km further on, and take the elevation difference. The maximum positive difference is the
   steepest kilometre.
5. Descents are ignored: this is the steepest climb, not the steepest absolute gradient.

## Findings

| Measure | Value |
|---|---|
| Routes measured | 201 of 203 (2 are too short to contain a 1 km window) |
| Median steepest kilometre | **7.14%** |
| 10th percentile | 2.08% |
| 90th percentile | 11.14% |
| Routes with a kilometre above 8% | 41.8% |
| Steepest in sample | 2018 Arctic Race of Norway Stage 3, 17.6% starting at km 19.0 |

The distribution is wide and right-skewed: a tenth of routes are essentially flat (hardest kilometre
under 2.1%), while two in five contain something a rider would call a wall. A single "mountain stage"
label would flatten all of that into one category.

## Caveats

- **DEM, not survey.** An organiser's gradient sign measures a chosen segment; this measures whatever
  the single steepest smoothed kilometre happens to be, usually a short ramp. Expect disagreement in
  both directions.
- **A sample.** 201 of 8,092 routes. A route not drawn is not a route without a steep kilometre.
- **Position is recorded, not analysed.** `steepest_km_at_km` sits in the table; the analysis that
  would use it (how far the hard kilometre is from the finish, and whether that predicts the winner)
  is not built.
- **Smoothing cuts peaks.** A 300 m ramp may be flattened by a 5-point moving average; the table
  understates the very short, very steep stuff by design.

## Falsification

Published climb profiles for the same routes would test the DEM against the survey. If the ordering
held while levels shifted down, the finding that every route has one hard kilometre survives; the
specific percentages would not.
