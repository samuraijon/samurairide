# PLAN-GRAPHS.md — a chart-first cycling site

*Draft plan v2 — revised after an external audit. Nothing in the site has been built from this document yet.*

---

## 1. The rule

**Charts are the default.** Every public answer is a chart with a caption, a source and an explanation. Raw data grids and spreadsheet dumps are out.

This is chart-first, not table-blind. Three places still need exact values:

1. **Accessible values:** each chart has a text alternative that names the key values and trends, plus a keyboard-accessible way to inspect points. An `aria-label` alone is not enough.
2. **Calculator outputs:** the number a reader typed in and the number that comes out are results, not a data table. They are always visible.
3. **Compact disclosure:** where an exact comparison matters (stage details, calculator working, a chart’s underlying values), a collapsed “values” disclosure may open a small, readable list. It is not a raw export and it is not the default view.

CSV downloads remain available, but they are not the accessibility story: a download is hard to inspect on a phone and does not help a screen-reader user understand the chart.

---

## 2. Audience and first release

**Primary reader:** the data-curious road cyclist — an amateur racer or fan who wants to understand performance, not a researcher looking for a methods paper. Coaches, journalists and students are served by the same pages, but they do not set the default depth.

**First release: one domain, three charts.** Race history is the only domain where the held data is strong enough to prove the whole promise end to end:

1. Winning speed vs year — has it plateaued?
2. Age–performance curves — when do riders peak, and how fast do they decline?
3. Career survival — how long does a professional career last?

Those three share a source family (results + rider register), a cleaning pipeline and a chart idiom. Everything else — maps, equipment markets, doping, physiology, calculators, the 100 studies — stays on the backlog until these three are correct, cited, accessible and explained.

**Go/no-go gate:** if the three charts cannot be supported by consistent fields, a republishable licence and a documented inclusion rule, the release changes domain rather than shipping a weak chart.

---

## 3. Chart grammar

Every chart follows the same anatomy:

- **One question per chart.** The title is the finding; the subtitle is the question.
- **Both axes labelled, with units.** No exceptions.
- **n, source, licence, method** in the caption, plus the date of the data.
- **Uncertainty stated and named** — a 95% CI, a posterior interval, a Kaplan–Meier band and an IQR are not interchangeable. Say which one is shown and what it covers.
- **One unit per y-axis.** Related variables go in aligned small multiples, never a dual axis.
- **Colour is semantic**, colour-blind safe, and consistent across the site.
- **Annotation layer** for structural breaks, rule changes, missing years and outliers.
- **A “why” panel** under the chart: mechanism, competing explanations, what would falsify the reading.
- **A stated comparison.** Every trend or model claim names its baseline. A descriptive chart names its reference group or era instead; it does not need a model baseline.
- **Responsive:** redraws to the container; never stretches a map or distorts an axis. Hover is an enhancement, never the only way to read a value.

Reusable components: `ChartFrame`, `Scatter`, `Line`, `Bar`, `Ridgeline`, `ECDF`, `Survival`, `Forest`, `Heatmap`, `SmallMultiples`, `Map`, `Profile`.

---

## 4. Citation without tables

Each chart caption uses one line:

> **Source:** GoldenCheetah OpenData (6,613 athletes, 2018–2020) · n = 12,480 rides · method: mixed model with rider random effect · chart data: CSV.

The dataset name links to a **dataset card** (prose: coverage, licence, limits), not a table. A DOI or stable URL is always present. If a number is derived, the derivation is named in the method line.

---

## 5. Chart inventory

**Release 1** is the three charts marked **[R1]**. Everything else is backlog. The sensitive items below are explicitly deferred until sourcing and editorial review are defined.

**Deferred pending review or data:** doping charts (“caught vs not” especially), VO₂ max validation and readiness/health estimates, price-vs-performance and aero-per-euro (market definition and product matching), and any rider-level health inference. These are not launch material.

### Performance over time
- **[R1] Winning speed vs year** — scatter + segmented trend + CI; annotate wars, equipment eras and rule changes.
- **Speed distribution by decade** — ridgeline or ECDF small multiples; median and quartiles marked.
- **Plateau test** — fitted change-point with CI; no plateau claim without the break estimate.
- **Distance and elevation vs speed** — scatter, colour by race type; fitted curve or marginal effect for the regression.

### Riders and careers
- **[R1] Age–performance curves** — percentile lines by sex/category; GAM fit; raw points faint behind.
- **[R1] Career survival** — Kaplan–Meier with number at risk and censoring ticks.
- **Reverse survival** — time from peak backwards; cumulative incidence with retirement as a competing risk.
- **Time to first win / next win** — survival curves, stratified by tier.
- **DNF hazard** — forest plot of odds/hazard ratios by category and age.

### Power and physiology
- **Power-duration curve** — log–log MMP with CP/W′ fit and percentile bands.
- **Durability** — power after kJ, small multiples by phenotype.
- **HR drift / decoupling** — line with CI, stratified by duration and temperature.
- **TT pacing** — first-half vs second-half power, Bland–Altman.
- **VO₂ max estimates** — scatter of estimated vs reference, identity line, error band.

### Environment and parcours
- **Heat premium** — finish time vs WBGT, spline + CI, separate lines for field strength.
- **Wind effect** — headwind/tailwind vs speed, partial residuals.
- **Course profile** — elevation/gradient profile per stage, linked to results.
- **Elevation gain vs average speed** — scatter with race fixed effects.

### Equipment and market
- **Stack–reach map** — scatter by category, convex hulls, hover labels; optional PCA axes.
- **Handling index** — trail/wheelbase vs category, dot plot.
- **Price vs mass** — log–log scatter, trend, price-per-gram contours.
- **Aero vs price** — scatter, “aero per euro” isolines.
- **Equipment vs results** — forest plot of model coefficients, not a table.
- **Kit colours** — colour wheel/timeline, cluster labels.

### Doping and governance
- **Sanctions per year** — stacked area by substance class; annotate test introductions.
- **Ban length distribution** — ECDF or violin by era.
- **Caught vs not** — logistic model forest plot, with detection-bias caveat.
- **“Has cycling come clean?”** — a small-multiple panel, not a verdict.

### Maps
- **Stage explorer** — all stages, filter by race/year/stage/distance/elevation; click a trace to open the stage.
- **Aspect-correct projection** — local equirectangular with `cos(midLat)`, or Web Mercator; `viewBox` set to the geographic aspect; `preserveAspectRatio="xMidYMid meet"`.
- **Basemap** — Natural Earth coastlines/borders, Copernicus hillshade, OSM roads as simplified prebuilt layers; attribution on the map.
- **Labels** — scale bar, north arrow, legend, stage labels; no unlabelled spaghetti.
- **Performance** — project and simplify at build time; one JSON per race.

---

## 6. Statistics, rendered as charts

| Method | Chart form |
|---|---|
| Spearman correlation | Scatter with fitted monotonic curve; ρ, CI, n in caption |
| Correlation matrix | Heatmap with values, clustered order |
| Group comparison | Dot/box/violin with individual points |
| Regression | Fitted curve with CI, or marginal-effect plot; partial residuals only for an analytical audience |
| Logistic/ROC | ROC curve with AUC and calibration inset |
| Survival | Kaplan–Meier + number at risk |
| Cox model | Forest plot of hazard ratios |
| Distribution comparison | ECDF or ridgeline |
| Device agreement | Bland–Altman |
| Dose–response | Fitted 4PL curve with points |

Spearman is used for ranked/skewed pairs (age–time, W/kg–rank, price–mass, CdA–price, HRV–readiness), stratified by sex/category/era. Report ρ, bootstrap CI, n, p and BH correction — in the caption, not a table.

Predefine the choices that can change the answer: how speed is computed (distance/time vs recorded), which races and categories are included, how age is calculated, which change-point method is used, and which multiplicity correction applies. These go in the method line before the chart is drawn, not after.

---

## 7. What happens to the current table-like pages

Charts replace data tables, not the exact values a reader came for.

- **Pace chart** → speed/finish-time heatmap or line grid.
- **Split calculator** → lollipop/bar chart of splits.
- **Zone calculators** → horizontal zone bars.
- **GPX splits** → bar chart of pace per km with the elevation profile aligned above.
- **Age grading / level** → percentile curve and band, not a lookup table.
- **Calculator inputs and outputs** → always visible as values; an optional compact disclosure may show the working.
- **Data page** → dataset cards (name, coverage, licence, limits), not a register table.
- **Studies index** → card grid; each study page uses one small chart where the paper supports it.

---

## 8. Data and provenance

- Public charts read only from committed **derived chart tables** (small CSV/JSON), never raw data.
- Raw data lives in `data/raw/` (gitignored) with a manifest, checksum and licence.
- Each chart’s CSV is linked, not rendered.
- Dataset cards carry: source, licence, coverage, n, missingness, what it cannot answer.
- The 31 MB ride extract stays out of git.

### Feasibility gate (Phase 0)

Before a chart is approved, its record must state: exact source and stable ID; permission to republish data and derived results; unit of observation; inclusion/exclusion rules; coverage, missingness and selection bias; whether the required fields exist; one example derived table and its lineage; and the refresh/correction route. A missing field or an unverified licence blocks the chart.

---

## 9. Build phases

| Phase | Work | Done when |
|---|---|---|
| **0. Feasibility gate** | Audit the three release charts: source, licence, fields, coverage, missingness, lineage | Go/no-go recorded for each chart; blocked charts named |
| **1. One chart end to end** | Winning speed vs year: clean → derived file → chart → uncertainty → accessible text → “why” | A reader can state the finding and one limitation; licence verified; values inspectable by keyboard |
| **2. Two more charts** | Age–performance and career survival on the same pipeline | Same checks pass; shared components extracted only after the third chart |
| **3. Chart kit** | Generalise only the components the three charts actually needed | Fixtures pass; every chart still requires caption, n and source |
| **4. Maps** | Projection, basemap, stage explorer | Tall and wide routes preserve aspect; all stages filterable |
| **5. Tools** | Cycling calculators, chart-native outputs | Known-number checks pass; calculator values always visible |
| **6. Backlog analyses** | Heat, parcours, equipment, market, physiology | Each passes the feasibility gate before build |
| **7. Models** | CP/W′, race predictor, GAM/Cox, GBM; model cards | Baseline beaten or not shipped; uncertainty named |
| **8. Studies** | 100 cycling study pages, one chart where supported | Citations resolve; no raw tables |
| **9. QA** | Typecheck, build, browser, mobile, screen reader | Release checks below pass |

---

## 10. Acceptance

- No public page renders a raw data table as its primary output.
- Every chart has labelled axes, units, n, source, licence and a method line.
- Every map preserves aspect ratio; checked on a north–south and an east–west route.
- Every trend/model chart names a baseline and the uncertainty measure; descriptive charts name a reference group or era.
- Key chart values can be inspected with a keyboard and read by a screen reader; someone has tested it.
- Mobile charts are readable without hover.
- A first-time reader can explain each release chart’s finding and one limitation.
- Licences and source links are verified, not merely present.
- Each release chart has a documented refresh or correction route.
- No chart ships without a “why” paragraph.
- Old running routes are gone; cycling tools compute correct values in the browser.

---

## Appendix — data sources and licences

**Verify every licence against the source record before ingestion.** “Verify” below means the dataset is real and reachable, but the licence must be read and recorded in `docs/data-register.md`; nothing here is legal advice.

This register is a source list, not a permission slip. A chart whose fields, denominator or licence do not survive the feasibility gate is marked blocked, not shipped with a caveat.

### Feasibility: charts held back

| Chart | Blocker | What would unblock it |
|---|---|---|
| “Caught vs not” doping model | Detection and testing rates vary by era and country; there is no clean denominator | A testing-exposure dataset with positive-test counts; otherwise keep it descriptive and do not model individual guilt |
| VO₂ max validation | The field estimate needs paired laboratory reference measurements with the same protocol | A paired lab/field dataset with protocol and calibration |
| Readiness or health estimates | Clinical and privacy risk; a wearable estimate is not a diagnosis | A validated, consented dataset and a clear non-medical framing; defer |
| Price vs performance | “Price” and “model” are not defined across years, markets and trims | A dated MSRP + mass + specification table with a documented product-matching rule |
| Aero per euro | Wind-tunnel protocols and equipment differ; most tests are proprietary | Published tests with protocol, yaw range and equipment, used with permission |
| Heat premium | Race start times and on-course weather are often missing | Hourly weather matched to start time and course, with missing races named |

### Core datasets

| Source | What it provides | Where | Licence status |
|---|---|---|---|
| GoldenCheetah OpenData | 6,613 athletes, 2,614,687 activities, ~13.3 B samples of power, HR, cadence, speed/distance, altitude, 2018–2020 | Hugging Face `GoldenCheetah/opendata-test`; OSF `6hfpz` (DOI 10.17605/OSF.IO/6HFPZ) | Open-data release; verify exact licence on the HF/OSF record before use |
| 20 km TT with/without feedback | 30 trained cyclists × 2 trials; power, cadence, HR | Mendeley Data, DOI 10.17632/zxrdvwp6yr | CC BY 4.0 |
| Global Cycling Race Performance Dataset | 6,748 pro races/stages, 806,189 rider-race rows, 2010–2026; GPX terrain + Open-Meteo weather | Kaggle listing | Kaggle listing; provenance and licence must be verified |
| UCI race results 2010–2020 | All disciplines, classifications, athlete age/country | Mendeley Data, DOI 10.17632/mkzht8948x.1 | Licence on record to verify |
| Geospatial Road Cycling Race Results Data Set | 2017–2023 pro results linked to course geometry | UGent/imec; arXiv 2410.09055 | Academic dataset; reuse terms to verify |
| tw-cycling-data | 210,691 Taiwan road-racing rows, 2009–2026, de-identified | GitHub `TTigger/tw-cycling-data`, Releases | CC BY 4.0 |
| Trinity graded incremental tests | 835 tests, 285 cycling; physiological test data | Zenodo 10841412 | Zenodo licence to verify |
| Salford field data | 4 riders, 2007–08; SRM power, HR, cadence | Salford Figshare, DOI 10.17866/rd.salford.3080560 | Figshare licence to verify; source does **not** call them club riders |
| MMASH | Daily HRV, sleep, mood, load | Open access dataset | Licence to verify; small n |
| SPort DB 2.0 | Respiratory-rate and physiology data | Deposit (CC BY 4.0 per earlier note) | Verify schema and licence before ingestion |
| PubMed / Europe PMC | Study metadata and links | E-utilities / REST | Metadata; abstracts remain publisher-copyrighted |

### Equipment and market

| Source | What it provides | Where | Licence status |
|---|---|---|---|
| `dorianprill/dataset-bicycle-geometry` | 30-column bike geometry dump (MTB-heavy) | GitHub | Repo licence to verify |
| Bike Archive API | Bikes, specs, geometry by size, standards | `bikearchive.org/developers` | Free API with credit; read-only; terms apply |
| Geometry Geeks | ~102,000 geometries; comparison | geometrygeeks.bike | Terms; advanced search paid; do not bulk scrape |
| bike-stats | ~47,535 geometries | bike-stats.de | Terms |
| Bike Insights | Geometry comparison and category analysis | bikeinsights.com | Terms |
| Monash parked bicycles | n = 180 urban parked bikes, measurements | Monash Figshare, DOI 10.26180/5eab9105616a0 | Licence to verify |
| BIDEX BikeData | Commercial bike-data schema | cyclingfactory.be | Commercial; reference only |
| Strava Metro | Aggregated, de-identified ride counts | metro.strava.com | Application only; reports only; no raw redistribution; 30-day review before publication |

### Geography, weather, environment

| Source | What it provides | Where | Licence |
|---|---|---|---|
| Open-Meteo historical | Hourly temperature, humidity, wind since 1940 | open-meteo.com | CC BY 4.0 |
| Natural Earth | Coastlines, borders, land | naturalearthdata.com | Public domain |
| Copernicus DEM | Elevation / hillshade | Copernicus Data Space | Open; attribution per product terms |
| OpenStreetMap | Roads, paths, places | openstreetmap.org | ODbL 1.0; attribution + share-alike |
| OpenAQ | Air-quality measurements | openaq.org | CC BY 4.0 (verify) |

### Governance / manual curation

| Source | What it provides | Licence status |
|---|---|---|
| Wikipedia doping lists | Sanctions, dates, substances, teams | Text CC BY-SA; verify each row against a primary source |
| UCI statements / press releases | Sanctions and rule changes | Public statements; check reuse terms |
| Team press kits | Kit colours, sponsors | Copyright per team; use factual colour values with attribution |
| Race organisers | GPX, start lists, results | Per-event terms; ask before republishing raw files |

### Attribution rules

- Every chart caption names the source and licence.
- ODbL layers (OSM) carry visible “© OpenStreetMap contributors”.
- CC BY sources name the creator and licence in the dataset card.
- Strava Metro material is never presented as raw data and follows its report-review terms.
- Wikipedia-derived tables are cross-checked against a primary source before publication.
- Any dataset whose licence cannot be established is quarantined, not shipped.
