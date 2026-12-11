# Bike-share, from the Wikipedia list

Chart CH-061, table DT-069, source SRC-035, retrieval DS-010.

## What the source is

Wikipedia's "List of bicycle-sharing systems" is one sortable table. Each row gives
a country, a city, a system name, an operator, a launch date and, for some rows, a
"Discontinued" marker. It is written by volunteers and cited row by row. It is not a
census and no organiser maintains it.

The page holds 898 data rows on 2026-12-11. 572 of them carry a readable launch
year and 326 have an empty launch cell. The recipe reads the page wikitext, keeps its sha256, and writes one CSV row
per calendar year.

## The chart

Column chart, 2001–2025. Each column splits into systems still listed (green) and
systems the page marks discontinued (orange). Both axes are labelled: year on the x
axis, systems launched on the y axis.

| Year | Launched | Marked closed |
|---|---|---|
| 2001 | 1 | 0 |
| 2007 | 15 | 0 |
| 2010 | 57 | 4 |
| 2013 | 63 | 5 |
| 2019 | 26 | 4 |
| 2024 | 18 | 7 |
| 2025 | 2 | 1 |

Total 572, of which 109 (19%) are marked discontinued. 57 countries appear. Systems
launched before 2001 (13 rows) are in the table but outside the drawn range.

## What the chart says

- The boom ran from 2007 to 2014. 2013 is the peak with 63 starts, and 2010 is
  second with 57.
- After 2014 the count settles between 18 and 35 a year. The idea did not stop; the
  rate of new systems fell.
- One in five of the dated systems is marked closed. The 2017 and 2018 bars carry
  the largest closed parts, 22 of 35 and 16 of 34.

## Limits, stated plainly

1. **A list, not a census.** A system nobody wrote down is missing. Every year is a
   floor.
2. **Closure is undercounted.** Editors often delete a dead system instead of marking
   it, so the orange part is a floor too.
3. **Rows are not cities.** One city can hold several rows, and one operator can run
   many schemes. The count is of rows, not of places.
4. **No size.** The list has no bicycle count, dock count or trip count, so the chart
   cannot weigh a large system against a small one.
5. **The last year is thin.** 2025 has 2 rows, and an editor may add a system later.
6. **Licence.** CC BY-SA 4.0. The page is attributed in the chart footer and the
   derived CSV carries the same licence.

## Reproduce

```
python3 scripts/bike_share_wikipedia.py
```

The script writes `data/derived/bike-share-launches.csv` and its meta file, with the
sha256 of both the input and the output. It fetches the page only if the raw file is
absent, so a rebuild is repeatable from the stored copy.
