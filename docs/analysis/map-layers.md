# Map layers — density, overview, regions

> `/map/` no longer plots 8,092 centroids. It draws the deposit's routes: a density
> raster at world zoom, simplified lines from continental zoom, and the full DT-017
> line plus its facts from city zoom. Built by `scripts/map_layers.py` from
> `DT-016` (census) and `DT-017` (tolerance-tested lines). The registered tables are
> unchanged; the files below are page payloads plus one density grid.

## What is produced

| File | Contents | Size |
|---|---|---|
| `public/data/map/density.png` | 2048 × 2048 Web Mercator heat raster, red ramp, soft 9 px dot per trace point so it survives the world view | 120,530 B |
| `public/data/map/overview.json` | 5-point line per route, 2-decimal coordinates, keyed by slug | 876,267 B (230,984 B gzip) |
| `public/data/map/lookup.json` | slug → 5° region chunk, for `#r-<slug>` deep links | 383,903 B (59,523 B gzip) |
| `public/data/map/routes/*.json` | 223 chunks: metadata (`k`, `m`, `y`) and the full compact line | 13.6 MB total, fetched on demand |
| `data/derived/route-density.csv` | 0.05° grid: `cell_lat, cell_lon, routes, km` | 63,064 cells |

Coverage: **8,090 of 8,092** census routes have a drawable line. Two have no trace in
the deposit and appear only in the census and the appendix table.

## Zoom behaviour

| Zoom | Layer |
|---|---|
| 2–5 | Density raster on CyclOSM relief; no route geometry |
| 6–9 | Overview lines in one ink, capped at 450 for the viewport, one canvas redrawn on move |
| 10+ | Density removed; regional chunks fetched for the viewport, full compact lines with popups |

The density overlay is removed above z6 deliberately: a 0.05° cell is smaller than a
pixel there, so the raster would be a blur. It returns when zooming back out.

## How the density is counted

Each route contributes **once per 0.05° cell it touches** (about 5 km at the
equator), so `routes` is a count of distinct courses, not kilometres, riders or
editions. `km` in the CSV is the route's distance divided evenly across the cells it
touches. The PNG normalises colour against the 98th percentile rather than the
maximum, because one dense Belgian town would otherwise flatten the whole map; the
ramp is amber for a single route and coral for a dense corridor.

The overview line is five vertices taken at even index steps along the stored line,
rounded to two decimals. It is a locator, not a measurement: every tolerance claim
belongs to DT-017 and is repeated only where the full line is drawn (z10+) and on the
edition pages.

## Known limits

- **Slugs collide.** 8,090 routes produce 7,968 distinct slugs; 122 duplicate names
  get a `-2` suffix for drawing, and `#r-<slug>` resolves to the first match. The
  edition page links still work but a collided route's deep link may land on its
  namesake.
- **The density is not ridership.** A grand tour crossing a cell adds one route, and
  a one-day loop inside it adds one too.
- **Tiles are third-party.** CyclOSM (CC BY-SA) and OpenStreetMap are fetched at
  view time and not stored; an unavailable tile service leaves the lines on a blank
  ground.
- **Deep links force zoom 11.** `fitBounds` on a 190 km route lands at z9, where the
  full line is not yet drawn, so the deep link centres the route's midpoint at z11
  and highlights it in blue.

## Reproduce

```bash
python3 scripts/map_layers.py
```

Deterministic: sorted keys, no timestamps, no network. The script reads the existing
payload `data/derived/route-polylines.json`; it does not re-parse the 7.67 GB GPX zip.

## Checked

Rendered on the dev server at z3 (density over France/Alps), z9 (overview lines) and
z11 via `#r-2017-4-jours-de-dunkerque` (full line, blue highlight, popup with 192.2 km
and 706 m). Screenshots in `verification/map-density4.png` and
`verification/map-route6.png`.
