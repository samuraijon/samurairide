# Loss register — what the previous build held, and what is still missing

> `LR` items record history, not work. The gap register (`PLAN-V4.md` §28) tracks work; this file
> tracks what was destroyed and never came back. Opened 2026-12-08 after an audit of `NC-004`,
> the archive branches and the restoration notes. Owner: Quality Owner. Rev 1.

## How the loss happened

`NC-004`: the previous build ran in an ephemeral worktree. No commit, no remote, no mirror, raw data
gitignored. The only surviving inventory is the one sentence in `NC-004` that calls it a
**840-page build** and names its parts.

## Recovery check, 2026-12-08

Three archive branches were fetched and their trees listed:

| Branch | Tip | Holds the lost families? |
|---|---|---|
| `archive/trip-build` | `5b5867b` | **No.** It is the surviving handbook tip: `src/pages/` holds the current page families only |
| `archive/trip-build-2` | `25c6c9f` | **No.** Same handbook, one commit later |
| `archive/trip-briefs` | `931a789` | **No, and it is a different site.** 103 files: 4 destinations, 5 routes, 3 guides, 4 climbs, Taiwan-focused. Not the 24-event gran fondo layer |

No branch contains `/sportives/`, `/gran-fondo/`, `/intelligence/`, the 945-trace atlas or the old
`pipeline/` as it stood. The loss stands.

## Known losses

| ID | Item | Evidence it existed | State | Consequence |
|---|---|---|---|---|
| `LR-001` | The 840-page site itself | `NC-004` | **Not recovered.** The current site is a rebuild to a different design | No page can be restored; only re-made |
| `LR-002` | 945-trace atlas and the rule that chose those 945 | `NC-004`; `docs/data/ugent-corpus.md` | **Rule unrecoverable.** The subset cannot be reproduced | Replaced by the 8,092-route census; old atlas retired to `/appendix/corpus/` |
| `LR-003` | First `/map/` | `NC-004` | **Not recovered** | Replaced by a different map design |
| `LR-004` | `/sportives/` dataset and page | `NC-004`; R3 | **Partly replaced, not recovered.** The lost dataset is gone. A new 13-event layer (`DT-030`) was built from organiser pages on 2026-12-09. It holds field sizes, not routes, because the GPX files carry no redistribution licence. | `CH-022` built; no sportive geometry |
| `LR-005` | `/gran-fondo/` 24-event layer: first-party dates, measured profiles | `NC-004`; R4 | **Not recovered.** Only the column names `figures_status`, `figures_source` survive | `R4` blocked; owner decision to close R4 without the lost layer or supply licensed per-event route files (PLAN §31) |
| `LR-006` | 24 destination route brochures and month-suitability | catalogue `I3` | **Not recovered** | `I3` carries a written disposition in `docs/analysis/catalogue-status.md`; blocked/deferred with owner choice in PLAN §31: keep the disposition, or supply a licensed new destination sample |
| `LR-007` | EuroVelo ODbL route layer and cycleway km | catalogue `I1`, `I2` | **Replaced 2026-12-09.** Rebuilt from OpenStreetMap route relations (`SRC-018`, `DT-029`), not from the lost file. Development status (`I1`) now comes from `SRC-024` and is charted; cycleway km (`I2`) stays a written disposition, so this is a new layer, not the old one. | `CH-021` and `CH-028` built; `I2` disposition |
| `LR-008` | `/intelligence/` | `NC-004` | **Not recovered; content unknown.** No surviving spec names what it held | Cannot be rebuilt on purpose; blocked with owner decision to retire `/intelligence/` or specify purpose and a licensed source (PLAN §31) |
| `LR-009` | Old `pipeline/` scripts and derived tables | `NC-004` | **Not recovered as files.** Any rule the new pipeline does not restate is gone | Reproducibility depends on what was written down since |
| `LR-010` | PLAN v3 | `PLAN-V4.md` header | **Lost.** Chat only, never committed | Branch merge folded into v4; the rest gone |
| `LR-011` | Wikidata API responses (`DS-002`) | register note | **Never archived.** Derived birth dates held, responses not | Minor; re-fetchable |

Two non-losses, recorded so they are not counted twice: pre-2010 placements are a **decided limit**
(`GR-015`), and non-free team logos were **refused by licence**, never held. Placement coverage is
held for 2010–2026 (`GR-007`: UCI 2010–2020, UGent 2017–2023, UCI API 2024–2026).

## Unknown losses

1. **No manifest.** With no commit, file list, hash or mirror, the known list is memory. Other pages,
   tables or analyses may have existed that nobody has since named.
2. **No count.** How many of the 840 pages were unique content rather than indexes cannot be known.
3. **No value check.** A corrected figure that the new build did not carry over cannot be detected.
4. **Unknown scope.** The plan names sports pages, map, atlas, intelligence, pipeline. It does not
   say whether weather, safety, machine or economy material was in it.
5. **Unknown `/intelligence/`.** Purpose and content are unrecorded.

## What closure does and does not mean

`NC-004` closed on 2026-12-08 when a fresh clone restored from the remote and rebuilt a chart unaided.
That proves **durability of the new site**. It does not prove recovery of any `LR` item. The NC's
containment field says so; this register is the list.

## Recovery routes still open

| Item | Route | Difficulty |
|---|---|---|
| `LR-004`, `LR-005`, `LR-006` | Re-acquire facts from UCI Gran Fondo World Series communiqués and organiser pages; per-event permission and licensed route files required; exact owner decisions in PLAN §31 | Sourcing, needs per-event permission |
| `LR-007` | Re-fetch EuroVelo GPX under ODbL, kept as its own share-alike artefact | Fetch plus licence separation |
| `LR-002` | Cannot be recovered. The replacement census is the answer | Done |
| `LR-008` | Cannot be recovered; owner decision in PLAN §31: retire `/intelligence/` or specify a stated purpose and licensed source | Decision |

## Standing risk

`GR-014` / `CA-005` remain open: `data/raw/` holds 7.6 GB in 83,624 files (2026-12-18) and is
still gitignored with no off-worktree mirror; the workspace filesystem is 32 GB total with 22 GB
free on 2026-12-18. The local mirror set is ready in `backups/mirror/` (four extract-verified
archives, 6.26 GB) with a committed manifest, rclone/S3 mirror script and env template; only the
owner's private non-GitHub bucket and project secrets remain (LIM-010). The hashes are registered,
so every file is re-fetchable, but a worktree restart still deletes the local copies. The mirror
destination is LIM-010 in PLAN §31 and covers held raw data only. The unheld GoldenCheetah
timeseries table is an accepted out-of-scope limit for release 1 (LIM-016) and is not required for
the mirror. This register records the first loss; nothing yet prevents a second.
