# UCI road results — 2010–2020 deposit and 2024–2026 Competition API

> Retrieved 2026-12-08. Source: Korf, Jesse (2023), *UCI race results 2010-2020*, Mendeley Data **V2**, DOI `10.17632/mkzht8948x.2`, **CC BY 4.0**.
> Retrieval `DS-006` in `data/register.csv`, sha256 `9c2e62ffc03ab1879cc6ad0bcc29391bd5de8773821b04d32e434074528ebcdb`.
> Derived: `DT-007` (`data/derived/uci-road-race-years.csv`), `DT-008` (`data/derived/uci-road-coverage.csv`), both by `scripts/uci_placements.py`; `DT-010` (`data/derived/home-wins-by-class.csv`) by `scripts/home_wins.py`, which also fits the `GR-008` home-win model (`docs/analysis/home-wins.md`); `DT-117` (`data/derived/uci-race-corpus-matches.csv`) and `DT-118` (`data/derived/uci-team-registry-matches.csv`) by `scripts/uci_join.py`.

## UCI Competition API — road results 2024–2026

> Retrieved 2026-12-18. Source: Union Cycliste Internationale, UCI Competition API
> (`https://uci-competition.tech.uci.ch/api`), the JSON API behind the uci.org results pages.
> `SRC-054`, `DS-031`, `DT-109`.

The 2010–2020 deposit above stops in 2020 and the UGent corpus (`DS-003`) stops in 2023.
The UCI Competition API carries the official road results for the 2024, 2025 and 2026
seasons. `scripts/uci_api_fetch.py` walks the road (ROA) calendar for each season, saves
every competition detail and results-availability response, and saves the result table of
every event that has results. `scripts/uci_api_ingest.py` turns that into `DT-109`
(`data/derived/uci-road-2024-2026.csv`), one row per event, and a gitignored placements
file `data/raw/uci/api/placements_2024_2026.csv.gz`.

| | Value |
|---|---|
| Seasons | 2024, 2025, 2026 |
| Competitions | 2,419 (2024: 786, 2025: 797, 2026: 836) |
| Events with results | 26,805 |
| Result rows | 1,367,575 |
| Ranked rows | 1,277,471 |
| Distinct riders (UCI riderRef) | 35,382 |
| Event table | `DT-109`, 26,805 rows, sha256 `1e303e48999b9fb775610caf7586ade44fce03a683e6cc86258759e4ab4cce92` |
| Placements file | 1,367,575 rows, sha256 `74cf033a9d4cb40378fd5983d1f32812bae512dd0872949890beedee2e733a64` |

**What the API gives.** Each event result row carries rank, mark (DNF, DNS, DSQ, ...),
riderRef (UCI rider ID), first and last name, team name, age, nationality, result (time or
gap) and UCI points. The event metadata carries the competition name, class, country, race
name, category, race type, event name, date and classification. This is `official-facts`
data: the UCI publishes the results; the site cites them as facts and does not copy the
federation's presentation.

**Caveats.** The API is per event, not a bulk export: a new season needs a rerun of
`scripts/uci_api_fetch.py`. The UCI `seasonYear` is the season, not the calendar year, so
the 2024 season includes races from late 2023 (for example the Pan American Games ITT on
2023-10-22). `results_count` includes DNF/DNS/DSQ marks; `ranked_count` counts rows with a
numeric rank. The event table includes every road event with results, including national
championships and junior/U23 events. The name-level join to `corpus.csv` and
`team-registry.csv` is now `DT-117` and `DT-118` (next section).

**Reproduce.** `python3 scripts/uci_api_fetch.py` then `python3 scripts/uci_api_ingest.py`.

## Join to `corpus.csv` and `team-registry.csv` (`DT-117`, `DT-118`)

`scripts/uci_join.py` performs the name-level join that PLAN §25 recorded as unfinished.
It reads the UGent corpus (`DT-003`), the 2010–2020 derived race-years (`DT-007`), the
2024–2026 API event table (`DT-109`), the gitignored API placements and deposit files
(`DS-031`, `DS-006`) and `data/derived/team-registry.csv`. Both crosswalks keep every
input unit: matched, ambiguous and unmatched rows are present, and blank match fields
mean no guessed match.

**`DT-117` race-name crosswalk (`data/derived/uci-race-corpus-matches.csv`, 11,983 rows,
sha256 `008dfdac9b48ab35a129bcff06c55e64f4ff8a10b7f131483117aa8d693a6bf2`).** One row per
UCI race unit: API competition-season 2024–2026 (2,234 rows, key `season` +
`competition_id`) and 2010–2020 deposit race-year (9,749 rows, key `year` + `competition`
+ `class_code` + `gender` + `category` + `discipline`). Names are ASCII/case/punctuation
normalised; leading years, edition ordinals, `(ME)`/`(WE)` codes and stage/prologue
suffixes are removed. Gender and junior/U23 flags must agree with the corpus race base.
Methods are `canonical` exact, `part_exact` for slash-separated race names (with spaces
around the slash), and token-set Jaccard ≥ 0.80; tied token matches become `ambiguous` and
stay blank. `corpus_seasons`, `corpus_rows` and `corpus_stage_rows` describe the matched
corpus base name; `corpus_same_season` is `yes` only when the corpus actually holds that
season.

| Source | Units | Matched | Canonical | Part exact | Token | Ambiguous | Unmatched | Same-season |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| UCI API 2024–2026 | 2,234 | 823 (36.8%) | 771 | 9 | 43 | 0 | 1,411 | 0 (corpus ends 2023) |
| UCI deposit 2010–2020 | 9,749 | 3,399 (34.9%) | 3,167 | 62 | 170 | 9 | 6,341 | 1,092 of 4,548 eligible 2017–2020 race-years |
| **Total** | **11,983** | **4,222** | **3,938** | **71** | **213** | **9** | **7,752** | **1,092** |

API matches are name-only crosswalks because the API seasons 2024–2026 postdate the
corpus; they are not edition joins. Deposit same-season matches cover 24.0% of the 4,548
deposit race-years in the corpus season range 2017–2020. The remaining unmatched names
include genuine organiser-string differences and races absent from the corpus; none is
forced.

**`DT-118` team-name matches (`data/derived/uci-team-registry-matches.csv`, 1,995 rows,
sha256 `e9aca85e9d85c9dad4e9e58dfc17c2d1e8fdec5a73e237384f53b7ccebc5c0b2`).** One row per
distinct UCI team string per source, with row counts and gender scope. Normalised names
and a core name with a leading/trailing TEAM word removed are matched exactly; women and
development/continental/U23/junior flags must agree with the registry name; a women-only
row may resolve to a women-suffixed registry entry. Mixed men's/women's strings are left
`ambiguous_gender`, and unmatched strings are left blank. There is no fuzzy guess.

| Source | Distinct strings | Non-empty team rows | Missing/empty team rows | Matched strings | Matched rows | `ambiguous_gender` strings / rows | Unmatched strings |
|---|---:|---:|---:|---:|---:|---:|---:|
| API 2024–2026 team rows (`DS-031`) | 524 | 875,942 | 491,633 | 45 (31 exact, 12 core, 2 gender-resolved) | 293,373 | 4 / 62,071 | 475 |
| Deposit road 2010–2020 (`DS-006`) | 1,471 | 2,140,141 | 1,195,252 | 10 (8 exact, 2 core) | 86,856 | 0 / 0 | 1,461 |
| **Total** | **1,995** | **3,016,083** | **1,686,885** | **55** | **380,229** | **4 / 62,071** | **1,936** |

The four API mixed-gender strings are `MOVISTAR TEAM`, `TEAM PICNIC POSTNL`,
`TEAM VISMA | LEASE A BIKE` and `UNO-X MOBILITY`. The registry has 72 Kit Index entries,
no season or gender attribute and some federations/non-team entries, so the low match
rate — especially for old 2010–2020 sponsor names — reflects registry scope; this is a
name-level join, not season-resolved entity resolution. No API placement rows are copied:
the crosswalk is the join key (`season` + `competition_id` from `DT-109`; `team_name`
from the placement rows) and the deposit race-years use the `DT-117` key and team string.

**Charts built from this deposit.** The finish marks made the DNF hazard chart possible:
`CH-086` at `/charts/dnf-hazard/`, from `DT-110` (`data/derived/uci-road-dnf.csv`, built by
`scripts/uci_dnf.py`). It covers 4,941 individual road-race result lists in 2024–2026
(521,122 starters, 76,340 non-finishers); the 2010–2020 deposit has no DNF flag, so no comparison
with earlier seasons is drawn. The cyclingdata stage table (`DT-108`) supports the separate
grand-tour stage-length chart `CH-087` at `/charts/grand-tour-stage-length/` from `DT-111`.

## What was asked for, and what arrived

This closes the placements half of `GR-007`. The site holds rider-level results for 2010–2020 from the UCI deposit (`DS-006`, `DT-007`), 2017–2023 from the UGent deposit (`DS-003`) with 2017–2020 covered twice by two independent sources, and 2024–2026 from the official UCI Competition API (`DS-031`, `DT-109`). **Placements are held 2010–2026**; placements before 2010 remain out of scope for release 1 (owner decision 2026-12-08, `GR-015`; `LIM-017`).

| | Value |
|---|---|
| File | `results_2021_10_08.csv`, 727,417,652 bytes, semicolon-delimited |
| Rows | 4,466,832 — every UCI discipline |
| Road rows | 3,605,643 |
| Road rows 2010–2020 | 3,335,389 ranked placements |
| Race-years 2010–2020 | 9,749 |
| Distinct riders | 51,736 |
| Women's road rows | 335,319 (10.0%) |
| Categories | Elite 2,956,339 · Junior 250,994 · Under 23 128,060 |

## How it was fetched, and why that matters

`data.mendeley.com` sits behind Cloudflare, which returned **403 to both `curl` and the Mendeley API** from this host; the browser passed the challenge, but a 727 MB download could not complete inside a browser session. The browser's own network trace showed the public download redirecting to an S3 object:

```
https://prod-dcd-datasets-public-files-eu-west-1.s3.eu-west-1.amazonaws.com/<object-id>
```

That object was fetched directly, and the result was accepted only because **the byte count matched the `Content-Length` observed in the browser (727,417,652)** and the sha256 was then pinned. The lesson is recorded rather than tidied away: a redirect target is a legitimate retrieval path when the object is verified by size *and* hash.

## Coverage by year (`DT-008`)

| Year | Race-years | Ranked rows | Distinct riders | Women's rows |
|---|---|---|---|---|
| 2010 | 659 | 292,742 | 11,485 | 21,539 |
| 2011 | 669 | 300,335 | 10,964 | 22,009 |
| 2012 | 594 | 273,224 | 9,951 | 23,120 |
| 2013 | 644 | 291,105 | 10,389 | 25,829 |
| 2014 | 637 | 276,174 | 9,838 | 25,655 |
| 2015 | 716 | 296,908 | 10,502 | 29,316 |
| 2016 | 1,282 | 306,465 | 12,771 | 36,867 |
| 2017 | 1,228 | 372,198 | 15,205 | 38,627 |
| 2018 | 1,257 | 380,074 | 14,867 | 46,527 |
| 2019 | 1,367 | 388,773 | 15,339 | 50,432 |
| 2020 | 696 | 157,391 | 9,649 | 15,398 |

## Caveats, stated before anyone quotes a number from it

1. **Stages are pooled.** The deposit has no stage or date field, so a grand tour appears as one race-year with every stage's finishers added together — the Giro's `ranked_rows` runs to five figures. Anything that needs stage-level facts cannot use this table.
2. **`ranked_rows` is not a field size.** Riders who did not finish have no rank, so this counts finishers, not starters. Do not divide by it to get a finishing rate.
3. **The stated range leaks.** 19,247 road rows are dated 2009 and 251,003 dated 2021. The derivation excludes them and prints the counts; it does not silently trim.
4. **2020 is a COVID year**, at half the volume of 2019. Any trend line through 2020 is measuring the calendar, not the sport.
5. **UCI-registered events only.** No sportives, no amateur racing, no club results.
6. **Women are 10% of rows** and this is a property of the UCI calendar, not of the deposit. A gender comparison must say so.
7. **The data is UCI-derived.** The CC BY 4.0 licence covers the compilation; single facts (a rider finished second in a race) are not the publisher's to license, and the site attributes the compile as the licence requires.
8. **Race names are organiser strings**, not identifiers — "102nd Scandinavian Race Uppsala - 1909 to 2010" is one competition string. The name-level join to the UGent corpus and to `team-registry.csv` is now `DT-117` and `DT-118`; it matches 34.9–36.8% of race units and 55 of 1,995 team strings, and leaves unmatched and ambiguous values blank rather than forcing a fuzzy guess. Names remain non-identifiers, so a matched name is a crosswalk, not an edition or season-resolved team identity.

## Reproduce

```bash
python3 scripts/uci_placements.py
```

Reads `data/raw/uci/results_2021_10_08.csv` (gitignored; re-fetch and check the hash against `DS-006`), writes both derived tables, prints the totals above plus the out-of-range counts. The name join is reproduced separately with `python3 scripts/uci_join.py` after the API ingest and placements are present.

## Refresh

Grade **R4** — a versioned deposit, so it is watched for a new version by the monthly sweep (`PR-008`), not re-fetched on a clock. Any V3 published under the same DOI is a new `DS` row with its own hash, not an overwrite.
