# Prize money per kilometre of grand tour route

> `DT-078` / `CH-068`. Built 2026-12-11. Study E3 in the catalogue was blocked on one thing:
> route distances. They were already held in `DT-001` and `DT-024`, so the block was a join, not
> an acquisition. Seven official regulations now sit against their own edition's route.

## What is held

| Race | Edition | Fund (€) | Route (km) | € per km | Distance basis |
|---|---|---|---|---|---|
| Tour de France | 2019 | 2,291,700 | 3,366.0 | 680.8 | as reported |
| Tour de France | 2021 | 2,288,450 | 3,414.4 | 670.2 | as reported |
| Tour de France | 2025 | 2,305,250 | 3,301.9 | 698.2 | as run |
| Giro d'Italia | 2014 | 1,378,210 | 3,445.5 | 400.0 | as reported |
| Giro d'Italia | 2025 | 1,636,460 | 3,443.3 | 475.3 | as reported |
| Vuelta a España | 2019 | 1,120,000 | 3,290.7 | 340.4 | as reported |
| Vuelta a España | 2025 | 1,115,775 | 3,166.8 | 352.3 | as reported |

The 2025 comparison is **1.98 to one** between the Tour and the Vuelta. The Giro pays 1.35 times
the Vuelta per kilometre on the same basis.

## Method

1. Read every row of `DT-072`. Its fund for each edition was already checked against the printed
   total inside that edition's regulation; the per-kilometre table does not re-read the PDFs.
2. Find the distance for the same race and year: `DT-001` for the Tour, `DT-024` for the Giro and
   Vuelta. A prize edition with no distance stops the recipe.
3. Divide, round to one decimal, and write the distance basis beside it.

`scripts/prize_per_km.py` writes `data/derived/prize-per-km.csv`, its manifest and
`verification/prize-per-km.txt`.

## What the chart says

- The Tour leads on both the fund and the fund per kilometre, in every year held.
- The Vuelta route is the shortest of the three in 2025 and still pays least per kilometre. Route
  length does not explain the gap; the fund does.
- The Giro's two points, 2014 and 2025, are eleven years apart on almost the same distance
  (3,445.5 and 3,443.3 km), so its rise from 400.0 to 475.3 per km is a fund change, not a route
  change.

## Limits

- **Route length is not effort.** A flat 150 km stage and an alpine 150 km stage do not cost the
  same. Climbing is not in this table; `CH-017` measures gradient against speed separately.
- **Cash, not real terms.** The figures are before prices, tax and the team share.
- **Distance basis differs.** The 2025 Tour uses the as-run distance (stage 19 was shortened). The
  other six rows use the published route total. The difference is small here but it is printed on
  every row, not averaged away.
- **The Giro series is not annual.** 2019, 2021 and 2024 have no official regulation on a host we
  can cite, so they are absent, not estimated.

## Files

- Recipe: `scripts/prize_per_km.py`.
- Data: `data/derived/prize-per-km.csv`, `prize-per-km.meta.json`.
- Verification: `verification/prize-per-km.txt`.
- Chart: `src/pages/charts/prize-per-km.astro`.
