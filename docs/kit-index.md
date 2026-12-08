# Kit Index — the owner's cycling clothing encyclopedia

> Source: `SRC-009`. Supplied 2026-12-07 as a markdown export. Owner-authored: all rights held by the owner, so the licence is the strongest class in the register.

## What it is

An independent reference for cycling clothing: every brand that makes kit, who owns it, which pro teams it dresses, what it sells and for how much — "with sources on every fact".

## What the export contains

Prose, captions, method and source citations for: brands A–Z with country, discipline, market, price band, owner and pro team; 2026 peloton suppliers (men's and women's WorldTeams); kit-maker timelines back to 2003; dominant jersey colour per team-season; revenue, RRP and shop census figures; Kaplan–Meier deal survival, HHI and Lorenz curves; ownership and tickers; counterfeit guidance; a "coming soon" bike database.

Sources it cites: CyclingFlash equipment listings (254 team–supplier pairs, 57 suppliers, read 15 Nov 2026), ProCyclingStats brand pages, Cyclingnews WorldTour equipment guides, Google Trends (read 15 Nov 2026), Wikipedia pageviews 2016–2026, brand shops (read 15 Nov 2026), ECB reference rates (1 Jul 2026), Natural Earth outlines.

## What the export does not contain

**The data rows.** Every table in the markdown exported with a header and no body — `| Team | Clothing |`, `| Year | Team | From | To |`, and the brand list. The values live in the artifact application, which is private: the API returns 403 behind Cloudflare and the public artefact URL renders "Page not found".

So this file is a **branch specification and a method citation**, not a dataset. `AUD-003` F1; `CA-006`.

## Method worth keeping

- Every figure carries a source and a read date.
- Wikipedia pageviews as an attention proxy, adjusted for the site-wide traffic decline, and labelled as attention rather than sales.
- Google Trends read in groups of five with a reference brand in every group, then rebased — the only way to make relative indices comparable.
- Shop prices converted at a stated ECB rate and dated, with sampled vs catalogue-wide sources distinguished (Sampled: Pas Normal, MAAP, Rapha at 30 product pages each; catalogue-wide: Shopify shops).
- Uncertain deal start/end years drawn hatched rather than invented.

## Join plan, once the rows arrive

1. `brands.csv` — K1, keyed on brand slug; carries country, discipline, market, owner.
2. `team_suppliers.csv` — K2/K3, keyed on team-season; the join key everything else uses.
3. `team_colours.csv` — K4; joins to `DT-002` (103 Commons palettes, hex + area share) on team and season.
4. `prices.csv` — K5; joins to `SRC-005`/`SRC-006` company filings for revenue sanity checks.
5. `deal_survival.csv` — K6; start and end year per deal, with censoring for deals still running.

Only (5) has genuine censoring in this project. Riders never did — winner-only data cannot support a survival curve — but deals can, so the Kaplan–Meier in this branch is real.

---

## Recovered data (2026-12-07)

The markdown export carried no rows, so the artefact was opened in a signed-in browser and its data literals extracted from the frame. What now exists:

| Table | Rows | Contents |
|---|---|---|
| `kit-brands.csv` | **298** | brand, country, tag code, disciplines, founding year |
| `kit-team-suppliers.csv` | 40 | 2026 supplier per team: 18 men's WT, 14 women's WT, 8 other |
| `kit-deals.csv` | **70** | deal per team lineage: brand, start year, end year, source key, uncertainty flag |
| `kit-team-colours.csv` | 72 | dominant colour per team-season span, 21 teams, 2010–2027 |
| `kit-owners.csv` | 19 | parent group → brands |
| `kit-listed.csv` | 7 | listed owner, ticker, exchange, quote symbol |
| `kit-prices.csv` | 8 | flagship jersey RRP by year |
| `kit-shops.csv` | 14 | shop census: catalogue size and jersey/bib price quantiles, read 15 Nov 2026 |
| `kit-milestones.csv` | 15 | skinsuit and fabric/rule milestones, 2006–2027 |

Raw evidence: `data/raw/kit-index/core.json` and `brands.txt`. Parser: `scripts/kit_index_parse.py`.

### What the numbers already say

- **18 suppliers dress 32 WorldTeams** — and the most-dressed brand is **Gobik with 4** (Ineos, Movistar, FDJ United, plus Picnic). No brand is close to dominant: **HHI 645** on this sample, well under the 1,500 "unconcentrated" line. Read it as a statement about 32 teams, not about the market.
- **70 deals, 23 still running in 2026.** Those 23 are right-censored: they have not ended, so they contribute exposure but no event. That is what makes a Kaplan–Meier here honest rather than decorative.
- **10 of 70 deals carry an uncertainty flag** — start or end year not firmly sourced. They stay visible and flagged rather than being rounded to a tidy year.

### Caveats carried forward

1. Colour spans marked without a source key are **editorial** in the original index and must be drawn dotted, never as measured.
2. Tag and discipline letters (`PCM`, `rgm`, `XBCD`…) are the index's own codes with no published key; they are stored verbatim, not interpreted.
3. The shop censuses are **five quantiles per brand**, not raw products. Distribution tests on them are approximations and must say so.
