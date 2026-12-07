# REG-15 — Tools, data versions and measuring resources

| Document | REG-15 |
|---|---|
| Version | 1.3 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-06-07 |
| Clause | ISO 9001 7.1.5 |

There are no instruments to calibrate. What must be reproducible is the **toolchain and the data
snapshot**, because a page's numbers are only as good as the version that produced them.

## Current toolchain (verify with the commands shown)

| Tool | Version | Why it matters | How to check |
|---|---|---|---|
| Bun | 1.4.5 | Runs the build and the gates | `bun --version` |
| Astro | 5.13.x | Rendering, schema validation | `bunx astro --version` |
| Leaflet | 1.9.4 | Map rendering | `package.json` (pinned) |
| MapLibre GL | 5.24.1 | Base map tiles | pinned |
| sharp | 0.34.x | Image variants | `package.json` |
| resvg | 2.6.x | OG image rendering | `package.json` |
| Node (via Bun) | 22.x | Script runtime | `bun -e "console.log(process.version)"` |

## Data snapshots

| Data | Snapshot | Recorded | Regenerate |
|---|---|---|---|
| NASA POWER climate | 2015-01-01 → 2024-12-31, per destination | 2026-12-07 | `bun scripts/fetch-riding-weather.mjs` |
| OSM geometry | none yet — P2 | — | BRouter run date must be recorded per route when P2 lands |
| Official route figures | read 2026-12-07 | REG-01 / REG-12 | Manual re-read, per publisher |
| Fonts | DINish woff2, licence to confirm | 2026-12-06 | `public/fonts/` |

## Rules

1. A derived figure records the tool and snapshot that produced it (e.g. “modelled from OSM
   extract 2026-12-08 and SRTM”).
2. Upgrading a tool that changes output (BRouter, elevation source, image pipeline) is a major
   change (PR-07): rebuild, compare, record the difference.
3. Pinned dependencies stay pinned. A floating version is an unrecorded change.
4. P2 has landed for seven climbs. `scripts/build-climb-geometry.mjs` writes each payload with
   `model: {tool, base, elevation, built}`, and the gate refuses a payload without it. The
   payload also carries the modelled distance, which the gate compares with the published
   `lengthKm`; more than 5% out and the climb is not plotted (see REG-12 for the two rejects).

## Geometry (P2) — climbs and routes, one pipeline

| Fact | Value |
|---|---|
| Climb extracts | `.research/climb-geometry/*.final.json` (fetched 2026-12-07) |
| Route extracts | `.research/route-geometry/*.geojson`, fetched 2026-12-07 from the waypoints recorded in `scripts/build-geometry.mjs`; those waypoints were rebuilt from each route page's own described villages and landmarks, geocoded via Nominatim into `.research/geocode.json` |
| Routing | BRouter 1.7.11-beta (`creator` in each response), `trekking` profile |
| Base data | OpenStreetMap |
| Elevation | SRTM 30 m, as returned by BRouter |
| Build | `bun scripts/build-geometry.mjs`, 2026-12-07 — one script for both kinds |
| Climb output | `src/data/climb-geometry/<slug>.json`, 1.4–3.2 KB each, 100-point profile, ≤120-point line |
| Route output | `src/data/route-geometry/<slug>.json` (≤3.3 KB) plus `_rejections.json`, which carries the modelled and published distance for every route not plotted |
| Plotted | 7 climbs (alishan 6.0% and sa-calobra 5.3% rejected) and 11 of 13 routes, all within 5%; taroko (36.1%) and tamborine (139.0%) withheld on a different corridor (REG-12) |
