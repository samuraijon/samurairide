# Team sponsors by season — study F4

> Charts `CH-019` (sponsors per team) and `CH-020` (arrivals and departures). Table `DT-028`,
> source `SRC-017` (Wikidata, CC0). Script `scripts/team_sponsors.py`.

## The question

How many sponsors does a road team carry, and how often does that change? "Sponsor" is not one
thing, so three counts exist and are kept apart:

| Count | Source | In this table |
|---|---|---|
| Naming sponsors — the brands inside the official team name | Wikipedia team name history | Not yet |
| Main sponsors — the season infobox list | Wikipedia `sponsor =` field | Not yet |
| Sponsor statements with dates | Wikidata P859 + P580/P582 | **Yes, this pass** |

The third was chosen because it is the only one that carries a start and an end without guessing.

## What was harvested

- 45 held teams were resolved to Wikidata items. 54 items with sponsor statements came back,
  covering 122 dated statements from 2000 to 2026.
- 91 sponsor statements had **no start date**. They cannot be placed in a season, so they are
  counted and dropped, never placed at an assumed year.
- 76 statements have **no end date**. They are right-censored: active at the last observation, no
  departure recorded.

## Results

| | |
|---|---|
| Mean sponsors per team, 2010 | 1.10 |
| Mean sponsors per team, 2026 | 1.69 |
| Median, most seasons | 1 |
| Teams with a statement, 2010 / 2026 | 10 / 42 |
| Arrivals recorded | 122 |
| Departures recorded | 46 |
| Open-ended statements | 76 |

## Why the rise is not all real

Two effects share one line. Real: a co-title sponsor is now common and the team name often carries
two brands. Record: recent team items are better documented, so the same team can show one statement
in 2011 and three in 2025. A fixed panel of the same teams, read from each season's infobox, is the
test that separates them. It is the next step.

## Limits, printed on the pages

- A statement is not a deal, and not money.
- Coverage is 54 team items against 45 held teams; small teams are absent.
- A parent group and its brand are two statements.
- The departure bar is a floor, because an unrecorded end is indistinguishable from a continuing
  partnership.
- The Query Service was rate-limiting to one request a minute during the pass; the statements were
  read through the entity API instead, and the slower Wikipedia infobox harvest is deferred.

## What would falsify the reading

If the mean were flat within a fixed panel, the rise would be record-keeping rather than
sponsorship. That test is named, not run.
