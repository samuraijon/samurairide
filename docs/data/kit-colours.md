# Kit colours — measured from Wikimedia Commons jersey graphics

> Prepared 2026-12-07. Script: `scripts/kit_colours.py`. Output: `data/derived/kit-colours.csv` (DT-002).

## The licence question, answered by the data rather than by argument

The concern with mining team kit colours was that jersey images are non-free reproductions of branded kit. Measured on Commons, that turns out not to be the case for this family of files: **103 jersey graphics, and every one carries a free licence.**

| Licence | Files |
|---|---|
| CC BY-SA 4.0 | 48 |
| CC BY-SA 3.0 | 25 |
| CC0 | 26 |
| Public domain | 2 |
| CC BY 4.0 | 1 |
| CC BY-SA 2.5 | 1 |
| **Non-free / fair use** | **0** |

These are flat-colour vector templates — a shape, a collar, two or three fills, sometimes a number. They are not photographs of garments and they are not reproductions of a sponsor's artwork. Attribution is required for the CC BY-SA majority, and it is recorded per row from Commons `extmetadata`.

## What is published, and what is not

Published: the hex values, each colour's share of the drawn area, the file's licence, its upload date and its Commons page.

Not published: the image. A hex value and a proportion are measurements of a graphic, not a copy of it — so even in the hypothetical case of a non-free source, the measurement would remain publishable while the artwork would not. Here the distinction is belt and braces rather than a necessity.

## Method

1. Search Commons for jersey drawings (`jersey cycling`, `maillot cyclisme`, `cycling jersey champion`, `Cycling kit jersey`), file namespace only.
2. Fetch a 220 px raster thumbnail plus `extmetadata` (licence, author, date) via the API.
3. Flatten to RGBA, drop fully transparent pixels and near-white paper (all channels > 244).
4. Quantise each channel to 16 levels — enough to merge anti-aliasing, fine enough to keep two-colour designs distinct.
5. Rank by pixel share; keep the top three.

Fetched images are cached in `data/raw/kit/` (gitignored) and are not committed.

## What the dataset can and cannot say

**Can:** the colour composition of national champion jerseys, continental and world championship jerseys, and the handful of trade-team templates that exist as free graphics. Changes in a championship jersey's palette over editions are visible directly in the data (African championship 2019 green, 2024 black/yellow; European champion 2003 blue).

**Cannot:** a full trade-team colour timeline. The `Cycling kit jersey` search family returned **six** files (Astana, Movistar, RadioShack-Nissan, Sky, a pattern, a former-champion rainbow), against roughly twenty WorldTour teams per season. The later category crawl (`DT-005`) holds 6966 images, but it is a mixed archive of flat graphics, scans and event photographs, not a dated trade-team timeline. The coverage is a property of the source, not of the method, and any chart built from it must say so.

**Also cannot:** anything about the real garment. A flat template records the design's colours, not fabric, placement, luminance under daylight, or what a sponsor actually printed.

## Rate limiting, recorded because it shaped the run

Commons answered HTTP 429 on a 200-file metadata pass. The script now backs off (2 s, 5 s, 12.5 s) and paces requests at 0.4 s. A complete run is 100–120 files per five minutes, so a full sweep is a paced job, not a single call.

## Next

1. ~~Extend to en.wikipedia team-season jerseys, recording non-free status per file and publishing measurements only.~~ Done 2026-12-19: 256 page-image rows / 251 distinct files are saved privately and measured into `DT-113`/`DT-114` (95 team-season + 161 English team-article; 229 fair-use analysis-only, 27 free), with `image_kind` classification and `DT-115` candidate decisions; see [`wiki-kit-crawl.md`](wiki-kit-crawl.md).
2. Join colours to a team-season table so the timeline has a unit of observation.
3. Chart: dominant colour by edition for championship jerseys (ready now), then trade-team palettes once coverage allows.
