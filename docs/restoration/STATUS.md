# Restoration programme — R0–R5 status

> `GR-013`. Every row names its artefact or the specific thing that is missing. A phase is not
> "in progress": it is done with evidence, or blocked with a prerequisite. Final closure record:
> PLAN §31 (2026-12-19).

| Phase | State | Evidence | Missing prerequisite |
|---|---|---|---|
| **R0** Remote, PR-007, first commit | **done 2026-12-08, branch moved** | pushed and cloned 2026-12-08; clean tree at every pass since. **Topology changed at 02:11**: another chat of this project archived our tip as `archive/main-7f63473ac3b0` and published a different site to `main`. On the owner's instruction the handbook publishes to **`handbook/main`** (`e04d4aa` = rev 24) and `main` is left to that other build | — (the handbook and the other build no longer share a branch, by decision) |
| **R1** Re-acquire the deposit; inclusion rule first | **done 2026-12-08** | `docs/restoration/R1-deposit.md`; `verification/deposit-hashes.txt` (5 files, 0 failures); `n` published per table | `DS-002` API responses were never archived — named gap, affects `GR-014` only |
| **R2** Route pipeline and tolerance | **done 2026-12-12** | `pipeline/routes/geometry.py`; `DT-012` (203 routes, every 40th member); `verification/r2-route-tolerance.txt`: median **0.0075 km** (limit 0.40), max **0.0445 km** (limit 0.71), 0 failures; `DT-017` (all 8,092 routes): median **0.0384 km**, max **0.2226 km**, 0 failures, `verification/route-geometry-census.txt`; the 2023 Tour stage 17 edition page prints **5,570 m** from `DT-003`; `DT-017` gives **5,399 m** and the ASO preview **5,100 m**; the old 5,362 m target is retired by `CR-032`; `/map/` gzips to **2,696 bytes** of page HTML against the 1.08 MB clause | — |
| **R3** Pages in dependency order (`/atlas/` → `/map/` → races → `/sportives/` → `/gran-fondo/`) | **done — five of five families built; the last two hold counts, not routes** | `DT-016` census (8,092 routes, 0 unreadable) and `DT-017` simplification census (8,092 routes, 0 tolerance failures, median 0.0384 / max 0.2226 km, payload 4.79 MB, hash `e7e73ae1…`). `/races/`, `/map/` and the edition pages build; `/atlas/` retired to `/appendix/corpus/`; `/races/` landing plus `/races/all/` (1,739 titles); 1,739 race pages and **8,094** edition pages, 8,088 drawing a route measured as drawn. `verification/r2-pages.txt` **RESULT: PASS**. Screenshots: `verification/atlas-page.png`, `verification/map-page.png`, `verification/races-index.png`, `verification/races-race.png`, `verification/races-edition-wide.png`. `/sportives/` and `/gran-fondo/` were built 2026-12-10 from `DT-030`; `docs/restoration/R3-pages.md` records the five families | — |
| **R4** Re-curate the human layer (24 events, first-party dates, measured profiles) | **blocked — lost data; no executable work from held data** | The 24-event table was in the lost build (`NC-004`); `figures_status` / `figures_source` have no rows to carry; `docs/restoration/loss-register.md` `LR-005` records R4 blocked. `/gran-fondo/` and `/sportives/` ship as index pages from `DT-030` | Owner decision (PLAN §31): (a) record a scope decision to close R4 without the lost layer, or (b) supply per-event written redistribution permission and licensed per-event route files, then run the 2% length test |
| **R5** Gates | **automated part done; human checks and release record blocked (LIM-011, LIM-018)** | `qms-check` PASS; route tolerance passes; `AUD-011` scanned 106 template witnesses covering the pages with axe-core and found 0 DOM violations; 390 px reflow measured on two chart pages (`verification/reflow-390.txt`) | §15 human checks remain: a person runs keyboard-only, screen-reader order, browser contrast and 390 px touch-target, and comprehension checks as listed in `qms/records/audits/AUD-011-accessibility.md` (LIM-011). Release gate: see PLAN §31 and LIM-018 |

## R3, precisely — five families, two index pages

R3 ordered five page families. All five build:

| Family | State | Evidence |
|---|---|---|
| `/atlas/` | **built, then retired** | Redirects to `/races/`; the season table moved to `/appendix/corpus/` and reads `DT-003`; the verifier's check passes against the redirect page. |
| `/map/` | **built 2026-12-08** | `DT-016` covers all 8,092 routes (distance, ascent, bbox, centroid); `DT-017` supplies lines from zoom 7; density raster at world zoom; page HTML gzips to 2,696 bytes. |
| `/races/` and edition pages | **built 2026-12-08** | `DT-017` supplies the line each page draws and the deviation printed on the page is that line's own measurement; `docs/restoration/R3-pages.md` records the wiring; `scripts/verify_race_pages.py` checks the built HTML against the register. |
| `/sportives/` | **built 2026-12-10 as index** | The 13-event layer `DT-030` is published as an index: field size, measure, basis, GPX status and licence table. No sportive geometry is held. |
| `/gran-fondo/` | **built 2026-12-10 as index** | The six events with a confirmed GPX, their terms and the 2% length test that would decide whether a route layer is publishable. No geometry is drawn. |

The last two are index pages, not the 24-route layer `NC-004` destroyed. R4 is blocked: the owner
must decide to close R4 without the lost layer or supply licensed per-event route files and run the
2% length test (PLAN §31, LR-005). No page or data work is open.

## R2, in detail, because it changed the design

The first implementation used the literal reading of the phase: *uniformly resample to one vertex
per ~1.2 km*. It **failed on 62 of 203 routes**, worst case 1.87 km from the source trace, because a
fixed stride cuts the inside of hairpins and every switchback in a mountain stage becomes a straight
line. The fix was to use the coarsest Douglas–Peucker line that fits the 252-vertex budget, which
passes 203/203 at 0.2054 km max.

That is worth recording: the tolerance test did not rubber-stamp the plan's method, it rejected it.
Anyone rebuilding the compact path should start from DP, not from a stride.

## Current release boundary

Placement coverage is 2010–2026 (GR-007: UCI 2010–2020, UGent 2017–2023, UCI API 2024–2026);
pre-2010 is closed by record (LIM-017, GR-015). The workspace is 32 GB total with 22 GB free on
2026-12-18; raw data holds 7.6 GB in 83,624 files (2026-12-18). The full 46.95 GB GoldenCheetah
timeseries table (92 files) is an accepted limit for release 1 (LIM-016): it is out of scope
because it does not fit the 32 GB workspace (22 GB free on 2026-12-18), release charts use the
GoldenCheetah files already held, and no release step depends on the remaining 92 files. LIM-010
remains the raw-data mirror limit for held raw data only. The local mirror set is ready: four
extract-verified archives (6.26 GB), the manifest, the rclone/S3 mirror script and the env template
are in place; only the owner's private non-GitHub bucket and project secrets remain.

R0–R3 are done. R4 is blocked on lost data: the owner must decide to close R4 without the lost
layer or supply licensed per-event route files; no engineering work can proceed from held data.
R5's automated gates pass; its four human checks wait on a person (`LIM-011`).

**Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 90 release-1 charts (AUD-010 covers 74; CH-075 to CH-090 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

PLAN §31 lists the exact owner or external inputs for every remaining row and records the plan as
closed for content, data and chart engineering. This board points to PLAN §31 instead of keeping
a second open-row table.
