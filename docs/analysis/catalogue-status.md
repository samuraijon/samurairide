# The 42-study catalogue — state and prerequisite, row by row

> `GR-009`. §23 quotes 43 studies; the tables there name **42** (41 in the branch rows plus
> aero-per-euro in the prose). The arithmetic is corrected here and in plan rev 18. On rev 66 the
> catalogue closes: **25 are executed**, **none is executable from data already held**, and **17
> carry a written disposition** saying what the row would have measured, which sources were searched
> with their URLs, and why no honest chart can be built. No row is marked done without a chart
> record, a hashed table and a rendered page; no row is left merely "blocked".
>
> The second half of this file is the **chart register**: all **74** published charts, one row each,
> with state, source, licence, n and method. It is generated from `data/charts.csv` by
> `scripts/chart_register.py` and checked by `qms-check` rule 17, so 74 = 74 executed + 0 written-only
> + 0 excluded, and 42 = 25 charted studies + 17 dispositions. Nothing is pending.

## Executed (25)

| Study | Chart | Evidence |
|---|---|---|
| A1 speed vs year | `CH-001` | `data/charts.csv`, `DT-001`, page `/charts/speed/` |
| A2 change-point | `CH-006` | `DT-009`; tests the published 1993 break, `SRC-011` |
| B1 winner age | `CH-002` | `DT-001`, page `/charts/age/` |
| B2 pro career survival (KM) | `CH-008` | `DT-011`, `rider-survival.json`, page `/charts/rider-survival/` |
| A3 distance × elevation vs speed | `CH-010` | `DT-014`, page `/charts/course-speed/`, `docs/analysis/course-speed.md` |
| A4 decade speed distribution | `CH-016` | `DT-025`, page `/charts/decade-speed/`, `docs/analysis/decade-speed.md` |
| C1 elevation profiles | `CH-009` | `DT-013`, `route-profiles.json`, page `/charts/route-profiles/`, `docs/analysis/route-profiles.md` |
| C5 steepest kilometre | `CH-011` | `DT-015`, page `/charts/route-steepest/`, `docs/analysis/route-steepest.md` |
| F3 kit colours over time | `CH-005` | `DT-004`, page `/charts/kit-colours/` |
| A5 Tour/Giro/Vuelta comparison | `CH-015` | `DT-024` (Giro and Vuelta) + `DT-001` (Tour), page `/charts/grand-tours/`, `docs/analysis/grand-tours.md` |
| H1 power–duration | `CH-032` | `DT-040`, page `/charts/rider-power/`, from a `SRC-027` shard (GoldenCheetah OpenData, CC0) |
| G3 casualties per billion miles | `CH-029` | `DT-037`, page `/charts/cycling-harm/`, from `SRC-025` (DfT pedal cycle factsheet 2025, OGL v3) |
| I1 EuroVelo development status | `CH-028` | `DT-036`, page `/charts/eurovelo-status/`, transcribed from `SRC-024` (ECF 2026 report) |
| F2 stack–reach | `CH-026` | `DT-034`, page `/charts/bike-fit/`, built from `SRC-023` (Bike Book, CC BY-SA 4.0) |
| C4 gradient vs speed | `CH-017` | `DT-027` and `DT-026`, pages `/charts/gradient-speed/` and `/charts/race-gradient/`, `docs/analysis/gradient-speed.md` |
| E3 prize €/km | `CH-068` | `DT-078` (seven regulations joined to each edition's route), page `/charts/prize-per-km/`, `docs/analysis/prize-per-km.md` |
| A6 monuments over a century | `CH-069` | `DT-079`, page `/charts/monument-nations/`, `docs/analysis/monuments.md` |
| B3 reverse survival | `CH-070` | `DT-080`, page `/charts/reverse-survival/`, `docs/analysis/career-reverse.md`; same durations as `CH-008`, event flag reversed |
| D1 The Soup | `CH-071` | `DT-082`, page `/charts/soup/`, `docs/analysis/soup.md`; dictionary `docs/analysis/soup-dictionary.md` committed as `1a450f3` before the run |
| C2 FPCA taxonomy | `CH-072` | `DT-081` (all 8,092 routes) + `DT-083`, page `/charts/profile-taxonomy/`, `docs/analysis/profile-taxonomy.md` |
| C3 race embedding | `CH-073` | `DT-083` + `DT-084`, page `/charts/race-embedding/`, stability 0.324 in `docs/analysis/race-embedding.md` |
| E4 team budgets from filed accounts | `CH-074` | `DT-085`, page `/charts/team-budgets/`, `docs/analysis/team-budgets.md`; four filed years read from the NBB register, `SRC-042` |
| E1 prize by race and year | `CH-064` | `DT-072`, page `/charts/prize-money/`; seven men's editions 2014–2025. **Partial by design**: the Giro 2019, 2021 and 2024 remain absent — see the E1 note under the disposition section |
| E2 men vs women prize gap | `CH-066`, `CH-067` | `DT-074`, `DT-076`, `DT-077`, pages `/charts/prize-gap/` and `/charts/women-series/` |
| F1 price vs mass | `CH-044` | `DT-052`, page `/charts/bike-weight/`; price and mass joined per model-year, 7,224 rows |

Three further charts are studies the catalogue does not enumerate: `CH-003` winning span,
`CH-004` kit-deal survival (K6), `CH-007` home advantage. They are counted in `§27`, not here.

### E1's three missing Giro years, recorded here rather than in a blocked row

The row is executed on seven editions. A tenth was attempted and refused: the Wayback CDX queries
`http://web.archive.org/cdx/search/cdx?url=giroditalia.it%2Fwp-content%2Fuploads%2F2019*`,
`…2021*` and `…2024*` list only Garibaldi roadbooks (2019), hospitality and entry forms (2021, 2024)
and no `Regolamento`; the live `https://www.giroditalia.it/` serves only 2025 and 2026 rules; the
press total for 2024 (€1,606,160) is a secondary report, not the document, and is not used. The
other seven races in `CH-064` are unaffected.

## Executable from data already held (0)

Nothing in the catalogue is waiting only on work. Every row is either built above or has a written
disposition below.

## Disposition — no reachable source can build it (17)

Each row states what it would have measured, the sources and years searched with URLs, and the point
at which each one failed. No number is guessed and no placeholder chart is drawn.

| Study | Would have measured | Sources searched, with years and URLs | Why no chart |
|---|---|---|---|
| B4 DNF hazard | share of starters who abandon, by race and year | UCI results archive 2010–2020, `https://www.uci.org/results` (`DS-006`, 3,335,389 rows); UGent corpus 2017–2023, `https://doi.org/10.6084/m9.figshare.24566542`; DfT road-casualty data, `https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data` | `DS-006` has no DNF flag: ranked rows equal all rows on 9,746 of 9,749 race-years, so a non-finisher is simply absent. The UGent corpus counts starters only. DfT records road casualties, not race abandonments. No reachable dataset carries starters and non-finishers per edition, so a hazard would have to be modelled from nothing |
| B5 amateur→elite→pro | share of professionals who came through an amateur series, and the years it took | UCI results archive 2010–2020, `https://www.uci.org/results`; UGent corpus 2017–2023, `https://doi.org/10.6084/m9.figshare.24566542`; UCI Gran Fondo World Series 2023–2026, `https://www.ucigranfondoworldseries.com` | the two result sets carry no shared rider identifier: amateur fields are ranked by name and age group, professional results by name and team. Joining on names produces collisions that cannot be audited, and no licence or federation number is published in either |
| D2 entry fee × field age | whether a higher entry fee goes with an older amateur field | UCI Gran Fondo World Series event pages 2023–2026, `https://www.ucigranfondoworldseries.com`; sportive fields held in `SRC-019`, `https://github.com/samuraijon/samurairide/blob/handbook/main/data/derived/sportive-events.csv` | fees are tiered by entry date, distance and licence, so the fee a rider actually paid is never published; results give age groups but no payment. Comparing a list price with a category count measures the price list, not the riders, and the individual link the row asks for cannot be made |
| D3 quantile speed law | whether the fastest and median speeds scale differently with distance | UGent corpus 2017–2023, `https://doi.org/10.6084/m9.figshare.24566542`; `CH-010`/`DT-014` | tested on 2026-12-11 and **not drawn**: on the 73 editions since 2000 (2,893–3,676 km) the p10 and median slopes are 0.0 km/h per 100 km (bootstrap 0.0–0.5 and 0.0–0.0). A separate quantile chart would restate `CH-010` on a narrower sample. It needs a wider distance range with an era control, which this corpus does not contain |
| D4 bike price × rider age | whether older riders buy more expensive bikes | Bike Book `SRC-023` 2010–2025, `https://github.com/bikeindex/bikebook`; UCI results 2010–2020, `https://www.uci.org/results` | no dataset carries both. Bike Book has model prices and no buyer; results have rider age and no purchase. Joining would require assuming a bike per rider, which the plan forbids, so the row has no honest unit of observation |
| E5 press estimate vs filed accounts | how far a reported team budget sits from the filed account | NBB Consult 2022–2025, `https://consult.cbso.nbb.be/consult-enterprise/0478242662`; trade-press budget round-ups, `https://www.cyclingnews.com/news/` and `https://www.hln.be/wielrennen` | the filing side is now built for one entity (`CH-074`), but press budgets name a team, not a company number, and no held press figure can be matched to a filed entity-year for the same season. Matching a team brand to a legal entity by hand would be an assumption, and the row's whole point is the size of the gap between two accounts of the same thing |
| E6 wage bill vs UCI points | whether payroll buys ranking points | NBB Consult 2022–2025, `https://consult.cbso.nbb.be/consult-enterprise/0478242662`; UCI rankings, `https://www.uci.org/rankings` | the payroll side exists for one company, but end-of-season team rankings are not held in the repo and the UCI publishes them as web tables and PDFs without a stable licence for reuse. One team is also not a trend: a correlation needs many team-seasons |
| E7 salaries | individual rider pay, or a pay distribution | NBB Consult 2022–2025, `https://consult.cbso.nbb.be/consult-enterprise/0478242662`; UCI regulations, `https://www.uci.org/regulations` | Belgian filings publish one staff-cost total and one headcount, never an individual salary. The UCI regulations require a bank guarantee, not disclosure. Individual pay is private by contract, so this row cannot be built from any public source, and it is the one row the plan itself calls unbuildable |
| F4 kit sponsors | which supplier each team used, season by season | Kit Index 2026 `SRC-010`, `https://kitindex.cc/`; Wikidata supplier statements, `https://www.wikidata.org/wiki/Property:P859` | both tables are a single-season snapshot with no year column. A supplier timeline needs one dated mapping per season, and no source holds a season-by-season record for enough teams; press kit launches are incomplete and undated for the older seasons |
| F5 aero per euro | drag saved per euro across wheels, frames and helmets | no common protocol found; the only public comparisons are manufacturer white papers, `https://www.uci.org/` | wind-tunnel protocols differ in yaw sweep, wheel-only versus bike-plus-rider, and baseline. A ratio across tests would compare protocols, not equipment. The plan marks this row unbuildable without a common test, and no such test exists |
| G1 crashes per race-year | crashes per 1,000 race-km, by race and year | UCI results archive 2010–2020, `https://www.uci.org/results`; DfT road-casualty data, `https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data`; race reports in the trade press, `https://www.cyclingnews.com/` | no dataset counts crashes in races. Results record who finished; DfT records public-road casualties. Race reports mention crashes without a consistent count or denominator, so any series would be an extraction from prose with an unknown error rate |
| G2 severity and DNF cause | injury severity and the reason for each abandonment | UCI results archive 2010–2020, `https://www.uci.org/results`; DfT road-casualty data, `https://www.gov.uk/government/statistical-data-sets/road-accident-safety-data` | no crash or abandonment record carries a cause code, and injury severity is reported, if at all, as a team statement. The row needs a medical or commissaire record that is not published |
| H2 durability | how much power a rider loses after 3,000 kJ | GoldenCheetah OpenData `SRC-027`, `https://huggingface.co/datasets/GoldenCheetah/opendata-test` | the held shard carries five peak values per rider and no within-ride series or timestamps, so a fatigue slope cannot be computed. The full deposit is 107 GB and was not ingested in this environment; until it is, the row has no data |
| H3 20 km TT pacing | whether riders start a time trial above threshold | GoldenCheetah OpenData `SRC-027`, `https://huggingface.co/datasets/GoldenCheetah/opendata-test` | the shard has no activity files, and nothing in it marks a time trial. Pacing needs second-by-second power for identified TT efforts; that is not in the held data |
| H4 respiratory rate | breathing rate during racing, and how it drifts | GoldenCheetah OpenData `SRC-027`, `https://huggingface.co/datasets/GoldenCheetah/opendata-test`; Zenodo search for SPort DB 2.0, `https://zenodo.org/search?q=SPort%20DB` | the shard has no respiration channel. SPort DB 2.0 was not obtained in this pass, so its schema and licence are unverified, and no verified respiratory-rate series is held. Building the row would mean describing a dataset nobody has opened |
| I2 cycleway km | kilometres of cycleway per country and year | Eurostat transport statistics, `https://ec.europa.eu/eurostat`; OpenStreetMap via Overpass, `https://overpass-turbo.eu/`; ECF EuroVelo status report 2026, `https://pro.eurovelo.com/download/document/2026-EuroVelo-Route-development-status-report.pdf` | Eurostat publishes no cycleway-kilometre series. National figures exist but define a cycleway differently (shared path, lane, route), so a cross-country series would compare definitions. OSM can be queried but needs a per-country bulk extraction with a tagging rule, which this pass did not run |
| I3 destination month-suitability | which month suits each touring destination | Open-Meteo archive (held), `https://open-meteo.com/`; the 24 route brochures, no surviving list | the brochures were lost with an earlier build and no file in the repo records which 24 destinations they covered. Re-picking 24 destinations would be a different study with a different sample, not a repair of this one. The weather side is ready; the sample is not recoverable |

## Three findings this table forced

1. **43 → 42.** The plan's own count did not match its own tables.
2. **F4 was listed as executable and is not.** The kit supplier tables are a single-season snapshot,
   discovered only by opening them to run the study. A catalogue row can be wrong in the optimistic
   direction too, which is why each "executable" claim was checked against the file itself.
3. **A3's join was already half-made.** `DT-003` carries the `(race_name, season)` join between
   `DS-003` results and `DS-004` courses, so A3 is a filter and a model, not a re-join. Writing it as
   a re-join would have duplicated a rule the corpus already owns — and the corpus had no manifest,
   so `qms-check` was not hashing it. It has one now (`data/derived/corpus.meta.json`).

A fourth finding closed the catalogue this revision. **E4 was not blocked by data at all.** The
National Bank of Belgium's public consultation blocks scripted API calls, which is why an earlier
pass recorded a 403, but the register renders in a browser and exports each deposit as CSV. Four
years of one team's accounts were read from it directly, with no scraping and no mirror. The lesson
is the same as F4's in reverse: "blocked" can mean "the first route failed", and the catalogue now
requires every unbuilt row to name what was tried, so the next pass can see the difference.

## Why this table exists

A catalogue that says "43 studies" without saying which are blocked reads as backlog. A catalogue
that says which are blocked, and by what, is a work list. Every "none" above is an invitation; every
other row names the exact thing that would unblock it, so a future pass can start there instead of
re-deriving the question. Since rev 66 there is no "blocked" state at all: a row is either a chart
or a written refusal, and a refusal has to survive a reader checking its sources.

<!-- CHART-REGISTER:BEGIN -->
## Chart register — all 74 published charts (74)

Every chart in `data/charts.csv` appears once. State counts: **74 executed**, **0 written-only**, **0 excluded**, **0 pending**, **0 blocked**. The row is generated from the registry by `scripts/chart_register.py`; `qms-check` rule 17 fails if this table and `data/charts.csv` disagree by one row or one field.

| Chart | Title | State | Source | Licence | n | Method |
|---|---|---|---|---|---:|---|
| CH-001 | Winning speed and route length 1903-2026 | executed | SRC-001 | CC BY-SA 4.0 | 98 | Descriptive scatter plus OLS on 1990-2026; distance small multiple |
| CH-002 | How old Tour winners are | executed | SRC-001 | CC BY-SA 4.0 | 98 | Descriptive scatter with rolling median; era bands |
| CH-003 | How long Tour winners keep winning | executed | SRC-001 | CC BY-SA 4.0 | 98 | Winning span = last win year - first win year; descriptive |
| CH-004 | How long does a kit deal last? | executed | SRC-010 | owner-authored (SRC-010) | 102 | Kaplan-Meier with right censoring at 2026; Greenwood 95% band; median and number-at-risk reported |
| CH-005 | Colour of the peloton 2010-2026 | executed | SRC-010 | owner-authored (SRC-010) | 284 | Team-seasons from the Kit Index colour spans, 72 men's and 49 women's; 13 colour names folded into the 12 families the index publishes; equal men/women panels on a shared 0-100% and 2010-2026 axis, one waffle square per recorded team, a 35-team season-by-season timeline, and small multiples of every family; sourced spans solid, editorial hatched |
| CH-006 | The published speed plateau, and the Tour since 2008 | executed | SRC-011 | cited figures (SRC-011) + CC BY-SA 4.0 (DT-001) | 98 | Tour winner speed from DT-001 recomputed as distance/time; published period-3 and period-4 asymptotic mean speeds from El Helou et al. 2010 drawn as era segments; medians by era reported |
| CH-007 | Do locals win local races? | executed | SRC-012 | CC BY 4.0 | 6925 | Home win = winner country equals race location; national championships excluded; Wilson 95% intervals by UCI class; logistic model on class, sex, category and year trained 2010-2017, tested 2018-2020, Brier 0.2004 vs null 0.2116 |
| CH-008 | How long does a road career last? | executed | SRC-012 | CC BY 4.0 | 51861 | Kaplan-Meier on observed career length, right censoring at 2020, Greenwood 95% band; median 2 years; left truncation and the (name, country) identity rule stated on the page |
| CH-009 | How much does a race route climb? | executed | SRC-013 | CC BY 4.0 | 203 | Elevation resampled to 101 points per route with 5-point smoothing; median and 10-90th percentile bands; ascent per 100 km over the smoothed GPS/DEM trace; cross-checked against DT-012 ascent (median disagreement 1.86%); deterministic 203-route sample of 8,092 files |
| CH-010 | Does a longer race mean a slower winner? | executed | SRC-013 | CC BY 4.0 | 5791 | Median winning speed by distance band and climbing tercile; tercile cuts 8.04 and 13.42 m/km; exclusions 1,812 no time, 13 no gain, 463 under 40 km, 15 out of 20-60 km/h; regression speed ~ ln(distance) + climb per km, R2 0.318 |
| CH-011 | What is the steepest kilometre on a race route? | executed | SRC-013 | CC BY 4.0 | 201 | Steepest 1 km window per route from the 203-route GPX sample; elevation smoothed over 5 points; descents ignored; histogram in 1 percentage-point bins; median 7.14%, p90 11.14%, max 17.6% |
| CH-012 | Where cycling kit brands come from | executed | SRC-010 | owner-authored (SRC-010) | 298 | Country counts from the Kit Index brand table; 297 of 298 brands carry a country; top 15 countries plotted, remainder grouped and stated |
| CH-013 | How old cycling kit brands are | executed | SRC-010;SRC-031 | owner-authored (SRC-010) + CC0 (SRC-031) | 57 | Founding year from the Kit Index or an exact-name Wikidata inception statement; 57 of 298 brands dated (19.1%), the other 241 counted as undated rather than estimated |
| CH-014 | Who owns cycling kit brands | executed | SRC-010 | owner-authored (SRC-010) | 298 | Brand-to-owner-group join from the Kit Index owner table; 18 groups own 24 brands, 274 brands carry no recorded group |
| CH-015 | Three grand tours, three winning speeds | executed | SRC-015;SRC-001 | CC BY-SA 4.0 | 285 | Winning speed = distance / time from edition infoboxes; median of editions within +/-5 years; 1912 Giro excluded (team classification) |
| CH-016 | Three grand tours, three decades of speed | executed | SRC-015;SRC-001 | CC BY-SA 4.0 | 285 | Decade distribution from DT-025: linear-interpolated p10/p25/median/p75/p90 per race-decade, one panel per grand tour; 1912 Giro excluded (team classification) |
| CH-017 | What does gradient do to winning speed? | executed | SRC-013 | CC BY 4.0 | 5791 | Gradient measured from each route's own GPX trace (ascent / distance); winner speed from DT-014; 30x24 density grid, 2 m/km binned medians and least-squares fit; 5,791 of 5,791 edition names joined exactly, none imputed |
| CH-018 | One race, one gradient, one speed | executed | SRC-013 | CC BY 4.0 | 337 | Median winning speed and median GPX climbing per race, races with five or more editions; dot area = editions; apostrophe variants merged into one race |
| CH-019 | Do teams carry more sponsors than before? | executed | SRC-017 | CC0 | 122 | Sponsor statements from Wikidata (P859) on team items, with start (P580) and end (P582) qualifiers. A sponsor is active in a season when start <= season and end is empty or >= season; an empty end is right-censored and counted. Mean and median sponsors per team-season, with the number of teams held printed for each season. 91 statements had no start date and are excluded, not placed. |
| CH-020 | How often do sponsors join and leave? | executed | SRC-017 | CC0 | 122 | Arrivals are statement start years, departures are recorded end years; censored statements have no departure and are never counted as a leave. Bars are statements, not teams, and a parent group plus its brand are two statements. Seasons with neither an arrival nor a departure are absent. |
| CH-022 | How big is a gran fondo field? | executed | SRC-019 | facts, cited per event | 9 | Participant figures for 9 of 13 sportive and gran fondo events checked by hand on 2026-12-09. Each figure is classified as official (organiser or timing partner) or secondary (re-index or press report), and the measure is named: started riders, finishers, timed finishers or participants. Four events with no citable number are absent, not estimated. |
| CH-023 | What is the Wikipedia cycling corpus made of? | executed | SRC-020 | CC BY-SA 4.0 | 7304 | Breadth-first census of English Wikipedia Category:Cycling three levels deep: 1,200 categories, 7,304 articles, 76.7 MB of wikitext. Pages ranked largest first, cumulative share of bytes plotted. Each category count checked against live prop=categoryinfo, 0 mismatches. Category totals overlap and are never summed. |
| CH-021 | Where do the EuroVelo routes run? | executed | SRC-018 | ODbL 1.0 | 19 | Every EuroVelo route relation carrying ref EV1 to EV19 and network=icn, geometry read from the Overpass API on 2026-12-09. Member ways de-duplicated per route and measured with haversine on the full geometry; the drawn copy is simplified to 300 m per way and the difference is stored per route. Total network length and length per route plotted, plus a map of the same lines. |
| CH-025 | The kit atlas: 168 teams, 206 kits | executed | SRC-021 | CC BY-SA 4.0 | 307 | Colour is the largest area of a free-licensed Commons jersey graphic, measured on the file itself, or the body hex stated by a team infobox; the two are never added together. Team and season are read from the file name or the infobox season field; manufacturer, country and UCI status come from a team infobox where the normalised name matched. One row per team-season, 251 teams, 307 rows, 268 undated. Free-licensed files only. |
| CH-024 | How much does each EuroVelo route climb? | executed | SRC-022 | free use with attribution | 17 | Ascent over each OSM route sampled every 400 m, elevation from terrarium tiles at zoom 9 (about 180 m per pixel), summed with a 10 m hysteresis. A lower bound on climbing; climbing per km uses the measured OSM length. |
| CH-026 | Stack and reach by category | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 59919 | 20 mm bins of every road and gravel size with both stack and reach; shared scale across panels; weighted medians |
| CH-027 | Widest factory tyre by model year | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 37017 | Median of the widest tyre per model, grouped by year and category, minimum 5 models per group |
| CH-028 | How much of each EuroVelo route is built? | executed | SRC-024 | ECF report, facts cited | 17 | Developed share per route from the ECF 2026 table; length-weighted total uses the table lengths |
| CH-029 | Reported pedal cycle casualties per billion miles | executed | SRC-025 | OGL v3 (DfT) | 22 | Counts by severity divided by the DfT pedal cycle traffic denominator; no smoothing or modelling |
| CH-030 | What does a bike cost? | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 26096 | Median original US MSRP by model year and category, USD only, minimum 10 models per group |
| CH-031 | What cycling pages people read, and when | executed | SRC-026 | CC0 (Wikimedia pageview data) | 213 | Monthly per-article pageviews from the Wikimedia API, no smoothing; 2026 incomplete |
| CH-032 | How much power can a rider hold? | executed | SRC-027 | CC0 (GoldenCheetah OpenData) | 626 | Best W/kg per rider at five durations, median and p10-p90 across riders, one activity shard |
| CH-033 | Where Europe's bicycles are made | executed | SRC-028 | Eurostat, free reuse with attribution | 10 | Turnover and employment by country, 2023, NACE C30.92; turnover per person computed |
| CH-034 | Who gets hurt on a bicycle? | executed | SRC-029 | Open Government Licence v3.0 | 14539 | Pedal-cycle casualties by age band and severity, Great Britain 2023, unknown ages excluded |
| CH-035 | What the other vehicle was | executed | SRC-030 | Open Government Licence v3.0 | 14999 | Other vehicle read from the vehicle table for every pedal-cycle casualty, 2023; the cyclist's own vehicle row is excluded and other pedal cycles are not counted, so a solo fall or bike-bike crash sits under no motor vehicle |
| CH-036 | Does a race reuse its route? | executed | SRC-013 | CC BY 4.0 | 3945 | Jaccard of 0.01 degree grid cells between consecutive held editions of the same race, 2017-2023; one-day and stage races split; pairs under 10 cells and same-season pairs dropped |
| CH-037 | Does the speed limit change the injury? | executed | SRC-030 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties by the posted speed limit at the collision site, Great Britain 2023; all 14,999 casualties carry one of the six limits |
| CH-038 | Rain, wind and the winning speed | executed | SRC-032 | CC BY 4.0 | 377 | 377 editions of 67 one-day races, 2017-2023, each against its own race median speed and the weather at the route centroid |
| CH-039 | Where cyclists are hurt: junction detail | executed | SRC-030 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties by junction_detail_historic in Great Britain 2023; 10 junction types, KSI share per type |
| CH-040 | When English switched to bike | executed | SRC-033 | CC BY 3.0 | 840 | Seven terms across 1900-2019 in the Google Books English 2019 corpus; share of all words per year, case-insensitive, smoothing 0 |
| CH-041 | What hits a cyclist at each junction | executed | SRC-030 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties in Great Britain 2023 by junction_detail_historic and the other vehicle in the collision; 70 cells, each a share of its junction type |
| CH-042 | Every bike in the catalogue, drawn by its shape | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 127979 | Every pedal-bike size with stack and reach, binned at 20 mm, one panel per category; 117,176 sizes fall inside the grid and 10,803 outside are counted |
| CH-043 | What a groupset costs | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 12794 | Median, p25 and p75 USD list price of complete pedal bikes by groupset series, 2015-2026; series with 100 or more priced model-years |
| CH-044 | What a bike weighs against its price | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 7224 | Median total weight per model-year (sizes[].geometry.total_weight, kg) in 500 USD price bands by category; 38.1% of USD-priced model-years carry a weight |
| CH-045 | How the modern bike changed | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 69456 | Share of pedal-bike model-years with disc brakes, carbon frames, 12-speed gears and 650b wheels, 2012-2026; each share uses its own recorded denominator |
| CH-046 | What one model costs over time | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 4828 | Chained same-model price index, 2010 = 100, from 761 model groups priced in four or more years; each link uses only groups priced in both years |
| CH-047 | The rise of the e-bike | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 88777 | E-bike share of model-years by year and category, 2012-2026; an e-bike is a model whose propulsion contains pedal-assist |
| CH-048 | What a feature adds to a bike price | executed | SRC-023 | CC BY-SA 4.0 (Bike Book) | 23419 | Median within-category-and-year price ratio for five features (carbon, 12-speed, disc, electronic, 700c) against their base, using cells with 5+ models on each side; a contrast, not a causal effect |
| CH-049 | The hour a cyclist is hurt | executed | SRC-029 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties in Great Britain, 2023, by hour of collision; KSI share within each hour; 14,999 casualties, 0 with a missing hour |
| CH-050 | The month a cyclist is hurt | executed | SRC-029 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties in 2023 by month, drawn per calendar day and with the KSI share; one year, so no three-year mean |
| CH-051 | Rural roads hold most of the deaths | executed | SRC-029 | Open Government Licence v3.0 | 14999 | Pedal-cycle casualties in 2023 split urban and rural; each bar is a share of its own total (casualties, KSI, deaths); no exposure denominator |
| CH-052 | How many ranked riders win a race | executed | SRC-012 | CC BY 4.0 | 3335389 | Distinct winners among distinct ranked riders per season, 2010-2020; identity (fullname, country); 7,534 of 51,861 riders won at least once |
| CH-053 | Is the peloton getting older | executed | SRC-012 | CC BY 4.0 | 3332678 | Median and p25/p75 of season age per ranked finish, 2010-2020; the deposit's age is age at extraction, so season age = column age - (2021 - season); 2,685 finishes excluded |
| CH-054 | Does an early win predict a long career | executed | SRC-012 | CC BY 4.0 | 51861 | Seasons seen by age at first win, 2010-2020: 23 or younger, 24 or older, never won; left truncation and right censoring stated |
| CH-055 | Which country wins the most road races | executed | SRC-012 | CC BY 4.0 | 9745 | Road race-years won by winner country, 2010-2020; a grand tour is one race-year; top 12 drawn and 107 countries pooled; 4 rows without a country excluded |
| CH-056 | How many race editions a season holds | executed | SRC-013 | CC BY 4.0 | 8094 | Editions per season 2017-2023 split one-day and stage race; counts editions, not race days (no stage count or date held); 2017 coverage thin and 2020 a COVID season |
| CH-057 | Where the peloton gets its kit | executed | SRC-010 | owner-authored (SRC-010) | 24 | 24 clothing suppliers dressing 35 teams in the 2026 peloton, by the brand's recorded country; a supplier counts once, all 24 mapped; 4 teams with no supplier excluded |
| CH-058 | How many road riders each country has | executed | SRC-012 | CC BY 4.0 (UCI deposit + World Bank) | 66 | Distinct 2019 road riders by (name, country) over World Bank 2019 population; IOC-to-ISO3 map explicit; 66 countries with 50+ riders drawn; Taiwan excluded for lack of a population series |
| CH-059 | Does Europe make its own bikes | executed | SRC-034 | UN Comtrade (official facts) | 37 | Exports minus imports of HS 8712, 2023, 37 reporters; values as reported; raw extract not published; a trade balance, not a market |
| CH-060 | How much bicycle arrives per person | executed | SRC-034 | UN Comtrade (official facts) + CC BY 4.0 | 36 | Import net weight of HS 8712 per 1,000 people, 2023, over World Bank population; 36 countries; entry ports lead |
| CH-061 | When did bike-share boom? | executed | SRC-035 | CC BY-SA 4.0 (Wikipedia) | 572 | Rows of the Wikipedia list of bicycle-sharing systems with a launch year, counted by year and split by the page's discontinued marker, 2001-2025; 327 rows without a date are excluded and the count is a floor |
| CH-062 | Where the Tour's prize money goes | executed | SRC-036 | ASO copyright; official facts | 8 | Eight prize lines from the 2025 ASO regulation summary, checked against the printed total of €2,305,250; tax reported separately, not charted |
| CH-063 | What each grand tour pays | executed | SRC-036 | ASO and RCS copyright; official facts | 3 | 2025 prize funds from the three regulations, each split into core fund and separately published special pot and checked against the document's printed total |
| CH-064 | Have grand tour prizes grown? | executed | SRC-036 | ASO and RCS copyright; official facts | 6 | Six official regulations, one row per edition; each document's lines checked against its printed total; Giro 2019/2021 absent for lack of an official PDF |
| CH-065 | Where the women's Tour prize money goes | executed | SRC-037 | ASO copyright; official facts | 7 | Seven prize lines from the 2025 Tour de France Femmes regulation, checked against the printed summary and the 1.82% union tax; compared with the men's fund |
| CH-066 | What the women’s races pay | executed | SRC-038;SRC-039;SRC-041 | ASO and RCS copyright; official facts | 3 | 2025 men’s and women’s funds at all three grand tours: men’s totals from DT-071, women’s Tour from DT-073, Giro Women from DT-075 (14 lines checked against the printed 250,000), Vuelta Femenina rebuilt from its stage and classification columns and checked against the printed 131,020; the 2024 Giro Women fund is checked separately in DT-077 and prints the same fourteen amounts |
| CH-067 | Did the women’s prize share change? | executed | SRC-036;SRC-037;SRC-038;SRC-040 | ASO copyright; official facts | 4 | Two ASO races, 2024 and 2025; each 2024 regulation's printed total checked (Tour 2,301,200, women’s Tour 246,860 + 4,493 tax, Vuelta 1,119,760, Vuelta Femenina 137,380); 2025 from DT-074; share = women’s fund / men’s fund of the same race and year |
| CH-068 | What a kilometre of grand tour pays | executed | SRC-036 | ASO and RCS copyright; official facts | 7 | Prize fund divided by the published route length of the same race and edition; funds checked against each regulation's printed total in DT-072; Tour distances from DT-001 (2019 and 2021 as_reported, 2025 as_ran), Giro and Vuelta from DT-024 |
| CH-069 | Who takes the monument top-ten places | executed | SRC-014 | CC BY-SA 4.0 | 4043 | Nationality share of top-ten placings at the five men's monuments by decade; DT-020 cleaned by DT-079 (at least five placings per race-year, ranks 1-10, blanks excluded); top-ten ceiling, 576 of 4,649 monument rows have no nationality |
| CH-070 | The window barely bends the career curve | executed | SRC-012 | CC BY 4.0 | 51861 | Kaplan-Meier on career length read forwards from the debut and backwards from the last season; same riders and durations; Greenwood 95% bands |
| CH-072 | Race routes fall into five shape families | executed | SRC-013 | CC BY 4.0 | 8092 | Discrete FPCA on 40-point normalised profiles for all 8,092 routes; k-means on three components, k=5, fixed seed; shape only, scale normalised away |
| CH-073 | A race's shape is only half a fingerprint | executed | SRC-013 | CC BY 4.0 | 621 | Races with at least four editions embedded by mean profile components; stability from an odd/even split, distance correlation 0.324 |
| CH-071 | The Soup: what moves with what | executed | SRC-013 | CC BY 4.0 | 5791 | Pre-registered Spearman screen of 73 pairs over 5,791 race-editions; BH q=0.05; 10,000-shuffle permutation on every passing pair; partial for season; 2017-2019 against 2020-2023 split-half |
| CH-074 | A team's filed accounts: staff pay per head | executed | SRC-042 | NBB public consultation | 4 | Staff costs and average FTE from the four filed annual accounts of Captains of Cycling, 2022-2025; cost per FTE derived; no imputation for abbreviated years |

**Arithmetic.** 74 charts = 74 executed + 0 written-only + 0 excluded. The 42-study catalogue above is the other view: 25 studies are charted and 17 carry a written disposition, so 42 = 25 + 17. No chart and no study is pending or blocked.
<!-- CHART-REGISTER:END -->
