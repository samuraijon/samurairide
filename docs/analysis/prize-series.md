# The grand tour prize funds, 2019 to 2025

Chart CH-064, table DT-072, sources SRC-036, retrievals DS-011 and DS-012.

## What is held

| Race | 2014 | 2019 | 2021 | 2025 |
|---|---|---|---|---|
| Tour de France | – | 2,291,700 | 2,288,450 | 2,305,250 |
| Vuelta a España | – | 1,120,000 | – | 1,115,775 |
| Giro d'Italia | 1,378,210 | – | – | 1,636,460 |

Seven official regulations, each read from the organiser's own PDF. The Tour rose
€13,550 (+0.6%) in six years; the Vuelta fell €4,225 (−0.4%); the Giro rose
€258,250 (+18.7%) since 2014.

## The gap, stated

No RCS regulation for the 2019 or 2021 Giro was found. The Giro therefore has 2014
(the official RCS regulation hosted by Gazzetta) and 2025, and the chart joins them
with a line. No figure is estimated to fill the gap; the line spans eleven years.

## Checks in the recipe

`scripts/prize_series.py` reads each document and stops on a mismatch:

- Tour 2019: eight lines sum to €2,291,700.
- Tour 2021: eight lines sum to €2,288,450.
- Tour 2025: eight lines sum to €2,305,250.
- Vuelta 2019: thirteen lines sum to €1,120,000.
- Vuelta 2025: thirteen lines sum to €1,115,775.
- Giro 2014: 867,510 regular + 432,900 riders' special + 77,800 teams' special = €1,378,210.
- Giro 2025: 867,510 regular + 768,950 special = €1,636,460.

## What it says

- **Cash, not growth.** A 0.6% rise over six years is flat. Prices rose over the
  same period, so the real value of the fund fell.
- **The Vuelta did not grow at all.** Its 2025 fund is €4,225 below 2019.
- **The 2021 dip is small.** The Tour fell €3,250 in the COVID year and recovered
  by 2025.

## Limits

1. Six editions, chosen by what the organisers still host, not a full history.
2. Cash figures, before tax and team shares, not adjusted for prices.
3. The Giro gap is open.
4. The women's tours are not in the table.
5. The PDFs are not published; only derived figures are, cited to the organiser.

## Reproduce

```
python3 scripts/prize_series.py
```
