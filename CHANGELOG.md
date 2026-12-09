# Changelog

All published changes. Corrections are listed as corrections, not as improvements.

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
mirrored), the larger Wikimedia Commons jersey and template crawl (`SRC-008`, Class A, still rate-limited
under `GR-002`/`GR-012`), and ProCyclingStats' "shirts per season" pages — the only near-complete team ×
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
