# Wikipedia kit images — private copy and measurement, 2026-12-19

> Status: **full run complete; registered as `SRC-055`, `SRC-056`, `DS-032`, `DT-113`, `DT-114` and `DT-115`.**
> `scripts/wiki_kit_crawl.py --seasons --teams --fresh` crawled **1,121 articles**:
> 296 English Wikipedia team-season pages that set `kitimage`, 162 English team articles
> with a non-empty `kit_image`, and 663 Dutch team articles from the `Wielerploeg` tree.
> It stored **256 page-image rows (251 distinct files)** in the gitignored private store
> and published only measurements. Every candidate has an explicit decision: 256 stored,
> 1 failed (a missing Dutch file page) and 1 skipped (a commented-out value).

The owner instruction for this pass: download the fan-drawn or fair-use Wikipedia jersey
images, save them locally, do analysis with them, and do not publish the image files.
This page records what was saved, what was measured, how `image_kind` is assigned, and
what stays private.

## What is held

| Layer | Where | Committed? | Contents |
|---|---|---|---|
| Private images | gitignored private store (`images/<sha1-16>.<ext>`) | **No** | 251 distinct files, 10,318,817 bytes; 118 JPEG, 134 PNG, 4 GIF; width 113–330 px, height 100–497 px |
| Private manifest | gitignored private store (`manifest.csv`) | **No** | 256 page-image rows: file, article, scope, licence, `stored`, `image_kind`, source page, image URL, local path, sha1, bytes, width, height, MIME, retrieval date |
| Measurements | `data/derived/wiki-kit-images.csv` (`DT-113`) | Yes | 324 rows: 95 team-season image rows + 161 team-article image rows + 68 kit-parameter rows; 208 teams in image rows |
| Palettes | `data/derived/wiki-kit-palettes.csv` (`DT-114`) | Yes | 2,008 rows: 251 distinct files × 8 ranked colours, with hex, area share, HSL saturation and lightness, and `image_kind` |
| Crawl log | `data/derived/wiki-kit-crawl-log.csv` (`DT-115`) | Yes | 258 candidate decisions: 256 stored, 1 failed, 1 skipped; file titles and page URLs only |
| HTTP cache | `.cache/wiki-kits/http/` (gitignored) | **No** | Page wikitext, file wikitext, search response and image responses for replay |

Five image files are used on two articles each, so the manifest has 256 page-image rows
for 251 distinct files (`DT-114` deduplicates palettes by file):

- `File:Gazprom–RusVelo jersey.png` — Gazprom–RusVelo and RusVelo Women's Team
- `File:Human Powered Health Kit Image.png` — Human Powered Health men's and women's teams
- `File:2021 Intermarché–Wanty–Gobert Matériaux.jpg` — team article and 2021 season article
- `File:Movistar Team jersey.png` — Movistar Team (Continental Team) and 2016 Movistar Team season
- `File:Philippe Wagner–Bazin.png` — Philippe Wagner–Bazin and Wagner Bazin WB

No image is in git, `data/raw/`, the build output or the site. The committed tables contain
no local image path, no image hash and no image bytes. The private manifest is the only map
from a citation to its stored file. The manifest SHA-256 is registered in `DS-032`; image
SHA-1 values stay in the private manifest. Removing the gitignored private store removes
the images and leaves the measurements and citations.

## Scope and discovery

1. **English team-season pages.** Search `insource:"kitimage"` in article namespace returns
   **296** team-season articles. **95** set an active image file (including
   `File:600px Rosso e Blu3-Flag.svg` on `2014 Team Katusha season`, which the earlier pass
   silently skipped as a flag file); **201** have the parameter blank.
2. **English team articles.** Search `insource:/kit_image[ ]*=[ ]*[^ \n|}]/` returns
   **162** articles. **161** yield an active image stored in this pass; one
   (`Xerez DFC Fútbol Sala`) has only a commented-out `kit_image` and is logged as skipped.
   Two pages (`Doltcini–Van Eyck–Proximus` and `AG Insurance–Soudal`) repeat `kit_image` with
   a later blank value; the parser keeps the first non-empty value instead of letting the
   blank overwrite it.
3. **Dutch team articles.** `Categorie:Wielerploeg` (depth 3, year/list categories excluded)
   yields **663** team articles; the Dutch `kitimage` search adds Team Flexpoint. The crawl
   finds **64 Dutch kit-parameter rows** and **1 image candidate**:
   `Team Flexpoint` sets `kitimage = Jersey_ctw_FLX.jpg`, but that file page returns HTTP
   404 on nl.wikipedia.org and Commons. It is recorded as **failed** in `DT-115`, not
   skipped. No Dutch team-article photo file was resolvable; the Dutch coverage is the
   full article crawl plus template-colour rows. Four English team articles also supply
   kit-parameter rows.
4. **File resolution and licence.** For every candidate the crawler reads the file page,
   follows a file redirect, and falls back to Commons for the licence and author. It downloads
   through `Special:FilePath` at width 260 (SVG files arrive as PNG renders), hashes the
   bytes with SHA-1, and saves the bytes in the private store. Licence labels in this run:
   fair use 229, CC BY-SA 17, CC BY 3, public domain 3, GFDL 2, CC0 2. No file has an
   unreadable licence (0 `private-analysis-only`).
5. **Measurement.** Fit to 200 px; drop the modal border colour for opaque images (alpha
   masks transparent pixels); quantise each channel to 16 levels (white is kept as a kit
   colour); rank up to 8 colours by area share; compute HSL saturation and lightness. The
   top two colours are copied into the `DT-113` summary row; all eight are in `DT-114`.

Wikimedia's `api.php` is rate-limited from this host; the crawl uses the search API for
discovery once, then page endpoints (`action=raw`, category HTML, `Special:FilePath`) with
a 0.35 s pause and 429/503 backoff. Every response is cached under `.cache/wiki-kits/http/`;
a replay of the full run from that cache took about 8 seconds. The separate free-only
Commons archive (`scripts/kit_archive.py`, `scripts/kit_fast_crawl.py`, `DT-005`) is
unchanged.

## Image-kind classification rule

Every row in `DT-113`, `DT-114` and the private manifest carries `image_kind`. Evidence is
read from the file title, the file-page description and the file-page categories (English,
Dutch, French, German and Spanish category prefixes). Rules apply in this order:

| Value | Evidence rule | Meaning | Rows in `DT-113` | Unique images in `DT-114` |
|---|---|---|---:|---:|
| `colour_swatch` | Title, description or category contains `swatch`, `colour swatch`, `flag`, `flag icon`, `colour combination`, `colour icon` (or US spellings), or the title starts with `600px`; measured fallback: top colour share ≥ 0.75 and no more than two palette colours reach 0.05 | Flag/colour swatch, not a jersey drawing | 3 | 3 |
| `photograph` | Title, description or category contains `photo`, `photograph`, `picture`, `team photo`, `group photo`, `in action`, `riding`, `wearing`, `podium`, `training`, `portrait`, `squad`, `line-up`, `in the peloton`, `race photo`, `stage photo`, or `at/during a race`, `stage` or `tour` | Photograph of a jersey, rider or team | 0 | 0 |
| `flat_jersey_drawing` | Title, description or category contains `jersey`, `kit`, `teamkit`, `maillot`, `tenue`, `shirt`, `tricot`, `trikot`, `camiseta`, `maglia`, `drawing`, `illustration` or `graphic` (singular or plural; `maillot` also matches inside a word) | Flat kit/jersey drawing or graphic | 194 | 190 |
| `other` | No keyword match above and the measured fallback is not a swatch | Ambiguous file (for example a low-resolution team-named PNG whose file page gives only the team name and no jersey keyword); the measured palette alone cannot separate a flat graphic from a jersey photograph | 59 | 58 |
| `kit_params` | Kit-parameter row with no stored image; colours come from infobox template hex values | Not an image row; label keeps every row filterable | 68 | 0 |

Palette rows repeat their image's `image_kind`: `DT-114` has 1,520 `flat_jersey_drawing`
rows, 464 `other` rows and 24 `colour_swatch` rows (190 + 58 + 3 = 251 distinct files × 8).
The three `colour_swatch` images are `File:600px rossonero.png`,
`File:600px Giallo e Verde.png` and `File:600px Rosso e Blu3-Flag.svg`, all on team-season
pages. Explicit `kit_image`, `kitimage` and `tenue` values are never skipped on filename
content: a swatch or a team named Champion System is a source image and is classified after
measurement. The skipped row in this run is the commented-out value on Xerez DFC Fútbol
Sala; the failed row is the missing Team Flexpoint file.

## Result of the 2026-12-19 run

- **1,121 articles** crawled: 296 team-season + 162 English team + 663 Dutch team;
  **0 article fetch errors**.
- **258 candidates** logged: **256 stored** (95 team-season, 161 team-article),
  **1 failed** (`File:Jersey ctw FLX.jpg` on Team Flexpoint, HTTP 404) and **1 skipped**
  (commented-out `Segunda Equipación Xerez DFC 15-16.png`).
- **256 manifest rows / 251 distinct files**, 10,318,817 bytes (118 JPEG, 134 PNG, 4 GIF;
  width 113–330 px, height 100–497 px). **229 fair-use analysis-only**, **27 free**
  (CC BY-SA 17, CC BY 3, public domain 3, GFDL 2, CC0 2); **0 licence unread**.
- **Team-season images: 95 rows**, 49 teams; seasons **2007** (1), **2013** (1), **2014** (6),
  **2015** (2), **2016** (7), **2017** (6), **2018** (6), **2019** (8), **2020** (19),
  **2021** (20), **2022** (19). Sex: 93 men's, 2 women's; levels: 74 world, 14 pro, 7 unknown.
- **Team-article images: 161 rows**, all English; 135 men's, 26 women's; levels: 65 unknown,
  48 continental, 28 pro, 20 world. Team-article photos are dated only where the article
  pattern or title supplies a year; most have blank season and `confidence = low`.
- **Kit-parameter rows: 68** (64 Dutch, 4 English; 67 teams) with `image_kind = kit_params`
  and blank `stored`.
- **Image-kind rows:** `flat_jersey_drawing` 194, `colour_swatch` 3, `other` 59,
  `photograph` 0, `kit_params` 68. The 59 `other` rows are mostly low-resolution local
  fair-use PNGs (plus one free Commons file, `File:Kas862.jpg`) named after the team with
  only the team name as description; some are clean drawings and some look like product
  photographs, so they are left filterable as `other` rather than guessed.
- **Colour summary:** dominant family mixed 165, black 24, white 17, red 14, navy 10,
  blue 8, yellow 8, green 4, orange 3, grey 1, pink 1, purple 1. Top-colour area share
  averages 0.297; 92 of 256 images have a top share below 0.20. Authors are stated on
  148 of 256 file pages.
- `File:Topsport Vlaanderen-Mercator jersey.jpg` (Team Flanders–Baloise),
  `File:Mercier-1960 jersey.png` (Mercier), `File:Champion System jersey.jpg` and
  `File:Roompot–Oranje Peloton jersey.png` are present and classified
  `flat_jersey_drawing`. The 2021 Deceuninck–Quick-Step image is present as
  `File:2021 Deceuninck–Quick-Step jersey.jpg` (fair-use analysis-only).

## What the measurements can and cannot say

- **Can:** compare measured palettes for 256 page images across 208 teams and 68
  kit-parameter rows, filter drawings from swatches and ambiguous files by `image_kind`,
  count colour families, and check secondary-colour shares from the 2,008-row palette
  table. All palette rows are derived from the saved private copies, so a second pass
  (different crop, quantiser or mask) can run offline.
- **Cannot:** call this a full team-season timeline. 201 of 296 team-season pages carry no
  image; team-article photos are mostly undated; only two women's team-season rows and no
  Dutch team-article photos resolved. A page image is evidence for that page, not a
  complete wardrobe or a verified first-use date.
- **Cannot:** verify that every file is fan-drawn. The licence and author are what the
  Wikipedia file page states; 229 files are marked fair-use/non-free and held for private
  analysis only. The 59 `other` files lack descriptive jersey/photo evidence, and the corpus has no
  `photograph` row: files described as "Jersey of ..." and categorised as cycling jerseys
  are classified as flat drawings by the documented rule, not by visual inspection.
- **Cannot:** claim zero failures at source. Team Flexpoint's Dutch `kitimage` points to a
  file that returns HTTP 404 on nl.wikipedia.org and Commons; the failure is recorded in
  `DT-115` rather than hidden. The crawl meta reports `unresolved_errors = 0`: every
  candidate has a decision with a reason, so this recorded 404 is a resolved failure row,
  not an unresolved error.

## Licence separation and owner choice

`DT-113` and the private manifest both carry a `stored` column:

| `stored` | Meaning | Team-season | Team-article | Total image rows |
|---|---|---:|---:|---:|
| `fair-use-analysis-only` | Fair-use/non-free file page; private copy for analysis only, never published | 92 | 137 | 229 |
| `free` | Free licence (CC BY-SA, CC BY, public domain, GFDL or CC0); still held only in the private store for this pass | 3 | 24 | 27 |
| `private-analysis-only` | Licence could not be read from the file page or Commons | 0 | 0 | 0 |
| blank | Kit-parameter row with no stored image (`kit_params`) | 0 | 0 | 68 |

The owner can therefore exclude fair-use rows from any later chart or table by filtering
`stored = fair-use-analysis-only`, or use the 229 fair-use plus 27 free measurements for
analysis. Removing the gitignored private store removes the images and leaves the
measurements and citations.

## Reproduce

```bash
python3 scripts/wiki_kit_crawl.py --seasons --teams --fresh
python3 scripts/wiki_kit_records.py
python3 scripts/variables_audit.py
python3 scripts/descriptives.py
python3 scripts/project_figures.py
# or one page, with no merge into the committed tables when --out is changed:
python3 scripts/wiki_kit_crawl.py --pages "Team Flanders–Baloise" \
  --out tmp/test.csv --palettes-out tmp/test-palettes.csv --log-out tmp/test-log.csv
```

The run reads the `.cache/wiki-kits/http/` cache when present. It writes the gitignored
private store and manifest, then `data/derived/wiki-kit-images.csv`,
`data/derived/wiki-kit-palettes.csv`, `data/derived/wiki-kit-crawl-log.csv` and their
`.meta.json` files. The dataset ids are `DT-113` (image measurements), `DT-114` (palettes)
and `DT-115` (crawl decisions). `scripts/wiki_kit_records.py` verifies the meta hashes,
row counts, manifest SHA-1 matches and privacy rules before refreshing the register rows
`SRC-055`, `SRC-056`, `DS-032`, `DT-113`, `DT-114` and `DT-115`.

## Privacy rule

Nothing in the private store is committed, copied to `data/raw/`, built into `dist/` or
served. The public register, derived tables, metas, docs and built site expose no private
filesystem path, no image filename stem and no image hash. The gitignored store is named
only in `.gitignore` and in the crawler/records path constants; the manifest SHA-256 in
`DS-032` identifies the private manifest without revealing any image hash.
