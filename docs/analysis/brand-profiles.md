# Brand profiles — what the Kit Index knows about its 298 brands

> Derived from the Kit Index tables already held (`DT-004`, `DT-006`), not from a repository.
> There is no Kit Index git repository on the connected GitHub account: `samuraibike`,
> `samurairun`, `samuraijon.com` and `test` are the only repositories. The encyclopedia lives in
> the extracted tables, and this pass builds profiles straight from them.

## What was built

`scripts/brand_profiles.py` reads four files — `kit-brands.csv`, `kit-owners.csv`,
`kit-team-suppliers.csv`, `kit-prices.csv` — and writes one row per brand to
`data/derived/brand-profiles.csv`:

| Column | Meaning |
|---|---|
| `brand` | the Kit Index name |
| `country` | country of origin as recorded, blank where the index has none |
| `founded` | founding year where recorded, blank otherwise |
| `age_2026` | 2026 − founding year, blank where there is no year |
| `owner_group` | named parent group, blank where none is recorded |
| `disciplines` | the index's discipline codes |
| `price_rows` | rows in the Kit Index price table |
| `team_contracts` | supplier rows in the 2026 team table |
| `source` | the provenance string |

No founding year, country or owner is inferred. A blank stays blank.

## Coverage (measured 2026-12-08)

| Field | Filled | Share |
|---|---|---|
| Brands | 298 | — |
| Country | 297 | 99.7% |
| Founding year (Kit Index) | 40 | 13.4% |
| Founding year (plus Wikidata, DT-045) | 57 | 19.1% |
| Owner group | 24 | 8.1% |
| Price rows | 3 brands | 1.0% |
| 2026 team contracts | 24 brands · 40 rows | 8.1% |

The country column is effectively complete; the founding-year column is not. Any age claim is a
claim about the 57 dated brands, and the chart says so.

`DT-045` adds 17 years from an exact-name Wikidata match, with the item number kept per row. It is a
separate table, so `DT-022` still holds only what the Kit Index records.

## Headline numbers

- **Origins.** USA 54, UK 41, Italy 32, Germany 18, Spain 18, Australia 16, France 14,
  Netherlands 13, China 13; the remaining 19 countries hold 40 brands between them.
- **Age.** Dated brands: 1876 Castelli, 1882 Le Coq Sportif, 1889 Mavic, 1906 Wilier,
  1921 Shimano. The largest founding cohort is the 2010s (18 brands), then the 2000s (7).
  Median age of the 57 dated brands: 25 years; mean 42.2.
- **Wikidata match.** 258 undated brands searched, 337 candidates reviewed, 17 accepted on an
  exact label plus a business description plus an agreeing country. Alpina and Siroko were
  rejected by hand; 208 brands had no item with the exact name and a founding date.
- **Ownership.** 18 groups hold 24 brands. MVC Group (Castelli, Sportful, Karpos, Zoot) holds
  four; three groups hold two each; fourteen hold one. 274 brands have no group recorded.
- **Contracts.** The 2026 team-supplier table has 40 rows covering 24 brands; Castelli, Gobik,
  Ekoï, MAAP, ASSOS, Santini, Specialized and Nimbl appear on both men's and women's teams.

## Charts

| Chart | Page | Claim |
|---|---|---|
| `CH-012` | `/charts/brand-origins/` | Brands by country of origin, 298 brands, 15 countries + rest |
| `CH-013` | `/charts/brand-age/` | Founding decades of the 57 dated brands, split by source, with the 241 undated stated |
| `CH-014` | `/charts/brand-ownership/` | Brands per named owner group, 24 of 298 |

`CH-012` and `CH-014` use `SRC-010` (owner-authored Kit Index extraction) and `DT-022`. `CH-013`
also uses `SRC-031` (Wikidata, CC0) and `DT-045`.

## Rows still to register

`data/charts.csv` (append; keep the existing columns):

```csv
CH-012,Where cycling kit brands come from,/charts/brand-origins/,DT-020,SRC-010,owner-authored (SRC-010),298,"Brand country counts from the Kit Index brand table; top 15 countries plus a pooled rest; brands, not revenue",no
CH-013,How old cycling kit brands are,/charts/brand-age/,DT-020,SRC-010,owner-authored (SRC-010),40,"Founding decade histogram for the 40 brands with a recorded year; 258 undated stated on the page; no inferred dates",yes
CH-014,Who owns cycling kit brands,/charts/brand-ownership/,DT-020,SRC-010,owner-authored (SRC-010),298,"Brands per named owner group from the Kit Index ownership table; 24 of 298 have a group; absence is not independence",no
```

`data/register.csv` (append one derived table):

```csv
DT-020,derived,brand-profiles.csv,data/derived/brand-profiles.csv,owner-authored (SRC-010),A,2026-12-08,<sha256>,"298 brands; 297 with country, 40 with founding year, 24 with owner group","Produced by scripts/brand_profiles.py from DT-004/DT-006. No founding year or country inferred; blanks preserved. Feeds CH-012, CH-013 and CH-014.",R4,2026-12-08,,
```

The hash must be computed from the committed file, not written here.

## Gaps this exposed

1. **Founding years are missing for 80.9% of the index.** The bounded Wikidata pass is done
   (`DT-045`, 17 years added). It cannot go further on exact names: 208 brands have no item with
   that name and a date. The rest needs company registers or brand histories, and name variants
   need a decision per brand.
2. **Ownership is a research note, not a cap table.** Minority stakes and licensing are recorded
   inconsistently, and 274 brands have no row at all.
3. **The `age_2026` column is not comparable across revived brands.** A name bought in 2015 and
   founded in 1930 carries the founding year; the chart's caveat says so.
4. **No manufacturing column.** Country of registration is not country of production; the origins
   chart is explicit about the difference.
