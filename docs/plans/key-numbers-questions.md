# Key-number pages: the questions to ask

A key-number page is one question, answered by a small set of measured numbers, each with a source,
a sample and a limit. The question comes first. The chart follows.

This file lists the questions worth asking in each branch. Each row names the number that would
answer it and its status:

- **CH-xxx** — already answered and published.
- **held** — the data is registered; only the work is missing.
- **needs** — a named source is missing. The row says which one.

A row marked *held* is a build task, not a research task. Start there.

---

## 1. Machine

| # | Question | The number that answers it | Status |
|---|---|---|---|
| M1 | What tyre width does each bike category ship with? | median tyre width, mm, by category | CH-027 |
| M2 | Does a gravel bike really sit higher and longer than a road bike? | stack and reach, mm, by category | CH-026 |
| M3 | What does a bike cost now against 2015? | median price by model year, in 2015 money | CH-030 |
| M4 | How much does a road bike weigh at each price band? | median mass, kg, by price band | held: `DT-027` has mass for part of the corpus |
| M5 | Has the frame material changed in twenty years? | share of new models by material, by year | held: `DT-027` material field |
| M6 | Which wheel size won? | share of models by wheel size and year | held: `DT-027` |
| M7 | How many gears does each category carry? | median cog count and range by category | needs: a drivetrain field check on `DT-027` |
| M8 | Do e-bikes cost more per kilogram? | price per kg, e-bike against pedal bike | needs: e-bike rows are excluded from `DT-027` |

## 2. Kit

| # | Question | The number that answers it | Status |
|---|---|---|---|
| K1 | How old is the average kit brand? | median founding year, and the oldest brand | CH-013 |
| K2 | How long does a kit deal last? | median deal length, seasons | CH-004 |
| K3 | Do winning teams keep their kit maker longer? | median deal length, winners against non-winners | held: `DT-033` and `DT-003` |
| K4 | Which country supplies the peloton's kit? | share of suppliers by country | held: `DT-031` |
| K5 | How many kit brands sit inside one group? | brands per parent company | CH-014 |
| K6 | What colour is the peloton? | share of jersey area by colour family | CH-005 |
| K7 | Does a sponsor stay longer than a kit maker? | median years, sponsor against supplier | CH-019 and CH-004 |
| K8 | Do women's teams get fewer suppliers? | suppliers per team, women against men | needs: only one women's team is in `DT-032` |

## 3. Rider

| # | Question | The number that answers it | Status |
|---|---|---|---|
| R1 | How much power can a rider hold for an hour? | watts per kilogram, distribution | CH-032 |
| R2 | At what age do riders win? | median winner age, by race class | CH-002 |
| R3 | How long does a pro career last? | median career length, seasons | CH-008 |
| R4 | How many riders ever win a race? | share of riders with at least one win | held: `DT-007` |
| R5 | Which nations produce the most pros? | riders per country, per million people | held: `DT-011` plus population |
| R6 | Is the peloton getting older? | median rider age by season | held: `DT-011` and `DT-003` |
| R7 | Does an early win predict a long career? | career length, winners against non-winners | held: `DT-007` and `DT-008` |
| R8 | What share of the peloton is women? | women's share of registered riders | needs: only one women's team is in `DT-032` |

## 4. Racing and events

| # | Question | The number that answers it | Status |
|---|---|---|---|
| E1 | Has winning speed plateaued? | km/h by edition, with distance beside it | CH-016 |
| E2 | What does a metre of climb cost? | seconds per metre of climb | CH-017 |
| E3 | Do home riders win more? | home-win share against field share | CH-007 |
| E4 | Do races reuse their routes? | share of re-used route sections | CH-036 |
| E5 | Does weather change the winner's speed? | speed against its race median, by wind and rain | CH-038 |
| E6 | Which grand tour is fastest? | mean winner speed by race, 1990–2026 | CH-001 and CH-015 |
| E7 | Which nation wins most? | wins by winner nationality, by decade | held: `DT-003` |
| E8 | How many race days does a season hold? | editions per season, by class | held: `DT-003` |

## 5. Places, routes and touring

| # | Question | The number that answers it | Status |
|---|---|---|---|
| P1 | How much of EuroVelo is finished? | km by development status, and share certified | CH-028 |
| P2 | How much climbing does a long route ask for? | metres of climb per 100 km | CH-024 |
| P3 | Where is the steepest kilometre? | gradient, %, and its location | CH-011 |
| P4 | How hilly is a bike race? | climb per 100 km, distribution | CH-009 |
| P5 | Is a hilly route a short route? | km of distance per 100 m of climb | CH-012 |
| P6 | When were the routes designed? | route sections by decade of first use | CH-018 |
| P7 | What share of a race route is uphill? | share of distance above 4% gradient | held: DEM tiles plus `DT-017` |
| P8 | How much of the network is traffic-free? | km of path away from motor traffic | needs: OSM highway tags for EuroVelo relations |

## 6. Safety, law and harm

| # | Question | The number that answers it | Status |
|---|---|---|---|
| S1 | How dangerous is cycling per mile? | deaths per billion miles, by year | CH-029 |
| S2 | Which age is hurt most? | casualties by age band, and the KSI share | CH-034 |
| S3 | What hits a cyclist? | casualties by the other vehicle | CH-035 |
| S4 | Does a higher speed limit mean worse harm? | KSI share by posted limit | CH-037 |
| S5 | Where are cyclists hurt? | casualties by junction type, and the KSI share | CH-039 |
| S6 | What hits a cyclist at each junction? | share by junction type and other vehicle | CH-041 |
| S7 | What time of day is worst? | casualties by hour, and the KSI share by hour | held: STATS19 `time` |
| S8 | Is the countryside worse than the town? | KSI share, rural against urban | held: STATS19 `urban_or_rural_area` |
| S9 | Which month is worst? | casualties by month, three-year mean | held: STATS19 `date` |

## 7. Culture and history

| # | Question | The number that answers it | Status |
|---|---|---|---|
| C1 | How much is written about cycling? | articles, words and bytes in the corpus | CH-023 |
| C2 | What do people read? | pageviews per article and per rider | CH-031 |
| C3 | When did "bike" pass "bicycle"? | share of all words, by year | CH-040 |
| C4 | When did "gravel" enter cycling language? | share of all words, by year | needs: a new frozen term list and a Google Ngram fetch |
| C5 | Which language writes most about cycling? | articles per language edition | needs: Wikimedia API count per wiki |
| C6 | Which rider is read most? | pageviews per rider, top 50 | needs: a rider list joined to pageviews |
| C7 | How long is a cycling article? | words per article, distribution | held: corpus census |
| C8 | When did the Tour enter books? | share of all words for "Tour de France" | needs: the term is not in the frozen list |

## 8. Economy and industry

| # | Question | The number that answers it | Status |
|---|---|---|---|
| N1 | Where are bicycles still made in Europe? | production and value added by country | CH-033 |
| N2 | How fast have bike prices risen? | median price by year, in 2015 money | CH-030 |
| N3 | What does a WorldTour team spend? | budget, one season, by team | SRC-005, one year only |
| N4 | Does Europe make or buy its bikes? | trade balance in bicycles, € and units | needs: Eurostat Comext |
| N5 | How many bikes arrive per person? | imports per 1,000 people, by country | needs: Comext plus population |
| N6 | What is a kilogram of bicycle worth? | export value per kg, by country | needs: Comext |
| N7 | How much prize money is there per kilometre? | € per km, by race class | needs: race schedules and prize tables |
| N8 | How many firms build bikes in Europe? | firms and employees, by country | needs: Eurostat structural business statistics |

---

## What each new page needs

A key-number page is a chart page. It needs the same chain as CH-041:

1. a registered table (`DT-xxx`) with a sha256 and a recipe script;
2. a chart page with both axes titled, a source, an `n`, a method and a limit;
3. a row in `data/charts.csv`, a card on `/charts/`, an entry in the branch and a study entry;
4. an analysis note in `docs/analysis/`;
5. `project_figures` → `qms-check` → `build` → a look at the page.

Rule: no page from a *needs* row until the source is registered and its licence is stated.

## Order of work

Start with the rows that need no new source, because each is one honest number the site already owns:

1. **S7, S8, S9** — hour, rural/urban and month from the STATS19 files in hand. Three key numbers
   from one table, one script.
2. **R4, R6, R7** — wins share, peloton age and early-win survival from `DT-007`, `DT-011`, `DT-008`.
3. **K3, K4** — deal length by winning record, and supplier country from `DT-031` and `DT-033`.
4. **M4, M5, M6** — mass, material and wheel size from `DT-027`, after a field check.
5. **E7, E8** — wins by nation and race days per season from `DT-003`.

The **needs** rows wait for a licence check. Comext is the largest prize: four of the eight Economy
questions become answerable with one Eurostat extract.
