# Grand-tour road-stage length — CH-087

> `DT-111` / `CH-087`, built 2026-12-18. The cyclingdata 0.2.0 stage table (`DT-108`, `SRC-053`,
> MIT) was acquired on 2026-12-18 as published stage facts (owner decision: not ProCyclingStats
> database content). It carries stage distance and type for 11 races from 1903 to 2024.

## Method

- Source: `data/derived/cyclingdata-stages.csv` (11,125 stages, 1903–2024, 11 races).
- Rule (`scripts/grand_tour_stages.py`):
  - keep Tour de France, Giro d'Italia and Vuelta a España only;
  - keep `stage_type = 'Road race'` with distance > 0 (time trials, prologues and three
    zero-distance stages are dropped);
  - group by decade, 1900s–2020s; the 2020s cover 2020–2024 only;
  - median and 10th/90th percentiles by linear interpolation between order statistics (R type 7).
- Table: `data/derived/grand-tour-stage-length.csv` (13 rows, sha256 `06337479…`), metadata in
  `grand-tour-stage-length.meta.json`. 5,417 road stages in total.

## Result

| Decade | Stages | Median km | p10 km | p90 km |
|---|---:|---:|---:|---:|
| 1900s | 86 | 311.0 | 252.0 | 423.5 |
| 1910s | 147 | 334.0 | 264.8 | 405.0 |
| 1920s | 292 | 300.0 | 191.1 | 405.0 |
| 1930s | 432 | 199.0 | 107.3 | 280.0 |
| 1940s | 274 | 205.0 | 123.6 | 276.0 |
| 1950s | 493 | 210.0 | 144.6 | 255.0 |
| 1960s | 585 | 195.0 | 124.4 | 241.0 |
| 1970s | 597 | 182.0 | 115.0 | 238.7 |
| 1980s | 567 | 196.0 | 127.0 | 245.0 |
| 1990s | 562 | 194.8 | 149.5 | 235.0 |
| 2000s | 539 | 180.6 | 145.0 | 222.0 |
| 2010s | 560 | 181.5 | 144.0 | 219.1 |
| 2020s | 283 | 178.0 | 141.1 | 203.7 |

- The median fell from 311.0 km (1900s) and a peak of 334.0 km (1910s) to 178.0 km (2020s), a
  fall of 42.8% from the 1900s.
- The largest break came in the 1930s: 300.0 km in the 1920s to 199.0 km in the 1930s (−33.7%).
- The band narrowed from 252.0–423.5 km in the 1900s to 141.1–203.7 km in the 2020s.
- Since the 1970s the median has stayed between 178.0 and 196.0 km.

## Limits

- Distances are published stage facts from the package, not measured GPS traces and not checked
  to be as-ran.
- Only the three grand tours are used, not the other eight races in the package.
- The 2020s cover 2020–2024 only; early decades are small (86 stages in the 1900s, 147 in the 1910s).
- Vertical metres are missing for most stages (7,371 of 11,125 across the full table), so distance
  alone does not measure difficulty.
- The table gives the timing of the change, not its cause.

## Files

- Recipe: `scripts/grand_tour_stages.py`.
- Table: `data/derived/grand-tour-stage-length.csv`, `data/derived/grand-tour-stage-length.meta.json`.
- Chart: `src/pages/charts/grand-tour-stage-length.astro`; results:
  `analysis/grand-tour-stage-length/results.json`.
