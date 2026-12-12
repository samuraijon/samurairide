# Which Tour winner is read most?

**Chart:** `CH-083` · `/charts/rider-pageviews/`
**Data:** `DT-105` (`data/derived/pageviews-tour-winners.csv`), 57 winners
**Source:** `SRC-026`, Wikimedia REST pageviews, 2025

## Result

- Tadej Pogačar leads with **1,262,694** views in 2025.
- The median winner has **12,434** views.
- Jonas Vingegaard and Eddy Merckx follow.
- The table has 57 unique winners from 98 winner rows.

## Method

One request per unique Tour winner, en.wikipedia, all-access, user agent, monthly 2025-01-01 to
2025-12-31. A winner with several titles keeps the same page total and a win count.

## Limits

English Wikipedia only, one year. Pageviews can spike for news outside the sport. The sample is Tour
winners, not all riders. A rider with no page is absent.
