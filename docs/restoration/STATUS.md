# Restoration programme — R0–R5 status

> `GR-013`. Every row names its artefact or the specific thing that is missing. A phase is not
> "in progress": it is done with evidence, or blocked with a prerequisite.

| Phase | State | Evidence | Missing prerequisite |
|---|---|---|---|
| **R0** Remote, PR-007, first commit | **done 2026-12-08, branch moved** | pushed and cloned 2026-12-08; clean tree at every pass since. **Topology changed at 02:11**: another chat of this project archived our tip as `archive/main-7f63473ac3b0` and published a different site to `main`. On the owner's instruction the handbook now publishes to **`handbook/main`** (`592c22c` = rev 19) and `main` is left to that other build | — (the handbook and the other build no longer share a branch, by decision) |
| **R1** Re-acquire the deposit; inclusion rule first | **done 2026-12-08** | `docs/restoration/R1-deposit.md`; `verification/deposit-hashes.txt` (5 files, 0 failures); `n` published per table | `DS-002` API responses were never archived — named gap, affects `GR-014` only |
| **R2** Route pipeline and tolerance | **pipeline done, one page clause open** | `pipeline/routes/geometry.py`; `DT-012` (203 routes, every 40th member); `verification/r2-route-tolerance.txt`: median **0.0075 km** (limit 0.40), max **0.0445 km** (limit 0.71), 0 failures; compact 252-vertex line 0.0128 / 0.2054 km, 0 failures | The other two R2 done-when clauses need pages that do not exist yet: *TdF 2023 stage 17 = 5,362 m on every page* needs an official source row and a race page; *`/map/` gzip ≤ 1.08 MB* needs `/map/` |
| **R3** Pages in dependency order (`/atlas/` → `/map/` → races → `/sportives/` → `/gran-fondo/`) | **partly executed, still open** | **census done**: `pipeline/routes/census.py` parsed all **8,092** routes (0 unreadable, 377 s, `DT-016`, hash `7364cf3e…`). **`/atlas/`** and **`/map/`** now build: the atlas reads `DT-003` season by season, the map plots all 8,092 route centroids on a world extent, and `/map/` gzips to **187,320 bytes** against the 1.08 MB ceiling in the R2 clause. Screenshots: `verification/atlas-page.png`, `verification/map-page.png` | Race pages (6,378 editions), `/sportives/` and `/gran-fondo/` remain — the last two need the layer `NC-004` destroyed. See "R3, precisely" below |
| **R4** Re-curate the human layer (24 events, first-party dates, measured profiles) | **blocked** | — | The 24-event table was in the lost build (`NC-004`); `figures_status` / `figures_source` have no rows to carry. Re-acquisition is a sourcing task, not a coding one |
| **R5** Gates | **blocked** | `qms-check` PASS; route tolerance passes | `§15` cannot pass: keyboard inspection, screen-reader reading and the comprehension test are human checks nobody has run, so `PG-002` cannot be signed |

## R3, precisely — why it is not executed rather than not attempted

R3 orders five page families. Checked family by family on 2026-12-08:

| Family | Machine-executable from held data? | What it needs |
|---|---|---|
| `/atlas/`, `/map/` | **built 2026-12-08** | the census first: `DT-016` covers all 8,092 routes (distance, ascent, bbox, centroid) in 377 s. `/atlas/` indexes `DT-003` by season; `/map/` draws every route's centroid. Neither page draws a route line, so neither claims the R2 tolerance that was measured on the 203-route sample. |
| race pages | **not yet built** | `DT-003` holds 6,378 editions with results and `DT-014` holds speed and climbing, so a results page per edition is computable — 6,378 static pages is a build-time question, not a data question. What is still missing is the R3 clause *"each passes the R2 tests"*: a drawn line per edition needs the per-route Douglas–Peucker census, which `census.py` deliberately does not produce. |
| `/sportives/` | **no** | the sportive dataset was in the lost build (`NC-004`) and is not in any held deposit, not in `DS-003`/`DS-004`, and not on Figshare `10.6084/m9.figshare.24566542`, which contains professional race data only. |
| `/gran-fondo/` | **no** | the same: the 24-route brochure layer was lost with `NC-004` and no copy is held. |

So the programme cannot complete as specified, and building three families while calling it R3 would be exactly the
kind of half-claim this register exists to prevent. What would close R3: (1) a census run of
`pipeline/routes/geometry.py` over all 8,092 members with the tolerance still passing per route,
(2) page templates for atlas, map and race pages, (3) re-acquisition of the sportive and gran-fondo
data that `NC-004` destroyed, or an owner decision that those two families are out of scope.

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
