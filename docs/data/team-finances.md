# Team finances — budgets are filed, not leaked

> Prepared 2026-12-07. Companion to `PLAN-V4.md` §23.1.
> Status: **route verified, no figures ingested yet.** Sources are registered; retrievals are not.

## The reframing

Every "team budgets" article is estimating a number that already exists in a public register. A UCI team is operated by a company; where that company is registered in the UK, Belgium, France, Germany or the Netherlands, it files annual accounts, and those accounts carry revenue, operating costs and — the number that matters — **staff costs**.

So the branch does not need a leak. It needs a filing number and a fiscal year.

## The three registers

### 1. UK Companies House — free, official, full accounts

`Tour Racing Limited`, company **04078205**, registered office Hawkslease, Lyndhurst; SIC 93199; owned by Ineos Industries Holdings.

- Full accounts to **31 December 2025**, filed 28 September 2026, 22 pages, auditor PKF Francis Clark, FRS 101, unqualified opinion.
- Reported figures: **turnover £47.47 M**, 35 employees.
- The 2024 filing was made under the small-companies regime and **delivered no profit and loss account**; the 2025 filing is full. Coverage therefore varies by year for the same team, and that variance is a property of the data, not an error.

### 2. Belgium — National Bank, Central Balance Sheet Office

Free public consultation of every filing since **1 January 1999**, with **XBRL since 2 April 2007** and **CSV since 4 April 2022**. This is the machine-readable route: no PDF scraping.

Known entity mappings to confirm on ingest:

| Team (season) | Legal entity | Evidence |
|---|---|---|
| Lotto–Soudal (2020) | `Captains of Cycling CV` | 2020 total operating income **€15,919,466**, audited, lodged with NBB |
| Intermarché–Wanty (2023) | enterprise **0823091916** | accounts published by NBB; gross margin only, with a note putting revenue ≈ outgoings at €14 M |
| Others (Alpecin-Deceuninck, Soudal-linked) | to resolve | entity ≠ team; resolve per season before joining |

### 3. UCI Road Regulations, Part 2

- **art. 2.15.092** — each UCI WorldTeam must establish a first-demand (abstract) bank guarantee in favour of the UCI.
- **art. 2.15.094** — the guarantee is drawn in CHF, EUR or USD, at the rate on 1 September before the registration year.
- **art. 2.13.081** — the budget and guarantee submitted by a Women's WorldTeam must cover all riders it intends to recruit.
- **art. 2.16.012 / 2.16.024** — ProTeam guarantee minimums.

The regulation establishes the *instrument* and the *currency rule*. It does **not** publish the amount, so the guarantee cannot be charted — only described. Saying otherwise would be fabrication.

## The studies this unlocks

| ID | Question | Data | Chart |
|---|---|---|---|
| E4a | Revenue and staff costs by team-year | Companies House + NBB | line by team, indexed to 2019 |
| E4b | **Press estimate vs filed accounts**, same team-year | filings + Tour Magazin / HLN claims | paired dot plot with the filing as the reference |
| E4c | Wage bill vs UCI points and wins | filings + deposit results | scatter with fit |
| E4d | Wage bill per rider | filings / rider count | bar, sorted |
| E4e | Revenue vs staff costs — who is running a deficit | filings | scatter with the 1:1 line |

E4b is the one worth leading with: it takes a number the whole sport repeats and checks it against a document.

## Caveats, to ship with every chart

1. **Entity ≠ team.** `Captains of Cycling CV` in 2020 covered the men's WorldTour squad, the U23 development team and the women's team. Joining that to "Lotto–Soudal men" overstates the men's budget.
2. **Fiscal year ≠ season.** Calendar-year filings in Belgium and the UK align reasonably with the season; French and German entities often do not.
3. **Small-company exemptions.** A team can drop from full accounts to an abridged filing between years. Absence of a P&L is recorded as "not filed", never imputed.
4. **Currency.** GBP and EUR must be converted with a dated rate, and the date stated. UCI's own rule (1 September) is a defensible convention for guarantees, not for accounts.
5. **Coverage bias.** UAE, Bahrain and Chinese-registered teams publish nothing. Any cross-team average is therefore a European-structures average, and must say so.
6. **Staff costs include staff, not only riders.** The line covers mechanics, soigneurs, management. "Wage bill" never means "rider salaries".

## Next step

Resolve entity mappings for the 2026 WorldTour field, pull the NBB CSV for the Belgian entities and the Companies House filing for Tour Racing, and confirm the reuse terms of both registers (Companies House states OGL; NBB terms to be read, not assumed). Then `SRC` rows, then E4b, then the rest.
