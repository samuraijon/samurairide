# The 42-study catalogue — state and prerequisite, row by row

> `GR-009`. §23 quotes 43 studies; the tables there name **42** (41 in the branch rows plus
> aero-per-euro in the prose). The arithmetic is corrected here and in plan rev 18: the catalogue
> is 42, of which **17 are executed**, **none is executable from data already held**, and 25 are
> blocked on an acquisition, a season dimension or a human source. No row is marked done without a
> chart record, a hashed table and a rendered page.

## Executed (17)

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
| C4 gradient vs speed | `CH-017` | `DT-027` (the `DT-014`→`DT-026` join) and `DT-026` (gradient census over 8,092 GPX routes), pages `/charts/gradient-speed/` and `/charts/race-gradient/`, `docs/analysis/gradient-speed.md` |
| E3 prize €/km | `CH-068` | `DT-078` (seven regulations joined to each edition's route), page `/charts/prize-per-km/`, `docs/analysis/prize-per-km.md` |
| A6 monuments over a century | `CH-069` | `DT-079` (DT-020 cleaned by a written rule), page `/charts/monument-nations/`, `docs/analysis/monuments.md` |

Three further charts are studies the catalogue does not enumerate: `CH-003` winning span,
`CH-004` kit-deal survival (K6), `CH-007` home advantage. They are counted in `§27`, not here.

## Executable from data already held (0)

Both rows that stood here on rev 18 were built on 2026-12-08: **A3** became `CH-010` (`DT-014`, the
`DS-004`→`DT-003` join filtered to 5,791 editions) and **C5** became `CH-011` (`DT-015`, the 1 km
window over the same 203-route sample). Nothing in the catalogue is now waiting only on work.

## Blocked — with the specific missing thing (25)

### B. Careers

| Study | Missing prerequisite |
|---|---|
| B3 reverse survival | needs per-rider-year results, not just career spans; derivable from `DS-006` raw but not yet derived |
| B4 DNF hazard | `DS-006` has no DNF flag: `ranked_rows` equals `all_rows` on 9,746 of 9,749 race-years, so non-finishers are simply absent. Needs a starters dataset |
| B5 amateur→elite→pro | no linked career panel between amateur and professional results |

### C. Parcours

| Study | Missing prerequisite |
|---|---|
| C2 FPCA taxonomy | a full census of elevation series (8,092 routes, not the 203 sample) and a numeric stack for FPCA |
| C3 race embedding | same census, plus a stated embedding method and a stability test |

### D. Crossovers

| Study | Missing prerequisite |
|---|---|
| D1 The Soup | the variable dictionary must be committed **before** the run (§16 pre-registration); running a screen before freezing the variables is the thing that rule exists to prevent |
| D2 entry fee × field age | no entry-fee data and no amateur field ages |
| D3 quantile speed law | tested 2026-12-11 and **not drawn**: on the 73 editions since 2000 (distance 2,893–3,676 km) the p10 and median slopes are 0.0 km/h per 100 km (bootstrap intervals 0.0 to 0.5 and 0.0 to 0.0), so a separate quantile chart would restate `CH-010` on a narrower sample. It waits for a wider distance range with an era control, not for a fit |
| D4 bike price × rider age | no dataset carries both; blocked by the plan itself |

### E. Money

| Study | Missing prerequisite |
|---|---|
| E1 prize by race and year | **partly executed** as `CH-064`/`DT-072`: seven men's editions 2014–2025. The Giro 2019, 2021 and 2024 are still open: the RCS roadbook CDN serves the men's Garibaldi for 2019, 2021 and 2024, but a Garibaldi prints no prize article, and no Regolamento for those three years was found |
| E2 men vs women prize gap | **executed** as `CH-066`/`DT-074` (three races, 2025) and `CH-067`/`DT-076` (two races, 2024–2025). The Giro Women 2024 fund is held as `DT-077` and matches 2025 to the euro; its 2024 share waits on the men's 2024 Giro regulation |
| E4 team budgets from filed accounts | one team-year held (`SRC-005`); the rest needs an NBB XBRL parser and a per-season entity map |
| E5 press estimate vs filed accounts | E4 |
| E6 wage bill vs UCI points | E4 plus UCI rankings (not held) |
| E7 salaries | never disclosed in a filing; blocked by the plan itself |

### F. Equipment and kit

| Study | Missing prerequisite |
|---|---|
| F1 price vs mass | Kit Index holds prices; no mass column anywhere |
| F4 kit sponsors | `DT-004`/`DT-006` map team to supplier for **one season only** — checked 2026-12-08, the tables have no year column, so there is no time dimension to chart. Needs a dated supplier mapping per season |
| F5 aero per euro | no common wind-tunnel protocol; blocked by the plan itself |

### G. Safety

| Study | Missing prerequisite |
|---|---|
| G1 crashes per race-year | a crash/abandon dataset with an exposure denominator |
| G2 severity and DNF cause | same, plus cause coding |

### H. Physiology

| Study | Missing prerequisite |
|---|---|
| H2 durability | same |
| H3 20 km TT pacing | same |
| H4 respiratory rate | same, plus `SPort DB 2.0` schema and licence |

### I. Infrastructure and touring

| Study | Missing prerequisite |
|---|---|
| I2 cycleway km | same |
| I3 destination month-suitability | the 24 route brochures were in the lost build; re-acquisition required |

## Three findings this table forced

1. **43 → 42.** The plan's own count did not match its own tables.
2. **F4 was listed as executable and is not.** The kit supplier tables are a single-season snapshot,
   discovered only by opening them to run the study. A catalogue row can be wrong in the optimistic
   direction too, which is why each "executable" claim was checked against the file itself.
3. **A3's join was already half-made.** `DT-003` carries the `(race_name, season)` join between
   `DS-003` results and `DS-004` courses, so A3 is a filter and a model, not a re-join. Writing it as
   a re-join would have duplicated a rule the corpus already owns — and the corpus had no manifest,
   so `qms-check` was not hashing it. It has one now (`data/derived/corpus.meta.json`).

## Why this table exists

A catalogue that says "43 studies" without saying which are blocked reads as backlog. A catalogue
that says which are blocked, and by what, is a work list. Every "none" above is an invitation; every
other row names the exact thing that would unblock it, so a future pass can start there instead of
re-deriving the question.
