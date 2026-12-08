# Restoration programme — R0–R5 status

> `GR-013`. Every row names its artefact or the specific thing that is missing. A phase is not
> "in progress": it is done with evidence, or blocked with a prerequisite.

| Phase | State | Evidence | Missing prerequisite |
|---|---|---|---|
| **R0** Remote, PR-007, first commit | **done 2026-12-08** | `origin/main` = `HEAD` on `samuraijon/samuraibike`; clean tree at every pass since; earlier `main` preserved as `archive/trip-briefs` | — |
| **R1** Re-acquire the deposit; inclusion rule first | **done 2026-12-08** | `docs/restoration/R1-deposit.md`; `verification/deposit-hashes.txt` (5 files, 0 failures); `n` published per table | `DS-002` API responses were never archived — named gap, affects `GR-014` only |
| **R2** Route pipeline and tolerance | **pipeline done, page assertions open** | `pipeline/routes/geometry.py`; `DT-012` (203 routes, every 40th member); `verification/r2-route-tolerance.txt`: median **0.0075 km** (limit 0.40), max **0.0445 km** (limit 0.71), 0 failures; compact 252-vertex line 0.0128 / 0.2054 km, 0 failures | The other two R2 done-when clauses need pages that do not exist yet: *TdF 2023 stage 17 = 5,362 m on every page* needs an official source row and a race page; *`/map/` gzip ≤ 1.08 MB* needs `/map/` |
| **R3** Pages in dependency order (`/atlas/` → `/map/` → races → `/sportives/` → `/gran-fondo/`) | **blocked** | Current site builds 14 pages, none of them these | `/atlas/`, `/map/`, race pages, `/sportives/`, `/gran-fondo/` do not exist in this rebuild; each needs the R2 route table as a census (8,092, not the 203 sample) and a page template |
| **R4** Re-curate the human layer (24 events, first-party dates, measured profiles) | **blocked** | — | The 24-event table was in the lost build (`NC-004`); `figures_status` / `figures_source` have no rows to carry. Re-acquisition is a sourcing task, not a coding one |
| **R5** Gates | **blocked** | `qms-check` PASS; route tolerance passes | `§15` cannot pass: keyboard inspection, screen-reader reading and the comprehension test are human checks nobody has run, so `PG-002` cannot be signed |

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
