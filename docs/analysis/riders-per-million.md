# DT-066 — road riders per million people, 2019

**Chart:** CH-058, `/charts/riders-per-million/`. **Sources:** UCI race results (`SRC-012`,
CC BY 4.0) and World Bank population (`SRC-033`, CC BY 4.0). **Sample:** 388,773 ranked road
rows in 2019, 155 rider countries, 108 charted against a population.

## Question

How many ranked road riders does a country have for each million people?

## Method

`scripts/riders_per_million.py` reads the UCI deposit once, keeps road rows for 2019, and counts
distinct `(fullname, country)` pairs. It divides by the World Bank's 2019 population for the same
country. IOC codes are mapped to ISO3 by an explicit table; a code with no map or no population is
excluded and counted. The chart draws the 15 highest rates among countries with 50 or more riders.

## Findings

- Luxembourg: 89 riders, 0.62 m people, 143.6 per million.
- Belgium: 821 riders, 11.5 m, 71.5 per million.
- Estonia: 88 riders, 66.3; Norway 52.9; Denmark 51.3.
- Eritrea: 153 riders, 47.2 per million, above the Netherlands (43.8).
- 66 of the 108 charted countries have 50 or more riders.

## Limits

The deposit lists finishers only, so a licensed rider with no result is absent. Nationality is the
field on the result row. Taiwan (153 riders) has no World Bank population series and is excluded;
47 small codes are unmapped. A country with fewer than 50 riders is not drawn.

## Reproduce

```
python3 scripts/riders_per_million.py
```
