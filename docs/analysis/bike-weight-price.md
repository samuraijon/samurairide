# DT-052 — what a bike weighs against what it costs

**Chart:** CH-044, `/charts/bike-weight/`. **Source:** Bike Book
(`bikeindex/bikebook`, CC BY-SA 4.0, `SRC-023`). **Table:**
`data/derived/bike-weight-price.csv`, built by
`scripts/bikebook_weight_price.py`. **Retrieved:** 2026-12-11.

## What was counted

Every model file marked `type: bike`, with `propulsion` exactly `['foot-pedal']`
and `model_configuration: complete`. E-bikes and framesets are out, so a
frameset price is never set against a complete bike weight.

Weight is `sizes[].geometry.total_weight`, which the publisher's schema defines
as the total vehicle weight at that size, in kilograms. One weight is taken per
model-year: the median across the model's sizes, keeping only sizes between 4
and 40 kg. Price is the original MSRP for that model year, stored in cents and
divided by 100. Only USD rows from 2015 to 2026 between $100 and $30,000 are
used, because no exchange rate is stated anywhere.

Rows are 500 USD price bands from 0, with the last band open at 12,000, crossed
with six categories. A band is published only when at least three models carry
both a price and a weight.

## Coverage

18,973 model-years carry a usable USD price. 7,224 of them also carry a usable
weight: **38.1%**. The weight field is common but far from complete, so this is
a chart of the weighed part of the catalogue, not of the whole catalogue.

## What the table says

- Road: 11.7 kg under $500, 6.6 kg at $10,000–10,500. That is 5.1 kg over the
  price range, and most of the fall is below $4,000.
- Mountain: 13.8 kg under $500, 13.3 kg at $9,000–9,500. Half a kilogram over
  the whole range. Suspension and tyre volume hold the weight up.
- Gravel: 13.2 kg to 8.7 kg, with the steep part between $1,000 and $4,500.
- City: 12.8 kg to 10.2 kg at $2,500–3,000, then few models.
- BMX: flat, 11.6 kg to 10.6 kg, on 996 models.
- Track: 10.9 kg to 6.8 kg, on 32 models in total. The line is drawn, but it is
  thin and should not carry a claim on its own.

The lightest band with at least 30 models is the open $12,000+ band, at 7.4 kg.

## Limits

The weight is a catalogue figure published by the maker, not a measured build.
It varies by size, and the page takes the median size. Price is the original
list price in USD, not a street price, and the catalogue is weighted towards
models sold in the United States. The cheapest and dearest ends hold few
models. No claim is made about sales: a light bike is not a popular bike.
