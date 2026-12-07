# Kit image archive

> Data: `DT-004` (pending) · source: Wikimedia Commons (`SRC-010`, pending) · script: `scripts/kit_archive.py`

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

Accepted: CC0, public domain, CC BY, CC BY-SA. Refused before download: fair use, non-free, unknown. Refusal happens at the metadata step, so no non-free bytes are ever written to disk.

## Coverage

Commons file-namespace counts at 2026-12-07: "cycling jersey" 4,773, "cycling kit" 603, "maillot jaune jersey" 320; `Category:Cycling team jerseys` 54, `Category:Cycling jerseys` 61, `Category:Cycling clothing` 55. Categories are taken first, then search, deduplicated by title.

## Trial run

10 candidates → 6 kept, 0 refused on licence, 4 skipped without a recorded reason (document-format or missing render URL). The skip reason must be logged before the full crawl; until it is, coverage is understated and unknown.

## Team logos

Most pro team marks on Wikipedia are fair-use files and will be refused. Free geometric marks on Commons pass. Where no free mark exists, the team is described in words and no image is stored.
