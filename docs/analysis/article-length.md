# How long is a cycling article?

`CH-076`, built from `DT-099` (`data/derived/article-lengths.csv`), a 7,304-row table made by
`scripts/article_length.py` from the Category:Cycling census. The measure is wikitext bytes from
`prop=info`; no article text is stored or read.

## Result

- Median: **5,067 bytes**.
- Longest: **2026 UCI Mountain Bike season**, **466,621 bytes**.
- **214** pages are lists by title.
- Most articles sit in the lower bins; the tail is tables and lists, not long essays.

## Limit

Bytes are not words. Wikitext includes templates, links and tables, so a large page may be a results
table rather than a long argument. The census stopped at a 1,200-category cap, so 7,304 is a floor.
The measure says nothing about quality or readership.

## Reproduction

`python3 scripts/article_length.py` writes `DT-099`; `scripts/emit_results.py` writes
`analysis/article-length/results.json`; `qms-check` rules 17, 18, 24, 25 and 26 check the register,
reconciliation, page, printed figures and mobile fallback.
