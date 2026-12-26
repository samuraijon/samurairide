# STATUS — Samurai Ride rewrite

**Brief:** v23 (11 Dec 2026). **Audit:** AUD-005 (11 Dec 2026), logged in `qms/records/`.
**Last updated:** 20 December 2026. **HEAD at last update:** run `git rev-parse --short HEAD`; never quote a commit without reading it first.
**Plan status:** final — content, data and chart engineering complete (2026-12-20). PLAN §31 is the single closure record; this file does not keep a second open-row table. No executable content, data or chart engineering item remains. The 18 stated limits are in `qms/records/limitations.csv`. The site is published to GitHub Pages by CI at `https://samuraijon.github.io/samurairide/`; ads stay off (LIM-008). Data acquisition is closed: the candidate queue is resolved, the GoldenCheetah activities, raw_json and timeseries_exceptions tables are held, UCI road results 2024–2026 are held and charted, cyclingdata is held as published stage facts, placements are held 2010–2026 (GR-007), and pre-2010 placements are out of scope for release 1 (LIM-017; recorded owner decision 2026-12-08, GR-015). The §25 UCI name join is complete as `DT-117` (race crosswalk) and `DT-118` (team matches); structured Wikipedia roster/winner extraction is out of release-1 scope (CR-058). Post-closure GoldenCheetah work streams the 92 verified timeseries shards one at a time and holds `DT-119` (31,729 rides >= 3,000 kJ from 2,512,109 activities), `DT-120` (27,585 complete rides; PR-002 registered at `73688ad`, charted as `CH-089`) and `DT-121` (18 title-labelled 18–22 km time-trial rides from 7 athletes over 8 of the 92 shards; PR-003 registered at `3bdda55`, charted as `CH-090`; the above-threshold claim failed); no raw shard is held and no repository split is used (CR-059, CR-060, CR-061). The full 46.95 GB GoldenCheetah timeseries table (92 files) is an accepted limit for release 1 (LIM-016): it is out of scope because it does not fit the 32 GB workspace (22 GB free on 2026-12-18), release charts use the GoldenCheetah files already held, and no release step depends on the remaining 92 files. 90 charts; 16-measure table and 90-chart branch table match the files; 42 studies = 29 executed + 0 executable + 13 written dispositions; 9,956 pages build; `qms-check` PASS, 0 warnings.

**Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 90 release-1 charts (AUD-010 covers 74; CH-075 to CH-090 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

## Working protocol (MIN-5, MIN-6)

1. Ask, **stop**, wait for the owner's yes **in a later message** before any change outside the repo files: visibility, default branch, deploy keys, DNS, hosting.
2. Pushing to `handbook/main` after a phase is normal work (brief rule 9). Pushing to `main` is not.
3. Read `git rev-parse HEAD` immediately before writing a report.
4. No summary until a phase's checks pass. Give a count and a next step.
5. Save state here before the context fills.

## Phase 0 — clean, restructure, audit cycle

| Item | State | Evidence |
|---|---|---|
| AUD-005 findings and CAPAs logged | done | `qms/records/audits.csv`, `nonconformities.csv` (25 rows), `corrective-actions.csv` (21 rows) |
| QMS and gate updated first | done | `scripts/qms-check.mjs` rules 19–30 |
| Cleanup (§9.2) | done | 26 root PNGs and 4 `tmp_charts_*.png` removed; `/*.png` ignored |
| Broken links | done | 2 fixed; rule 19 scans 96 links and passes |
| `editorial_data` complete | done | 89 of 89; rule 20 makes it mandatory |
| British English | done | rule 21 scans page prose; 0 findings |
| `make build` / gate pass | done | build 9,955 pages; `node scripts/qms-check.mjs` exits 0 with 0 warnings |
| `STATUS.md` | done | this file |
| AUD-008 brief-vs-measure check | done | `qms/records/audits/AUD-008.md`: the 300–600 guide covers the story layer; 1,074 whole-page vs 371 story at `51f1128`; seven pages fixed; no rule touched |
| AUD-007 re-audit after the prose trim | done | `qms/records/audits/AUD-007.md`: 74 of 74 chart pages inside 300–600 words, median 371, range 306–582; 0 findings |
| CA-109 chart prose | closed | AUD-007 measured every page in the guide; `AUD-006-MIN-1` closed |
| AUD-006 internal re-audit | done | `qms/records/audits/AUD-006.md`: 9,938 pages, 74 charts, 0 broken links, 0 missing alt, 0 hash drift; one minor on prose length |
| Gate runs in CI with an issue on failure | done | `.github/workflows/quality.yml` (npm ci, emit, gate, build, gate, issue `qms-fatal`) |
| Pushed to `handbook/main` | done | remote `handbook/main` matches the working HEAD |

## Traceability pass — MAJ-1 (headline half) and MAJ-2

| Item | State | Evidence |
|---|---|---|
| Every chart traced to a table | done | `analysis/<slug>/results.json`, 89 of 89 |
| Table hash recorded and checked | done | `table.sha256` plus the recipe's `output_sha256`; rule 24 recomputes both |
| `n` recomputed from data | 75 of 89 | `n_basis` = `sum:<column>`, `rows`, `coverage:<key>` or `count:<col>=<value>` |
| `n` published as an aggregate | 14 of 89 | `n_basis: aggregate` with a written `n_note`; no silent pass |
| Headline statistic recomputed | done | money-like coverage totals, otherwise the charted-unit count; all column sums, mins, maxes and medians stay in `statistics` |
| Page shows the computed figure | done | `ChartFrame` reads `results.json`; rule 24 fails when the built page does not show the value, the hash prefix and the small-sample note |
| Small-sample disclosure | 32 of 32 | each sub-100 chart carries a written `small_n_note`; the page prints it under the caption |
| Raw fetch path | done | `scripts/fetch_raw.py`, `make fetch`, `data/manifests/raw-inputs.json` (220 inputs, hash-checked) |
| Reproduce from a clean clone | done | `make results && make build && make check` |
| Page figures sourced from results.json | done | 50 pages rewired by `scripts/wire_pages.py`; h1, frame line, prose and meta description print `F.<name>.formatted` |
| Gate fails on a hand-typed figure | done | rule 25: 63 printed figures checked, 51 allowed literals in `data/charts-prose.csv` with reasons |
| Seeded data change reaches the page | done | one `eur` value +1 → results and h1 became €2,305,251 with no `.astro` edit |
| Seeded contradiction fails | done | typed €9,999,999 → `R25 CH-062: prints €9,999,999` |
| Rule 25 covers all 90 charts | done | gate R25 checks printed figures on every chart; `scripts/tamper_r25.py` injects one headline per chart and verifies the gate names each chart |

## Phase 1 — core data build

| Item | State | Evidence |
|---|---|---|
| Tier 0 ingest (Korf, Janssens, Bike Book, GoldenCheetah, STATS19, Eco-Counter, GBFS) | done, one physical limit | `data/derived/tier0-inventory.csv`: 38 rows, 37 present, 1 blocked; Korf 4,466,832 rows, Janssens 769,311 results + 8,094 course rows + 8,093 GPX members, Bike Book 80,413 files; STATS19 2019–2023 × 3 tables; Eco-Counter 624 counter-years; GBFS 4,594 stations; GoldenCheetah 185-file manifest, activities/raw_json/timeseries_exceptions tables held (90 files, 5.25 GB, hashes match DT-095) |
| Wikidata cycling extract and coverage funnel | done | `wikidata-races.csv` 41,480 race items, `wikidata-teams.csv` 304, `wikidata-coverage.csv` 12 steps; 508/1,659 corpus names match exactly and 1,064 by tokens; registry teams 0/72 exact and 6/72 by tokens |
| LeTourDataSet ingest and validation | done | `letour-editions.csv` 118 editions (113 men, 5 women); `letour-validation.csv` 6/6 ingest checks pass; 198 cross-check rows against DT-001, 179 agree and 19 differ (as-ran 2025 and 2026) |
| GoldenCheetah full deposit, Eco-Counter, GBFS | done, one accepted limit | GoldenCheetah: manifest + README + athletes + activities (9 shards, 2.47 GB) + raw_json (80 files, 2.77 GB) + timeseries_exceptions (3.7 MB) held (DT-095, 185 files, 52.2 GB listed with LFS sha256; DS-027); Eco-Counter: DT-096, 624 counter-years 2019–2024, 306,736,084 counts; GBFS: DT-097, 3 systems, 4,594 stations at one timestamp. The 92-file timeseries table (46.95 GB) is not downloaded: it does not fit the 32 GB workspace (22 GB free on 2026-12-18) and is an accepted out-of-scope limit for release 1 (LIM-016); release charts use the held GoldenCheetah files and no release step depends on it. Post-closure streaming of the 92 shards produced `DT-119` (31,729 rides >= 3,000 kJ from 2,512,109 activities); each shard was checked against DT-095 and deleted, so the raw table is still not held. `DT-120` filters `DT-119` to 27,585 complete rides (2,476 athletes) and charts H2 durability as `CH-089` under PR-002 (commit `73688ad`) |
| STATS19 2019–2020 | done | DT-094: streamed from the complete 1979-latest files, hashed whole responses; 2019 casualty 153,158 / collision 117,536 / vehicle 216,381; 2020 115,584 / 91,199 / 167,375; 2019–2020 keeps 268,742 / 208,735 / 383,756 rows |

## Data acquisition — candidate queue and open data (2026-12-18)

`data/candidates.csv` has 6 rows, all resolved. Details and exact reasons are in
[`docs/data/candidates.md`](docs/data/candidates.md); the acquisition manifest is
[`data/manifests/acquisitions.csv`](data/manifests/acquisitions.csv).

| Candidate | Decision | Licence / basis | Evidence |
|---|---|---|---|
| LeTourDataSet | acquired | MIT, open-licence | `data/raw/letour/`; `SRC-046`, `DS-020`, `DT-086`, `DT-087`; all four files match GitHub master blob hashes on 2026-12-18; 118 editions; 6/6 ingest checks |
| tw-cycling-data | acquired | CC BY 4.0, open-licence | `data/raw/tw-cycling/`; `SRC-050`, `DS-026`; release dataset-v2026.11.06; sha256 matches CHECKSUMS.txt and datapackage.json; 210,691 rows × 20 columns, 2009–2026 |
| GCRPD (Kaggle) | rejected | Kaggle terms; derivative | duplicate of DS-003, DS-006 and LeTourDataSet, all held directly |
| Cycling World Championships 1927–2024 (Kaggle) | rejected | unknown; PCS scrape | prohibited provenance |
| cyclingdata (R package) | acquired | MIT; published stage facts | `data/raw/cyclingdata/`; `SRC-053`, `DS-030`, `DT-108`; original repo and pkgdown site 404 on 2026-12-18; copy at `will-ball/cyclingdata` preserves Jens Lemb's commits (v0.2.0, MIT); 11,125 stages × 18 columns, 1903–2024, 11 races; owner decision 2026-12-18: published stage facts, not PCS database content |
| UCI results and rankings | acquired | official-facts; federation copyright on presentation and PDFs | `data/raw/uci/api/`; `SRC-054`, `DS-031`, `DT-109`; official UCI Competition API; seasons 2024: 786, 2025: 797, 2026: 836; 2,419 competitions, 26,805 events, 1,367,575 result rows (1,277,471 ranked), 35,382 riders; 0 errors |

Also acquired: cyclingdata 0.2.0 (`SRC-053`, `DS-030`, `DT-108`; 11,125 stages × 18 columns, 1903–2024, MIT, published stage facts) and UCI road results 2024–2026 (`SRC-054`, `DS-031`, `DT-109`; 2,419 competitions, 26,805 events, 1,367,575 result rows, official-facts). From PLAN §25: MMASH 1.0.0 (`SRC-051`, `DS-028`; 24.6 MB, ODC ODbL 1.0, sha256 verified) and Sport DB 2.0 (`SRC-052`, `DS-029`; 177.8 MB, CC BY 4.0, sha256 verified; CYC sessions ingested to `DT-112` with age and binary sex code from `Dem.txt`, charted as `CH-088`).

### Blocked or accepted data items — exact reason and owner decision

| Item | Reason | What the owner must decide |
|---|---|---|
| GoldenCheetah timeseries table | 46.95 GB across 92 parquet files; does not fit the 32 GB workspace (22 GB free on 2026-12-18); accepted out-of-scope limit for release 1 (LIM-016); release charts use held GoldenCheetah files and no release step depends on the remaining 92 files | Accepted; no action for release 1. Reopen only if a larger workspace, or an expanded LIM-010 mirror scope, with at least 47 GB free plus headroom is supplied (PLAN §31) |
| Raw-data mirror off this worktree | Raw data is 7.6 GB in 83,624 files (2026-12-18); the local mirror set is ready in `backups/mirror/` (4 extract-verified archives, 6.26 GB; manifest `data/derived/raw-mirror-manifest.json`); `scripts/mirror_raw.py` and `mirror.env.example` upload and verify through rclone/S3; only a private non-GitHub bucket and project secrets remain (LIM-010); the owner declined GitHub as the destination on 2026-12-18. The mirror covers held raw data only. The accepted LIM-016 table (92 files, 46.95 GB) is not held; no release step depends on it | Create a private Backblaze B2 bucket (default) or another S3-compatible bucket, add `MIRROR_ENDPOINT`, `MIRROR_BUCKET`, `MIRROR_KEY_ID` and `MIRROR_SECRET` as project secrets, then follow `docs/mirror.md`; see PLAN §31 (LIM-010) |
| Road placements before 2010 | No open bulk source; ProCyclingStats is the only complete route (LIM-017; GR-015 decision recorded 2026-12-08) | See PLAN §31 (LIM-017) |

## Phase 2 — variable audit

| Item | State | Evidence |
|---|---|---|
| `variables.csv` with banned predictors | done | 150 derived tables, 1,380 variables: 155 keys, 215 outcomes, 1,010 descriptive; 70 outcome columns carry a banned predictor list |
| Variable audit page | done | `docs/data/variable-audit.md`, generated by `scripts/variables_audit.py` |

## Phase 3 — descriptives and the data page

| Item | State | Evidence |
|---|---|---|
| Table-level descriptives | done | `data/descriptives.csv`: 150 tables, 482,255 rows, variables, year range, empty-cell share and join keys; rebuilt from DT-091 |
| About the data page | done | `/about-the-data/`: reads `data/register.csv` and `data/descriptives.csv` at build time; 9,955 pages build; gate PASS |

## Phase 4 — analysis

| Item | State | Evidence |
|---|---|---|
| Pre-registration protocol | done | `docs/analysis/PREREG.md`: question, unit, n rule, outcome, predictors, banned list, model, uncertainty, falsifier, decision rule, commit proof |
| Pre-registered run | done | the Soup dictionary was frozen at `1a450f3` before `DT-082` ran; BH FDR q = 0.05, 10,000 shuffles, nulls published with the hits |
| Matched models and uncertainty | done where modelled | Wilson intervals and a Brier score against a base rate (home win), a Greenwood band (kit survival), R² labelled descriptive elsewhere; every chart names its method and n |
| Retrospective analyses | stated, not relabelled | the charts and studies published before the protocol keep their method and limits and are recorded as retrospective; a new test registers first |

## Phase 5 — site

| Item | State |
|---|---|
| Section 8.1 page template | done for `/charts/profile-taxonomy/`: question title, answer line, density chart, 400-word story, beginner box, nerd box, limits, related charts; 105 KB |
| `/charts/` thumbnails | done | one range thumbnail per card, drawn from `analysis/<slug>/results.json`; 89 of 89 |
| Other chart pages to the §8.1 template | done | 89 of 89 carry the order question → answer → chart → story → limits → related; `ChartFrame` limits block and `RelatedCharts` |
| Thin race pages: enrich or `noindex` | done | race template and edition template gained record and limits sections; lowest page 312 words, edition 398 (AUD-010) |

## Finish pass — 2026-12-18

| Item | State | Evidence |
|---|---|---|
| B4 DNF hazard chart | done | `CH-086`, `/charts/dnf-hazard/`, `DT-110`, `SRC-054`; 4,941 UCI individual road-race result lists 2024–2026, 521,122 starters, 76,340 non-finishers |
| Grand-tour stage-length chart | done | `CH-087`, `/charts/grand-tour-stage-length/`, `DT-111` from `DT-108` (`SRC-053`); 5,417 road stages 1903–2024 |
| Respiratory-rate chart | done | `CH-088`, `/charts/respiratory-rate/`, `DT-112` from `DS-029` (`SRC-052`); 12 Sport DB 2.0 cycling sessions, 51,932 analysed 1 Hz samples; median breathing rate 16.25 at rest, 34.05 in exercise, 18.65 in recovery |
| Durability chart | done | `CH-089`, `/charts/durability/`, `DT-120` from `DT-119` (`SRC-027`); PR-002 at `73688ad`; 27,585 complete rides from 2,476 athletes; median change -12.4% (95% athlete-cluster bootstrap CI -13.1% to -11.7%), 76.31% of rides declined; secondary work association +0.1588 (CI 0.1388 to 0.1790), failed as registered |
| H4 provenance correction | done | `DT-112` carries age 18–60 and binary sex code from `Dem.txt` (10 coded 0, 2 coded 1); phase medians stored to 2 dp with rise/ratio from unrounded medians; median rise 18.27, ratio 2.29, exercise range 28.9–45.55; chart card and copy aligned |
| H4 single source of truth | done | `/charts/` card, study entry, Rider branch notes and chart page aggregates read `analysis/respiratory-rate/results.json`; no hand-typed H4 summary figures; no stale age/sex or OpenData provenance copy |
| Catalogue | done | H2 charted as CH-089 from DT-120 and H4 as CH-088 from Sport DB 2.0; 42 studies = 28 executed + 0 executable + 14 written dispositions; summary, register and reconciliation generated from the rows and read by R15, R17 and R18 |
| Stale copy | done | `/about-the-data/`, branch gaps, `/charts/` cards and the catalogue prose refreshed to the held tables; hand-typed chart counts removed from `PREREG.md`, the audit checklist and `/method/`; `/charts/` reads counts from the files at build time |
| Review closeout | done | `ChartThumb` requires an explicit verified column on all 89 cards; CH-086 and CH-087 share `src/lib/csv.ts`; TT-pacing card and H2/H3 text match the held GoldenCheetah tables; legacy cards remapped to their own measure; branch and home counts derived from the register; generated reconciliation prose is count-free |
| Thumbnail manifest | done | `analysis/chart-thumbs.csv` is the single slug→statistic owner with reader labels; 79 cards show a verified statistic and 9 an explicit no-preview state with a reason; CH-074 previews staff cost per FTE and CH-037 previews KSI casualties; gate R29 checks the manifest, source and built `/charts/` HTML |

## Private Wikipedia kit and team-page corpus — multilingual pass (2026-12-20)

| Item | State | Evidence |
|---|---|---|
| Crawl scope | done | `scripts/wiki_kit_crawl.py --seasons --teams --fresh`: 5,517 articles fetched across 12 wikis (en, nl, fr, de, it, es, pt, no, sv, ru, eu, ca); 5,213 pages retained in `DT-116`; 304 filtered non-team; 0 article fetch errors; 4 failed image candidates, 0 skipped |
| Private store | done, private only | 3,203 stored candidate images -> 2,841 manifest rows / 1,936 distinct files, 103,872,248 bytes; 2,468 JPEG, 353 PNG, 18 GIF; manifest audit passes (0 missing, 0 orphan, SHA-1/size matches); store is gitignored and not in git, site or LIM-010 mirror |
| Derived measurements | done | `DT-113` 4,006 rows (220 season, 2,983 team, 803 kit-parameter; 2,722 `photograph`, 381 `flat_jersey_drawing`, 34 `colour_swatch`, 66 `other`), `DT-114` 15,429 palette rows for 1,941 images, `DT-115` 3,207 decisions (3,203 stored, 4 failed, 0 skipped), all with meta hashes |
| Multilingual team inventory | done | `DT-116` / `data/derived/wiki-team-pages.csv` 5,213 pages, 3,948 distinct local page/team names; 320 kit-image fields, 2,885 photo fields, 803 kit-parameter pages; 3,192 roster sections (49,307 unique links) and 4,012 results sections (50,808 unique links); heuristic signals only, not verified rosters or winner tables |
| Sources and privacy | done | `SRC-055`, `SRC-056`, `SRC-057`, `DS-032`, `DT-113`–`DT-116` refreshed; 3,203 image rows = 2,662 free, 265 fair-use analysis-only, 276 unread-licence private-analysis-only; public table privacy scan finds no private path, no image hash and no image bytes; docs `docs/data/wiki-kit-crawl.md` describe scope, classification, limits and reproduce steps |
| Checks | pass | `wiki_kit_records.py` verifies meta hashes/rows and privacy; `project_figures.py --check`; `qms-check` PASS 0 warnings; `npm run build` 9,955 pages |

## Phase 6 — writing and credibility

| Item | State |
|---|---|
| Trust pages | done: imprint, disclaimer, privacy, terms, corrections, accessibility, advertising |
| IMS and de-identification | done: `qms/ims/` policy, ISO/IEC 27001 subset, 9 inventory rows, 10 privacy risks; AUD-012 has 0 open checklist gaps; 18 stated limitations are now recorded; gate R28 |
| Methods page to §25 | done (`/method/`) |
| Credits, licences, changelog pages | credits exists; `/changelog/` built from `CHANGELOG.md` at build time (latest rev 108) |

## Decisions recorded

- **Small samples (MAJ-2):** the brief allows two routes, a complete census or a disclosed small sample. Every sub-100 chart stays published with a written note that says which it is. No data was padded, no chart was withheld, and no `n` was changed to reach 100.
- **`n` that cannot be rebuilt from an aggregate table:** the record says `n_recomputed: false` and carries the recipe's own explanation. 75 of 89 are rebuilt from the table itself.
- **Headline:** a figure the page must show, written by the generator, not by the page.

## Standing backlog — closed this pass (2026-12-12)

| Row | State | Evidence |
|---|---|---|
| GR-002 kit image crawl | closed | `kit-images.csv` 6971 images, `kit-palettes.csv` 55,706 rows, `kit-crawl-log.csv` 6971 decisions; DT-005/DT-098 registered and hashes refreshed |
| GR-012 crawl automation | closed, fully automated | full continuation pass consumed the 6,971-title pool: 6,971 kept, 0 refused, 0 skipped, 0 unseen; a manifest change refreshes register hashes, meta, branch counts, docs and PLAN figures; earlier workflow run [`48994591641`](https://github.com/samuraijon/samurairide/actions/runs/48994591641) green and committed `7ac50afbf98d8c5534661d039caa2e5aa0c09b21` directly to `handbook/main`; the workflow skips a no-op and retries a rejected push; gate R27 |
| GR-013 restoration R0–R5 | R0–R3 done; R4 and R5 blocked | R3 five of five families; R4 blocked on lost data and owner choice; R5: `AUD-011` 106 template witnesses, 0 DOM violations; human checks LIM-011 and release record LIM-018/PG-002 blocked; exact inputs in PLAN §31 |
| GR-017 scheduled refresh | closed | `.github/workflows/refresh.yml` runs on push, dispatch and monthly cron; run `48903598586` at `1a36d34` completed success, evidence in `verification/github-runs.txt` |
| GR-020 390 px reflow | closed | key-number fallback at ≤720 px; 390 px measurements in `verification/reflow-390.txt`; gate R26 on every chart page |

## Phase 7 — deploy

| Item | State | Evidence |
|---|---|---|
| GitHub Pages workflow | ready | `.github/workflows/pages.yml`, `docs/deploy.md` |
| Pages source setting | GitHub Actions | repository Pages settings (`build_type: workflow`) |
| Live URL | `https://samuraijon.github.io/samurairide/` | run [`49027250021`](https://github.com/samuraijon/samurairide/actions/runs/49027250021) on `3b596db`; the project site carries the `/samurairide` base path |
| Custom domain `samurairide.com` | optional; not connected | host is final for this build (GitHub Pages, CR-034); connecting needs the owner's yes, a DNS change and the Pages setting (LIM-007; PLAN §31) |
| Ads | off — final on this host | LIM-008; CR-034; built site has no AdSense script and `dist/ads.txt` is a comment only |

## Closure and owner inputs

PLAN §31 is the only closure record. It lists every remaining limitation, blocked scope decision,
deferred item and release-record row with the exact owner or external input required. This file
does not keep a second copy. `qms/records/limitations.csv` holds the 18 structured limitation rows;
`qms/records/releases.csv` holds `PG-001` (`released`) and `PG-002` (`blocked`), whose note records
the accepted `LIM-016` limitation. `qms/records/management-reviews.csv` and `MR-001.md` record the
owner's LIM-016 acceptance decision; full MR-001 remains open under LIM-015. The agent does not
invent legal facts, owner approvals, credentials or human test results.

Closed since the previous pass (not open items): UCI road results 2024–2026 are held from the
official Competition API (`SRC-054`, `DS-031`, `DT-109`) and charted as CH-086 (`DT-110`); H2
durability is charted as CH-089 (`DT-120`, PR-002 at `73688ad`).
IMS limits LIM-001–005 and LIM-012 keep their stated triggers in PLAN §31. LIM-016 is accepted
as an out-of-scope limit for release 1, and MR-001 records that decision; the full MR-001 review
remains open under LIM-015. R4, the remaining crossover cards, deferred models, sensitive charts,
LR-006/I3 and LR-008 point to PLAN §31.

## Major findings — closed or deferred

- **MAJ-1**: closed. Register facts, headline figures and printed prose figures are traced. Rule 25 fails on any typed figure that duplicates a computed value, and on any currency or thousands figure without a record or a written reason. The 51 allowed literals are reviewed with the chart record.
- **MAJ-2**: closed by decision. Every sub-100 chart carries a written small-sample note; no data was padded and no chart was withheld.
- **MAJ-4**: closed for the 74 chart pages audited. AUD-010 measured 74 of 74 with limits and related blocks, 74 of 74 inside 300–600 words, and 74 of 74 `/charts/` thumbnails; `/charts/profile-taxonomy/` is the 105 KB reference page for the §8.1 order. CH-075 to CH-089 use the same template and are checked by R24, R25 and R26.
- **MAJ-5**: closed in code. The gate runs in CI and a fatal opens or updates a GitHub issue. Delivery of GitHub's email depends on the owner's notification settings (LIM-014).
- **MAJ-6**: the fetch path, clean-clone reproduction and CI deploy are done. Data acquisition is closed (2026-12-18): the candidate queue is resolved, the GoldenCheetah activities, raw_json and timeseries_exceptions tables are held, cyclingdata is held as published stage facts, and UCI road results 2024–2026 are held from the official Competition API. The 46.95 GB timeseries table is an accepted out-of-scope limit for release 1 (LIM-016); pre-2010 placements are LIM-017. The off-GitHub mirror set is prepared (4 extract-verified archives, manifest, rclone/S3 script and template) and awaits only owner bucket credentials (LIM-010); it covers held raw data only; the custom domain is LIM-007.

Every remaining limitation, blocked scope decision, deferred item and release-record row is in
PLAN §31. The structured limit register is
[`qms/records/limitations.csv`](qms/records/limitations.csv).
