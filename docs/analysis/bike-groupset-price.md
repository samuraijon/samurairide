# DT-051 — the price ladder of groupset series

> Chart CH-043 · `/charts/groupset-price/` · source SRC-023 (Bike Book, CC BY-SA 4.0)
> Built 2026-12-11 by `scripts/bikebook_groupset_price.py`.

## Question

Does the groupset name on a bike tell you what the bike costs? The makers sell a
ladder of series, from entry to race level. This table puts a price band on each
rung of that ladder.

## Sample

- 12,794 priced model-years, 32 groupset series, model years 2015–2026.
- Complete pedal bikes only: `type = bike`, `propulsion = ["foot-pedal"]`,
  `model_configuration = complete`.
- USD prices only, 100 to 30,000 dollars. Bike Book stores cents, so the value is
  divided by 100.
- A series stays only with 100 or more priced model-years. 32 of the labels in the
  catalogue pass that test.

## Method

One row per series (manufacturer plus series, trimmed). For each series: the number
of priced model-years, the number of models, the median, the 25th and 75th
percentiles, the minimum and maximum, and the first and last year seen. Percentiles
are linear-interpolated order statistics. The page draws the middle half as a bar
and the median as a line. The table is `data/derived/bike-groupset-price.csv`.

## Findings

- Shimano Tourney: median $499 on 1,134 model-years. SRAM Red: median $10,348 on
  249. The top series sits about 20.7 times the bottom one.
- The Shimano road ladder is 105 $2,425 (n=686), Ultegra $4,599 (n=697) and
  Dura-Ace $8,999 (n=261).
- The SRAM road ladder is Apex $2,500 (n=272), Rival $4,494 (n=404), Force $6,699
  (n=420) and Red $10,348 (n=249).
- The two brands do not line up rung for rung: Rival's median is about 1.9 times
  105's.
- The middle half is wide. Dura-Ace runs from $6,200 to $11,795 at the quartiles,
  so the name sets a band, not a price.

## Limits

- List price, not transaction price. Discounts, taxes and currency are outside the
  table.
- The bike, not the groupset, carries the price. Frame material, wheels, year and
  category are not controlled.
- A series label is broad and changes over time. An 11-speed 105 and a 12-speed 105
  share a row.
- E-bikes, framesets and non-USD prices are excluded, so the ladder describes the
  US list market.
- Bike Book records what a catalogue states. A missing price is absent, not zero.

## Reproduction

```
python3 scripts/bikebook_groupset_price.py /tmp/bikebook-src/repo/vehicle_models
```

The script writes the table, its manifest (`data/derived/bike-groupset-price.meta.json`)
and `verification/bike-groupset-price.txt`.
