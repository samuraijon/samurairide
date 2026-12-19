# Kit image archive

> Data: `DT-005` · source: Wikimedia Commons (`SRC-008`) · scripts: `scripts/kit_fast_crawl.py`, `scripts/kit_archive.py`

## Why images are stored

`DT-002` kept one number per jersey: the dominant hex. That is enough to colour a map and useless for everything else. A jersey's identity is often its **second** colour — the band, the shoulder, the sponsor panel — and a kit's visual character is the *distribution*, not the mode.

So the archive keeps the file and measures it repeatedly:

| Layer | Path | Contents |
|---|---|---|
| Pixels | `data/raw/kit-images/<sha1-16>.<ext>` | the file itself |
| File record | `data/derived/kit-images.csv` | sha1, width, height, MIME, bytes, original vs 1400 px render, licence, artist, description, retrieved |
| Colours | `data/derived/kit-palettes.csv` | up to 8 colours per file, ranked: hex, area share, saturation, lightness |

## Method

Median-cut quantisation to 8 colours on a 360 px fit, with area share taken from the quantiser's own colour counts. Saturation and lightness are HSL, computed per palette entry as `(max+min)/2` and the standard HSL formula. Because the *file* is kept, none of this is final: re-running with 16 colours, in LAB space, or on a torso crop is a local operation.

## Licence gate

Accepted: CC0, public domain, CC BY, CC BY-SA. Refused before download: fair use, non-free, unknown. Refusal happens at the metadata step, so no non-free bytes are ever written to disk for this archive.

**Separate private analysis path (2026-12-19).** English and Dutch Wikipedia team-season and team-article kit image files, including fair-use files, are saved only in the gitignored private store and measured into `DT-113`/`DT-114`; their candidate decisions are in `DT-115`. They never enter `data/raw/kit-images/`, git or the site. See [`wiki-kit-crawl.md`](wiki-kit-crawl.md).

## Coverage

Commons file-namespace counts at 2026-12-07: "cycling jersey" 4,773, "cycling kit" 603, "maillot jaune jersey" 320; `Category:Cycling team jerseys` 54, `Category:Cycling jerseys` 61, `Category:Cycling clothing` 55. Categories are taken first, then search, deduplicated by title.

## Pilot, 2026-12-07

10 candidates → 6 kept, 0 refused on licence, 4 skipped without a recorded reason (document-format or missing render URL). This was the pilot. The full crawler now writes a decision row for every candidate, so a skip can no longer go unrecorded.

## Team logos

Most pro team marks on Wikipedia are fair-use files and will be refused. Free geometric marks on Commons pass. Where no free mark exists, the team is described in words and no image is stored.

## Status at 2026-12-12: 303 images, automated

Measured state: **303 images, 2,417 palette rows, 497 crawl decisions**. The manifest carries each file's `sha1`, size, licence and source title; the raw files stay gitignored.

The crawl is paced and parallel (`scripts/kit_fast_crawl.py`). `.github/workflows/kit-crawl.yml` runs it monthly, on dispatch and when the crawler changes. A run that changes a manifest refreshes the register, meta and plan figures, then commits the CSVs and records directly to `handbook/main`; a run with no real diff creates no commit. Run [48994591641](https://github.com/samuraijon/samurairide/actions/runs/48994591641) completed green and produced commit `7ac50afbf98d8c5534661d039caa2e5aa0c09b21`.

The 2026-12-07 host limit is kept as history, because it shaped the method: `upload.wikimedia.org` returned **HTTP 429 to original-file fetches**, while 900 px renders served normally. The crawler now attempts the original once, falls back to a render, records that choice in `saved`, and logs every skip. The archive is no longer 6 images.
