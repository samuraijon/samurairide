# Which language writes most about cyclists?

**Chart:** `CH-082` · `/charts/cycling-languages/`
**Data:** `DT-104` (`data/derived/wikipedia-cyclists-by-language.csv`), 25 languages
**Source:** `SRC-044`, Wikidata Query Service, 2026-12-12

## Result

- English has the most cyclist biographies: **18,315**.
- The median language edition has **3,855**; the smallest has **817**.
- French and German are close behind English.
- The table covers 25 Wikipedia language editions.

## Method

One SPARQL query counts distinct Wikidata items with occupation cyclist (`Q2309784`) and a sitelink
in each `*.wikipedia.org` edition. Commons is excluded. The chart draws the 12 largest.

## Limits

Biographies only, not all cycling articles. A cyclist with no Wikidata occupation statement is
missed. The count says nothing about readership, article length or quality.
