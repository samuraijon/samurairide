# Worklog — completed and deferred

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
  the 27 GB workspace (`LIM-016`).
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
