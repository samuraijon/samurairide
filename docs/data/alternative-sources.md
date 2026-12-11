# Alternative sources for the blocked rows — checked 2026-12-11

The plan's open rows needed a source. This note records what was checked, what worked and what
was refused. A refused source is a result: it stops the same search being run again.

## Accepted

| Source | Licence and basis | What it unblocked |
|---|---|---|
| **World Bank, `SP.POP.TOTL`** | CC BY 4.0, `open-licence` | R5 riders per million (CH-058); N5 imports per person (CH-060) |
| **UN Comtrade, HS 8712** | UN copyright, `official-facts`, small extract | N4 trade balance (CH-059), N5 import weight (CH-060), N6 value per kg (DT-067) |

UN Comtrade allows small extracts and free analytics, but not general re-dissemination. The raw
JSON stays in gitignored `data/raw/comtrade/`; the site publishes a derived country summary and
cites "UN Comtrade". The extract is 73 records.

## Checked and not used

| Source | What happened | Why |
|---|---|---|
| **Eurostat Comext** | The SDMX API is on `/api/comext/dissemination`, but `DS-045409` needs its own dimension names and the full annual files are the practical route. | Bulk files are large and the eight-dimension query was not settled in this pass. Kept as the next route for the same trade question. |
| **OEC** | The public API answered, but the cube and drilldown names have changed and no licence check was done. | Not used until the licence is read. |
| **UN Comtrade bulk / async API** | Requires a premium subscription. | The 73-record preview is enough for a country summary. |
| **Companies House / NBB XBRL** | Official, but each needs an API key or a per-entity parser and a season map. | Not done in this pass. The Ineos filing already held stays the only team-year. |
| **ProCyclingStats, FirstCycling, 99spokes, Geometry Geeks** | Not fetched. | Their terms forbid bulk use; the project classes them D/E. A crawl would break the sourcing rule, so it is refused. |

## The rule for crawling

A crawl is allowed when the site grants a licence that covers it (CC, OGL, ODbL, public domain), or
when the page is an official fact that is cited. A crawl is not allowed for a competitor database
whose terms forbid it, and a robots.txt exclusion is never bypassed. Bike Book, EuroVelo, Wikimedia
and STATS19 are crawled or fetched on that basis. PCS is not.

## Still blocked after this pass

- K3 deal length against wins: the UCI deposit has 864 team-name strings against 70 registry teams.
  A name join would be a guess, so the row waits for a team-win table.
- E1–E3 prize money: the ASO figure is published in race regulations, but a series by race and year
  needs one schedule per race. A single-year figure is not a trend.
- G1–G2 crashes and DNF: no open crash table exists with an exposure denominator.
- N8 firms and employees: Eurostat structural business statistics, not yet fetched.
