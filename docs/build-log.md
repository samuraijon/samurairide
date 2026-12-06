# Build log

Newest entries at the top. One entry per working session: what changed, what was decided, what
is broken, what is next.

---

## 2026-12-06 — Phase 0 + Phase 1 scaffold


**Goal:** stand up the Astro site, the two core templates, the finder, and the trust pages.

### Done

- Astro 5 project on `main`, no framework CSS. Dependencies: `astro`, `@astrojs/sitemap` only.
- Content collections with Zod schemas: `destinations`, `routes`, `climbs`, `stays`, `guides`.
- Layout: sticky header, editorial footer, canonical + OG tags, JSON-LD slot.
- Components: `MonthGrid`, `Elevation` (inline SVG from sampled profile), `DraftBanner`.
- Pages:
  - `/` home with featured brief and month strip
  - `/destinations/` index and `/destinations/[...path]/` Trip Brief template
  - `/routes/` index and `/routes/[slug]/` Route Card template
  - `/climbs/` index and `/climbs/[slug]/`
  - `/guides/` index and `/guides/[slug]/`
  - `/find/` constraint-based finder (static data, ~2KB JS)
  - `/about/`, `/disclosure/`, `/privacy/`, `/partner-policy/`, 404
  - `/robots.txt`, `/rss.xml`, sitemap via integration
- Content seeded:
  - Taiwan — full brief, 6 route cards, 4 climbs, 3 guides
  - South East Queensland, Mallorca, Girona — profile-only, `status: writing`, `noindex`
- Research archived in `docs/research.md`.

### Decisions and deviations from PLAN.md

- **Plain CSS instead of Tailwind.** Matches the existing samuraijon.com approach, removes a
  build dependency and the v3/v4 configuration ambiguity. The design tokens are in
  `src/styles/global.css`.
- **No MDX.** Standard Markdown covers everything written so far; add MDX only when a page needs
  components inside prose.
- **Elevation profiles are sampled arrays, not parsed GPX.** There are no real GPX files yet, so
  parsing would be theatre. The component takes `profile: number[]` and renders an SVG; swap the
  data source to parsed GPX once routes are ridden.
- **No fabricated stays.** The `stays` collection and its destination block exist, but ship with
  zero entries and an honest "being verified" notice. Same for GPX downloads.
- **Draft pages are `noindex`.** Only Taiwan-type complete briefs should be indexed; the rest are
  `noindex, follow` until verified.

### Known issues / next

- `site` in `astro.config.mjs` is a placeholder (`https://samuraibike.com`). Confirm the domain
  before any deployment.
- All content is marked unverified (`verifiedAt: null`). Route distances are approximate.
- No affiliate links are wired yet; `AffiliateLink` component not built — add when the first
  programme is approved.
- No images. Own photography is the biggest missing asset for E-E-A-T.
- No ad slots, no consent banner, no analytics. All deliberately deferred until there is traffic.
- Next build task: second full brief (South East Queensland is the natural one — home roads).

### Verification (same session)

- `bun run build` — 28 pages, exit 0. Sitemap generates 10 URLs (static pages plus the
  destination-independent cost guide); draft briefs and their routes/climbs are correctly
  excluded.
- Dev server on `127.0.0.1:4321`; `/`, `/destinations/`, `/destinations/taiwan/`, `/routes/`,
  `/routes/wuling-pass-from-puli/`, `/climbs/`, `/guides/`, `/find/`, `/about/`, `/sitemap.xml`,
  `/robots.txt`, `/rss.xml` all return 200.
- Rendered home page checked in the browser: nav, hero, featured brief, 12-month strip, route
  cards, guides and footer all present. No console errors.
- Bug found and fixed: month cells printed the first word of the rating ("Very" instead of
  "V. good") because the label was split on a space. Now uses an explicit short-label array.
- Bug found and fixed: the `stays` glob loader errors when its directory is empty. Reading it
  through `getStaysSafe()` returns `[]` and lets the destination page show the honest
  "being verified" notice instead.
- Sitemap replaced with a custom endpoint so `noindex` pages are not submitted.
