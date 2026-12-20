# Kit image archive

> Data: `DT-005` · source: Wikimedia Commons (`SRC-008`) · scripts: `scripts/kit_fast_crawl.py` (active); `scripts/kit_archive.py` is the legacy pilot

## Why images are stored

`DT-002` kept one number per jersey: the dominant hex. That is enough to colour a map and useless for everything else. A jersey's identity is often its **second** colour — the band, the shoulder, the sponsor panel — and a kit's visual character is the *distribution*, not the mode.

So the archive keeps the file and measures it repeatedly:

| Layer | Path | Contents |
|---|---|---|
| Pixels | `data/raw/kit-images/<sha1-16>.<ext>` | the file itself |
| File record | `data/derived/kit-images.csv` | sha1, width, height, MIME, bytes, saved mode (`render900` for API 900/960 px renders or `thumb<step>` for standard steps; 9 earlier rows predate the standard-render rule and keep their legacy mode labels), licence, artist, description, retrieved |
| Colours | `data/derived/kit-palettes.csv` | up to 8 colours per file, ranked: hex, area share, saturation, lightness |

## Method

Median-cut quantisation to 8 colours on a 360 px fit, with area share taken from the quantiser's own colour counts. Saturation and lightness are HSL, computed per palette entry as `(max+min)/2` and the standard HSL formula. Because the *file* is kept, none of this is final: re-running with 16 colours, in LAB space, or on a torso crop is a local operation.

## Licence gate

Accepted: CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free Art Licence and `No restrictions` (no known copyright restrictions). Refused before download: fair use, non-free, unknown. Refusal happens at the metadata step, so no non-free bytes are ever written to disk for this archive.

**Separate private analysis path (2026-12-19).** English and Dutch Wikipedia team-season and team-article kit image files, including fair-use files, are saved only in the gitignored private store and measured into `DT-113`/`DT-114`; their candidate decisions are in `DT-115`. They never enter `data/raw/kit-images/`, git or the site. See [`wiki-kit-crawl.md`](wiki-kit-crawl.md).

## Coverage

On 2026-12-19 the collector took the three categories first (`Cycling jerseys` 69 files, `Cycling team jerseys` 54, `Cycling clothing` 55), then paged eight file-namespace searches to the end of their continuation chains (with `filetype:bitmap|drawing`): cycling jersey 4,902 hits, jersey cycling 4,902, cycling jersey team 1,417, cycling kit 1,194, bike jersey 992, cycling shirt 379, maillot cycling team 111, vintage cycling jersey 5. After deduplication the full collected pool is **6,966** unique candidates, against 1,689 from the earlier 600-hit-per-query ceiling (+5,277). Search hit totals change as Commons changes; current archive counts come from the manifests.

## Pilot, 2026-12-07

10 candidates → 6 kept, 0 refused on licence, 4 skipped without a recorded reason (document-format or missing render URL). This was the pilot. The full crawler now writes a decision row for every candidate, so a skip can no longer go unrecorded.

## Team logos

Most pro team marks on Wikipedia are fair-use files and will be refused. Free geometric marks on Commons pass. Where no free mark exists, the team is described in words and no image is stored.

## Status at 2026-12-20: 6971 images, automated

Measured state: **6971 images, 55,706 palette rows, 6971 crawl decisions**. The manifest carries each file's `sha1`, size, licence and source title; the raw files stay gitignored.

The crawl is paced and parallel (`scripts/kit_fast_crawl.py`). It pages each Commons search to the end of its continuation chain and refreshes records, branch counts and PLAN figures itself after a manifest change. `.github/workflows/kit-crawl.yml` runs it monthly, on dispatch and when the crawler changes. A run that changes a manifest refreshes the register, meta and plan figures, then commits the CSVs and records directly to `handbook/main`; a run with no real diff creates no commit. An earlier workflow run [48994591641](https://github.com/samuraijon/samurairide/actions/runs/48994591641) completed green and produced commit `7ac50afbf98d8c5534661d039caa2e5aa0c09b21` (21 new images, 168 palette rows, 21 decisions); later full-pool runs refresh the same records.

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
- Retrying the 167 skipped candidates recovered all 167 as free images; accepting the two `No restrictions` licence phrases recovered all 10 former refusals; the fixed collector selected 120 unseen candidates from a 1,689-title collected pool and kept all 120. The log was deduplicated to one row per candidate (then 600 kept, 0 skipped, 0 refused). That pass left 1,089 collected but unseen candidates from the 1,689-title pool; the full-continuation pass below consumed them.
- Verification after that repair pass (then 600 images): 600 manifest rows, 600 distinct local paths, 600 raw files (0 missing, 0 orphan), 4,793 palette rows (max 8 per image, 0 image without a palette, 0 orphan palettes), all 600 path SHA-1 stems match the files, all dimensions match, and all 600 kept log paths match the manifest.

## Full continuation and pool consumption, 2026-12-19/20

- **No search ceiling.** `scripts/kit_fast_crawl.py --collect-only` paged every category and each of the eight search queries through the Commons API `continue` token (500 hits per search page, 3-second-plus pacing, retries for `cirrussearch-too-busy-error` and HTTP 429). `cycling jersey` returned its 4,902 hits over 10 pages (4,302 hits beyond the old 600-hit offset cap); `cycling kit` returned 1,194 over 3 pages (594 beyond the cap); `cycling jersey team` returned 1,417 over 3 pages; `bike jersey` returned 992 over 2 pages. The full deduplicated pool is **6,966** unique candidates: **5,277 more** than the previous 1,689-title pool, and 6,366 previously unseen titles (the old 1,089 unseen plus those 5,277). The local pool was cached to `.cache/kit-candidate-pool.json` (untracked).
- **Full gate, download and measure.** The gate accepted CC0, public domain, CC BY, CC BY-SA, GFDL, OGL, Free Art Licence and `No restrictions`; it refused fair use, non-free and unknown licences before download, and no non-free file entered the archive. The 32 candidates with GFDL, OGL or Free Art Licence metadata (all free) were accepted and kept. Every one of the 6,366 unseen candidates was gated, downloaded at a permitted standard thumbnail or API render, measured and logged. The 31 downloads that failed under the thumbnail host's 429 limit were retried with `--retry-skipped` and all 31 were kept. Final log: 6,966 rows, all kept; **0 skipped, 0 refused, 0 unseen** titles in the 6,966-title pool.
- **Self-refreshing records.** When the manifest changed, the collect path itself ran `scripts/kit_manifest_records.py` and then `scripts/project_figures.py`: meta, `DT-005`/`DT-098` register hashes, `kit-colours.md`, `jersey-colour-sources.md`, `src/lib/branches.ts`, `STATUS.md`, PLAN GR-002/GR-012, the §27 figures and the branch table all updated without a separate manual script. `qms-check` R27 now verifies the branch-page kit counts plus the archive, colour, source, STATUS and PLAN counts, and PLAN GR-012's decision breakdown. The repair path prints `repair: N rows re-rendered at permitted standard sizes` and lists each changed row, rather than claiming only small originals changed.
- **Final raw-store audit.** 6,966 manifest rows and 6,966 distinct local paths; 6,966 raw files (0 missing, 0 orphan; 1,311,384,374 bytes); 55,666 palette rows (6,926 images with 8 rows, plus 33 with 7, 3 with 6, 1 with 5, 1 with 2 and 2 with 1; 0 images without a palette, 0 orphan palettes, ranks contiguous, valid hex); all path SHA-1 stems match the raw bytes; all dimensions match; all 6,966 kept log paths and SHA-1 fields match the manifest; 0 duplicate images and 0 duplicate log rows. MIME counts: 5,436 JPEG, 1,268 PNG, 243 SVG, 12 GIF, 7 TIFF. Saved modes include `render900` (5,099), permitted `thumb<step>` steps (1,858 in total) and 9 earlier legacy rows (8 original-file fetches and 1 earlier non-standard render) kept from before the standard-render rule; no new download uses a blocked original.
- **Workflow overlap.** Scheduled workflow run `50551069866` committed 120 new images to `handbook/main` during the pass (archive 600 → 720). All 120 titles are in the 6,966-title pool and in this final archive; the full-pool pass supersedes the intermediate 720 count.
- **Recorded discovery numbers.** Full pool 6,966 = categories + continuation search results; old 1,689-title pool + 5,277 new unique candidates; unseen selected this pass 6,366 = old 1,089 unseen + 5,277 new. Final archive: **6,966 images, 55,666 palette rows, 6,966 kept decisions, 6,966 raw files, 0 skipped, 0 refused**.
