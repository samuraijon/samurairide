# Giro and Vuelta winners — what Wikipedia carries, and what it measures

> `DT-024` / `SRC-015` / `CH-015`. Built 2026-12-08. The Tour had a winners table; the Giro and
> Vuelta did not, which is why study A5 (Tour/Giro/Vuelta comparison) was blocked. Wikipedia's
> edition articles carry the missing distance and finishing time in the infobox, so the gap was a
> harvest, not a purchase.

## What is held

| Race | Editions | Range | Median speed, 2000–2026 |
|---|---|---|---|
| Giro d'Italia | 108 | 1909–2025 | 39.46 km/h |
| Vuelta a España | 80 | 1935–2025 | 39.70 km/h |
| Tour de France (existing `DT-001`) | 98 | 1903–2026 | 40.55 km/h |

Whole-record medians are **not** comparable across the three: the Tour's record starts in 1903 and
includes the slow pre-war editions, while the Vuelta starts in 1935. Compare within a shared window,
as `CH-015` does.

188 rows in `data/derived/grand-tours.csv`; 187 are usable for the chart because the 1912 Giro was
decided by team classification and has no individual winner. That row stays in the CSV with the
team name in the winner column and is excluded from the chart and its payload.

## Missing editions

These are absent from Wikipedia as edition articles, not parsed and dropped:

- **Giro:** 1915–1918 (First World War), 1941–1945 (Second World War).
- **Vuelta:** 1937–1940 (Spanish Civil War), 1943–1944, 1949, 1951–1954.

The script prints the missing years on every run, so a future Wikipedia article appears as a new
row rather than silently widening the gap.

## Method

Each row is parsed from `{{Infobox cycling race report}}` on the year's article:

- `distance` → km, commas stripped;
- `time` → hours, minutes and seconds, converted to decimal hours;
- `first`, `first_nat`, `first_team` → winner, nationality and team.

Six infoboxes leave `|time=` blank (Giro 2013, 2014, 2016; Vuelta 2010, 2016, 2020). For those the
first finishing time in the general-classification table is used, and the row's `parse_note` says
so. Speed is computed as distance ÷ time after parsing; it is never copied from the article.

Requests go through `index.php?action=raw` at roughly one per second because `api.php` is
429-blocked from this host (same constraint as the kit crawl and the pre-2010 harvest). Pages are
cached under `.cache/wiki-grand-tours/` by URL hash.

## What the chart says

`CH-015` plots winning speed for all three races, with a line that is the median of editions within
±5 years:

- 2000–2026 medians: Tour 40.55, Giro 39.46, Vuelta 39.70 km/h.
- 1950–1979 medians: Tour 35.41, Giro 35.56, Vuelta 35.91 km/h — the order reverses.
- Route length does not explain the modern gap: 2000–2026 median distances are 3,459 km (Tour),
  3,448 km (Giro) and 3,256 km (Vuelta).

The chart is descriptive. It does not measure effort, field strength, climbing or equipment, and a
faster winning average is not evidence that a winner was stronger.

## Files

- Harvest: `scripts/wiki_grand_tours.py` (`--tour giro`, `--tour vuelta`, `--merge`).
- Transform and payload: `scripts/grand_tours.py`.
- Data: `data/derived/grand-tours.csv`, `grand-tours.json`, `grand-tours.meta.json`.
- Verification: `verification/grand-tours.txt`.
- Chart: `src/pages/charts/grand-tours.astro`.
