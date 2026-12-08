# Build log

Newest entries at the top. One entry per working session: what changed, what was decided, what
is broken, what is next.

---

## 2026-12-07 — Keyless vector basemap

**The gap.** Every map pulled raster tiles from `tile.openstreetmap.org`, which the OSM Foundation
publishes as a best-effort, donation-funded service and which the launch checklist and
`/disclosure/` both flagged as development-only. That was the last known paid dependency.

**Shipped.** `Map.astro` now draws OpenFreeMap's Positron vector style
(`https://tiles.openfreemap.org/styles/positron`) through MapLibre GL JS, registered into
Leaflet's tile pane by `@maplibre/maplibre-gl-leaflet`. Leaflet still owns the map: markers,
popups, the indicative polyline, `fitBounds`, scroll-wheel suppression and the
IntersectionObserver lazy init are unchanged, as is the `.map-*` styling. The MapLibre layer adds
its own attribution control text (“© OpenStreetMap contributors · OpenFreeMap”) on top of the
visible footer credit.

**Terms.** No account, API key or quota. OpenFreeMap's software is MIT, its data is OpenStreetMap
under the ODbL, and the public instance is donations-funded and best-effort; the stack is
self-hostable if traffic outgrows it. `/disclosure/`, `/cookies/`, `/privacy/`,
`docs/sources.md` and `docs/launch-checklist.md` were updated to say that, and the
`Base.astro` preconnect now points at `tiles.openfreemap.org`.

## 2026-12-06 — Reverse-seasonality month hub

**The gap.** The audit's missing content type was the reverse view: not “where is good?” but
“where should I ride in February?”. The month scores already existed in the four briefs; the site
had no page that answered the question across all of them.

**One source of truth.** `src/lib/monthGuide.ts` reads `monthScores` and `monthNotes` from the
destination collection, ranks the four briefs for a month, attaches the shared 5–0 band, the
station climate record from `localInfo` and the destination's best-scoring window. The index and
the twelve month pages render from that module only. There is no separate month copy, so a score
change in a brief changes the ranking, the matrix and every month page at the next build.

**Shipped.** `/when-to-go/` with the full 12 × 4 matrix, each destination's best window ringed and
summarised; twelve pages at `/when-to-go/<month>/`, each ranked across all four briefs with the
score, band, month note, climate basis and brief link. Each month page links the other eleven
months and the index. No JavaScript is required for any of it.

**Honesty rules encoded.** A destination with a blank month note or missing score is not ranked;
the page lists it under “Not scored” with the reason. Ties share a rank. All four briefs are
drafts, and every page says so rather than implying the months were ridden.

**Wiring.** Entry in the Explore menu, the footer, `/when/`, and a contextual link from the
homepage featured-brief month grid. The sitemap gains the index and twelve months. The link
auditor now asserts that all twelve month pages exist, that the index links every month and that
each month links the other eleven plus the index — so the hub cannot become orphaned silently.

**Verified.** `bun run build` — 65 pages, exit 0. `bun run check:links` — 10,900 internal links
across 65 pages, 0 broken; month hub 12/12 present and linked both ways; 43 external discovery
URLs, 36 ok, 6 restricted and all marked, 1 rate-limited, 0 dead. July ranks SEQ 5, Girona and
Mallorca 1, Taiwan 0; January ranks Mallorca 4, Girona and Taiwan 3, SEQ 2 — both read directly
from the briefs. A module test with a blank note and with a missing score returns “not ranked”
and the reason. Content is in the HTML; the pages add no client-side script.

**Not done.** No browser visual pass at multiple widths and no Lighthouse rerun. Uncommitted.

---

## 2026-12-06 — Competitor audit: comparison, events, onboarding and an index

**Audited, live.** Twelve competitor pages were read on 6 December 2026. The useful findings:
Epic Road Rides has the best content-type × country library but turns events into undated article
archives and has no month tool; Cycling Destination has the best region template, a five-filter
tripfinder, a 150-col climb atlas and a 225-event calendar, but its tripfinder and Approved
directory return almost nothing without JavaScript; The Ride Atlas charges for the base-town and
month-strip pattern; PJAMM, CyclingCols and Bikepacking.com show how deep a single climb or route
entry can go. Full notes, sources and the self-audit are in
[`audit-2026-12-06.md`](audit-2026-12-06.md).

**Built from the gaps.** Four new pages:

- `/compare/` — all four briefs in one server-rendered table (season, cost, access, bases, route
  coverage, map pins, character), a 12-month score matrix with the best cell outlined, and four
  constraint-based picks. No new data was invented; every row comes from a brief or its sourced
  blocks.
- `/events/` — a 2027 watchlist with organiser links and a visible date status. Mallorca 312
  (24 April), The Traka (30 April – 2 May) and Sea Otter Europe (17–19 September) are confirmed by
their organisers; Taiwan KOM carries “typical month” because the 2027 date is not published. South
East Queensland is deliberately empty and says why.
- `/start-here/` — brief vs field note, what draft and verified mean, the month-score legend, the
  funding truth and a 12-term glossary.
- `/search/` — a full index of destinations, routes, climbs, guides and tools with an accessible
  filter and a no-JS fallback. It is `noindex` and not in the sitemap; it is a utility, not a
  landing page.

**Fixed while auditing.** The trip finder rendered nothing without JavaScript — the same flaw
found on Cycling Destination. It now has a `<noscript>` list of every brief with best months and
daily cost. Compare, Events, Start here and Search were added to the Explore and Learn menus, the
footer and a new homepage section; the sitemap lists the three indexable pages. The link auditor
now fetches the event organiser URLs too; the Taiwan KOM site blocks automated checks, so its data
entry is marked `restricted` and the card says so.

**Verified.** `bun run build` — 52 pages, exit 0. `bun run check:links` — 8,283 internal links
across 52 pages, 0 broken; 43 external discovery URLs: 36 ok, 6 restricted and all marked, 1
rate-limited (Wikipedia, Girona climate), 0 dead. Built output checked for the new routes, their
key content, the homepage links, the sitemap entries and the finder fallback.

**Not done.** No browser or visual pass on the new pages, no filter interaction test, no Lighthouse
rerun. Everything is uncommitted.

---

## 2026-12-06 — Map skip, two browser engines, and a real Lighthouse pass

**Map skip.** `/explore/` puts the destination list before the embedded map, so keyboard readers
had no way to leave the map's controls. A “Skip the map” link now follows the list and targets
the footer (`#site-footer`, made focusable); the generic `.sr-only:focus` style also needed fixing
— it was still 1 px and invisible on focus. Tabbing to the link, pressing Enter and tabbing again
lands in the footer, never in Leaflet.

**Two engines, not one.** Playwright 1.55 installed Chromium 1187 and Firefox 1490, but this
container has no root (`sudo` is blocked by the no-new-privileges flag) and no browser libraries.
A conda-forge environment under `/tmp/browserlibs` supplied glib, NSS, GTK, X11, GBM, cairo and
alsa, with `LD_LIBRARY_PATH` pointing at it. Both engines passed the same script: skip link and
menu panels, mobile sheet, route filters, no console errors on home/explore/Taiwan/when/guides,
and the map's 15 pins initialise at 28 px. No behavioural differences were found.

**Lighthouse.** 12.8.2 against the built preview, mobile emulation, Chromium 1187:
**performance 97, accessibility 100** on `/destinations/taiwan/` (first run: 60 / 94). Fixes that
moved it:

- Responsive WebP for all 14 photos (`scripts/build-photos.mjs`, 480/800/1400 w, quality 65) with
  `srcset`, `sizes`, intrinsic width/height and a JPEG fallback. The hidden mega-menu thumbnail
  was pulling the full 548 KB Taroko JPEG; it now uses the 480 px WebP.
- Inline stylesheets (`inlineStylesheets: 'always'`) removed the render-blocking CSS requests.
- Leaflet is now imported dynamically when the map approaches the viewport, so destination pages
  no longer parse it at load; preconnect to the tile host.
- Map pins are 28×28 px targets (were 16×16, Lighthouse `target-size`).
- Footer inline links are underlined; the wordmark's “trip briefs” colour was raised from
  3.51:1 to pass `color-contrast`.

**Verified.** `bun run build` — 48 pages, exit 0. Both engines: no console errors, skip link
lands on the footer, map pins 28×28, no horizontal overflow at 390. Lighthouse scores above are
from the built preview, not the dev server.

---

## 2026-12-06 — Closing the launch checklist where it can actually close

**Fixed a real accessibility bug.** The reduced-motion media query set `[data-reveal]` to
opacity 1, but `html.js [data-reveal]` had higher specificity and the reveal script returns early
for reduced motion — so below-fold sections stayed invisible at opacity 0 until scrolled. The
media query now targets `html.js [data-reveal]`; with reduced motion emulated, reveal sections
compute to opacity 1 and no transform.

**Removed three false or premature claims.** `/press/` called the model “independent editorial,
labelled affiliates” although no affiliate is live, and said editorial text is already CC BY-SA
4.0 although the licence is still proposed on `/contribute/`; it now says no paid placements and
“proposed … not final yet”. `/terms/` said “Some links are affiliate links: we may earn a
commission”; it now says none are live and describes what happens if one is added. The homepage
funding paragraph now links the partner policy as well as the disclosure.

**Checklist closures, with evidence.** Press surface, credits (14 photos for 14 files, generated
from frontmatter), disclosure and partner-policy links, a real checked date, no affiliate links
in field notes, local sitemap (24 URLs) / RSS (12 items) / robots, console errors on five pages,
reduced motion, the honest stays empty state, and the official route links re-checked.
`check:links`: 6,864 internal links, 0 broken; 39 external discovery URLs, 34 ok, 5 restricted and
marked, 0 dead. A keyboard check passed for the desktop mega panel, mobile sheet and route
filters; the full keyboard pass, Lighthouse, production-host checks and the operator blockers
(domain, mailbox, legal review, tile provider, content licence, analytics, affiliate
applications, real ride content) remain open and are not claimed as done.

**Verified.** `bun run build` — 48 pages, exit 0. Browser at 1440 and 390: menu panels open with
Enter and close with Escape, the mobile sheet opens and closes, filters toggle, and no console or
page errors on home, explore, Taiwan, when or guides at 1440.

---

## 2026-12-06 — Modelled riding weather from NASA POWER

**Added.** A second table under each destination's station climate table: modelled dry, hot,
windy and “riding” days per month, averaged over 2015–2024, with a per-year total. It covers the
four destinations — Taipei, Brisbane, Palma, Girona Airport. `scripts/fetch-riding-weather.mjs`
fetches NASA POWER daily data and writes `src/data/ridingWeather.json`; `RidingWeather.astro`
renders it. Definitions and caveats are in the caption, and `docs/sources.md` §13 records the
source, licence, limitations, alternatives checked and the reproduce command.

**Why NASA POWER.** Keyless, no restrictions on use, citation requested, and daily reanalysis
rather than monthly normals. Open-Meteo's free historical API is non-commercial only, and ERA5
needs Copernicus account credentials, so neither is a clean fit for a site that may carry ads.
Both are recorded as considered, along with NOAA GHCN-Daily and the national services.

**What it is not.** Reanalysis, not station observations; the grid is roughly 0.5°, so one cell
can cover a mountain base and the coast. Wind is the daily mean at 2 m, not gusts. It is not a
forecast and not an input to the traffic model. The station table above it stays the measured
record.

**Verified.** `bun run build` — 48 pages, exit 0; all four destination routes contain the table.
The POWER referencing URL returns 200 with its trailing slash, and the source JSON records the
API version (v2.10.5) and access date.

---

## 2026-12-06 — The funding page now tells the truth

**Changed.** `/disclosure/` was written for a site with live affiliate links and ad slots. It now
says the actual model: Jonathan's hobby project, losing money, advertising contributing part of
the hosting and upkeep when it runs, no paywall and no full-time job. It keeps the editorial line
(money cannot buy a verdict) and adds a “How you can help” section with the things that exist —
corrections by email, field notes and briefs through `/contribute/`, sharing the site, and paid
briefs or field sponsorship through `/work-with-us/`. There is deliberately no tip jar or
membership because no payment route exists; inventing one would have been a promise the site
cannot keep.

**Who runs it, in his own scale.** The section now says what the repo can support: the history
starting 6 December 2026 (seven commits at the time of writing), the byline “Samurai Jon” (the
`reviews` schema default) and
`samuraijon` in the commit author field; the work named in those commit subjects (map-first
rebuild, colour system, month planner and stays, documentation and link auditor, homepage stats,
mobile-layout pass); the four destination drafts with `verifiedAt: null` and the empty field-note
shelf; the domain/hosting/tile costs from the launch checklist and `docs/sources.md`; and the
“no affiliate account, no ad slot, no social accounts” status from `docs/monetisation.md`. No
photo, location, career history or date beyond the commit dates was invented — the About page's
“names a human, with a photo and a location” item is still an open checklist task.

**Consistency fixes.** The footer claimed “some links are affiliate links”; the homepage said
the same and that the site takes no commission. Both now say there are no affiliate links live
yet. About's “How it pays for itself” says it mostly doesn't, and points at the disclosure. The
destination pages already said their booking links earn nothing; that is now true site-wide.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 6,862 internal links,
0 broken; 39 external URLs, 0 dead. Dev server returns 200 for `/disclosure/` with the new
sections and `/about/` with the corrected paragraph.

---

## 2026-12-06 — Sourced-data layer finished; outbound citations fetched

**Scope closed.** All four destination pages render the four blocks: weekday traffic model,
climate + packing, official route publishers with format/licence, and no-car transport. The
Hualien, Puli, Taitung and Gold Coast material now has its own “Bases in detail” section on the
Taiwan and SEQ pages — station, period, 12-month figures, packing inference and transport notes
— with a line saying these are bases inside the brief, not separate destination pages. Mallorca
and Girona correctly have no base section.

**Outbound links are now audited, not assumed.** `scripts/check-links.mjs` gained a second pass
that imports the two data modules and fetches every discovery URL they declare (39 URLs on this
run): 34 ok, 5 restricted, 0 dead. Restricted means 202/401/403/405/406/503/999; the data entry
must set `restricted: true` or the audit fails, which is how the page stays honest. TMR, the two
Queensland Open Data records, the Brisbane peak-window PDF and the TMR hour-averaged dataset are
marked, and their cards/notes say “publisher blocks automated checks” rather than implying we
confirmed them. Wikimedia is fetched one request per host with backoff, because 429s there are
throttling, not a publisher block; a surviving 429 is reported as unverified, not dead.

**Fixed while auditing.** Taiwan’s `tisvcloud.freeway.gov.tw` did not resolve at all from here,
so the count link is now the Freeway Bureau portal and the page states that the 5-minute host
was unreachable and that provincial counts are annual. Wikipedia/Wikivoyage, the Spanish
ministries and councils, Taiwan Bike and data.gov.tw all answered 200.

**Layout.** The climate table was wider than its column on desktop, clipping December; it is now
`table-layout: fixed` so all 12 months fit at 1440 and still scroll horizontally at 390. The
base grid needed `min-width: 0` or its 680 px table pushed the whole page sideways on mobile.
Measured at 1440 and 390 in a real browser: 24 strip segments, peak bands at 07–09 and 17–19
(Taiwan) and 07–09/16–19 (SEQ), no horizontal page overflow at either width, climate table
1198 px in a 1200 px container on desktop and scrollable at 390.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 6,859 internal links,
0 broken; 39 external discovery URLs, 0 dead, 5 restricted and all 5 marked. Built-output check:
all four destination pages contain the four block headings, the packing line and the official
sources section; Taiwan and SEQ contain their base names. Browser check: strip and table measured
and screenshotted at both widths (`artifacts/*.png`).

**Still open.** The five restricted publishers remain unconfirmed by design; a person with a
browser should open them before launch. No visual check was done at widths between 390 and 1440.

---

## 2026-12-06 — Traffic timing, official routes, climate and local logistics

**Why.** Two reader questions the briefs did not answer: “is the road busy when I would ride it?”
and “where is the official route file?”. Both are now answered from publisher data, with the
limits of that data stated on the page.

**Traffic.** `src/data/localInfo.ts` holds, per destination, the weekday peak windows a traffic
authority or mobility plan states (Freeway Bureau 07–09/17–19; Brisbane corridors 07–09/16–19;
Balearic plan 08–09/17–20; Catalan reports 07–09/18–19, marked indicative).
`TrafficModel.astro` draws them over a 24-hour strip and labels the result **a planning model,
not a traffic count** — the windows are the publisher’s, not measurements of these roads. Each
block links the publisher and the nearest official count series, and says where no hourly open
data exists (Mallorca, Girona, provincial Taiwan).

**Official routes.** `src/data/officialRoutes.ts` now carries 15 official publishers across
Taiwan, Spain, Mallorca, Girona and Queensland, each with format (PDF/GPX/interactive/open data),
licence and checked date. `routesFor()` feeds a new “Official routes and local sources” section on
each destination brief, and `/routes/` shows the same cards. Copyrighted and all-rights-reserved
files (Consell de Mallorca, Turespaña, Gold Coast, Sunshine Coast) are included as external links
with a statement that accuracy and licence terms are the publisher’s responsibility — linking,
never copying or re-hosting. The Queensland CC BY 3.0/4.0 discrepancy is recorded rather than
smoothed over.

**Climate and packing.** `ClimateTable.astro` shows 12-month high/low/precipitation from the
Wikipedia table for one named station per destination (Taipei, Brisbane, Palma, Girona Airport),
with station, period and page linked. The packing line is derived from that table and labelled as
an inference, not local advice. Brisbane’s rainy-day count is incomplete on Wikipedia, so only
precipitation is shown.

**Local logistics.** `GettingAround.astro` adds paraphrased Wikivoyage notes on bike carriage,
fares, bike share and where beds cluster, each linked to its page and attributed CC BY-SA 4.0,
with a “confirm with the operator” caveat. Accommodation density stays qualitative — no invented
beds-per-km² figure.

**Docs.** `docs/sources.md` gained sections 8–12: the full route-library table with licences,
climate stations, the traffic model and its count sources, Wikivoyage attribution, and the
external-source policy for copyrighted files.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 6,855 links, 0 broken.
Dev server: `/destinations/taiwan/`, `/destinations/spain/mallorca/`,
`/destinations/spain/girona/`, `/destinations/australia/south-east-queensland/` and `/routes/`
all return 200, and each destination page serves the traffic model, climate table, official-sources
block and “getting around” list. `/routes/` serves the format + licence chips on every card.
Not checked: the live external links (the auditor only checks internal links) and the pages in a
real browser — no visual review was done.

---

## 2026-12-06 — Launch-surface audit and doc truth pass

**Audited, not changed.** A fragment-aware pass over the built output (the link auditor skips
`#fragment` targets) found no broken in-page anchors across 48 pages. Every `<img>` has an
alt attribute, every content page has exactly one `h1` (the `/wiki/` redirect stub has none by
design), `/definitely-not-a-page/` returns HTTP 404 with a real page and links back into the
site, `/robots.txt` points at the sitemap, `/sitemap.xml` lists 24 canonical URLs, and `/rss.xml`
carries 12 items. `/disclosure/` and `/partner-policy/` are both linked from the footer and the
homepage.

**Corrected.** Three documents disagreed with the site. `README.md` still reported "six routes"
and pre-SEQ counts; it now says four complete destination drafts and seven routes.
`src/pages/credits.astro` attributed the Oiz terrain pattern to Mallorca; Oiz is a Basque climb
and Sóller is a Mallorca base, so the paragraph now reads "Sa Calobra in Mallorca, Rocacorba in
Girona and Oiz in the Basque Country". `src/pages/about.astro` claimed "climbs with real
gradients" for every brief and "every route dated and checked" in its description; both now say
what is actually true (gradients where known; every page labelled with what has been checked).
No travel figures were added.

**Checklist.** `docs/launch-checklist.md` now ticks the items actually proven on 2026-12-06:
build (48 pages, 0 errors), link audit (6,851 links, 0 broken), the 404 page, and the OG asset
with absolute URLs. The old OG line was split: the live Facebook/Twitter card render stays
unchecked because it needs the confirmed production origin.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 0 broken. Dev server
returns 200 for `/about/`, `/credits/` and the 404 route, with the corrected copy present.

---

## 2026-12-06 — Open Graph image and social metadata

**What changed.** The launch checklist's OG item is implemented. `public/og.png` is a real
1200×630 card: ink background, the repo's own Wuling terrain watermark (SRTM contours + OSM
roads, faded into the right side), DINish wordmark, and the existing tagline
"Cycling trips worth the flight." No new copy or claims were invented.

The card is generated, not hand-painted: `scripts/og/card.svg` is the hand-authored layout,
`scripts/og/fonts/DINish-*.ttf` are the self-hosted OFL font decompressed from the committed
WOFF2 (resvg cannot read WOFF2, and this image has no system fonts), and
`scripts/build-og.mjs` renders the PNG with `@resvg/resvg-js` (the one added devDependency).
`bun run og` regenerates `public/og.png`; nothing fetches from the network and no ImageMagick
or system binary is involved.

`src/layouts/Base.astro` now emits, on every page: canonical, `og:image` (absolute, built from
`Astro.site`), `og:image:type/width/height/alt`, `og:title`, `og:description`, `og:url`,
`og:site_name`, `twitter:card=summary_large_image`, `twitter:title/description/image/alt`.
A single shared card is used deliberately; pages that need their own image would set it in
the layout, not in each page's head.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 6,851 links, 0 broken.
Dev server: `GET /og.png` returns 200, `Content-Type: image/png`, 703,546 bytes, 1200×630; the
home, South East Queensland destination and `what-to-pack` guide pages all serve the full tag
set with absolute `https://samuraibike.com/...` URLs.

**One exception, checked.** All 47 content pages carry the tags. The 48th HTML file is the
generated `/wiki/` 301 stub, which Astro emits without a layout; it is `noindex`, canonicalised
to `/destinations/` and never meant to be shared, so it stays as-is.

**TODO / unmeasurable.** `Astro.site` is still the placeholder `https://samuraibike.com`, so the
absolute OG/canonical URLs will point there until the domain is confirmed (operator blocker).
The card's appearance in Facebook's and Twitter's live preview debuggers cannot be checked from
this environment. The PNG is ~687 KB — acceptable for crawlers (limits are multi-MB) but a
future palette-quantisation pass would shrink it; that would need another toolchain decision.

---

## 2026-12-06 — Girona: fourth full brief

**What changed.** Girona, the last profile-only destination, is now a complete draft brief: all
twelve month notes filled in, the four standard sections, `status: draft`, and an explicit
"Routes and climbs" TODO list. All four destinations now share the same page structure.

Everything asserted restates the existing brief: the three riding zones (volcanic hills, the
coast road, Montseny and Guilleries), the gravel note, the old-town base, the April/September
crowding and May/October advice, the GRO and BCN transfers, and the 13 km Rocacorba / 6 km Els
Àngels figures from the map notes.

**Deliberately not added.** No Rocacorba or Els Àngels card: both lengths are recorded but the
gradients and summits are not, and the schema requires them. Coast and Montseny routes, GPX
files and verified stays remain open TODOs.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 0 broken internal
links. Dev server returns 200 for the Girona brief and the listings that link it.

**Still unverified.** All figures remain research; `verifiedAt` stays null, the page stays
`noindex`, and the operator blockers are untouched.

---

## 2026-12-06 — Mallorca: third full brief

**What changed.** Mallorca moved from a profile-only stub to a complete draft brief: all twelve
month notes (eight were missing), the four standard sections, `status: draft` to match the other
complete briefs, and a "Routes and climbs" section that lists what is still missing.

Everything asserted comes from the existing frontmatter and body: the Tramuntana climbs named in
the brief, the Andratx–Pollença coast road, the base descriptions, the PMI transfer, the hire and
room bands, Sa Calobra at 9.4 km from the map note, and the existing traffic notes for April,
October and high season. The February/November advice restates the existing "what to expect".

**Deliberately not added.** A Sa Calobra route or climb card: its length (9.4 km) is recorded
but its gradient and summit are not, and the schema needs both. Puig Major, Valldemossa and Lluc
routes, GPX files and verified stays are also open TODOs in the brief, not invented figures.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 0 broken internal
links. Dev server returns 200 for the Mallorca brief and the listing pages that link it.

**Still unverified.** Every figure on the page is research, not ground truth; `verifiedAt` stays
null and the page stays `noindex`. Operator blockers untouched.

---

## 2026-12-06 — South East Queensland: second full brief

**What changed.** South East Queensland is no longer a stub. The destination now carries the
same structure as the Taiwan brief: full `bestFor`/`avoidIf`, all twelve month notes (six were
missing), the four standard H2 sections (Why ride here / What to expect / The honest downsides /
How to shape a week), and `status: draft` to match the only other complete brief.

One route card was added: `mount-tamborine-climb`. Its distance and average gradient are the
figures already recorded in the destination frontmatter (8 km, ~6%); `ascentM: 480` is derived
from those two numbers, not measured. No elevation profile is shown because the summit
elevation is unknown, and no GPX exists.

**Deliberately not added.** A Mt Coot-tha climb card (length 2.3 km is known; gradient and
summit are not), a Brisbane river-path route, a full hinterland loop, verified stays and
field notes. They are listed as open TODOs in the brief rather than filled with invented
figures.

**Reachability.** The destination appears in `/destinations/`, the homepage grid, `/explore/`
(list and map pin), `/when/` (April–October score 4+), `/find/`, the rides mood pages and the
header mega-menu, all of which read the collection. Like Taiwan it is `noindex: true`, so it is
intentionally absent from `/sitemap.xml`.

**Verified.** `bun run build` — 48 pages, exit 0. `bun run check:links` — 0 broken internal
links. Dev server returns 200 for the destination, the new route, `/destinations/`, `/routes/`,
`/explore/`, `/when/` and `/`.

**Still unverified.** Every figure on the page (transfer times, price bands, climb stats, month
scores) is research, not ground truth; `verifiedAt` stays null. The launch-checklist operator
blockers (domain, mailbox, tile provider, legal review, content licence) are untouched.

## 2026-12-06 — Sources register

`docs/sources.md` now records every third-party resource: what it is used for, its licence, the
attribution string, and where it appears. It also lists the free wikis worth reading (Wikipedia,
Wikivoyage, Wikimedia Commons, Wikidata, OSM Wiki, OpenTopoMap, CyclOSM), what may and may not
be reused, and the six-step check before adding a new source.

Licences were verified rather than assumed: Wikivoyage text is CC BY-SA 4.0, the OSM wiki is
CC BY-SA 2.0 (distinct from ODbL on the map data), SRTM is a US Government work, Leaflet is
BSD-2-Clause, DINish is OFL 1.1.

`/credits/` gains a public "Data and software" block so readers see the same facts without
opening the repo. Open questions are recorded rather than hidden: tile provider before launch,
content licence, and the terrain generator still living outside the repo.

---

## 2026-12-06 — Ride import (Strava / GPX)

There is no Strava login in this project and there should not be one. Instead,
`scripts/import-rides.ts` reads GPX files from `data/rides/` — a Strava bulk export, a
StatsHunters export, or anything else that emits GPX — and writes aggregates to
`src/data/ridden.json`.

- Reads the first track point of each GPX, matches the nearest documented base within 60 km,
  and records ride count, total km, first/last date and which base.
- Enriches from `activities.csv` when present (date, distance); otherwise sums haversine along
  the track.
- Unmatched rides go to `data/rides/unmatched.json` (gitignored, coordinates rounded to ~1 km)
  so you can spot places that deserve an article.
- `data/rides/` and `data/strava/` are gitignored. Only aggregates are committed.
- Destination pages render a "Ridden — N rides · X km · last DATE" strip when data exists.

Verified with two synthetic GPX files: Taipei matched Taiwan and rendered the strip
(`1 ride · 2 km · last 2026-11-08`), an Alps ride went to unmatched, Girona showed nothing.
Test files and data removed afterwards; `ridden.json` is back to empty and the strip is gone.

---

## 2026-12-06 — Field notes: trip reports and base reviews

**Goal:** a place for first-hand writing, per destination and per base town, ready for later.

### Structure

New `reviews` collection (`src/content/reviews/`) with two kinds:

- **Trip report** (`kind: trip`) — the whole week: order, weather, what broke.
- **Base review** (`kind: base`) — one town, with `base:` naming the town so it can be matched
  to the base table on the destination page.

Fields: `title`, `destination`, `kind`, `base`, `summary`, `riddenAt`, `days`, `distanceKm`,
`rating` (1–5, optional), `author`, `photo`, `draft`. Drafts are excluded everywhere, including
the sitemap.

### Pages

- `/reports/` — index. Empty state explains the two formats and shows the exact frontmatter to
  copy; once entries exist it splits into trip reports and base reviews.
- `/reports/[slug]/` — the note: kicker (`Base review · Puli`), summary, star rating, stat strip
  (days, distance, base, author), prose, and a dated-notes notice.
- Destination pages get a **Field notes** section (cards, or an honest empty state) and a
  `Our review →` link under any base that has one.
- `/contribute/` explains the two formats and links to the template.
- Footer link and sitemap entry.

### Gotcha found while testing

The pipeline was verified with a temporary entry (built, checked, deleted). Astro's glob loader
keeps deleted entries in its content store at `node_modules/.astro/data-store.json`, so a
removed file kept building a page and appearing in the index. Clearing that store (or a clean
checkout) fixes it — worth knowing before deleting a draft in future.

Also: YAML parses unquoted `riddenAt: 2026-11-08` as a Date, which failed `z.string()`. The
schema now accepts either and normalises to `YYYY-MM-DD`.

### Verification

- Build 37 pages with the test entry: detail page generated, `aria-label="4 out of 5"`,
  `Base review · Puli` kicker, listed on `/reports/`, `Our review` link on the Taiwan base
  table, correctly absent from the sitemap while the destination is noindex.
- Entry removed: `/reports/` back to the empty state, no stale page after clearing the store.

---

## 2026-12-06 — Real terrain backgrounds, new palette

**What the portfolio actually does.** Read `impressum.html` and `house-style.html`: the faint
pattern is not decoration, it is real terrain — SRTM contours with the pass road from
OpenStreetMap — one climb per panel, at ~10% opacity. Fifteen climbs ship as SVG in
`images/patterns/`.

**Duplicated with new climbs, not copied files.** Generated seven new SVGs from the same two
sources, using the site's own places rather than the portfolio's European set:

- Wuling Pass / Hehuanshan, Taroko, Sun Moon Lake, Yangmingshan (Taiwan)
- Sa Calobra (Mallorca), Rocacorba (Girona), Mt Coot-tha (Brisbane)

Method: SRTM terrarium tiles (`elevation-tiles-prod`, AWS Open Data) at z12 → elevation grid →
40 m contours via d3-contour → polygons simplified (RDP) and exported as stroke-only paths.
Roads: OSM API map calls (trunk/primary/secondary/tertiary), split into 3–5 cells to stay under
the 50k-node limit, projected to the same Web Mercator frame and simplified. Contours
`#7d9d8e` at 0.9 px, roads `#4f7a66` at 1.7 px. Output 800 px wide, 37–160 KB each, 548 KB for
the set.

Each page assigns three climbs (seeded by pathname) so no page pulls the whole set. Bands
without `.topo` get the image on `::after` at 0.09; `.topo` bands and the footer at 0.14.

**New palette.** The portfolio's blue is gone; samuraibike now runs on:

| Role | Colour |
|---|---|
| Ink | `#101B17` |
| Deep | `#0A3A2C` |
| Primary | `#0E6E52` |
| Soft | `#EDF4EF` |
| Frame | `#C9DCD2` |
| Glow stops | `#0E6E52 → #2A8C8C → #D99A2B → #DC5A2E` |

Familiarity kept: DINish, 2 px frames, 16 px radii, pills, location pills, the glow on hover,
the four-stop gradient. Changed: hues, terrain set, favicon, map pins and vibe colours. The
sweep was mechanical (37 hex mappings, case-insensitive) with explicit overrides for pins and
vibes so categories stayed distinguishable.

**Verification.** Build 36 pages, exit 0. In the browser: header `rgba(10,58,44,.92)`, body ink
`rgb(16,27,23)`, gradient stops green/teal, three distinct pattern URLs per page, all seven
returning 200, footer carrying a pattern. The old abstract `topo.svg` is deleted.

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

## 2026-12-06 — Information architecture rebuild

Requested: study Epic Road Rides, rebuild the hierarchy to be better than it, add the pages a real
publisher has (about, contact, community, work with us, press, terms, privacy, cookies,
disclosure, partner policy), make maps a first-class surface, and replace the house style with a
premium 2027 look (Apple / Tesla / Xiaomi references).

### Research

- Read `epicroadrides.com` section by section. Their model: one hero statement, a spotlight
  destination, a four-filter trip finder (content type, country, Go, map/list), nine equally
  weighted category tiles, an “Other Useful Stuff” block, a named team, an email capture, a
  partner logo wall, then legal. URLs are taxonomy-first
  (`/cycling-blog/category/where-to-ride/multi-day-routes/`).
- `cyclingdestination.com` now resolves to a GoDaddy domain-for-sale page (checked 2026-12-06).
  The site that popularised the country + month finder is offline at that address.
- Full findings, the new sitemap and the design rationale are in `docs/ia.md`.

### What changed

- **New architecture.** Place-first instead of post-first: `/explore/` is a full-screen map,
  destinations, routes, climbs, field notes, guides and wiki hang off places. Five nav groups,
  each with a mega-panel; the flat pill nav is gone.
- **New pages.** `/explore/`, `/contact/`, `/community/`, `/work-with-us/`, `/press/`, `/terms/`,
  `/cookies/`. Privacy, disclosure, partner policy and about rewritten to match; all five legal
  pages share `components/Legal.astro` with a sticky legal nav and a visible “working draft”
  status.
- **Design system.** `global.css` rewritten: ink canvas `#0A0A0B`, paper `#F5F5F7`, one accent
  (`#C8F14A`), DINish at five weights with real `@font-face` declarations restored, display type to
  `8.4vw`, hairlines instead of 2 px frames, 18 px radii, the four-stop glow removed. Old class
  names kept so every existing page inherits the new shell.
- **Homepage hierarchy.** Full-bleed hero → world map with real pins → four mood chapters →
  featured brief with the month grid → quote band → route rail → field notes (honest empty
  state) → guides → community → what the site is.
- **Chrome.** Dark translucent sticky header, mega panels with a featured card, full-screen mobile
  sheet led by “Find a trip”, five-column footer sitemap including every legal page.
- **Motion.** Reveal-on-scroll guarded by a `js` class so no-JS readers see everything, and
  disabled under `prefers-reduced-motion`.

### Known issues / next

- The contact address (`hello@samuraibike.com`) is a **placeholder**; confirm the mailbox before
  launch or replace it on `/contact/`, `/community/`, `/terms/`, `/privacy/` and `/press/`.
- Legal pages are working drafts and need review in the operator's jurisdiction.
- `/explore/` pins sit at destination centres; at world zoom Girona and Mallorca overlap. Cluster
  by country once there are more places, or open at a continent-level zoom.
- Map tiles are still `tile.openstreetmap.org`, which is development-only. Move to a paid provider
  before launch (open question 6.2 in `docs/sources.md`).
- Community signup is a `mailto:` join while the list is small. Replace with a real provider and
  update `/cookies/` at the same time.

### Verification

- `bun run build` — 44 pages, exit 0.
- New routes built: `/explore/`, `/contact/`, `/community/`, `/work-with-us/`, `/press/`,
  `/terms/`, `/cookies/`; sitemap includes them.
- Browser check on the running dev server: home at 1440 and 390, `/explore/` map with four pins,
  `/cookies/`, `/about/`. Mega-menu markup, footer sitemap and mobile menu present.
- Not checked: every page at every breakpoint, the mega panel against a live hover in all
  browsers, and the legal content against a lawyer.

## 2026-12-06 — Terrain reuse, wiki retirement, route sources

Requested: copy the terrain SVGs from the personal portfolio, add more famous places, fold the
wiki into destinations and routes, add standalone guides (packing, weather), and make the entry
point feel like the first screen of an app.

### What changed

- **Terrain.** Copied all fifteen SVG patterns from `samuraijon.com/images/patterns/`, recoloured
  their two stroke colours to this site's palette, and expanded the rotation from 7 to 20 climbs
  (Alpe d'Huez, Galibier, Tourmalet, Ventoux, Stelvio, Gavia, Mortirolo, Zoncolan, Dolomites,
  Andermatt, Teide, Oiz, Soulor plus the existing Taiwan/Australia set). Terrain is now a fixed
  page-wide watermark at 4.5% instead of a per-band background, inverted to 9% under ink sections.
  Destination pages pin their own terrain.
- **Wiki retired.** `/wiki/` 301-redirects to `/destinations/`; header, footer, community and
  contribute links updated. A–Z is the destinations index; wanted places live on
  `/contribute/#wanted`.
- **Route library.** Routes are grouped under their destination, and a new "Official route
  libraries" section cites five official publishers with licence terms
  (`src/data/officialRoutes.ts`).
- **Guides.** New `what-to-pack` and `weather` guides; guides index rebuilt around before / during
  / after the trip.
- **Entry point.** Homepage opens with three explicit ways in — "I know when", "I know where",
  "I just need the practical stuff" — above the map.

### Known issues / next

- The terrain generator is still not in either repository. The SVGs are attributed data, not
  reproducible assets. Publishing the generator remains the fix.
- Official route distances and names are quoted from the publishers and were checked on
  2026-12-06; re-check before launch.
- No GPX files are hosted yet. The route pages say so, and link to official libraries instead of
  pretending.

### Verification

- `bun run build` — 46 pages, exit 0; `/wiki/` emits a noindex redirect page; sitemap no longer
  lists `/wiki/`.
- All 20 pattern files return 200; page source sets `--topo` on the body and the destination
  prefix pinning resolves (checked `/destinations/taiwan/` → `/patterns/wuling.svg`).
- Browser check: routes page grouped by destination, packing guide, terrain watermark visible
  behind the Taiwan brief.
- Not checked: every guide at mobile widths, the guide-stage layout on a fresh browser session,
  and link rot in the official libraries.

## 2026-12-06 — Baby-blue rebrand, alignment pass, month planner

Requested: replace the green/lime scheme with PMS 279 baby blue and complementary colours, fix
alignment, and add the page types Cycling Destination has (month/weather planner, stays).

### Competitor research

Full teardown in `docs/competitors.md`. Epic Road Rides: Clare Dewey, 2018, 130+ destinations,
category sprawl. Cycling Destination: Sander Kolsloot, Utrecht, 2–10 people, Dutch-first; trip
finder, weather planner, "Approved" stays directory, labelled partners, GPX sharing, Substack.
The monetisation sequence and social plan are in `docs/monetisation.md`.

### What changed

- **Palette.** PMS 279 `#4A7EBB` as the accent, `#2E5F94` for text/CTA contrast, `#9CC8EE` on
  ink, paper `#F4F8FC`, ink `#0A1726`, warm sand `#E8B26A` as the complement. Swept every
  hardcoded green: CSS tokens, vibe colours, map pins, elevation chart, all 20 SVG patterns,
  favicon and theme-color.
- **Alignment.** Fixed the stats/strip first cell sitting 20px inside the section grid; larger
  stat values; single-card month rows no longer stretch to full width (`grid--fill`).
- **Month planner.** `/when/` lists every destination scoring 4+ for each month, with month notes,
  a jump nav and the current month flagged. Linked from Explore, footer and sitemap.
- **Stays.** Destination pages now show a "Where to sleep" block: one card per base with price
  band, bike-storage note and a plain Booking.com search link — explicitly not an affiliate link
  yet. Verified stays still render as a table when the collection is populated.

### Known issues / next

- No affiliate accounts connected. The sequence (Stay22 → Booking via CJ → Amazon) and the exact
  disclosures needed are written down, not implemented.
- Stays are search links, not verified recommendations. Do not present them as "best".
- Social accounts do not exist; cadence and formats are planned only.
- The month planner exposes thin coverage: with four destinations, most months list one place.

### Verification

- `bun run build` — 47 pages, exit 0.
- `/when/` checked in the browser at 1440: stats align to the section grid, current month marked,
  terrain watermark visible in blue.
- Palette sweep confirmed: no `#c8f14a`, `#0f5c45`, `#7d9d8e` or `#DC5A2E` left in src or public.

## 2026-12-06 — Documentation set and first full build

Requested: write down everything learned, build the full site, show the first full build.

### Documentation

Added `README.md` and `docs/README.md` as the front door and index, plus:
`design-system.md` (tokens, type, layout, components, chrome, terrain, motion, rules),
`content-model.md` (all six collections, fields, status system, traps),
`seo.md` (URLs, indexing rules, structured data, internal linking, performance),
`operations.md` (commands, deploy, imports, terrain provenance, troubleshooting table) and
`launch-checklist.md` (blocking items, monetisation, trust surface, technical, distribution).

Also recorded the StatsHunters finding in `importing-rides.md`: the share page is JS-rendered and
must not be scraped; use a GPX export through the existing importer.

### Tooling

- `scripts/check-links.mjs` + `bun run check:links`. Walks every HTML file in `dist/`, resolves
  internal `href`/`src` against the static output (`/x/` → `x/index.html`, `/x` → `x.html` or
  `x/index.html`), skips external/mailto/tel/fragments, and exits non-zero on a break.

### First full build

- `bun run build` — **47 pages, exit 0**.
- `bun run check:links` — **6,704 internal links across 47 pages, 0 broken**.
- Page inventory: home, explore map, month planner, destinations index + 4 briefs, routes index +
  6 routes, climbs index + climbs, 4 vibe collections, 5 guides, reports index, find, plan,
  about, contact, community, work-with-us, press, credits, 5 legal pages, 301 wiki redirect,
  sitemap, RSS, robots, 404.

### Still not done (deliberately)

- Field notes and verified stays are empty. There is no ride behind them yet, and inventing one
  would break the site's only real promise.
- No affiliate or ad accounts are connected.
- No social accounts.
- The terrain generator is still outside the repo.

## 2026-12-06 — Mobile pass at 390px and 768px

Requested: prove the core templates on a phone and fix what is actually broken.

### Method

Measured every core page inside 390px and 768px iframes (real layout, real media queries),
listing elements whose right edge escaped the viewport, then captured each template in the
browser at a 390×844 viewport: home, /explore/, /when/, destination, route, guide, /cookies/.

### Fixed

- **Menu button** was 36px tall; now 44px minimum, with 44px horizontal padding.
- **Month strip** rendered twelve 30px cells with 8px verdicts. At ≤560px it is now a 6×2 grid,
  56px cells at 11.5px, and the score-0/1 text colours were darkened (`#4a5f73` on `#e8f0f8`)
  after the larger type exposed a contrast failure.
- **Month jump links and filter pills** were 36px; now 44px (`min-height`, inline-flex).
- **Explore map** sat under a floating white credit card that covered the bottom of the map at
  390. On ≤860px the map figure is a column: 58svh canvas and the legend/credit in normal flow
  below it. No overlay, no overlap.
- **Section headers** (`h2` + trailing link) now stack at ≤860 instead of squeezing.
- **Tables** step down to 0.86rem and tighter padding at ≤560; the base table measures 364px in a
  358px column and wraps without overflow.
- **Mobile sheet** gets safe-area bottom padding.

### Verified

- No horizontal overflow on any core page at 390 or 768 (`scrollWidth === innerWidth`).
- Menu toggles open → close → open → close, `aria-expanded` follows, body scroll locks and
  unlocks.
- Captures at 390 of home, explore (map + credit), when, destination (infobox, months, base
  table, stays), route, guide, cookies: no clipped or overlapping content.
- `bun run build` 47 pages exit 0; `bun run check:links` 6,704 links, 0 broken.

### Notes

- A dev-only 504 "Outdated Optimize Dep" left Leaflet uninitialised until `node_modules/.vite`
  was cleared and the dev server restarted. Production build was never affected.
- Screenshots freeze CSS animations, and the first capture after a navigation can catch a
  pre-paint frame; blank or faded captures were re-taken before judging them.
- At world zoom on a 390px map, Girona and Mallorca pins sit 6px apart. They are both present and
  clickable, but a cluster treatment is the next improvement, not a defect fixed here.
- No physical device or touch testing; this is Chromium at 390×844.

## 2026-12-06 — Climate charts and font repair

### Added

- `ClimateChart.astro`: one no-JS SVG per station with monthly high/low lines and precipitation
  bars, plus hottest/coolest/wettest facts and the Wikipedia station source. High is solid orange,
  low is dashed teal so the two are distinguishable without colour alone, and bars are blue.
- Full chart in the climate section of each of the four destination briefs, and a compact grid of
  all four at `/when/#climate` under “Temperature and rain, month by month.”
- Station normals stay separate from the modelled riding-weather window on the destination pages;
  the chart footer states the period and that it is not a forecast.

### Fixed

- Chromium rejected the committed Medium and SemiBold WOFF2 files at the font sanitizer, so any
  text at weight 500 or 600 lost its webfont. This image has no system fallback fonts, so every
  `h1` and `h2` collapsed to 0×0 there; Firefox loaded the files, which is why Firefox captures
  looked normal. Regenerated both files from the upstream DINish OFL OTF sources with fontTools;
  all five faces now load in Chromium.
- Compact chart labels scaled to roughly 5px on a 390px screen; axis and month type is enlarged
  below 560px so labels stay readable without changing the desktop chart.

### Verified

- Chromium at 1440 and 390: `h1` height 77px/42px on `/when/`, all 400–700 font faces `loaded`,
  no horizontal overflow, four compact charts and the Taiwan full chart render with visible axis
  and month labels.
- Chromium spot-check of `/`, `/destinations/taiwan/`, `/guides/` and `/about/`: every sampled
  `h1`/`h2` has a non-zero box, no console or page errors, all font weights load.
- Build and link gates are recorded under Final gates below.

### Accessibility and Lighthouse

- Each chart is a `figure` named by its caption, with an `svg role="img"` whose accessible name comes
  from its `<title>` and whose description comes from its `<desc>`. A keyboard-openable
  `<details>` under every chart holds a captioned table of all twelve months of high, low and
  rainfall values, with column and row headers; the compact `/when/` charts and the full
  destination chart use the same markup. Playwright's `ariaSnapshot` shows the figure and image
  name, and after Enter opens the details it exposes the table with its caption, headers and rows.
- Chart axis units were moved entirely into the legend and the redundant zero rain tick was
  removed. This cleared three label collisions found at 320px, and the low line remains dashed
  while high stays solid, so the series do not depend on colour.
- Lighthouse before the accessibility pass: `/when/` mobile 99/98, desktop 100/98; Taiwan mobile
  97/97, desktop 100/97. The 98s were a footer `h4` after an `h2`; the Taiwan 97 was low-contrast
  vibe chips (3.77–3.95:1). Footer group headings are now `h3`, and chip text uses a 75% vibe /
  25% ink mix. SemiBold is preloaded, removing the 0.114 CLS from the webfont swap on Taiwan.
- After the final structure pass: `/when/` mobile 100/100, desktop 100/100; Taiwan mobile 97/100,
  desktop 100/100. Taiwan repeated at 95–97 performance earlier while hero-image LCP moved between
  2.6 and 2.9s; accessibility was 100 in every run, and the final run restored the previous 97.
  `/when/` mobile meets and exceeds the previous 97/100 target.
- The outer card is a `div`; the figure's `figcaption` is its last child and the data `<details>` is
  a sibling inside the card, keeping the HTML content model valid while leaving the table outside
  the figure's accessible name.
- Lighthouse runs with the `#climate` fragment return `NO_LCP` in both mobile and desktop modes,
  before and after these changes. The fragment does not alter the document, so scores above are
  from `/when/`; the fragment runner is the limitation, not a page failure.
- 320 and 390px checks on `/when/` and Taiwan: page overflow 0, zero pairwise SVG text overlaps,
  open data tables fit their cards, and no chart wrapper needs horizontal scrolling.
- Non-chart pages carry no chart markup: `/`, `/guides/`, `/about/` and `/explore/` have zero
  `.climate-chart` nodes, no console/page errors, no overflow at 390 or 1440, and the footer has
  four `h3` groups. Home mobile Lighthouse is 89 performance / 100 accessibility; there is no
  earlier home score to compare, and none of the chart code ships there.

### Final gates

- `bun run build`: 48 pages, exit 0.
- `bun run check:links`: 6,849 internal links, 0 broken; 39 external URLs: 34 ok, 5 restricted
  (marked), 0 dead.

### Ridden bases from the StatsHunters share

`scripts/import-statshunters.mjs` reads the share's own API, decodes the first point of every
outdoor ride and clusters starts into places. It writes `src/data/ridden-bases.json` (69 bases,
4,708 rides, aggregates only) and folds the five existing destinations into `src/data/ridden.json`,
so their pages now show a real ridden strip. `/bases/#ridden-bases` lists every base with its
months and last visit, and says how the clustering works and what it dropped. The home cities are
included as places but pinned to a town centre; the geocode cache is gitignored.
