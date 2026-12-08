# Gradient, measured from the GPX — study C4

> Charts `CH-017` (one point per edition) and `CH-018` (one dot per race). Tables `DT-026`
> (gradient census) and `DT-027` (the join to winners' times). Source `SRC-013` / `DS-005`,
> CC BY 4.0. Scripts `scripts/route_gradient.py` and `scripts/gradient_speed.py`.

## The question

Does a harder route produce a slower winner, and by how much? The earlier chart, `CH-010`, used the
course deposit's published vertical gain and cut it into terciles. This study measures the gradient
from the route's own track instead, so the x axis and the drawn route on a race page come from the
same object.

## Why "gradient" needed a definition

A race climbs and descends, so it has no single gradient. Two honest measures are used:

| Measure | Meaning |
|---|---|
| `climb_per_km` | metres climbed per kilometre ridden. Holds for every measured route. |
| `share_ge6` | share of ridden distance whose 250 m grade window is at or above 6%. |
| `steepest_1km_pct`, `steepest_5km_pct` | hardest sustained kilometre and 5 km on the route. |

"Average gradient" is not used anywhere in the copy, because it would invite a number that does not
exist.

## Method

1. Every `.gpx` member of `DS-005` (8,092 routes), read in place from the archive. No sample.
2. Points parsed to (lat, lon, ele). Elevation kept only where present; a route is measured when at
   least half its points carry one.
3. Elevation smoothed over 5 points before differencing, the same rule as `DT-015`.
4. Distance is haversine over the full trace; ascent and descent are the positive and negative
   elevation sums.
5. Grade windows: for each point, the first point at least 250 m further on gives the sustained
   grade; the distance with a window at or above 4, 6, 8 and 10% is summed and divided by the
   measured distance.
6. The join to `DT-014` is on the edition's race name against the GPX member name. It matched
   **5,791 of 5,791** editions exactly, with one normalised fallback available and unused. Nothing
   was imputed.
7. The fit is ordinary least squares, `speed = a + b × climb_per_km`, computed in pure Python.

## Results

| | |
|---|---|
| Routes measured | 8,080 of 8,092 (12 are shorter than 1 km) |
| Editions joined | 5,791, all exact |
| Races with five or more editions | 337 |
| Median climbing | 10.5 m per km |
| Median winning speed | 41.61 km/h |
| Fit | speed = 45.48 − 0.363 × (m per km), R² 0.376, residual sd 2.98 km/h |
| Rank correlation | −0.597 |

The steepest bin (−30 m/km) sits at 34.0 km/h and the flattest at 44.8: about 10.8 km/h across the
range, on a median line that bends at both ends. One dot per race gives a wider spread still, from
the mid-30s on Alpine routes to the low 50s for a time trial.

## Limits, stated on the charts

- Elevation is GPS/DEM, not a survey; the archive is named `gpx_before_dem`.
- A winner's average speed carries field strength, weather and tactics. R² 0.376 says most of the
  variation is not gradient.
- Time trials sit high for reasons of event type, not route.
- 64 editions fall outside the drawn 0–30 m/km and 30–54 km/h window; they are counted, not deleted.
- Races below five editions are left off `CH-018` rather than drawn as a claim.

## What would falsify the reading

Restricting to one event class (stage races only, or one-day races only) would flatten the slope if
the effect were really a calendar artefact. That test is not run here and is named as open work.
