# Jersey colour over time — what could extend DT-019 beyond 35 teams

> Written 2026-12-08 for the per-team timeline on `/charts/kit-colours/`. `DT-019` holds **35 teams**
> (21 men's, 14 women's) and **284 team-seasons**, 2010–2026, from the owner's Kit Index (`SRC-010`).
> This note records what else exists, under which class, and what each would actually add. Most
> candidates here are not registered because they are not held. The Wikipedia team-season and team-article
> kit images are now held privately for analysis and registered as `SRC-055`, `SRC-056`, `DS-032`,
> `DT-113`, `DT-114` and `DT-115`; their image files are never published.

## What the held record can and cannot do

- It can trace a team season by season: 35 rows, 19 of which change colour family at least once
  (11 of 21 men's, 8 of 14 women's), most often `SD Worx-Protime` with 4 changes across 4 families.
- It cannot claim the peloton: 2–15 teams a season against roughly 18 men's and 15 women's WorldTeams,
  and most spans before 2016 carry no source key (drawn outlined on the page).

## Candidate sources, in order of usefulness

| Source | What it gives | Class | Licence / terms | What it would add |
|---|---|---|---|---|
| **ProCyclingStats — team "Shirts per season"** (`procyclingstats.com/team/<team>-<year>/statistics/shirt-per-season`) | a shirt image and name for every season of a team's history, back to the 2000s (e.g. Alpecin: 2009–2026 under six names) | D/E | No open licence; ToS forbid scraping and bulk use | The only near-complete **team × season** index. Usable only under a paid/written licence — one enquiry, same shape as the PCS results question (`GR-015`) |
| **Cyclingnews annual kit galleries** (2016, 2022, 2023, and every season since) | one article per season covering most WorldTeams, with the team's own kit photos and a caption describing the colour change | C | Press/editorial; facts citable with credit; images not mirrored | ~25–30 team-seasons per season. The most practical manual route to 2019–2026: one article per season, dominant colour read off the caption and photo |
| **Team press kits and team sites** | the primary statement "this is our 2024 kit", with year | C | Press use with credit; numbers/facts, no image mirroring | The recent seasons, where the Kit Index is thinnest (4 of 13 men's 2026 spans editorial) |
| **UCI team presentation pages** (`uci.org`, team presentation releases) | registered WorldTeam/Women's WorldTeam lists plus kit imagery per season | B | Official facts, cited | Confirms **which teams existed** each season — the roster that stops a timeline inventing or missing a team |
| **Wikimedia Commons** — categories `Cycling jerseys`, `Cycling team jerseys`, `Cycling clothing` and file-namespace searches such as `cycling jersey`, `cycling kit`, `cycling shirt` and `bike jersey` | free-licensed jersey graphics, scans and event photographs, plus championship jerseys | A | CC0 / PD / CC BY / CC BY-SA / GFDL / OGL / Free Art Licence per file | `SRC-008` now holds **6966 measured images** and 55,666 palette rows. The crawl adds **championship**, trade-team and event-photograph palettes, not a dated team-season timeline. It is automated: a run refreshes its own records and figures, and a dispatch run commits any real change directly to `handbook/main` (`GR-002`, `GR-012` closed) |
| **Wikipedia team-season and team-article pages** | infobox kit colours, supplier, sponsors, changes, `kitimage`/`kit_image` files (en and nl team articles) | A/B | CC BY-SA text; each image under its own file-page licence (229 fair-use, 27 free) | `DT-113`/`DT-114` hold measurements for 256 page-image rows / 251 distinct files (95 team-season, 161 English team-article; 229 fair-use, 27 free) plus 68 kit-parameter rows; `image_kind` separates drawings, swatches, ambiguous files and kit-parameter rows; images stay in gitignored private storage, measurements only are published. See [`wiki-kit-crawl.md`](wiki-kit-crawl.md) |
| **Wikidata** | team, season, supplier, sponsor statements | CC0 | — | Roster and sponsor joins (team identity across renames, `GR-011`), not colour |
| **Editorial retrospectives** (Cyclist "history in 15 jerseys", Sicycle "13 years of ProCycling kits") | narrative, mid-season changes, one-off kits | C | Editorial; cite facts only | Anecdotes and caveats (mid-season sponsor changes), not a dataset |

## What a serious extension would look like

1. **Roster first.** Take the UCI WorldTeam and Women's WorldTeam lists per season (Class B) as the
   spine, with `team_id` from the registry (`GR-011`), so a team that was Rabobank → Blanco → Belkin →
   LottoNL → Jumbo → Visma is one row that changes name, not six teams.
2. **Then colour, one season per article.** Cyclingnews galleries 2019–2026 and team press kits for the
   current season; dominant colour recorded with the caption or page as its source, not inferred from a
   photograph.
3. **Then the licence question.** ProCyclingStats is the only complete index; approach it for a licence
   rather than scraping, and record the decision either way.
4. **Never** infer a colour from a race photograph: under floodlights a navy kit reads black. The Kit
   Index's own rule — dominant colour with a source key, editorial marked as editorial — is the one to
   keep.

**Realistic ceiling without a licence:** ~33 teams × 10 seasons ≈ 330 team-seasons, of which the held
record already covers 284, with the gaps concentrated before 2016 and in 2026. The gain is coverage of
the *recent* peloton and a verified roster, not a century of kit history: pre-2000 kits exist mainly as
photographs in archives with no reusable licence.
