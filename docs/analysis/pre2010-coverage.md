# Pre-2010 results — what Wikipedia actually carries

> `GR-015` said pre-2010 placements were out of scope. This pass measured what is
> there before asking for a scope decision. The answer: **491 men's editions across
> the five monuments, top-ten only**, and **22 women's editions** — enough for
> monument history, too thin for a women's decade trend.

## Method

`scripts/wiki_pre2010.py` reads edition articles through
`https://en.wikipedia.org/w/index.php?title=<Edition>&action=raw` (the `api.php`
endpoint is 429-blocked from this host). One request per second, raw wikitext
cached under `.cache/wiki-pre2010/` (gitignored), descriptive User-Agent.

Parsing handles the four formats the edition pages use:

- a `Results` / `Result` / `Final classification` / `General classification` /
  `General standings` wikitable, with rank as `!1`, `|1`, `|'''1'''` or a styled cell;
- `{{Cyclingresult|rank|rider|nat|team|time}}` template rows (older women's editions);
- `{{sortname|First|Last}}` and `{{flagathlete|[[Name]]|NAT}}`;
- infobox `first` / `second` / `third` podium fields when a table starts at 4th —
  which is how the women's World Championships pages are built.

Two placeholders become blanks, never guesses: a missing team or nationality is
left empty.

## Coverage

| | Articles attempted | Pages with ranked rows | Rows | Editions |
|---|---:|---:|---:|---:|
| Men, five monuments 1900–2009 | 550 | 491 | 4,718 | 491 |
| Women, every edition article found | 300 | 22 | 219 | 22 |
| **Total** | **850** | **502** | **4,868** | **513** |

| Race | Editions | Rows | First–last |
|---|---:|---:|---:|
| Paris–Roubaix | 103 | 991 | 1900–2009 |
| Giro di Lombardia | 103 | 995 | 1905–2009 |
| Milan–San Remo | 100 | 944 | 1907–2009 |
| Tour of Flanders | 93 | 927 | 1913–2009 |
| Liège–Bastogne–Liège | 92 | 861 | 1908–2009 |
| World Championships – women's road race | 15 | 150 | 1982, 1996–2009 |
| Tour of Flanders (women) | 5 | 50 | 2004–07, 2009 |
| Giro d'Italia Femminile | 2 | 19 | 2008–09 |

Missing men's years are mostly the years the race was not held (the two wars,
Milan–San Remo before 1907) and a handful with no article (Milan–San Remo 1908–10,
1966; Paris–Roubaix 1915–18 and 1940–45). Forty-seven editions carry fewer than ten
rows because the source table itself stopped at 7–9 places.

### Women's pre-2010: the honest position

- **Tour of Flanders** — article available for 2004, 2005, 2006, 2007 and 2009.
  The 2008 race ran; no edition article exists.
- **World Championships road race** — standalone articles for **1982 and 1996–2009**
  only. The championships ran every year, but 1983–1995 have no event article.
- **Giro d'Italia Femminile** — only 2008 and 2009 have articles.
- **No pre-2010 women's Paris–Roubaix, Liège–Bastogne–Liège or Lombardia** because
  those races did not exist: Roubaix Femmes began in 2021, LBL Femmes in 2017, and
  there is still no women's Lombardia. Milan–San Remo Women *did* run as the
  Primavera Rosa from 1999 to 2005, but Wikipedia has no edition articles for it;
  only a past-winners table on the race page.
- **No women's Tour de France edition articles** were found under
  `"<year> Tour de France Féminin"` for 1950–2009.

So women's pre-2010 data here is 22 editions and 219 placings — a record, not a
series. A women's chart should show the recorded winners and say `n = 22`, or wait
for a winners-only acquisition from the race pages (Milan–San Remo Women and the
Flanders winners tables both exist).

## What the table can support

| Chart | Verdict |
|---|---|
| Monument winners' nationality by decade, 1900–2009 | **Yes** — 491 editions, nationality present on 87% of rows |
| Team dominance in the monuments | **With a caveat** — team blank on 50% of rows; chart the known half and state coverage |
| Winner age at victory | **After a join** — needs rider birth dates (Wikidata P569); not in this table |
| Podium depth (top-3 vs top-10 nationality) | **Yes** — complete top-3 for every edition after the infobox fallback |
| Women's winners, 1982–2009 | **Descriptive only** — 22 editions across three races; no decade trend |
| Stage-level results before 2010 | **No** — edition articles carry the race result, not stage results |

## Registration

- `SRC-014` — Wikipedia edition articles, `https://en.wikipedia.org/`, CC BY-SA 4.0,
  class B, retrieved 2026-12-08, coverage `502 pages parsed; 4,868 placings`.
  Note: top-ten ceiling; women's article coverage as listed above.
- `DT-020` — `data/derived/pre2010-top10.csv`, 4,868 rows,
  sha256 `fe55ae88e1cdebd200aaeedcc18cd700666a90ef4e149e46f5500567a005bdb9`,
  recipe `scripts/wiki_pre2010.py`. If `DT-020` is taken by another pass, renumber
  and update `pre2010-top10.meta.json`.
