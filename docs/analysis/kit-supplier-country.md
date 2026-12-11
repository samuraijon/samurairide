# DT-065 — where the peloton's kit makers come from

**Chart:** CH-057, `/charts/kit-supplier-country/`. **Source:** Kit Index, owner-authored
(`SRC-010`). **Sample:** 40 team-supplier rows, 24 suppliers, 35 teams, 12 countries, 2026 season.

## Question

Which country supplies the peloton's clothing, and is the supply concentrated?

## Method

`scripts/kit_supplier_country.py` reads the Kit Index 2026 supplier table and the brand register.
A supplier's country is the country recorded for that brand; the team's country is never used. A
supplier counts once per country even when it dresses several teams, and a team counts once per
country of its supplier. All 24 suppliers matched a country, so nothing is assigned by hand. Four
teams with no recorded supplier are absent (`GR-003`), not filled.

## Findings

- Italy has 8 of the 24 suppliers (33.3%) and dresses 13 teams.
- France has 3 suppliers and 4 teams; Spain 2 and 4; the USA 2 and 3; Belgium 2 and 2.
- Ten of the twelve countries hold one supplier each.
- The table is a supplier count, not a market share: a large supplier and a small one count once.

## Limits

One season, so no trend. A brand's recorded home is not always where the kit is made. The four
teams without a supplier are excluded. No deal value, deal length or production volume is held.

## Reproduce

```
python3 scripts/kit_supplier_country.py
```

Writes `data/derived/kit-supplier-country.csv` (DT-065) and its meta file with the output sha256.
