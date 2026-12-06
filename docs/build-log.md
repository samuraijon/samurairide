# Build log

Newest entries at the top. One entry per working session: what changed, what was decided, what
is broken, what is next.

---

## 2026-12-06 — The wiki layer

**Goal:** move from four curated briefs toward a wiki-style guide to cycling places.

### What was built

- `/wiki/` — an A–Z index of every article, with status badges, plus a "red links" section of
  places that deserve an article and do not have one.
- `/contribute/` — the seven-section article format, five sourcing rules, the contribution route
  (GitHub), and the full wanted list.
- `src/data/wanted.ts` — 15 wanted places (Shimanami Kaido, Alto de Letras, Stelvio, Vršič,
  Carretera Austral, Flanders, Chianti and others), each with a country, a vibe and one honest
  line about why it is missing. These are editorial wants, not claims about the riding.
- `Infobox.astro` — "at a glance" block generated from frontmatter: country, best months (score
  ≥ 4), disciplines, level, airport codes, daily cost, status, verified date.
- `WikiFooter.astro` — sources, status, "edit this page on GitHub" and "report an error" links,
  generated per article from the content id.
- Vibe pages now show the wanted places for that mood.
- Nav: Climbs replaced by Wiki; Climbs stays in the footer.

### Deliberate limits

This is wiki *structure*, not wiki *editing*. There are no accounts, no edit-in-place and no
moderation queue. Contributions go through GitHub, which is honest for now and avoids shipping
a half-built editor. The content licence is **not decided** — `/contribute/` says so and proposes
CC BY-SA 4.0 rather than assuming it.

### Verification

- `bun run build` — 36 pages, exit 0.
- `/wiki/`: 4 articles across 4 letters, 15 wanted entries, red links computed as dotted
  underlines, status badges correct.
- Taiwan article: 8 infobox rows with real values (TPE/TSA/KHH, 55–110 EUR, Mar–Dec), both wiki
  footer sections present, edit URL resolves to the correct content file.
- `/contribute/`: 7 anatomy rows, 5 rules, licence notice, 15 wanted entries, repo links valid.
- No horizontal overflow at 1523 px on any of the three.

---

## 2026-12-06 — Excitement, maps and ride vibes

**Goal:** make the site feel like a place you want to go, not a spec sheet. Add a real map
layer, a way to browse by feeling, and a planning tool.

### Research first

Added a section to `docs/research.md` on *why* Epic Road Rides and Cycling Destination feel
exciting (voice, photography, breadth, lead magnets, tripfinder, seasonal urgency) and what they
still miss (no POI-level maps, no scene, no planning tool, no recommendation). The design brief
below comes directly from that gap list: place you can see, person who has been there, decision
you can make, reason to come back.

### Maps

- Leaflet 1.9.4 bundled locally; OpenStreetMap raster tiles; attribution in every map footer.
- One `Map.astro` component, driven by frontmatter: `center`, `zoom`, `places`, `line`.
- Pin types with a fixed colour language: base, airport, café, bike shop, climb, start, stay —
  rendered as custom `divIcon`s, so no Leaflet image assets are needed.
- Route pages get an indicative dashed polyline plus start/services; destination pages get the
  full planning map (bases, airports, climbs, shops, cafés).
- Bike shop and café POIs are real OpenStreetMap data pulled via Nominatim (Overpass was at
  capacity), not invented. Names, coordinates and OSM attribution are kept.
- Deliberate honesty: the line is labelled "indicative, not a surveyed track" everywhere, and
  the verified GPX promise is unchanged.

**Tile policy note:** `tile.openstreetmap.org` is fine for development and low traffic. Before
launch, move to a paid tile provider or self-host — the OSM tile usage policy does not cover a
commercial site at scale.

### Ride vibes

Four editorial categories, in `src/lib/vibes.ts`: **Bucket-list hype**, **Coffee & gravel**
(hipster), **Off the beaten track**, **Mainstream & easy**. Each has a colour, a blurb and its
own landing page at `/rides/[vibe]/`. Chips appear on cards, destination heroes and route
heroes; the route library filters by them client-side.

### New pages

- `/plan/` — six decisions, a worked Taipei day on a map, and an eight-item checklist.
- `/rides/hype|hipster|offbeat|mainstream/` — category pages listing matching routes and
  destinations.

### Design

- Poster-scale hero (clamp to 5.6rem), gradient word in the headline, taller hero image.
- Stats strip under the hero (3,275 m / 180 km / destinations / zero tours).
- Vibe tiles with the house glow ring on hover.
- Full-width dark quote band with a radial blue glow.
- Card sizes tiered with `.grid.three` / `.grid.four`.

### Verification

- `bun run build` — 34 pages, exit 0.
- `/plan/`: 15 OSM tiles loaded, 5 pins in the correct colours, legend, polyline, zoom control
  and attribution all present; no console errors.

---

## 2026-12-06 — Photography, credits and house style

**Goal:** add openly licensed photography with full attribution, and bring the design in line
with the samuraijon.com house style.

### Images

- 14 photographs sourced from Wikimedia Commons, screened by script for licence (only CC0,
  public domain, CC BY and CC BY-SA; NC/ND rejected). Metadata read from the Commons API, not
  from the search snippet.
- Downloaded at 1920 px, resized to 1400 px on the long edge, re-encoded JPEG q72. Total image
  weight 4.8 MB across 14 files.
- Each image is stored in frontmatter with `src`, `alt`, `location`, `author`, `licence`,
  `licenceUrl` and `source`, so the credit travels with the photo and cannot drift.
- `Photo.astro` renders the frame, a location pill (house style) and a caption with author,
  licence link and the Commons file page. `/credits/` lists every image, de-duplicated by
  source, and `CREDITS.md` mirrors it.
- Font: DINish (SIL OFL) copied from the shared house-style folder, with `OFL.txt`.

### Design

Adopted from `shared/brand/tokens.json` v3.2:

- Ink `#0E1D33`, baby blue `#418FDE`, Delft `#163F75`, soft blue `#EAF3FC`, frame `#D3E2F3`.
- The four-stop glow (`#418FDE → #8E5CF0 → #FF6FAE → #FF8A3D`) at 135°, used only on hover,
  pressed pills, the hairline under the header, and the `samurai` part of the wordmark.
- 2 px frames that become the glow ring on hover, 16 px card radius, 18 px grid gap.
- Pill buttons and nav (999 px radius, 2 px outline, glow ring on hover).
- Location pills: bottom-right, dark 28% tint, white 60% ring, 8 px blur.
- Footer as a Delft band with a 12% topographic texture; sections alternate white and soft blue.
- DINish throughout: 800 headings, 400 body, 500–600 labels.

### Deliberate deviations

- The house style says "no stock photos". These are openly licensed place photographs, credited
  in full, standing in until first-hand ride photography exists. Every one is replaceable by
  swapping the frontmatter block — the caption and credits page follow automatically.
- Topographic background is an original abstract contour tile, not a surveyed climb, so it makes
  no terrain claim.

### Verification

- `bun run build` — 29 pages, exit 0.
- In the browser: DINish loads (`document.fonts.check` true), header renders Delft at 92%
  opacity, card frames compute to `#D3E2F3`, all 7 distinct images on the homepage decode at
  1400 px, no console errors. Below-the-fold images are lazy-loaded by design.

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
