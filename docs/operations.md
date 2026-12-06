# Operations

## Requirements

- **Bun** (the only supported runtime; no Node/npm scripts).
- A static host. The build emits plain HTML/CSS/JS to `dist/`.

## Commands

```bash
bun install
bun run dev          # astro dev, bound to 127.0.0.1:4321
bun run build        # static build → dist/
bun run preview      # serve the built output
bun run check:links  # crawl dist/, fail on broken internal links
bun run import-rides # GPX → aggregated ridden data
```

## Deploy

`dist/` is the artefact. Any static host works:

- **Cloudflare Pages / Sites** — recommended: global CDN, free TLS, preview deployments.
- Netlify, Vercel, GitHub Pages — all fine; no server runtime is required.

Set the build command to `bun run build` and the output directory to `dist`. Change `site` in
`astro.config.mjs` to the production origin first — canonicals, sitemap and RSS all derive from it.

Before the first public deploy, work through `docs/launch-checklist.md`.

## The GPX import

```bash
mkdir -p data/rides
cp ~/Downloads/*.gpx data/rides/
bun run import-rides
```

It writes `src/data/ridden.json` (aggregates only: distance, ascent, ride count, last date per
destination) and `data/rides/unmatched.json` for anything it could not place. Raw tracks stay in
`data/rides/`, which is gitignored. Detail in `docs/importing-rides.md`.

Never publish raw Strava/StatsHunters data. Aggregates only, and only if the owner is happy for
them to be public.

## Link auditing

`bun run check:links` walks every HTML file in `dist/`, extracts internal `href` and `src`
attributes, and resolves them against the build:

- `/foo/` → `dist/foo/index.html`
- `/foo` → `dist/foo.html` or `dist/foo/index.html`
- `/foo.svg` → `dist/foo.svg`

External links, `mailto:`, `tel:` and `#fragments` are skipped. Exit code 1 means at least one
internal link is broken; the report names the page and the target.

## Regenerating terrain

**Not currently possible from this repo.** The generator lived outside both repositories
(`/tmp/terrain/gen.mjs` in the original session) and was never committed. The twenty SVGs are
attributed data:

- contours from SRTM (NASA/USGS) via Mapzen terrarium tiles,
- roads from OpenStreetMap (ODbL),
- 40 m interval, 1600 px wide, strokes `#5B87B5` / `#2E5F94`.

To make them reproducible, commit a generator with pinned dependencies (d3-contour, pngjs,
node-fetch) plus the exact tile URLs and bounding boxes. Until then, treat the files as assets.

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| A deleted page still builds | Astro content cache | `rm node_modules/.astro/data-store.json` |
| Dates shift by a day | YAML parsed an unquoted date | Quote it or use the `isoDate` helper |
| Build fails on an empty collection | Glob loader with no files | Use the safe getter in `src/lib/content.ts` |
| Dev server unreachable at 127.0.0.1 | Listener bound to `::1` only | Use `http://localhost:4321/` |
| Terraform/terrain background missing | `--topo` not set | The inline script in `Base.astro` seeds it per page |
| Mega-menu opens then closes | focus opens, click toggles | Only `click`/`mouseenter` may call `setOpen` |
| Map tiles fail in production | OSM tile policy | Move to a paid provider before launch |
| Overpass 502s | Public instance at capacity | Use OSM `api/0.6/map` in ≤50k-node cells |

## Housekeeping

- Keep `docs/build-log.md` current: what changed, what was verified, what was not.
- Never commit `data/rides/*.gpx` or any raw activity export.
- `PLAN.md` is a scratch plan and is gitignored; the durable version is in `docs/`.
- Attribution must survive edits: if you change a photo, licence or terrain file, update
  `/credits/` and `docs/sources.md` in the same commit.
