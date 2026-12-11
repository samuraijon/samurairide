# DT-050 — Stack and reach for every catalogued bike

**Chart:** CH-042, `/charts/bike-geometry/`
**Recipe:** `scripts/bikebook_geometry_all.py`
**Table:** `data/derived/bike-geometry-all.csv` (338 rows, sha256 `0b54e06a…`)
**Source:** Bike Book (Bike Index) model catalogue, CC BY-SA 4.0 (`SRC-023`)
**Generated:** 2026-12-11

## What it counts

Bike Book publishes one JSON file per model. The recipe reads all 80,413 files,
keeps `type = "bike"` with propulsion exactly `["foot-pedal"]`, maps the activity
to one of six categories, and takes every named size with both `stack` and `reach`.
Each such size is one size row in a 20 mm bin.

- 62,075 pedal models in a mapped category (133 more have no mapped activity).
- 127,979 size rows carry both stack and reach.
- 117,176 fall inside the grid: reach 340–479 mm, stack 480–719 mm.
- 10,803 fall outside the grid and are counted, not pushed to an edge bin.
- 75,687 size rows carry no stack or reach, so they are absent.
- 13,907 e-bike models are excluded.

## What it shows

| Category | Models | Sizes | Median stack | Median reach |
|---|---:|---:|---:|---:|
| Road | 11,742 | 38,097 | 557 mm | 386 mm |
| Gravel | 6,473 | 24,337 | 583 mm | 388 mm |
| Mountain | 23,065 | 44,109 | 615 mm | 440 mm |
| City | 15,853 | 9,558 | 593 mm | 395 mm |
| BMX | 4,530 | 335 | 563 mm | 410 mm |
| Track | 412 | 740 | 517 mm | 406 mm |

The fullest cell is mountain at 420 mm reach and 600 mm stack: 4,504 sizes from
4,187 models. Road and mountain barely overlap: the mountain median is 58 mm
taller and 54 mm longer. Gravel sits 26 mm above road at almost the same reach,
which is the endurance shape rather than the race shape.

## What it cannot say

- A catalogue is not a market. A full cell is a model line with many sizes, not a
  popular bike.
- Stack and reach are measured by each maker; a 20 mm bin is coarser than the
  difference between two brands.
- The catalogue spans 1996–2027 and many countries. The chart shows no year, so
  a long-run change cannot be read from it.
- Sizes outside the grid and sizes without geometry are missing from the picture,
  so the edges of the map are thinner than the catalogue.
- No weight, price or rider height is used here, so this is shape only.

## Verification

`verification/bike-geometry-all.txt` reports 338 rows, the sha256 above, and
`RESULT: PASS` (binned + outside = all sizes with stack and reach). The hash and
row count match `data/derived/bike-geometry-all.meta.json`.
