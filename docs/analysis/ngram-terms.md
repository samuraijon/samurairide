# Google Books Ngram terms: the frozen list

> Pre-registration for `DT-048` / `CH-040`. Written **before** the fetch, as PLAN-GRAPHS §5
> requires: a term list chosen after seeing the lines can always be made to tell a story.

## The question

When did English writing switch from *velocipede* and *bicyclist* to *bicycle*, *cyclist* and
*bike*? The Ngram corpus measures the share of printed words, so it can show which word a writer
reached for in each year.

## The frozen list (7 terms, case-insensitive)

| Term | Why it is here |
|---|---|
| `velocipede` | the nineteenth-century word for the machine |
| `bicycle` | the word that replaced it |
| `bike` | the short form, and its rise |
| `cycling` | the activity |
| `cyclist` | the person |
| `bicycling` | the older form of the activity |
| `bicyclist` | the older form of the person |

Each pair is the point of the chart: `bicycle`/`bike`, `cycling`/`bicycling`, `cyclist`/`bicyclist`.
No term is added or removed after the fetch. If a term returns no data, it is drawn as absent and
named in the caption.

## Fixed settings

- Corpus `en-2019`, the English 2019 dataset, and the one Google still serves.
- Years 1900–2019: 120 points per term.
- Case-insensitive, which the API returns as `(All)`; the API is case-sensitive by default.
- `smoothing=0`, so every point is that year's own value. Google's viewer defaults to a moving
  average of 3; this chart does not.
- One request for all seven terms, so the same corpus total divides every series.

## What the number means

The value is the term's share of all words printed in that year, multiplied by one million. It is
a share, not a count: the corpus grows every year, and a term can lose share while its total count
rises.

## Known limits, fixed in advance

- Books only, and only the books Google scanned. Manuals, magazines and web writing are outside
  the corpus, so a word that lived in cycling magazines is undercounted.
- OCR errors and mis-scanned text move small values.
- The corpus composition changes over 120 years: more science, more fiction, different publishers.
  A change in a word's share can be a change in what was published.
- A term must appear in at least 40 books in a year to register, which hides very rare words.
- The licence is CC BY 3.0 Unported, the licence Google states for the Ngram datasets.
