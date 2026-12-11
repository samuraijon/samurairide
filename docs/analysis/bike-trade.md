# DT-067 / DT-068 — bicycle trade and imports, 2023

**Charts:** CH-059 `/charts/bike-trade/` and CH-060 `/charts/bike-imports/`.
**Sources:** UN Comtrade (`SRC-034`, official facts) and World Bank population (`SRC-033`,
CC BY 4.0). **Sample:** 37 reporters, 73 records, HS 8712, 2023.

## Question

Does Europe make its own bicycles, and how much arrives per person?

## Method

`scripts/trade_bikes.py` asks the UN Comtrade public preview API for HS 8712, partner = world,
flows exports and imports, 2023, for a reporter list fixed before the fetch (EU-27, European
neighbours, the United States and the main Asian manufacturers). It writes the raw JSON to
gitignored `data/raw/comtrade/` and publishes only two derived summaries: the trade balance in USD
and import weight per 1,000 people, the second using World Bank population.

UN Comtrade holds the copyright. Its terms allow small extracts and free analytics; this project
keeps the raw file and publishes figures with the citation `UN Comtrade`, on the `official-facts`
basis. No original record table is published.

## Findings

- China: exports $2.60 bn, imports $0.23 bn, balance +$2.37 bn.
- Taiwan: +$1.36 bn; Cambodia +$397 m; Portugal +$314 m; Italy +$148 m.
- United States: −$1.11 bn; Japan −$508 m; United Kingdom −$253 m; Switzerland −$239 m.
- 21 of 37 reporters are in surplus.
- Imports: Belgium 1,838 kg per 1,000 people, Luxembourg 1,834, Netherlands 1,436, Denmark 764,
  Austria 714, Germany 428.

## Limits

HS 8712 is a value and a weight, not a count, and it excludes e-bike batteries and many frames.
Belgium, Luxembourg and the Netherlands are entry ports, so their import weight includes goods
that leave again. A reporter that does not file is absent, not zero. Taiwan has trade data but no
World Bank population, so it appears on the balance page and not the per-person page.

## Reproduce

```
python3 scripts/trade_bikes.py
```
