# DNF hazard — B4

> `DT-110` / `CH-086`, built 2026-12-18. B4 carried a written disposition from the rev 66 release
> (`CHANGELOG.md`, 2026-12-11; PLAN rev 30.1) because the 2010–2020 UCI deposit has no DNF flag.
> The UCI Competition API (seasons 2024–2026, `SRC-054`, `DS-031`) publishes an explicit mark beside
> each rider, so the share can now be counted directly.

## Method

- Source: `data/raw/uci/api/placements_2024_2026.csv.gz` (1,367,575 rows, sha256 `74cf033a…`),
  fetched from the official UCI Competition API by `scripts/uci_api_fetch.py`.
- Rule (`scripts/uci_dnf.py`):
  - keep `race_type_name = 'Individual Road Race'` only (time trials and team time trials are out);
  - stage races use each stage's `ST` (Stage Classification) list; one-day races use `FNGE`
    (General Classification);
  - one row per (season, competition, race) result list;
  - starters = listed result rows minus DNS; finishers = numeric place with no failure mark
    (DNF, OTL, ABD, DSQ, LAP or OVL); non-finishers = starters − finishers;
  - lists with fewer than 10 starters are dropped (524 dropped, 4,941 kept);
  - a row with no place and no mark counts as a non-finisher and is shown as `no_place`.
- Table: `data/derived/uci-road-dnf.csv` (4,941 rows, sha256 `fc2b456a…`), metadata in
  `uci-road-dnf.meta.json`.

## Result

| Group | Lists | Starters | Non-finishers | Pooled share | Median list |
|---|---:|---:|---:|---:|---:|
| One-day races | 1,990 | 179,022 | 60,661 | 33.9% | 28.2% |
| Stages of stage races | 2,951 | 342,100 | 15,679 | 4.6% | 2.3% |
| All lists | 4,941 | 521,122 | 76,340 | 14.6% | 5.5% |

- The gap holds in each season: one-day 34.9% (2024), 33.5% (2025), 33.3% (2026); stages 4.7%,
  4.6%, 4.5%.
- It also holds at the top level: WorldTour one-day races 30.8% (62 lists, 10,239 starters);
  WorldTour stages 1.8% (386 lists, 58,915 starters). Women's WorldTour: 26.3% against 3.1%.
- Failure marks among the 76,340 non-finishers: DNF 70,373; OTL 3,760; ABD 1,088; DSQ 324;
  LAP 360; OVL 71; no place and no mark 364. DNS rows (5,338) are excluded from starters.

## Why the panels differ

A stage inside a stage race offers another day: a dropped rider can finish inside the time cut
and start again, and a rider saving energy may step off. A one-day race ends the rider's race on
the day. The table cannot test that mechanism and does not code injury, crash or tactics.

## Limits

- Three seasons only (2024–2026). The 2010–2020 deposit (`DS-006`) has no DNF flag and the
  2017–2023 corpus records starters only, so no pre-2024 comparison is drawn.
- UCI-registered individual road races only; lists with fewer than 10 starters are excluded.
- Class mix differs between the panels: one-day lists include national championships (51.0%) and
  under-23 Class 2 races (50.9%), so the panels are not matched groups.
- Distance, terrain, weather and field composition are not held in this table.

## Files

- Recipe: `scripts/uci_dnf.py`.
- Table: `data/derived/uci-road-dnf.csv`, `data/derived/uci-road-dnf.meta.json`.
- Chart: `src/pages/charts/dnf-hazard.astro`; results: `analysis/dnf-hazard/results.json`.
- Catalogue row: B4, moved from Disposition to Executed on 2026-12-18.
