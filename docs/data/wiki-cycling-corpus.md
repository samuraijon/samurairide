# English Wikipedia cycling corpus — census, 2026-12-09

> Source: English Wikipedia, `Category:Cycling` and its subcategories, read through the MediaWiki
> API at `https://en.wikipedia.org/w/api.php` on 2026-12-09. Licence **CC BY-SA 4.0**; attribution
> "Wikipedia contributors, English Wikipedia". Tables: `data/derived/wiki-cycling-pages.csv` (7,304
> rows) and `data/derived/wiki-cycling-census.csv` (1,200 rows), hashes in
> `data/derived/wiki-cycling-census.meta.json`. Not yet in `data/register.csv`.

## What was counted

Breadth-first walk from `Category:Cycling`, three levels of subcategory deep, one API request per
category for its subcategories and one per 500 pages via `generator=categorymembers` with
`prop=info`. Pace: one request per second, descriptive User-Agent with a contact URL. **1,472
requests, 1,200 categories, 7,304 article pages.**

| | Value |
|---|---|
| Article pages | 7,304 |
| List pages | 214 (2.9%) |
| Wikitext bytes, all pages | 76,692,214 (0.077 GB) |
| Mean / median page size | 10,500 / 5,067 bytes |
| Largest page | 466,621 bytes |
| Top 10% of pages, share of all bytes | 48.1% |
| Categories crawled | 1,200 of 1,200 discovered before the cap |
| Categories with no direct articles | 363 |
| Depth reached | 3 |

Pages by category depth: 51 at depth 0, 772 at depth 1, 2,711 at depth 2, 3,770 at depth 3.

## Validation, not assumption

Every crawled category's article count was compared with the live `prop=categoryinfo` value after
the crawl: **1,200 of 1,200 matched, 0 mismatches.**

Two things had to be fixed to get there, and both are recorded rather than smoothed over:

1. A first pass at 0.2 s pacing drew **HTTP 429** and truncated 4 categories. The crawl was slowed
   to 1 s and those four were re-fetched. 17 request attempts failed in total and were retried.
2. The page store was keyed by string ID while the membership check used an integer, so a page met
   in a second category overwrote its recorded category. The published `category` column is now the
   **first** category in breadth-first order that lists the page, rebuilt from each category's own
   membership list.

## The biggest subcategories

Direct members only. A page can sit in several categories, so these counts overlap and **must not be
summed** (the column adds to 9,646 against 7,304 distinct pages).

| Category | Depth | Articles | Lists | Bytes |
|---|---|---|---|---|
| Doping cases in cycling | 2 | 414 | 1 | 6,560,617 |
| Cycling team stubs | 2 | 373 | 0 | 1,303,141 |
| Cycling stubs | 1 | 330 | 0 | 1,438,410 |
| Cycling race stubs | 2 | 311 | 0 | 1,257,801 |
| Cross-country mountain bikers | 3 | 256 | 0 | 2,191,387 |
| Cycle manufacturers of the United States | 3 | 146 | 0 | 1,326,265 |
| Paris–Roubaix | 3 | 138 | 0 | 795,819 |
| Paris–Tours | 3 | 122 | 0 | 479,184 |
| Cycling organization stubs | 2 | 100 | 0 | 220,086 |
| Mountain bike manufacturers | 2 | 100 | 0 | 1,094,530 |
| Downhill mountain bikers | 3 | 98 | 0 | 691,480 |
| Olympic cycling venues | 3 | 97 | 1 | 2,315,083 |

The list-heavy corner is small and specific: `Lists of wins by cycling team` (38 pages),
`Lists of cyclists` (31), `Cycling-related lists` (18), `Career achievements of cyclists` (12).

## What a full text copy would cost, and why it is not held

- **Wikitext: 0.077 GB** for these 7,304 pages. That is the complete text of the corpus as counted.
- **Rendered HTML: roughly 2.5–3× the wikitext**, so about 0.2 GB, before any template expansion
  that pulls in maps, tables and references.
- **Media: not counted at all.** Every rider photo, team jersey and route map lives on Commons as a
  separate file with its own licence; a real copy of the illustrated corpus is tens of GB.

None of it is held. A 77 MB blob of article text adds nothing that the byte length and the
membership counts do not already give, and CC BY-SA obliges every reuse to carry attribution and
share-alike — a cost that only makes sense for material the handbook actually quotes. The census
keeps the measurements and stores no article text.

## What this dataset can plot, without a table

1. **Articles per subcategory** — top 30 bars, with the overlap caveat printed under the axis.
2. **Article size distribution** — histogram of `bytes` on a log x-axis; median 5,067 against mean
   10,500 shows the long tail.
3. **Concentration curve** — cumulative share of bytes against pages ranked by size; the top 10%
   holds 48.1%. One line, no table.
4. **Lists as a share of each subcategory** — 214 lists in total, concentrated in four categories;
   a dot plot by subcategory.
5. **Corpus shape by depth** — 51 / 772 / 2,711 / 3,770 pages at depths 0–3.

## Limits, stated before anyone quotes a number

- **The category cap was hit at 1,200 categories.** The walk is complete to depth 2 and **partial at
  depth 3**, so 7,304 is a floor, not the size of the corpus. The page cap of 15,000 was not
  reached.
- **Direct membership only.** A page is counted once, under its first category. Parent-category
  totals do not include their descendants.
- **Redirects, templates, files, portals and project pages are not counted.** Article space only.
- **"List" is a title rule** (`List of`, `Lists of`, `Timeline of`, `Glossary of`, `Outline of`), so a
  list with another title is counted as an article and a prose page starting "List of" is counted as
  a list.
- **Bytes are wikitext bytes from `prop=info`**, not rendered size, not reading time, not quality.
  A stub and a featured article differ in bytes; bytes do not measure either.
- **Nothing here is about readers.** No pageviews, no links, no edit history. Those need separate
  sources and separate care.
