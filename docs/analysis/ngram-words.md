# Seven cycling words in printed English, 1900–2019

> `DT-048`, `SRC-033` (Google Books Ngram, CC BY 3.0), `CH-040`. The term list is frozen in
> `docs/analysis/ngram-terms.md`, written before the fetch. Verification:
> `verification/ngram-cycling.txt` (840 values, PASS).

## Settings

Corpus `en-2019`, years 1900–2019, case-insensitive (the API's `(All)` series only), smoothing 0,
one request for all seven terms. The value is the term's share of all words printed in that year,
times one million.

## The numbers

| Term | 1900 | Peak | Peak year | 2019 |
|---|---|---|---|---|
| velocipede | 0.24 | 0.24 | 1900 | 0.05 |
| bicycle | 7.72 | 7.72 | 1900 | 4.90 |
| bike | 0.22 | 12.04 | 2014 | 9.80 |
| cycling | 1.11 | 5.85 | 2012 | 4.74 |
| cyclist | 0.60 | 0.74 | 2017 | 0.56 |
| bicycling | 0.37 | 0.83 | 1994 | 0.34 |
| bicyclist | 0.16 | 0.40 | 1977 | 0.09 |

Crossings, taken from the series rather than from memory:

- **bike passes bicycle in 2003** (first year of the final run above).
- **cyclist passes bicyclist in 1978**, twenty-five years earlier.

## Reading it

The person's word changed first and the machine's word changed later. *Bicyclist* peaks in 1977,
the year before *cyclist* passes it, and never recovers; *bicycle* peaks in 1900 and has been
falling since.

## What it cannot say

The corpus is scanned books. Magazines, manuals, catalogues and the web are absent, so a word used
in cycling print is undercounted. The composition of published books changes across 120 years, and
a term must appear in 40 books in a year to register. The two panels of the chart use different
vertical scales on purpose: the machine panel reaches 12 per million and the person/activity panel
reaches 6.
