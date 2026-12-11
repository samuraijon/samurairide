# The monuments, by nationality — A6 and its cleaning rule

> `DT-079` / `CH-069`. Built 2026-12-11. The catalogue said A6 was blocked because `DT-020`
> was contaminated: "some rows carry a team name in the rider column and ranks and times are
> missing". The ranks were the surprise. Every monument row carries a numeric rank 1–10 and a
> rider, so the block was a missing cleaning rule, not a broken table.

## The cleaning rule (written before the chart)

`scripts/monument_nations.py` applies five rules and stops if any one stops holding:

1. **The five men's monuments only** — Milan–San Remo, the Tour of Flanders, Paris–Roubaix,
   Liège–Bastogne–Liège and the Giro di Lombardia. The women's races and the World Championships
   in the same table are excluded: they are not monuments, and the women's record is 22 editions.
2. **A race-year is kept when its source table lists at least five ranked places.** 478 of 491
   editions pass; 13 stop below five and are excluded rather than drawn as a ten-place field.
3. **Ranks 1–10 only**, and a row with no rider is dropped (two rows).
4. **A placing with a blank nationality is excluded from the shares, not guessed.** This removes
   576 of 4,649 monument rows, leaving 4,043 placings in the shares. Blank nationalities are not
   even across decades: the 1900s use 117 of 167 placings.
5. **Every kept edition must still have exactly one rank-1 row.** The recipe fails if not.

## What is held

| Decade | Editions | Placings with nationality | Belgium | Italy | France | Netherlands | Switzerland | Other | Nations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1900s | 18 | 117 | 23.1% | 0.9% | 71.8% | 0.0% | 0.9% | 3.4% | 5 |
| 1910s | 29 | 135 | 65.2% | 0.0% | 31.1% | 0.7% | 1.5% | 1.5% | 6 |
| 1920s | 50 | 290 | 79.0% | 3.8% | 13.4% | 0.0% | 2.4% | 1.4% | 5 |
| 1930s | 50 | 301 | 80.4% | 7.0% | 9.3% | 1.3% | 0.7% | 1.3% | 7 |
| 1940s | 39 | 325 | 54.2% | 29.2% | 14.8% | 0.9% | 0.6% | 0.3% | 6 |
| 1950s | 49 | 482 | 45.6% | 27.4% | 20.1% | 1.5% | 2.9% | 2.5% | 9 |
| 1960s | 47 | 464 | 49.6% | 23.3% | 11.0% | 10.3% | 0.2% | 5.6% | 8 |
| 1970s | 48 | 470 | 57.0% | 21.1% | 8.7% | 8.9% | 0.0% | 4.3% | 10 |
| 1980s | 49 | 474 | 31.4% | 17.9% | 12.2% | 14.8% | 6.3% | 17.3% | 20 |
| 1990s | 49 | 486 | 18.1% | 34.8% | 10.9% | 5.8% | 7.0% | 23.5% | 26 |
| 2000s | 50 | 499 | 14.0% | 32.7% | 2.4% | 8.0% | 4.2% | 38.7% | 28 |

Overall, of 4,043 placings with a recorded nationality: **Belgium 44.2%, Italy 21.9%, France
13.7%, the Netherlands 6.0%, Switzerland 2.8%**, and 11.4% across the other 34 nations.

## What the chart says

- Belgium and Italy together hold 66.1% of the recorded top-ten places across eleven decades.
- Belgium peaked at 80.4% in the 1930s and held above 45% into the 1970s. It fell to 18.1% in the
  1990s and 14.0% in the 2000s.
- Italy peaked at 34.8% in the 1990s. France peaked at 71.8% in the 1900s, when only five nations
  appear in the record at all, and fell to 2.4% in the 2000s.
- The number of nations in a decade rises from 5 to 28. Part of that is a wider field and part is
  a better record; the table cannot separate the two.

## Limits

- **Top-ten ceiling.** The source carries the first ten places of each edition, not the field. A
  nation with depth but no stars is under-counted.
- **Missing nationality, unevenly.** 12.2% of the kept placings have no nationality; the 1900s
  lose the largest share (30%). The shares are of known placings, and every bar prints its n.
- **Monument selection.** Four of the five are Belgian, Dutch or northern French, so the national
  pattern is partly a pattern of where the races are. This is a description of the record, not a
  ranking of riders or nations.
- **No era control is needed and none is applied.** The decade is the comparison; a rider is
  counted once per placing, not once per career.

## Files

- Cleaning rule and table: `scripts/monument_nations.py`.
- Data: `data/derived/monument-nations.csv`, `monument-nations.meta.json`.
- Verification: `verification/monument-nations.txt`.
- Chart: `src/pages/charts/monument-nations.astro`.
- Source table: `DT-020`, `data/derived/pre2010-top10.csv`.
