# When did gravel and the Tour enter printed English?

**Chart:** `CH-081` · `/charts/gravel-tour/`
**Data:** `DT-103` (`data/derived/ngram-gravel-tour.csv`), 240 values
**Source:** `SRC-033`, Google Books Ngram, English 2019 corpus

## Result

- “Gravel bike” first appears in 1978 but stays below 0.0004 per million before 2010; it peaks in 2017 at 0.0018 per million words.
- “Tour de France” is present across 1900–2019 and peaks in 2011 at 0.446 per million.
- The two panels use separate vertical scales.

## Method

One request for both terms, English 2019 corpus, case-insensitive, smoothing 0. Only the `(All)`
case series is used. The raw response is checked in as `ngram-gravel-tour.raw.json`.

## Limits

Printed books only. The corpus composition changes over 120 years. A zero can mean the phrase was
below the register threshold, not that nobody used it. “Gravel bike” is a phrase, not the single word
“gravel”.
