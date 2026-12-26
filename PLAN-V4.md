# PLAN-V4.md — Samurai Ride: a cycling handbook, analysed

> **QMS-DOC-001** · rev 65 · owner: Quality Owner · effective 2026-12-26 · approver: Quality Owner
>
> Rev 8 adds the Kit Index branch (§24) and the results/physiology dataset register (§25) under CR-004.
>
> Rev 7 adds the restoration programme (§21), durability (§22) and the analysis catalogue (§23) after the loss of the prior build (`NC-004`).

*Master plan. Supersedes `PLAN-GRAPHS.md` (v2, kept for the audit trail). v3 existed only in chat and was never committed; its branch merge and topic map are folded in below.*

> **Plan status: final — content, data and chart engineering complete (2026-12-26).** PLAN §31 is
> the single closure record; no other file owns or restates its open-row table. No executable
> content, data or chart engineering item remains. All 42 catalogue studies are charted (29) or
> carry a written disposition (13); 90 charts are live; 9,956 pages build; `qms-check` passes with
> 0 warnings. Deployment runs on GitHub Pages: the `pages` workflow builds, gates and publishes
> `dist/` at <https://samuraijon.github.io/samurairide/>. Ads stay off, because GitHub's terms keep
> ad revenue off Pages. Data acquisition is closed: the candidate queue is resolved, the
> GoldenCheetah activities, raw_json and timeseries_exceptions tables are held, cyclingdata is
> held as published stage facts, and UCI road results 2024–2026 are held and charted from the
> official Competition API. Post-closure GoldenCheetah work streams the 92 verified timeseries shards
> one at a time into `DT-119` and charts H2 durability as `DT-120` / `CH-089` under PR-002 (commit
> `73688ad`, registered before testing); H3 20 km TT pacing is charted as `DT-121` / `CH-090` under
> PR-003 (commit `3bdda55`, registered before testing) using an explicit free-text title-and-distance
> proxy rule, and its above-threshold claim failed. The full 46.95 GB GoldenCheetah timeseries table (92 files) is an
> accepted limit for release 1 (LIM-016): it is out of scope because the 46.95 GB download does not
> fit the 32 GB workspace (22 GB free on 2026-12-18), release charts use the GoldenCheetah files
> already held, and no release step depends on downloading the remaining 92 files. Pre-2010
> placements are out of scope for release 1 (LIM-017; recorded owner decision 2026-12-08, GR-015).
> All 18 stated limits are in [`qms/records/limitations.csv`](qms/records/limitations.csv).
> The local raw-data mirror set is ready (4 archives, manifest, rclone/S3 script and template);
> only owner bucket creation and project secrets remain (`LIM-010`).
>
> **Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 90 release-1 charts (AUD-010 covers 74; CH-075 to CH-090 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

## Revision history

| Rev | Date | Change | Reason | Record |
|---|---|---|---|---|
| 65 | 2026-12-26 | Record-consistency sweep: align the plan text and `STATUS.md` with the 90-chart record (§8.1 register path, §12 absurd-card note, §14 Phase 6 counts, §19 resolutions, §23 final state marks, §27 asset rows, §31 re-check, LIM-015 CR count); add one "absurd but true" card to each of the eight branches from published chart results; correct the CH-027 headline, lede and study conclusion against its own data | The owner asked for a final item-by-item closure sweep against the built and live artifacts; the plan text still carried pre-CH-090 counts and stale asset rows | CR-062 |
| 64 | 2026-12-20 | Register H3 20 km TT pacing as PR-003 in `docs/analysis/PREREG.md` at `3bdda55` before reading outcomes; add `scripts/goldencheetah_tt_pacing.py` and `DT-121` (18 title-labelled 18–22 km rides from 7 athletes; median first-half power 54.35% of recorded CP, 95% CI 53.40%–107.90%; above-threshold claim failed as registered); chart `CH-090` at `/charts/tt-pacing/`; catalogue 29 executed, 0 executable, 13 dispositions; 89 → 90 charts; Riders branch, study page, thumbnail manifest, catalogues and records updated | The owner asked to finish the plan: H3 was the last executable catalogue study, so an explicit proxy rule was registered before testing and the chart exists even though the claim failed | CR-061, PR-003, DT-121, CH-090 |
| 63 | 2026-12-20 | Register H2 durability as PR-002 in `docs/analysis/PREREG.md` at `73688ad` before reading outcomes; add `scripts/goldencheetah_durability.py` and `DT-120` (27,585 complete rides from DT-119, 2,476 athletes; median change -12.4%, 95% athlete-cluster bootstrap CI -13.1% to -11.7%; secondary work association +0.1588, failed as registered); chart `CH-089` at `/charts/durability/`; catalogue 28 executed, 0 executable, 14 dispositions; 88 → 89 charts; Riders branch, study page, thumbnail manifest, catalogues and records updated | The owner asked to finish the plan: H2 durability was the first analysis enabled by `DT-119`, so the preregistration gate is satisfied and the chart exists | CR-060, PR-002, DT-120, CH-089 |
| 62 | 2026-12-20 | Record the GoldenCheetah timeseries storage decision (one repository; no multi-repo split) and add `scripts/goldencheetah_timeseries.py`, which verifies and streams all 92 shards one at a time and builds `DT-119` (31,729 rides >= 3,000 kJ from 2,512,109 activities; 27,585 complete early/late windows); plan in `docs/data/goldencheetah-timeseries-plan.md` | The owner asked whether multiple GitHub repositories would hold the 46.95 GB table and asked to start dataset work; repository count adds no local disk or LFS quota, so the work runs shard-by-shard in one repository | CR-059, DT-119 |
| 61 | 2026-12-20 | Complete the §25 UCI name join: add `DT-117` race-name crosswalk (11,983 UCI race units; API 823/2,234 and deposit 3,399/9,749 matched, 1,092 same-season) and `DT-118` team-name matches (1,995 distinct strings; API 45/524 strings and 293,373 rows, deposit 10/1,471 strings and 86,856 rows; ambiguous/unmatched left blank); record structured Wikipedia roster/winner extraction as out of release-1 scope; CR-058 | Every remaining non-owner engineering item in the plan is now complete; the last open join task in §25 was the UCI name join, and the Wikipedia roster/winner discovery signals needed an explicit scope decision | CR-058 |
| 60 | 2026-12-20 | Multilingual private Wikipedia kit and team-page corpus: crawl 5,517 articles across 12 wikis, store 2,841 manifest rows / 1,936 distinct images privately (2,722 photograph rows; 220 season, 2,983 team and 803 kit-parameter rows); add `DT-116` team-page inventory (5,213 pages, local names, 3,192 roster sections and 4,012 results sections) and `SRC-057`; refresh `SRC-055`/`SRC-056`/`DS-032`/`DT-113`/`DT-114`/`DT-115`; CR-057 | The owner asked to check other languages for more photos, team names, rosters, winners and races, allowed non-CC photos kept in gitignore for analysis, and asked to finish the plan | CR-057 |
| 59 | 2026-12-20 | Consume the full Commons kit candidate pool: page every search to the end of its continuation chain (no 600-hit ceiling), collect 6,966 unique candidates (5,277 beyond the previous 1,689-title pool) and keep all 6,366 unseen free candidates; final 6,966 images, 55,666 palette rows, 6,966 kept decisions, 0 skipped, 0 refused; accept free GFDL/OGL/Free Art Licence classes; repair/collect path auto-refreshes register, meta, docs, branch counts and PLAN figures; CR-056 | The owner asked to finish the plan, prove discovery past the old ceiling and leave no unseen free candidates | CR-056 |
| 58 | 2026-12-19 | Audit and repair the public Commons kit archive: restore 156 missing raw files (146 byte-identical, 10 re-rendered at permitted standard sizes), retry 167 skipped and 10 refused candidates (all 177 kept), deduplicate the decision log, fix collector slicing and standard-thumbnail handling, add 120 unseen candidates; final 600 images, 4,793 palette rows and 600 kept decisions; CR-055 | The owner asked to continue downloading and audit what was missed | CR-055 |
| 57 | 2026-12-19 | Finish private Wikipedia kit image coverage: crawl 296 English team-season `kitimage` pages and 825 English/Dutch team articles (162 en + 663 nl); store 256 page-image rows / 251 distinct files privately (95 season, 161 team; 229 fair-use, 27 free; 1 missing Dutch file recorded failed, 1 commented-out value skipped; 0 unresolved errors); add `image_kind` to `DT-113`/`DT-114`, `DT-115` crawl log and `SRC-056`; remove public image hashes and private path references; CR-054 | The owner asked to finish the plan: team-article `kit_image` photos, image-kind classification, full script regeneration and privacy verification, not another partial pass | CR-054 |
| 56 | 2026-12-19 | Private analysis copy of English Wikipedia team-season kit images: crawl 296 `kitimage` articles, save 94 images in the gitignored private store, measure and register `DT-113`/`DT-114`, update §26 and licence separation; CR-053 | The owner asked earlier to download fan-drawn/fair-use jersey images for analysis, save them locally and never publish the image files | CR-053 |
| 55 | 2026-12-19 | Prepare LIM-010 raw-data mirror: pack held raw data (83,624 files) into four extract-verified compressed archives (6,262,364,205 bytes) with committed manifest; add rclone/S3 mirror script, env template and docs; state only owner bucket creation and project secrets remain; add R30 mirror readiness checks; CR-052 | The owner asked to finish everything for LIM-010 that needs no cloud account or credentials, with Backblaze B2 as default and no secrets committed | CR-052 |
| 54 | 2026-12-19 | Accept LIM-016 as an out-of-scope stated limit for release 1: the 46.95 GB GoldenCheetah timeseries table (92 files) does not fit the 32 GB workspace; record the owner decision in the PG-002 note and MR-001; align LIM-010; add R30 acceptance checks; CR-051 | The owner adopted option 1 for GoldenCheetah so the plan closes without downloading the unheld 92 files | CR-051 |
| 53 | 2026-12-18 | R30 derives closure facts from §31 and compares them with limitations.csv, STATUS, register, releases and the restoration board; WORKLOG historical claims marked superseded; raw/workspace facts aligned; CR-050 | A closure review found hard-coded expectations in R30 and unqualified old WORKLOG claims; the gate must read one owner | CR-050 |
| 52 | 2026-12-18 | Canonical closure record: PLAN §31 is the single owner; release-gate blocker stated identically in PLAN opening/§31, STATUS, records index and `releases.csv`; deferred rows and LR items carry owner-input wording; CR-046 backfilled; R30 gate enforces agreement | A consistency pass found duplicated closure tables, stale placement and workspace notes, CR-046 missing from the CSV and no gate check on closure records | CR-049 |
| 51 | 2026-12-18 | Closure review corrections: add release record PG-002 as LIM-018 and a §31 row; keep R4 as a blocked owner scope decision instead of an invented scope call; list deferred sensitive/crossover scope; fix the 27 GB notes, GR-007, imprint wording and placeholder copy; counts to 18 limits and 44 CR | A consistency review of rev 50 found the release record missing from §31, R4 described as out of scope without a recorded decision, and stale 27 GB and imprint wording | CR-048 |
| 50 | 2026-12-18 | Final closure record (§31): every remaining row is closed by record or carries its exact owner/external input; GitHub Pages and ads-off confirmed final for this build; pre-2010 stays out of scope for release 1; MR-001 inputs ready; §21/§22 state and `STATUS.md`, limitations register and restoration board aligned | The owner asked to finish the plan to an explicit final closed state without re-auditing completed work | CR-047 |
| 49 | 2026-12-18 | H4 single-source display: `/charts/` card, study entry, Rider branch notes and chart page aggregates read `analysis/respiratory-rate/results.json`; hand-typed summary figures removed | A final consistency pass found copied H4 figures and CSV-side aggregate recalculation outside `results.json` | CR-045 |
| 48 | 2026-12-18 | H4 provenance and rounding correction: DT-112 carries age (18–60) and binary sex code from Dem.txt; phase medians stored to 2 dp and rise/ratio computed from unrounded medians; card and copy aligned; physiology source line updated | The review found Dem.txt was not read, derived values used rounded medians, and stale OpenData wording remained | CR-044 |
| 47 | 2026-12-18 | H4 respiratory rate built as CH-088 (DT-112, Sport DB 2.0, 12 cycling sessions); catalogue 27 executed, 0 executable, 15 dispositions; 87 → 88 charts; Riders branch, study page, thumbnail manifest and records updated | The owner asked to finish the plan: the last executable study is ingested and charted | CR-043 |
| 46 | 2026-12-18 | Chart thumbnails move to one manifest (`analysis/chart-thumbs.csv`) with reader labels; 78 cards show a verified statistic and 9 use explicit no-preview states; gate rule 29 validates the manifest and built HTML | The review found legacy thumbnails showing unrelated table measures and inline mappings in `/charts/` | CR-041, CR-042 |
| 45 | 2026-12-18 | Review closeout: H4 moved to executable from held data (26 executed, 1 executable, 15 dispositions); catalogue summary and counts generated; ChartThumb requires a verified column on every card; shared CSV/quantile helper; stale counts removed; H2/H3 held-data wording corrected; branch counts derived; legacy card statistics remapped | The review found stale held-data text and hand-typed counts; the site and catalogue now derive them from the files | CR-038, CR-039, CR-040 |
| 44 | 2026-12-18 | B4 DNF hazard built as CH-086 (DT-110, UCI Competition API 2024–2026); grand-tour stage length built as CH-087 (DT-111, cyclingdata); stale copy fixed; catalogue 26 executed and 16 dispositions; 85 → 87 charts | The owner asked to finish the site: the chart the site named as unbuilt was built from the acquired API and the stage facts were charted | CR-037 |
| 43 | 2026-12-18 | Owner decisions applied: cyclingdata re-acquired (MIT, published stage facts; SRC-053, DS-030, DT-108); UCI road results 2024–2026 acquired from the official Competition API (SRC-054, DS-031, DT-109); raw-data mirror not GitHub; LIM-017 re-scoped to pre-2010 placements | The owner approved the UCI per-event parser project, asked to take cyclingdata again as published facts, and declined GitHub as the mirror destination | CR-036 |
| 42 | 2026-12-18 | Data acquisition closed: tw-cycling-data and LeTourDataSet held and verified; GoldenCheetah activities, raw_json and timeseries_exceptions held; MMASH 1.0.0 and Sport DB 2.0 held; candidate queue resolved (2 acquired, 2 rejected, 2 blocked); LIM-016 and LIM-017 added | The owner asked to finish the data-acquisition part of the plan; the candidate queue and the open PLAN §25 sources were worked to a decision | CR-035 |
| 41 | 2026-12-12 | Host switched to GitHub Pages: `pages` workflow, `/samurairide` base path, Cloudflare deploy removed; ads off | GitHub Pages needs no new account, token or vendor, and the owner asked for it; Pages does not allow ad revenue | CR-034 |
| 40 | 2026-12-12 | Cloudflare Pages deploy prepared; R2 5,362 m target retired after the ASO/deposit source check; owner action reduced to two secrets and one workflow run | The owner chose deploy; the old target came from the lost build and no current source agrees with it | CR-032, CR-033 |
| 39 | 2026-12-12 | C4/C8 built as CH-081, C5 CH-082, C6 CH-083, R8 CH-084, K8 CH-085; K3/P8/N7 closed as exclusions with fetch evidence; 80 → 85 charts; 9,951 pages | Every remaining row was attempted over the network; five had usable fields, three did not | CR-027–CR-031, DT-103–DT-107 |
| 38 | 2026-12-12 | M8 built as CH-080; 79 → 80 charts; 9,946 pages | The raw Bike Book already held e-bike propulsion, price and weight, so the held Machine row needed a price-per-kilogram chart, not a new source | CR-026, DT-102 |
| 37 | 2026-12-12 | M7 built as CH-079; 78 → 79 charts; 9,945 pages | The Bike Book drivetrain field already held a rear cog count, so the held Machine row needed a category chart, not a new source | CR-025, DT-101 |
| 36 | 2026-12-12 | N8 built as CH-078; 77 → 78 charts; 9,944 pages | The Eurostat table already held enterprises and employment, so the held key-number needed a firm/job chart, not a new source | CR-024, DT-100 |
| 35 | 2026-12-12 | N6 built as CH-077; 76 → 77 charts; 9,943 pages | The trade table already held value and weight, so the held key-number needed a ratio chart, not a new source | CR-023, DT-067 |
| 34 | 2026-12-12 | C7 built as CH-076; Culture branch moves to 4 charts; 75 → 76 charts; 9,942 pages | The corpus census already held article sizes, so the held Culture row needed a distribution chart, not a new source | CR-022, DT-099 |
| 33 | 2026-12-12 | P7 built as CH-075; 74 → 75 charts; 9,941 pages | The gradient census already measured the share at 4%, so the held key-number row needed a chart, not a new source | CR-021, DT-026 |
| 32 | 2026-12-12 | Plan marked complete; phase states added; stale status markers removed; limitation register reconciled to 15 rows | The owner required the plan to read as complete and every record to match | CR-020, AUD-012 |
| 31 | 2026-12-12 | IMS added: de-identification aligned to ISO/IEC 20889 and ISO/IEC 29100, supported by a proportionate ISO/IEC 27001 subset; plan §20, brief ground rule 6, QMS manual, policy, objectives, risks and site privacy pages updated | The owner required the de-identification basis to be recorded and audited | CR-019, AUD-012 |
| 30.1 | 2026-12-11 | Catalogue closed: B3 (CH-070), C2 (CH-072), C3 (CH-073), D1 (CH-071) and E4 (CH-074) executed, F1 and E2 moved to executed; the 17 remaining rows carry a source-by-source written disposition, so no row is blocked; 74 charts; row relabelled from 66 to 30.1 to restore descending revision order | The owner required every catalogue row to be a chart or a written refusal naming its failed sources, with no invented data | CR-046, DT-080–DT-085 |
| 30 | 2026-12-09 | EuroVelo rebuilt from OSM route relations (DT-029, CH-021), 13-event sportive and gran fondo layer with field sizes (DT-030, CH-022), English Wikipedia cycling census (DT-031, CH-023); LR-004 and LR-007 status restated | The owner asked for sportive and gran fondo routes and fields, the EuroVelo network, and every cycling topic on Wikipedia as graphs rather than tables | CR-018, SRC-018–020 |
| 29 | 2026-12-08 | Team sponsors from Wikidata: DT-028 (122 dated statements, 54 team items), CH-019 sponsors per team and CH-020 arrivals and departures; SRC-017 registered | The owner asked how many sponsors a team carries and how it fluctuates; the structured statements carry dates, so a season needs no guess | CR-017, DT-028 |
| 28 | 2026-12-08 | Loss register LR-001–LR-011 written after checking the three archive branches; NC-004 closure restated as durability, not recovery | NC-004 closed without anyone recording what was still missing, and the archive branches had never been examined | CR-016 |
| 27 | 2026-12-08 | Gradient census DT-026 over all 8,092 GPX routes, DT-027 join to winners' times, C4 executed as CH-017 and CH-018; catalogue moves to 11 executed / 31 blocked | The owner asked for the gradient to be measured from the GPX trace rather than a published climb total, and the winners' times were already held | CR-016, DT-026/027 |
| 26 | 2026-12-08 | Study A4 executed as CH-016 on a new decade table (DT-025, 36 race-decades from 285 editions), with per-decade p10–p90 and n; catalogue moves to 10 executed / 32 blocked | The Giro and Vuelta speeds that blocked A4 were already held after CH-015; the distribution was the remaining drawing task | CR-015, DT-025 |
| 25 | 2026-12-08 | Truth pass: two-chain chart registry (CH-015), axis titles on every chart with gate rule 16, catalogue counts read by rule 15, generated charts-by-branch table, map zoom and raster-bin copy corrected, 1912 Giro note written, stale §23/§27/§28/STATUS figures reconciled | The plan and the shipped pages still described a smaller site than the files held, and a chart with two sources could not record both | NC-007 |
| 22.1 | 2026-12-08 | CH-005 gained a 35-team season-by-season timeline; share chart rebuilt as equal men/women panels with both axes labelled; `docs/data/jersey-colour-sources.md` records the candidate sources for extending the record | The record is per team-season, so a team's colour history was computable and unshown; the panels were unequal and axes unlabelled | CR-014 |
| 22 | 2026-12-08 | CH-005 rebuilt on DT-019 (284 team-seasons, 12 families, sourced vs editorial); /races/ split into a branch landing plus /races/all/; /map/ on OSM and OpenTopoMap with zoom and race colours; the eight §3 branches published as pages; chart figures take the viewport | The colour chart hid seven of thirteen colours and read as a trend over 7–15 teams; the race index was 34,442 px tall; the map had no basemap; §3 existed only as a plan | CR-014 |
| 21 | 2026-12-08 | R3's race and edition pages built — 1,739 race pages and 8,094 edition pages, each drawing the line `DT-017` measured rather than the 203-route sample's; `verify_race_pages.py` PASS and `qms-check` rule 14 added; layout defects found by rendering and fixed | The R2 clause belonged to pages that did not exist, and the geometry for it could be computed from the deposit rather than waited for | CR-013, DT-017, DT-018 |
| 20 | 2026-12-08 | R3 started: the 8,092-route census (`DT-016`, 0 unreadable, 377 s) and the first two page families, `/atlas/` and `/map/`, which build and were rendered and inspected | R3 had been deferred as "blocked"; the census was compute, not data, so the deferral was wrong for two of its five families | CR-012, DT-016 |
| 19 | 2026-12-08 | A3 (CH-010) and C5 (CH-011) executed — the last two rows the catalogue called executable; GR-017 gained re-derivation of every table whose inputs drift, with the whole chain reproduced byte-for-byte; DT-003/007/008 gained manifests, which exposed a wrong registered hash on DT-008; R3 examined family by family and blocked on two families' missing data | "Executable now" is a promise the plan kept making; leaving it open would have been the same assertion-without-evidence the register exists to stop | CR-011, DT-014, DT-015 |
| 18 | 2026-12-08 | CH-008 career survival and CH-009 route profiles; R1 and the R2 pipeline; refresh runner and workflow; catalogue reconciled from 43 to 42 with a per-row prerequisite matrix; CH-006, CH-007 and CH-009 visually inspected and fixed; GR-020 recorded from a 390 px measurement | The remaining work was either executable or blocked, and nobody had said which row was which | CR-010, DT-011/012/013, `docs/analysis/catalogue-status.md` |
| 17 | 2026-12-08 | Remote established and pushed; GR-001 and NC-004 closed after a fresh-clone rebuild | A pass that cannot be cloned is not durable, which is exactly what NC-004 recorded | CR-009, NC-004, CA-004 |
| 16 | 2026-12-08 | GR-008 model, GR-015 decision, GR-018 and GR-019 closed; CH-006 and CH-007; §25 citation route recorded | Every remaining gap was blocked on the network or a remote, so the local ones were closed rather than restated | CR-008, SRC-011/012, DT-009/010 |
| 15 | 2026-12-08 | §30 usage basis; PR-001 rewritten; register gains `usage_basis`; GR-019 | Class was doing double duty as permission, so only open licences could be used and the academic literature was excluded | PR-001, R2 |
| 14 | 2026-12-08 | §25 placements held 2010–2020; `DS-006` registered and derived; GR-007 closed | The owner named the deposit; a fetch is only real when it is hashed, registered and derived | DS-006, DT-007/008 |
| 13 | 2026-12-08 | §29 refresh grades and the monthly discovery sweep; PR-008; gate rule 13; GR-017–018 | Nothing kept the site current: the data date was printed but nothing acted on it | QO-11–13, RISK-D06/D07 |
| 12 | 2026-12-08 | Gate rule 12; GR-016 recorded from a rendered-page review | Shipping CH-004 and CH-005 exposed copy and layout defects that a passing build could not see | NC-006, CA-007 |
| 11 | 2026-12-07 | GR-003/004/005/010/011 closed; two charts published; §11 editorial-fill rule | Gap closure after AUD-004 | AUD-004, CR-007 |
| 10.1 | 2026-12-07 | §27 figures generated; GR-013–015 added after AUD-004 | AUD-004 found three wrong counts and three missing gaps | AUD-004 |
| 10 | 2026-12-07 | §27 status by branch, §28 gap register | The plan described intent; nothing stated what is actually held | CR-006, AUD-004 |
| 9 | 2026-12-07 | §26 kit image archive: store the file, not just the hex | Primary colour alone cannot answer a secondary-colour question | CR-005 |
| 8 | 2026-12-07 | Kit Index branch §24, results and physiology datasets §25 | Owner supplied the kit encyclopedia | CR-004, AUD-003 |
| 7 | 2026-12-07 | Restoration programme §21, durability §22, analysis catalogue §23, PR-007, route-geometry gate | Prior build lost uncommitted | CR-003, AUD-002 |
| 6 | 2026-12-07 | QMS §20, release gate §15, design inputs §9, Q phases §14 | AUD-001 | CR-002 |
| 5 | 2026-12-07 | The Soup, race-data audit, sportives, as-ran distance rule | Distance discrepancy | NC-001 |
| 4 | 2026-12-07 | Sourcing doctrine, cyclotourism placement, Study template | Source research | — |
| 3 | — | Branch merge 13 → 8, topic map | Chat only, never committed | — |
| 2 | — | Chart-first plan with audit fixes | Initial drafting | — |

---

## 0. What this is

A cycling site modelled on hashiri.ai, but for bikes: every major topic of cycling, treated as a question with data behind it. Not a Wikipedia mirror, not a geometry catalogue, not a race-results site. A **reference handbook of everything about cycling, analysed** — and, later, analysed *across* topics.

Three commitments define it:

1. **Charts are the default.** Every public answer is a chart with axes, units, n, source, licence and a method line.
2. **Sources are official, open, or origin.** Government, regulator, governing body, open licence, or the manufacturer/organiser's own release. Never a competitor's scraped database.
3. **Every claim is reproducible.** A committed derived table, a script, a hash, and a stated falsifier.

**The quality policy (QMS-POL-001)**, which governs everything below and is published at `/about/`:

> Every number we publish is traceable to a licensed source and a reproducible method. Where the evidence is weak, we say so in the same place we say the number. When we are wrong, we correct it in public, record why it happened, and change the process so that it cannot recur silently. We publish the results we did not want as readily as the ones we did.

---

## 1. The rule (carried from v2, unchanged)

**Charts are the default.** Raw data grids and spreadsheet dumps are out.

This is chart-first, not table-blind. Three exceptions, all narrow:

1. **Accessible values** — every chart has a text alternative naming key values and trends, plus keyboard-inspectable points. `aria-label` alone is not enough.
2. **Calculator outputs** — the number in and the number out are results, always visible.
3. **Compact disclosure** — a collapsed "values" list where exact comparison matters. Not a raw export, not the default.

CSV downloads stay available but are not the accessibility story.

---

## 2. Audience and release 1

**Primary reader:** the data-curious road cyclist — amateur racer or fan who wants to understand performance. Coaches, journalists and students are served by the same pages; they don't set the depth.

**Release 1: one domain, three charts.** Race history is the only domain where held data supports the whole promise end to end:

1. Winning speed vs year — has it plateaued?
2. Age–performance curves — when do riders peak?
3. Career survival — how long does a pro career last?

All three share a source family (results + rider register), one cleaning pipeline and one chart idiom. Everything else waits until these are correct, cited, accessible and explained.

**Go/no-go gate:** if the three charts cannot be supported by consistent fields, a republishable licence and a documented inclusion rule, the release changes domain rather than shipping a weak chart.

---

## 3. The handbook: 8 branches

Thirteen thin branches were merged into eight that each carry a real dataset and a real question.

| # | Branch | Covers | Anchor datasets |
|---|---|---|---|
| 1 | **Machine** | The bicycle: types, frames and materials, components, wheels/tyres, gearing, brakes, geometry, fit, maintenance, e-bikes | Bike Book, Bike Archive, BIKED, Monash parked bikes, manufacturer press specs |
| 2 | **Kit** | Apparel, helmets, shoes, eyewear, visibility, protective standards | Monash measurements, CPSC/EU Safety Gate recalls, press-centre specs, aero-clothing tests |
| 3 | **Rider** | Physiology, training, nutrition, psychology, aging, women's physiology, para-athletes | GoldenCheetah, TT/lab test sets, MMASH, NHANES, Active Lives |
| 4 | **Racing & events** | Disciplines; UCI racing; **mass participation** — gran fondos, cyclosportives, audax/randonnée, charity rides | Wikidata, UCI results, Tour tables, PBP/RUSA palmarès |
| 5 | **Places, routes & touring** | Infrastructure, transport, terrain, weather, climate, air quality, **cyclotourism**, bike-share | EuroVelo GPX, OSM, DEM, Open-Meteo, OpenAQ, Census, GBFS, Eco-Counter |
| 6 | **Safety, law & harm** | Crashes, injuries, helmet law, access, liability, race safety, sanctions and governance | STATS19, FARS, CARE, IRTAD, NEISS, WADA counts |
| 7 | **Culture & history** | History of the bicycle and racing, icons, media, fandom, language, art | Ngrams, Wikimedia pageviews, Smithsonian CC0, Library of Congress |
| 8 | **Economy & industry** | Market size, trade, manufacturing, team budgets, sponsorship, tourism value | UN Comtrade, Eurostat, OEC, company reports, EuroVelo Data Hub |

**Four cross-cutting layers** run through all eight instead of being branches:

- **Evidence** — the 100 study pages, ~10–12 per branch, rendered on the branch page.
- **Data** — dataset cards and the register.
- **Tools** — calculators, living on the branch they belong to.
- **Fun** — "absurd but true", the humour lane (§12).

**Leaf template**, identical on every branch page:

1. Overview (Wikipedia-level, ≤10 cited claims)
2. Key numbers (≥1 chart)
3. Datasets (cards: coverage, licence, class, limits)
4. Evidence (studies)
5. Where the data fails
6. Absurd but true

Each leaf carries one status: `chart` · `tool` · `study` · `explainer` · `blocked`. ~16 leaves per branch ≈ **125 leaves**.

---

## 4. Appendix A — the 13 → 8 merge (lossless check)

| New | Absorbs | Why |
|---|---|---|
| Machine | bicycle · geometry/fit · parts/equipment | One object, one data family. Splitting it produced three thin pages and three copies of the same dataset card. |
| Kit | apparel/kit | Different sources (helmet standards, aero clothing, colour/sponsor) and different questions (protection, visibility). Kept. |
| Rider | rider | Unchanged — densest data branch. |
| Racing & events | disciplines · racing | Formats *are* the disciplines; same results datasets, same survival/age methods. |
| Places, routes & touring | infrastructure/transport · geography/environment · cyclotourism | All geospatial, one projection/basemap pipeline, one weather join. |
| Safety, law & harm | safety/crashes · law/policy · doping governance | One harm dataset family and one regulatory framing. Population *health benefit* moves to Places. |
| Culture & history | culture/history | Unchanged. Where the free, delightful data lives. |
| Economy & industry | economy/industry | Unchanged. Trade data gives it real numbers. |

Every one of the 13 appears in exactly one row. The 8 must also cover every top-level section of Wikipedia's *Outline of cycling*; a leaf with no home is a merge bug.

---

## 5. Wikipedia depth rule

Wikipedia is the **index and coverage check**, not the content.

- One overview per branch, 800–1,200 words, seeded from the Outline and its linked articles.
- **At most 10 cited claims**, never more than two clicks from the outline.
- No prose import (CC BY-SA, and encyclopedic register is the thing we're not building).
- The add-value is the chart, the dataset card and "where the data fails" — Wikipedia has none of those.
- Coverage assertion: a topic in the Outline with no leaf is a hole to fix before the branch ships.

---

## 6. Where cyclotourism and mass participation live

The seam: **routes you can ride** vs **events you enter**.

- **Places, routes & touring (branch 5)** — EuroVelo, national networks (Sustrans NCN, Fietsersbond), bikepacking routes, tourism economics, bike-share, mode share. Route *geometry* and *destination* data.
- **Racing & events (branch 4)** — UCI racing plus a **mass-participation event class**: gran fondos, cyclosportives, audax/randonnée, charity rides, bikepacking races. Finisher distributions, DNF rates, entry fees, age structure.

Both lanes have official sources, which is why they earn their place.

**Cyclotourism is a gift.** EuroVelo GPX tracks went **ODbL in December 2024** — free to share, adapt and build on, with attribution and share-alike. Tracks are split into ~50 km sections, each carrying its **development status** (certified / signed / national standard / under development / planned). The EuroVelo Data Hub publishes 92,500 km of network, 60% (55,300 km) developed, €44 bn/year cycling-tourism impact, a usage barometer from 546 Eco-Counters (+0.5% traffic, 2024), and an annual digital statistics report. Route geometry, development status and tourism value, all from the governing body, all openly licensed.

**Mass participation:** the Audax Club Parisien publishes the full **Paris–Brest–Paris palmarès, 1891–2023, 54,500+ entries**, with finish times and explicit `AB` / `HD` / `NH` statuses (abandon, over time limit, non-homologated), plus bike type (standard, tandem, tricycle, MTB). ACP states the rankings are public. RUSA republishes national subsets with rates: 2023 US — 457 registrants, 285 finishers, 131 DNF, 2 DQ, 12 OTL, 27 DNS → 66.3% finish rate. A 130-year ultra-endurance event with DNF codes and bike types is the best survival dataset in cycling.

Gran fondo results are patchier: organisers publish via timing services (ChronoRace, RaceTime, MyLaps) under varying terms, so per-event permission, Class C/D.

---

## 7. Sourcing doctrine

### 7.1 The origin rule

Go to the **origin** (manufacturer spec page or press centre, organiser media kit, statistical agency) or a **properly licensed open set**. Never re-scrape a competitor's database. 99spokes is legally clean because it scrapes brands directly; scraping Geometry Geeks is not.

### 7.2 Source classes

| Class | What it is | Examples | Publishable |
|---|---|---|---|
| **A — Open licence** | CC0 / PD / CC BY / CC BY-SA / ODbL | Bike Book, EuroVelo GPX, OSM, Natural Earth, Open-Meteo, Wikidata, Monash | Derived data + charts, attributed (share-alike where required) |
| **B — Official / statutory** | Government, regulator, governing body, statistical agency | STATS19, FARS, Census/ACS, Eurostat, UN Comtrade, UCI, WADA, Eco-Counter | Charts and quoted figures, cited; FOI/EIR escalation when a table is missing |
| **C — Press / editorial** | Manufacturer press centres, organiser media kits, team kits | Brand press centres, team press kits | Numeric facts + credited images in editorial context; no bulk image mirroring; no advertising use |
| **D — Restricted / derive-only** | Terms allow use, not redistribution | Strava Metro, ProCyclingStats, 99spokes API, Geometry Geeks | Charts only, no raw rows, no CSV of their data; enrich only with written permission |
| **E — Blocked** | No licence, ToS forbids, personal-data risk | Scraped aggregator DBs, rider health inference, salary estimates | Nothing |

Every register row gets exactly one class, and the class decides the output.

### 7.3 What the aggregators did (evidence for the doctrine)

| Site | Method | Position | Usable |
|---|---|---|---|
| 99spokes | Own automated scrapers on brand sites, daily; ~143,600 bikes across ~510 brands; sells API/subscription | Proprietary | No — but confirms origin is manufacturer sites |
| Geometry Geeks | Crowd-contributed ("anyone can add a bike"); paid advanced search | Terms forbid scraping | No |
| Bike Book (Bike Index) | Nonprofit, open JSON schema, ~67,360 bikes, open API | **CC BY-SA 4.0**, commercial OK, share-alike | **Yes — primary open source** |
| Bike Archive | Independent reference, free read-only API incl. commercial with credit; links out to manufacturer docs | Free with credit; no doc mirroring | Yes, as spec/standards join |
| BIKED | 4,500 parametric BikeCAD designs | MIT | Yes — design space, not market |
| dorianprill/dataset-bicycle-geometry | MIT code scraping geometrics.mtb-news.de, 30 columns, MTB-heavy | Code MIT; data belongs to source | Code yes; data derive-only |
| bike-stats.de | 47,535 geometries, MTB/road/gravel | Terms, no bulk | No bulk |

### 7.4 Geometry as feedstock, never a catalogue

Hard constraints:

- **Never build:** per-bike pages, size-chart browser, comparison tool, or a mirrored brand catalogue.
- **Only build:** aggregate charts — stack–reach by category, geometry drift 2010→2025, trail/wheelbase distributions, "does the market fit the population?" (ANSUR II anthropometry join).
- **Bounded harvest:** ~8–10 brands × road/gravel/MTB × 5 model years, cap **2,000 models**; numeric facts only; one source URL per row; robots.txt respected; rate-limited; derived table committed; raw HTML never committed.
- **Selection bias named in every caption:** geometry dumps over-represent brands that publish geometry and categories that obsess over it (MTB). Any "the industry moved toward X" claim carries that limit.

**First measurement question:** Bike Book's schema must be checked for non-null stack/reach on ingest. If geometry coverage is thin, the stack–reach work falls back to BIKED plus the bounded harvest — it does not get quietly dropped.

### 7.5 Press centres: what they actually grant

Brand press terms (KTM, Stromer and similar) grant free, non-exclusive use of **their material** for reporting and editorial, with credit, no alteration, and no advertising use. That covers their images and copy, not their catalogue. So: harvest **numbers** as facts, cite the page, never mirror the photo library, never use it in promotional framing.

---

## 8. Register by branch

| Branch | Class A/B anchors | Class C/D | First charts |
|---|---|---|---|
| Machine | Bike Book (CC BY-SA), Bike Archive, BIKED, Monash (CC BY-SA) | press specs (C), bike-stats (D) | stack–reach by category; geometry drift; price–mass |
| Kit | Monash measurements, CPSC/EU Safety Gate recalls | press specs (C), aero tests (C) | weight by category; recall patterns |
| Rider | GoldenCheetah, TT/tests (Zenodo, Mendeley), MMASH, NHANES, Active Lives | — | power–duration; durability; age curves |
| Racing & events | Wikidata, UCI results, PBP/RUSA palmarès, Tour tables | PCS (D), gran fondo timing (D) | speed trend; career survival; PBP finish survival |
| Places, routes & touring | EuroVelo GPX (ODbL), OSM, DEM, Open-Meteo, OpenAQ, Census, GBFS, Eco-Counter | Strava Metro (D) | network km vs development status; tourism value; infra vs mode share |
| Safety, law & harm | STATS19 (OGL), FARS (PD), CARE, IRTAD, NEISS, WADA counts | — | casualties per billion km; crash typology; sanction counts |
| Culture & history | Ngrams, Wikimedia pageviews, Smithsonian CC0, LoC | — | word adoption curve; attention spikes |
| Economy & industry | UN Comtrade 8712/8714, Eurostat Comext, OEC, company reports, EuroVelo tourism | — | trade flows; price index; concentration |

### 8.1 Sources added in v5

| Source | Class | Licence | Use |
|---|---|---|---|
| Cycling Analytics Data Sets (Figshare `10.6084/m9.figshare.24566542`) | A | CC BY 4.0 | 2017–23 pro results joined to GPX course geometry — the modern-era backbone |
| ASO / RCS / Unipublic route pages | B/C | Facts, editorial | Stage dates, start/finish, planned distance, profiles |
| UCI Gran Fondo World Series communiqués | B | Official results | Gran fondo age-category results, DNF counts, fees |
| Gran Fondo National Series (US) | C | Organiser | Sportive longitudinal series, 2013– |
| La Flamme Rouge | D | Permission | Course geometry outside 2017–23 |
| cyclingstage.com GPX | D | Personal use only | Private verification; never redistributed |
| Open-Meteo · Copernicus DEM | A | CC BY 4.0 / open | Weather and elevation joins by date and start town |

Full register with per-source URL, licence, retrieval date and hash lives in `data/register.csv`; phase 1 ingest notes are in `docs/data/phase1-ingest.md`.

---

## 9. The Study page template

One study per page. Astro content collection `studies`, rendered by a `<Study>` layout so nothing ships half-formed.

### 9.0 Design inputs (8.3)

Before a study or chart is produced, five inputs are recorded. No inputs, no output — this is the clause most web projects skip.

1. **Question** — one sentence, in the reader's words.
2. **Audience** — who must be able to repeat the finding.
3. **Source class and licence** — from `data/register.csv`, with the redistribution right stated.
4. **n and unit** — what one row is, and how many there are.
5. **Acceptance criteria and falsifier** — what result would make the study fail, written *before* the result is seen.

Design review is the release gate (§15); design verification is the feasibility gate (§13); design validation is the comprehension test (QO-8).

### 9.1 Front matter (machine-checked)

```yaml
title:        # the finding, not the topic
standfirst:   # one sentence a reader could repeat
date:         # publication
updated:
branch:       # one of the 8
tags: []
status:       # draft | reviewed | blocked
n:            # sample size
unit:         # what one row is (rider-race, edition, trip, model)
data:         # [{name, url, licence, class: A|B|C|D, retrieved, hash}]
method_type:  # descriptive | regression | survival | crossover | meta
falsifier:    # what result would have changed the conclusion
reproduce:    # script path + derived table
```

### 9.2 Sections, in order, all required

1. **Introduction** — the topic in ~150 words, cited.
2. **Why this matters** — why a reader should care.
3. **Aim** — the single question.
4. **Hypothesis** — stated before the result, with direction.
5. **Data sources** — dataset cards inline: class, licence, coverage, missingness, what it cannot answer.
6. **Method** — cleaning, inclusion rule, model, uncertainty measure, pre-registered choices (how speed/age computed, exclusions, multiplicity).
7. **Results** — **must contain a chart**; caption carries n, source, licence, method. A values disclosure is the only table allowed.
8. **Discussion** — mechanism, competing explanations, comparison with published work.
9. **Limitations** — named, not hedged: selection bias, denominators, measurement error.
10. **Conclusion** — one paragraph, no new claims.
11. **References** — DOI or stable URL for every claim; publisher copyright respected.
12. **Reproduce** — script, input hash, derived table.

### 9.3 The rule that makes it scientific

**Hypothesis and falsifier are written before Results, and a study that fails its falsifier still ships — with the failure in the title.** A handbook that only publishes confirmations is a brochure.

---

## 10. Crossover programme

Run in phase 4. Each crossover gets a card: question, datasets, **join key**, n, the confounder that could fake it, and one falsifier.

| # | Crossover | Join key | Caveat |
|---|---|---|---|
| 1 | Weather × stage results | race + date + start hour | course microclimate ≠ grid cell |
| 2 | Geometry × anthropometry (ANSUR II) | stack/reach percentiles vs stature/inseam | market sample ≠ population |
| 3 | Bike-share trips × cycleway density × rain | station coords → OSM buffer; hour → weather | trip purpose unobserved |
| 4 | Mode share × cycleway km × deaths per billion km | country/city-year | exposure denominators estimated |
| 5 | Bike price/mass × race results | team bike model → results | team budget confounds |
| 6 | PBP finisher survival × bike type × age | rider-edition | self-selection into events |
| 7 | EuroVelo development status × tourism value | route/country-year | tourism attribution |
| 8 | Pageviews × race calendar | article × date | attention ≠ importance (fun tier) |
| 9 | Ngrams × adoption dates | term × year | corpus bias |
| 10 | Trade flows × winner nationality | country-year | spurious-correlation exploration only |

Order: 1 → 3 → 4 → 6 (real answers, shared pipeline), then 2, 5, then 7–10. Crossover cards ship even when the answer is "confounded, here's why" — that *is* the analysis.

---

## 11. Chart grammar (from v2)

- One question per chart. Title is the finding; subtitle the question.
- Both axes labelled with units. No exceptions.
- n, source, licence, method and data date in the caption.
- Uncertainty stated **and named** — 95% CI, posterior interval, Kaplan–Meier band and IQR are not interchangeable.
- One unit per y-axis; related variables in aligned small multiples, never dual axis.
- Colour semantic, colour-blind safe, consistent site-wide.
- Annotation layer for structural breaks, rule changes, missing years, outliers.
- A "why" panel: mechanism, competing explanations, what would falsify the reading.
- Every trend/model claim names its baseline; descriptive charts name their reference group or era.
- **Sourced and unsourced data never share a fill.** A value with a source key is drawn solid; a value without one is drawn dotted or hatched and labelled editorial in the caption. If a chart mixes the two, the distinction is drawn, not described.
- Responsive; never stretch a map or distort an axis; hover is never the only way to read a value.

Components: `ChartFrame`, `Scatter`, `Line`, `Bar`, `Ridgeline`, `ECDF`, `Survival`, `Forest`, `Heatmap`, `SmallMultiples`, `Map`, `Profile`.

**Statistics rendered as charts:** Spearman → scatter with monotonic fit (ρ, CI, n, BH correction in caption); correlation matrix → clustered heatmap; groups → dot/box/violin with points; regression → fitted curve with CI or marginal effects; logistic → ROC with calibration inset; survival → KM with number-at-risk; Cox → forest; distributions → ECDF/ridgeline; agreement → Bland–Altman; dose–response → 4PL.

---

## 12. Absurd but true

Small cards per branch, held to the same standard as charts: **true, sourced, and the joke is in the framing, never in the number.** A made-up funny statistic would sink the handbook's credibility.

From held data alone: slowest Tour (1924, 23.97 km/h) is 55% of the fastest (2026, 43.89) — the fastest edition is 83% quicker; youngest winner 19 (Cornet, 1904), oldest 36 (Lambot, 1922); mean winner age 27.66 across 98 editions. **Rev 65:** one card now sits on each of the eight branches (`src/lib/branches.ts`, rendered on `/branches/<branch>/`), each from a published chart: frame material (CH-045), kit-deal survival (CH-004), breathing rate (CH-088), Tour speed (CH-001), steepest kilometre (CH-011), the other vehicle (CH-035), word history (CH-040, from the seven-term Ngram set that includes velocipede and bicycle) and Tour prize money (CH-062). Price-per-gram and bikes-per-person by country remain ideas, not catalogue studies.

---

## 13. Feasibility gate

Before a chart is approved, its record states: exact source and stable ID; permission to republish data and derived results; unit of observation; inclusion/exclusion rules; coverage, missingness and selection bias; that the required fields exist; one example derived table and its lineage; refresh/correction route. **A missing field or unverified licence blocks the chart.**

---

## 14. Phases

### Phase 0 findings — Tour QC (done)

- 98 rows, 1903–2026. Speed recomputed as distance ÷ time matches the stored value on **every row**; no missing ages. Gaps are the documented ones: 1905–12 (points era), 1915 / 1940 / 1946 (wars), 1999–2005 (no winner).
- **Rule established: distance is as-ran.** The summary table mixes planned route distance with as-ran finishing time. A speed built from a planned denominator and a raced clock is incoherent, and the error is big enough to reorder the record.
- **2025 was wrong and is corrected.** The summary table gave 3,320 km, the planned route. The as-ran total is **3,301.9 km** — stage 19 was modified the day before it ran. Speed falls from 43.68 to **43.44 km/h**.
- **2026 was right, and the reason matters.** The as-ran total really is **3,245 km**, because the planned 3,320.7 km route was cut twice mid-race: stage 9 by 30.9 km (heatwave) and stage 21 by 43.8 km (wildfire security redeployment) — 74.7 km in total. Against 73h 56′ 26″ that gives **43.89 km/h**, so the fastest-ever reading survives, but only because the denominator is as-ran.
- Steps that size are normal in the record: 1980→81 +3.82 km/h, 1926→27 +3.16, 1957→58 +2.52, 1997→98 +2.44.
- **Consequence for the chart:** 2026 is 253 km shorter than 2024, so distance is a covariate and every mid-race route modification is annotated. Speed is never plotted alone, and every row now carries `distance_basis`, `distance_source` and `distance_note`.

| Phase | Work | Done when | State |
|---|---|---|---|
| **0. QC + gate** | ~~Tour QC~~ (done, distance basis fixed); measure Bike Book geometry coverage; classify every register row A–E | Coverage measured; classes assigned | done |
| **1. Tour, three charts** | Speed vs year, age–performance, career survival end to end | Finding and limitation are printed; licence verified; automated accessibility checks pass | done — keyboard, screen-reader and comprehension checks deferred (LIM-011) |
| **2. Handbook spine** | 8 branch pages on the Study template; cyclotourism and mass-participation lanes live | Every leaf has a status; no empty branch page | done |
| **3. Data scour** | Per branch, per class: open first, official second, press third, permissions fourth. Geometry harvest capped at 2,000 models | Register complete; 3–5 gated charts per branch | done |
| **4. Crossovers** | Cards 1–10 in the stated order | Each card has join key, n, caveat, falsifier | done for executed studies; remaining cards are blocked/deferred in §31 with written dispositions in §23 (`docs/analysis/catalogue-status.md`) |
| **4a. The Soup** | Pre-registered all-pairs rank screen (§16) | Dictionary frozen before the run; FDR and permutation null reported; nulls published | done |
| **5. Maps & tools** | Stage explorer (all stages filterable), calculators | Aspect preserved N–S and E–W; known-number checks pass | done |
| **6. Evidence** | 100 study pages distributed across branches | Citations resolve; no raw tables | done as executed: 29 studies charted, 0 executable, 13 written dispositions; 100-page target retired |
| **7. Models** | CP/W′, GAM/Cox, GBM — only where n is sufficient | Baseline beaten or not shipped | deferred — no release-1 chart depends on it; owner choice in §31 |
| **Q0. QMS foundation** | Manual, policy, scope, process map, document control, ID scheme, register schema | `qms-check` runs and passes rules 1–4, 6 | done |
| **Q1. Controls** | Risk register, objectives, NC/CR logs, release gate | First audit recorded | done |
| **Q2. First audit** | AUD-002 against the release gate and traceability chain | No major finding open | done |
| **Q3. Review** | Metrics, comprehension test, MR-001 | Objectives vs targets recorded, decisions minuted | open in full — comprehension test (LIM-011) and owner MR-001 completion (LIM-015); LIM-016 acceptance recorded in MR-001 (2026-12-19); inputs ready (§31) |

**K3 is closed as an exclusion, not left open.** The kit-deal table has 24 team lineages; the UCI road results give 864 non-empty winning-team strings. After normalisation, 4 of the 24 lineages match exactly and 7 reach Jaccard 0.6; the results stop at 2020 while deals run to 2027. A per-season team-id crosswalk would be needed. The measurement and decision are in [`docs/analysis/k3-decision.md`](docs/analysis/k3-decision.md) and [`scripts/k3_match.py`](scripts/k3_match.py).

Sensitive charts stay deferred as in v2: doping "caught vs not", VO₂ max validation, readiness/health estimates, price-per-performance, aero-per-euro, heat premium — each remains deferred; the owner choice to keep the deferral or commission a sourced study is in §31.

---

## 15. Acceptance — the release gate (8.6)

Passing this list produces a `PG` record with the site version, data version and signing role. **A bullet is not evidence; the record is.** The machine-checkable subset is enforced by `scripts/qms-check.mjs` and blocks the build.

- No public page renders a raw data table as its primary output.
- Every chart has labelled axes, units, n, source, licence and a method line.
- Every map preserves aspect ratio, checked north–south and east–west.
- Every trend/model chart names a baseline and an uncertainty measure.
- Key values are keyboard-inspectable and screen-reader readable; someone has tested it.
- Mobile charts are readable without hover.
- A first-time reader can explain each release chart's finding and one limitation.
- Licences and source links are verified, not merely present.
- Every published study passes the template check: no empty section, hypothesis before results, falsifier present.
- No page exposes per-model geometry; the harvest stays under cap and commits derived rows only.
- Every Class C image carries credit and sits in editorial context; every Class D chart names the restriction.
- Each chart has a documented refresh or correction route.
- No chart ships without a "why" paragraph.
- Old running routes are gone; cycling tools compute correct values in the browser.
- Every race distance records its basis (`as_ran` vs `as_reported`) and its source; no speed ships on a planned denominator.
- The Soup's variable dictionary is committed before the run, and the results page publishes the nulls alongside the hits.
- Every build pass ends with a commit and a push (`PR-007`); a pass that ends with a dirty tree or no remote fails the gate rather than being reported as done.
- Every plotted route carries `geometry_source` (`official` | `community` | `reconstructed`) and its drawn line stays within **0.40 km median / 0.71 km max** of its own source trace.
- Distance and ascent are identical for a given route wherever it appears; the pages are tested against each other, not reviewed by eye.

**Gate record.** Release: `PG-002` (blocked, not signed) · site version: `pending` · data version: `pending` · `qms-check`: pass (0 warnings) · audit: `pending` (`AUD-010` covers 74; 90-chart sample in §31) · signed: `pending` (role / date). See §31 and LIM-018.

---

## 20. Quality management system

The full system is in [`qms/`](qms/README.md); this section is the plan's summary of it and the only place a reader needs to start.

**Status.** The basis is ISO 9001:2015 for quality, ISO/IEC 20889:2018 for de-identification vocabulary and techniques, ISO/IEC 29100:2011 for privacy principles, and a proportionate subset of ISO/IEC 27001:2022 Annex A controls. **Aligned, not certified.** Certification requires an accredited body, an external audit and a period of records.

**Documents.** `QMS-POL-001` policy · `QMS-MAN-001` manual (scope, context, process map, roles, clause map, records) · `QMS-PR-001…008` procedures · `QMS-DOC-001` this plan · `QMS-REG-001` risk register · `QMS-OBJ-001` objectives · `QMS-IMS-000…005` the IMS index, de-identification policy, statement of applicability, audit checklist, data inventory and privacy risk assessment.

**Processes.** P1 source qualification · P2 retrieval · P3 derivation · P4 production · P5 release · P6 correction · P7 de-identification and privacy review. Support: S1 documents, S2 competence, S3 audit, S4 management review.

**Roles.** Quality Owner, Data Steward, Methods Reviewer, Editorial Reviewer, Publisher, Auditor, Privacy Owner and Information Security Owner. Sign-off levels: L1 Data, L2 Methods, L3 Editorial.

**De-identification, where personal data applies.** Professional riders are public sporting figures and appear by name for public results. Amateur and club riders never appear by name: each person is replaced by a keyed HMAC-SHA256 identifier, with names, street addresses, licence numbers and photographs removed. Age may be generalised to a band, town to a region, and club kept only where it does not identify. Published groups below the disclosure threshold of 10 are suppressed. The key is held outside the repository, raw files stay in gitignored `data/raw/`, and no photograph of a private person is published. The rules, technique classes and incident steps are in [`qms/ims/deidentification-policy.md`](qms/ims/deidentification-policy.md).

**Traceability.** `SRC → DS → DT → CH → ST → PG`, every link carrying a hash, with a reverse index so a licence change or source revision produces a list of everything to re-check.

**Enforcement.** `scripts/qms-check.mjs` enforces traceability, caption completeness, retrieval hashes, the as-ran distance rule, document ownership, open-NC accountability and the IMS documents. Rule 28 checks the IMS set, the inventory, the risk rows and the site statement. Rules 1–4, 6 and 28 block release.

**Known limitations, stated rather than hidden.** Internal audit is not independent (one human holds most roles; the auditor cannot close its own findings); ISO 9001 regulates process, not truth; the QMS core is capped at six documents because bureaucracy is itself a registered risk (`RISK-Q01`), and the IMS adds only the minimum privacy set; alignment to ISO/IEC 20889, 29100 and 27001 is a design claim, not a certificate; and de-identification lowers risk but does not guarantee anonymity. Every owner or external limit is in [`qms/records/limitations.csv`](qms/records/limitations.csv), with an owner and a trigger.

---

## 16. The Soup — a pre-registered rank screen

**Why it needs governance.** With V variables there are V(V−1)/2 pairs. At 100 variables that is 4,950 tests; at α = 0.05 you expect ~247 false positives from noise alone. An unregistered "test everything" page is a p-hacking machine. The Soup ships on the pre-registration or it does not ship.

| Element | Rule |
|---|---|
| Dictionary | Frozen and committed before the run; every variable carries a mechanism note or an `exploratory` label; no additions after seeing results |
| Unit | Race-edition or event-edition. Rider-race rows are banned for cross-topic pairs — that is pseudo-replication |
| Test | Spearman ρ for every pair; BH-FDR at q = 0.05; 10,000-shuffle permutation null |
| Control | Partial Spearman controlling for year. Without it the Soup rediscovers "the 1970s were different" |
| Tautology filter | No pair sharing a definition (distance × speed, elevation × climbing rate) |
| Replication | Split-half by era (pre-2000 / post-2000); one-half-only pairs get an "unstable" badge |
| Output | Clustered heatmap; top-20 and bottom-20 pairs as charts; a **nulls panel**; "spurious" badge for year-explained pairs |
| Language | Descriptive only. No causal verbs, no individual inference |

### 16.1 Tiers

- **Tier 1, supportable now:** distance, elevation gain, field size, winning speed, DNF rate, winner age, nationality spread, weather, entry fee, finisher rate, age-category shares, EuroVelo development status, cycleway km, mode share, casualties per billion km.
- **Tier 2, needs acquisition:** MSRP, mass, geometry, participation by age.
- **Tier 3, blocked:** purchase microdata, health, doping.

### 16.2 Verdicts on the two proposed pairs

- **Bike price × rider age — no.** It needs purchase microdata carrying both price paid and buyer age. No open dataset has it and there is no honest proxy. Tier 3.
- **Price × weather — no**, and no mechanism to test.
- **Entry fee × age structure of the field — yes.** Fees are published per event and UCI gran fondo results are published by age category, so "do expensive events attract older riders?" is answerable with real data. This is the honest version of the price question, and it is a Tier 1 pair.

---

## 17. Race data status

| Quantity | Status | Legal route |
|---|---|---|
| GC winners 1903–2026 | have | Wikipedia / Wikidata — index only, cross-check the facts |
| Stage results, all grand tours, all years | **no open bulk source** | UGent 2017–23; per-stage facts cited from organiser pages; or a ProCyclingStats licence (Class D) |
| GPX course geometry | partial | UGent (CC BY 4.0) 2017–23; La Flamme Rouge by permission (D); cyclingstage.com (D, never redistributed); OSM reconstruction (A, approximate) |
| Stage weather | have | Open-Meteo by date + start town (CC BY 4.0) |
| Stage elevation | have | Copernicus DEM |
| Women's grand tours | thin | count UGent coverage on ingest; otherwise per-race facts |

**The unlock, verified 2026-12-07.** *Cycling Analytics Data Sets*, Figshare `10.6084/m9.figshare.24566542`, **CC BY 4.0**, 457.56 MB, author Bram Janssens (UGent/imec), posted 2023-11-15. It links professional results 2017–2023 to course geometry and is the only licensed bulk result-plus-course source that exists. Ingest once, derive, never commit the raw 457 MB.

**The provenance chain, and the trap in it.** The deposit's GPX are **scraped from La Flamme Rouge**, 2017–2023, **8,092 races** (arXiv 2410.09055, §2). Our atlas used **945** traces, 854 carrying `vertical_gain_m`. So 945 was our subset, and **the rule that produced 945 from 8,092 is not recorded anywhere** — it died with the uncommitted build (`NC-004`). Consequences:

1. We may use the deposit (CC BY 4.0). We may **not** scrape La Flamme Rouge directly — it publishes no licence. The licensed copy of the same traces is the deposit.
2. The inclusion rule must be written down **before** derivation, and the resulting n published. No figure from the lost build (134,346 km, 1,515,866 m, 945 traces) is restated until it is reproduced under that rule.
3. The deposit's own scope is 2017–2023. Anything before 2017 is organiser- or press-sourced per race, and is labelled as such.

**The distance rule.** Every row records `distance_basis` (`as_ran` | `as_reported`) and `distance_source`. Speed is computed only from an as-ran distance. Mid-race route modifications are annotated because they are large: the 2026 Tour lost 74.7 km to a heatwave and a wildfire redeployment.

---

## 18. Sportives and gran fondos

- **UCI Gran Fondo World Series** — official communiqués, one PDF per event and age category, carrying place, bib, rider, nationality, time, gap, average speed and **explicit starter / finisher / DNF counts**. ~35 qualifiers a year plus the Worlds. Class B.
- **Gran Fondo National Series (US)** — results back to 2013. Class C.
- **Timing providers** — Timing Ready, ChronoRace, MyLaps publish full result PDFs; per-event permission. Class C/D.
- **Randonneuring** — PBP palmarès 1891–2023 and RUSA subsets. Class B.

**Cap:** 3 seasons × ~20 events ≈ **60 event-editions**, enough for age structure, finish rate and fee-versus-field-age. PDF extraction is manual, and the cap is what stops it eating the phase.

---

## 19. Research questions

1. **Geometry cap.** 2,000 models supports a credible "geometry drift" chart. A representative one needs ~10,000+, which means more brands, more manual normalisation, and a licence conversation with Bike Archive. Decide before phase 3.
2. **99spokes.** Their API is the richest spec set in existence. A paid data licence would be Class D and would replace the harvest entirely. Worth one enquiry if budget exists.
3. **Branch count.** Eight is where the merges stop being reasonable. Seven (Kit into Machine) or nine (health split out of Safety) are the alternatives.
4. **PBP as the mass-participation anchor.** Official, 130 years deep, DNF codes. Gran fondos may never match it — confirm that's acceptable before branch 4 leans on it.
5. **ProCyclingStats licence.** A paid licence is the only clean route to complete stage results. One enquiry decides whether branch 4 is 2017–23 or 1903–2026.
6. **As-ran distance before 2000.** Older editions have no mid-race-modification record. Decide whether `as_reported` rows are excluded from the speed trend or flagged and kept.

**Resolution (rev 65).** These six were drafting questions, not catalogue rows, and none is an open item. Item 1: geometry is charted from the held Bike Book data (CH-026, CH-042). Item 2: no paid 99spokes licence is held or used. Item 3: eight branches. Item 4: no PBP-based chart is registered; mass participation uses the 13 hand-checked events in `SRC-019` (`DT-030` holds a field size for 9 of them). Item 5: no ProCyclingStats licence; results come from the held UCI and UGent sources. Item 6: the as-ran distance is stored per edition with `distance_basis`, `distance_source` and `distance_note`.

---

## 21. Restoration programme

The prior 840-page build — atlas, `/map/`, `/gran-fondo/`, `/sportives/`, `/intelligence/`, `pipeline/` — is unrecoverable (`NC-004`). This is a **rebuild to a specification**, not a rollback: there is no commit to return to.

| Phase | Work | Owner | Done when |
|---|---|---|---|
| **R0** | Remote, PR-007, first commit | Publisher | `origin` exists and is up to date; tree clean at end of pass |
| **R1** | Re-acquire the deposit; **write the inclusion rule first** | Data Steward | Manifest row with sha256; `n` stated and published |
| **R2** | Pipeline: distance resampling (1 vertex ≈ 1.2 km, 40–252), distance and ascent from the full trace, compact path encoding | Data Steward | Deviation ≤ 0.40 km median; the 2023 Tour stage 17 edition page prints its registered `DT-003` ascent (5,570 m), with the `DT-017` route value (5,399 m) and the ASO preview (5,100 m) named as a source difference; `/map/` gzip ≤ 1.08 MB |
| **R3** | Pages in dependency order: `/atlas/` → `/map/` → race pages → `/sportives/` → `/gran-fondo/` | Publisher | Each passes the R2 tests; no page recomputes a number its sibling already holds |
| **R4** | Re-curate the human layer: 24 events, first-party dates, measured profiles | Editorial Reviewer | Every row carries `figures_status` and `figures_source`; unreachable rows say so |
| **R5** | Gates | Quality Owner | §15 passes; `PG-002` signed |

**State, 2026-12-18.** R0, R1, R2 and R3 are done. The R2 pipeline passes its tolerance, and `DT-017` earns that tolerance for every one of the 8,092 routes the pages draw. The 2023 Tour stage 17 edition page prints its registered `DT-003` ascent of **5,570 m**; `DT-017` gives **5,399 m** for the drawn route, and the ASO preview gives **5,100 m** (rounded). The old 5,362 m target came from the lost build and is retired by `CR-032`. R3 has five of five families built; `/sportives/` and `/gran-fondo/` are index pages from `DT-030`, not the lost 24-route geometry. R4's lost 24-event layer is not held and has no licensed replacement: it is blocked, and needs an owner decision to close R4 without the lost layer or to supply licensed per-event route files; no engineering task can proceed from held data (§31). R5's automated checks pass; its four human checks wait on a person (`LIM-011`). The board with evidence is [`docs/restoration/STATUS.md`](docs/restoration/STATUS.md), and the hash check is `scripts/verify_deposit.py`.

**Capture-on-sight.** Organiser GPX files rotate annually and the deposit is a 2023 snapshot. Every route file is stored as bytes with its retrieval date; a URL alone is not evidence. Where a file has already been replaced, the profile says which year it describes — or does not exist.

---

## 22. Durability (`NC-004`, `PR-007`)

- **Raw** data lives in `data/raw/` (gitignored) and is registered with a sha256. The mirror set is prepared: four compressed archives in `backups/mirror/` (6,262,364,205 bytes; manifest `data/derived/raw-mirror-manifest.json` with sizes, SHA-256 and tree hash) reconstruct the 83,624-file raw set and were extract-verified by `scripts/build_raw_mirror.py`; `scripts/mirror_raw.py` and `mirror.env.example` upload and verify them through rclone/S3-compatible env vars (Backblaze B2 default). The archives are still on the same volume, so the mirror is not live yet (`LIM-010`); the only remaining owner action is to create a private non-GitHub bucket and add `MIRROR_ENDPOINT`, `MIRROR_BUCKET`, `MIRROR_KEY_ID` and `MIRROR_SECRET` as project secrets, then run `python3 scripts/mirror_raw.py --upload`. The mirror covers held raw data only. The unheld GoldenCheetah timeseries table is an accepted out-of-scope limit for release 1 (`LIM-016`) and is not required for the mirror. A gitignored directory in an ephemeral worktree is a deletion waiting for a restart.
- **Derived** data and code are always committed.
- **Licence separation.** EuroVelo GPX is **ODbL** (open data since October 2024) and carries share-alike. It lives in its own artefact with the attribution string naming the download date, and is never merged into CC BY race geometry.
- **Closure.** `NC-004` closes only when a fresh worktree restores from the remote and rebuilds a chart unaided. Until then it stays open, and the plan says so.

---

## 23. Analysis catalogue — 42 studies

> **Count corrected in rev 18.** This section said 43 and its tables name 42 (41 in the branch rows plus aero-per-euro in the prose). The per-study state and prerequisite are in [`docs/analysis/catalogue-status.md`](docs/analysis/catalogue-status.md): 29 executed, 0 executable from held data, and 13 written dispositions naming the sources, years and URLs searched. The counts are generated from the rows and read by `qms-check` rules 15 and 18, which also refuse any row still described as blocked. Every row below is now closed: a ✅ row has a chart in `data/charts.csv`; a ✍ row has a written disposition.

✅ charted in `data/charts.csv` · ✍ written disposition in `docs/analysis/catalogue-status.md`

| Branch | Studies | Status |
|---|---|---|
| **A. Performance and era** | speed vs year · change-point · distance × elevation · decade distribution · Tour/Giro/Vuelta · monuments over a century | ✅ charted: CH-001, CH-006, CH-010, CH-016, CH-015, CH-069 |
| **B. Careers** | winner age · pro career survival (KM) · reverse survival · DNF hazard · amateur→elite→pro | ✅ charted: CH-002, CH-008, CH-070, CH-086; ✍ B5 |
| **C. Parcours** | elevation profiles · FPCA taxonomy · race embedding · gradient vs speed · steepest kilometre | ✅ charted: CH-009, CH-072, CH-073, CH-017/CH-018, CH-011 |
| **D. Crossovers** | The Soup (FDR, permutation null, partial for year, era split-half) · entry fee × field age · quantile speed law · bike price × rider age | ✅ charted: CH-071; ✍ D2, D3, D4 |
| **E. Money** | prize by race and year · **men vs women prize gap** · prize €/km · **team budgets from filed accounts** · press estimate vs filed accounts · wage bill vs UCI points · salaries | ✅ charted: CH-064, CH-066/CH-067, CH-068, CH-074; ✍ E5, E6, E7 |
| **F. Equipment and kit** | price vs mass · stack–reach · kit colours over time · kit sponsors | ✅ charted: CH-044, CH-026, CH-005; ✍ F4, F5 |
| **G. Safety** | crashes per race-year · severity and DNF cause · casualties per billion km | ✅ charted: CH-029; ✍ G1, G2 |
| **H. Physiology** | power–duration · durability · 20 km TT pacing · respiratory rate | ✅ charted: CH-032, CH-089, CH-090, CH-088 |
| **I. Infrastructure and touring** | EuroVelo development status · cycleway km · destination month-suitability | ✅ charted: CH-028; ✍ I2, I3 |

**Blocked for reasons no crawl fixes:** bike price × rider age (no dataset carries both), rider salaries (none open), aero per euro (no common protocol). Each ships as a named gap, not as a caveat on a weak chart.

**Why the catalogue is in the plan and not in a backlog file.** Three of these (FPCA, embedding, quantile law) each took a full build pass before, and one of them failed outright. A catalogue that hides the cost is how a rebuild gets promised in a week and delivered in a month.

### 23.1 Team finances — budgets are filed, not leaked

A professional team is a company. Where it is registered, it files accounts, and the accounts carry the number every "team budget" article is guessing at.

| Register | Teams reachable | Holds | Class |
|---|---|---|---|
| **UK Companies House** | Ineos Grenadiers (`Tour Racing Ltd`, 04078205) | full accounts: turnover, operating expenses, employees. FY2025: **£47.47 M**, 35 staff, unqualified audit | A/B (public register; OGL to verify) |
| **Belgium NBB — Central Balance Sheet Office** | Lotto (`Captains of Cycling CV`), Intermarché-Wanty (0823091916), Alpecin-Deceuninck, Soudal-linked entities | annual accounts 1999→, **XBRL since 2007, CSV since 2022** — machine-readable | B (free public consultation; redistribution terms to verify) |
| **UCI Road Regulations Part 2** | every WorldTeam / Women's WorldTeam / ProTeam | art. 2.15.092 bank guarantee, 2.15.094 currency, 2.13.081 women's budget + guarantee, 2.16.012 ProTeam minimums | B |
| French / German / Dutch registers | AG2R, Groupama-FDJ, Cofidis, Bora, DSM, Visma | filings exist; small-company exemptions often hide the P&L | B / C |

**What this makes possible, and what it does not.**

- ✅ **Revenue and staff costs by team-year** — the honest measure of "money paid", aggregated, from the filing itself.
- ✅ **Press estimate vs filed accounts** for the same team-year: Tour Magazin put Ineos at €50 M; the filing says £47.47 M. One is a number, the other is a source, and the gap is itself a chart.
- ✅ **Wage bill vs UCI points, wins, and relegation** — the budget-performance question, answered with filed money rather than rumour.
- ⛔ **Individual salaries** — never in a filing, never aggregated. The staff-cost line gives the total; splitting it per rider would be invention.
- ⛔ **Bank guarantee amounts** — art. 2.15.092 requires the instrument but the amount is not published. The regulation proves the mechanism; it does not give the figure.

**Caveats that must ship with the charts.** The legal entity is not always the team (Captains of Cycling CV covered the men's, U23 and women's squads in 2020); the fiscal year is not the season; small companies may file without a P&L (Tour Racing's 2024 filing delivered none, its 2025 filing did); currency differs and needs a dated FX rate; and UAE-, Bahrain- and China-registered teams are simply invisible, which biases any cross-team comparison toward European structures. Coverage is stated per team, never averaged over.

---

## 24. The Kit Index branch — clothing, suppliers, colours

The owner built and supplied **Kit Index**, a sourced encyclopedia of cycling clothing (supplied 2026-12-07; `SRC-009`). It is the missing spine for the equipment/kit branch, and it already contains analyses this project had only planned.

| ID | Section | Content | Our join |
|---|---|---|---|
| **K1** | Brands A–Z | every brand: country, discipline, market, price band, owner, pro team | brand ↔ supplier |
| **K2** | Peloton 2026 | clothing supplier per men's and women's WorldTeam; **254 team–supplier pairs, 57 suppliers** (CyclingFlash) | team-season |
| **K3** | History 2003→ | kit-maker timeline per team lineage, hatched where the start/end year is uncertain | team-season |
| **K4** | Colour of the peloton | dominant jersey colour per team-season, solid = cited kit launch, dotted = editorial | `DT-002` hex palettes |
| **K5** | Money | company revenue, UK RRP + ECB 1 Jul 2026 conversion, shop census 15 Nov 2026 | §23.1 filings |
| **K6** | Concentration | **Kaplan–Meier deal survival**, HHI, Lorenz curve, deal churn | new charts |
| **K7** | Ownership | parent groups, listed companies and tickers | company filings |
| **K8** | Fakes | counterfeit guidance, official brand statements | editorial page |

**Method it already uses, which we adopt:** every figure carries a source and a read date; Wikipedia pageviews as an attention proxy with the traffic decline adjusted for; Google Trends rebased to a reference brand and read in groups of five; shop prices converted at a stated ECB rate. That is the same discipline as `PR-004`, arrived at independently.

**What the export does not contain, and why it matters.** The markdown carries prose, captions and method, but every data table exported empty (`| Team | Clothing |` with no rows; "Every switch, in order" with no rows). The rows live in the artifact application, not in the file. Consequence: K1–K7 cannot be charted from what we hold. `AUD-003` F1, corrective action `CA-006` — a JSON/CSV export is required.

**Why this branch matters beyond kit.** K6 is a survival curve of *sponsorship deals*, not riders — the one survival analysis in this project that has real censoring, because a deal that is running in 2026 has not ended. It can be built the moment the timeline rows exist.

---

## 25. Results and physiology — what is open, what is not

The request was for stage winners, placements, and ride-level data (heart rate, power, respiratory rate, GPX) for professional *and* amateur racing. Status, honestly:

| Source | What it gives | Licence | Status |
|---|---|---|---|
| `DS-003` (UGent deposit) | 769,311 rider-race results, 2017–2023, joined to courses | CC BY 4.0 | ✅ held |
| `DS-006` — UCI race results 2010–2020 (Mendeley `mkzht8948x` V2) | 3,335,389 ranked road placements, 9,749 race-years, 51,736 riders, age/country/team per row; 727 MB | CC BY 4.0 | ✅ **held** — sha256 `9c2e62ff…`, derived to `DT-007`/`DT-008` |
| `tw-cycling-data` | 210,691 rows, 2009–2026, 20 columns, de-identified | CC BY 4.0 | ✅ held — `SRC-050`, `DS-026` (release dataset-v2026.11.06, sha256 verified) |
| `cyclingdata` 0.2.0 | 11,125 stages, 1903–2024, 18 columns, 11 races; stage characteristics only, no rider results | MIT; published stage facts | ✅ held — `SRC-053`, `DS-030`, `DT-108` (copy at `will-ball/cyclingdata`, sha256 verified) |
| UCI Competition API — road 2024–2026 | 2,419 competitions, 26,805 events, 1,367,575 result rows (1,277,471 ranked), 35,382 riders; rank, mark, riderRef, name, team, age, nationality, result, points | official-facts | ✅ held — `SRC-054`, `DS-031`, `DT-109` (per-event API, 0 errors) |
| GoldenCheetah OpenData | 6,613 athletes, 2.6 M activities, power/HR/cadence — **no GPS** | CC0 | manifest, README, athletes, activities, raw_json and timeseries_exceptions held (`DS-022`, `DS-027`, `DT-095`); 46.95 GB timeseries table not held, accepted limit for release 1 (LIM-016); streamed summary `DT-119` holds 31,729 rides >= 3,000 kJ from 2,512,109 activities, and `DT-120` holds the 27,585 complete rides charted as `CH-089` under PR-002 (raw shards deleted after hashing) |
| MMASH | 22 subjects, daily HRV, sleep, mood | ODC ODbL 1.0 | ✅ held — `SRC-051`, `DS-028` (24.6 MB, sha256 verified); small n |
| Sport DB 2.0 | 168 cardiorespiratory datasets, 130 subjects, 11 sports (12 cycling) | CC BY 4.0 | ✅ held — `SRC-052`, `DS-029` (177.8 MB, sha256 verified); ingested to `DT-112` (age 18–60 and binary sex code included) and charted as `CH-088` |
| Wikipedia / Wikidata | winners and GC back to 1903; editions, dates, countries | CC0 / CC BY-SA | ✅ in use |

**Garmin and in-race FIT files: no public source exists.** Garmin does not publish race files, teams do not release them, and Strava Metro is aggregated counts with redistribution restrictions. Saying so is the honest end state; it is recorded here so it is not chased a fourth time.

**Placements before 2010** are the one gap a licence can close. The UCI deposit (`DS-006`) is held and hashed: 3,335,389 ranked road placements 2010–2020, derived into `DT-007` (race-years) and `DT-008` (coverage by year). The UGent corpus (`DS-003`) covers 2017–2023, and the official UCI Competition API (`DS-031`, `DT-109`) adds 2024–2026, so **placements now run 2010–2026** — 2017–2020 from two independent sources, and 2024–2026 from the federation itself. ProCyclingStats remains the only complete route for 1903–2009: Class D, licence enquiry, not a scrape (`GR-015`, decided out of scope on 2026-12-08 — see `docs/data/pre-2010-placements.md`).

**The academic route is now in use, not just documented.** `SRC-011` is El Helou et al. (2010), *Journal of Sports Sciences* 28(7):789–796, DOI `10.1080/02640411003739654`, held on `academic-citation`: two published model estimates — 37.85 km/h for 1960–1992 and 40.26 km/h for 1993–2008 — with no table or figure reproduced. `CH-006` plots the Tour's own recomputed winners against them; the Tour crosses the second plateau, with a 2009–2026 median of 40.56 km/h. This is what `GR-019` asked for: the basis proven by use.

Three things about that deposit are in the data doc and belong here too, because each one changes what a chart may say: **stages are pooled** (there is no stage field, so a grand tour is one race-year summing to five figures), **`ranked_rows` counts finishers, not starters** (no rank means no finish), and **2020 is a COVID year** at half the volume of 2019. Women are 10% of road rows, which is the UCI calendar rather than the dataset. Race names are organiser strings, so the join to `corpus.csv` and `team-registry.csv` is name-level, not an identity assumption. That join is now done as `DT-117` (`data/derived/uci-race-corpus-matches.csv`, 11,983 UCI race units: API 2024–2026 823/2,234 matched — 771 canonical, 9 part exact and 43 token Jaccard ≥ 0.80 — with 1,411 unmatched; 2010–2020 deposit 3,399/9,749 matched, 9 ambiguous, 6,341 unmatched and 1,092 same-season matches of 4,548 eligible 2017–2020 race-years; unmatched and ambiguous stay blank) and `DT-118` (`data/derived/uci-team-registry-matches.csv`, 1,995 distinct team strings: API 45/524 strings and 293,373/875,942 non-empty rows matched, 4 mixed-gender strings / 62,071 rows `ambiguous_gender` and 475 strings unmatched; deposit 10/1,471 strings and 86,856/2,140,141 rows matched, 1,461 strings unmatched), built by `scripts/uci_join.py` from `DT-003`, `DT-007`, `DT-109`, `DS-006`, `DS-031` and `team-registry.csv` (`docs/data/uci-results.md`). The registry contains 72 Kit Index entries without a season or gender attribute and some non-team entries, so team matches are name-level, not season-resolved entity resolution; no fuzzy guess is forced.

**Scope decision (CR-058, 2026-12-20): structured Wikipedia team-season rosters and Wikipedia-derived winners or race results are out of release-1 scope.** PLAN §25 lists the UCI placements/winners and the structured corpus/results tables, not Wikipedia roster or winner extraction. The roster and results section counts in `DT-116` (`docs/data/wiki-kit-crawl.md`) remain discovery signals; no team-season roster table, rider list or winner table is derived from them in release 1. The authoritative structured results and winners remain `DT-003` (`corpus.csv`), `DT-007`/`DT-008` (UCI 2010–2020), `DT-109` (UCI 2024–2026) and the tour-winner tables (`data/derived/tour-winners.csv`). Reopening requires an owner decision defining the fields, provenance, validation against those tables and licence/privacy review.

---

## 26. Kit image archive — store the artefact, not the summary

`DT-002` measured a dominant hex per jersey. That answers "what colour is this team" and nothing else. A jersey has a primary, a secondary, often trim and a sponsor block; a skinsuit has a different distribution from a road jersey; and the palette depends on the quantiser. Any of those questions needs the pixels, and the pixels were thrown away.

**Rule (CR-005): an image is stored before it is measured.** `data/raw/kit-images/` holds every file; `data/derived/kit-palettes.csv` holds 8 ranked colours per file with area share, saturation and lightness. So the measurement can be redone — different palette size, different colour space, a crop to the torso, a filter for saturated pixels only — without re-crawling and without depending on a source that may have changed.

| | |
|---|---|
| Script | `scripts/kit_fast_crawl.py` (active crawl, repair and record refresh); `scripts/kit_archive.py` is the legacy pilot |
| Images | `data/raw/kit-images/<sha1-16>.<ext>` — permitted Wikimedia render (`render900` or standard `thumb<step>`); 9 earlier rows keep legacy pre-standard mode labels |
| Per-image record | `data/derived/kit-images.csv`: sha1, dimensions, MIME, bytes, saved render mode, licence, artist, description, retrieval date |
| Per-colour record | `data/derived/kit-palettes.csv`: path, rank 1–8, hex, share, saturation, lightness |

**Licence gate for the public Commons archive.** A file is downloaded into `data/raw/kit-images/` only if its Commons licence is CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free Art Licence or `No restrictions` (no known copyright restrictions). Fair-use and non-free files are refused at the metadata step, before any bytes are fetched — the same rule as `PR-004`, applied at the download rather than at the citation.

**Private analysis exception (owner instructions, 2026-12-19/20).** The public gate above still governs `DT-005` and the public build. Separately, `scripts/wiki_kit_crawl.py --seasons --teams --fresh` crawls **5,517 articles across 12 Wikipedia language editions** (English, Dutch, French, German, Italian, Spanish, Portuguese, Norwegian, Swedish, Russian, Basque and Catalan) and saves kit images, infobox photos, team/race photographs and lead page images — free, fair-use or unread licence alike — only in the gitignored private store, with a private manifest. The crawl stores **3,203 candidate images collapsed to 2,841 manifest rows / 1,936 distinct files** (103,872,248 bytes; 220 team-season image rows, 2,621 team-article manifest rows, 803 kit-parameter rows from localized infobox fields; 4 failed candidates and 0 skipped). Those bytes never enter git, the public build, the site or the LIM-010 mirror. Only derived measurements and public page inventory are published: `DT-113` (`data/derived/wiki-kit-images.csv`, 4,006 rows: 220 team-season image rows + 2,983 team-article image rows + 803 kit-parameter rows; 2,722 `photograph`, 381 `flat_jersey_drawing`, 34 `colour_swatch`, 66 `other`; every row carries `stored` and `image_kind`, with the rule in `docs/data/wiki-kit-crawl.md`), `DT-114` (`data/derived/wiki-kit-palettes.csv`, 15,429 palette rows for 1,941 distinct images × up to 8 colours), `DT-115` (`data/derived/wiki-kit-crawl-log.csv`, 3,207 candidate decisions: 3,203 stored, 4 failed, 0 skipped, 0 unresolved errors) and `DT-116` (`data/derived/wiki-team-pages.csv`, 5,213 pages: local team/page names, scope, image and kit-parameter flags, 3,192 roster/squad sections with 49,307 unique links and 4,012 palmarès/results sections with 50,808 unique links; heuristic discovery signals, not verified rosters or winner tables). Stored licence split: 2,662 free image rows, 265 fair-use analysis-only and 276 unread-licence private-analysis-only, plus 803 blank kit-parameter rows; no image hash or private path is published. The owner asked for this private copy for analysis and not publication; `SRC-055`, `SRC-056`, `SRC-057`, `DS-032` and `DT-113`–`DT-116` record the sources, private retrieval and inventory.

**Breadth.** On 2026-12-19 the three categories held 69 (`Cycling jerseys`), 54 (`Cycling team jerseys`) and 55 (`Cycling clothing`) files. The eight file-namespace searches with `filetype:bitmap|drawing` returned 4,902 hits for `cycling jersey`, 4,902 for `jersey cycling`, 1,417 for `cycling jersey team`, 1,194 for `cycling kit`, 992 for `bike jersey`, 379 for `cycling shirt`, 111 for `maillot cycling team` and 5 for `vintage cycling jersey`. The collector pages every query to the end of its Commons continuation chain (no fixed offset ceiling), takes categories first, deduplicates by title, and collected **6,966** unique candidates on that run — 5,277 more than the previous 1,689-title pool, whose search stopped at 600 hits per query. `--all` consumes the full collected pool; the scheduled default uses `--limit 120`.

**What the archive makes possible that `DT-002` could not:**

1. **Secondary colour** per jersey, by area share — rank 2 and 3 of the palette.
2. **Colour count** and balance: two-colour kits against busy sponsor-covered kits.
3. **Saturation and lightness** as separate axes, so "navy" and "black" stop collapsing.
4. **Second pass without the internet**: re-quantise, crop, or mask the background from the stored file.

**Decision logging.** Non-bitmap and document-format files (DJVU, PDF) are skipped by the search filter; the first 10-file pilot kept 6 and skipped 4 without recording why, and the full crawler fixed that gap: every candidate gets one decision row in `DT-098` with a reason, so no skip goes unrecorded.

**Team logos are a separate problem.** Most professional team marks on Wikipedia are hosted as non-free fair-use files and will be refused by the public archive gate. Free-licensed logos (simple geometric marks on Commons) are admissible; the rest can only be described in words in the public archive. This private jersey-analysis exception does not add team logos; the asymmetry is a finding about the record, not a failure of the crawl.

---

## 27. Where the project actually is

> **The remote exists; the release gate still has untested bullets.** §15 requires a commit *and a push* every pass, and since 2026-12-08 both happen: `origin` is `github.com/samuraijon/samurairide` and the handbook publishes to **`handbook/main`** (first at `e04d4aa`, rev 24; the current plan rev is 65); `main` carries a different build owned by another chat of this project. A fresh clone installed from the lockfile and rebuilt CH-006 with no help from this worktree — `NC-004`'s closure test — when the push was `main` = `c9fdcd2`; that closes `GR-001` and R0 of `GR-013`. It does **not** sign a `PG` record: the keyboard, screen-reader, 390 px and comprehension checks are deferred to a person (LIM-011). The route-geometry tolerance now has tables (`DT-012` and the 8,092-route `DT-017`), but that is a machine result, not R5. "Gate PASS" in a log still means *`qms-check` passed* — the check implements rules 1–4, 6, 8–16 and asserts nothing about the remote itself.

Every figure below is computed by `scripts/project_figures.py` and compared against this block by `qms-check` rule 10. A hand-typed version of this table claimed 2,355 kit rows when the manifests said 860; the point of generating it is that the same drift cannot recur silently.

<!-- FIGURES:BEGIN -->
| Measure | Value | Read from |
|---|---|---|
| Tour de France editions held | **98** | `data/derived/tour-winners.csv` |
| Pro race editions 2017–2023 | **8,094** | `data/derived/corpus.csv` |
| …of which have results | **6,378** | `data/derived/corpus.csv` |
| Kit Index tables held | **22** | the two manifests |
| Kit Index rows held | **860** | the two manifests |
| Measured jersey palettes (one hex each) | **103** | `data/derived/kit-colours.csv` |
| Kit images archived and measured | **6,971** | `data/derived/kit-images.csv` |
| Palette measurements (8 per image) | **55,706** | `data/derived/kit-palettes.csv` |
| Charts published | **90** | `data/charts.csv` |
| Sources registered | **56** | `data/register.csv` |
| Statutory filings registered | **2** | `data/register.csv` |
| Files inside the GPX deposit zip | **8,093** | `data/derived/gpx-deposit.json` |
| …of which are GPX | **8,092** | `data/derived/gpx-deposit.json` |
| Road race-years 2010–2020 (UCI deposit) | **9,749** | `data/derived/uci-road-race-years.csv` |
| Ranked road placements 2010–2020 | **3,335,389** | `data/derived/uci-road-coverage.csv` |
| …years those placements cover | **11** | `data/derived/uci-road-coverage.csv` |
<!-- FIGURES:JSON {"charts": 90, "corpus_editions": 8094, "corpus_with_results": 6378, "deposit_gpx": 8092, "deposit_members": 8093, "filings": 2, "kit_colour_rows": 103, "kit_images": 6971, "kit_palette_rows": 55706, "kit_rows": 860, "kit_tables": 22, "road_placement_years": 11, "road_placements": 3335389, "road_race_years": 9749, "sources": 56, "tour_editions": 98} -->
<!-- FIGURES:END -->

Read plainly: the corpus is real and large, the kit index is small but structured, the colour measurements are thin, and **execution is 90 charts, and every one of the 42 catalogued studies is charted (29) or carries a written disposition (13)**. The plan has been describing intent; this table describes assets.

| Branch | Held | Missing |
|---|---|---|
| Tour history | winners, age, speed for every edition | team depth, prize money per rider |
| Pro race corpus | editions and courses, 2017–2023; road placements 2010–2026 | course geometry before 2017 (LIM-012) |
| Race routes | all 8,092 GPX profiles, resampled at 40 points and classified into five shape families | surface, altitude and race-day weather along the route |
| Kit Index | brands, deals, colours, prices, ownership | a dated season-by-season supplier contract (F4); coverage is not a full team-season record |
| Kit colours | 6,971 measured kit images, 55,706 palette rows and one hex per Kit Index jersey | not every team-season (DT-032 holds 168 teams and 206 team-seasons) |
| Team finances | two filings parsed rubric by rubric (Ineos FY2025, Captains of Cycling 2022–2025) | a legal-entity map for every other team, and a company number on press budget figures |
| Results before 2017 | winners for every edition; road placements 2010–2016; top-ten placements before 2010 | road placements before 2010 beyond the top ten (LIM-017) |

Charts by §3 branch, generated from `src/lib/branches.ts` and `data/charts.csv`; the generator fails if a registered chart sits on no branch or a branch names an unregistered chart:

<!-- BRANCHES:BEGIN -->
| Branch | Charts | Chart IDs |
|---|---|---|
| Machine | 12 | CH-026 · CH-027 · CH-030 · CH-042 · CH-043 · CH-044 · CH-045 · CH-046 · CH-047 · CH-048 · CH-079 · CH-080 |
| Kit | 10 | CH-004 · CH-005 · CH-012 · CH-013 · CH-014 · CH-019 · CH-020 · CH-025 · CH-057 · CH-085 |
| Rider | 10 | CH-090 · CH-089 · CH-088 · CH-032 · CH-052 · CH-053 · CH-054 · CH-058 · CH-083 · CH-084 |
| Racing & events | 22 | CH-001 · CH-002 · CH-003 · CH-006 · CH-007 · CH-008 · CH-010 · CH-015 · CH-016 · CH-017 · CH-018 · CH-022 · CH-036 · CH-055 · CH-056 · CH-069 · CH-070 · CH-071 · CH-072 · CH-073 · CH-086 · CH-087 |
| Places, routes & touring | 8 | CH-009 · CH-011 · CH-075 · CH-021 · CH-024 · CH-028 · CH-038 · CH-061 |
| Safety, law & harm | 9 | CH-029 · CH-034 · CH-035 · CH-037 · CH-039 · CH-041 · CH-049 · CH-050 · CH-051 |
| Culture & history | 6 | CH-023 · CH-031 · CH-040 · CH-076 · CH-081 · CH-082 |
| Economy & industry | 13 | CH-033 · CH-062 · CH-063 · CH-064 · CH-065 · CH-066 · CH-067 · CH-068 · CH-074 · CH-059 · CH-077 · CH-078 · CH-060 |
| **Total** | **90** | |
<!-- BRANCHES:END -->

---

## 28. Gap register

Every gap carries a closure test, so "closed" is a fact rather than an opinion. `GR` items are tracked here; structural blockers point at their QMS record.

| ID | Gap | Closure test | State |
|---|---|---|---|
| **GR-001** | No git remote. `PR-007` requires a push; nothing can be pushed. | `git push` succeeds and the published branch matches `HEAD`. | **closed 2026-12-08** — `origin` = `github.com/samuraijon/samurairide`; the fresh-clone test that closed this ran at `main` = `c9fdcd2`, and the handbook now publishes to `handbook/main` = `e04d4aa` = `HEAD` (`main` carries another build); the previous `main` is kept as `archive/trip-briefs` |
| **GR-002** | Kit image archive held **6** measured images against 298 brands. | ≥100 images decoded and measured. | **closed 2026-12-12** — **6971** images and **55,706** palette rows (up to 8 each; 2 monochrome/flat images honestly have one and 33 have fewer than 8) in `DT-005`; the crawl uses paced workers and permitted Wikimedia thumbnail sizes. The 2026-12-19 audit restored 156 missing raw files, retried 177 skipped/refused candidates and added 120 unseen candidates, all kept. The 2026-12-19/20 full-continuation pass paged every search to the end, collected 6,966 unique candidates (5,277 beyond the earlier 1,689-title pool) and kept all 6,366 previously unseen free candidates (0 refused, 0 skipped). The raw files stay gitignored; the manifest carries each `sha1`, size, licence and source title |
| **GR-003** | **8 of 44** teams have no supplier recorded (Burgos, Kern Pharma, Euskaltel, MBH Bank, Modern Adventure, Polti, Toscana Nippo, Unibet). | Each is either sourced or marked `no supplier found` with a date. | **closed 2026-12-07** — 8 teams carry `supplier_status = no supplier found` with a date |
| **GR-004** | No chart exists from any Kit Index table. | ≥2 charts registered with formula, source, n, caveat. | **closed 2026-12-07** — CH-004, CH-005 |
| **GR-005** | 23 of 70 deals are right-censored and no survival analysis exists. | Kaplan–Meier published with censoring stated. | **closed 2026-12-07** — Kaplan–Meier, 102 deals, 37 censored, median 3 years |
| **GR-006** | Course geometry starts 2017; nothing before. | Not closable by licence — documented in `docs/data/ugent-corpus.md`. | accepted limit |
| **GR-007** | Placements before 2010 not held. | UCI 2010–2020 set fetched, hashed, registered. | **closed** — `DS-006` sha256 `9c2e62ff…`, 3,335,389 placements / 9,749 race-years (2010–2020); UGent `DS-003` adds 2017–2023 and UCI API `DS-031` adds 2024–2026, so placements now run **2010–2026** (`DT-007`, `DT-109`) |
| **GR-008** | No predictive model. | Model trained on held data with a stated error and a null baseline. | **closed 2026-12-08** — home-win logistic model: train 2010–17, test 2018–20, Brier 0.2004 vs 0.2116 null (5.3% better), AUC 0.625; card in `docs/analysis/home-wins.md` |
| **GR-009** | 8 of 42 catalogued studies executed. | For a named study: a chart record in `data/charts.csv`, a formula, a source ID, an n, and a route that builds. | **closed** — 29 executed (A1, A2, A3 via CH-010, A4 via CH-016, A5 via CH-015, B1, B2, B3 via CH-070, B4 via CH-086, C1 via CH-009, C2 via CH-072, C3 via CH-073, C4, C5 via CH-011, D1 via CH-071, E1 via CH-064, E2 via CH-066/067, E3, E4 via CH-074, F1 via CH-044, F2, F3, G3, H1, H2 via CH-089, H3 via CH-090, H4 via CH-088, I1, A6 via CH-069); **0 executable from held data**; **13 written dispositions**, each naming what the row would measure, the sources and years searched with URLs and why each failed, in `docs/analysis/catalogue-status.md`; the counts checked by rules 15 and 18, which fail any row still called blocked |
| **GR-010** | Colour spans without a source key are editorial, and nothing enforces how they are drawn. | Chart grammar forbids solid fill without a source key; check enforces it. | **closed 2026-12-07** — §11 rule + `qms-check` R11 |
| **GR-011** | No canonical team identifier: "Lidl-Trek", "Lidl-Trek women", "Lidl-Trek Future Racing" are three strings, and joins are string equality. | Every team-bearing table carries `team_id`; no join uses a display name. | **closed 2026-12-07** — `team_id` on 5 tables, registry of 72 teams |
| **GR-012** | No automation for the kit crawl; each pass was manual and partial. | One unattended run of the three Commons categories completes with zero unrecorded skips and writes a manifest row per file. | **closed 2026-12-12, fully automated** — `scripts/kit_fast_crawl.py` writes a decision row for every candidate to `DT-098` (6,971 rows: 6,971 kept, 0 refused, 0 skipped, each with a reason). It pages every search query to the end of its continuation chain (no fixed 600-hit offset ceiling), accepts only free licences (including `No restrictions`, GFDL, OGL and Free Art Licence), deduplicates by title and refreshes the register, meta, docs, branch counts and PLAN figures itself when a manifest changes. The 2026-12-19 audit deduplicated 497 rows to 480 distinct candidates, retried 177 skipped/refused and added 120 unseen; the 2026-12-19/20 continuation pass consumed all 6,366 unseen candidates. `.github/workflows/kit-crawl.yml` runs monthly, on dispatch and when the crawler changes; a run with no real diff creates no commit. Run **48994591641** ([run URL](https://github.com/samuraijon/samurairide/actions/runs/48994591641)) completed **success** with every step green, and produced commit **`7ac50afbf98d8c5534661d039caa2e5aa0c09b21`** on `handbook/main` (21 new images, 168 new palette rows, 21 new decisions). Evidence: `verification/github-runs.txt` |

| **GR-013** | **§21 R0–R5 is absent from this register.** The 840-page restoration — remote, deposit re-acquisition, route pipeline with its 0.40 km median tolerance, page rebuild, curation, gates — has no entry, so "all gaps closed" could read as true with the rebuild untouched. | R0–R5 each have a completion artefact: R0 a push, R2 a route table passing the tolerance, R3 pages that build and pass it. | **R0–R3 done; R4 is a lost-data sourcing limit and R5 human checks wait on LIM-011 (PLAN §31)** — R0 push + clone; R1 `docs/restoration/R1-deposit.md`; R2 `DT-012`/`DT-017` 0 failures and the 5,362 m target retired by `CR-032`; R3 **five of five** families built (`/sportives/` and `/gran-fondo/` are index pages from `DT-030`, not the lost 24-route geometry, and say so); R4 lost 24-event layer is blocked on lost data and needs an owner decision to close R4 without the lost layer or licensed route files (no engineering action); R5: `AUD-011-accessibility.md` scans 106 template witnesses with axe-core and finds 0 DOM violations, but keyboard, screen-reader, contrast and comprehension need a person. The exact blockers are in `docs/restoration/STATUS.md` |
| **GR-014** | Raw data has no mirror off this worktree (`§22`, `CA-005`). The original loss was uncommitted work; the mirror is still unbuilt. | A raw file deleted from the worktree is restored from the mirror and its sha256 matches the register. | **awaiting the owner (MAJ-6)** — the mirror location and credentials are the owner's decision; no engineering step can choose where the data lives |
| **GR-015** | The PCS licence question (`§19.5`) is untracked, and it now sits underneath a closed gap rather than an open one: `GR-007` is closed for 2010–2020 (`DS-006`), while pre-2010 placements still need either that route or a licence decision. | A recorded decision — licensed, or explicitly out of scope — with a date and a reason. | **closed 2026-12-08** — explicitly out of scope: pre-2010 placements stay unheld, with reasons and a revisit trigger in `docs/data/pre-2010-placements.md` |
| **GR-016** | Page copy and the charts index can lag the chart register: `/` and `/charts/` still said "Three charts" after five existed, and a build that exits 0 cannot see it. | `qms-check` rule 12 fails when a registered chart has no card on `/charts/`. | **closed 2026-12-08** — R12 in the gate; `NC-006` logged |
| **GR-017** | Nothing fetches on a schedule: rule 13 catches staleness at build time, but the re-retrieval itself is a person running a command. | A scheduled job runs `refresh_due.py --write`, re-fetches every due row with pacing, and opens a pull request containing only hash and derived-table changes. | **closed 2026-12-11** — `.github/workflows/refresh.yml` runs monthly, on dispatch and on a push that changes the runner or workflow. Push-triggered run **48903598586** at `1a36d34` completed **success** (plan, re-derive, gate, PR step); the earlier failure at `93a6db3` is kept in `verification/github-runs.txt` with its cause (mixed input formats, fixed in `1a36d34`). Local `--rederive-all` reproduced all 11 tables byte-for-byte (`verification/refresh-rederive.txt`) |
| **GR-018** | The monthly discovery sweep has never run: `candidates.csv` and `discovery-log.csv` exist with headers and no rows. | One full sweep, one log row per query, one decision per candidate. | **closed 2026-12-08** — first sweep ran: 6 queries in `DL-001`–`DL-006`, 6 candidates decided in `data/candidates.csv`; monthly recurrence now PR-008 |
| **GR-019** | The `academic-citation` basis exists but is unused: every held source is `open-licence` or `owner-authored`, so the doctrine that replaced "open only" had not admitted a single academic dataset. | One source registered on `academic-citation` with a `Cite:` string, a DOI, and one chart derived from it. | **closed 2026-12-08** — `SRC-011` (DOI `10.1080/02640411003739654`) on `academic-citation` with a `Cite:` string; CH-006 derived from it |
| **GR-020** | Charts are one 960-unit SVG, so a phone gets either 4 px labels or a sideways scroll: nothing reflows. Found by measuring the rendered page, not by looking at a desktop render. | A chart page whose figure re-lays-out at 390 px with type at 9 px or more and no horizontal scroll of the figure itself. | **closed 2026-12-11** — at ≤720 px the figure shows its key-number list at 12 px and hides the fixed-width drawing. Measured at 390 px on `/charts/speed/` and `/charts/profile-taxonomy/`: document 375 px, figure 334/334, no sideways scroll; `verification/reflow-390.txt` and `.png`. Gate rule **R26** fails if the fallback or the CSS is removed, and checks every built chart page |

**Ordering rule.** GR-017 and GR-018 are the standing items: they recur every month, they are cheap, and skipping them is how a current site becomes an archive. GR-004 and GR-005 come first: they convert 22 held tables into visible output and are the only gaps whose closure is purely local. GR-011 comes second because every subsequent join depends on it. GR-007 needs the network and can wait behind them.

**After rev 85 the local backlog is closed, and the remote is no longer the blocker.** `GR-002`, `GR-012` and `GR-020` have artefacts and gate rules; `GR-012` is fully automated and its dispatch run landed its own commit. `GR-013` has its automated audit and an exact human-only blocker. `GR-017` has a push-triggered run and a workflow; the monthly cron is scheduled, and the first fire is recorded when GitHub runs it. What remains is the owner's: a raw-data mirror (`GR-014`), plus `GR-006`/`GR-015`, which are decided limits rather than unfinished work. `GR-009` is closed: 29 studies charted, 0 executable from held data and 13 written dispositions.

---

## 29. Keeping it current — refresh grades and the discovery sweep

A reference site does not fail by being wrong once. It fails by being right once and never again: the source moves, the chart does not, and the only clue is a date in small type. Every number here is a snapshot, so §29 answers two questions with the same mechanism — **how long may this snapshot be trusted**, and **how do we find the snapshot we do not have yet**.

### 29.1 The grade, and the rule that assigns it

Each register row carries one of four grades. The grade is the maximum age at which the published value may still be trusted against its upstream.

| Grade | Interval | What belongs | Held today |
|---|---|---|---|
| **R1** live | 31 days | values that move inside a season: results, kit supplier lists, shop prices, rosters | `SRC-004` (2026 Tour page) |
| **R2** quarterly | 92 days | regulations, category inventories, licences whose terms need re-reading | `SRC-007` UCI regs, `SRC-008` Commons, `DT-002`, `DT-005` |
| **R3** annual | 366 days | reference pages, statutory accounts, birth dates | `SRC-001/002/003/005/006`, `DS-001/002`, `DT-001` |
| **R4** event | none | versioned deposits and owner-authored data: a new version, not a clock | `DS-003/004/005`, `DT-003/004/006`, `SRC-009/010` |

Assignment is mechanical, **first match wins**, so two people grading the same row get the same answer:

1. `prohibited` basis → never registered (the sweep may *find* such a source; it is logged as rejected, not held).
2. Owner-authored (`SRC-009/010`) → **R4**.
3. Versioned deposit or DOI (UGent, Zenodo, Dryad, Figshare) → **R4**, watched for a new version.
4. Statutory filing (Companies House, NBB) → **R3**.
5. Reference page or Wikidata property → **R3**, unless it covers the season still being raced → **R1** until that edition ends, then **R3**.
6. Regulation, licence, or category inventory → **R2**.
7. Team kit, supplier, price or roster table → **R1**.
8. Anything unclassifiable → **R2** (the conservative default) plus a `CR` to classify it.

Why a rank rather than one cadence: a monthly re-fetch of statutory accounts is waste, and an annual re-check of a live results page is negligence. The rank is how the same effort is spent where the drift actually is.

### 29.2 Where the grade lives, and what enforces it

- `data/register.csv` gains `refresh_grade`, `last_verified`, `next_due`.
- `scripts/refresh_due.py` prints the worklist, writes `data/derived/refresh-queue.csv`, and with `--check` fails when a row is more than 14 days past due. The grace stops one missed day blocking an unrelated fix; it is not a licence to drift.
- **Gate rule 13** runs that check on every build. Staleness is therefore a build error, not a discovery.
- **A refresh is a re-retrieval, not a glance** (`PR-008` §4): re-fetch, hash, compare. Unchanged → `last_verified` moves and the note says "checked, unchanged", which is a result. Changed → new `DS`, new hash, recomputed derived tables, updated chart `n` and data date, and a `CR`. Gone → quarantine, apply `RISK-D03`, find a successor or withdraw the chart under §11.

### 29.3 The monthly discovery sweep

Run on the first build of each month. The point is to find repositories, datasets and questions that are not held — the failure mode that no amount of refreshing can fix.

**Registries swept**, in this order, because that is roughly the order of licence quality:

1. Zenodo, Dryad, Figshare, OSF — academic deposits, usually with a DOI and a stated licence.
2. data.gov.uk and data.gov — transport, sport and municipal open data.
3. GitHub: repository and `*.csv`/`*.geojson` search on cycling terms, licence read before use.
4. Wikidata — new properties and new item coverage for riders, teams and editions.
5. Wikimedia Commons — category diffs for jerseys, kits and logos, licence read per file.
6. Federation and organiser publications (UCI, national federations, race organisers) where they publish data rather than prose.
7. University groups known to deposit cycling data (UGent, KU Leuven, and new names turned up by the sweep itself).

**Seed queries** (fixed, so month-to-month results are comparable): `road cycling results dataset`, `grand tour route gpx open data`, `professional cycling team finances`, `cycling contract data`, `women's cycling results dataset`, `cycling jersey colour history`, plus one rotating topic per month taken from §23's research questions.

**Per query** → one row in `qms/records/discovery-log.csv`: date, registry, query, hits, new candidates, accepted, rejected, notes. **Per candidate** → one row in `data/candidates.csv`: licence, class, coverage, the question it can answer, the decision, and the reason.

**Dedupe** by URL and by content hash against `register.csv`. A candidate already held is logged as *held*, not as new — the log's job is to prove the sweep ran, not to inflate it.

**The usage-basis gate runs before the download** (`PR-001`): open licence, official facts or academic citation, with the basis recorded before a byte moves. A promising dataset under an unclear licence is a candidate with a decision, never a retrieval.

### 29.4 New data must answer a new question

An accepted candidate must name a question the current catalogue cannot answer. That question is written into `candidates.question`; if it needs more than a day of work it becomes a §23 study rather than a build task. The catalogue grows by evidence, not by idea — which is also the only defence against `RISK-D07`.

### 29.5 What runs itself, and what does not

Honest split. **Rule 13 runs itself** at every build, so a source cannot quietly age past its grade. **The refresh now runs itself too** (`GR-017`): `.github/workflows/refresh.yml` runs monthly, on dispatch and when the runner or workflow changes, executes `refresh_runner.py --run --rederive`, re-derives the whole chain, and opens a pull request containing only the run record and derived-table changes. The first push-triggered run is recorded in `verification/github-runs.txt`; the monthly cron stays scheduled. The monthly discovery sweep is `PR-008` and keeps its own log (`GR-018`).

### 29.6 Failure handling

| Situation | Response |
|---|---|
| Row 1–14 days past due | queue item; release still allowed |
| Row past due by more than 14 days | **release blocked** (rule 13) |
| Row overdue for two intervals | `NC` against `PR-008` |
| Source gone or licence withdrawn | quarantine, apply `RISK-D03`; successor source or chart withdrawn under §11 |
| Sweep skipped twice | `NC` against `PR-008` |
| Sweep finds only Class D sources | logged as rejected with a reason; the finding is the record |

### 29.7 Measures

`QO-11` overdue rows at release = 0 (rule 13). `QO-12` twelve sweeps a year, each with a decision per candidate. `QO-13` accepted dataset to published chart within one release. The first two are enforced or logged now; the third has no events yet, which is itself stated rather than implied.

---

## 30. Usage basis — licence is one basis, citation is another

The first version of the doctrine said: open licence, official, or press — and nothing else. It was written to keep the project honest, and it worked, but it conflated two different questions into one letter: **how good is this source** and **what may we do with it**. The cost was invisible until §25: a scientific paper would cite an all-rights-reserved academic dataset for a coefficient without a second thought, while this project would have refused it as "not open".

### 30.1 Two axes, not one

**Class is provenance.** A primary record, B compiled reference, C official but proprietary, D competitor with its own terms, E unverifiable. It says how much the source is worth, and nothing about permission.

**Basis is permission.** Every register row carries exactly one:

| Basis | Publish derived figures | Quote facts | Redistribute the data | Typical holder |
|---|---|---|---|---|
| `open-licence` | yes | yes | yes, per licence | Wikipedia, Wikidata, Commons, UGent, Korf |
| `owner-authored` | yes | yes | yes | Kit Index, team registry |
| `official-facts` | yes | yes | only if the licence allows | UCI regulations, NBB filings |
| `academic-citation` | yes | yes | **no** | journal deposits, "all rights reserved" research sets |
| `permission-required` | no | no | no | timing providers, paid licences |
| `prohibited` | no | fact-level only | no | competitor databases, bulk harvesting |

### 30.2 What citation actually buys

It is not a magic word. It rests on four narrow grounds, and the site stays inside them:

1. **Facts are not copyrightable.** A rider finished second on a date. Citing that is not reproduction.
2. **Short quotation with attribution** is permitted in every jurisdiction this project cares about.
3. **Deposited research data may be analysed** under the depositor's terms — and analysis produces derived measurements, not copies.
4. **Database right limits bulk extraction**, not citation. This is why scraping a competitor's database stays `prohibited` while citing one of its facts does not.

The consequence is a single rule that covers all four: **under a non-open basis we publish the figure and never the dataset.** The raw file stays in gitignored `data/raw/`, the derived table is ours, and the caption carries the citation.

### 30.3 What this changes in practice

- The **academic literature** becomes usable: a dataset deposited under "all rights reserved" or "available on request" can support a coefficient, provided the citation is complete and the rows are never republished.
- **Official statistics** (NBB, Companies House) are cited as facts, which is what they already were.
- **Kaggle compilations** are judged on their own terms and their provenance, not waved through because the word "open" appears somewhere. A derivative of sources already held adds nothing and stays out.
- **Competitor harvesting remains prohibited**, and that line is now written in terms of database right rather than taste.
- Chart captions gain a `Cite:` line wherever the basis is not open, and `qms-check` rule 2 refuses the row without it.

### 30.4 Where it is enforced

`qms-check` rule 2 rejects an unknown basis, a `prohibited` row held as a retrieval, an `academic-citation` row without a `Cite:` string, and an `academic-citation` row without a stable URL or DOI. The register is the record; the gate is the enforcement; `GR-019` tracks that no source has yet been admitted on the citation basis, so the axis is proven by use rather than by documentation alone.

---

## 31. Final closure — canonical open-row and release-record register (2026-12-20)

**Status: final — content, data and chart engineering complete. This section is the single closure record for the plan; `STATUS.md`, `docs/restoration/STATUS.md` and the records index point here and do not own a second copy of the open-row table. No owner decision is assumed where the record has none. LIM-016 is an accepted out-of-scope limit for release 1 by the owner's 2026-12-19 decision (`CR-051`); `MR-001` records that decision and its full review remains open under LIM-015. LIM-010's local archive set, manifest, mirror script and template are ready; only owner bucket creation and project secrets remain.**

**Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 90 release-1 charts (AUD-010 covers 74; CH-075 to CH-090 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

No executable content, data or chart engineering item remains. The §25 UCI name join is complete as `DT-117` and `DT-118`; structured Wikipedia roster/winner extraction is recorded as out of release-1 scope (CR-058). Post-closure GoldenCheetah work holds `DT-119`, `DT-120` and `DT-121`; H2 durability is charted as `CH-089` under PR-002 (first committed `73688ad` before testing), and H3 20 km TT pacing is charted as `CH-090` under PR-003 (first committed `3bdda55` before testing) using the registered free-text title-and-distance proxy rule; the above-threshold start claim failed. Build: 9,956 pages. Gate: `node scripts/qms-check.mjs` exits 0 with 0 warnings, including rule R30 for closure-record agreement. Figures: `python3 scripts/project_figures.py --check` confirms the 16-measure table and the 90-chart branch table. Catalogue: 42 studies = 29 executed + 0 executable from held data + 13 written dispositions. Charts: 90 = 30 study + 60 outside; thumbnails: 90 = 81 statistics + 9 no-preview. Sources: 56. All 18 stated limits are in `qms/records/limitations.csv`; this table is the canonical list of every remaining limitation, blocked scope decision, deferred item and release-record row, with the exact owner or external input required. The agent does not invent legal facts, owner approvals, credentials or human test results.

| Row | Final disposition | Exact owner/external input required |
|---|---|---|
| LIM-001 | Owner: Quality Owner. Limitation: No certification against ISO 9001, ISO/IEC 20889, ISO/IEC 29100 or ISO/IEC 27001. Disposition: Stated limit: no ISO certification; the project is aligned, not certified. | No owner input now. If certification is sought: owner commissions an accredited certification audit. |
| LIM-002 | Owner: Quality Owner. Limitation: Internal audit is not independent. Disposition: Stated limit: internal audit is not independent (single maintainer). | No owner input now. If an external audit is wanted: owner appoints an external reviewer for the next audit. |
| LIM-003 | Owner: Privacy Owner. Limitation: HMAC path has not run on a published table. Disposition: Stated limit: HMAC path has not run; no published table joins individual amateur records. | None now. The first proposed joined amateur table uses a key held outside the repository and triggers this check. |
| LIM-004 | Owner: Information Security Owner. Limitation: Host request logs are outside the boundary. Disposition: Stated limit: host request logs are outside the boundary. | None; the trigger is a change in host terms or log access. |
| LIM-005 | Owner: Privacy Owner. Limitation: De-identification lowers risk but does not guarantee anonymity. Disposition: Stated limit: de-identification lowers risk but does not guarantee anonymity. | None; the trigger is a new dataset or publication route. |
| LIM-006 | Owner: Project owner. Limitation: Imprint placeholders: geographic/postal address and, if registered, KvK and VAT numbers. Disposition: Blocked: `/imprint/` carries placeholders. The page already names `Samurai Jon (samuraijon)`, the Netherlands and `hello@cyclingmeasured.com`; no address, KvK or VAT fact exists in the repo. | Before monetisation, the owner sends: (1) confirmation of the published operator/legal name; (2) a geographic or postal address allowed for publication; (3) KvK number if registered, otherwise "not registered"; (4) VAT number if registered, otherwise "not registered". No credentials. |
| LIM-007 | Owner: Project owner. Limitation: Deploy host is GitHub Pages; the custom domain samurairide.com is not connected. Disposition: GitHub Pages host is done and final for this build (`CR-034`): `pages` publishes <https://samuraijon.github.io/samurairide/> with the `/samurairide` base path. `samurairide.com` is not connected; nothing in the plan requires it. | Only if the owner wants the custom domain: owner gives yes; edits DNS at the registrar (apex A/AAAA and `www` CNAME per GitHub Pages); sets the custom domain and HTTPS in GitHub repository Settings → Pages (repo-admin access if the agent does it). Code then removes the base path in `astro.config.mjs` and `scripts/pages-base.mjs`. No code before the yes. |
| LIM-008 | Owner: Project owner. Limitation: Ads stay off: AdSense publisher id and consent platform are not enabled. Disposition: Ads off — final on GitHub Pages (`CR-034`; GitHub terms bar ad revenue). Built output verified: no AdSense loader or `ca-pub` meta tag; `dist/ads.txt` is a comment only; `PUBLIC_ADSENSE_CLIENT` unset. Rule 23 passes. | No action while the site stays on Pages. To enable ads later: (1) move to an ad-capable host with the custom domain live; (2) owner gives yes and supplies the AdSense publisher id `ca-pub-…` for `PUBLIC_ADSENSE_CLIENT`; (3) chooses Auto ads or manual units and gives slot ids; (4) supplies the privacy-policy date, contact email, operator name and postal address for the bracketed fields in `docs/legal/privacy-policy-draft.md`; (5) enables a Google-certified CMP and Consent Mode for EEA/UK/Switzerland and updates `/privacy/`; (6) verifies the site and enables the consent message in AdSense. |
| LIM-009 | Owner: Project owner. Limitation: Optional Phase 7 steps are not enabled. Disposition: Optional Phase 7 steps are not enabled; host and ads-off are already decided (`CR-034`). | Same inputs as LIM-007 and LIM-008; the owner gives explicit yes for any optional step (custom domain, ads, affiliate, sponsorship). |
| LIM-010 | Owner: Project owner. Limitation: Raw data has no off-worktree mirror yet; archives and upload script ready and only bucket credentials remain. Disposition: Blocked: raw data (7.6 GB, 83,624 files) has no off-worktree mirror yet. The local mirror set is ready: 4 compressed archives in `backups/mirror/` (6,262,364,205 bytes) and `data/derived/raw-mirror-manifest.json` record every size and SHA-256; `scripts/build_raw_mirror.py` extract-verified the archives against `data/raw/` and `scripts/mirror_raw.py` checks, dry-runs, local-tests and uploads them through rclone; `mirror.env.example` is the config template (Backblaze B2 default). Only remaining owner action: create a private non-GitHub bucket and add `MIRROR_ENDPOINT`, `MIRROR_BUCKET`, `MIRROR_KEY_ID` and `MIRROR_SECRET` as project secrets; then `python3 scripts/mirror_raw.py --upload` runs and verifies the upload. The owner declined GitHub as the destination on 2026-12-18. The mirror covers held raw data only. The accepted LIM-016 GoldenCheetah timeseries table (92 files, 46.95 GB) is not held; no release step depends on it. | Owner creates a private non-GitHub bucket (Backblaze B2 default; Cloudflare R2 or another S3-compatible store also works) and adds the four project secrets MIRROR_ENDPOINT, MIRROR_BUCKET, MIRROR_KEY_ID and MIRROR_SECRET (never commit them; template mirror.env.example); then runs python3 scripts/mirror_raw.py --upload to upload the 4 archives to MIRROR_PREFIX (default samurairide/raw/2026-12-18) and verify names, sizes and checksums; records the date and prefix in LIM-010. No credentials are needed in the repo. To include the accepted LIM-016 table, the owner must widen this mirror scope and supply at least 47 GB free plus headroom. |
| LIM-011 | Owner: Project owner. Limitation: AUD-011 human accessibility checks are not run. Disposition: Blocked, gate-signoff item: AUD-011 automated scan found 0 DOM violations; the four human checks are not run (QO-6, QO-8 deferred). | A person runs the four checks in `qms/records/audits/AUD-011-accessibility.md` and records date, browser/device, pages tested and results: (1) keyboard-only pass over release chart pages (reachable, operable, focus visible); (2) screen-reader pass (title, answer, method, n and limits in sensible order); (3) contrast and 390 px touch targets measured in a browser; (4) comprehension test with 5 first-time readers, at least 3 of 5 stating one finding and one limitation. No credentials. |
| LIM-012 | Owner: Data Steward. Limitation: Course geometry before 2017 is not held. Disposition: Stated limit: course geometry before 2017 is not held; accepted. | None; triggers only if a licensed pre-2017 source is found. |
| LIM-013 | Owner: Project owner. Limitation: The old main branch is not archived. Disposition: Blocked: the old `main` branch is still on origin; it is not the release branch. | Owner gives yes and archives/renames or deletes `main` in GitHub repository settings (or supplies a repo-admin token for the agent); `handbook/main` stays the release branch. |
| LIM-014 | Owner: Project owner. Limitation: GitHub failure email depends on owner notification settings. Disposition: Blocked: GitHub Actions failure email delivery depends on the owner's notification settings. | Owner enables and confirms Actions failure email for `samuraijon/samurairide` in GitHub notification settings, and gives the date; no credential. |
| LIM-015 | Owner: Quality Owner. Limitation: Management review MR-001 is not complete (LIM-016 decision recorded). Disposition: Blocked: management review MR-001 is not complete; `qms/records/management-reviews.csv` records the owner's 2026-12-19 LIM-016 acceptance decision (`MR-001`) and `qms/records/MR-001.md` is a partial minute. Inputs are ready: AUD-012 (0 open checklist gaps), QO-1…15 (`qms/objectives.md`), risk register (22 risks), 25 NC, 21 CA, 59 CR, and the 18 limits. | Owner as Quality Owner completes MR-001, reviews the prepared inputs and records the date, role, decisions on objectives/risks/resources, any optional step approved (domain, ads, mirror), the LIM-011/LIM-016/LIM-005 review items, the next review date and full MR-001 minutes in the existing `management-reviews.csv` row plus MR-001.md. No credentials. |
| LIM-016 | Owner: Project owner. Limitation: GoldenCheetah timeseries table (46.95 GB, 92 files) is not held; accepted limit for release 1. Disposition: Stated limit: accepted for release 1 (owner decision 2026-12-19; `CR-051`): GoldenCheetah OpenData timeseries table (92 files, 46,950,388,626 bytes; 46.95 GB) is out of scope and not held because the 46.95 GB download does not fit the 32 GB workspace. The workspace filesystem is 32 GB with 22 GB free on 2026-12-18, below the 46.95 GB needed. Release charts use GoldenCheetah activities, raw_json and timeseries_exceptions already held and hash-verified (`DS-027`); nothing in release 1 depends on downloading the remaining 92 files. | None unless reopened. Reopen input: owner supplies a larger workspace, or extends the LIM-010 mirror scope to include the unheld table, with at least 47 GB free plus headroom; a Hugging Face read token only if Hub access requires it. Dataset: <https://huggingface.co/datasets/GoldenCheetah/opendata-test>. |
| LIM-017 | Owner: Project owner. Limitation: Road placements before 2010 are not held (out of scope for release 1). Disposition: Closed by record: pre-2010 road placements are out of scope for release 1 (owner decision 2026-12-08; `GR-015`; `docs/data/pre-2010-placements.md`). Placements 2010–2026 and winners 1903–2009 are held. | None unless reopened. Reopen input: a written ProCyclingStats licence, a citable 1903–2009 academic compilation with a DOI (derived figures only), or a machine-readable organiser archive. |
| LIM-018 | Owner: Publisher. Limitation: Release record PG-002 is blocked (not signed) and has no release manifest. Disposition: Blocked, release record: `qms/records/releases.csv` has PG-001 (`released`) and PG-002 (`blocked`, not signed); the §15 gate record is unsigned. PR-005 requires an audit sample covering all 90 release-1 charts (AUD-010 covers 74; CH-075 to CH-090 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass. | Owner/Publisher: Publisher records the release manifest and the audit sample covering all 90 release-1 charts; LIM-011 human checks pass; a permitted signer who did not author the content signs `PG-002` with role, name and date. No credentials. |
| Restoration R4 | Blocked: the lost 24-event gran-fondo route layer has no held copy and no licensed source (LR-005). `/sportives/` and `/gran-fondo/` ship as index pages from `DT-030` (13 events, counts and terms, no geometry). No owner decision is recorded and no engineering task can proceed from held data. | Owner decision: (a) record a scope decision to close R4 without the lost layer, or (b) supply per-event written redistribution permission and licensed per-event route files, then run the 2% length test. |
| Phase 7 models | Deferred scope: CP/W′, GAM/Cox and GBM are not built; existing plan scope is conditional ("only where n is sufficient") and no catalogue row or release-1 chart depends on them. | Owner decision: keep the deferral recorded, or commission a new study with sufficient data. No engineering work can proceed from held data. |
| Sensitive charts | Deferred scope: doping "caught vs not", VO₂ max validation, readiness/health estimates, price-per-performance, aero-per-euro and heat premium are not planned or built, as in §14. | Owner decision: keep the exclusion recorded, or commission a study with licensed sourcing and editorial review. No engineering work can proceed from held data. |
| Phase 4 crossover cards | Blocked/deferred: crossover cards without an executed study have written dispositions in `docs/analysis/catalogue-status.md`; no code work remains. | Owner decision: keep each written disposition, or commission a new study with licensed data; the exact source gaps are in `docs/analysis/catalogue-status.md`. |
| LR-006 / I3 destination month-suitability | Blocked: the 24 destination route brochures are lost (LR-006); `I3` has a written catalogue disposition because the sample cannot be recovered and no chart is registered. | Owner decision: keep LR-006/I3 closed as a written disposition, or supply a licensed new destination sample and commission a new study. |
| LR-008 / intelligence | Blocked: `/intelligence/` content is unknown after the loss (LR-008); no surviving source states its purpose. | Owner decision: retire `/intelligence/`, or specify its purpose and a licensed source for a replacement. No engineering work can proceed from held data. |

**Verified for this closure (2026-12-20).** 18 limitation rows present, each with an owner, a trigger and status `stated`; LIM-016 is an accepted out-of-scope limit for release 1 (46.95 GB, 92 files) because it does not fit the 32 GB workspace, release charts use the held GoldenCheetah files and no release step depends on the remaining 92 files; LIM-010 remains blocked only on owner bucket creation and project secrets: four archives (6,262,364,205 bytes), the manifest, mirror script and env template are ready and extract-verified, and the mirror covers held raw data only; `releases.csv` holds PG-001 (`released`) and PG-002 (`blocked`, unsigned, no manifest); 1 management-review row (MR-001 records the LIM-016 acceptance; full review remains open under LIM-015); no `public/CNAME`; `astro.config.mjs` base `/samurairide` and Pages live URL recorded; no AdSense loader or publisher meta tag in built HTML and `dist/ads.txt` comment only; `qms-check` PASS 0 warnings including R23, R28 and R30; figures/branch-table check passes; working tree clean and `origin/handbook/main` = `HEAD` after the closure commit; `DT-117` (11,983 rows), `DT-118` (1,995 rows), `DT-119` (31,729 rows), `DT-120` (27,585 rows) and `DT-121` (18 rows) hash and row counts verified in the register.

**Re-checked 2026-12-26 (rev 65, CR-062).** The built and live artifacts agree with this register: 90 charts, 90 `results.json`, 90 thumbnails = 81 statistics + 9 no-preview, 42 studies = 29 executed + 0 executable + 13 written dispositions, 18 limitation rows, 25 NC, 21 CA, 59 CR, 1 management-review row; `qms-check` PASS 0 warnings; `project_figures.py --check` matches; `handbook/main` matches the working HEAD; the live site serves the rev 109 changelog and the CH-090 chart. Every non-owner item in this plan is closed; the rows above name the only remaining inputs.

**Plan closed.** No further content, data or chart engineering pass is needed. LIM-016 is accepted as an out-of-scope limit for release 1, not a blocker. Work restarts only when one of the owner inputs, human test results or the release-record steps above is supplied.
