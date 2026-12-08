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

---

## Full inventory: all 13 pages, 22 tables

Second pass covered every section of the artefact — home, maps, brands, profile, stats, peloton, history, owners, fakes, bikes, about, privacy, terms — and pulled the datasets that had not been read yet.

| Table | Rows | Section of origin |
|---|---|---|
| `kit-brands.csv` | 298 | Brands A–Z |
| `kit-team-suppliers.csv` | 40 | Who dresses whom (WorldTeams) |
| `kit-teams.csv` | 44 | Peloton: ProTeams, development, national, race jerseys |
| `kit-deals.csv` | 70 | History: men's kit timelines |
| `kit-women-deals.csv` | 32 | History: women's kit timelines |
| `kit-team-colours.csv` | 72 | History: colour of the peloton, men |
| `kit-women-colours.csv` | 49 | History: colour of the peloton, women |
| `kit-national-deals.csv` | 14 | National teams |
| `kit-verify.csv` | 54 | About: verification log |
| `kit-owners.csv` / `kit-listed.csv` | 19 / 7 | Who owns what |
| `kit-tag-legend.csv` / `kit-discipline-legend.csv` / `kit-regions.csv` | 15 / 8 / 35 | Brands filters |
| `kit-colour-families.csv` | 12 | Colour classification |
| `kit-price-pairs.csv` / `kit-santic-prices.csv` | 8 / 19 | Price: premium vs value |
| `kit-shops.csv` | 14 | Shop snapshot, 15 Nov 2026 |
| `kit-prices.csv` / `kit-milestones.csv` | 8 / 15 | Price history, fabric and rule history |
| `kit-brand-sets.csv` / `kit-profile-facets.csv` | 18 / 9 | Stats filters and profile facets |

### What the second pass unlocked

The **tag and discipline legends** turn 298 opaque letter codes into a classification:

- **Pro team supplier 28 · Custom teamwear 27 · Budget 22 · Factory-direct Asia 15 · Hype/drops 13 · Made in Europe 12.**
- Disciplines overlap freely: **Road 280 of 298**, Gravel 123, MTB 87, Triathlon 65.
- Of the 44 teams on the peloton page: 16 Men's ProTeam, 16 national teams, 6 race-jersey contracts, 4 development squads, 2 Women's ProTeam.

**Men and women look almost identical on colour churn** — 2.00 distinct dominant colours per team across 21 men's teams against 2.07 across 14 women's teams. Women's jersey colours: Navy 12, Orange 8, Purple 7, Pink 7, White 4.

**Verification is honest about itself**: 54 records — 40 fully verified, **12 provisional, 2 caution**. The caution flags include one brand that looks like a print-on-demand shop rather than a kit maker; closures are dated where known (Kitsbow, Apr 2023; Machines for Freedom, Feb 2023).

**Price pairs are the cleanest comparison in the set**: the premium item costs between **1.91× and 3.88×** the value alternative in every one of the eight categories — widest on the gilet (3.88×), narrowest on bib shorts (1.91×), with the jersey at 2.00×.
