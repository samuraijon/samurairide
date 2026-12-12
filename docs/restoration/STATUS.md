# Restoration programme — R0–R5 status

> `GR-013`. Every row names its artefact or the specific thing that is missing. A phase is not
> "in progress": it is done with evidence, or blocked with a prerequisite.

| Phase | State | Evidence | Missing prerequisite |
|---|---|---|---|
| **R0** Remote, PR-007, first commit | **done 2026-12-08, branch moved** | pushed and cloned 2026-12-08; clean tree at every pass since. **Topology changed at 02:11**: another chat of this project archived our tip as `archive/main-7f63473ac3b0` and published a different site to `main`. On the owner's instruction the handbook publishes to **`handbook/main`** (`e04d4aa` = rev 24) and `main` is left to that other build | — (the handbook and the other build no longer share a branch, by decision) |
| **R1** Re-acquire the deposit; inclusion rule first | **done 2026-12-08** | `docs/restoration/R1-deposit.md`; `verification/deposit-hashes.txt` (5 files, 0 failures); `n` published per table | `DS-002` API responses were never archived — named gap, affects `GR-014` only |
| **R2** Route pipeline and tolerance | **pipeline done, one clause open** | `pipeline/routes/geometry.py`; `DT-012` (203 routes, every 40th member); `verification/r2-route-tolerance.txt`: median **0.0075 km** (limit 0.40), max **0.0445 km** (limit 0.71), 0 failures; `DT-017` (all 8,092 routes): median **0.0384 km**, max **0.2226 km**, 0 failures, `verification/route-geometry-census.txt`; `/map/` gzips to **2,696 bytes** of page HTML (118 KB density raster, lines fetched per 5-degree cell) against the 1.08 MB clause | *TdF 2023 stage 17 = 5,362 m on every page* still needs an official source row: the figure the pages carry is the deposit's, not first-party |
| **R3** Pages in dependency order (`/atlas/` → `/map/` → races → `/sportives/` → `/gran-fondo/`) | **done 2026-12-11 — five of five families built; the last two hold counts, not routes** | `DT-016` census (8,092 routes, 0 unreadable) and `DT-017` simplification census (8,092 routes, 0 tolerance failures, median 0.0384 / max 0.2226 km, payload 4.79 MB, hash `e7e73ae1…`). Built and rendered: `/races/` and `/map/` (rebuilt 2026-12-08 with the density raster and DT-017 lines); `/atlas/` retired to `/appendix/corpus/`; `/races/` landing plus `/races/all/` (1,739 titles, gzip 47,059 B); 1,739 race pages with editions, result date, distance, climbing and the R2 result per route; **8,094** edition pages, one per `DT-003` row, 8,088 of them drawing a route measured as drawn. `verification/r2-pages.txt` **RESULT: PASS** — counts match `DT-003`, every drawn route names a passing `DT-017` row, and the printed deviations equal the registered ones. Screenshots: `verification/atlas-page.png`, `verification/map-page.png`, `verification/races-index.png`, `verification/races-race.png`, `verification/races-edition-wide.png` | `/sportives/` and `/gran-fondo/` were built 2026-12-10 from the 13-event layer `DT-030`: field sizes, sources and licence terms, with no geometry, because no organiser states a redistribution licence. They replace the lost families as index pages, not as the 24-route layer `NC-004` destroyed. See "R3, precisely" below |
| **R4** Re-curate the human layer (24 events, first-party dates, measured profiles) | **blocked** | — | The 24-event table was in the lost build (`NC-004`); `figures_status` / `figures_source` have no rows to carry. Re-acquisition is a sourcing task, not a coding one |
| **R5** Gates | **automated part done 2026-12-11; human checks blocked** | `qms-check` PASS; route tolerance passes; `AUD-011` scanned 106 template witnesses (all 9,940 pages) with axe-core and found 0 DOM violations; 390 px reflow measured on two chart pages (`verification/reflow-390.txt`) | `§15` cannot pass: keyboard inspection, screen-reader reading, contrast/touch-target measurement and the comprehension test need a person. Exactly what that person must do is listed in `qms/records/audits/AUD-011-accessibility.md` |

## R3, precisely — why it is not executed rather than not attempted

R3 orders five page families. Checked family by family on 2026-12-08:

| Family | Machine-executable from held data? | What it needs |
|---|---|---|
| `/atlas/`, `/map/` | **built 2026-12-08** | `DT-016` covers all 8,092 routes (distance, ascent, bbox, centroid). `/atlas/` indexes `DT-003` by season; `/map/` draws every route's centroid on a world extent. Neither draws a route line, so neither claims a tolerance. |
| `/races/` and the edition pages | **built 2026-12-08** | `DT-017` supplies the line each page draws, and the deviation printed on the page is that line's own measurement — not the 203-route sample's. `docs/restoration/R3-pages.md` records the wiring; `scripts/verify_race_pages.py` checks the built HTML against the register. |
| `/sportives/` | **no** | the sportive dataset was in the lost build (`NC-004`) and is not in any held deposit, not in `DS-003`/`DS-004`, and not on Figshare `10.6084/m9.figshare.24566542`, which contains professional race data only. |
| `/gran-fondo/` | **no** | the same: the 24-route brochure layer was lost with `NC-004` and no copy is held. |

Three of the five families are built and inspected. What is left in R3 is data, not effort: re-acquisition of the
sportive and gran-fondo layer that `NC-004` destroyed, or an owner decision that those two families are out of
scope for this release. Calling the built families "blocked" would be false; calling `/sportives/` and
`/gran-fondo/` built would be false in the other direction.

## R2, in detail, because it changed the design

The first implementation used the literal reading of the phase: *uniformly resample to one vertex
per ~1.2 km*. It **failed on 62 of 203 routes**, worst case 1.87 km from the source trace, because a
fixed stride cuts the inside of hairpins and every switchback in a mountain stage becomes a straight
line. The fix was to use the coarsest Douglas–Peucker line that fits the 252-vertex budget, which
passes 203/203 at 0.2054 km max.

That is worth recording: the tolerance test did not rubber-stamp the plan's method, it rejected it.
Anyone rebuilding the compact path should start from DP, not from a stride.

## What "first full pass" means here, precisely

Done: the pipeline exists, is tested, and its table is hashed and registered. Open: the pages that
consume it, because the restoration is a 840-page programme and the current site is not that
programme. Nothing in this file claims otherwise.
