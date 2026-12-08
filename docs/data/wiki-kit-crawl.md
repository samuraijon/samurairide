# Wiki kit crawl — method and pilot, 2026-12-08

> Status: **pipeline built, pilot run, not registered.** `scripts/wiki_kit_crawl.py` reads team
> articles on English and Dutch Wikipedia and samples the kit they describe. No table from it is in
> `data/register.csv` yet, because the pilot is a coverage measurement, not a dataset.

## What the wikitext actually holds

Two different structures, and they behave differently:

- **Dutch Wikipedia** carries the kit as template parameters: `pattern_b1 = _Flanders_Baloise_2023`,
  `leftarm1 = ffff01`, `body1`, `shorts1`. The pattern filename contains the season, so the kit is
  dated by name rather than by upload date.
- **English Wikipedia** carries one `kit_image` — for Team Flanders–Baloise that is a **non-free
  fair-use photo of the 2012 Mercator jersey, uploaded in 2019** and still in the 2026 infobox.

That second case is why the upload date is a fallback only. The kit is 2012; the file is 2019.

## Method

1. Enumerate team articles from the UCI category trees on each wiki (page endpoints, not `api.php`).
2. Parse `pattern_b*`, `body*`, `leftarm*`, `rightarm*`, `shorts*`, `kit_image`, `tenue`, `geldig`,
   `disbanded`.
3. Match `pattern_b1` to a Commons kit-template file and sample it: alpha is the mask for PNG/SVG,
   the modal border colour is removed for JPEG, and **white is kept** as a kit colour.
4. If there is no pattern, sample the jersey photo and record its licence and upload date.
5. Publish hex, share, family, page URL, file, licence. Never publish the image.

Licence handling: free files (CC0 / PD / CC BY / CC BY-SA) are archived in `.cache/wiki-kits/`,
which is gitignored. Fair-use photos are archived there too, as **analysis only** — no file is
committed or shipped, and the published row carries only the extracted colour plus the citation.
Remove the cache and the derived rows are all that remain.

## Pilot result (2026-12-08)

- 120 English + Dutch articles: **24 rows** — 14 kit-parameter rows, 10 jersey-photo rows, 0 free
  photos (every English photo sampled was fair-use).
- 140 Dutch articles, season categories excluded: **26 kit-parameter rows**, seasons 2019–2023.
- Wikimedia's `api.php` answered **429 on every request** from this host during the run; the crawler
  was rewritten to use `action=raw`, category HTML and `Special:FilePath`, which stayed at 200.
  Category-by-category crawling is therefore slower than a batched API call would be.
- Licence detection initially missed `{{Self|cc-by-sa-4.0}}` (template nested inside another), so
  the pilot's licence column is empty even where a Commons pattern was used. Fixed in
  `licence_of()` afterwards; the next run fills it.

## What it would take to finish

- Run the full en + nl tree (and de/fr) outside peak rate limits, with the licence fix, and re-check
  the 30-image sample against a manual reading of the jersey.
- Join team names across renames (Rabobank → Visma; Topsport Vlaanderen → Sport Vlaanderen → Team
  Flanders) before any team-season expansion, or the same team is counted three times.
- Spans only where the pattern name or article states a season; a single photo is a dot, not a bar.
