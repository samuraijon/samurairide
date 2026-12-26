## rev 109 — 2026-12-26

**Record-consistency sweep and one "absurd but true" card per branch.**

`STATUS.md` and the plan now agree with the 90-chart record: the stale pre-CH-090 counts (89
charts, 28 executed + 14 dispositions, 79 thumbnails, 9,955 pages) are replaced by 90 charts,
29 executed + 13 written dispositions, 81 statistics + 9 no-preview thumbnails and 9,956 pages.
PLAN-V4.md is rev 65 (CR-062): §8.1 points at `data/register.csv`, §12 records the branch cards,
§14 Phase 6 and §19 carry their current state, §23 marks every catalogue row as charted or a
written disposition, §27 drops the stale "Routes" row and pre-2017 gaps, and §31 records the
re-check.

Each of the eight branch pages now carries an "Absurd but true" card drawn from a published chart:
frame material (CH-045), kit-deal survival (CH-004), breathing rate (CH-088), Tour speed (CH-001),
steepest kilometre (CH-011), the other vehicle (CH-035), word history (CH-040) and Tour prize
money (CH-062). `src/lib/branches.ts` reads every card figure from `analysis/<slug>/results.json`
or `data/derived/ngram-cycling.json`; no card number is typed by hand.

The CH-027 tyre-width page also carried a headline and lede that its own data contradicts ("the road
bike now ships on the tyre that used to be the gravel tyre"; "the gap closed"): road went from
23 mm to 28 mm and gravel from 34 mm to 44 mm, so the gap widened from 11 mm to 16 mm. The h1,
lede and study conclusion now state those figures, computed from `data/derived/bike-tyres.csv`.

Checks: `npm run build` makes 9,956 pages; `node scripts/qms-check.mjs` passes with 0 warnings;
`python3 scripts/project_figures.py --check` matches; `/charts/tt-pacing/` was measured in the
rendered preview and both legend dot-to-label gaps are uniform (30.4 and 30.7 viewBox units; 39.3
and 39.7 px at a 1280 px viewport) with no overlapping or clipped label; `handbook/main`
carries the commit and the live site serves the rev 109 changelog and the CH-090 chart.

## rev 108 — 2026-12-26

**Site preview repaired and the CH-090 chart labels fixed.**

The preview now serves the production build (`npm run build`, then `astro preview`), because the
build step is what adds the `/samurairide` base path to the hard-coded links in the pages. A new
optional `PREVIEW_ALLOWED_HOSTS` setting in `astro.config.mjs` (one hostname or a comma-separated
list, supplied per process and never committed) lets the preview proxy reach the server without
changing the default host check for other runs.

On `/charts/tt-pacing/` the two legend items now sit inside the plot edge, with the text
right-aligned; the `recorded CP (100%)` label moved below its line at the left of the plot, clear of
the material-margin label; and the Bland–Altman mean label moved below the mean line, clear of the
zero line. The home page, `/charts/` and `/charts/tt-pacing/` were checked in a browser against the
production build: the pages and their assets answered 200, the console had no errors, and the chart
showed no clipped or overlapping labels.

Checks: `node scripts/qms-check.mjs` passes with 0 warnings; `python3 scripts/project_figures.py
--check` matches; the build makes 9,956 pages.

## rev 107 — 2026-12-20

**H3 20 km time-trial pacing preregistered and charted: `PR-003`, `DT-121`, `CH-090`.**

H3 carried a written disposition because the source has no controlled time-trial field. A re-check
found that the held `activities` table's free-text `sport` field often holds the activity title and
names time trials (TT, ITT, CLM, Zeitfahren). PR-003 was registered in `docs/analysis/PREREG.md`
at `3bdda55` before any per-second outcome was read, and the hash recorded at `38d5c2b`; it fixes
the title and session-modifier terms, the 18.0–22.0 km band, the `cp_setting` requirement, the 95%
power-coverage floor, the half-split rule, the athlete-cluster bootstrap (10,000 resamples, seed
20261220) and the falsifier. `scripts/goldencheetah_tt_pacing.py` selected 19 candidates from 8
athletes out of 2,612,687 held activities, streamed only the 8 of 92 timeseries shards holding
those athletes (size and SHA-256 checked against `DT-095`, deleted after reading; no raw shard held),
and dropped one candidate for power coverage below 95%. `DT-121`
(`data/derived/goldencheetah-tt-pacing.csv`, 18 rows from 7 athletes, sha256
`d17948b8645860cd819764d9e6d1abccca518611fbde995492abdfaeddbdba1b`) is registered.

The registered above-threshold claim failed: median first-half power is 54.35% of recorded CP
(95% athlete-cluster bootstrap CI 53.40% to 107.90%) and only 27.78% of rides start above CP (95%
CI 8.57% to 85.71%). Median first-minus-second-half power is +2.35 W (95% CI -22.20 to +19.10 W);
Bland–Altman mean difference -9.67 W (SD 30.12 W; 95% limits -68.71 to +49.37 W). With 18 rides
from 7 athletes the result is descriptive only and the title proxy mixes race efforts with easier
rides on a time-trial bike; no post-hoc filter was added. The chart says so in its title.

`CH-090` is `/charts/tt-pacing/` with `DT-121` / `SRC-027` and `PR-003`, a two-panel chart
(threshold scatter and Bland–Altman), a values list, the small-sample note and the failed-falsifier
statement. `/charts/` card, Riders branch (10 charts), study entry, page, limitations and small-n
note, catalogue (H3 moved from Disposition to Executed: 29 executed, 0 executable, 13 dispositions),
PLAN rev 64, CR-061, STATUS, restoration board, release/LIM-018 records and generated
variables/descriptives/figures are updated. Counts: 90 charts = 30 study + 60 outside; thumbnails
90 = 81 statistics + 9 no-preview; 151 tables, 1,401 variables; 9,956 pages. Checks:
`python3 scripts/emit_results.py`, `python3 scripts/project_figures.py --check`,
`node scripts/qms-check.mjs` and `npm run build` pass.

## rev 106 — 2026-12-20

**H2 durability preregistered and charted: `PR-002`, `DT-120`, `CH-089`.**

H2 was registered as PR-002 in `docs/analysis/PREREG.md` at `73688ad` before any outcome aggregate
was read, and the hash was recorded by `d315769`; the entry fixes the question, outcome metric,
DT-119 inclusion thresholds (work >= 3,000 kJ, both buckets >= 600 s, power coverage >= 95%),
athlete-cluster bootstrap and falsifier. `scripts/goldencheetah_durability.py` then filtered
`DT-119` to 27,585 complete rides from 2,476 athletes, wrote `DT-120`
(`data/derived/goldencheetah-durability.csv`, sha256
`c4b0f0bf7aa85a5b7bddb957806719adf8438d770d41a93237ce5f43feb6680d`) and registered it. Median
within-ride `power_change_pct` is -12.4% (95% athlete-cluster bootstrap CI -13.1% to -11.7% over
10,000 resamples, seed 20261220); 76.31% of rides declined and 55.92% fell by at least 10%, so the
primary material-fade threshold is cleared. The secondary work association was registered as a
negative rank correlation and failed: Spearman rho is +0.1588 (95% CI +0.1388 to +0.1790) with
non-monotone tertile medians -16.9%, -10.1% and -11.1%; the chart reports the failure.

`CH-089` is `/charts/durability/` with `DT-120` / `SRC-027`, a histogram, work-tertile panel and
`project_figures.py` branch/figure counts (89 charts; Rider 9). The catalogue is 42 studies = 28
executed + 0 executable + 14 written dispositions; 89 charts = 29 study + 60 outside; thumbnails 89
= 80 statistics + 9 no-preview. PLAN rev 63, CR-060, STATUS, restoration board, release/limitation
records, PREREG, Riders branch, study page, `/charts/` card, variables (150 tables, 1,380 variables),
descriptives and manifest docs are updated. No raw GoldenCheetah shard was held, re-downloaded or
committed; LIM-016 remains the accepted limit for the raw table.

Changelog checks: `goldencheetah_durability.py` exits 0; DT-120 27,585 rows and sha256 match meta;
`project_figures.py --check` passes with 89 charts; `qms-check` PASS 0 warnings; build passes
(9,955 pages).

## rev 105 — 2026-12-20

**GoldenCheetah timeseries storage decision: one repository, no multi-repo split; all 92 shards streamed one at a time into `DT-119`.**

More GitHub repositories do not add storage for the 46.95 GB GoldenCheetah timeseries table. Git blocks files over 100 MiB, GitHub Free Git LFS has 10 GiB of account-wide storage (not per repository) and the workspace has only 20 GB free. `docs/data/goldencheetah-timeseries-plan.md` records that decision and the work plan. `scripts/goldencheetah_timeseries.py` downloads one shard at a time into gitignored `tmp/`, verifies its size and SHA-256 against `DT-095`, streams it row group by row group, deletes the raw shard and keeps a compact summary. All 92 shards passed verification: 13,295,542,039 samples across 2,512,109 activities. `DT-119` (`data/derived/goldencheetah-activity-work.csv`, 31,729 rows, 4.0 MB, sha256 `2406ce7bb06ec4e8ef282089171750cc6f84bb0fc5c32e0d9b8158a9f36ac8e0`) holds every activity with integrated work >= 3,000 kJ: early (<1,000 kJ) and late (>=3,000 kJ) time-weighted mean power, `power_change_pct`, duration and distance. 27,585 rides have early and late windows of at least 600 s, power coverage >= 95% and a change value; 2,600 athletes contribute. `DT-119` is registered; PLAN rev 62, CR-059, STATUS, variables/descriptives and the plan doc record the pass. H2 durability is now testable from a committed table but is not charted; H3 20 km TT pacing still lacks a TT label in the source, and LIM-016 stays the accepted limit for the raw table (not held).

Changelog checks: `goldencheetah_timeseries.py --merge-only` exits 0; DT-119 31,729 rows and sha256 match meta; 92 shards verified against DT-095 and deleted; variables/descriptives regenerated (149 tables, 1,367 variables); figures/branch-table check passes; qms-check PASS 0 warnings; build passes (9,954 pages).

## rev 104 — 2026-12-20

**PLAN §25 UCI name join completed (`DT-117`, `DT-118`); structured Wikipedia roster/winner extraction recorded out of release-1 scope.**

`scripts/uci_join.py` now performs the name-level join that PLAN §25 recorded as unfinished. `DT-117` (`data/derived/uci-race-corpus-matches.csv`, 11,983 rows) matches UCI race units to the UGent corpus base names: API 2024–2026 823/2,234 matched (771 canonical, 9 part exact, 43 token Jaccard ≥ 0.80; 1,411 unmatched) and 2010–2020 deposit 3,399/9,749 matched (3,167 canonical, 62 part exact, 170 token; 9 ambiguous, 6,341 unmatched; 1,092 same-season matches of 4,548 eligible 2017–2020 race-years). `DT-118` (`data/derived/uci-team-registry-matches.csv`, 1,995 rows) matches distinct UCI team strings to `team-registry.csv`: API 45/524 strings and 293,373/875,942 non-empty rows matched (31 exact-normalised, 12 exact-core, 2 gender-resolved), 4 mixed-gender strings / 62,071 rows `ambiguous_gender`, 475 strings unmatched; deposit road 2010–2020 10/1,471 strings and 86,856/2,140,141 rows matched (8 exact, 2 core), 1,461 strings unmatched. Leading years, ordinals, `(ME)`/`(WE)` codes and stage suffixes are stripped for races; gender and junior/U23 flags must agree; team names use exact-normalised/core matching with gender and development flags and no fuzzy guesses; ambiguous and unmatched rows stay blank. The registry has 72 Kit Index entries without a season or gender attribute and some non-team entries, so team matches are name-level, not season-resolved entity resolution. PLAN §25 and `docs/data/wiki-kit-crawl.md` now record the explicit scope decision that structured Wikipedia team-season rosters and Wikipedia-derived winners/race results are out of release-1 scope; `DT-116` roster/results links remain discovery signals, and corpus, UCI results and tour-winner tables remain authoritative. `DT-117` and `DT-118` are registered with meta hashes/rows verified; PLAN rev 61, CR-058 (55 CR), STATUS, WORKLOG, docs, site copy (`src/lib/branches.ts`, `src/pages/about-the-data.astro`) and generated variable/descriptive/figure records refreshed.

Changelog checks: `uci_join.py` exits 0; `DT-117` 11,983 rows and `DT-118` 1,995 rows match meta hashes; variables/descriptives regenerated; figures/branch-table check passes; `qms-check` PASS 0 warnings; build passes (9,954 pages); privacy scan finds no private path or image hash in committed files or `dist/`; manifest/store audit passes (2,841 rows, 1,936 files, 0 missing, 0 orphan).

## rev 103 — 2026-12-20

**Private Wikipedia kit corpus extended to 12 language editions, photographs and a team-page inventory; `DT-116` added and `SRC-057` registered.**

`scripts/wiki_kit_crawl.py --seasons --teams --fresh` now crawls English team-season `kitimage` pages plus team categories on Dutch, French, German, Italian, Spanish, Portuguese, Norwegian, Swedish, Russian, Basque and Catalan Wikipedia. It reads localized kit-image and photo fields (`kitimage`, `kit_image`, `tenue`, `ИзображениеФормы`, `trikot`, `imagen`, `imagem`, `immagine`, `foto`, `bild`, `bilde`, `afbeelding`, `image`, `изображение`) and leads with the MediaWiki `pageimage` when no field image exists. The run fetched 5,517 articles (0 article errors), filtered 304 non-team pages, retained 5,213 pages and logged 3,207 image candidates: 3,203 stored, 4 failed and 0 skipped (0 unresolved errors). The 3,203 stored candidates collapse to 2,841 manifest rows for 1,936 distinct files (103,872,248 bytes; 2,468 JPEG, 353 PNG, 18 GIF; 28–864 px), all in the gitignored private store. Photographs are now the majority of measurements: 2,722 `photograph` rows, 381 `flat_jersey_drawing`, 34 `colour_swatch`, 66 `other` and 803 `kit_params`. Licences of stored image rows: 2,662 free, 265 fair-use analysis-only and 276 unread-licence private-analysis-only; no image is committed, served or added to the LIM-010 mirror. Public outputs are `DT-113` (4,006 rows), `DT-114` (15,429 palette rows for 1,941 images), `DT-115` (3,207 decisions), and the new `DT-116` (`wiki-team-pages.csv`, 5,213 pages, 3,948 distinct local page/team names, 3,192 roster sections with 49,307 unique links and 4,012 palmarès/results sections with 50,808 unique links). `DT-116` and `SRC-057` are registered; `SRC-055`, `SRC-056`, `DS-032`, `DT-113`, `DT-114` and `DT-115` are refreshed. The team-page links are heuristic discovery signals, not verified rosters or winners; image kinds are automated text/fallback classifications with no visual review. Docs `docs/data/wiki-kit-crawl.md` record scope, rules, failures, licence separation, privacy and reproduce steps; no private path, image hash or image bytes are in public tables. PLAN rev 60, CR-057 (54 CR), STATUS, WORKLOG and this changelog record the pass.

Changelog checks: manifest/store audit passes (2,841 rows, 1,936 files, 0 missing, 0 orphan, SHA-1/size matches); public table privacy scan finds no private path or hash; `wiki_kit_records.py` verifies meta hashes and privacy; figures/branch-table check passes; `qms-check` PASS 0 warnings; build passes (9,954 pages).

## rev 102 — 2026-12-20

**Public Commons kit archive: full continuation pool consumed; 6,966 images, 55,666 palette rows, 6,966 kept decisions, 0 skipped, 0 refused.**

The collector now follows every Commons API continuation token instead of fixed 0/200/400 offsets. A real-source `--collect-only` run paged eight search queries and three categories: `cycling jersey` returned 4,902 hits over 10 pages (4,302 beyond the old 600-hit cap), `cycling kit` 1,194 over 3 pages, `cycling jersey team` 1,417 over 3 pages and `bike jersey` 992 over 2 pages. After deduplication the full collected pool is 6,966 unique candidates, 5,277 more than the previous 1,689-title pool, with 6,366 unseen. `scripts/kit_fast_crawl.py --all --from-cache` gated, downloaded, measured and logged all 6,366 unseen candidates. The gate accepts free licences (CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free Art Licence and `No restrictions`) and refuses fair use, non-free and unknown licences before download; 32 GFDL/OGL/Free Art Licence files were accepted, none non-free. Thirty-one downloads that failed during the thumbnail host's 429 throttling were retried with `--retry-skipped` and kept. When a manifest changed, the collect and repair path itself ran `scripts/kit_manifest_records.py` and `scripts/project_figures.py`, refreshing meta, register hashes, branch counts, docs, STATUS, PLAN GR-002/GR-012 and PLAN figures without a manual records step. The repair output now prints `repair: N rows re-rendered at permitted standard sizes` with each changed row. R27 checks branch-page, docs, STATUS and PLAN counts plus GR-012's decision breakdown. Scheduled workflow run 50551069866 committed 120 images (600 → 720) during the pass; all 120 titles are in the full pool and final archive. Final raw audit: 6,966 raw files (0 missing, 0 orphan; 1,311,384,374 bytes), 55,666 palette rows, all SHA-1 path stems, dimensions, palette coverage and logged paths consistent; 0 unseen titles remain in the 6,966-title pool. PLAN rev 59, GR-002/GR-012, CR-056 (53 CR), STATUS, WORKLOG and the kit archive notes record the pass.

Changelog checks: build passes (9,954 pages); gate PASS 0 warnings; figures/branch-table check passes; 6,966 raw files present with 0 missing and 0 orphan; 6,966 images / 6,966 kept decisions / 55,666 palettes consistent; 0 skipped, 0 refused, 0 unseen.

## rev 101 — 2026-12-19

**Public Commons kit archive audited and repaired: 156 missing raw files restored, 167 skipped and 10 refused candidates recovered, 120 unseen candidates added; archive grows from 303 to 600 images.**

The owner-requested audit found 156 of 303 raw files absent from the gitignored store, 167 distinct skipped candidates (100 metadata-lookup misses and 67 failed downloads), 10 free `No restrictions` files refused by the licence gate, 17 duplicate decision-log rows (497 rows / 480 distinct candidates), and a collector that sliced the first `limit * 4` candidates before filtering known titles, so later runs could not reach unseen candidates. `scripts/kit_fast_crawl.py --repair-missing` restored all 156 files: 146 byte-identical restores and 10 re-rendered under Wikimedia's permitted standard thumbnail steps (7 small originals and 3 API renders whose bytes changed), with manifest, palette and log paths updated. Retrying all 167 skipped candidates kept all 167; adding `No restrictions` / `No known copyright restrictions` to the free-licence gate and retrying the 10 refusals kept all 10; the fixed collector selected 120 unseen candidates, all kept. The log is now one row per candidate (600 kept, 0 skipped, 0 refused); `DT-005` has 600 images and 4,793 palette rows; every raw path exists, every file's SHA-1 stem matches, and palette coverage is complete. PLAN rev 58, GR-002/GR-012, CR-055 (52 CR), STATUS, WORKLOG and the kit archive notes record the pass; `src/lib/branches.ts` now carries the same counts, is refreshed by `scripts/kit_manifest_records.py`, and is checked by R27. The collected candidate pool has 1,689 titles, with 1,089 unseen candidates left for later scheduled runs.

Changelog checks: build passes (9,954 pages); gate PASS 0 warnings; figures/branch-table check passes; 600 raw files present with 0 missing and 0 orphan; 600 images / 600 kept decisions / 4,793 palettes consistent; no private paths or fair-use images in the public archive.

## rev 100 — 2026-12-19

**Private kit image corpus completed: team-article `kit_image` photos added, `image_kind` classified, failures and skips logged.**

`scripts/wiki_kit_crawl.py --seasons --teams --fresh` crawled **1,121 articles**: 296 English team-season `kitimage` pages, 162 English team-article `kit_image` pages and 663 Dutch team articles from the `Wielerploeg` tree. It stored **256 page-image rows / 251 distinct files** (95 team-season + 161 English team-article; 229 fair-use analysis-only + 27 free: CC BY-SA 17, CC BY 3, public domain 3, GFDL 2, CC0 2) in the gitignored private store with the manifest, and published only measurements. All **258 candidates** have decisions in `DT-115` (`data/derived/wiki-kit-crawl-log.csv`): 256 stored, 1 failed (Team Flexpoint's missing `File:Jersey ctw FLX.jpg`, HTTP 404 on nlwiki and Commons), and 1 skipped (Xerez DFC Fútbol Sala's commented-out kit_image); the crawl meta records `unresolved_errors: 0`, since every candidate has a reasoned decision. `DT-113` has **324 rows** (95 team-season image + 161 team-article image + 68 kit-parameter rows; 208 teams) and every row carries `image_kind`: `flat_jersey_drawing` 194, `colour_swatch` 3, `other` 59, `photograph` 0, `kit_params` 68; the evidence rule is documented in `docs/data/wiki-kit-crawl.md`. `DT-114` has **2,008 palette rows** (251 distinct files × 8 colours, deduplicated by file), and palette rows repeat `image_kind`. Public tables no longer carry image sha1 values; image hashes and local paths stay only in the private manifest. `SRC-056` and `DT-115` are added; `scripts/wiki_kit_records.py` refreshes `SRC-055`, `SRC-056`, `DS-032`, `DT-113`, `DT-114` and `DT-115` and verifies meta hashes, row counts, manifest SHA-1 matches and privacy checks. PLAN rev 57 and §26 update the corpus and privacy wording; CR-054 records the pass (51 CR). Private path references were removed from public docs, register, metas, plan, changelog, worklog and change requests.

Changelog checks: build passes (9,954 pages); gate PASS 0 warnings; figures/branch-table check passes; crawl exits 0 with 0 article errors, 0 silent candidates and one recorded missing-file failure in `DT-115`; all 256 manifest SHA-1 values match stored files; variables and descriptives checks pass; final privacy scan finds no private path, image stem or image hash in committed files or `dist/` (the `.gitignore` rule remains).

## rev 99 — 2026-12-19

**Wikipedia team-season kit images saved privately and measured; only measurements published.**

`scripts/wiki_kit_crawl.py --seasons` searched English Wikipedia for `insource:"kitimage"`, found **296 team-season articles**, and downloaded the images on the **94** pages with a non-empty `kitimage` file (the other **202** had the parameter blank). All 94 images — **92 fair-use analysis-only** and **2 free** (one CC BY, one public domain Commons swatch) — are saved in the gitignored private store with a private manifest, 2,666,691 bytes in total (63 JPEG, 31 PNG, 113–361 px). The crawler resolves file redirects and Commons fallback for licences, measures each private copy into 8 ranked colours with area share, saturation and lightness, and never writes image bytes to git, `data/raw/`, `dist/` or the site. `data/derived/wiki-kit-images.csv` (`DT-113`) holds 120 measurement-only rows: 94 season-image rows (48 teams; 2007 and 2013–2022) plus the 26 existing Dutch kit-parameter rows; `stored` marks `fair-use-analysis-only` (92), `free` (2) or blank. `data/derived/wiki-kit-palettes.csv` (`DT-114`) holds 752 palette rows (94 × 8). The 2021 Deceuninck–Quick-Step image is present as `File:2021 Deceuninck–Quick-Step jersey.jpg` (250 × 250, 25,045 bytes, fair-use analysis-only; `#004090` 0.299, `#002030` 0.250). `SRC-055`, `DS-032`, `DT-113` and `DT-114` register the source, private retrieval and derived tables; `scripts/wiki_kit_records.py` refreshes those register counts and hashes after a crawl, and the public register does not expose private paths. PLAN §26 and rev 56 record the private-analysis exception while the Commons public archive keeps its free-only gate. `docs/data/wiki-kit-crawl.md` (rewritten), `kit-colours.md`, `jersey-colour-sources.md`, `kit-archive.md`, variable audit and descriptives are updated; CR-053 records the pass (50 CR).

Changelog checks: build passes (9,954 pages); gate PASS 0 warnings; figures/branch-table check passes; 296 articles, 94 images (92 fair-use, 2 free), 0 crawl errors; 120 rows in `DT-113` and 752 palette rows in `DT-114` match their meta hashes; private images are gitignored, untracked and absent from the build output.

## rev 98 — 2026-12-19

**LIM-010 raw-data mirror prepared: archives, manifest, rclone/S3 script and template ready; only bucket credentials remain.**

The held raw set in `data/raw/` (7.6 GB on disk, 83,624 files, 7,933,383,619 content bytes) is packed into four compressed archives in `backups/mirror/` (gitignored): `raw-goldencheetah-activities.tar.zst`, `raw-goldencheetah-raw-json.tar.zst`, `raw-bikebook.tar.zst` and `raw-other.tar.zst`. The archives total 6,262,364,205 bytes (6.26 GB), inside the 10 GB Backblaze B2 free tier. `data/derived/raw-mirror-manifest.json` records every archive size, SHA-256, file count and tree hash; `scripts/build_raw_mirror.py` extract-verified all 83,624 files against `data/raw/` with tree SHA-256 `9898dc6e991bb39d1c56be6181b2e34206768b2cef6bf1ffe133834b01e44f92`. `scripts/mirror_raw.py` checks, dry-runs, local-tests and uploads through rclone S3 env vars; when rclone is absent it bootstraps pinned rclone v1.76.1 into `.cache/tools/rclone` with SHA-256 verification, derives the Backblaze B2 region from the endpoint, preflights bucket access, and verifies names, sizes and checksums after upload. `scripts/raw_mirror_common.py` owns manifest validation, `.gitignore` excludes local `.env`/`*.env` files, and `mirror.env.example` defaults to Backblaze B2 with placeholders only. `docs/mirror.md` documents restore and owner steps. `LIM-010`, PLAN §31/§22, `STATUS.md`, closure docs and R30 now record that only the owner's private non-GitHub bucket and project secrets (`MIRROR_ENDPOINT`, `MIRROR_BUCKET`, `MIRROR_KEY_ID`, `MIRROR_SECRET`) remain; the mirror is not uploaded yet. CR-052 records the pass (49 CR); PLAN rev 55.

Changelog checks: build passes (9,954 pages); gate PASS 0 warnings; figures/branch-table check passes; archives extract to the original `data/raw/` file set; mirror `--check`, `--dry-run`, rclone local copy/verify and automatic pinned rclone bootstrap local test pass.

## rev 97 — 2026-12-19

**LIM-016 accepted: the GoldenCheetah timeseries table is out of scope for release 1.**

The owner adopted option 1. The 92-file, 46,950,388,626-byte (46.95 GB) GoldenCheetah OpenData
timeseries table is not held because the 46.95 GB download does not fit the 32 GB workspace
(22 GB free on 2026-12-18). Release charts use the GoldenCheetah activities, raw_json and
timeseries_exceptions tables already held (`DS-027`); no release step depends on the remaining
92 files.

LIM-016 is recorded as an accepted stated limitation in `limitations.csv`, PLAN §31 and the
PG-002 note in `releases.csv`. `MR-001` in `management-reviews.csv` and `MR-001.md` records the
owner decision; the full MR-001 agenda remains open under LIM-015. LIM-010 stays the raw-data
mirror limit and now states that it covers held raw data only, excluding the accepted unheld
table. R30 checks the acceptance, LIM-010 consistency, PG-002 note, MR-001 record and closure
docs. The Phase 1 generator, inventory, register notes and site copy give the current reason and
size constraint; stale 27 GB code notes are fixed. CR-051 records the pass (48 CR); PLAN rev 54.

Build 9,954 pages; gate PASS, 0 warnings; figures check passes.

## rev 96 — 2026-12-18

**R30 now reads its closure facts from PLAN §31.**

PLAN rev 53 records the change. R30 no longer keeps a second copy of the release-gate sentence,
limit count, chart/measure totals, workspace/raw figures, placement range, R4/R5 states, PG
statuses or deferred rows: it reads them from PLAN §31 and fails when `limitations.csv`,
`STATUS.md`, `data/register.csv`, `releases.csv`, the restoration board or the fact-bearing docs
disagree. Historical WORKLOG entries now state the rev 50/51 context and mark the LIM-011-only
sign-off, the CR-046 missing row and the old 27 GB workspace note as superseded; CR-048 is
qualified as a rev 51 record. LIM-010, STATUS and the restoration board now state raw data 7.6 GB
in 83,624 files; the board states 32 GB / 22 GB free; CR-050 records the pass (47 CR). No chart or
data values changed.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 95 — 2026-12-18

**Closure records have one owner and one gate: PLAN §31.**

PLAN rev 52 makes §31 the canonical closure register and adds rows for LR-006/I3, LR-008, the
remaining crossover cards, sensitive charts and Phase 7 models, each blocked or deferred with the
exact owner input. R4 stays blocked on the lost 24-event route layer with the owner choice stated
and no scope claim. The release-gate blocker uses one sentence in PLAN opening and §31,
`STATUS.md`, the records index, `releases.csv` and the restoration board: PG-002 is blocked, not
signed; PR-005 requires an audit sample for all 88 release-1 charts, a release manifest and a
signature by a permitted signer who did not author the content; LIM-011 human checks must also
pass. `releases.csv` gains a blocked `PG-002` row and canonical note; `PG-001` stays released.
`STATUS.md` and the restoration board point to §31 instead of duplicating open rows. Stale
placement coverage (now 2010–2026), raw size (7.6 GB in 83,624 files) and workspace notes are
fixed; CR-046 is backfilled in `change-requests.csv` (25 executed, 17 dispositions, 74 charts on
2026-12-11; 46 CR total) and CR-049 records this pass. Every §31 LIM row names its register
owner, limitation and exact input; gate rule R30 compares those row by row with
`limitations.csv`, checks the restoration board R4/R5 rows and `releases.csv`, and checks the
neutral `/imprint/` wording.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 94 — 2026-12-18

**Closure review corrections: PG-002 recorded as a blocker, R4 left to the owner, stale notes fixed.**

PLAN rev 51 adds `LIM-018` and a §31 row: the release record `PG-002` is not signed, no release
manifest exists, and `AUD-010` covers 74 charts while 14 charts (CH-075 to CH-088) were added
later. PR-005 requires an audit sample for all 88 release charts, a manifest (site version, data
version, script versions) and a signature by a permitted role, so formal sign-off is withheld for
LIM-011 human checks **and** LIM-018, not LIM-011 alone. R4 is recorded as blocked on lost data:
the owner must decide to close it out of scope for release 1 or supply licensed per-event route
files; index pages from `DT-030` remain live. Deferred models and sensitive/crossover scope are
listed in §31. The `/imprint/` page no longer says KvK/VAT "do not exist yet"; it says the owner
has not supplied them. Stale 27 GB workspace notes, `GR-007`, `docs/restoration/loss-register.md`
and the records index are corrected; 18 stated limits, 44 CR. No data or chart values changed.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 93 — 2026-12-18

**The plan closes with every remaining row recorded and no executable engineering task left.**

PLAN rev 50 adds §31: every open row (LIM-001–017 and restoration R4) is either closed by a
recorded decision or carries the exact owner or external input it waits for. GitHub Pages and
ads-off are final for this build; the optional `samurairide.com` domain waits for the owner's yes
and DNS change; pre-2010 placements stay out of scope for release 1; imprint address and
registration details, MR-001, the raw-data mirror, the GoldenCheetah timeseries table, the branch
archive, GitHub failure notifications and the four human accessibility/comprehension checks are
stated with their exact inputs. `STATUS.md`, `qms/records/limitations.csv`, `docs/deploy.md` and
`docs/restoration/STATUS.md` are aligned. No code, data or chart changed: 88 charts; 42 studies =
27 executed + 0 executable + 15 dispositions; 17 stated limits.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 92 — 2026-12-18

**H4 summary figures now have one source: `analysis/respiratory-rate/results.json`.**

The `/charts/` card, the appended study entry, the Rider branch notes and the aggregate labels and
counts in `src/pages/charts/respiratory-rate.astro` read the H4 figures from
`analysis/respiratory-rate/results.json`. Hand-typed copies of the phase medians, recovery counts,
sample counts and age/sex counts are removed. The chart page still reads `DT-112` for the 12
session lines and points.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 91 — 2026-12-18

**H4 provenance corrected: age and sex are in the archive, and derived values use unrounded medians.**

`DT-112` now carries `age_years` (18–60) and the source's binary `sex_code` (10 coded 0, 2 coded
1) from each session's `Dem.txt`; the chart, study text and analysis doc no longer say age and sex
are unpublished. `Sex` stays a source code because the archive gives no label mapping, and no
subgroup is compared. Phase medians are stored to 2 decimal places, and `rise_bpm` and
`exercise_ratio` are computed from unrounded medians before rounding: the median rise is 18.27
(18.275 before display) and the median ratio 2.29; the exercise range is 28.9–45.55. The `/charts/`
card prints 16.25, 34.05 and 18.65. Stale OpenData wording and the physiology source line in
PLAN §23 are fixed, and the derived table hash, register row and generated outputs are refreshed.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 90 — 2026-12-18

**The last executable study is charted: breathing rate across a cycling session.**

H4 is built as CH-088 (`/charts/respiratory-rate/`) from Sport DB 2.0 (`SRC-052`, `DS-029`),
ingested through `scripts/sportdb_respiratory.py` to `DT-112` (12 cycling sessions, one per
participant; 51,932 analysed 1 Hz samples from 56,254 raw). Median breathing rate was 16.25
breaths/min at rest, 34.05 during exercise and 18.65 in recovery. All 12 rose in exercise (median
rise 18.25, median ratio 2.29); 10 of 12 stayed above their resting median in recovery and one
(S5) stayed above exercise. The table is descriptive: a small sample, stopwatch phase bounds
trimmed by 60 s at each end, 4 impossible values dropped, no imputation, no age or sex.

The catalogue is 42 studies = 27 executed + 0 executable + 15 written dispositions. The site has
88 charts (28 study charts + 60 outside), 88 thumbnail cards (79 statistics + 9 no-preview states)
and 88 results records. PLAN rev 47, the Riders branch, study page, thumbnail manifest, generated
audit and figure outputs, and records are updated.

Build 9,954 pages; gate PASS, 0 warnings.

## rev 89 — 2026-12-18

**Chart thumbnails now show a real statistic or say they have no preview.**

The 87 card statistics move into one manifest, `analysis/chart-thumbs.csv`, and `ChartThumb` reads
it by slug. 78 cards show a verified statistic from their own `results.json`; nine charts with no
honest numeric summary (brand origin, age and ownership; kit colours and atlas; sponsor counts and
churn; winners' span; route shape families) render an explicit no-preview state with a reason.
`team-budgets` now previews staff cost per FTE instead of turnover, and `cycle-speed` previews
killed or seriously injured casualties instead of the speed-limit axis. Each statistic carries a
reader label in the manifest. Gate rule 29 validates the manifest against the registry, results
files and built `/charts/` HTML, and fails if `/charts/` passes inline columns or the manifest
uses a structural table measure.

Build 9,953 pages; gate PASS, 0 warnings.

## rev 88 — 2026-12-18

**The review findings are closed; the catalogue now counts what is actually held.**

H4 respiratory rate moves from Disposition to Executable from data already held: Sport DB 2.0
(`SRC-052`, `DS-029`) is held under CC BY 4.0 and awaits ingest. The catalogue is 42 studies =
26 executed + 1 executable + 15 written dispositions. Its summary block is generated and checked
by gate rule 18, and `/charts/` reads the chart and study counts from the files at build time.

`ChartThumb` now requires an explicit column for every card and fails the build if the column is
missing or has no numeric range. All 87 cards pass a verified column: CH-086 uses `non_finish_pct`
and CH-087 uses `median_km`. The two new chart pages share `src/lib/csv.ts` and carry no dead
imports. Stale held-data text and hand-typed chart counts are removed from the catalogue prose,
`/charts/`, `PREREG.md`, the audit checklist and `/method/`. A follow-up pass corrected the
H2/H3 held-data text (`raw_json` is one original JSON per athlete; the per-second samples are in
the missing `timeseries` table), derived the branch and home-page counts from the register,
mapped legacy card thumbnails to the chart's own measure, formatted thumbnail labels, and removed
the last typed study total from the generated catalogue prose.

Build 9,953 pages; gate PASS, 0 warnings.

## rev 87 — 2026-12-18

**The site is finished: the chart it named as unbuilt is built.**

B4 DNF hazard is now `CH-086` at `/charts/dnf-hazard/`, built from the official UCI Competition
API (seasons 2024–2026, `DT-110`): 4,941 individual road-race result lists, 521,122 starters and
76,340 non-finishers. One-day races lost 33.9% of starters against 4.6% in stages. The 2010–2020
deposit still has no DNF flag, so the chart covers three seasons and says so; the disposition row
is gone, moving the catalogue to 26 executed and 16 written dispositions.

The cyclingdata stage table acquired on 2026-12-18 is charted as `CH-087` at
`/charts/grand-tour-stage-length/` (`DT-111`): 5,417 grand-tour road stages from 1903 to 2024,
median 311.0 km in the 1900s and 178.0 km in the 2020s, with most of the fall in the 1930s.

Stale copy is fixed: `/about-the-data/` "What is missing", the branch gaps, the `/charts/`
unbuilt cards and the catalogue's H2–H4 disposition text now match the held tables (including the
GoldenCheetah partial deposit and Sport DB 2.0), and the catalogue counts in `chart_register.py`,
`reconcile_catalogue.py` and gate rule 18 are read from the rows instead of typed by hand. A
follow-up pass fixed the two new card thumbnails, two SVG label overlaps and old 85-chart counts in
`PREREG.md` and the audit checklist.
85 → 87 charts; 42 studies = 26 executed + 16 dispositions; 87 = 27 study charts + 60 outside;
build 9,953 pages; gate PASS, 0 warnings.

## rev 86 — 2026-12-12

**De-identification now has a management system and an audit.**

The plan, the brief and the QMS now state the basis: ISO 9001 for process, ISO/IEC 20889 for
de-identification technique, ISO/IEC 29100 for privacy principles, and a proportionate subset of
ISO/IEC 27001 controls. The new `qms/ims/` set holds the policy, the statement of applicability, the
data inventory, the privacy risk assessment and the audit checklist.

AUD-012 found four gaps: no IMS, no site statement, no gate check and a thin privacy risk register.
All four are closed. Gate rule 28 now checks the IMS set and the site statement. The privacy, method
and about pages state the alignment and the residual risk. Aligned, not certified.

Build 9,940 pages; gate PASS, 0 warnings.

## rev 85 — 2026-12-12

**Every record of GR-012 now agrees.**

The plan gap row, STATUS, the gap register, the kit archive page, the source table,
the branch copy and the run log all cite dispatch run
https://github.com/samuraijon/samurairide/actions/runs/48906905556 and commit
`834c8d1242382d59b75de509babf7bc8a8a95b62`. Stale text that said the archive held
6 images, that Commons rate-limited the crawl, or that the crawl was still blocked
is gone. The only open rows left are owner-only and human-only items.

Build 9,940 pages; gate PASS, 0 warnings.

## rev 84 — 2026-12-12

**The kit crawl now lands its own result.**

A dispatch run from `handbook/main` finished with every step green:
https://github.com/samuraijon/samurairide/actions/runs/48906905556. It committed
`834c8d1242382d59b75de509babf7bc8a8a95b62` to `crawl/kit-images-48906905556` with
65 new images, 513 new palette rows and 120 new crawl decisions. The branch was
fast-forwarded into the handbook, so the archive is now 212 images, 1,689 palette
rows and 356 decisions.

The workflow commits only when the three CSVs really changed, and the branch name
carries the run id, so repeat runs cannot collide. Gate R27 now accepts up to eight
palette rows per image: one monochrome image honestly has one row, and it is not
padded. Build 9,940 pages; gate PASS, 0 warnings.

## rev 83 — 2026-12-11

**The standing backlog is closed with artefacts and gate rules.**

The kit image archive holds **147** images and **1,176** palette rows, up from 6, and
`data/derived/kit-crawl-log.csv` records a decision and a reason for all 236 candidates.
`scripts/kit_fast_crawl.py` fetches 900 px renders with four workers, and
`.github/workflows/kit-crawl.yml` runs it monthly, on dispatch and when the crawler changes.
Gate rule R27 fails if the archive falls under 100, a palette is missing, a held image has no
decision row, or the workflow disappears.

The 390 px chart figure now re-lays-out as its key-number list at 12 px with no sideways scroll.
Two chart pages were measured at 390 px (`verification/reflow-390.txt`), and gate rule R26 checks
the component, the stylesheet and every built chart page.

`AUD-011` ran axe-core over 106 template witnesses covering all 9,940 pages: 0 DOM violations.
Colour contrast, touch targets, keyboard use, screen-reader reading and comprehension need a person;
the audit names each one. The refresh workflow now also runs on a push that changes it, so the
first run is evidence rather than an intention; run records are in `verification/github-runs.txt`.

Build 9,940 pages; gate PASS, 0 warnings.

## rev 82 — 2026-12-11

**The Phase 1 gaps are closed with data, not notes.**

STATS19 2019 and 2020 are now ingested. The per-year path still returns 404 for them, so
`scripts/ingest_stats19_complete.py` streamed the three complete 1979-latest files once, hashed every
byte, and kept only 2019–2020: 208,735 collision, 383,756 vehicle and 268,742 casualty rows from
4.3 GB read. `DT-094` carries the per-year counts, the extract hash and the whole-response hash:
2019 casualty 153,158 / collision 117,536 / vehicle 216,381; 2020 115,584 / 91,199 / 167,375.

GoldenCheetah, Eco-Counter and GBFS each have a real retrieval. `DT-095` records the 185-file Hub
manifest (52.2 GB) with every LFS sha256, and holds the README and the 725,712-byte athletes table;
the shards are not downloaded because 52.2 GB does not fit the 27 GB workspace, and the row says so.
`DT-096` ingests the official MobiData BW annual Eco-Counter files for 2019–2024: 624 counter-years
and 306,736,084 all-direction counts, Dl-de/by-2-0. `DT-097` is one dated GBFS snapshot of Citi Bike,
Vélib' Métropole and Bicing: 4,594 stations, with the retrieval time as a column, never read as a
time series.

Wiring: the register is 48 sources / 25 retrievals / 97 derived tables; the variable audit covers 128
tables and 1,136 variables (125 keys, 181 outcomes, 830 descriptive); the descriptives cover 128
tables and 260,976 rows. Build 9,940 pages; gate PASS, 0 warnings.

## rev 81 — 2026-12-11

**Phase 4 adds the pre-registration protocol, with the Soup as its precedent.**

`docs/analysis/PREREG.md` freezes the fields a test needs before it runs: question, unit, data and
hash, n rule, outcome, predictors, banned predictors, model, within/between statement, uncertainty,
falsifier and decision rule. The commit hash records the order.

The one run that already followed that order is the Soup: its dictionary was committed at `1a450f3`
before the screen, which used BH FDR at 0.05 and 10,000 shuffles, and published the nulls beside the
hits. The charts and studies that predate the protocol are not relabelled: they keep their method,
n and limits and are recorded as retrospective. A new analysis, including one on LeTourDataSet,
registers before it reads the data.

## rev 80 — 2026-12-11

**Phase 3 adds a descriptive inventory and an About the data page built from it.**

`scripts/descriptives.py` reads the variable audit and writes one row per derived table:
rows, variables, year range, empty-cell share and declared join keys. The result is 124 tables and
260,149 rows; 53 tables hold fewer than 20 rows and 66 declare no join key, which is the honest
picture of a corpus built table by table.

`/about-the-data/` renders that file and the source register at build time, with the unit of a row,
the difference between a blank and a zero, the join rules, the banned predictors and the four named
gaps. No count on the page is typed by hand. The footer links to it beside Data and Method.

Build 9,940 pages; gate PASS, 0 warnings.

## rev 79 — 2026-12-11

**Phase 1 is in: the held data is inventoried, Le Tour is validated, and Wikidata has a measured coverage funnel. Phase 2 adds the variable audit.**

`scripts/ingest_tier0.py` records 19 dataset rows: 16 present and 3 missing. The held rows are
counted, hashed and shaped, not merely named: Korf has 4,466,832 rows, the Janssens deposit has
769,311 rider results, 8,094 course rows and 8,093 GPX members, Bike Book has 80,413 JSON files, and
STATS19 now covers 2021–2023 for casualty, collision and vehicle. GoldenCheetah's full deposit,
Eco-Counter and GBFS are missing rows with a written reason, and 2019–2020 STATS19 returns 404 at
the per-year path.

`scripts/letour_ingest.py` ingests four MIT CSVs and validates them against `DT-001`: 118 editions
(113 men, 5 women), six ingest checks, and 198 cross-check rows of which 179 agree. The 19 differences
are recorded, not overwritten: 2025 and 2026 are as-ran on DT-001 and edition-distance in the
independent compile. The 1999–2005 editions have no rank-1 row, the same gap DT-001 carries.

`scripts/wikidata_cycling.py` extracts 41,480 race items and 304 team items and measures the funnel:
508 of 1,659 corpus race names match exactly (30.6%) and 1,064 by tokens (64.1%). The team result is
a finding: 0 of 72 registry teams match exactly and 6 by tokens, because Wikidata's direct cycling-team
class is mostly historical clubs while the registry holds current WorldTeams.

`scripts/variables_audit.py` reads every committed derived table (except itself and the inventory):
123 tables, 1,093 variables, 62 outcome columns with a banned predictor list. `docs/data/variable-audit.md`
is generated by the same recipe, and `docs/data/phase1-ingest.md` is generated from the Phase 1 tables.

Build 9,939 pages; gate PASS, 0 warnings. The register now holds 45 sources and 157 rows.

## rev 78 — 2026-12-11

**Phase 5 layout work is done: one chart layout, thumbnails, and race pages with a story.**

Every chart page now ends the same way. The caption keeps the source, method and hash; the caveat sits
in a labelled **Limits** block, and a **Related charts** block links three neighbouring register rows.
`profile-taxonomy` was already in that order; the other 73 pages now match it, built with two shared
components rather than per-page markup.

`/charts/` cards carry a thumbnail drawn from each chart's own `results.json`: the range of the charted
value with its median marked. Two charts record no numeric column, and their thumbnail says so instead
of drawing a shape.

Race pages gained "What this record covers" and "Limits", counted from the same deposit rows; 1,740 race
pages now run 312–465 words. Edition pages gained "Where this edition sits" and "Limits"; 8,094 pages run
398–482 words. `/races/all/` explains how the A–Z list is built.

The internal audit now measures all of it: limits and related blocks per chart page, thumbnails on the
index, and minimum words for race and edition pages. AUD-010: 0 findings.

## rev 77 — 2026-12-11

**A changelog page now sits with the trust pages.**

`/changelog/` reads `CHANGELOG.md` at build time and lists the twenty newest releases with their date
and the file's own summary, so the page cannot drift from the file. The footer links to it, the
corrections page points to it, and the internal audit now counts it as the tenth trust page.

Build 9,939 pages; gate PASS, 0 warnings.

## rev 76 — 2026-12-11

**Correction: the 1,089-word figure in AUD-006 counted the whole page, not the story.**

`scripts/audit_site.py` used to count all page text: the chart caption and method, the key numbers, the
appended branch study and site chrome. That is why it read 1,089 words. Measured as the story layer —
paragraphs and limits, without the caption apparatus, the beginner and nerd boxes, the study or chrome —
the same build at `51f1128` gives a median of 371 words, range 190–644, with seven pages outside the
guide.

The brief evidence in the repo points at the story: "Visual first, light on text" (brief extract); "story
first, layered depth" and "a 400-word story" (§8.1, as quoted in AUD-005 and rev 74); and no gate rule
counts page words. So the measure was corrected, the finding was re-scoped, and the seven pages were
fixed for real: four lost a limits paragraph that repeated the caption, three gained the explanation
their lede states. `qms/records/audits/AUD-008.md` holds the comparison and both measurements.

CA-109 stays closed, now on a measure that matches the brief: 74 of 74 pages inside 300–600, median 371.

## rev 75 — 2026-12-11

**CA-109 is closed: every chart page now sits inside the brief's 300–600-word story guide.**

The audit now measures chart prose as the story layer: paragraph text and sentence-length list items,
without the chart frame, the beginner and nerd boxes, the appended branch study, site chrome or data
tables. On that measure the 74 pages run from 306 to 582 words, median 371.

Five pages carried padding and lost it: `kit-colours`, `price-index`, `price-gap` and `race-weather`
dropped a closing paragraph that repeated limits already stated in the caption, and `kit-colours` lost a
duplicated sentence in its lede. Two pages were too short and gained substance: `cycling-harm` and
`eurovelo-status` now explain the denominator and the weighting that their ledes state, and `kit-deals`
points to its at-risk table.

No table, hash, chart, rule number, slug or page count changed. AUD-007 records the measurement with no
findings; `AUD-006-MIN-1` and CA-109 are closed in the registers.

## rev 74 — 2026-12-11

**AUD-006, the internal re-audit, is done and logged; the gate now runs in CI.**

`scripts/audit_site.py` measures the built site instead of assuming it: pages, chart pages, gate
result, broken internal links, images without alt text, trust pages, table hashes, page size and chart
prose length. It writes `qms/records/audits/AUD-006.md`. The audit found no majors and no minors beyond
one: the median chart page still runs 1,089 words against the brief's 300–600-word story guide. That is
logged as AUD-006-MIN-1 with CA-109.

`.github/workflows/quality.yml` runs on every push to `handbook/main`: install, recompute records,
gate, build, gate. A failure opens or updates one issue labelled `qms-fatal` with the run link and the
commit. Nothing is deployed and no secret is used. `qms/audit-checklist.md` sets out the repeatable
steps and the thresholds.

## rev 73 — 2026-12-11

**MAJ-4 closed: the profile-taxonomy page follows the question template and weighs 105 KB, not 1.2 MB.**

The page now runs in the §8.1 order: a question as the title, the answer in one line with the computed
count, the chart above the fold, a 400-word story, a "New to this?" box, a collapsible nerd box, the
data and code paths, four specific limits and three related charts. The old page drew 8,092 SVG circles;
the new one bins them into a density grid, so every route still counts while the HTML falls from
1,246,248 to 105,331 bytes (91.5% smaller). The figures stay in the record: the title answer, the kicker
and the axis labels read `F.headline`, and rule 24 still checks the page against `analysis/profile-taxonomy/results.json`.

The wiring script also got a guard. An earlier run replaced stray small numbers in prose with unrelated
statistics, for example "Components 1 and 2" became a life-expectancy maximum. Small numbers are now
wired only when they are the headline or a unit count, or when they are written as a figure (thousands
or currency). All 74 pages were restored from the pre-wiring commit and rewired, so the prose reads
correctly again.

## rev 72 — 2026-12-11

**Rule 25 proved across all 74 charts, not one.**

`scripts/tamper_r25.py` injects each chart's own headline into its `<h1>` as a plain literal, for all
74 pages at once, and runs the gate once. The result is 74 R25 errors naming 74 charts, and the gate
returns to exit 0 after `git checkout -- src/pages/charts`. The rule now catches the headline whatever
its size, so a small-sample count such as 12 cannot pass; ISO dates and identifiers such as EV12 are
skipped, and small non-headline numbers are not treated as figures.

## rev 71 — 2026-12-11

**Chart pages now print their figures from results.json, not from typed numbers.**

`scripts/wire_pages.py` rewrote 50 chart pages: every numeric token in page text or the meta
description that matched a computed figure is now `{F.<name>.formatted}`, and each page imports its
own `analysis/<slug>/results.json`. The generator gained a `figures` block with stable names (`n`,
`headline`, `<column>_<sum|min|max|median>`, `coverage_<key>`). A money column summed from the table
now wins over a recorded coverage total, so a change to a data value flows to the headline.

New rule 25 reads the page source, takes the text a reader sees (not frontmatter, style, script, SVG,
attributes or `{...}` expressions), and fails when a figure is typed by hand: a value that results.json
computes must be printed through `F`; any other thousands-separated or currency figure must be listed in
`data/charts-prose.csv` with a reason. 63 printed figures are checked; 51 legitimate literal figures
(chart scales, quoted regulation lines, examples) are allowed with a note.

Two seeded faults proved it. Changing one `eur` value in `data/derived/tour-prizes.csv` and re-running
the generator and build moved results.json and the printed h1 to €2,305,251 with no `.astro` edit. A
typed €9,999,999 in the same page's prose failed the gate as `R25 CH-062: prints €9,999,999`, then passed
when reverted.

## rev 70 — 2026-12-11

**Every chart now shows a figure recomputed from its own table, with a provenance hash.**

`scripts/emit_results.py` reads each chart's derived table and its recipe record. It hashes the table,
recomputes the sample, computes sum, minimum, maximum and median for every numeric column, and writes
`analysis/<slug>/results.json`. 60 of the 74 samples are rebuilt from the table itself (a weight column,
the row count, or a coverage count the recipe computed); the other 14 are published aggregates and say
so in a written note, with `n_recomputed: false`. No sample was changed and no data was padded.

`ChartFrame` reads those records at build time and prints one line under every chart: the headline, the
table hash and the row count. A page cannot choose that figure. `qms-check` rule 24 now fails when the
built page does not show the recorded headline, hash or small-sample note, when the table no longer
hashes to the recorded value, or when the record and `data/charts.csv` disagree. A seeded change to one
headline was used to prove the rule fails, then reverted.

23 charts have n < 100. Each one carries a written note that says whether it is a complete census or a
disclosed small sample, and the page prints it. The brief's two honest routes are the only ones used.

`make fetch` is the missing raw-data path: `scripts/fetch_raw.py` reads the recipe records, writes
`data/manifests/raw-inputs.json` (59 inputs, with hashes and sizes), verifies files that are present,
downloads those with a URL and lists the rest with the exact path a reader must restore. A clean clone
runs `make results && make build && make check` and reproduces every figure.

## rev 69 — 2026-12-11

**AUD-005 is logged and Phase 0 of its corrective action plan is done.**

Seven trust pages exist: imprint, disclaimer, privacy, terms, corrections, accessibility and
advertising. `/method/` is rewritten to the Methods spec: collection, processing, what the gate
enforces, uncertainty, within versus between, licences, keyed-hash privacy, corrections and limits.
The footer links all seven. Rule 23 fails the gate if ads are on while any page is missing; ads are
off, so it is armed but quiet.

The gate grew from 18 rules to 24. Rule 19 resolves all 96 internal links. Rule 20 makes
`editorial_data` mandatory (all 74 charts now carry it). Rule 21 scans page prose for US spellings and
allows "power meter" as the British cycling term. Rule 22 measures page size and word budgets. Rule 24
requires `analysis/<slug>/results.json` for every chart and fails when a record disagrees with
`data/charts.csv` or with the page's declared chart, dataset, source, licence or n.

Two defects the audit found are fixed, not described: the two broken links now point at
`/charts/tour-prizes/` and `/charts/cycle-speed/`, and 26 screenshots plus four scratch renders left
the repository root (`/*.png` is ignored).

One audit measurement was wrong and is corrected in the record: `/charts/profile-taxonomy/` is not
69,159 words. It is 1.2 MB of HTML that draws 8,092 SVG points, with about 1,000 words of prose. The
page-weight problem is real; the word count was a tag-stripping artefact. AUD-005's closure note keeps
the corrected measurement.

## rev 68 — 2026-12-11

**The catalogue now reconciles its two units at the source, not in a summary.**

The file counts studies (42) and charts (74). Quoting "25 executed" beside "74 charts" read as a
contradiction. A new reconciliation section states the arithmetic and is generated from the files:
74 charts = 26 charts that serve the 25 charted studies + 48 charts outside the 42-study catalogue;
42 studies = 25 charted + 17 dispositions; 74 charts = 74 executed + 0 written-only + 0 excluded. It
also maps each charted study to its chart, and lists the 48 outside charts by id. `qms-check` rule 18
recomputes every figure and fails on any difference; a deliberate wrong number was used to prove it
fails.

Three data defects were fixed rather than described. `SRC-033` was used twice in the register, once
for the Google Books Ngram corpus and once for World Bank population; the World Bank row is now
`SRC-043`. Fifteen chart licence strings paraphrased their register row; they now use the recorded
text. Two chart methods (`CH-002`, `CH-003`) were labels rather than methods and now say what was
computed. Rule 17 also requires every chart source to exist in the register, a positive n, and a
method of real length.

## rev 67 — 2026-12-11

**The public repo now hands a plain clone the finished handbook, and the catalogue accounts for all
74 charts.**

`handbook/main` is the default branch, so `git clone https://github.com/samuraijon/samurairide.git`
with no flags lands on the 74-chart handbook at `6d56f58`. The other build keeps its own branch,
`main`, which is unchanged and still reachable.

`docs/analysis/catalogue-status.md` gains a chart register: one row for each of the 74 published
charts, with state, source, licence, n and method. The table is generated from `data/charts.csv` by
`scripts/chart_register.py`, and `qms-check` rule 17 compares the two, so the arithmetic cannot drift:
74 = 74 executed + 0 written-only + 0 excluded, and 42 = 25 charted studies + 17 dispositions. No
chart and no study is pending or blocked.

A clean clone could not run the gate: `qms-check` rule 10 read the 107 MB GPX deposit zip, which is
not committed. `project_figures.py` now records the deposit member counts in
`data/derived/gpx-deposit.json` and reads that file when the zip is absent, so `node
scripts/qms-check.mjs` passes in a fresh clone with no raw data.

## rev 66 — 2026-12-11

**The catalogue closes. Every one of the 42 studies is now a chart or a written refusal.**

Five rows that the catalogue called blocked are built, each by the route the previous pass had not
tried. B3 read the career table backwards instead of forward: same 51,861 riders and the same
durations, only the event flag changed, and the reverse curve sits 1.9 points above the forward one
at year one with the median at two years both ways (`CH-070`). C2 and C3 needed the full census that
did not exist: all 8,092 GPX routes resampled at 40 points, 0 skipped, then discrete FPCA and k-means
on three components for five shape families (`CH-072`), and 621 races embedded by mean shape with an
odd/even stability of 0.324, published as a partial failure (`CH-073`). D1 ran only after its
dictionary was committed (`1a450f3`): 55 of 73 pairs pass BH at q = 0.05 and every passing pair
survives 10,000 shuffles (`CH-071`).

E4 was not blocked by data at all. The NBB's API answers 403, but the public consultation page
renders and exports each deposit as CSV; four filed years of Captains of Cycling were read rubric by
rubric, with a recipe that stops if 1021 + 1022 does not equal 1023 (`CH-074`). Staff costs fell
10.8% while FTE rose 11.3%, so cost per head fell 19.9%. E5, E6, E7 remain unbuildable and now say so
with their sources named.

The Soup exposed a defect rather than hiding it: `finishers` equals `starters` on all 6,378 corpus
rows, so finish rate is constant and ten of its correlations are zero by construction. The
dictionary was not edited after the run; the page reports the zero and the reason.

The other 17 rows carry a disposition with what the row would have measured, the sources and years
searched with URLs, and why each failed. `qms-check` rule 15 now refuses a `Blocked` section, counts
the disposition rows into the total of 42, and fails any disposition without a source URL or still
described as blocked.

Charts 69 → 74. Catalogue: 25 executed, 0 executable, 17 dispositions, 0 blocked.

The UCI rainbow rule under the header and above the footer is now one band that runs across the
whole page: the five jersey colours in order, each taking a fifth of the width. It is not tiled or
repeated, and it is not a set of thin stripes along the edge. Both bands set `background-repeat:
no-repeat` and a size of `100%` of the element, so no viewport width can tile, clip or stretch them
into a second copy. Checked at 320, 360, 768, 1568 and 1920 px; the old vertical rainbow variable is
gone, so there is one rainbow definition on the site.

# Changelog

All published changes. Corrections are listed as corrections, not as improvements.

## rev 65 — 2026-12-11

**The monuments get a cleaning rule, and study A6 ships.** The catalogue said `DT-020` was
contaminated, with team names in the rider column and missing ranks. Checked: all 4,868 rows carry
a numeric rank and a rider. The missing thing was a rule, so `DT-079` writes one and stops if it
stops holding: the five men's monuments only, race-years with at least five ranked places (478 of
491), ranks 1–10, blank nationalities excluded from the shares rather than guessed.

`CH-069` draws nationality by decade for 4,043 placings. Belgium holds 44.2% of the record and
Italy 21.9%. Belgium peaked at 80.4% in the 1930s and fell to 14.0% in the 2000s; Italy peaked at
34.8% in the 1990s. The number of nations in a decade rises from 5 to 28, and the page says that
part of the rise is a wider field and part is a better record.

The page states the top-ten ceiling and the uneven blanks: 12.2% of kept placings carry no
nationality, and the 1900s lose 30% of theirs.

Catalogue: 17 executed, 0 executable, 25 blocked.

## rev 64 — 2026-12-11

**The blocked E3 row is charted, because its missing input was already held.** The catalogue said
study E3 (prize €/km) needed race distances and that the distances sat in DT-001 and DT-024. It
was right. `DT-078` joins each of the seven official funds in DT-072 to the route length of the
same race and edition, and stops if an edition has no distance. No route is estimated and no
year is interpolated.

`CH-068` draws the result. In 2025 the Tour paid €698 per kilometre of route, the Giro €475 and
the Vuelta €352; the Tour is 1.98 times the Vuelta. The Vuelta route is the shortest of the three
and still pays least per kilometre, so the gap is in the fund, not in the route. The Giro's two
points sit on almost the same distance (3,445.5 and 3,443.3 km), so its rise from €400 to €475 per
km is a fund change.

The table prints the distance basis on every row. The 2025 Tour distance is as run; the other six
are the published route totals. The limits are named on the page: route length is not effort,
the money is cash before tax and team share, and the Giro has no 2019, 2021 or 2024 regulation.

Catalogue: 16 executed, 0 executable, 26 blocked.

## rev 63 — 2026-12-11

**The Giro Women 2024, from the organiser's CDN.** RCS serves the 2024 *I Quadri
della Corsa* on `d3g42de5vbfx19.cloudfront.net`, the same roadbook host and
folder as the 2021 and 2024 men's Garibaldi. The downloaded copy is byte-identical
to the file held here, so `SRC-041`/`DS-018` now cite it.

`DT-077` rereads article 28: fourteen lines, a printed total of €250,000, and the
same fourteen amounts as the 2025 table in DT-075, to the euro. The recipe stops
if any line differs, so "unchanged" is a checked fact. `CH-066` cites the new
table and says so on the page.

What the search did not find: the men's Giro regulations for 2019, 2021 and 2024.
The roadbook CDN has the Garibaldi for 2021 and 2024, and a Garibaldi prints the
route, not the prize article; the 2021 Garibaldi is also a scan with no text
layer. The Giro share therefore stays at 2025 only, and the branch says why.

## rev 62 — 2026-12-11

**A second year for the women's share.** ASO hosts the 2024 Tour, Tour Femmes,
Vuelta and Vuelta Femenina regulations. `DT-076` checks each printed total, then
sets the women's fund against the men's for 2024 and 2025:

- Tour Femmes: 10.73% (246,860 of 2,301,200) to 11.25% (259,430 of 2,305,250)
- Vuelta Femenina: 12.27% (137,380 of 1,119,760) to 11.74% (131,020 of 1,115,775)

Both shares moved by half a point while the funds moved in opposite directions,
because the Tour added a stage and the Vuelta lost one. `CH-067` draws the two
lines; `CH-066` stays the 2025 snapshot across all three races.

The Giro Women 2024 is still not cited: the only copy found sits on a CDN whose
ownership is unconfirmed. The branch note and study say so.

## rev 61 — 2026-12-11

**The Giro Women joins the chart, from the organiser's own roadbook.** RCS Sport hosts
the 2025 *I Quadri della Corsa* on giroditaliawomen.it. Article 30 prints fourteen
prize lines and a summary total of €250,000; `DT-075` reads them in order and stops on
any mismatch.

`DT-074`/`CH-066` now compares all three women's grand tours with the men's of the same
year:

- Tour: 259,430 against 2,305,250, 11.3%
- Giro: 250,000 against 1,636,460, 15.3%
- Vuelta: 131,020 against 1,115,775, 11.7%

Per racing day: 28,826 against 109,774 (Tour), 31,250 against 77,927 (Giro) and 18,717
against 53,132 (Vuelta). The Giro is the closest at 40.1%. Its inside shape differs from
the ASO races: 40% to the final general classification and 32% to the eight stage
arrivals, with four classification finals at 10,000 each.

The chart's "missing race" caveat is removed, and the branch note, study and TODO are
updated. No press figure was needed.

## rev 60 — 2026-12-11

**La Vuelta Femenina joins the women's side.** ASO hosts the 2025 Vuelta Femenina
regulations at `storage-aso.lequipe.fr/ASO/cycling_lvf/reglamento-2025.pdf`. The prize
table prints a final total of 131,020; the recipe rebuilds it from seven stage columns
and nine classification columns and stops on a mismatch.

`DT-074`/`CH-066` sets both ASO women's funds against the men's of the same year:

- Tour: 259,430 against 2,305,250, 11.3%
- Vuelta: 131,020 against 1,115,775, 11.7%

The two shares sit within half a point of each other. Per racing day the women earn
28,826 against 109,774 (Tour) and 18,717 against 53,132 (Vuelta). The Giro Women
remains open: no official prize PDF was found, so no figure is stated.

## rev 59 — 2026-12-11

**The Giro gets a second point, from its 2014 regulation.** The 2014 RCS regulation is hosted by
Gazzetta, the organiser's publisher, so it counts as the organiser's own copy. It prints
867,510 regular prizes, 432,900 in a riders' special pot and 77,800 in a teams' pot, for
1,378,210 in total.

`DT-072`/`CH-064` now runs 2014–2025: the Giro rose 18.7% (1,378,210 to 1,636,460), the Tour
0.6% and the Vuelta fell 0.4%. The Giro's 2019 and 2021 editions are still absent, and the
chart says so instead of drawing a yearly trend.

## rev 58 — 2026-12-11

**The women's Tour, from its own regulation.** `DT-073`/`CH-065` reads section 8 of the 2025
Tour de France Femmes regulation: seven prize lines, €259,430, plus a 1.82% union tax of
€4,722, for a total of €264,152.

The general classification takes €118,300 (45.6%) and stage placings €90,000 (34.7%), the
same shape as the men's race. The size does not match: the fund is 11.3% of the men's
€2,305,250, the winner takes €50,000 against €500,000, and the race runs nine days against 21,
so a day pays about €28,800 against €109,774.

`scripts/femmes_prizes.py` checks the lines against the printed summary and the summary plus
tax against the printed total. A mismatch stops the recipe.

## rev 57 — 2026-12-11

**The prize series, 2019 to 2025.** Six official regulations are now held and parsed:
Tour 2019, 2021 and 2025; Vuelta 2019 and 2025; Giro 2025. `DT-072`/`CH-064` draws the
funds on one scale. The Tour rose 0.6% in six years (2,291,700 to 2,305,250), the Vuelta
fell 0.4% (1,120,000 to 1,115,775), and the Giro has one point at 1,636,460.

The Giro 2019 and 2021 regulations were not found on an official RCS host, so those years
are absent, not estimated. The chart draws the Giro as a single dot and says so.

`scripts/prize_series.py` checks every document against its printed total: eight lines for
the Tour, thirteen for the Vuelta, regular plus special for the Giro. A mismatch stops the
recipe.

## rev 56 — 2026-12-11

**The Giro and Vuelta prize lines added, each special pot kept apart.** `DT-071`/`CH-063`
puts the three 2025 funds on one scale: Tour €2,305,250 (core 2,281,250 + 24,000 special),
Giro €1,636,460 (867,510 regular + 768,950 special) and Vuelta €1,115,775 with no special
layer. The Giro is 71.0% of the Tour, the Vuelta 48.4%.

The split is the point. On its regular table alone the Giro would read as €867,510, 38% of
the Tour; with its special pot it is 71%. The winner tells the same story: €500,000 at the
Tour, €265,668 at the Giro (115,668 + 150,000), €150,000 at the Vuelta. A stage win is worth
€11,000 to €11,010 in all three.

`scripts/grand_tour_prizes.py` reads each document's own summary and stops if a split does
not match its printed total. The three PDFs stay in the gitignored raw folder and are
cited, never republished.

## rev 55 — 2026-12-11

**The prize PDFs downloaded, and the first prize chart.** ASO and RCS publish the
regulations before each race. The 2025 Tour (30 pages), Giro (21) and Vuelta (21) are
now in `data/raw/regulations/`, hashed in `DS-011` and kept out of the repository because
the organisers hold the copyright.

`DT-070`/`CH-062` reads the Tour's general summary: eight prize lines, and a recipe that
refuses to write the table unless the lines sum to the printed total. The 2025 pot is
€2,305,250. The final general classification takes 49.4% (€1,138,800), stage placings
26.1% (€601,650) and the team classification 7.8% (€178,800). The winner takes €500,000,
a fifth of the pot. ASO adds €272,481 in conversion and union tax, so the regulation's
total cost is €2,577,731.

The Giro and Vuelta figures are held but not charted: the Giro splits regular prizes
(€867,510) from a special pot, and the Vuelta has no special pot, so a three-race total
would compare three different things.

## rev 54 — 2026-12-11

**A search for the same data elsewhere, and one list that worked.** Wikipedia, Wikidata,
Zenodo, Figshare and GitHub were checked against the blocked rows. The record is in
`docs/data/alternative-sources.md`.

The race articles carry no prize money by year, so the prize series still needs the
organiser regulations. Wikidata's team aliases match 53.2% of the UCI `winner_team`
race-years and 18 of the 24 deal teams, so K3 stayed held at that point (it was later closed as an exclusion). The GitHub repositories are
scrapers with no data licence, or MIT code over FirstCycling data: the code is free, the
data is not.

One list did work. Wikipedia's "List of bicycle-sharing systems" holds 898 rows with a
launch year and a closure marker. `DT-069`/`CH-061` counts them, CC BY-SA 4.0, attributed
on the page: 572 systems with a date, 57 countries, 63 starts in 2013, 57 in 2010, 18 in
2024 and 2 in 2025. 109 of the 572 are marked discontinued.

The page states the gap in the source: 326 rows have no launch date, editors delete dead
systems instead of marking them, and one city can hold several rows. So every year is a
floor.

## rev 53 — 2026-12-11

**Two new licensed sources, three more charts.** The blocked questions needed a denominator and a
trade table. Neither was scraped from a closed database: one came from the World Bank, the other
from UN Comtrade's public preview.

`SRC-033`/`DS-008`, World Bank population (CC BY 4.0), and `SRC-034`/`DS-009`, UN Comtrade HS 8712
(official facts, small extract). The Comtrade raw JSON stays in gitignored `data/raw/comtrade/`;
only derived country summaries are published, cited as “UN Comtrade”.

`DT-066`/`CH-058`: ranked road riders per million people in 2019, over 388,773 rows and 108
countries. Luxembourg 143.6, Belgium 71.5, Estonia 66.3, Norway 52.9, Denmark 51.3, Eritrea 47.2
and the Netherlands 43.8. 66 countries have 50 or more riders.

`DT-067`/`CH-059`: the 2023 bicycle trade balance for 37 reporters. China +$2.37 bn, Taiwan
+$1.36 bn, Cambodia +$397 m, Portugal +$314 m (Europe's largest net seller), Italy +$148 m; the
United States −$1.11 bn, Japan −$508 m and the United Kingdom −$253 m.

`DT-068`/`CH-060`: imported bicycle weight per 1,000 people, 2023. Belgium 1,838 kg, Luxembourg
1,834, the Netherlands 1,436 and Germany 428. The page says plainly that these are entry ports, so
the weight that arrives is not the weight that stays.

The source search is recorded in `docs/data/alternative-sources.md`, including what was refused:
Eurostat Comext is bulk-only in practice, OEC's licence is unread, and ProCyclingStats,
FirstCycling and 99spokes stay refused because their terms forbid a crawl.

## rev 52 — 2026-12-11

**Every held question the work list named, built.** Nine charts from data already in hand, and the
`/data` page now reads the register instead of a hand-typed list of six rows.

Safety, a day at a time (`DT-057`–`DT-059`, `CH-049`–`CH-051`): 14,999 pedal-cycle casualties in
2023. 17:00 is the busiest hour with 1,421, and 22:00–05:59 carries 31.8% killed or seriously
injured against 24.9% all day. June is busiest at 57.0 casualties a day, December quietest at 28.9,
and August has the highest KSI share at 29.1%. Rural roads hold 16.6% of casualties, 25.2% of the
seriously injured and 57.5% of the deaths.

Rider records (`DT-060`–`DT-062`, `CH-052`–`CH-054`): 7,534 of 51,861 ranked riders won at least
once, 14.5%, and the season share stayed between 12% and 14% on full seasons. The peloton's median
age stayed at 24–25. The deposit's `age` column turned out to be age at the 2021 extraction, constant
for a rider, so the page corrects it to the season; read raw it would have invented an eleven-year
fall. Winners were seen for 5 seasons (first win at 23 or younger) and 7 (at 24 or older), against 1
for riders who never won, with the window's truncation stated.

Racing and kit (`DT-063`–`DT-065`, `CH-055`–`CH-057`): Italy won 829 road race-years 2010–2020, the
Netherlands 800 and France 614; the top twelve countries hold 53% of the calendar. The corpus holds
8,094 editions 2017–2023, 69.1% of them stage races; the page counts editions and says plainly that
the corpus cannot count race days. Of the 24 clothing suppliers in the 2026 peloton, 8 are Italian
and dress 13 teams.

The `/data` page is now generated from `data/register.csv` at build time: 32 sources, 7 retrievals
and 65 derived tables, with licence, class and last verification. The STATS19 scripts now read
data/raw/stats19 instead of `/tmp`, so the raw files do not vanish with a restart.

## rev 51 — 2026-12-11

**The price of a feature, and the catalogue on disk.** `DT-056` / `CH-048` compares five features
with their base inside the same category and model year, over 220 cells and 23,419 model-years. A
carbon frame sits at 345% of an aluminium one (57 cells), 12-speed at 329% of 11 or fewer (28),
hydraulic disc at 289% of rim (63), an electronic groupset at 284% of mechanical (37) and 700c at
110% of 650b (35). The page calls this a catalogue contrast: the feature travels with a better
spec, so the ratio is a tier, not a part price.

The full Bike Book checkout is now mirrored at `data/raw/bikebook/vehicle_models` (701 MB, 80,413
files, gitignored, registered as `DS-007`). Every `scripts/bikebook_*.py` default now reads the
mirror instead of `/tmp`, so the seven tables can be rebuilt after the temporary copy is gone.

## rev 50 — 2026-12-11

**One model's price, and the e-bike's rise.** Two more charts from the full Bike Book catalogue.

`DT-054` / `CH-046` chains a same-model price index: 761 model groups priced in four or more years,
4,828 group-years, each link using only groups priced in both years. The index is 127.2 in 2025
against 100 in 2010. Almost all of the rise is in two links, +6.38% in 2021 and +9.76% in 2022; the
median group then held its price. 73.7% of groups are dearer at their last price than at their first.

`DT-055` / `CH-047` counts propulsion by year and category over 88,777 model-years: 62,075 pedal
models and 13,896 e-bike models. The all-bike e-bike share rose from 1.2% in 2012 to 17.3% in 2019
and 33.0% in 2025. City leads at 49.2%; road is 10.4%, BMX 2.3% and track zero.

## rev 49 — 2026-12-11

**The whole Bike Book, in four charts.** The full catalogue is now read rather than described: 80,413
files, 62,208 pedal bikes and 244,239 sizes. Four tables and four pages come from one source (Bike
Book, CC BY-SA 4.0) and one field census.

`DT-050` / `CH-042` bins 127,979 sizes with stack and reach at 20 mm across six categories. Road
median 557 / 386 mm, gravel 583 / 388, mountain 615 / 440: mountain is 58 mm taller and 54 mm longer
than road. `DT-051` / `CH-043` prices 32 groupset series over 12,794 priced model-years: Shimano
Tourney $499, 105 $2,425, Dura-Ace $8,999, SRAM Red $10,348. `DT-052` / `CH-044` joins weight to
price for 7,224 model-years, 38.1% of the priced catalogue: road loses 5.1 kg from the cheapest band
to $10,000, mountain loses 0.5 kg. `DT-053` / `CH-045` shows disc brakes passing rim brakes in 2015,
12-speed rising from 0% to 41.8% by 2025, carbon at 31% against aluminium at 36.5%.

The header rule and the footer edge now carry the five UCI rainbow stripes in their official order
and RGB values, replacing the free hue ramp.

Open: the raw 802 MB checkout lives only in `/tmp` and is not mirrored; `rider.jpg` is still a copy
of `hero.jpg`; the e-bike and frameset cuts are excluded from all four tables.

## rev 48 — 2026-12-10

**One spacing scale, and a full-bleed hero.** Margins, paddings and gaps now come from a nine-step
scale (`--s1`…`--s9`) in `:root`, with one gutter (32 px desktop, 20 px at 620 px) and one column
(1120 px). Section padding, page heads, cards, chart frames, the why panel and the next strip all use
it, so the page has one rhythm instead of a dozen hand-set values.

The chart frame keeps its wide drawing, but `--frame-pad` now uses the same gutter and column as the
text, so the heading, caption and key numbers sit on the page title's line — 188 px at 1512 px wide.
The key numbers block also got its missing side padding below 900 px.

The home page opens with a full-bleed photograph behind the title, lede and credit: 78 vh tall, two
shade layers, and the same 10% parallax drift as the branch bands.

Audit finds fixed in this pass: dead `.q-grid` styles removed; `/charts/` no longer says "Release 1
is deliberately small" with 41 charts built. Open: `rider.jpg` is a byte-identical copy of
`hero.jpg`, so the Rider branch shows the wrong photograph. The rule and the full audit table are in
`docs/design/spacing.md`.

## rev 47 — 2026-12-10

**Key numbers in view, questions out of the page.** Every chart page now carries a visible
**Key numbers** block at the foot of the figure, aligned to the page text column: the first eight
numbers stay open, and a long edition list folds behind "All n numbers". The question bank that used
to close each study is gone, from the page, the rail and the data.

The questions were not dropped. They moved to the place where they do work:
`docs/plans/key-numbers-questions.md` asks eight questions per branch and names the number that
would answer each one, with a status of *answered* (chart id), *held* (dataset id) or *needs* (the
named source). The first builds are hour of day, rural/urban and month, all from the STATS19 files
already held.

## rev 46 — 2026-12-10

**What hits a cyclist changes with the junction.** `DT-049` joins the junction rule of `DT-047` to the
other-vehicle rule of `DT-043` on the same collision: 70 cells over all 14,999 pedal-cycle casualties
of 2023. `CH-041` draws the shares as a grid, each row adding to 100%.

A car or taxi is the other vehicle for 87.3% of casualties at mini-roundabouts, 86.6% at
roundabouts and 71.4% away from a junction. The second vehicle is the informative one: van or lorry
is 12.6% at junctions of more than four arms and 7.8% at mini-roundabouts. No motor vehicle is 9.6%
away from a junction and 1.9% at a roundabout.

The page keeps the limit the numbers demand: a car is the commonest vehicle on every road, so a high
car share is not a risk finding, and no exposure denominator is held.

## rev 45 — 2026-12-10

**Bike overtook bicycle in 2003, and cyclist overtook bicyclist in 1978.** `DT-048` (Google Books
Ngram, CC BY 3.0) holds seven cycling words across 1900–2019 as a share of all printed words, and
`CH-040` draws them in two panels. The term list was frozen in `docs/analysis/ngram-terms.md`
before the fetch, as the plan requires: `velocipede`, `bicycle`, `bike`, `cycling`, `cyclist`,
`bicycling`, `bicyclist`, one request, corpus `en-2019`, case-insensitive, smoothing 0.

Bicycle is at its peak in 1900 at 7.72 per million words and ends at 4.90; bike rises from 0.22 to
9.80 and passes it in 2003. Cyclist passes bicyclist in 1978, twenty-five years earlier. Bicycling
peaks in 1994 at 0.83 and ends at 0.34.

The chart states what the corpus cannot say: books only, a changing mix of published subjects, a
40-book floor for a term to register, and two different vertical scales.

## rev 44 — 2026-12-10

**Where the count and the harm disagree.** `DT-047` counts all 14,999 pedal-cycle casualties of
2023 by junction type, using `junction_detail_historic` and not the newer `junction_detail`, which
folds roundabouts, mini-roundabouts and slip roads into code 0 and would move about a fifth of the
junction collisions into the non-junction group. Every casualty is placed; no code is unknown and
none is imputed.

`CH-039` draws the counts with a severity split and the killed-or-seriously-injured share beside
them. T and staggered junctions hold 36.5% of the casualties at a 23.5% serious share. Slip roads
hold 0.7% and a 34.7% serious share on 98 casualties. Away from a junction, 26.4% of casualties
carry a 29.6% serious share. The overall share is 24.9%.

The page is a count, not a risk rate: no traffic count, junction inventory or distance ridden is
held, so a common junction type cannot be called a dangerous one.

## rev 43 — 2026-12-10

**The weather is measured, and it is a small part of the result.** `DT-046` joins 1,655 one-day
editions (2017–2023) to the Open-Meteo archive: temperature, rain and maximum wind at the route
centroid on the day of the result, with one request per edition and every response cached. Of those,
377 editions belong to 67 races with five or more editions, and each is compared with the median
speed of the same race, so the route stays roughly fixed. `CH-038` draws the result.

The finding is a null with a size. The calm fifth of days sits at 0.0% against the race median and
the windiest fifth at −0.4%; wet days sit at −0.2% against 0.0% on dry days. Half of the editions
finish within 1.85% of their race median and one in ten is more than 6.24% away, so the ordinary
year-to-year spread is about twice the weather effect. The wind correlation is −0.145.

The join drops more than it keeps, and the page says so: 5,594 stage races (one result date, many
stage days), 811 races with no date row, 24 with no winner time and 8 rows whose winning average is
outside 20–60 km/h — a source error, rejected rather than clipped. The archive is a reanalysis grid
of 9–25 km for a whole day, not the race hour or the course, so the page does not claim a wind
effect it cannot see.

The scroll faults are fixed in the same pass: the chart figure is 100vw wide and 100vw counts the
scrollbar, which made the page scroll 8 px sideways, and the body repainted three fixed gradients on
every scroll frame. The wash is now one fixed layer and the overhang is clipped.

## rev 42 — 2026-12-10

**Seventeen more brands have a birthday.** `CH-013` dated 40 of the 298 Kit Index brands. A bounded
Wikidata match (`DT-045`, `SRC-031`, CC0) adds 17: Mavic 1889, Wilier 1906, Shimano 1921, ABUS 1924,
Belstaff 1924, De Marchi 1946, Odlo 1946, Fox Racing 1974, Etxeondo 1976, Troy Lee Designs 1981, Zoot
1983, Briko 1985, Giro 1985, Northwave 1991, 2XU 2005, Proviz 2008 and Bell Sports 1923. The chart now
splits each decade by source, so a Wikidata year is never drawn in the same fill as a Kit Index year.

The match is strict on purpose. A brand is accepted only when the item's English label is the exact
name, its description names a business, and its country agrees; 337 candidates were reviewed and 2
were rejected by hand (Alpina resolved to a BMW tuning firm, Siroko to a motorcycle maker). 208 of
the 258 brands searched have no item with that exact name and a date, so those stay undated rather
than estimated. 57 of 298 brands are dated; 241 are not, and the page says so in the caption.

The Wikidata Query Service and the entity API returned HTTP 429 to every request from this host, so
the same statements were read through QLever's public Wikidata index. The query is plain SPARQL and
runs against either endpoint.

## rev 41 — 2026-12-10

**The two missing page families are built.** `/sportives/` publishes the 13-event mass-participation
layer: field size, what each number counts, whether it is official or secondary, and whether the
organiser offers a route file. `/gran-fondo/` takes the six events with a confirmed GPX and states
the position plainly: every file is a free download with no stated redistribution licence, so no
sportive geometry is drawn. Both pages carry the licence table and the 2% length test that would
decide whether a route layer is publishable. They are index pages, not the 24-route layer `NC-004`
destroyed, and both say so. The Racing branch now links them, and the footer gains a Sportives link.

## rev 40 — 2026-12-10

**The speed limit marks the severity.** `CH-037` joins every 2023 pedal-cycle casualty to its
collision and reads the posted limit: 8,922 (59%) were on 30 mph roads and 4,305 (29%) on 20 mph,
but the killed-or-seriously-injured share rises from 20% at 20 mph to 44% at 60 mph. The 60 mph
roads hold 4% of the casualties and 8% of the killed and seriously injured. The page states that a
posted limit is not a measured speed and that no exposure denominator is held. The table is
`DT-044`, built by `scripts/stats19_speed_limit.py`; all 14,999 casualties carry one of the six
limits, so nothing is dropped.

## rev 39 — 2026-12-10

**Does a race reuse its route?** `CH-036` compares consecutive editions of the same race from the
held GPX deposit, 2017–2023: 3,945 pairs across 3,712 races, each course rasterised onto a 1.1 km
grid and scored with the Jaccard index. One-day races share a median 54% of their route with the
previous edition and 37% keep at least 80%; stage races share a median 0% and 75% keep under 20%.
The two distributions barely meet in the middle, so the chart reads as two kinds of race rather
than a trend. The table is `DT-023`, built by `scripts/route_reuse.py`; pairs under 10 cells and
two same-season pairs are dropped, and the page states that the grid measures shared ground, not
the same ride.

## rev 38 — 2026-12-10

**What the cyclist collided with.** `CH-035` joins the DfT STATS19 casualty table for 2023 to the
vehicle table on the collision and vehicle reference, so every one of the 14,999 pedal-cycle
casualties is matched to the vehicles in its own collision. 11,751 (78%) collided with a car or
taxi, 1,431 (10%) with a van or lorry, 325 (2%) with a motorcycle and 235 (2%) with a bus or
coach. The 796 casualties (5%) with no motor vehicle involved were the most serious: 45% were
killed or seriously injured, against 23% for the car group. The page states that the table names
what was there, not who was at fault, and that a high severity share in a small group can come
from under-reported slight injuries. The table is `DT-043`, built by
`scripts/stats19_other_vehicle.py`; 0 casualties were left unmatched.

## rev 37 — 2026-12-10

**A second chart for Safety, and the first look at who is hurt.** `CH-034` reads the DfT STATS19
casualty table for 2023 (132,977 rows, OGL v3) and keeps the 14,999 pedal-cycle casualties. Counts
peak at 25–34 with 3,266 people, but the killed-or-seriously-injured share rises from 18% at 0–15 to
42% at 75 and over. The page states that these are reported casualties with no exposure
denominator, so it shows who is counted, not who is at risk. 460 records with no stated age are
excluded and the table says so.

## rev 36 — 2026-12-10

**The last two empty branches get a chart each.** `CH-032` reads one parquet shard of the
GoldenCheetah OpenData activities table (300,448 rows, CC0) and takes each rider’s best W/kg at five
durations. Across 626 riders, the median is 12.44 W/kg for five seconds, 6.31 for a minute, 4.41 for
five minutes, 3.77 for twenty and 3.26 for an hour, with the 10th–90th percentile band drawn behind
the median. The sample is self-selected and is one shard of 2.61 M activities, and the page says so.
`CH-033` fetches Eurostat’s bicycle-manufacturing table (NACE 30.92, Eurostat free reuse): the EU-27
turned over €10.7 bn in 2023 with 38,029 people in 2,440 enterprises, Germany leads on turnover at
€2.22 bn, and the Netherlands on value per worker at €623k against Romania’s €135k. Every branch now
has at least one chart.

## rev 35 — 2026-12-10

**Attention leaves a trace.** `CH-031` fetches monthly English Wikipedia pageviews for the Tour, Giro
and Vuelta pages from the Wikimedia API (CC0, 213 rows, January 2021 to November 2026). The calendar
is visible in every line: the Tour peaks in July, the Giro in May, the Vuelta in August. The Tour page
drew 1.53 M views in 2022 and 720,000 in 2025, and its highest month is July 2023 at 449,915. The
caveats are on the page: a view is a request, not a reader, and 2026 is incomplete. The table is
`DT-039`, fetched by `scripts/pageviews.py`.

## rev 34 — 2026-12-10

**What a bike costs.** `CH-030` adds the price line the Machine branch was missing. It reads every
Bike Book model-year priced in USD (26,096 rows, 2010–2026), takes the median per category and year,
and says plainly that these are original US list prices, not prices paid. The median road model went
from $1,960 to $4,674, mountain from $1,699 to $3,399, gravel from $1,700 to $3,999, and city from
$484 to $589. The table is `DT-038`, built by the same `scripts/bikebook_ingest.py` as the geometry
and tyre tables. Price vs mass stays a named gap: Bike Book carries no complete build mass. The top
menu is now the eight branches and About, with the old dropdown removed.

## rev 33 — 2026-12-10

**The branches that had no data now have some.** Four charts and four tables are added, each with a
licence, a sample and a limits paragraph. `CH-026` reads every published road and gravel size in Bike
Book (CC BY-SA 4.0): 59,919 size rows from 55,618 models, binned to 20 mm of stack and reach on one
shared scale. The median reach is the same for both at 390 mm; the median stack is 550 mm for road and
590 mm for gravel. `CH-027` uses the same catalogue for tyre width: the median road model moved from
23 mm in 2010 to 28 mm in 2026, and gravel from 34 mm to 44 mm. `CH-028` transcribes the ECF 2026
EuroVelo development table: 59.6% of the 92,560 km in its rows is developed, with EV15 at 100% and EV2
at 38%. `CH-029` puts the DfT pedal cycle casualty series over its own traffic denominator: 3,994
reported casualties per billion kilometres in 2004, 2,716 in 2025, while the killed-or-seriously-injured
rate moved only from 801 to 743. The safety branch is no longer empty, and the Machine branch has two
charts instead of none. Also in this revision: the hero parallax is now driven by a scroll script rather
than `background-attachment: fixed`, which the body's overflow clip broke; the study section no longer
labels its subsections; and the brand wordmark has no gap after the comma.

## rev 32 — 2026-12-10

**Colour, scale and the paper behind every page.** The beige palette is gone: a violet, pink and
orange display gradient on every heading, a tinted page field, eight branch colours on cards and a
dark footer. Every page except the cover now carries a hero photograph under the navigation, with a
fixed-background parallax at desktop width and a branch colour wash. The navigation gains a Branches
menu with a colour dot per branch. Every chart figure is full-bleed to the viewport instead of sitting
inside the text column, and the twelve colour-family panels on `CH-005` now share one vertical scale
(0–{shared max}) with the axis named, so a flat panel means a small family, not a stretched panel.
The EuroVelo map drops the 1:110m coastline for Natural Earth 1:50m countries, draws the national
borders as white hair lines, and uses a mint land and a sky sea. Every page also carries a study
section: background, prior art, gap, problem statement, aims, objectives, hypothesis, methods with the
axes in words, results, discussion, conclusion, and a 32-question bank. The questions name gaps where
the record is silent; they do not invent answers.

## rev 31 — 2026-12-09

**The EuroVelo map moves, and the routes get terrain.** `CH-021` no longer puts 461,963 coordinates
into one SVG: the drawing now lives on a canvas and the geometry arrives in five levels of detail
(2 km, 600 m, 200 m, 60 m, 15 m). The page loads the 2 km copy first, swaps up as you zoom, and fetches
the 60 m and 15 m copies one route at a time, only for routes in view. Member ways are joined into
chains at shared nodes before simplification, which cut the drawing payload from 13 MB to 2.1 MB and
removed half a million DOM coordinates from a page that stuttered when scrolled. The map has drag,
wheel zoom at the cursor, pinch, and keys; scroll still belongs to the page until the map is clicked.
`DT-033` and `CH-024` add the hilliness that length hides: each route is sampled every 400 m against
the Mapzen terrain tiles (SRTM, GMTED2010 and national models, free with attribution), with a 10 m
hysteresis, so the figure is a stated lower bound. EV8 climbs 9.5 m per km and EV10 1.1 m per km; the
network climbs 399,612 m in total. `CH-025` grows from 206 to 307 team-seasons across 251 teams: every
free-licensed jersey drawing in the Commons kit category, plus the kit each UCI team infobox states as
template hex, with 66 rows naming a bicycle maker.

## rev 30 — 2026-12-09

**Three layers that were missing.** `DT-029` rebuilds the EuroVelo network from OpenStreetMap route
relations (ODbL, its own share-alike artefact): seventeen routes, length measured on the un-simplified
geometry, every line drawn as its own member ways rather than redrawn. `CH-021` shows the length per
route and the network on a map of Europe. `DT-030` is a thirteen-event sportive and gran fondo layer,
checked by hand on organiser pages: nine publish a citable field size, from 1,200 to 35,000, and six
offer an official GPX — none with a redistribution licence, so no sportive geometry is published.
`CH-022` draws the field sizes and marks which are official and which are secondary. `DT-031` is a
census of English Wikipedia's cycling corpus: 7,304 articles in 1,200 categories, 76.7 MB of wikitext,
with the top 10% of pages holding 48.1%; `CH-023` plots the concentration curve. The loss register is
updated: `LR-007` is replaced (not recovered) and `LR-004` is partly replaced.

## rev 29 — 2026-12-08

**Sponsors, counted by season.** `DT-028` reads Wikidata sponsor statements (P859) with their start
and end qualifiers: 122 dated statements across 54 team items, 2000–2026, of which 76 are
open-ended. `CH-019` draws the mean sponsors per team, 1.10 in 2010 to 1.69 in 2026, with the median
staying at one and the number of teams held printed under each year. `CH-020` draws arrivals and
departures separately, and says that the departure bar is a floor because an unrecorded end looks
exactly like a partnership that continues. 91 statements had no start date and are excluded rather
than placed. The Query Service was rate-limiting to one request a minute, so the statements were read
through the entity API; the Wikipedia infobox harvest for the 45 held teams is deferred to the next
pass. Method and limits: `docs/analysis/team-sponsors.md`.

## rev 28 — 2026-12-08

**The loss register.** `docs/restoration/loss-register.md` records what the previous build held and
never recovered, as `LR-001`–`LR-011`, with the unknown losses named as unknown. The three archive
branches were fetched and their trees listed: none holds `/sportives/`, `/gran-fondo/`,
`/intelligence/` or the 945-trace atlas, and `archive/trip-briefs` is a different site. The register
states that `NC-004` closed on a durability test, not on recovery. `CR-016`.

## rev 27 — 2026-12-08

**The gradient, measured from every GPX file.** `DT-026` walks all 8,092 routes in the deposit and
measures climbing per km, the share of distance at 4, 6, 8 and 10%, and the steepest 1 km and 5 km
from each route's own track: 8,080 measured, 12 shorter than 1 km, none imputed. `DT-027` joins
those routes to the winners' times in `DT-014` — 5,791 of 5,791 edition names matched exactly. The
fit is speed = 45.48 − 0.363 × (m per km), R² 0.376, rank correlation −0.597. Study C4 moves from
*blocked* to executed as `CH-017` (one point per edition, density grid with binned medians and the
fit) and `CH-018` (one dot per race, 337 races, dot area = editions). The catalogue's old claim that
race distance was not held was wrong, and the row is removed rather than reworded. Method, limits
and the falsifier: `docs/analysis/gradient-speed.md`.

## rev 26 — 2026-12-08

**Study A4: the decade view.** `DT-025` turns the two winner tables into 36 race-decades across 285
grand-tour editions, with the 10th, 25th, 50th, 75th and 90th percentile of winning speed for each
race and decade. `CH-016` draws one panel per race. The 2020s are the fastest decade of all three at
the median — 41.82 km/h at the Tour, 40.08 at the Giro, 40.75 at the Vuelta — on six or seven
editions each, and the Tour's within-decade spread is wider than its move from the 2010s. The 1912
Giro is excluded; decades a race did not run are absent, not zero. Method and the small-sample
limits: `docs/analysis/decade-speed.md`.

## rev 25 — 2026-12-08

**Truth pass.** The chart registry now records every chain a chart rests on: `CH-015` plots the
Tour from `DT-001` as well as the Giro and Vuelta from `DT-024`, and its page and registry row say
so. Both axes of every chart are titled, and rule 16 fails the gate if one is not — seven charts
had shipped with one label or none. The catalogue's *9 executed, 0 executable, 33 blocked* is read
from its own rows by rule 15, and the plan's charts-by-branch table is generated from
`src/lib/branches.ts` and `data/charts.csv`. Corrected copy: `/map/` said routes appear from zoom 6
while the layer switches at 7, and described its 0.25° raster as 0.05°; the 1912 Giro row now
carries its team-classification note instead of a blank. `NC-007`.

## rev 24 — 2026-12-08

**Giro and Vuelta winners, from Wikipedia.** `DT-024` holds 188 editions, 1909–2025: 108 Giro
(one decided by team classification) and 80 Vuelta, each with as-ran distance, winning time, winner
and team parsed from the edition article. Study A5 had been blocked on exactly this missing distance;
`CH-015` now compares winning speed across the Tour, Giro and Vuelta, 1903–2025. Since 2000 the
medians are 40.55, 39.46 and 39.70 km/h; in 1950–1979 the order reverses (35.41, 35.56, 35.91), which
is the reason the chart is titled *the Tour's lead is recent*. Six infoboxes left the time blank and
fall back to the general-classification table, each row saying so; the 1912 Giro is excluded from the
chart. Method and missing editions: `docs/analysis/grand-tours.md`.

## rev 23 — 2026-12-08

**The site is now Cycling, Measured.** The name was the old site's; the look is new — a light,
spacious system with one accent, rounded surfaces and a sticky translucent header. The nav is the
eight branches and nothing else; races, map, charts, data, method, about, credits and the two
appendices sit in the footer. The home page is the hero and the eight branches; the eleven-chart
list is gone because the charts belong to their branches. `/atlas/` is retired: the season table
moved to `/appendix/corpus/`, and the page redirects to `/races/`.

**The map draws the routes.** World zoom shows a density raster built from all 8,092 traces
(`DT-021`, 63,064 cells) instead of grey dots; from zoom 6 the page draws a five-point overview
of every route and above zoom 10 fetches the full `DT-017` line for the 5-degree cell in view.
a monochrome CyclOSM relief basemap is the default, every route is drawn in one ink with the linked route in blue, and the season filter
and `#r-<slug>` links still work. Two routes have no trace and are census-only; 122 slugs collide
and get a numeric suffix. Method and sizes: `docs/analysis/map-layers.md`.

**Kit brands, from the data we already had.** There is no Kit Index repository to clone — the
connected GitHub account holds only `samuraibike`, `samurairun`, `samuraijon.com` and `test`. The
298-brand table extracted from the Kit Index was already here, so `DT-022` profiles it: 297 brands
carry a country, 40 a founding year, 24 an owner group. Three charts follow: CH-012 origins
(USA 54, UK 41, Italy 32), CH-013 age (40 dated; 258 undated and counted), CH-014 ownership
(18 groups, 24 brands). Nothing was filled in by guesswork.

**Pre-2010 is held, at top-ten depth.** `SRC-014`/`DT-020`: 4,868 placings from 513 editions,
1900–2009, parsed from Wikipedia edition articles through `action=raw`. The five monuments give
491 men's editions. Women's coverage is exactly what the articles support: 22 editions — Flanders
2004–07 and 2009, the World Championships 1982 and 1996–2009, the Giro Femminile 2008–09 — and
`/appendix/pre-2010/` lists every winner. It is a record, not a series; the page and the coverage
doc both say so. Team is blank on half the men's rows and nationality on an eighth; neither is
inferred.

## rev 22.2 — 2026-12-08

**Home is a front door again.** Hero, eight branch tiles, eleven chart rows, one method link. The
sparkline and the four record blocks left the home page; the records belong beside the charts that
own them. Branch tiles carry the branch question and its tally.

**Photographs, credited.** `scripts/fetch_branch_images.py` picks a free Commons lead image per
branch, stores a 1600 px JPEG and writes `data/derived/image-credits.csv`; `/credits/` lists every
file, licence and source, and the branch header and home hero show the credit inline. Nine images
are held (one per branch plus the hero); the selection favours a free licence and a landscape crop
over a perfect subject.

**Wiki kit crawl, built and piloted.** `scripts/wiki_kit_crawl.py` reads kit parameters
(`pattern_b1`, `body1`, `leftarm1`) and jersey photos from English and Dutch team articles, dates
kit parameters by the pattern filename, samples the colours and archives fair-use photos only in the
gitignored cache. The pilot's numbers, the 429 block on `api.php` and the licence-parsing fix are in
`docs/data/wiki-kit-crawl.md`. Nothing is registered: the 26-row pilot is a coverage measurement, not
a table.

## rev 22.1 — 2026-12-08

**The colour chart can now follow a team.** `DT-019` was already one row per team-season, so the page
gained a third view: **35 teams, one row each, one cell per season**, 2010–2026, with the same family
colours, editorial spans outlined and a gap where the record has no season. 19 of the 35 teams change
colour family at least once — 11 of 21 men's, 8 of 14 women's — and `SD Worx-Protime` changes most, four
times across four families. The share chart was rebuilt as **two equal panels** (men and women, same
0–100% scale, same season axis, both axes labelled), and the waffle grew to a 7-column grid.

**Sources for extending it are recorded, not used.** `docs/data/jersey-colour-sources.md` sets out what
would turn 35 teams into the peloton: UCI WorldTeam/Women's WorldTeam rosters as the spine (Class B),
Cyclingnews annual kit galleries and team press kits for 2019–2026 (Class C, facts citable, images not
mirrored), the larger Wikimedia Commons jersey and template crawl (`SRC-008`, Class A, now automated
under `GR-002`/`GR-012`, 212 images), and ProCyclingStats' "shirts per season" pages — the only near-complete team ×
season index, and **Class D/E with a scraping prohibition**, so a licence enquiry rather than a crawl.
No source was registered or fetched in this pass.

## rev 22 — 2026-12-08

**CH-005 rebuilt on the whole colour record.** The old chart drew six of the thirteen colour names in
the Kit Index as twelve lines over 7–15 teams; the six came from a `slice(0, 6)` in the page, not from an
inclusion rule, and the seven it left out included every purple, green, silver and light-blue kit in the
record. `DT-019` now holds one row per team-season (**284**), mapped to the **twelve families** the Kit
Index itself publishes, with a `sourced` flag from the span's source key. The page draws a stacked
composition of every family, men and women in aligned panels; a waffle where one square is one team,
sourced spans solid and editorial spans outlined; and twelve small multiples with a shared year axis.
The title is now computed: blue is the most-held family (59 of 284 team-seasons), eleven of the twelve
families appear, and the largest single share is 40% (blue, 4 of 10 men's teams, 2013). The 13→12
mapping — light blue and turquoise into blue, silver into grey — is recorded in the recipe and manifest
because it moves counts.

**`/races/` was 34,442 px long and is now a branch landing.** The full A–Z list of 1,739 titles moved to
`/races/all/`, where a search box filters it live, A–Z chips jump between letters, and each letter is a
collapsed group; the landing page carries the counts, the grand tours and the charts that belong to the
branch. `scripts/verify_race_pages.py` now reads the built `/races/all/` for the 1,739 links and fails if
`/races/` stops pointing at it, so the page split cannot quietly orphan a race page.

**`/map/` has ground under it.** The dot plot is now a Leaflet map on OpenStreetMap raster tiles, with
an OpenTopoMap layer for contours and major roads, zoom 2–13, a canvas renderer for all 8,092 points and
a legend that colours the Tour de France yellow, the Giro pink, the Vuelta red and the five monuments,
with every other route muted grey. A dot is still a route's centre, not its shape, and the page says so;
tiles are fetched at view time and attributed under the map. 277,123 bytes gzipped, against the 1.08 MB
clause.

**The eight branches have pages.** `/branches/` is the handbook's main page: eight cards with held
datasets, charts and a status word. Each `<branch>` page uses the plan's leaf template — overview, key
numbers, datasets, where the data fails, what would unblock it — and three of them carry charts (Kit,
Racing & events, Places); two hold tables with no chart yet (Rider, Economy); three hold nothing and
name the source that would change that (Machine, Safety, Culture). No branch page fakes a chart.

**A chart page's figure now takes the viewport.** `ChartFrame` bleeds to the screen width above 900 px
(capped at 1,440 px), so one chart is the page's main picture instead of a panel inside a column; the
caption and method stay under it, and the /charts/ index now says eleven charts and points at the
branch grid for the thirty-one catalogue rows still blocked.

**Verified.** Build **9,863 pages**; `qms-check` PASS with `DT-019` hashed and 284 rows, 38 register
rows and 8,092 routes tolerance-checked; `scripts/verify_race_pages.py` **RESULT: PASS** against
`/races/all/`; `/races/all/` 47,059 B, `/races/` 2,556 B, `/map/` 277,123 B and `/charts/kit-colours/`
9,706 B gzipped; the new pages were rendered at 1280 and 375 px and looked at, which is how the map's
unbundled script and the missing small-multiple axis were caught.

## rev 21 — 2026-12-08

**The geometry the page clause needed.** R3 says every page must pass the R2 tests, and those tests
are about drawn lines. `DT-012` proved the method on 203 sampled routes; `DT-016` measured no deviation
at all. `DT-017` is the census that can certify a page: `pipeline/routes/geometry_census.py` simplifies
every one of the **8,092** routes, measures the deviation of the line it will publish, and tightens the
tolerance until that line satisfies the R2 limits — **median 0.0384 km and max 0.2226 km**, 0 failures,
745 s, median 86 vertices. The three geometry tables stay distinct and registered separately.

The first run of that census was wrong in a way worth naming: it measured a 252-vertex line and
published a 48-point subsample, so a page would have claimed a tolerance for a drawing nobody sees.
It also failed 13 routes. Both are fixed by making the measured line the drawn line (encoded as a
base64 varint payload, 4.79 MB) and letting the tolerance, not a vertex budget, decide the shape.

**Race and edition pages published.** `/races/` lists **1,739** race titles; each race page carries its
editions with result date, distance, climbing, climbing per 100 km and winning speed, and the R2 result
for its route; each of the **8,094** `DT-003` editions has its own page with the fields the table holds,
a drawn route measured as drawn, a link back to its race and a link to its dot on `/map/`. 8,088 pages
draw a route. The four editions that share a name (Gent-Wevelgem 2022/2023 run twice) do not claim the
one trace the deposit holds for that name, and say so; two editions with no trace say that instead.

**Verified, not asserted.** `scripts/verify_race_pages.py` reads the built HTML: counts against `DT-003`,
every drawn route against its `DT-017` row, and the printed deviations against the registered ones.
`verification/r2-pages.txt` reports PASS, and `qms-check` gained rule 14 so a release cannot ship pages
whose geometry verification is missing or disagrees with the register.

**Laid out by looking at it.** Rendering found real defects: a north–south stage letterboxed into a thin
strip until the frame aspect followed the route; route maps inherited the mobile 900 px chart width;
the lede sentence carried spaces before its commas and full stop; and "Date" became "Result date"
because the deposit dates a whole stage race, not each stage. All fixed and re-rendered at 784 and
1280 px.

Still open in R3: `/sportives/` and `/gran-fondo/`, which need the layer `NC-004` destroyed, and nothing
else in the page programme. R4 and R5 still wait on the human layer.

## rev 20 — 2026-12-08

**R3 started with the thing it was waiting on.** The census is compute, not data: `pipeline/routes/census.py`
parsed every one of the **8,092** GPX routes (0 unreadable, 377 s, 1,082,851 km total, median 144.6 km)
into `DT-016` — distance, ascent, bounding box and centroid, deliberately without simplification, so
it cannot be mistaken for the tolerance-tested polyline work.

**Two page families published.** `/atlas/` indexes `DT-003` season by season, with editions, results
coverage, distance and climbing; `/map/` plots all 8,092 route centroids on a world extent. The first
map render was wrong — it squeezed a global deposit into a Europe-shaped frame until the European
cluster was a smear — so the extent now comes from the data, with 5,971 European and 2,121 non-European
routes stated on the page. `/map/` gzips to 187,320 bytes against the 1.08 MB ceiling in the R2
clause.

Still open in R3: race pages (6,378 editions, computable but not built, and a drawn line per edition
needs the per-route Douglas–Peucker census this script does not produce), plus `/sportives/` and
`/gran-fondo/`, which need the layer `NC-004` destroyed.

## rev 19 — 2026-12-08

**Remote topology changed, by owner decision.** At 02:11 another chat of this project archived our
tip (`7f63473`) as `archive/main-7f63473ac3b0` and published a different site to `main`. The handbook
therefore publishes to **`handbook/main`** rather than `main`; both histories are preserved and
neither chat overwrites the other. `archive/handbook-rev19` carries the same commit.

**Published.** `CH-010` Does a longer race mean a slower winner? `DS-004`'s courses joined through
`DT-003` to 5,791 editions: doubling a race's length adds **0.54 km/h**, while 10 m of extra climbing
per kilometre costs **3.1 km/h** (R² 0.318, residual sd 3.11 km/h). `CH-011` What is the steepest
kilometre on a route? A 1 km window over the same 203-route GPX sample: median **7.14%**, 90th
percentile 11.14%, steepest 17.6% (2018 Arctic Race of Norway, stage 3). Both tables are hashed
(`DT-014`, `DT-015`) and both pages were rendered and looked at before shipping.

**GR-017 re-derivation.** The runner no longer only detects drift: `--rederive` walks the
`.meta.json` manifests and re-runs every recipe built from a drifted input, and `--rederive-all`
reproduced all **11 derived tables byte-for-byte** (`verification/refresh-rederive.txt`). The
DS-006 subset re-derived exactly DT-007/008/010/011. The monthly workflow now runs both, and commits
`data/derived` and `verification` alongside the run record.

**A wrong hash, found by giving a table a manifest.** `DT-003`, `DT-007` and `DT-008` had no
`.meta.json`, so `qms-check` was never hashing them. Adding the manifests showed that DT-008's
registered hash (`ecc5d6…`) did not match its committed bytes (`7e2179…`): the register had carried a
wrong value since the table was made, and nothing could catch it. Corrected in the register and the
manifest, with the correction recorded there.

**R3, examined rather than deferred.** Two of its five page families — `/sportives/` and
`/gran-fondo/` — need the data that `NC-004` destroyed and no copy is held; the other three need the
8,092-route census and page templates. The family-by-family finding is in
`docs/restoration/STATUS.md`, and R3 stays blocked on a named prerequisite instead of being
half-built and called done.

## rev 18 — 2026-12-08

**Published.** `CH-008` How long does a road career last? Kaplan–Meier over 51,861 riders in the
2010–2020 window: median observed career 2 years, 9,649 right-censored at 2020. Left truncation,
the `(name, country)` identity rule and the window limits are on the page, not in a footnote.

**Published.** `CH-009` How much does a race route climb? Twelve elevation profiles from the same 203-route
sample as R2, on a shared 0–2,000 m scale: median **1,036 m per 100 km**, p10 304, p90 1,742, one
route in five above 1,500. `DT-013` carries the 203-row table and the 101-point series; the ascent
is cross-checked against `DT-012`'s independent computation and disagrees by a median of 1.86%.
The first rendering drew all 203 profiles as one spaghetti plot, which was illegible; it was
replaced by twelve small multiples rather than shipped as texture.

**Restoration.** `GR-013` R1 closed with `scripts/verify_deposit.py` (5 retrievals re-hashed, 0
failures, `verification/deposit-hashes.txt`). The R2 pipeline landed: `DT-012`, 203 routes sampled
deterministically from 8,092, Douglas–Peucker median deviation **0.0075 km** and max **0.0445 km**
against the 0.40 / 0.71 km tolerance, 0 failures; the compact 252-vertex path is 0.0128 / 0.2054
km. The first attempt at the plan's literal 1-vertex-per-1.2 km rule failed on 62 of 203 routes
(worst 1.87 km) and was replaced, not thresholded. R3–R5 stay blocked with named prerequisites in
`docs/restoration/STATUS.md`.

**Refresh.** `GR-017` runner and workflow built: `scripts/refresh_runner.py` plus
`.github/workflows/refresh.yml` (monthly, opens a PR). Locally exercised — `SRC-001` re-fetched at
830,201 bytes and matched `DS-001`'s hash exactly; `SRC-003`/`SRC-004` fetched and recorded as
unhashed. Still open: the first cron run, and automatic re-derivation on drift.

**Catalogue.** Reconciled from 43 to **42 studies** (the tables named 42); **6 executed**, 2
executable from held data (A3, C5), 34 blocked with the missing source named row by row in
`docs/analysis/catalogue-status.md`. Building C1 also disproved one of its own rows: F4 was listed
as executable, but the kit supplier tables have no season column, so the study has no time
dimension and is blocked.

**Corrected on inspection.** Both rev-16 charts were rendered headlessly and looked at for the
first time: `CH-006`'s inline plateau labels collided with the data and `CH-007`'s axis title ran
into the 100% tick. Both are fixed (a legend block and a centred axis title) and re-rendered.

**Found by measuring, not looking.** At a 390 px viewport a 960-unit chart scales to 338 px and
its 11 px labels render at about 4 px. That fails the mobile-readability bullet in `§15`. The
containment is `@media (max-width:720px)`: the figure keeps a 900-unit drawing width and scrolls
sideways instead of shrinking. That is a workaround, not a reflow, so it is logged as `GR-020`
rather than declared fixed.

## rev 17 — 2026-12-08

**Repository established.** The project is now cloned from `github.com/samuraijon/samuraibike`,
with `main` at this branch's head. The repository's earlier `main` (the trip-brief site) is
preserved intact on the branch `archive/trip-briefs`, and nothing was deleted.

- `GR-001` closed: `origin/main` equals `HEAD`.
- `NC-004` and `CA-004` closed on their own closure test, not on the existence of a remote: a
  fresh clone installed from the lockfile and rebuilt all 13 pages, including `CH-006`, with no
  help from the worktree it came from.
- `GR-013` R0 recorded as done. R1–R5 of the restoration programme still have no completion
  artefact, and `GR-017` (a scheduled refresh runner) is unblocked but unbuilt.

**Access note.** The push uses a repository-scoped write deploy key (`freebuff cloud push (chat
2ae8d69e)`, key id 172461174) because no `GITHUB_TOKEN` was present in the environment. It can be
removed from the repository's Settings → Deploy keys at any time; doing so breaks only future
pushes from this chat.

## rev 16 — 2026-12-08

**Published.** Two more charts, one of them on the first source held under the academic-citation
basis, plus the project's first predictive model with an out-of-sample error and a null baseline.

- `CH-006` The published speed plateau, and the Tour since 2008 — the Tour's recomputed winner
  speeds against the two asymptotic means published by El Helou et al. (2010), 37.85 km/h for
  1960–1992 and 40.26 km/h for 1993–2008. The 2009–2026 median is 40.56 km/h. `SRC-011`, `DT-009`.
- `CH-007` Do locals win local races? — home-win share by UCI class across 6,925 race-years,
  2010–2020, with Wilson intervals. 34% overall, 51% at Class 1 one-days, 17% at WorldTour
  one-days, 6% at the World Championships. `SRC-012`, `DT-010`.
- `GR-008` closed with the home-win logistic model: trained 2010–2017, tested 2018–2020, Brier
  0.2004 against a 0.2116 base-rate null (5.3% better), AUC 0.625. Model card in
  `docs/analysis/home-wins.md`.
- `GR-019` closed: `SRC-011` is held on `academic-citation` with a full `Cite:` string and DOI,
  and `CH-006` is derived from it. The basis is now proven by use.
- `GR-015` closed by decision: pre-2010 placements stay out of scope, with the reasons and the
  revisit trigger in `docs/data/pre-2010-placements.md`.
- `GR-018` closed: the first discovery sweep ran (6 queries, 6 candidates decided).

**Corrected.** `qms-check` rule 2 rejected any `academic-citation` row whose `url` was not an
http(s) locator. A derived table's `url` is a local path by definition, so `DT-009` could not
satisfy it even with the DOI in its notes. The check now matches §30 — "a stable URL or DOI" —
and asks for the DOI in `notes` for derived rows.

## release-01 — 2026-12-07

**Published.** Three charts on Tour de France history, built from DT-001 (98 editions, 1903–2026).

- `CH-001` Winning speed and route length — scatter with 1990–2026 OLS, distance small multiple.
- `CH-002` Age of the winner — scatter with ±4-year rolling median.
- `CH-003` Winning span — years between first and last title for repeat winners.

**Recorded as blocked, not approximated:** career survival (needs rider-season data with censoring), stage-level results across all eras (no open bulk source), doping "caught vs not" (no clean denominator).

**Corrections carried into this release**

- 2025 Tour distance corrected from 3,320 km (planned) to 3,301.9 km (as-ran); speed 43.68 → 43.44 km/h. `NC-001`, `CR-001`.
- Distance basis added to the dataset schema: `as_ran` | `as_reported`, with source and note per row. `CR-001`.
- Plan revision 6: QMS added, release gate formalised, design inputs defined. `AUD-001`, `CR-002`.
- Arithmetic claim about the slowest Tour corrected: the slowest is 55% of the fastest, and the fastest is 83% quicker. `NC-003`.

**Quality records**

- `qms-check`: pass (rules 1–4, 6, 8, 9).
- Build: 9 pages, no `NaN`, CSV and JSON endpoints served.
- Audit: `AUD-001` — plan partially conformed; corrective action `CR-002` closed.
