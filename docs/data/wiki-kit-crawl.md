# Wikipedia kit and team-page corpus — private copy and measurement, 2026-12-20

> Status: **full multilingual run complete; registered as `SRC-055`, `SRC-056`, `SRC-057`,
> `DS-032`, `DT-113`, `DT-114`, `DT-115` and `DT-116`.**
> `scripts/wiki_kit_crawl.py --seasons --teams --fresh` crawled **5,517 articles** across
> **12 Wikipedia language editions** (English, Dutch, French, German, Italian, Spanish,
> Portuguese, Norwegian, Swedish, Russian, Basque and Catalan). It stored **2,841 manifest
> rows representing 1,936 distinct image files** in the gitignored private store and published
> only measurements and public page-level inventory. Every image candidate has an explicit
> decision: 3,203 stored, 4 failed, 0 skipped, 0 unresolved errors.

This pass follows the owner's instructions of 2026-12-19/20: download kit and team/race
photographs, including fair-use or other non-CC files, keep them in the gitignored private
store for analysis, and check other language editions for more pictures, team names, rosters,
winners and races. Image files are never committed, published or served; the public tables
contain no image bytes, no image hashes and no local paths.

## What is held

| Layer | Where | Committed? | Contents |
|---|---|---|---|
| Private images | gitignored private store (`images/<sha1-16>.<ext>`) | **No** | 1,936 distinct files, 103,872,248 bytes; 2,468 JPEG, 353 PNG, 18 GIF; 28–864 px |
| Private manifest | gitignored private store (`manifest.csv`) | **No** | 2,841 rows: file, article, scope, provenance, licence, `stored`, `image_kind`, source page, image URL, local path, sha1, bytes, width, height, MIME, retrieval date |
| Measurements | `data/derived/wiki-kit-images.csv` (`DT-113`) | Yes | 4,006 rows: 220 team-season image rows + 2,983 team-article image rows + 803 kit-parameter rows |
| Palettes | `data/derived/wiki-kit-palettes.csv` (`DT-114`) | Yes | 15,429 rows: 1,941 distinct images × up to 8 ranked colours, with hex, area share, HSL saturation and lightness, and `image_kind` |
| Crawl log | `data/derived/wiki-kit-crawl-log.csv` (`DT-115`) | Yes | 3,207 candidate decisions: 3,203 stored, 4 failed, 0 skipped; public file titles and page URLs only |
| Team-page inventory | `data/derived/wiki-team-pages.csv` (`DT-116`) | Yes | 5,213 pages: local team/page name, `scope`, image/parameter flags, roster/results-section flags and unique link counts, page URL |
| Caches | `.cache/wiki-kits/http/` and `.cache/wiki-kits/pages/` (gitignored) | **No** | Page wikitext, file wikitext, batch API responses and image responses for replay |

Manifest rows outnumber distinct files because one file can be used on several articles (for
example a team and its season page, or a men's and women's team page). `DT-114` deduplicates
palettes by file; `DS-032` records the manifest SHA-256, while image SHA-1 values and local
paths stay in the private manifest. Removing the gitignored private store removes the images
and leaves the measurements, citations and public inventory.

No image is in git, `data/raw/`, the build output or the site. The committed tables contain
no local image path, no image hash and no image bytes.

## Scope and discovery

1. **English team-season pages.** Search `insource:"kitimage"` returns **296** team-season
   articles. This pass stores **220 season image rows** (kit images plus localized/lead
   photos) across **73 teams** and seasons 2007 and 2009–2025.
2. **English team articles.** Search `insource:/kit_image[ ]*=[ ]*[^ \n|}]/` supplies the
   English team-article seed (162 pages), within the English category crawl. English pages
   contribute **497 `DT-113` rows** in total.
3. **Other language editions.** Team categories on 11 more wikis are paged through the
   MediaWiki API: Dutch, French, German, Italian, Spanish, Portuguese, Norwegian, Swedish,
   Russian, Basque and Catalan. Discovery yields 5,221 non-season team-candidate pages;
   **304** pages are filtered out as non-team pages (lists, seasons, categories or unrelated
   clubs), leaving **5,213 team-page inventory rows** across all 12 wikis. Article fetch
   errors: **0**.
4. **Localized fields.** The crawler reads page wikitext from batch API responses. Localized
   kit-image fields (`kitimage`, `kit_image`, `tenue`, `ИзображениеФормы`, `trikot`) are
   tagged `jersey-photo`; generic localized photo fields (`image`, `imagen`, `imagem`,
   `immagine`, `foto`, `bild`, `bilde`, `afbeelding`, `изображение`, `photo`) and MediaWiki
   lead `pageimage` values are tagged `page-photo`. Localized kit-colour parameters
   (`patron_izq`, `patron_c`, `patron_der`, `brazoizq`, `cuerpo`, `brazoder`, `pantalon`,
   `pattern_*`, `braçoesquerdo`, `braçodireito`, `body`, `shorts`, `socks`, `trikot`, etc.)
   produce `kit-params` rows when no stored image supplies the colours.
5. **File resolution and licence.** For every candidate the crawler reads the file page,
   follows a file redirect, and falls back to Commons. It downloads through
   `Special:FilePath` at width 260 (SVG files arrive as PNG renders), hashes the bytes with
   SHA-1, and saves the bytes in the private store. Four candidates failed and are recorded
   in `DT-115`: `Team Flanders-Baloise` (unparseable kit image value `}}`),
   `File:Jersey ctw FLX.jpg` on Team Flexpoint (HTTP 404),
   `File:BMC.png` on CCC Team (HTTP 404) and `File:Colombia-Coldeportes jersey.jpg` on
   Colombia (equipa ciclista) (HTTP 404). No candidate was silently skipped.
6. **Team-page inventory.** For every retained page `DT-116` records the local page title as
   `team`, flags for kit-image, photo and kit-parameter fields, whether a roster/squad section
   and a palmarès/results section are present, and counts of unique linked article titles in
   those sections. Localized headings are matched heuristically (`Effectif`, `Kader`,
   `Plantilla`, `Elenco`, `Plantel`, `Composició de l'equip`, `Renners`, `Ryttere`,
   `Laguppställning`, `Состав`, `Palmarés`, `Palmarès`, `Palmaresa`, `Principals resultats`,
   `Overwinningen`, `Seire`, `Erfolge`, etc.).

## Coverage by wiki

| Wiki | Pages in `DT-116` | Kit-image fields | Photo fields | Kit-parameter pages | Roster sections | Results sections | `DT-113` rows |
|---|---:|---:|---:|---:|---:|---:|---:|
| ca | 572 | 0 | 276 | 0 | 174 | 518 | 276 |
| de | 874 | 49 | 346 | 1 | 699 | 726 | 396 |
| en | 458 | 256 | 237 | 4 | 412 | 423 | 497 |
| es | 531 | 0 | 333 | 357 | 328 | 487 | 690 |
| eu | 122 | 0 | 74 | 0 | 69 | 7 | 74 |
| fr | 956 | 0 | 486 | 0 | 489 | 788 | 486 |
| it | 346 | 0 | 265 | 196 | 185 | 309 | 462 |
| nl | 664 | 1 | 437 | 64 | 406 | 344 | 501 |
| no | 191 | 0 | 99 | 1 | 124 | 82 | 100 |
| pt | 288 | 3 | 200 | 151 | 193 | 227 | 352 |
| ru | 162 | 11 | 104 | 29 | 90 | 99 | 144 |
| sv | 49 | 0 | 28 | 0 | 23 | 2 | 28 |
| **Total** | **5,213** | **320** | **2,885** | **803** | **3,192** | **4,012** | **4,006** |

`DT-116` holds **3,948 distinct local page/team names** across 5,213 rows (the difference is
season pages and repeated team labels). Across pages with matching sections, roster
sections link **49,307** distinct article titles and results sections link **50,808**
distinct titles. These are inventory signals, not verified rosters or winner tables: links
mix riders, teams and races, and a page can list a season roster or a single honours section.

**Scope decision (CR-058, 2026-12-20): structured Wikipedia team-season rosters and
Wikipedia-derived winners or race results are out of release-1 scope.** PLAN §25 does not
list these tables as release-1 deliverables. `DT-116` roster and results section counts stay
discovery signals; no team-season roster table, rider list or winner table is derived from
them in this release. The authoritative structured results and winners remain `corpus.csv`,
the UCI result tables and the tour-winner tables. Reopening requires an owner decision that
defines the fields, provenance, validation against those tables and licence/privacy review.

## Result of the 2026-12-20 run

- **Articles:** 5,517 fetched; 5,213 retained in `DT-116`; 304 filtered as non-team;
  **0 article fetch errors**.
- **Candidates:** 3,207 logged: **3,203 stored**, **4 failed**, **0 skipped**;
  `unresolved_errors = 0` because every failed candidate carries a reason.
- **Private store:** 2,841 manifest rows / 1,936 distinct files, 103,872,248 bytes
  (2,468 JPEG, 353 PNG, 18 GIF; 28–864 px). `DS-032` registers the manifest SHA-256;
  the private manifest's SHA-1, byte and size checks all pass (0 missing, 0 orphan).
- **Provenance (`DT-113`):** `page-photo` 2,886, `jersey-photo` 317, `kit-params` 803.
- **Image kinds (`DT-113` rows / distinct `DT-114` images):** `photograph` 2,722 / 1,563;
  `flat_jersey_drawing` 381 / 289; `colour_swatch` 34 / 26; `other` 66 / 63;
  `kit_params` 803 / 0. Photographs are now the majority (2,722 of 3,203 stored image
  rows); the earlier pass had only kit-image fields and no photograph rows.
- **Stored licence split (image rows):** free 2,662 (CC BY-SA 1,873, public domain 356,
  CC BY 202, CC0 130, GFDL 101); fair use analysis-only 265; licence unread
  (`private-analysis-only`) 276; blank for 803 kit-parameter rows. Manifest rows split
  team-season 220 (126 free, 92 fair-use, 2 unread) and team-article 2,621 (2,186 free,
  173 fair-use, 262 unread). Unread licences arise mostly on local-language file pages with
  no licence template found; those files are still private-analysis-only.
- **Palettes:** 15,429 rows for 1,941 distinct images, up to 8 ranked colours each;
  `DT-114` repeats each image's `image_kind`.
- **Failures:** 4 candidate failures listed above; 0 skipped candidates; 0 unresolved
  errors.

## Image-kind classification rule

Every row in `DT-113`, `DT-114` and the private manifest carries `image_kind`. Evidence is
read from the file title, the file-page description and the file-page categories (English,
Dutch, French, German, Spanish, Italian, Portuguese, Russian and Catalan category prefixes).
Rules apply in this order:

| Value | Evidence rule | Meaning |
|---|---|---|
| `colour_swatch` | Title, description or category contains `swatch`, `colour swatch`, `flag`, `flag icon`, `colour combination`, `colour icon` (or US spellings), or the title starts with `600px`; measured fallback: top colour share ≥ 0.75 and no more than two palette colours reach 0.05 | Flag/colour swatch, not a jersey or photo |
| `photograph` | Title, description or category contains `photo`, `photograph`, `picture`, `team photo`, `group photo`, `in action`, `riding`, `wearing`, `podium`, `training`, `portrait`, `squad`, `line-up`, `in the peloton`, `race photo`, `stage photo`, or `at/during a race`, `stage` or `tour`; or the image comes from a generic photo field or lead page image with no swatch/drawing evidence | Photograph of a jersey, rider, team or race |
| `flat_jersey_drawing` | Title, description or category contains `jersey`, `kit`, `teamkit`, `maillot`, `tenue`, `shirt`, `tricot`, `trikot`, `camiseta`, `maglia`, `drawing`, `illustration` or `graphic` (singular or plural; `maillot` also matches inside a word) | Flat kit/jersey drawing or graphic |
| `other` | No keyword match above and the measured fallback is not a swatch; explicit kit-image provenance that matches no drawing/photo keyword | Ambiguous file, often a low-resolution team logo or kit image with only the team name as description |
| `kit_params` | Kit-parameter row with no stored image; colours come from infobox template hex values | Not an image row; label keeps every row filterable |

Classification is automated from text and fallback measurements; **no image was visually
reviewed**. A small file named after a team can be a logo, a drawing or a photograph. The
fallback rule deliberately labels generic page/photo-field images as `photograph` unless
drawing/swatch evidence exists, so photos are not hidden among flat drawings. Explicit kit
images are classified after measurement; a swatch or photograph in a kit-image field stays
filterable under its actual `image_kind`.

## What the corpus can and cannot say

- **Can:** compare measured palettes across 1,941 distinct images and 2,095 team labels
  from `DT-113`; separate photographs, flat drawings, swatches and ambiguous files;
  compare local-language team names and identify which pages carry roster/squad and
  palmarès/results links across 12 wikis; re-run measurements or classification offline
  from the private store and page cache.
- **Can:** locate pages with squad or results sections: the inventory counts **3,192
  roster sections** and **4,012 results sections**, with 49,307 roster links and 50,808
  results links; use these as discovery signals only — structured roster/winner extraction
  is out of release-1 scope by the scope decision above, not verified data.
- **Cannot:** call this a full team-season timeline or a complete wardrobe. Many pages have
  no image; many are photographs of riders or teams rather than flat jerseys; local names
  include disambiguation suffixes (for example `Agritubel (ciclisme)`); and page images
  are evidence for that page, not a complete history.
- **Cannot:** verify that every file is fan-drawn or that the licence is complete. Licence
  and author are what the Wikipedia file page states; 265 files are fair-use/non-free and
  held for private analysis only, and 276 image rows have no readable licence and are also
  private-analysis-only. The 66 `other` files lack descriptive jersey/photo evidence.
- **Cannot:** treat section link counts as winners or rosters. Results-section links can
  point to races, riders, teams or seasons, and sections differ in whether they list wins
  by season or career totals. Existing race, results and winner tables (`corpus.csv`,
  UCI results, tour winners) remain the authoritative structured sources.
- **Cannot:** claim the private images are in the mirror. They remain only in the
  workspace private store, not in git or the LIM-010 raw-data mirror.
- **Cannot:** claim zero failures at source. Four candidates failed and are recorded in
  `DT-115` with their reasons; the meta reports `unresolved_errors = 0` because each failure
  is a resolved failure row.

## Licence separation and owner choice

`DT-113` and the private manifest both carry a `stored` column. The manifest key is
`(page, provenance, sha1)`, so repeated image hits on the same page collapse there; this is
why the manifest has 2,841 stored rows while `DT-113` has 3,203 stored image rows, and why
the per-status totals differ between the two files:

| `stored` | Meaning | `DT-113` image rows | Manifest rows | Manifest team-season / team-article |
|---|---|---:|---:|---:|
| `fair-use-analysis-only` | Fair-use/non-free file page; private copy for analysis only, never published | 265 | 265 | 92 / 173 |
| `free` | Free licence (CC BY-SA, CC BY, public domain, GFDL or CC0); still held only in the private store | 2,662 | 2,312 | 126 / 2,186 |
| `private-analysis-only` | Licence could not be read from the file page or Commons | 276 | 264 | 2 / 262 |
| blank | Kit-parameter row with no stored image (`kit_params`) | 803 | 0 | 0 / 0 |
| **Total** | | **4,006** | **2,841** | **220 / 2,621** |

The owner can exclude fair-use or unread-licence rows from any later analysis by filtering
`stored`; the free image rows and fair-use analysis copies are otherwise available for
analysis. Removing the gitignored private store removes the images and leaves the
measurements and citations.

## Reproduce

```bash
python3 scripts/wiki_kit_crawl.py --seasons --teams --fresh
python3 scripts/wiki_kit_records.py
python3 scripts/project_figures.py
# or one page, with no merge into the committed tables when --out is changed:
python3 scripts/wiki_kit_crawl.py --pages "Team Flanders–Baloise" \
  --out tmp/test.csv --palettes-out tmp/test-palettes.csv \
  --log-out tmp/test-log.csv --pages-out tmp/test-pages.csv
```

The default crawl uses `--wikis en,nl,fr,de,it,es,pt,no,sv,ru,eu,ca`; `--seasons` adds the
English team-season `kitimage` search and `--teams` adds team-article categories. Page text
and lead images are prefetched through batch API calls and cached under
`.cache/wiki-kits/pages/`; image and file-page responses are cached under
`.cache/wiki-kits/http/`. The run writes the gitignored private store and manifest, then
`data/derived/wiki-kit-images.csv`, `wiki-kit-palettes.csv`, `wiki-kit-crawl-log.csv`,
`wiki-team-pages.csv` and their `.meta.json` files. Dataset ids are `DT-113` (image
measurements), `DT-114` (palettes), `DT-115` (crawl decisions) and `DT-116` (team-page
inventory). `scripts/wiki_kit_records.py` verifies meta hashes, row counts, manifest SHA-1
and privacy rules before refreshing `SRC-055`, `SRC-056`, `SRC-057`, `DS-032`, `DT-113`,
`DT-114`, `DT-115` and `DT-116`.

## Privacy rule

Nothing in the private store is committed, copied to `data/raw/`, built into `dist/` or
served. The public register, derived tables, metas, docs and built site expose no private
filesystem path, no image filename stem and no image hash. The gitignored store is named
only in `.gitignore` and in the crawler/records path constants; the manifest SHA-256 in
`DS-032` identifies the private manifest without revealing any image hash. Images are not
added to the LIM-010 mirror; that mirror covers held raw data only.
