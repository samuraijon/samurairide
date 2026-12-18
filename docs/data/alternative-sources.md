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

## Wikipedia, Wikidata and repositories, checked 2026-12-11

The question was whether a free copy of the blocked tables exists elsewhere: a
Wikipedia list, a Wikidata query, a published dataset. Each was checked and measured.

### Wikipedia

| Page | What it holds | Used? |
|---|---|---|
| List of bicycle-sharing systems | 898 rows, launch year, closure marker | **Yes.** CH-061, DT-069, CC BY-SA 4.0 |
| 2025 Tour de France, Giro, Vuelta | race report, no prize total | No: the prize fund is not in the article |
| 2025 Tour de France Femmes | one sentence: prize fund about €260,000 | No: a single point is not a series |

The race articles do not carry prize money by year. A prize series still needs the
organiser regulations (ASO, RCS, Unipublic), which are PDFs and are not open.

### Wikidata

A SPARQL query returns 1,717 cycling-team items with labels and English aliases.
The test was whether those names can join the 864 `winner_team` strings in the UCI
deposit:

- 408 of 864 strings match a label or alias exactly after normalisation.
- That covers 2,771 of 5,212 race-years, **53.2%**.
- 18 of the 24 teams with kit-deal rows match.

So a name join would cover half the wins and a quarter of the deal teams would
drop out. K3 was later closed as an exclusion: the direct join measured 4 of 24
exact and 7 at Jaccard 0.6. The full coverage is not a reason to guess the rest.

### Repositories

| Repository | Licence | Verdict |
|---|---|---|
| TTigger/tw-cycling-data | CC BY 4.0 (DATASET.md, DATASET.en.md, docs/API.md, CITATION.cff, datapackage.json; no LICENSE file) | Accepted 2026-12-18: release dataset-v2026.11.06 downloaded and verified; SRC-050, DS-026 |
| r-huijts/firstcycling-mcp, lewis-mcgillion/procyclingstats-mcp-server | MIT / Unlicense code | Refused: the code is free, the data is FirstCycling's or PCS's |
| albertodominguezmx1/gma-cycling-dataset | Apache-2.0 | Code and pipeline, no race table to chart |
| Zenodo, Figshare searches | mixed | No cycling results or prize dataset found |

**Result:** the only new free table that survived the check is the Wikipedia
bike-share list. It is used for CH-061 and credited CC BY-SA 4.0.

## Race regulations, downloaded 2026-12-11

The prize schedule is not a database. It is a PDF that each organiser publishes
before the race. Three were downloaded, and the hashes are in `DS-011`:

| Race | File | Pages | Holds |
|---|---|---|---|
| Tour de France 2025 (ASO) | `tdf25-reglement-fr-en.pdf` | 30 | eight prize lines, total €2,305,250; tax €272,481 |
| Giro d'Italia 2025 (RCS) | `giro25-regolamento.pdf` | 21 | regular prizes €867,510; special prizes in art. 30 |
| Vuelta a España 2025 (ASO) | `12-lv25-reglamento-ingles-tecnico-v6.pdf` | 21 | prize summary, total €1,115,775 |

The PDFs stay in `data/raw/regulations/`, which is gitignored: ASO and RCS hold the
copyright, so the site publishes the figures as official facts and links the file,
never a copy. `scripts/tour_prizes.py` reads the Tour summary and stops if the eight
lines do not sum to the printed total.

All three are now charted, with the special pots kept apart: Tour 2,305,250 (includes a
24,000 bonus line), Giro 1,636,460 (867,510 regular + 768,950 special) and Vuelta
1,115,775 with no special layer. `DT-071`/`CH-063`.

**Rule for official documents:** when an official body publishes the figure in a PDF, keep
a local copy, do not publish the file, and cite the document. The copy stays in
`data/raw/`, which is gitignored. Only derived figures are published.

**Still open:** a prize series across years. That needs the regulation of each earlier
edition, and the organisers keep old files.

## Earlier editions, downloaded 2026-12-11

| Race | File | Year |
|---|---|---|
| Tour de France | `rules-reglement-tour-de-france-2019.pdf` | 2019 |
| Tour de France | `tdf-2021-reglement.pdf` | 2021 |
| Vuelta a España | `ve19-reglamento-fr.pdf` | 2019 |

All three come from ASO's own storage and are hashed in `DS-012`. The Giro 2019 and 2021
regulations were not found on an official RCS host; mirror copies exist, but a mirror is
not the organiser, so those years stay open.

## Women's races, downloaded 2026-12-11

| Race | File | Holds |
|---|---|---|
| Tour de France Femmes 2025 | `tdff25-reglement-en.pdf` | seven prize lines, €259,430 + €4,722 tax |
| Vuelta Femenina 2025 | `lvf25-reglamento.pdf` | nine classification columns and seven stage columns, total €131,020 |
| Giro d'Italia Women 2025 | `giro-women25-quadri.pdf` | article 30 summary, fourteen lines, total €250,000 |

ASO hosts the first two (hashed in `DS-013` and `DS-014`). RCS Sport hosts the Giro Women
roadbook on the race's own site (hashed in `DS-015`): the file is the full *I Quadri della
Corsa*, 194 pages, and the prize summary is on page 177. This closes the women's side: all
three women's grand tour funds are now held and charted in `CH-066`.

The Giro Women roadbook is large (40 MB) and half of it is start-list and route material, not
regulations. The recipe reads only the summary block, so the extra pages cost nothing at run
time. A 2024 roadbook was found on a CloudFront URL with the same fourteen lines and the same
total, but the host's ownership is not confirmed, so that copy is not registered or cited.

The next women's gap is a second year. The 2024 Tour Femmes and Vuelta Femenina regulations
were not fetched in this pass.
