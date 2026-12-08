# GR-013 R2 — route geometry and the 0.40 km tolerance

> Evidence for `GR-013` R2. Owner: Data Steward · run 2026-12-08 · recipe
> `pipeline/routes/geometry.py` · table `DT-012` (`data/derived/route-geometry.csv`) ·
> source `DS-005` (UGent GPX deposit, CC BY 4.0, sha256 `d3c83163…`).

## What R2 asks for

> Pipeline: distance resampling (1 vertex ≈ 1.2 km, 40–252), distance and ascent from
> the full trace, compact path encoding.
> Done when: deviation ≤ **0.40 km median**; TdF 2023 stage 17 = 5,362 m on every page;
> `/map/` gzip ≤ 1.08 MB.

This record settles the first criterion — the drawn line against its own source trace —
and reports the vertex budget. It does not claim the two page-level criteria; see
"What is still missing".

## Sample, and why it is a sample

The deposit holds **8,092 GPX members** inside a 402 MB zip. They are read in place,
never extracted. The run takes **every 40th member in sorted order: 203 routes**, from
0.7 km prologues to a 243.4 km stage. The sample is deterministic — the same 203 files
every run — so the numbers are reproducible, but it is **not a census**, and nothing
here should be read as "all 8,092 routes pass".

## Method

1. Each track is parsed with `iterparse` into `(lat, lon, ele)` points.
2. The trace is projected into a local equirectangular plane in kilometres, x scaled by
   `cos(mid-lat)`. Every distance is measured in that plane.
3. Distance is the haversine sum over the full trace; ascent is the raw sum of positive
   elevation deltas over the full trace.
4. The **drawn line** is Douglas–Peucker at **0.0004° of latitude (≈ 44 m)**.
5. **Deviation** is each vertex of the *original* trace measured against the drawn
   segment that spans it. That is the error a reader would see where a line cuts a
   corner. Drawn vertices are a subset of original ones, so measuring the other way
   round would report zero by construction.

## Result

| Rendering | Median deviation | Max deviation | Routes failing | Vertices (median) |
|---|---|---|---|---|
| Douglas–Peucker, 0.0004° | **0.0075 km** | **0.0445 km** | 0 of 203 | 267 per route |
| Compact (≤ 252, geometry-aware) | **0.0128 km** | **0.2054 km** | 0 of 203 | 208 per route |

Both are far inside 0.40 km median / 0.71 km max. Run: 50 s. Table: 203 rows, 40,846
bytes, sha256 `f4444979c7d776cea200cdc32fb7c487bc7141e1a76972b837dd9aef07d848dc`.
Full output is in `verification/r2-route-tolerance.txt`.

## The failure that changed the method

The first compact rendering was **uniform index resampling at one vertex per 1.2 km**,
the literal reading of the R2 work line. It failed: **62 of 203 routes exceeded the
0.71 km max, worst case 1.87 km**. A 1.2 km stride cuts switchbacks and hairpins, and no
threshold relaxation would have made that honest.

The fix was to the simplifier, not the threshold: the compact line is now the
**coarsest Douglas–Peucker that still fits 252 vertices**, with even index spacing used
only to reach the 40-vertex floor on short routes. That passes 203 of 203 at 0.2054 km
max. The lesson is worth keeping: a vertex budget is a rendering constraint, and the
tolerance is the geometry constraint; sampling to a budget is not a simplifier.

## Caveats a reader should carry

1. **Sample, not census.** 203 of 8,092. A switchback-heavy route outside the sample
   could exceed the max. Widening the sample is a matter of changing `SAMPLE_EVERY`.
2. **Elevation is raw.** The members sit under `gpx_before_dem/`, and ascent is the sum
   of positive deltas with no smoothing. DEM and barometric noise inflate it; the column
   is `ascent_m`, not "climbing".
3. **Deviation is measured at original vertices**, against the spanning segment. It is a
   faithful upper bound on the visual error, not an exact Hausdorff distance between
   polylines.
4. **Distance is spherical.** Haversine on a sphere, not the WGS84 ellipsoid: under 0.5%
   error at these latitudes, and it does not affect the tolerance, which is measured in
   the same projection.
5. **`geometry_source` is `community` on every row.** These are organiser/community GPX
   files from a 2023 snapshot, not official survey data, and the column exists so no
   page can quietly present them as official.

## What is still missing for R2's full "done when"

- **TdF 2023 stage 17 = 5,362 m on every page.** Not testable yet: no route page exists
  in the current site, and the 5,362 m figure is an official organiser value that would
  need its own source row before it could be asserted. Prerequisite: the R3 page set plus
  the official profile figures.
- **`/map/` gzip ≤ 1.08 MB.** No `/map/` page exists in this rebuild. Prerequisite: R3.

R2's tolerance criterion — the one this record is for — is met with evidence.

## Reproduce

```
python3 pipeline/routes/geometry.py     # exits 1 if either tolerance is exceeded
```
