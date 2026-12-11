# A team's filed accounts — E4

> `DT-085` / `CH-074`, built 2026-12-11. E4 was blocked on "an NBB XBRL parser and a per-season
> entity map". The parser was not needed: the Central Balance Sheet Office exports each deposit as
> CSV from its public consultation page, and the entity map is one enterprise number.

## Method

- Entity: **Captains of Cycling CV**, enterprise `0478242662` — the company behind Soudal Quick-Step.
- Deposits 2022–2025, references `2023-00087938`, `2024-00128741`, `2025-00197050`, `2026-00390613`.
- Rubrics: `1023` total staff costs, `1021` remuneration, `1022` employer social contributions,
  `1003` average FTE, `70` turnover, `70/76A` operating income, `60/66A` operating charges.
- The recipe checks that `1021 + 1022 = 1023` in every year before writing a row.
- Nothing is imputed for a rubric a deposit does not carry.

## Result

| Year | Staff costs | FTE | Cost per FTE | Operating income | Model |
|---:|---:|---:|---:|---:|---|
| 2022 | €8,762,534 | 36.3 | €241,392 | not filed | abbreviated |
| 2023 | €8,732,344 | 39.6 | €220,514 | not filed | abbreviated |
| 2024 | €8,511,175 | 45.8 | €185,834 | €20,889,741 | full |
| 2025 | €7,815,429 | 40.4 | €193,451 | €19,245,334 | full |

Staff costs fell 10.8% while FTE rose 11.3%, so cost per head fell 19.9%.

## Why the route matters

The NBB Consult API answers 403 to scripted requests, which an earlier pass recorded as proof the
register was closed. The public page renders in a browser and exports CSV, so the data were read
there with no mirror and no scraping of a licensed database. The 2022 and 2023 filings are
abbreviated: the social balance is public, turnover is not.

## Limits

- One company, four years. Other teams are separate legal entities with different structures.
- Some riders are paid through personal companies rather than payroll, so a low staff-cost line is
  not a low wage bill.
- One total and one headcount cannot show a pay distribution.
- The entity is the men's WorldTour team; a women's team under the same group would be a separate
  entity if it exists.

## Files

- Raw exports: `data/raw/nbb/captains-2022.csv` … `captains-2025.csv`.
- Recipe: `scripts/team_budgets.py` → `data/derived/team-budgets.csv`, `team-budgets.meta.json`.
- Chart: `src/pages/charts/team-budgets.astro`.
