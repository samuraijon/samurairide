# How many gears does each bike category carry?

**Chart:** `CH-079` · `/charts/bike-gears/`
**Data:** `DT-101` (`data/derived/bike-gears.csv`), 6 categories, 39,935 models
**Source:** `SRC-023`, Bike Book, CC BY-SA 4.0

## Question

A share of twelve-speed models says how the top end moved. It does not say what a typical bike in
each category carries. The rear cassette is the count most riders mean when they say “how many
gears”, and the catalogue records it.

## Result

- Road, gravel and mountain bikes each have a median of **11 rear cogs**.
- The median across the six categories is **9 rear cogs**.
- **BMX** and **track** have a median of **1 rear cog**.
- The six categories cover almost forty thousand complete pedal models.

## Method

One rear cog count per complete pedal model, taken from the last drivetrain item like `11-rear`.
A model is counted if any model year is 2012–2026. The page draws the median and the interquartile
range. A category is published only with at least 30 models.

## Limits

A rear cog count is not the number of gear combinations. A two-by-eleven drivetrain has twenty-two
combinations but eleven rear cogs. Internal-gear hubs are not counted, so a city bike with a hub can
look like a single-speed. The table counts models, not sales, and e-bikes are excluded.
