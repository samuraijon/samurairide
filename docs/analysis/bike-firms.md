# How many firms and employees does the European bike industry have?

**Chart:** `CH-078` · `/charts/bike-firms/`
**Data:** `DT-100` (`data/derived/bike-industry-2023.csv`), 11 rows: 10 countries + EU27, 2023
**Source:** `SRC-028`, Eurostat structural business statistics, NACE C30.92

## Question

A turnover total says how large the sector is. It does not say how many firms carry it, or whether
the jobs sit in the same countries as the firms. The 2023 table has both counts.

## Result

- The EU27 total is **2,440 enterprises** and **38,029 people employed**.
- EU27 turnover is **€10,700 million**; value added is **€2,320 million**.
- **Czechia** has the most enterprises; **Germany** has the most employees.
- Ten countries report a 2023 split. The EU27 total is larger than their sum.

## Method

The 2023 rows are filtered from `DT-041` into `DT-100`. The page plots enterprises against
employees for the ten countries; circle area is turnover. The EU27 total is shown as a key number,
not a point, because it would dominate the scale.

## Limits

NACE C30.92 includes invalid carriages. Enterprises are legal units, not sites; employment is
persons, not full-time equivalents. The EU27 total includes countries not shown. 2023 data may be
provisional. The table has money and people, not units, so it cannot say how many bicycles are made.
