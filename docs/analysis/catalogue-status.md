# The 42-study catalogue — state and prerequisite, row by row

> `GR-009`. §23 quotes 43 studies; the tables there name **42** (41 in the branch rows plus
> aero-per-euro in the prose). The arithmetic is corrected here and in plan rev 18: the catalogue
> is 42, of which **5 are executed**, 4 are executable from data already held, and 33 are blocked
> on an acquisition or a human source. No row is marked done without a chart record.

## Executed (5)

| Study | Chart | Evidence |
|---|---|---|
| A1 speed vs year | `CH-001` | `data/charts.csv`, `DT-001`, page `/charts/speed/` |
| A2 change-point | `CH-006` | `DT-009`; tests the published 1993 break, `SRC-011` |
| B1 winner age | `CH-002` | `DT-001`, page `/charts/age/` |
| B2 pro career survival (KM) | `CH-008` | `DT-011`, `rider-survival.json`, page `/charts/rider-survival/` |
| F3 kit colours over time | `CH-005` | `DT-004`, page `/charts/kit-colours/` |

Three further charts are studies the catalogue does not enumerate: `CH-003` winning span,
`CH-004` kit-deal survival (K6), `CH-007` home advantage. They are counted in `§27`, not here.

## Executable from data already held (4)

| Study | Blocker | What it needs |
|---|---|---|
| A3 distance × elevation vs speed | none — `DS-004` holds vertical gain for 8,094 courses and `DT-003` holds the editions | the join rule between course row and edition, then a chart |
| F4 kit sponsors | none — `DT-004`/`DT-006` hold team–supplier pairs | a concentration or churn chart with a stated denominator |
| C1 elevation profiles | `DT-012` has ascent and bbox, not the elevation series | one extra output column-set from `pipeline/routes/geometry.py` |
| D1 The Soup | method frozen? | the variable dictionary must be committed **before** the run (§16); then a rank screen on `DT-007` |

## Blocked — with the specific missing thing (33)

### A. Performance and era

| Study | Missing prerequisite |
|---|---|
| A4 decade speed distribution | n per decade is 4–12 from the Tour alone; needs a second race's winner speeds (blocked under A5) before a distribution means anything |
| A5 Tour/Giro/Vuelta comparison | no per-edition total distance for the Giro or Vuelta; `DS-006` carries stage times, not race distance |
| A6 monuments over a century | pre-2010 results not held — decided out of scope, `GR-015` |

### B. Careers

| Study | Missing prerequisite |
|---|---|
| B3 reverse survival | needs per-rider-year results, not just career spans; derivable from `DS-006` raw but not yet derived |
| B4 DNF hazard | `DS-006` has no DNF flag: `ranked_rows` equals `all_rows` on 9,746 of 9,749 race-years, so non-finishers are simply absent. Needs a starters dataset |
| B5 amateur→elite→pro | no linked career panel between amateur and professional results |

### C. Parcours

| Study | Missing prerequisite |
|---|---|
| C2 FPCA taxonomy | full census of elevation series (8,092 routes, not the 203 sample) and a numeric stack for FPCA |
| C3 race embedding | same census, plus a stated embedding method and a stability test |
| C4 gradient vs speed | winning time per edition is held, race distance is not |
| C5 steepest kilometre | needs the elevation series that C1 would emit |

### D. Crossovers

| Study | Missing prerequisite |
|---|---|
| D2 entry fee × field age | no entry-fee data and no amateur field ages |
| D3 quantile speed law | distances again (as A5) |
| D4 bike price × rider age | no dataset carries both; blocked by the plan itself |

### E. Money

| Study | Missing prerequisite |
|---|---|
| E1 prize by race and year | a dated prize schedule per race; organisers publish these as PDFs, not as data |
| E2 men vs women prize gap | the same schedules for both fields |
| E3 prize €/km | E1 plus race distance |
| E4 team budgets from filed accounts | one team-year held (`SRC-005`); the rest needs an NBB XBRL parser and a per-season entity map |
| E5 press estimate vs filed accounts | E4 |
| E6 wage bill vs UCI points | E4 plus UCI rankings (not held) |
| E7 salaries | never disclosed in a filing; blocked by the plan itself |

### F. Equipment and kit

| Study | Missing prerequisite |
|---|---|
| F1 price vs mass | Kit Index holds prices; no mass column anywhere |
| F2 stack–reach | a geometry dataset has not been acquired (`dorianprill` or an API licence) |
| F5 aero per euro | no common wind-tunnel protocol; blocked by the plan itself |

### G. Safety

| Study | Missing prerequisite |
|---|---|
| G1 crashes per race-year | a crash/abandon dataset with an exposure denominator |
| G2 severity and DNF cause | same, plus cause coding |
| G3 casualties per billion km | same, plus distance travelled by the population |

### H. Physiology

| Study | Missing prerequisite |
|---|---|
| H1 power–duration | GoldenCheetah OpenData not acquired (multi-GB, HF/OSF) |
| H2 durability | same |
| H3 20 km TT pacing | same |
| H4 respiratory rate | same, plus `SPort DB 2.0` schema and licence |

### I. Infrastructure and touring

| Study | Missing prerequisite |
|---|---|
| I1 EuroVelo development status | the ODbL route data was in the lost build; re-acquisition required |
| I2 cycleway km | same |
| I3 destination month-suitability | the 24 route brochures were in the lost build; re-acquisition required |

## Why this table exists

A catalogue that says "43 studies" without saying which are blocked reads as backlog. A catalogue
that says which are blocked, and by what, is a work list. Every "none" above is an invitation; every
other row names the exact thing that would unblock it, so a future pass can start there instead of
re-deriving the question.
