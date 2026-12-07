# PR-08 — Control of external providers

| Document | PR-08 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 8.4 |

## 1. What is provided from outside

| Provider type | Examples | What we depend on |
|---|---|---|
| Data authorities | Consell de Mallorca, Taiwan Tourism Administration, TMR Queensland, Catalan Tourist Board | Route identity, distance, ascent, grade |
| Open data services | OpenStreetMap, NASA POWER, Open-Meteo | Geometry, elevation, climate |
| Media | Wikimedia Commons, tourism-board media libraries | Photographs |
| Infrastructure | Cloudflare Pages, GitHub, Bun/npm registry | Delivery, source control, build |
| Libraries | Astro, Leaflet, MapLibre, sharp, resvg | Rendering |
| Fonts | DINish | Typography (licence to be confirmed in REG-17) |

## 2. Selection criteria

1. **Authority** — is this the body that owns the fact?
2. **Licence clarity** — can I publish the figure, host the file, redraw the map?
3. **Stability** — will the URL exist next year?
4. **Archive-ability** — can I keep a copy of what it said?
5. **Cost** — free is preferred, but not at the price of an unusable licence.

## 3. Control

| Control | How |
|---|---|
| Registration | Every source gets an S-ID before use (PR-01) |
| Version awareness | Tool and data versions in REG-16 |
| Monitoring | Link audit every release; 365-day staleness rule |
| Contingency | Cache derived data in the repo; fallback provider named (Open-Meteo → MET Norway) |
| Change of provider | A major change (PR-07); re-source, do not silently swap |

## 4. What we do not do

We do not audit a publisher's accuracy. We record what they published, when, under what
licence, and we tell the reader when a figure is theirs. That is the honest limit of an
external-provision control for a one-person site, and it is stated in PR-01 §5.
