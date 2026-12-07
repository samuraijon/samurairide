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
