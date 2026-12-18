# R3 — the page families, and what each one rests on

> `GR-013`. R3 orders five families: `/atlas/` → `/map/` → race pages → `/sportives/` → `/gran-fondo/`.
> All five families build: `/atlas/` retired to `/appendix/corpus/`, `/map/` and race pages draw
> routes, and `/sportives/` and `/gran-fondo/` are index pages from `DT-030` (no route geometry).
> The 24-event route layer `NC-004` destroyed is still not recovered; R4 is blocked on an owner
> decision to close R4 without the lost layer or to supply licensed per-event route files
> (PLAN §31, LR-005).
>
> Measured on 2026-12-08: `DT-017` covers 8,092 routes with 0 tolerance failures (median 0.0384 km,
> max 0.2226 km, median 86 drawn vertices, payload 4.79 MB). The build produces 1,739 race pages and
> 8,094 edition pages, 8,088 of which draw a route; an edition page gzips to about 1.7 KB. The
> 1,739-title A–Z index moved to `/races/all/` and `/races/` is now the branch landing, so the
> index's gzip figure is re-measured after the split rather than carried over. `verification/r2-pages.txt`
> reports PASS.

## What is built

| Family | Page | Rests on | Notes |
|---|---|---|---|
| Atlas | `/atlas/` | `DT-003` | Seasons, editions, results coverage, distance, climbing. Reads the table directly. |
| Map | `/map/` | `DT-016`, `DT-021`, `DT-017` | One point per route, all 8,092; density raster at world zoom, `DT-017` lines from zoom 7. Page HTML gzips to 2,696 bytes against the 1.08 MB ceiling; the 118 KB density raster is a separate fetched asset. |
| Races | `/races/` (landing), `/races/all/` (A–Z index), `/races/<race>/` | `DT-003`, `DT-018`, `DT-017` | 1,739 titles. The landing gives counts, the grand tours, the charts the corpus supports and a link to the full list; `/races/all/` holds every title with a live search, letter chips and collapsed letter groups; each race page lists its editions with result date, distance, climbing, winning speed and the R2 result for its route. |
| Editions | `/races/<race>/<edition>/` | `DT-003`, `DT-018`, `DT-017` | One per corpus row (8,094), each with its held fields, a drawn route where the line passed its own tolerance test, and links back to its race and to its dot on `/map/`. |

## The geometry the R2 clause needed

R2's clause is *"each page passes the R2 tests"*, and the tests are about drawn lines: median
deviation ≤ 0.40 km and max ≤ 0.71 km from the deposited trace. `DT-012` proved that on 203 sampled
routes, and `DT-016` deliberately measured no deviation at all. Neither can certify 8,094 pages.

`DT-017` is the dataset that can: a **full census with simplification**, produced by
`pipeline/routes/geometry_census.py`, which imports the algorithms from `geometry.py` instead of
copying them. For every readable route it records the coarse DP line, the compact line the pages
draw, both deviation distributions and a per-route pass flag. A route that fails is written with
`compact_tolerance_pass=no` and is never published for drawing.

The three geometry datasets are deliberately distinct, and the register says why:

| Table | Coverage | Simplification | What it is for |
|---|---|---|---|
| `DT-012` | 203 sampled routes | DP, tolerance measured | the R2 design proof |
| `DT-016` | all 8,092 routes | none | distance, ascent, bbox, centroid — the census |
| `DT-017` | all 8,092 routes | DP, tolerance measured per route | the drawn lines the pages may use |

A first version of `DT-017` measured a 252-vertex line and published a 48-point subsample, which is a
tolerance claim about a drawing nobody sees; it also failed 13 routes. Both were fixed by measuring the
line that is published and letting the tolerance — not a vertex budget — choose the shape. The two
editions with no drawn line at all (they have no trace in the deposit) and the four that share a name
with another edition (the deposit holds one trace for that name) say so on their pages instead of
guessing.

## How the page clause is checked

`scripts/verify_race_pages.py` runs after the build and reads the **built HTML**:

1. every edition row in `DT-003` has a page, and the edition-page count equals the corpus row count;
2. every race title has a page, and each is linked from `/races/`;
3. every page that draws a line names a route whose `DT-017` row passed, and the deviation numbers
   printed on the page equal the ones in `DT-017` — a page cannot round or invent its own tolerance;
4. `/atlas/` links to `/races/`, and edition pages link back to their race.

`qms-check` rule 14 fails the release if that verification file is missing, does not report PASS, or
disagrees with the registered row counts, so the promise cannot rot between builds.

## What is built, and what is not

| Family | State |
|---|---|
| `/sportives/` | **built 2026-12-10.** The 13-event layer `DT-030` is published as an index: field size, measure, basis, GPX status and the licence table. It is not the lost dataset; no sportive geometry is held. |
| `/gran-fondo/` | **built 2026-12-10.** The six events with a confirmed GPX, their terms, and the 2% length test that would decide whether a route layer is publishable. No geometry is drawn. |

All five families build. Both index pages state that the 24-route layer `NC-004` destroyed is
still not recovered. R4 is blocked (PLAN §31): the owner must decide to close R4 without the lost
layer or supply licensed per-event route files, then run the 2% test. No page task is open.

## Update 2026-12-08 (rev 23)

- `/atlas/` retired. The season table moved to `/appendix/corpus/` and `/atlas/` redirects to
  `/races/`; the verifier's "atlas links to /races/" check still passes against the redirect page.
- `/map/` rebuilt: density raster `DT-021` at world zoom, five-point overview lines above zoom 7,
  full `DT-017` lines fetched per 5-degree cell above zoom 10, CyclOSM monochrome relief by default.
  Page HTML gzips to 2,696 bytes; the raster is 120,530 bytes and region chunks total 13.8 MB on
  demand. Method: `docs/analysis/map-layers.md`.
- Pre-2010 results are no longer wholly out of scope: `DT-020` holds 4,868 top-ten placings from
  513 editions (491 men, 22 women), published at `/appendix/pre-2010/`.
- On 2026-12-08 `/sportives/` and `/gran-fondo/` were still missing; this was superseded on
  2026-12-10 when both were built as index pages. R4 remains blocked (PLAN §31, LR-005).
