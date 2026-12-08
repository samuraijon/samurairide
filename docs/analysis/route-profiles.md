# C1 — Elevation profiles for the sampled race routes

**Chart** `CH-009` · **Table** `DT-013` · **Source** `SRC-013` (Figshare `10.6084/m9.figshare.24566542`, CC BY 4.0)
**Script** `scripts/route_profiles.py` · **Verification** `verification/route-profiles.txt`

## The question

Study C1 in the catalogue asks what a professional race route actually looks like as a shape, not
as a single climb total. The deposit holds 8,092 GPX traces; the R2 sample already fixes 203 of them
deterministically, so the same routes that were measured for geometric fidelity are the ones drawn
here.

## Method

1. Sample: every 40th `.gpx` member in sorted order — the same 203 routes as `DT-012`.
2. Each track is parsed to (lat, lon, ele). Routes are dropped if fewer than half their points carry
   an elevation; none were.
3. Cumulative distance is haversine over the kept points.
4. The profile is resampled to 101 equally spaced fractions of route length, then smoothed with a
   5-point moving average. Without the smoothing, consumer GPS noise manufactures 4 m "climbs" on
   flat roads.
5. Ascent is the sum of positive elevation deltas over the smoothed trace, reported **per 100 km**
   so that a 9 km prologue and a 260 km classic can share one axis.
6. Cross-check: `DT-012` computed ascent independently from the same points. Median disagreement
   is **1.86%**, which is what the smoothing is expected to move; the check exists so that a bug in
   one pipeline cannot pass silently.

## Findings

| Measure | Value |
|---|---|
| Routes profiled | 203 of 8,092 |
| Median route length | 148.5 km |
| Median ascent | **1,036 m per 100 km** |
| 10th percentile | 304 m per 100 km |
| 90th percentile | 1,742 m per 100 km |
| Routes above 1,500 m per 100 km | 20.2% |
| Cross-check vs `DT-012` | 1.86% median disagreement, 202 routes |

The distribution, not the median, is the finding: a factor of five between the 10th and 90th
percentile means "a road race" is at least two different sports. The median profile stays low and
flat until the final third of the route while the 90th percentile climbs steadily — the signature of
a summit finish.

## What this cannot say

- **It is a sample.** Race types appear in whatever proportion the deposit holds them. A census
  would need all 8,092 files (a 402 MB zip, already fetched) and is a compute question, not a data
  question.
- **The elevation is GPS/DEM, not an organiser's figure.** The two routinely differ by a few per
  cent; the ordering is trustworthy, absolute climb grades are not.
- **Share of route, not kilometres.** That is what makes comparison possible and what hides how far
  the climb is from the start.

## Falsification

An organiser's published climb totals for these routes would test the DEM correction directly. If
the ordering held while levels shifted, the shape finding survives and the absolute figures do not.
Those totals are not in this deposit, so the test is not available here — it is recorded as the
open clause rather than assumed.
