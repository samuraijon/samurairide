# samuraibike

Independent cycling trip briefs: **where to ride, when to go, what you need**. No tours sold, no
paid rankings, and a hard line between researched briefs and first-hand field notes.

Built with Astro 5, plain CSS and a small amount of vanilla JavaScript. Maps are Leaflet +
OpenStreetMap. Terrain backgrounds are generated from SRTM contours and OSM roads. Everything is
static: no database, no accounts, no server.

## Quick start

```bash
bun install
bun run dev        # http://localhost:4321
bun run build      # static output in dist/
bun run check:links
bun run qms:release   # gate + build + links + a11y + status
bun run qms:push      # publish HEAD to origin/main and record it in REG-21
```

Bun only — there is no Node/npm workflow in this repo.

## What is in the site

| Area | Routes |
|---|---|
| Places | `/explore/`, `/destinations/`, `/destinations/<path>/` |
| Rides | `/routes/`, `/routes/<slug>/`, `/climbs/`, `/rides/<vibe>/` |
| Planning | `/find/`, `/when/`, `/when-to-go/`, `/plan/`, `/compare/`, `/events/`, `/start-here/`, `/search/` |
| Knowledge | `/guides/`, `/guides/<slug>/`, `/reports/` |
| Company | `/about/`, `/contact/`, `/community/`, `/work-with-us/`, `/press/` |
| Legal | `/terms/`, `/privacy/`, `/cookies/`, `/disclosure/`, `/partner-policy/` |
| Machine | `/sitemap.xml`, `/rss.xml`, `/robots.txt`, `/404` |

`/wiki/` was retired and 301-redirects to `/destinations/`.

## Structure

```
src/
  components/     Header (mega-menu), Footer, Card, Map, Photo, MonthGrid, Elevation, Legal
  content/        destinations, routes, climbs, stays, guides, reviews (Markdown + schema)
  data/           wanted places, official route libraries
  layouts/        Base.astro — head, terrain watermark, reveal observer
  lib/            seo, vibes, wiki helpers, content getters
  pages/          routes above
  styles/         global.css — the whole design system
public/
  patterns/       20 terrain SVGs (SRTM + OSM)
  images/         openly licensed photography
  fonts/          DINish (SIL OFL)
scripts/
  import-rides.ts GPX → aggregated ridden data
  check-links.mjs internal link audit over dist/
docs/             research, IA, competitors, monetisation, sources, operations
```

## Documentation

Start at [`docs/README.md`](docs/README.md). The short version:

- [`docs/plan.md`](docs/plan.md) — the saved plan of record, first-full-pass status and open blockers.
- [`docs/ia.md`](docs/ia.md) — the architecture and why it is place-first.
- [`docs/design-system.md`](docs/design-system.md) — palette, type, components, motion.
- [`docs/content-model.md`](docs/content-model.md) — collections, fields, editorial rules.
- [`docs/seo.md`](docs/seo.md) — URLs, sitemap, noindex, structured data.
- [`docs/competitors.md`](docs/competitors.md) — the two sites this is measured against.
- [`docs/monetisation.md`](docs/monetisation.md) — affiliates, ads, sponsorship, social.
- [`docs/sources.md`](docs/sources.md) — every licence and attribution.
- [`docs/operations.md`](docs/operations.md) — build, deploy, imports, troubleshooting.
- [`docs/launch-checklist.md`](docs/launch-checklist.md) — what must happen before going live.
- [`docs/build-log.md`](docs/build-log.md) — what changed, when, and what broke.

## Editorial rules (non-negotiable)

1. A brief is research. A field note is what happened. They are never mixed.
2. Every page carries a status: draft, in progress or verified, with a date when verified.
3. No paid position in a ranking, verdict or month score. Commercial relationships are labelled
   at the top of the page.
4. No invented hotels, gradients, prices or reviews. An empty section is honest; a filled lie is
   not.
5. Photography is openly licensed and credited on the page and in `/credits/`.

## Status

Pre-launch. Four complete destination drafts (Taiwan, South East Queensland, Mallorca and
Girona), seven routes, five guides, a month planner, full company and legal pages, and a link
auditor that runs over the built output.
Field notes and verified stays are intentionally empty until real. See the launch checklist for the
blocking items (domain, tile provider, mailbox, legal review, affiliate accounts).
