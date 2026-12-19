# Wikipedia team-season kit images — private copy and measurement, 2026-12-19

> Status: **run complete; registered as `SRC-055`, `DS-032`, `DT-113` and `DT-114`.**
> `scripts/wiki_kit_crawl.py --seasons` found 296 English Wikipedia team-season articles that set
> `kitimage`; 94 had a non-empty file. All 94 images are saved in the private, gitignored store
> `data/private/wiki-kits/`, measured, and never published. Only the measurements are committed.

The owner instruction for this pass: download the fan-drawn or fair-use Wikipedia jersey images,
save them locally, do analysis with them, and do not publish the image files. This page records
what was saved, what was measured, and what stays private.

## What is held

| Layer | Path | Committed? | Contents |
|---|---|---|---|
| Private images | `data/private/wiki-kits/images/<sha1-16>.<ext>` | **No** — `data/private/` is in `.gitignore` | 94 files, 2,666,691 bytes; 63 JPEG, 31 PNG; 113–361 px |
| Private manifest | `data/private/wiki-kits/manifest.csv` | **No** | 94 rows: file, article, season, licence, `stored`, source page, image URL, local path, sha1, bytes, width, height, MIME, retrieval date |
| Measurements | `data/derived/wiki-kit-images.csv` (`DT-113`) | Yes | 120 rows: 94 jersey-photo rows (2007, 2013–2022) + 26 Dutch kit-parameter rows |
| Palettes | `data/derived/wiki-kit-palettes.csv` (`DT-114`) | Yes | 752 rows: 94 images × 8 ranked colours, with hex, area share, HSL saturation and lightness |
| HTTP cache | `.cache/wiki-kits/http/` | **No** | Page wikitext, file wikitext, search response and image responses for replay |

No image is in git, `data/raw/`, the build output or the site. `data/derived/wiki-kit-images.csv`
carries the citation, licence, sha1 and measurements only; it does not contain a local image path.
The private manifest is the map from a citation to its local file.

## Discovery and method

1. Query the English Wikipedia search API for `insource:"kitimage"` in article namespace
   (`action=query&list=search&srsearch=insource:"kitimage"&srnamespace=0&srlimit=500`) — 296 titles,
   all team-season articles such as `2021 Deceuninck–Quick-Step season`.
2. Fetch each article's wikitext with `action=raw` and read its `kitimage` parameter. 94 articles
   had a file name; **202 had `kitimage` present but blank**, so no image exists on those pages.
3. Fetch the file page wikitext for the licence and author, following a file redirect when present
   and falling back to Commons when the file is hosted there. Download the image through
   `Special:FilePath` at width 260, hash it with SHA-1, and save the bytes to
   `data/private/wiki-kits/images/`.
4. Measure the private copy: fit to 200 px, drop the modal border colour for opaque images (alpha
   masks transparent images), quantise each channel to 16 levels (white is kept as a kit colour),
   rank up to 8 colours by area share, and compute HSL saturation and lightness. The top two
   colours are copied into the `DT-113` summary row; all eight are in `DT-114`.
5. Write the measurements only. The private files are never copied to `dist/` or committed.

Wikimedia's `api.php` is rate-limited from this host; the crawl uses the search API for discovery
once, then page endpoints (`action=raw`, category HTML, `Special:FilePath`) with a 0.35 s pause and
429/503 backoff. Every response is cached under `.cache/wiki-kits/http/`, so a replay from the
cache took 2.7 s. The separate free-only Commons archive (`scripts/kit_archive.py`,
`scripts/kit_fast_crawl.py`, `DT-005`) is unchanged.

## Result of the 2026-12-19 run

- **296** team-season articles found; **94** had an image (one image per article, 94 unique files
  and sha1 values); **202** had a blank `kitimage` field.
- **94** images saved privately: **92 fair-use analysis-only**, **2 free** (one CC BY, one public
  domain, both generic 600 px colour swatches on Commons used as `kitimage`).
- **48** distinct teams; seasons **2007** (1 image) and **2013–2022** (93 images; 2020: 19,
  2021: 20, 2022: 19). No images came from 2008–2012 or 2023–2025 in this corpus.
- **92 men's** articles and **2 women's**; levels: 74 world, 14 pro, 6 unknown.
- Authors are stated on the file page for 43 of 94 images; the other 51 have no author field.
- Dominant-colour family: **mixed 71**, black 9, blue 4, red 4, navy 2, white 1, pink 1, green 1,
  yellow 1. Top-colour area share averages **0.264** (rank 2: 0.112); **41** images have a top
  share below 0.20.
- `DT-113` joins the 94 new rows to the 26 existing Dutch kit-parameter rows; `stored` is blank on
  those 26 because no image is stored for a kit-parameter row.

The 2021 Deceuninck–Quick-Step row is present: `File:2021 Deceuninck–Quick-Step jersey.jpg`,
250 × 250 JPEG, 25,045 bytes, fair-use analysis-only; `#004090` at 0.299 and `#002030` at 0.250.

## What the measurements can and cannot say

- **Can:** compare measured palettes for 94 team-season pages, count colour families, and check
  secondary-colour shares from the eight-colour table. All 752 palette rows are derived from the
  saved private copies, so a second pass (different crop, quantiser or mask) can run offline.
- **Cannot:** call this a full team-season timeline. 202 of 296 pages carry no image, only two
  women's teams had one, and eight seasons had no image at all. A season page image is evidence
  for that page, not a complete wardrobe or a verified first-use date.
- **Cannot:** treat every `kitimage` as a clean flat drawing. Some files are team or race
  photographs (for example `ROA-WTT … 2022.jpg` and `2021 AG2R Citroën Team season.jpg`) and two
  are 600 px colour swatches. Border removal only drops the modal edge colour, not a photographic
  background, so low top shares reflect image composition as well as kit design.
- **Cannot:** verify that every file is fan-drawn. The licence and author are what the Wikipedia
  file page states; 92 files are marked fair-use/non-free and held for private analysis only.

## Licence separation and owner choice

`DT-113` and the private manifest both carry a `stored` column:

| `stored` | Meaning | Count |
|---|---|---|
| `fair-use-analysis-only` | Fair-use/non-free file page; private copy for analysis only, never published | 92 |
| `free` | CC BY or public domain file page; still held only in the private store for this pass | 2 |
| `private-analysis-only` | Licence could not be read from the file page or Commons | 0 |
| blank | Kit-parameter row with no stored image (the 26 Dutch rows) | 26 |

The owner can therefore exclude fair-use rows from any later chart or table by filtering
`stored = fair-use-analysis-only`, or use the 92 fair-use plus 2 free measurements for analysis.
Removing `data/private/` removes the images and leaves the measurements and citations.

## Reproduce

```bash
python3 scripts/wiki_kit_crawl.py --seasons --max-articles 500
# or one page, with no merge into the committed tables when --out is changed:
python3 scripts/wiki_kit_crawl.py --pages "2021 Deceuninck–Quick-Step season" \
  --out tmp/test.csv --palettes-out tmp/test-palettes.csv
```

The run reads the `.cache/wiki-kits/http/` cache when present. It writes `data/private/wiki-kits/`
(gitignored) and `data/derived/wiki-kit-images.csv`, `data/derived/wiki-kit-palettes.csv` and their
`.meta.json` files. The dataset ids are `DT-113` (image measurements) and `DT-114` (palettes).
After a crawl, refresh the register counts and hashes:

```bash
python3 scripts/wiki_kit_records.py
```
