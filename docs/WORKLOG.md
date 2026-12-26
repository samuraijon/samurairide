# Worklog — completed and deferred

## Done 2026-12-26 — closure consistency sweep (PLAN rev 65, CR-062)

- **Records aligned with the 90-chart build.** `STATUS.md` counts corrected (90 of 90 charts,
  results and thumbnails; 29 executed + 13 written dispositions; 81 statistics + 9 no-preview
  cards; 76 + 14 `n` bases; 9,956 pages; latest rev 109); PLAN rev 65 fixes §8.1, §12, §14, §19,
  §23, §27 and §31; CR-062 appended; the LIM-015 row now reads 59 CR.
- **CH-027 corrected.** The tyre-width headline and lede claimed the road bike had reached the
  gravel tyre and that the gap closed; `data/derived/bike-tyres.csv` gives road 23 → 28 mm and
  gravel 34 → 44 mm (gap 11 → 16 mm). The h1, lede and study conclusion now state those values.
- **Absurd but true cards.** All eight branches now carry one card taken from a published chart,
  with the figures read at build time from `results.json` and `ngram-cycling.json`.
- **Checked.** `npm run build` 9,956 pages; `qms-check` PASS 0 warnings; `project_figures.py
  --check` matches; `/charts/tt-pacing/` legend dot-to-label gaps measured in the rendered preview
  (30.4 and 30.7 viewBox units) and uniform; pushed to `handbook/main`; quality and pages
  workflows green; live changelog at rev 109.

## Done 2026-12-26 — site preview and CH-090 label fixes

- **Preview uses the production build.** `scripts/pages-base.mjs` adds `/samurairide` to the
  hard-coded links in `dist/` after `astro build`, so the dev server served images and links without
  the base path. The preview now runs `npm run build`, then `astro preview` on port 3001.
- **Preview-host hook.** `astro.config.mjs` reads the optional `PREVIEW_ALLOWED_HOSTS` environment
  variable (one hostname or a comma-separated list) and passes those hosts to Astro's
  `server.allowedHosts`. It is unset in CI and in normal builds, so the default host check is
  unchanged.
- **CH-090 labels.** In `src/pages/charts/tt-pacing.astro` the threshold legend is right-aligned
  inside the plot edge; `recorded CP (100%)` sits below its line at the left of the plot, clear of
  the material-margin label; and the Bland–Altman mean label sits below the mean line, clear of the
  zero line. The legend gaps between dot, text and dot were measured in the browser and evened out.
- **Record pointer.** `STATUS.md` now names `/changelog/` at rev 108.
- **Checked.** Home, `/charts/` and `/charts/tt-pacing/` answered 200 with no console errors and no
  failed assets in a headless browser against the production build; the chart showed 36 data dots
  and no clipped or overlapping label. `qms-check` PASS with 0 warnings;
  `python3 scripts/project_figures.py --check` matches; build 9,956 pages.

## Done 2026-12-20 — H3 20 km TT pacing (PR-003, DT-121, CH-090)

- **Preregistration first.** H3 was the last executable catalogue study and had a written disposition
  because no controlled time-trial field exists. A re-check found that the held `activities.sport`
  free-text field often holds the activity title, including time-trial terms. PR-003 was written in
  `docs/analysis/PREREG.md` and committed at `3bdda55` before any per-second outcome was read; a
  follow-up commit `38d5c2b` recorded the hash. The entry fixes title and session-modifier terms, the
  18.0–22.0 km band, `has_timeseries`, finite `cp_setting > 0`, the 95% power-coverage floor, both
  halves >= 600 s, the valid-time half split, the athlete-cluster bootstrap (10,000 resamples, seed
  20261220), the 105% material threshold and the falsifier.
- **Analysis.** `scripts/goldencheetah_tt_pacing.py` read the held `activities` shards (2,612,687
  activities; 21 title-and-distance matches; 1 recovery-titled ride and 1 ride without `cp_setting`
  excluded; 19 candidates from 8 athletes). It streamed only the 8 timeseries shards holding those
  athletes (shards 7, 17, 21, 37, 56, 66, 79, 91 of 92; size and SHA-256 verified against `DT-095`;
  each raw shard deleted after reading; 1,155,445,902 rows scanned) and dropped one candidate for
  power coverage below 95%, leaving 18 rides from 7 athletes in `DT-121`
  (`data/derived/goldencheetah-tt-pacing.csv`, sha256
  `d17948b8645860cd819764d9e6d1abccca518611fbde995492abdfaeddbdba1b`). No raw shard was held or
  committed.
- **Result.** The registered above-threshold claim failed: median `first_half_cp_pct` is 54.35%
  (95% athlete-cluster bootstrap CI 53.40% to 107.90%) and 27.78% of rides start above CP (95% CI
  8.57% to 85.71%). Median first-minus-second-half power is +2.35 W (95% CI -22.20 to +19.10 W);
  Bland–Altman mean difference -9.67 W (SD 30.12 W; 95% limits -68.71 to +49.37 W). Median half
  power is 166.4 W first and 183.6 W second, median whole-ride power 171.2 W, median recorded CP
  292.5 W, median distance 19.98 km and median duration 2,390.5 s. With 18 rides from 7 athletes the
  result is descriptive only; the title proxy mixes race efforts with easier TT-bike rides and no
  post-hoc subgroup test was added.
- **Chart and records.** `CH-090` is `/charts/tt-pacing/` (title states the failed falsifier) with
  threshold scatter, Bland–Altman panel, values and small-sample note; `/charts/` card, Riders
  branch (10 charts), study entry, analysis doc `docs/analysis/tt-pacing.md`, catalogue (29 executed,
  0 executable, 13 dispositions), PLAN rev 64, CR-061, STATUS, restoration board, release/LIM-018
  records and generated variables/descriptives/figures are updated. Counts: 90 charts = 30 study +
  60 outside; thumbnails 90 = 81 statistics + 9 no-preview; 151 tables, 1,401 variables, 482,273
  descriptive rows; 9,956 pages.
- **Checks and push.** `python3 scripts/emit_results.py` (90/90), `python3 scripts/project_figures.py
  --check` passes; `qms-check` PASS 0 warnings; `npm run build` passes 9,956 pages. Changed files
  committed and pushed to `handbook/main`; working tree clean. The new chart page was not viewed in a
  browser this pass (the preview server remains on port 3001).

## Done 2026-12-20 — H2 durability (PR-002, DT-120, CH-089)

- **Preregistration first.** PR-002 was written in `docs/analysis/PREREG.md` and committed at
  `73688ad` before any outcome aggregate was computed; a follow-up commit `d315769` recorded the
  hash. The entry fixes the hypothesis, `power_change_pct` definition, DT-119 inclusion thresholds,
  athlete-cluster bootstrap (10,000 resamples, seed 20261220), material-fade threshold and falsifier.
- **Analysis.** `scripts/goldencheetah_durability.py` verified and read `DT-119` only, applied the
  complete-case filter (work >= 3,000 kJ, both buckets >= 600 s, power coverage >= 95%, finite power)
  and wrote `DT-120` (`data/derived/goldencheetah-durability.csv`, 27,585 rows from 2,476 athletes,
  sha256 `c4b0f0bf7aa85a5b7bddb957806719adf8438d770d41a93237ce5f43feb6680d`). Exclusions: 15 early
  windows and 4,129 late windows under 600 s; no outcome trimming. No raw shard was fetched or held.
- **Result.** Median within-ride power change is -12.4% (95% athlete-cluster bootstrap CI -13.1% to
  -11.7%); 76.31% of rides declined and 55.92% fell by at least 10%, so the preregistered material
  threshold is cleared. The secondary expectation of a negative Spearman association with total work
  failed: rho is +0.1588 (CI +0.1388 to +0.1790), and tertile medians are -16.9%, -10.1%, -11.1%.
- **Chart and records.** `CH-089` is `/charts/durability/` with histogram, work-tertile panel and
  key numbers; `/charts/` card, Riders branch, study entry, analysis doc, catalogue
  (28 executed, 14 dispositions), PLAN rev 63, CR-060, STATUS, restoration board, release/LIM-018
  records and generated variables/descriptives/figures are updated. Counts: 89 charts = 29 study +
  60 outside; thumbnails 89 = 80 statistics + 9 no-preview; 150 tables, 1,380 variables; 9,955 pages.
- **Checks.** `goldencheetah_durability.py` exits 0; DT-120 hash and rows match meta;
  `project_figures.py --check` passes; `qms-check` PASS 0 warnings; `npm run build` passes 9,955 pages.

## Done 2026-12-20 — GoldenCheetah timeseries storage decision and DT-119 stream

- **What was asked.** The owner asked whether the 46.95 GB GoldenCheetah timeseries
  table needs multiple GitHub repositories to store and work on the dataset.
- **Decision.** No repository split. Git refuses a single file over 100 MiB and GitHub
  Free Git LFS includes 10 GiB of storage per account, not per repository; the workspace
  has 20 GB free, which repository count cannot change. The single-repository route is
  recorded in `docs/data/goldencheetah-timeseries-plan.md` (CR-059).
- **Streaming recipe.** `scripts/goldencheetah_timeseries.py` fetched each of the 92 shards
  into gitignored `tmp/`, checked its size and SHA-256 against `DT-095`, streamed it in
  parquet row groups and deleted the raw shard. All 92 hashes matched. The run covered
  13,295,542,039 samples and 2,512,109 activities.
- **Derived table.** `DT-119` (`data/derived/goldencheetah-activity-work.csv`, 31,729 rows,
  4.0 MB) holds every activity with integrated work >= 3,000 kJ: early (<1,000 kJ) and late
  (>=3,000 kJ) time-weighted mean power, `power_change_pct`, duration, distance and power
  coverage. 27,585 rides have early and late windows of at least 600 s, power coverage
  >= 95% and a change value; 2,600 athletes contribute. Raw shards are not held; the
  table is CC0 and has meta hash `2406ce7bb06e...`.
- **State.** `DT-119` is registered; PLAN rev 62, CR-059, STATUS, variables/descriptives
  (149 tables, 1,367 variables) and the plan doc are updated. H2 durability can now be
  tested from a committed table but is not charted; H3 20 km TT pacing still lacks a TT
  label in `activities`, `raw_json` or `timeseries`; LIM-016 remains the accepted limit
  for the raw table.
- **Checks.** `goldencheetah_timeseries.py --merge-only` exits 0; DT-119 meta hash and
  row count match; `project_figures.py --check` passes; `qms-check` PASS 0 warnings;
  build passes (9,954 pages).

## Done 2026-12-20 — UCI name join (DT-117, DT-118) and roster/winner scope decision

- **What was open.** PLAN §25 still called the join of UCI race names to `corpus.csv`
  and `team-registry.csv` undone. The previous turn's Wikipedia roster/results counts were
  discovery signals without a recorded scope decision.
- **Race crosswalk (`DT-117`).** `scripts/uci_join.py` matches 11,983 UCI race units to
  the 1,452 canonical corpus race names: API 2024–2026 823/2,234 matched (771 canonical,
  9 part exact, 43 token Jaccard ≥ 0.80; 1,411 unmatched) and deposit 2010–2020
  3,399/9,749 matched (3,167 canonical, 62 part exact, 170 token; 9 ambiguous, 6,341
  unmatched; 1,092 same-season matches of 4,548 eligible 2017–2020 race-years). Leading
  years, ordinals, `(ME)`/`(WE)` codes and stage/prologue suffixes are stripped; race
  gender and junior/U23 flags must agree; ambiguous/unmatched stay blank. API matches are
  name-only because API seasons postdate the corpus.
- **Team matches (`DT-118`).** Distinct UCI team strings per source: API placements
  45/524 strings and 293,373/875,942 non-empty rows matched (31 exact-normalised, 12
  exact-core, 2 gender-resolved), 4 mixed-gender strings / 62,071 rows `ambiguous_gender`,
  475 unmatched; deposit road 2010–2020 10/1,471 strings and 86,856/2,140,141 non-empty rows
  matched (8 exact, 2 core), 1,461 unmatched. Matching is exact-normalised/core with
  women and development flags; no fuzzy guesses. The 72-entry registry has no season or
  gender attribute and includes some non-team entries, so matches are name-level, not
  season-resolved entity resolution.
- **Scope decision (CR-058).** Structured Wikipedia team-season rosters and
  Wikipedia-derived winners/race results are out of release-1 scope. `DT-116` roster and
  results section counts stay discovery signals; no roster/winner table is derived from
  them in release 1. Authoritative structured results remain `corpus.csv`, UCI tables and
  tour-winner tables. Reopening needs an owner decision with fields, provenance,
  validation and licence/privacy review.
- **Registration and docs.** `DT-117` (11,983 rows) and `DT-118` (1,995 rows) are
  registered with meta hashes/rows; `scripts/uci_join.py` refreshes their register rows.
  PLAN rev 61, CR-058 (55 CR), `docs/data/uci-results.md`, `docs/data/wiki-kit-crawl.md`,
  STATUS, CHANGELOG rev 104, site copy (`src/lib/branches.ts`,
  `src/pages/about-the-data.astro`) and generated variables/descriptives/figures are updated.
- **Checks.** `uci_join.py` exits 0; meta hashes and row counts verified; variables and
  descriptives pass; figures check passes; `qms-check` PASS 0 warnings; build passes with
  9,954 pages; privacy scan finds no private path or image hash in committed files or
  `dist/`; manifest/store audit passes (2,841 rows, 1,936 files, 0 missing, 0 orphan).

## Done 2026-12-20 — multilingual private Wikipedia kit and team-page corpus

- **Scope.** `scripts/wiki_kit_crawl.py --seasons --teams --fresh` now covers 12 Wikipedia
  language editions (en, nl, fr, de, it, es, pt, no, sv, ru, eu, ca), not only English
  team-season `kitimage` pages and English/Dutch team articles. Localized kit-image fields,
  generic photo fields and lead `pageimage` values are captured; photos are allowed and
  stored in the gitignored private store whether free, fair-use or licence unread.
- **Run and result.** 5,517 articles fetched (0 article fetch errors), 304 non-team pages
  filtered, **5,213 pages** retained. **3,207 candidates** logged: **3,203 stored**, 4
  failed, 0 skipped, 0 unresolved errors. The stored candidates collapse to **2,841 manifest
  rows / 1,936 distinct files** (103,872,248 bytes; 2,468 JPEG, 353 PNG, 18 GIF; 28–864 px).
  Manifest/store audit: 0 missing, 0 orphan, all SHA-1 and byte sizes match; store remains
  gitignored and outside git, the build, the site and the LIM-010 mirror.
- **Measurements and inventory.** `DT-113` 4,006 rows (220 team-season, 2,983 team-article,
  803 kit-parameter; 2,722 `photograph`, 381 `flat_jersey_drawing`, 34 `colour_swatch`,
  66 `other`); `DT-114` 15,429 palette rows for 1,941 distinct images; `DT-115` 3,207
  decisions; new `DT-116` `wiki-team-pages.csv` 5,213 pages (3,948 distinct local
  page/team names; 320 kit-image fields, 2,885 photo fields, 803 kit-parameter pages;
  3,192 roster sections with 49,307 unique links and 4,012 results sections with 50,808
  unique links). `SRC-057` added; `SRC-055`, `SRC-056`, `DS-032`, `DT-113`–`DT-116`
  refreshed. The four failed candidates are recorded in `DT-115`; the roster/results
  counts are heuristic signals, not verified rosters or winner tables, and image kinds
  are automated with no visual review.
- **Privacy and checks.** Public derived tables contain no private path, no image hash and
  no image bytes; 3,203 stored image rows = 2,662 free, 265 fair-use analysis-only and
  276 unread-licence private-analysis-only (manifest rows 2,841 reflect page/provenance/
  SHA-1 collapse). `wiki_kit_records.py` passes; figures check and `qms-check` pass with
  0 warnings; build passes with 9,954 pages; PLAN rev 60, CHANGELOG rev 103, CR-057
  (54 CR), STATUS and `docs/data/wiki-kit-crawl.md` record the pass.

## Done 2026-12-20 — full Commons kit candidate pool consumed

- **No search ceiling.** `scripts/kit_fast_crawl.py --collect-only` followed the Commons API
  continuation token to the end of every query. `cycling jersey` returned 4,902 hits over 10
  pages (4,302 beyond the old 600-hit offset cap), `cycling kit` 1,194 over 3 pages, `cycling
  jersey team` 1,417 over 3 pages and `bike jersey` 992 over 2 pages. The deduplicated pool is
  6,966 unique candidates, 5,277 more than the previous 1,689-title pool, with 6,366 unseen
  titles (old 1,089 unseen + 5,277 new).
- **Workflow overlap.** Scheduled workflow run `50551069866` committed 120 new images to
  `handbook/main` during the pass (archive 600 → 720). All 120 titles are in the 6,966-title
  pool and in the final archive; the full-pool pass supersedes that intermediate count.
- **Full consumption.** The gate accepted CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free
  Art Licence and `No restrictions`; it refused fair use, non-free and unknown licences before
  download, and accepted 32 free GFDL/OGL/Free Art Licence files. All 6,366 unseen candidates
  were gated, downloaded, measured and logged. Thirty-one download failures under the thumbnail
  host's HTTP 429 limit were retried with `--retry-skipped` and all kept. Final archive: 6,966
  images, 6,966 raw files, 55,666 palette rows, 6,966 kept decisions, 0 skipped, 0 refused,
  0 unseen pool titles. Raw store: 1,311,384,374 bytes; 0 missing, 0 orphan.
- **Self-refreshing paths.** The collect and repair path ran `scripts/kit_manifest_records.py`
  and `scripts/project_figures.py` itself when a manifest changed, refreshing meta, register
  hashes, `src/lib/branches.ts`, docs, STATUS, PLAN GR-002/GR-012 and PLAN figures. Repair
  output prints `repair: N rows re-rendered at permitted standard sizes` and each changed row.
  R27 now checks branch-page, docs, STATUS and PLAN counts plus GR-012's decision breakdown.
- **Verification.** Raw-store audit passes: 6,966 manifest rows and distinct paths, 6,966 raw
  files (0 missing, 0 orphan), palette coverage complete (6,926 images with 8 rows, 40 with
  fewer honestly), all path SHA-1 stems and dimensions match, all 6,966 kept log paths and
  SHA-1 fields match; 0 duplicate images/log rows; pool minus log = 0. PLAN rev 59,
  CHANGELOG rev 102, CR-056 (53 CR), STATUS, this entry and the kit archive notes record the
  pass.

## Done 2026-12-19 — audit and repair public Commons kit archive

- **What the audit found.** The private Wikipedia kit corpus was complete (only the recorded 404 and
  commented-out value; no missed active values). The public archive had 156 of 303 raw files missing
  (75 SVG, 75 JPEG, 6 PNG; 20,205,382 bytes), 167 distinct skipped candidates (100 metadata-batch
  misses and 67 failed downloads), 10 wrongly refused `No restrictions` files, 17 duplicate log rows
  (497 rows / 480 distinct titles), and a collector that sliced its first `limit * 4` candidates
  before filtering known titles, stalling the crawl at 480 candidates. Direct unscaled originals
  also hit Wikimedia's new standard-thumbnail HTTP 429 rule.
- **Repairs and downloads.** `scripts/kit_fast_crawl.py --repair-missing` restored all 156 missing
  raw files: 146 byte-identical and 10 re-rendered at permitted standard sizes (7 small originals
  and 3 changed API renders), with manifest, palette and log paths updated. Retrying the 167
  skipped candidates kept all 167; accepting `No restrictions` / `No known copyright restrictions`
  and retrying the 10 refusals kept all 10; the fixed collector selected 120 unseen candidates,
  all kept. The log is deduplicated to 600 rows (all kept); `DT-005` has 600 images, 4,793 palette
  rows and 600 decisions; every raw file exists, all SHA-1 path stems and dimensions match, and
  palette coverage is complete. The 1,689-title collected pool leaves 1,089 unseen candidates for
  later scheduled runs.
- **Code and records.** The crawler now repairs missing raw files, retries skipped/refused rows,
  deduplicates the log, paginates categories and searches 0/200/400 without pre-slicing, uses
  25-title metadata batches with single-title fallback, and builds only permitted standard
  thumbnail URLs. `scripts/kit_manifest_records.py` restores the verified automation run evidence;
  register hashes, meta, `kit-archive.md`, `kit-colours.md`, `jersey-colour-sources.md`, PLAN
  figures, PLAN rev 58, GR-002/GR-012, STATUS latest rev 101, CHANGELOG rev 101, CR-055 (52 CR)
  and this log are updated. `src/lib/branches.ts` carries the 600-image / 4,793-palette counts,
  is refreshed by `scripts/kit_manifest_records.py` and added to the workflow commit list, and
  R27 fails if the branch page counts drift from `DT-005`.
- **Checks.** Build passes (9,954 pages); `qms-check` PASS 0 warnings; figures/branch-table check
  passes; 600 raw files present with 0 missing and 0 orphan; 600 images / 600 kept decisions /
  4,793 palettes consistent.

## Done 2026-12-19 — complete private Wikipedia kit image corpus and image-kind analysis

- **Full coverage.** `scripts/wiki_kit_crawl.py --seasons --teams --fresh` crawled 1,121
  articles: 296 English team-season `kitimage` pages, 162 English team-article `kit_image`
  search hits and 663 Dutch `Wielerploeg` team articles (0 article fetch errors, 0 unresolved
  errors). All 258 candidates have decisions in `DT-115`: 256 stored (95 team-season + 161
  English team-article), 1 failed (`File:Jersey ctw FLX.jpg` on Team Flexpoint, HTTP 404 on
  nlwiki and Commons) and 1 skipped (`Xerez DFC Fútbol Sala` has only a commented-out
  `kit_image`); the crawl meta records `unresolved_errors: 0` because every row has a
  reasoned decision.
  No Dutch team-article photo file exists; 64 Dutch and 4 English kit-parameter rows are
  regenerated from template colours.
- **Private store and licence split.** 256 manifest rows / 251 distinct files (5 shared files
  used on two articles each), 10,318,817 bytes, 118 JPEG / 134 PNG / 4 GIF, width 113–330
  px, height 100–497 px; 229 fair-use-analysis-only, 27 free (CC BY-SA 17, CC BY 3, public
  domain 3, GFDL 2, CC0 2), 0 licence unread. Images stay only in the gitignored private
  store; no image hash, stem or local path is published.
- **Measurements and `image_kind`.** `DT-113` has 324 rows: 95 team-season + 161 team-article
  image rows + 68 kit-parameter rows (208 teams in image rows); 95 season rows cover 49
  teams, 2007 and 2013–2022. `image_kind`: flat_jersey_drawing 194, colour_swatch 3,
  other 59, photograph 0, kit_params 68; the rule is in `docs/data/wiki-kit-crawl.md`
  (evidence precedence: swatch, photograph, flat drawing, measured swatch fallback, other;
  explicit kit images are never filename-skipped; kit params labelled). `DT-114` has 2,008
  palette rows = 251 distinct files × 8, repeating `image_kind`; palettes deduplicate shared
  files. Public tables drop sha1; hashes stay in the private manifest.
- **Records, plan and privacy.** `scripts/wiki_kit_records.py` verifies meta hashes/rows,
  manifest SHA-1 matches and public-table privacy before refreshing `SRC-055`, `SRC-056`,
  `DS-032`, `DT-113`, `DT-114` and `DT-115` (register 202 rows, 55 sources). PLAN rev 57 and
  §26 plus revision history updated; CHANGELOG rev 100; STATUS latest rev 100; WORKLOG;
  `kit-archive.md`, `kit-colours.md`, `jersey-colour-sources.md`, variable audit and
  descriptives regenerated. CR-054 added (51 CR); CR-053 and old entries scrubbed of the
  private filesystem path.
- **Checks.** Crawl exits 0 with 0 unresolved errors; variables audit 145 tables / 1,308 variables; descriptives 145
  tables; figures/branch-table check passes; build passes (9,954 pages); `qms-check` PASS 0
  warnings; all 256 manifest SHA-1 values match stored files; privacy scan finds no private
  path, image stem or image hash in committed files or `dist/` (gitignore rule excepted).

## Done 2026-12-19 — download and measure Wikipedia team-season kit images privately

- **Private copy.** `scripts/wiki_kit_crawl.py --seasons` searched English Wikipedia for
  `insource:"kitimage"` and found 296 team-season articles. 94 had a non-empty `kitimage` file;
  202 had the parameter blank. All 94 images (92 fair-use, 2 free; 63 JPEG, 31 PNG; 2,666,691
  bytes; 113–361 px) are saved in the gitignored private store with a private
  manifest. The crawler resolves file redirects and Commons fallback for licences, and stays on
  the cached page endpoints with a 0.35 s pause; no image bytes enter `data/raw/`, git, `dist/` or
  the site.
- **Analysis tables.** `data/derived/wiki-kit-images.csv` (`DT-113`, 120 rows = 94 season-image
  rows + 26 Dutch kit-parameter rows; 48 teams; seasons 2007 and 2013–2022) records measurements
  only: hex, area share, family, licence, author and citation. `stored` marks
  `fair-use-analysis-only` (92), `free` (2) or blank. `data/derived/wiki-kit-palettes.csv`
  (`DT-114`, 752 rows = 94 × 8 colours) adds saturation and lightness. Dominant families: mixed
  71, black 9, blue 4, red 4, navy 2, white/pink/green/yellow 1 each; top-share mean 0.264.
  The 2021 Deceuninck–Quick-Step row is present (fair-use, 250 × 250, `#004090` 0.299 / `#002030`
  0.250).
- **Records and separation.** `SRC-055`, `DS-032`, `DT-113` and `DT-114` added to
  `data/register.csv`; `scripts/wiki_kit_records.py` refreshes their counts and hashes after a
  crawl, and the public register omits private paths. PLAN §26 and rev 56 document the
  private-analysis exception, with the Commons public archive free-only gate unchanged. `docs/data/wiki-kit-crawl.md` records the
  method, licence separation, coverage gaps (202 blank pages, two women's teams, some photos and
  colour swatches rather than flat drawings) and replay command. `kit-colours.md`,
  `jersey-colour-sources.md`, `kit-archive.md`, `variables.csv`, `descriptives.csv` and their
  generated docs are refreshed. CR-053 added (50 CR); PLAN rev 56 and CHANGELOG rev 99.
- **Checks.** Build passes (9,954 pages); gate PASS 0 warnings including R2 200 register rows,
  R3 `DT-113` 120 rows and `DT-114` 752 rows, and R30 closure records; figures/branch-table check
  passes; variables audit 144 tables / 1,295 variables; private images are gitignored, untracked
  and absent from the build output.

## Done 2026-12-19 — prepare LIM-010 raw mirror archives and upload script

- **Ready without cloud credentials.** Four compressed archives in `backups/mirror/` pack the held
  raw set (83,624 files, 7.6 GB on disk) and total 6,262,364,205 bytes (6.26 GB), inside the 10 GB
  Backblaze B2 free tier. `data/derived/raw-mirror-manifest.json` records each archive size,
  SHA-256, file count and tree hash; the source tree hash is
  `9898dc6e991bb39d1c56be6181b2e34206768b2cef6bf1ffe133834b01e44f92`.
- **Build and mirror tools.** `scripts/build_raw_mirror.py` builds sorted tar+zstd archives and
  extract-verifies every path, size and SHA-256 against `data/raw/`. `scripts/mirror_raw.py`
  checks local archives, prints a dry-run plan, copies to a local test directory, or uploads via
  rclone S3 env vars and verifies names, sizes and checksums after upload. If rclone is absent,
  `--upload` and `--local-dir` bootstrap pinned rclone v1.76.1 into `.cache/tools/rclone` with
  SHA-256 verification; the script also derives the Backblaze B2 region from the endpoint and
  runs an `rclone lsf` bucket preflight before copying. `scripts/raw_mirror_common.py` owns the
  shared manifest validation, `.gitignore` excludes local `.env`/`*.env` files, and
  `mirror.env.example` defaults to Backblaze B2 with placeholders only. `docs/mirror.md`
  documents restore and the four project secrets. No archive was uploaded and no credential was
  committed.
- **LIM-010 state.** PLAN §31/§22, `limitations.csv`, `STATUS.md`, the restoration board, loss
  register, candidates and records index now record the local mirror set as ready and state that
  only the owner's private non-GitHub bucket and project secrets (`MIRROR_ENDPOINT`,
  `MIRROR_BUCKET`, `MIRROR_KEY_ID`, `MIRROR_SECRET`) remain. The mirror covers held raw data only
  and excludes the accepted unheld LIM-016 table. CR-052 added (49 CR); PLAN rev 55 and CHANGELOG
  rev 98.
- **Checks.** Archives extract to the original 83,624-file `data/raw` set; manifest sizes and
  SHA-256 match; `--check`, `--dry-run`, a full rclone local copy-and-verify test and an
  automatic pinned rclone bootstrap local test pass; R30 validates the manifest, shared helper,
  scripts, env template, docs facts and LIM-010 wording; tamper tests on LIM-010 readiness,
  manifest, docs, template, bootstrap pin and gitignore fail R30; build 9,954 pages, gate PASS
  0 warnings, figures check passes.

## Done 2026-12-19 — accept LIM-016 GoldenCheetah limit; record MR-001 decision

- **Accepted limit.** The owner adopted option 1: the 92-file, 46,950,388,626-byte (46.95 GB)
  GoldenCheetah OpenData timeseries table is out of scope for release 1 because it does not fit
  the 32 GB workspace (22 GB free on 2026-12-18). The 46.95 GB download is not held; release
  charts use the GoldenCheetah activities, raw_json and timeseries_exceptions tables already
  held (`DS-027`), and no release step depends on the remaining 92 files.
- **Records.** `LIM-016` is an accepted stated limit in `qms/records/limitations.csv` and PLAN §31;
  `LIM-010` states that the mirror covers held raw data only and excludes the accepted unheld
  table. The `PG-002` note in `releases.csv`, `MR-001` in `management-reviews.csv` and `MR-001.md`
  record the decision; full MR-001 remains open under `LIM-015`. `CR-051` added; PLAN rev 54 and
  CHANGELOG rev 97.
- **Checks.** R30 derives the acceptance from PLAN §31 and checks LIM-010, PG-002, MR-001 and
  current-state docs; tamper tests make R30 fail for the accepted-limit facts, and restore
  passes. Build 9,954 pages; gate PASS 0 warnings; figures/branch-table check passes.

## Done 2026-12-18 — R30 derives closure facts from PLAN §31

- **One owner, gate reads it.** R30 now reads the release gate, limit rows, chart and measure
  totals, workspace/raw figures, placement range, R4/R5 states, PG statuses and deferred rows from
  PLAN §31 instead of a hard-coded copy. It fails when PLAN §31 disagrees with `limitations.csv`,
  STATUS, `data/register.csv`, `releases.csv`, the restoration board or the fact-bearing docs.
- **Historical WORKLOG claims marked.** The rev 50/51 entries now name their historical context
  and mark the LIM-011-only sign-off and CR-046-missing-row lines as superseded; the old 27 GB
  workspace note is past tense with the current 32 GB / 22 GB fact. CR-048 is qualified as a
  rev 51 record.
- **Facts aligned.** LIM-010, STATUS and the restoration board now state raw data 7.6 GB in
  83,624 files; the board states the workspace 32 GB / 22 GB free; workspace, raw and placement
  checks catch a wrong value in any copy.
- **Checks.** Tamper tests on PLAN §31, STATUS, `limitations.csv`, `data/register.csv`,
  `releases.csv`, the restoration board and WORKLOG make R30 fail; restored files give gate PASS
  0 warnings. Build 9,954 pages; figures check passes. CR-050 records the pass (47 CR); PLAN rev 53
  and CHANGELOG rev 96.

## Done 2026-12-18 — canonical closure records and R30 gate

- **One release-gate statement.** PLAN opening and §31, STATUS top, `qms/records/README.md`, the
  `PG-002` note in `releases.csv` and the restoration board carry the same sentence: PG-002 is
  blocked, not signed; PR-005 requires an audit sample covering all 88 release-1 charts (AUD-010
  covers 74; CH-075 to CH-088 were added later), a release manifest (site version, data version,
  script versions), and a signature by a permitted signer who did not author the content; LIM-011
  human checks must also pass. `releases.csv` gains a `note` column and a blocked `PG-002` row;
  `PG-001` stays released.
- **No invented scope decisions.** PLAN §31 rows for Restoration R4, Phase 7 models, Sensitive
  charts, Phase 4 crossover cards, LR-006/I3 and LR-008 state blocked/deferred status and the exact
  owner input. STATUS keeps a pointer only; the restoration board, R3 pages note and loss register
  are aligned.
- **Current facts.** Workspace 32 GB total with 22 GB free; placements held 2010–2026; raw data
  7.6 GB in 83,624 files; 18 stated limits; 88 charts; 16-measure table; R4 blocked. Stale
  2010–2023, 1.6 GB and "three built" notes are superseded in current-state docs.
- **Records.** CR-046 is backfilled in `change-requests.csv` for the 2026-12-11 catalogue closure
  (PLAN rev 30.1, formerly labelled 66); CR-049 records this pass, total 46 CR. PLAN rev 52 and CHANGELOG rev 95 carry the
  change.
- **Gate.** R30 checks the canonical sentence, LIM-018 inputs, blocked PG-002 fields, the six
  deferred/blocked §31 rows, row-by-row owner/limitation/trigger agreement between §31 and
  `limitations.csv`, restoration board R4 and R5 states, fact agreement across current docs, CR-046
  in the CSV, and the neutral `/imprint/` wording. Build 9,954 pages; gate PASS 0 warnings;
  figures/branch check passes.

## Done 2026-12-18 — closure review corrections

> **Historical record, superseded 2026-12-18 by rev 52 / CR-049:** this entry describes the rev 51
> pass. `releases.csv` then held only PG-001; it now holds PG-001 (`released`) and PG-002 (`blocked`).
> Current closure state is PLAN §31.

- **Release record added to the blockers.** At rev 51, LIM-018 recorded that `qms/records/releases.csv` held
  only PG-001, no release manifest exists, and PR-005 requires an audit sample covering all 88
  release charts (AUD-010 covered 74; CH-075–CH-088 were added later), a release manifest and a
  signature by a permitted role. PG-002 cannot be signed until LIM-011 and LIM-018 close.
- **R4 not declared out of scope.** Restored to blocked: the owner must decide to close R4 without
  the lost layer or supply licensed per-event route files; index pages from DT-030 remain live.
  Loss-register LR-006/LR-007 and the restoration board are aligned.
- **Scope rows.** PLAN §31 lists deferred models and sensitive/excluded scope; phase 4 points to
  catalogue dispositions; GR-007 shows 2010–2026 coverage.
- **Imprint and stale notes.** `/imprint/` uses neutral "not yet supplied" wording for KvK/VAT;
  27 GB workspace notes changed to 32 GB (22 GB free on 2026-12-18) in STATUS, register and data
  docs; `qms/records/README.md` lists `releases.csv`; PLAN rev 51 and CR-048 record the pass.
- **Checks.** Build 9,954 pages; gate PASS 0 warnings; figures/branch check passes; 18 limitations
  all `stated`. At rev 51, `PG-001` was the only release row; rev 52 adds the blocked `PG-002` row
  (CR-049).

## Done 2026-12-18 — plan closure

> **Historical record, superseded 2026-12-18 by rev 52 / CR-049:** this entry describes the rev 50
> pass before LIM-018, the CR-046 backfill and CR-049. Current closure state is PLAN §31.

- **Final status.** PLAN rev 50 added §31, which covered every row then open (LIM-001–017 and
  restoration R4) with a final disposition and the exact owner or external input still needed.
  No executable engineering item remained. At rev 50, the formal `PG` sign-off had LIM-011 as its
  only listed dependency; **superseded:** PLAN §31 now records PG-002 blocked on LIM-011 and
  LIM-018 (88-chart audit sample, release manifest and permitted signer).
- **Rows answered by records.** GitHub Pages host and ads-off are final for this build (CR-034);
  built output was checked for the absence of an AdSense script and a comment-only `ads.txt`.
  Pre-2010 placements are out of scope for release 1 by the recorded 2026-12-08 decision
  (GR-015). UCI 2024–2026 is already held and charted, so that row was removed from the owner
  action list.
- **Blocked with exact input.** Imprint legal details (LIM-006); optional custom domain
  (LIM-007); later ad inputs (LIM-008/009); non-GitHub raw mirror and write credentials
  (LIM-010); workspace or mirror with at least 47 GB free for the GoldenCheetah timeseries
  (LIM-016); MR-001 schedule and minutes (LIM-015; inputs ready: AUD-012, QO-1…15, 22 risks,
  25 NC, 21 CA, 43 CR, 17 limits at rev 50; PLAN §31 now records 46 CR and 18 limits); four human
  accessibility/comprehension checks (LIM-011);
  branch archive (LIM-013); GitHub failure email confirmation (LIM-014).
- **Records.** `STATUS.md`, `qms/records/limitations.csv`, `docs/restoration/STATUS.md` (stale R3
  prose corrected), `docs/deploy.md`, `PLAN-V4.md` and CR-047. At rev 50, CR-046 was cited by the
  historical rev 30.1 line (formerly labelled 66) and had no CSV row; **superseded:** CR-046 is now backfilled in
  `qms/records/change-requests.csv` (CR-049). No code, data or chart changed.
- **Checks.** Build 9,954 pages; gate PASS with 0 warnings; figures and branch table check pass.

## Done 2026-12-18 — H4 single-source figures

- **Wired to results.** The `/charts/` card, the `src/lib/study.ts` entry, Rider branch notes and
  the aggregate labels and counts in `src/pages/charts/respiratory-rate.astro` read
  `analysis/respiratory-rate/results.json`; per-session lines and points still read `DT-112`.
- **No copied figures.** Phase medians, recovery counts, sample counts and age/sex counts are no
  longer typed by hand in presentation code.
- **Checks.** Build 9,954 pages; gate PASS with 0 warnings; H4 figures match across the card, chart
  page, study entry and results record; stale provenance search passes.

## Done 2026-12-18 — H4 provenance and rounding correction

- **Demographics.** `Dem.txt` does publish age (18–60) and a binary `Sex` code (10 coded 0, 2 coded
  1); `DT-112` now carries `age_years` and `sex_code` from it, with no subgroup comparison because
  the archive gives no label mapping. The chart, study entry, branch copy and analysis doc no
  longer say age and sex are unpublished; stale OpenData wording is removed.
- **Rounding.** Phase medians are stored to 2 decimal places and `rise_bpm`/`exercise_ratio` are
  computed from unrounded medians before rounding (median rise 18.27, ratio 2.29; exercise range
  28.9–45.55). The `/charts/` card prints 16.25, 34.05 and 18.65.
- **Records.** DT-112 hash, coverage and register notes updated; PLAN rev 48, CHANGELOG rev 91,
  STATUS, CR-044 and generated audit, figure and raw-input files refreshed; PLAN §23 physiology
  source now names Sport DB 2.0.
- **Checks.** Build 9,954 pages; gate PASS with 0 warnings; 88 thumbnail cards; chart prose inside
  the 300–600 word guide.

## Done 2026-12-18 — H4 respiratory rate (CH-088)

- **Ingest.** `scripts/sportdb_respiratory.py` reads the CYC folder inside `SportDB2.zip`, checks
  the archive sha256, parses phase times from `TrNote.txt` and the BioHarness 3.0 breathing-rate
  series at 1 Hz, trims 60 s at both ends of each phase and drops values outside 3–80 breaths/min.
  It writes `data/derived/sportdb-respiratory.csv` (`DT-112`, 12 rows) and its meta: 51,932 of
  56,254 samples analysed, 4 impossible values (2 in windows), one phase end clamped by 2 s.
- **Result.** Median breathing rate was 16.25 breaths/min at rest, 34.05 in exercise and 18.65 in
  recovery. All 12 sessions rose in exercise (median rise 18.25, median ratio 2.29); 10 of 12
  recovery medians stayed above rest and one (S5) stayed above exercise.
- **Chart and records.** CH-088 `/charts/respiratory-rate/` is registered with config, thumbnail
  row, Riders branch entry, study metadata and page; H4 moves to Executed (27 executed, 0
  executable, 15 dispositions; 88 charts = 28 study + 60 outside). PLAN rev 47, STATUS, CHANGELOG
  rev 90 and CR-043 record the change.
- **Checks.** Build 9,954 pages; gate PASS with 0 warnings; 88 thumbnail cards = 79 statistics +
  9 no-preview states; chart prose inside the 300–600 word guide.

## Done 2026-12-18 — thumbnail manifest

- **One mapping owner.** `analysis/chart-thumbs.csv` maps each of the 87 chart slugs to a verified
  statistic column or an explicit no-preview state with a reason. `/charts/` now calls
  `<ChartThumb slug="..." />` with no inline column.
- **No bogus previews.** 78 cards show a real statistic from their own `results.json`; nine charts
  without an honest numeric summary (CH-003, CH-005, CH-012, CH-013, CH-014, CH-019, CH-020,
  CH-025, CH-072) render a dashed no-preview thumbnail. CH-074 previews staff cost per FTE and
  CH-037 previews KSI casualties.
- **Labels and guard.** The manifest carries a reader label for every preview; gate rule 29
  validates the manifest against `data/charts.csv` and `analysis/*/results.json`, rejects
  structural columns and inline columns, and checks the built `/charts/` thumbnail state, column,
  label and aria-label for all 87 cards.
- **Records.** PLAN rev 46, STATUS, CHANGELOG rev 89, CR-041, CR-042 and the audit checklist updated.

## Done 2026-12-18 — review closeout

- **H4 moved to executable from data already held.** Sport DB 2.0 (`SRC-052`, `DS-029`) is held
  under CC BY 4.0 and awaits ingest, so H4 is no longer a disposition. The catalogue is 42 studies
  = 26 executed + 1 executable + 15 written dispositions; the summary block is generated by
  `scripts/reconcile_catalogue.py` and checked by gate rule 18.
- **Counts generated, not typed.** The catalogue header has no hand-typed counts; `chart_register.py`,
  `reconcile_catalogue.py` and qms-check R15/R18 read the executable, disposition, study and chart
  rows. `/charts/` reads the chart count, branch count and study counts from the files at build time,
  and `/method/` no longer prints a chart count.
- **ChartThumb explicit columns.** `ChartThumb` now requires `column` and throws if the statistic is
  missing or has no numeric range. All 87 cards pass a verified column; CH-086 uses `non_finish_pct`
  and CH-087 uses `median_km`.
- **Shared helper.** `src/lib/csv.ts` holds `parseCsv` and `quantile`; CH-086 and CH-087 import it
  and drop the duplicated code and dead imports.
- **Follow-up fixes.** H2 and H3 now describe the held GoldenCheetah tables correctly (`activities`
  per activity, `raw_json` one original JSON per athlete, per-second samples in the missing
  `timeseries` table); the catalogue H1 no longer types its size; branch-index and home counts come
  from `branches.ts`; `/charts/` unbuilt copy names held data; legacy card thumbnails point at each
  chart's own measure where one exists, with formatted labels (`CR-039`); the generated
  reconciliation prose no longer types the study total and the unbuilt subtitle no longer claims a
  limit row on every card (`CR-040`).
- **Records.** PLAN rev 45, STATUS, CHANGELOG rev 88, CR-038, CR-039 and CR-040 updated;
  `PREREG.md` and the audit checklist no longer carry chart counts.

## Done 2026-12-18 — site finished

- **B4 DNF hazard built as CH-086.** `scripts/uci_dnf.py` reads the UCI Competition API placements
  (`DS-031`) and writes `data/derived/uci-road-dnf.csv` (`DT-110`): 4,941 individual road-race
  result lists in 2024–2026 (1,990 one-day, 2,951 stages), 521,122 starters, 76,340 non-finishers.
  One-day races lost 33.9% of starters against 4.6% in stages; the chart is a two-panel histogram
  at `/charts/dnf-hazard/` with study, limits and caveat. B4 moves from Disposition to Executed.
- **Grand-tour stage length built as CH-087.** `scripts/grand_tour_stages.py` reads `DT-108`
  (cyclingdata 0.2.0) and writes `data/derived/grand-tour-stage-length.csv` (`DT-111`): 5,417 road
  stages at the Tour, Giro and Vuelta, 1903–2024. Median 311.0 km in the 1900s and 178.0 km in the
  2020s, most of the fall in the 1930s; the chart is at `/charts/grand-tour-stage-length/`.
- **Stale copy fixed and counts made dynamic.** `/about-the-data/` "What is missing" now names the
  held GoldenCheetah partial deposit, GBFS snapshot, Eco-Counter, STATS19 2019–2020 and the
  placements coverage; branch gaps carry DT-108 to DT-111; `/charts/` shows 87 charts and two
  unbuilt cards; the catalogue's H2–H4 disposition text now states what is held (GoldenCheetah
  activities/raw_json/timeseries_exceptions, Sport DB 2.0) and why no chart exists yet.
  `chart_register.py`, `reconcile_catalogue.py` and gate rule 18 read the study counts from the
  catalogue rows instead of hardcoded 25/17. 42 studies = 26 executed + 16 dispositions; 87 charts
  = 27 study charts + 60 outside. A follow-up pass fixed the two new card thumbnails, two SVG
  label overlaps, the CH-087 card wording and old 85-chart counts in `PREREG.md` and the audit
  checklist.
- **Records.** `docs/analysis/dnf-hazard.md` and `docs/analysis/grand-tour-stage-length.md` added;
  catalogue, PLAN rev 44, STATUS, CHANGELOG rev 87 and CR-037 updated; variables, descriptives,
  reports and figures regenerated.

## Done 2026-12-18 — owner decisions: cyclingdata, UCI API, mirror

- **cyclingdata re-acquired.** Owner decision: use the published stage facts, not
  ProCyclingStats database content. The original `jenslemb/cyclingdata` repo and pkgdown
  site returned 404 on 2026-12-18; the copy at `will-ball/cyclingdata` preserves Jens
  Lemb's commits (v0.2.0, MIT). Tarball 332,419 bytes, `cyclingdata.rda` 320,191 bytes
  (sha256 `3c61467b…`); parses to 11,125 stages × 18 columns, 1903–2024, 11 races.
  `SRC-053`, `DS-030`, `DT-108` (`data/derived/cyclingdata-stages.csv`).
- **UCI road results 2024–2026 acquired.** Owner approved the per-event parser project.
  Official UCI Competition API: 2,419 competitions (2024: 786, 2025: 797, 2026: 836),
  26,805 events, 1,367,575 result rows (1,277,471 ranked),
  35,382 distinct riders, 0 errors. `SRC-054`, `DS-031`, `DT-109`
  (`data/derived/uci-road-2024-2026.csv`); raw responses and placements stay in
  `data/raw/uci/api/` (gitignored).
- **Mirror destination.** Owner declined GitHub as the raw-data mirror destination;
  `LIM-010` stays open for a non-GitHub destination and access.
- **Limitations.** `LIM-017` re-scoped to pre-2010 road placements; `LIM-010` updated.

## Done 2026-12-18 — data acquisition

- **tw-cycling-data acquired.** Release `dataset-v2026.11.06` (CC BY 4.0, stated in DATASET.md,
  DATASET.en.md, docs/API.md, CITATION.cff and datapackage.json) downloaded to
  `data/raw/tw-cycling/`: 4 files, 8,929,120 bytes. Both data files match CHECKSUMS.txt sha256;
  the CSV parses to 210,691 rows × 20 columns (2009–2026, 221 races, 317 race-years) and the
  JSON to 210,691 records. `SRC-050`, `DS-026`.
- **LeTourDataSet verified.** All four CSVs in `data/raw/letour/` match the GitHub master blob
  hashes on 2026-12-18; 118 editions, 6/6 ingest checks pass, 198 cross-check rows (179 agree,
  19 differ). `SRC-046`, `DS-020`, `DT-086`, `DT-087`.
- **GoldenCheetah tables downloaded.** Activities (9 shards, 2.47 GB), raw_json (80 files,
  2.77 GB) and timeseries_exceptions (3.7 MB) are held; all 90 files match the LFS sha256 in
  `DT-095`. `DS-027`; `DT-090` now records 38 rows (37 present, 1 missing); `DT-040` reads the
  held shard instead of `/tmp`. The 92-file timeseries table (46.95 GB) is not held: larger than
  the 27 GB workspace then in use (now 32 GB with 22 GB free; `LIM-016`).
- **MMASH 1.0.0 and Sport DB 2.0 acquired.** MMASH (PhysioNet, ODC ODbL 1.0, 24.6 MB, 22
  subjects, 153 zip members) in `data/raw/mmash/` (`SRC-051`, `DS-028`). Sport DB 2.0
  (Mendeley Data V2, CC BY 4.0, 177.8 MB, 168 datasets, 11 sports, 12 cycling) in
  `data/raw/sportdb/` (`SRC-052`, `DS-029`); both files match the Mendeley API sha256.
- **Candidate queue closed.** LeTourDataSet and tw-cycling-data acquired; GCRPD rejected
  (duplicate of held sources); Cycling World Championships 1927–2024 rejected (prohibited
  provenance); cyclingdata blocked (no open licence, site 404, not on CRAN, no GitHub repo);
  UCI results blocked (no bulk download, no open licence; 2017–2023 held via `DS-003`,
  2024–2026 needs a per-event parser project, `LIM-017`). Evidence:
  [`docs/data/candidates.md`](data/candidates.md), `data/manifests/acquisitions.csv`,
  `data/candidates.csv`.

## Done 2026-12-12 — every remaining key-number row

- **C4/C8 built as CH-081.** A frozen Ngram fetch for “gravel bike” and “Tour de France”, English
  2019 corpus. Gravel appears after 2010; the Tour is present across 1900–2019. Two panels, two
  scales. `DT-103`, `SRC-033`.
- **C5 built as CH-082.** A Wikidata query counts cyclist biographies by Wikipedia language.
  English leads with 18,315; 25 editions are held. `DT-104`, `SRC-044`.
- **C6 built as CH-083.** 2025 English Wikipedia pageviews for the 57 unique Tour winners;
  Pogačar leads with 1,262,694. `DT-105`, `SRC-026`.
- **R8 built as CH-084.** First-season women as a share of new ranked road riders, 2010–2020:
  9.79% to a 27.13% peak. `DT-106`, `SRC-012`.
- **K8 built as CH-085.** Women’s WorldTeams use 13 suppliers for 14 teams; men’s teams use 16
  for 18. They do not get fewer kit suppliers. `DT-107`, `SRC-021`.
- **K3, P8 and N7 closed as exclusions.** K3: 4 of 24 exact and 7 of 24 Jaccard token matches (`scripts/k3_match.py`). P8:
  Overpass returned HTTP 502 on the way-tag query. N7: the official UCI class prize PDF has no
  route distance. Evidence: [`docs/analysis/exclusions.md`](analysis/exclusions.md).

## Earlier completions

> Last updated 2026-12-18. The repo-actionable plan is complete. This is the closed worklog;
> owner/external limits are in `qms/records/limitations.csv`. `docs/restoration/STATUS.md` stays the
> formal R0–R5 board.

## Done 2026-12-12 — P7

- **P7 built as CH-075.** The gradient census already held the share of each route at 4% or
  steeper, so the held key-number row needed a chart, not a new source. The census covers 8,080
  routes: the median route spends 7.66% of its distance there, 1,189 routes have no such section,
  and 1,041 spend at least a fifth of their distance there. Page `/charts/route-uphill/`;
  `DT-026`, `SRC-013`, CC BY 4.0.

## Done 2026-12-12 — M8

- **M8 built as CH-080.** The raw Bike Book already held e-bike propulsion, price and weight, so
  the held Machine row needed a price-per-kilogram chart. The median e-bike is $78.39 per kg against
  $133.28 for a pedal bike, because the e-bike is heavier; per bike, the e-bike costs more. Machine
  now has twelve charts. Page `/charts/ebike-value/`; `DT-102`, `SRC-023`.

## Done 2026-12-12 — M7

- **M7 built as CH-079.** The raw Bike Book drivetrain field already held a rear cog count, so the
  held Machine row needed a category chart. Road, gravel and mountain bikes each have a median of
  11 rear cogs; BMX and track are single-speed. Machine now has eleven charts. Page
  `/charts/bike-gears/`; `DT-101`, `SRC-023`.

## Done 2026-12-12 — N8

- **N8 built as CH-078.** The Eurostat table already held enterprises and employment, so the held
  key-number needed a firm/job chart. The EU27 total is 2,440 enterprises and 38,029 people;
  Czechia has the most firms and Germany the most employees. Economy now has thirteen charts. Page
  `/charts/bike-firms/`; `DT-100`, `SRC-028`.

## Done 2026-12-12 — N6

- **N6 built as CH-077.** The 2023 Comtrade table already held export value and net weight, so the
  held key-number needed a ratio chart. The median exported kilogram is worth $22.81; Germany is
  highest at $82.23 and Malta lowest at $4.37. China exports the most weight but sits near the
  bottom of the value ranking. Economy now has twelve charts. Page `/charts/bike-value/`; `DT-067`,
  `SRC-034`.

## Done 2026-12-12 — C7

- **C7 built as CH-076.** The 7,304-article census already held every page's wikitext byte length,
  so the held Culture row needed a distribution chart. The median article is 5,067 bytes; the
  longest is the 2026 UCI Mountain Bike season table at 466,621 bytes. Culture now has four charts.
  Page `/charts/article-length/`; `DT-099`, `SRC-020`, CC BY-SA 4.0.

## Done this pass (rev 66)

- **The catalogue is closed.** Five rows the previous pass called blocked are charts: B3 read the
  career table backwards (CH-070), C2 and C3 on a census of all 8,092 profiles (CH-072, CH-073),
  D1 after its dictionary was committed (CH-071), and E4 from four filed years at the NBB (CH-074).
  E1, E2 and F1 are recorded as executed against charts already shipped. The other 17 rows carry
  a disposition naming what they would have measured, the sources and years searched with URLs,
  and why each failed. `qms-check` rule 15 now refuses a `Blocked` section and requires a URL in
  every disposition. No chart count changed by hand: 69 → 74, 25 executed, 17 dispositions.

- **The NBB register is not closed.** The API returns 403, which an earlier pass read as proof that
  the filed accounts were unreachable. The public consultation page renders in a browser and
  exports each deposit as CSV; four years of Captains of Cycling were read rubric by rubric
  (`DT-085`), and the recipe stops if 1021 + 1022 does not equal 1023.

## Completed, with later notes

- Add a second team's filed accounts, by company number, so `DT-085` becomes a comparison rather
  than one company.
- Replace the constant `finishers` column in the corpus, or drop finish rate from the next Soup
  dictionary; the current run reports its zero honestly.
- Ingest the full 107 GB GoldenCheetah deposit before attempting H2/H3.

## Done earlier this day (rev 62–65)

- **The monuments, after a written cleaning rule (A6).** The catalogue called DT-020 contaminated.
  It was not: all 4,868 rows carry a numeric rank and a rider. What it lacked was a rule. DT-079
  keeps the five men's monuments, race-years with at least five ranked places (478 of 491), ranks
  1–10, and excludes blank nationalities from the shares instead of guessing them. CH-069 draws
  the result: Belgium holds 44.2% of 4,043 recorded top-ten places and Italy 21.9%. Belgium was
  at 80.4% in the 1930s and 14.0% in the 2000s, as the decades widen from 5 nations to 28.

- **Prize money per kilometre, the blocked E3 row.** The catalogue said E3 needed "race distance"
  and that the distances were already held; that was true, so the block was a join, not a
  purchase. DT-078 takes the seven funds from DT-072 and the same edition's route length from
  DT-001 (Tour) or DT-024 (Giro, Vuelta). A prize edition with no distance stops the recipe.
  CH-068 draws it: in 2025 the Tour paid €698 per km, the Giro €475 and the Vuelta €352, so a
  Tour kilometre pays 1.98 times a Vuelta kilometre. The distance basis is printed on every row
  because the 2025 Tour is as-run and the other six are as-reported.

- **The Giro Women 2024, from the RCS CDN.** The 2024 *I Quadri della Corsa* sits on
  `d3g42de5vbfx19.cloudfront.net`, the roadbook CDN that also serves the 2021 and 2024 men's
  Garibaldi. The copy is byte-identical to the file held here. Article 28 prints fourteen lines
  and the printed total of €250,000; DT-077 rereads them and stops unless they equal the 2025
  lines in DT-075. They do, to the euro, so the RCS race did not change its fund. CH-066 now
  cites the 2024 table; the Giro share stays at one year because no 2024 men's Giro regulation
  was found.

- **Two years of the women's share.** ASO hosts the 2024 Tour, Tour Femmes, Vuelta and Vuelta
  Femenina regulations. DT-076 checks each printed total and CH-067 draws the share: Tour Femmes
  10.73% to 11.25%, Vuelta Femenina 12.27% to 11.74%. Both moved by half a point while the funds
  moved in opposite directions with the stage count. The Giro Women 2024 is still not cited: the
  only copy found sits on a CDN whose ownership is unconfirmed.

- **The Giro Women, from the RCS roadbook.** RCS Sport hosts the 2025 *I Quadri della Corsa* on
  giroditaliawomen.it; article 30 prints fourteen prize lines and a total of €250,000. DT-075
  checks the lines in order, and CH-066/DT-074 now sets all three women's funds against the
  men's: Tour 11.3%, Giro 15.3%, Vuelta 11.7%. Per racing day the Giro is the closest at 40.1%.
  The chart no longer has a missing race.
- **Women's Tour fund, from the ASO PDF.** DT-073/CH-065: €259,430 plus €4,722 tax, 11.3% of
  the men's fund; the winner takes €50,000 against €500,000. La Vuelta Femenina is held
  (DT-074/CH-066, 131,020 = 11.7% of the men's).
- **Prize series, 2014–2025.** Seven official regulations: Tour 2019/2021/2025, Vuelta
  2019/2025, Giro 2014/2025. DT-072/CH-064: Tour +0.6%, Vuelta −0.4%, Giro +18.7%. The Giro
  2019/2021 gap is documented because no official PDF was found.
- **Giro and Vuelta added, special pots separate.** DT-071/CH-063 compares the three 2025
  funds: Tour 2,305,250, Giro 1,636,460 (867,510 + 768,950), Vuelta 1,115,775. Every split is
  checked against the document's printed total. A prize series across years is a later step.
- **Prize PDFs, downloaded and parsed.** ASO/RCS 2025 regulations for the Tour, Giro
  and Vuelta are in the gitignored raw folder, hashed in DS-011. CH-062/DT-070 reads the
  Tour summary: €2,305,250, half to the final GC, and the recipe stops if the eight lines
  do not sum to the printed total. The Giro and Vuelta are held, not charted.
- **Wikipedia list, checked and used once.** `List of bicycle-sharing systems` gives 898
  rows with a launch year and a closure marker: CH-061/DT-069, 572 systems, 63 starts in
  2013, 109 marked closed. The search around it is in `docs/data/alternative-sources.md`:
  race articles hold no prize table, Wikidata team aliases cover 53.2% of race-years, and
  the GitHub repos are scrapers with no data licence. K3 was later closed as an exclusion; see `docs/analysis/k3-decision.md`.
- **Alternative sources, not crawls.** World Bank population (CC BY 4.0) and UN Comtrade HS 8712
  (official facts, small extract) unblock three questions: riders per million (CH-058, DT-066),
  bicycle trade balance (CH-059, DT-067) and import weight per person (CH-060, DT-068). The search
  record is `docs/data/alternative-sources.md`, including what was refused: Comext is bulk-only,
  OEC has no licence check, and PCS, FirstCycling and 99spokes stay refused.
- **K3 is closed as an exclusion.** The UCI deposit gives 864 non-empty winning-team strings; the kit
  deal table has 24 lineages. After normalisation, 4 lineages match exactly and 7 reach Jaccard 0.6;
  the results cover 2010–2020 while deals run 2003–2027. A name join would be a guess. See
  `docs/analysis/k3-decision.md` and `scripts/k3_match.py`.

- **The held work list, built.** Nine charts from data already in hand: STATS19 hour, month and
  rural/urban (CH-049–051, DT-057–059); rider win share, peloton age and early-win careers
  (CH-052–054, DT-060–062); wins by country and race editions per season (CH-055–056,
  DT-063–064); kit suppliers by country (CH-057, DT-065). The peloton-age page corrects the
  deposit's extraction-date `age` column to the season; the race-days page counts editions and says
  it cannot count days. `K3` was later closed as an exclusion: a deal-length-by-wins join needs a
  per-season team-id crosswalk the corpus does not carry; see `docs/analysis/k3-decision.md`.
- **`/data` reads the register.** The page is generated from `data/register.csv` at build time
  (32 sources, 7 retrievals, 65 derived tables) and can no longer drift from the file.
- **STATS19 raw on disk.** The five older scripts now read `data/raw/stats19`, not `/tmp`, so the
  files survive a restart like the Bike Book mirror.

- **Bike Book on disk.** The full checkout is mirrored at `data/raw/bikebook/vehicle_models`
  (701 MB, 80,413 files, gitignored) and registered as `DS-007`; every Bike Book script now reads
  the mirror by default, so no table depends on `/tmp` any more.
- **Feature price gap.** CH-048 (DT-056) compares five features with their base inside a category
  and year: carbon 345%, 12-speed 329%, disc 289%, electronic 284%, 700c 110%. 220 cells over
  23,419 model-years; a catalogue contrast, not a causal effect.

- **Bike Book, second pass.** CH-046 is a chained same-model price index (DT-054): 761 groups,
  4,828 group-years, 127.2 in 2025 against 100 in 2010, with +6.38% in 2021 and +9.76% in 2022.
  CH-047 is the e-bike share (DT-055): 1.2% of models in 2012, 33.0% in 2025, city at 49.2%.

- **Bike Book.** The full catalogue is read: 80,413 files, 62,208 pedal bikes, 244,239 sizes. Four
  charts: CH-042 every-bike geometry (DT-050, 338 bins), CH-043 groupset price ladder (DT-051, 32
  series), CH-044 weight against price (DT-052, 7,224 model-years) and CH-045 how the modern bike
  changed (DT-053, 2012–2026). The raw checkout is still only in `/tmp`; mirror it with `GR-014`.
- **UCI bands.** The top rule and the footer edge use the five UCI rainbow stripes, blue, red, black,
  yellow, green, at the RGB values of the 2025 UCI jersey guidelines.

- **Identity and look.** Site renamed **Cycling, Measured**; light, spacious visual system
  (`src/styles/global.css`), sticky translucent header, rounded cards, one accent colour.
- **Navigation.** The only nav items are the eight branches; races, map, charts, data, method,
  about, credits and the appendices moved to the footer.
- **Home.** Hero plus the eight branches. The eleven-chart list is gone; charts live in their branch.
- **Atlas.** `/atlas/` retired to a redirect; the season table moved to `/appendix/corpus/`.
- **Map rebuilt.** Density raster at world zoom, real GPX lines from zoom 6, full DT-017 lines
  above zoom 10, monochrome CyclOSM relief by default, routes in a single ink with the linked route in blue, season filter and
  deep links. `DT-021` density grid (63,064 cells), `docs/analysis/map-layers.md`.
- **Kit brands.** `DT-022` brand profiles from the Kit Index tables (298 brands: 297 with a
  country, 40 with a founding year, 24 with an owner group) and three charts — CH-012 origins,
  CH-013 age, CH-014 ownership.
- **Giro and Vuelta winners.** `DT-024` / `SRC-015`: 188 editions parsed from Wikipedia, 1909–2025,
  with as-ran distance and winning time; `CH-015` compares all three grand tours and unblocks A5.
- **Pre-2010.** `DT-020` / `SRC-014`: 4,868 top-ten placings from 513 editions, 1900–2009,
  including every women's edition article that exists (22 editions). Published at
  `/appendix/pre-2010/`; coverage in `docs/analysis/pre2010-coverage.md`.

## Later ideas — outside the plan

0. **Space and edges.** A full audit of margins, alignment and clear space is written down in
   `docs/design/spacing.md`: a nine-step scale in `:root`, one gutter, one column, one vertical
   rhythm, and the chart frame on the same 188 px line as the page title. The home page now carries
   a full-bleed hero photograph. One deferred item: `rider.jpg` duplicates `hero.jpg`.
0b. **Key numbers, question first.** Every chart page now shows a **Key numbers** block and no
   longer ends with a question bank (rev 47). The questions moved where they belong: to the plan of
   what to build next, `docs/plans/key-numbers-questions.md` — 8 questions per branch, each with the
   number that answers it and a status (`CH-xxx`, *held*, *needs*). Every held row is now built:
   **S7–S9** (CH-049–051), **R4/R6/R7** (CH-052–054), **K4** (CH-057), **E7/E8** (CH-055–056),
   **C7** (CH-076), **N6** (CH-077), **N8** (CH-078), **M7** (CH-079), **M8** (CH-080),
   **C4/C8** (CH-081), **C5** (CH-082), **C6** (CH-083), **R8** (CH-084) and **K8** (CH-085).
   Three rows are closed as exclusions with the fetch evidence: **K3** (4/24 exact matches),
   **P8** (Overpass HTTP 502) and **N7** (no class-wide distance table). The table has no open row.
1. **Raw-data mirror (`GR-014`).** The 457 MB and 727 MB deposits still live only in the
   worktree. Mirror them outside it before anything else; this is the cause of `NC-004`.
2. **Sportives and gran fondo.** Done to rev 41: `/sportives/` and `/gran-fondo/` are built from
   the 13-event layer (`DT-030`) as index pages — field sizes, sources, licence terms and the 2%
   route test. Deferred: the 24–35 event layer, and written permission for any route file.
3. **EuroVelo.** ODbL GPX (17 routes, developed sections), kept as its own share-alike artefact,
   plus network km vs development status. Unblocks I1/I2.
4. **Race route reuse.** Done to rev 39: `DT-023` scores 3,945 consecutive edition pairs on a
   1.1 km grid, and `CH-036` splits one-day from stage races. Deferred: a race-page map of all
   editions, and a corridor table for the most-reused roads.
5. **Kit enrichment.** Done to rev 42: `DT-045` (`SRC-031`, CC0) adds 17 founding years from an
   exact-name Wikidata match; CH-013 is redrawn as a two-source histogram, 57 of 298 dated, 241
   still undated. 337 candidates were reviewed and 2 rejected by hand. Deferred: the 241 brands
   need company registers or brand histories, and each name variant needs its own decision.
6. **Weather.** Done to rev 43: `DT-046` (`SRC-032`, CC BY 4.0) joins 1,655 one-day editions to the
   Open-Meteo archive at the route centroid on the result date, and `CH-038` draws the 377 editions of
   67 races against their own race median. The finding is a measured null: the windiest fifth of days
   sits 0.4% below the race median, the calm fifth level with it, against an ordinary spread of 1.85%
   and a wind correlation of −0.145. Deferred: hourly weather along the route and a route bearing,
   so a headwind component replaces a daily maximum.
7. **Safety, culture, machine, economy.** Done to rev 40: STATS19 casualties by age (`CH-034`), by
   other vehicle (`CH-035`) and by posted speed limit (`CH-037`), pageviews (`CH-031`), Bike Book
   geometry and prices (`CH-026`, `CH-027`, `CH-030`), Eurostat manufacturing (`CH-033`). Deferred
   from this line: NBB XBRL.

   Ngrams are done to rev 45: `DT-048` holds seven cycling words across 1900–2019 (Google Books,
   CC BY 3.0) from a term list frozen before the fetch in `docs/analysis/ngram-terms.md`, and `CH-040`
   draws them. Bike passes bicycle in 2003; cyclist passes bicyclist in 1978. Deferred: phrases and
   other languages.

   The junction cut is done to rev 44: `DT-047` places all 14,999 pedal-cycle casualties of 2023 in
   the ten DfT junction types (`junction_detail_historic`, not `junction_detail`), and `CH-039` draws
   the counts beside the killed-or-seriously-injured share. T-junctions take 36.5% of the casualties
   at 23.5% serious; slip roads take 0.7% at 34.7%. Deferred: an exposure table, and reading age,
   vehicle and posted limit inside each junction type.

## Host

- **GitHub Pages.** `.github/workflows/pages.yml` builds `dist/`, runs the gate before and after the
  build, uploads the artifact and deploys it. A push to `handbook/main` publishes; a manual run does
  the same. The step-by-step record is `docs/deploy.md`.
- **Base path.** A project site is served from the repository name, so the build carries
  `/samurairide`. `astro.config.mjs` sets `base`; `scripts/pages-base.mjs` adds the prefix to the
  hard-coded links in the built HTML, and the map page reads it from `import.meta.env.BASE_URL` at
  run time.
- **First live publish.** Run
  [`49027250021`](https://github.com/samuraijon/samurairide/actions/runs/49027250021) on `3b596db`
  published the site; the home page and four spot-checked pages answered 200 with the base path in
  their links.
- **Custom domain.** `samurairide.com` is not connected. Connecting it needs a DNS change and turns
  the base path off; the owner has not given that yes.

## Advertising (later)

- **Plumbing is in place.** `src/lib/ads.ts` reads `PUBLIC_ADSENSE_CLIENT`; when it holds a valid
  `ca-pub-…` id, `src/layouts/Base.astro` adds the AdSense verification meta tag and the loader
  script, and `/ads.txt` publishes `google.com, pub-…, DIRECT, f08c47fec0942fa0`. Without the id,
  no script is loaded, no space is reserved and `ads.txt` holds a comment. Both states were built
  and checked.
- **Still needed from the owner:** the publisher id, a contact email and the date for the privacy
  policy (`docs/legal/privacy-policy-draft.md`), and a decision between Auto ads and manual ad
  units with slot ids.
- **Before approval, in the AdSense account:** the site must be live on `samurairide.com`, the site
  must be added and verified (the meta tag does this), and a consent message must be turned on for
  EEA, UK and Swiss visitors. Google's consent message lives in the AdSense interface, not the code.
- **Placement rule:** no ad inside a chart figure, between a chart and its caption, or beside a
  source line. Ads sit between sections, clearly marked, so a reader can tell the evidence from the
  advertising.

## Backups

- `scripts/backup.sh` tags the current commit `backup-YYYYMMDD-HHMM` and writes a full git bundle to
  `backups/` (gitignored, about 55 MB). The newest 10 bundles are kept. Run it after every pass, and
  keep committing each change, so a bad edit or a delete can be undone without a remote.

## Known limits

- Pre-2010 is a **top-ten** dataset, not a full field; women's 22 editions are a record, not a series.
- The map draws 8,090 of 8,092 routes; two have no trace. 122 slugs collide and get a `-2` suffix.
- Density km per cell is an allocation (split evenly across touched cells), not a measurement.
- The Kit Index has no repository; the data is the extracted tables already in `data/derived/`.
- Map region files total 14 MB, fetched per 5-degree chunk; the page itself stays small.
