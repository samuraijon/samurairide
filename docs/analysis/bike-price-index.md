# DT-054 — a same-model bike price index

**Source.** Bike Book (Bike Index) bicycle model catalogue, `bikeindex/bikebook`,
CC BY-SA 4.0, registered as `SRC-023`. One JSON file per model.

**Sample.** 80,413 files were read. 55,260 are complete pedal bikes
(`type=bike`, `propulsion=["foot-pedal"]`, `model_configuration=complete`). 23,677
model-years carry a USD list price between $100 and $30,000, for 2010–2026.
761 model groups have a priced year in four or more distinct years; they give
4,828 group-years. 4,332 groups were dropped for having fewer than four priced
years.

**Method.** A group is `model_group`, or `model` when `model_group` is empty. For
each group and year the median USD list price is taken, after the stored cents are
divided by 100. The index is chained: for each pair of consecutive years, the
median price change is taken across the groups priced in both years, and that
change is carried into the index. A group missing from either year is absent from
that link. 2010 is the base, set to 100. The table is
`data/derived/bike-price-index.csv`, produced by
`scripts/bikebook_price_index.py`.

**What it shows.**

- The index is 100 in 2010 and 127.2 in 2025, so the same model asks 27.2% more.
- Almost all of the rise is in two links: +6.38% in 2021 and +9.76% in 2022.
- The index does not move after 2022: the median change in every later link is
  0.0%, because many groups hold one price for a year or more.
- The only median fall is 2015 at −0.80%.
- 73.7% of the 761 groups are dearer at their last price than at their first.
- The matched count moves: 39 groups in the 2011 link, 337 in 2020, 148 in 2025
  and 182 in 2026.

**Limits.** A group is a marketing family, not one bike: a renamed model starts a
new group at that year, and a group can gain or lose models between years. Only
groups priced in both years enter a link, so the matched count moves and an early
link rests on few groups. Prices are USD list prices: no discount, tax or exchange
rate is applied. E-bikes and framesets are excluded, and a missing price is absent,
not zero. 2026 is a partial year; the 2010 base rests on 51 groups.
