# The e-bike share of the Bike Book catalogue, 2012–2026

**Chart** CH-047 · **Table** DT-055 · **Source** Bike Book (bikeindex/bikebook), CC BY-SA 4.0 ·
**Page** `/charts/ebike-share/`

## Question

How much of the bicycle catalogue is now electrically assisted, and did the change arrive in every
kind of bike or only in some?

## Sample

- 80,413 JSON files in the checkout; 76,107 are bicycles with a stated propulsion.
- 62,075 pedal models and 13,896 e-bike models.
- 88,777 model-years between 2012 and 2026, counting a model once in every year it lists.
- 136 models have no mapped activity and are excluded, not guessed.

An e-bike is a model whose `propulsion` list contains `pedal-assist`, with or without `throttle`. A
pedal bike is exactly `['foot-pedal']`. Activities are mapped to six categories exactly as
`scripts/bikebook_ingest.py` does.

## Method

Each model contributes to two cells in every year key it lists: its category and an `all` row. The
share is e-bike model-years divided by all model-years in that cell, in percent. The table is
`data/derived/bike-ebike.csv`; the recipe is `scripts/bikebook_ebike.py`. The verification file
checks that the `all` row equals the sum of the six category rows for every year.

## Result

- All bikes: 1.2% in 2012, 17.3% in 2019, 33.0% in 2025.
- City is highest: 49.2% of 2025 city models are e-bikes.
- Mountain sits at the average: 33.0% in 2025.
- Gravel is 30.7%, road 10.4%, BMX 2.3%, track 0%.
- 2,212 e-bike models were listed in 2025.
- 2026 is partial and lower at 28.7%: the year holds a different mix.

## Limits

The catalogue is what Bike Book recorded, not sales. A model-year is not a launch date; a model is
counted in every year it is listed, so a long-running model adds to many years. A blank propulsion
field is excluded, and a missing model is not a zero. The category comes from the maker's primary
activity name. 2026 is a partial year and is drawn, but the prose stops at 2025. No price, weight or
country is used here.
