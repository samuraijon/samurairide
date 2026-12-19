# Kit image archive

> Data: `DT-005` · source: Wikimedia Commons (`SRC-008`) · scripts: `scripts/kit_fast_crawl.py`, `scripts/kit_archive.py`

## Why images are stored

`DT-002` kept one number per jersey: the dominant hex. That is enough to colour a map and useless for everything else. A jersey's identity is often its **second** colour — the band, the shoulder, the sponsor panel — and a kit's visual character is the *distribution*, not the mode.

So the archive keeps the file and measures it repeatedly:

| Layer | Path | Contents |
|---|---|---|
| Pixels | `data/raw/kit-images/<sha1-16>.<ext>` | the file itself |
| File record | `data/derived/kit-images.csv` | sha1, width, height, MIME, bytes, saved mode (`render900`, `thumb<step>`, `original` or `thumb1400`), licence, artist, description, retrieved |
| Colours | `data/derived/kit-palettes.csv` | up to 8 colours per file, ranked: hex, area share, saturation, lightness |

## Method

Median-cut quantisation to 8 colours on a 360 px fit, with area share taken from the quantiser's own colour counts. Saturation and lightness are HSL, computed per palette entry as `(max+min)/2` and the standard HSL formula. Because the *file* is kept, none of this is final: re-running with 16 colours, in LAB space, or on a torso crop is a local operation.

## Licence gate

Accepted: CC0, public domain, CC BY, CC BY-SA and `No restrictions` (no known copyright restrictions). Refused before download: fair use, non-free, unknown. Refusal happens at the metadata step, so no non-free bytes are ever written to disk for this archive.

**Separate private analysis path (2026-12-19).** English and Dutch Wikipedia team-season and team-article kit image files, including fair-use files, are saved only in the gitignored private store and measured into `DT-113`/`DT-114`; their candidate decisions are in `DT-115`. They never enter `data/raw/kit-images/`, git or the site. See [`wiki-kit-crawl.md`](wiki-kit-crawl.md).

## Coverage

Commons file-namespace counts at 2026-12-07: "cycling jersey" 4,773, "cycling kit" 603, "maillot jaune jersey" 320; `Category:Cycling team jerseys` 54, `Category:Cycling jerseys` 61, `Category:Cycling clothing` 55. Categories are taken first, then search, deduplicated by title.

## Pilot, 2026-12-07

10 candidates → 6 kept, 0 refused on licence, 4 skipped without a recorded reason (document-format or missing render URL). This was the pilot. The full crawler now writes a decision row for every candidate, so a skip can no longer go unrecorded.

## Team logos

Most pro team marks on Wikipedia are fair-use files and will be refused. Free geometric marks on Commons pass. Where no free mark exists, the team is described in words and no image is stored.

## Status at 2026-12-19: 600 images, automated

Measured state: **600 images, 4,793 palette rows, 600 crawl decisions**. The manifest carries each file's `sha1`, size, licence and source title; the raw files stay gitignored.

The crawl is paced and parallel (`scripts/kit_fast_crawl.py`). `.github/workflows/kit-crawl.yml` runs it monthly, on dispatch and when the crawler changes. A run that changes a manifest refreshes the register, meta and plan figures, then commits the CSVs and records directly to `handbook/main`; a run with no real diff creates no commit. Run [48994591641](https://github.com/samuraijon/samurairide/actions/runs/48994591641) completed green and produced commit `7ac50afbf98d8c5534661d039caa2e5aa0c09b21` (21 new images, 168 palette rows, 21 decisions).

The 2026-12-07 host limit is kept as history, because it shaped the method: `upload.wikimedia.org` returned **HTTP 429 to original-file fetches**, while 900 px renders served normally. On 2026-12-19 Wikimedia also restricted direct requests to standard thumbnail steps (20, 40, 60, 120, 250, 330, 500, 960, 1280, 1920, 3840); original and non-standard requests returned **HTTP 429** with `Retry-After: 600`. `scripts/kit_fast_crawl.py` now uses the API thumbnail when it is on `thumb.wikimedia.org`, otherwise constructs the nearest permitted standard step and records `thumb<step>` in `saved`; the original `render900` label is kept for API renders (rounded to 960 px). It does not request blocked originals. Every skip is logged.

## Audit and repair, 2026-12-19

The owner-requested audit found the private Wikipedia kit corpus complete (only the recorded 404 and commented-out value; no missed active parameters) and found these gaps in the public Commons archive:

- **156 of 303 raw files were absent** (75 SVG, 75 JPEG, 6 PNG; 20,205,382 bytes of missing renders).
- **167 distinct candidates were skipped**: 100 metadata-batch misses (52 SVG, 47 JPEG, 1 PNG) and 67 failed downloads (44 JPEG, 23 PNG). The 497 log rows covered only 480 distinct titles, because 17 duplicate skip rows were appended.
- **10 free candidates were wrongly refused**: their Commons short licence is `No restrictions`, with usage terms `No known copyright restrictions`, which the old licence gate did not recognise.
- **The collector stalled at 480 titles**: it sliced the first `limit * 4` titles before filtering known candidates, so later runs could never reach unseen candidates.
- **Direct originals were blocked**: small images whose original width was below the requested render size returned unscaled `upload.wikimedia.org` URLs, which now return HTTP 429.

Repair and continuation:

- `python3 scripts/kit_fast_crawl.py --repair-missing --limit 0` restored all 156 missing raw files: 146 byte-identical restores and 10 re-rendered under permitted standard sizes (7 small originals replaced by standard thumbnails and 3 API renders whose bytes had changed), with manifest, palette and log paths updated. The 7 small originals became `thumb120`/`thumb250`/`thumb330`/`thumb500`/`thumb960` renders and 3 changed API renders stayed at 960 px. `scripts/kit_manifest_records.py` and `scripts/project_figures.py` then refreshed the meta, register, branch page, docs and PLAN figures.
- Retrying the 167 skipped candidates recovered all 167 as free images; accepting the two `No restrictions` licence phrases recovered all 10 former refusals; the fixed collector selected 120 unseen candidates from a 1,689-title collected pool and kept all 120. The log is deduplicated to one row per candidate (600 kept, 0 skipped, 0 refused). The remaining 1,089 collected but unseen candidates stay available for later scheduled runs; broader Commons search still holds more.
- Verification: 600 manifest rows, 600 distinct local paths, 600 raw files (0 missing, 0 orphan), 4,793 palette rows (max 8 per image, 0 image without a palette, 0 orphan palettes), all 600 path SHA-1 stems match the files, all dimensions match, and all 600 kept log paths match the manifest. The archive is 600 images and 4,793 palette rows, 600 decisions all kept.
