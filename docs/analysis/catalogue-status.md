# The 42-study catalogue — state and prerequisite, row by row

> `GR-009`. §23 quotes 43 studies; the tables there name **42** (41 in the branch rows plus
> aero-per-euro in the prose). The arithmetic is corrected here and in plan rev 18. On rev 66 the
> catalogue closes: **25 are executed**, **none is executable from data already held**, and **17
> carry a written disposition** saying what the row would have measured, which sources were searched
> with their URLs, and why no honest chart can be built. No row is marked done without a chart
> record, a hashed table and a rendered page; no row is left merely "blocked".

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
