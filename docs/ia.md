# Information architecture and design direction

Written 2026-12-06, after reading Epic Road Rides' homepage and sitemap structure, and checking
Cycling Destination.

---

## 1. What the reference sites actually do

### Epic Road Rides

Homepage, top to bottom:

1. Hero statement: “Everything you need to plan your next cycling trip”, with a one-line intro
   and a named author.
2. “Spotlight on” one destination.
3. **Where do you want to ride?** — a filter: content type (destination guides, multi-day
   routes, events, organised trips), country select, Go, and a Map/List toggle.
4. **Get Inspired** — nine category tiles (Inspiration, Organised trips, Multi-day routes,
   Off-road, Leisure, Road rides, Events, Family, Best bike hotels).
5. **Other Useful Stuff** — How to plan, What to pack, Join our community, Contributors.
6. “Hello!” — the team, the mission, a link to Meet the team.
7. Email capture offering a free “top 5 road cycling destinations” guide.
8. Partner logo wall (tourism boards, tour operators) — the commercial engine.
9. Newsletter / buy-us-a-coffee / socials.
10. Legal: terms, privacy, cookie policy, disclosure policy, company number, registered address.

URL patterns: `/destinations/cycling-spain/cycling-in-catalonia-lleida/`,
`/cycling-blog/category/where-to-ride/multi-day-routes/`, `/get-involved/about-us/`,
`/get-involved/join-our-community/`, `/contributors/`, `/terms-of-website-use/`.

**What it does well:** breadth is obvious in ten seconds; the filter makes a big library feel
navigable; a named human and a mission build trust; the partner wall is explicit.

**What it does badly:** the IA is a blog with a filter bolted on. Categories overlap
(Where to ride → Off-road / Leisure / Road rides / Events / Family), URLs are three levels of
taxonomy before you reach a place, the map toggle is a list in disguise, there are no
first-hand field notes, no structured route data, and the homepage is a wall of equally-weighted
tiles — nothing is allowed to be the most important thing.

### Cycling Destination

`cyclingdestination.com` now resolves to a GoDaddy “this domain is for sale” page (checked
2026-12-06). The site that popularised the country + month finder is no longer online at that
address. Two consequences: the interaction pattern is worth keeping, and the niche has a gap
where a well-built site used to be.

### The patterns worth stealing

- A **trip finder** as the primary interaction, not a sidebar.
- **Country-level organisation** for destinations.
- **Explicit partnership** signals (`Work with us`, partner logos, labelled commercial content).
- A **human** behind the site, named, with a mission.
- **Legal furniture** that a real publisher has: terms, privacy, cookies, disclosure.

### The patterns worth beating

- Blog taxonomies pretending to be navigation.
- Ten equal tiles and no hierarchy.
- Filter results that are lists of links, not answers.
- No maps of the actual places (airports, bases, shops, cafés).
- No distinction between “someone wrote this” and “someone rode this”.

---

## 2. samuraibike: the architecture

Three ideas drive it.

1. **Place-first, not post-first.** The unit is a place, not an article. Everything hangs off a
   destination: routes, climbs, bases, field notes, guides.
2. **Map as a first-class surface.** A full-viewport map is a top-level page, not a widget.
3. **Two kinds of truth.** The brief (what to expect, researched) and the field note (what
   happened, ridden). They never blur.

### Sitemap

```
/                          Home
/explore/                  Full-screen map + filters (the front door for browsing)
/destinations/             All places, A–Z
/destinations/[path]/      Place brief: season, bases, routes, beds, access, cost, map
/routes/                   Route library, filterable by vibe
/routes/[slug]/            Route: stats, profile, map, notes
/climbs/                   Climbs index
/climbs/[slug]/            Climb profile
/rides/[vibe]/             Four mood collections (hype, hipster, offbeat, mainstream)
/guides/                   How to plan, logistics, costs
/guides/[slug]/
/reports/                  Field notes: trip reports + base reviews
/reports/[slug]/
/wiki/                     A–Z index + wanted articles
/plan/                     Six-step planning tool with a worked example
/find/                     Trip finder (month + discipline + level)
/credits/                  Photography, terrain, type, data

About
/about/                    Who, why, how we verify
/contact/                  How to reach us
/community/                Join the community (newsletter, corrections, contributions)
/work-with-us/             Partnerships, advertising, sponsored trips — policy first
/press/                    In the news and press kit

Legal
/terms/                    Website terms
/privacy/                  Privacy policy
/cookies/                  Cookie policy + what we actually set
/disclosure/               Affiliate and commercial disclosure
/partner-policy/           Rules for partners
```

### Navigation model

A slim fixed bar, Apple-style: five text items, one accent action.

| Item | Panel contents |
|---|---|
| Explore | Map, all destinations, by vibe, trip finder |
| Routes | Library, climbs, planning tool |
| Field notes | Trip reports, base reviews, contribute |
| Learn | Guides, wiki, how we verify |
| About | About, contact, community, work with us, press |
| **Find a trip** (accent) | — |

Panels are full-width, four columns with a featured card, and open on hover *and* focus. Mobile
is a full-height sheet, not a cramped dropdown.

### Homepage hierarchy

Deliberately unequal — one thing is allowed to dominate.

1. **Full-bleed hero.** One place, one sentence, two actions.
2. **The map.** “Start with where.” An embedded map with real pins, not a picture of a map.
3. **Three ways in.** Riding moods as full-bleed chapters, not nine tiles.
4. **The featured place.** One destination given a magazine spread.
5. **The library.** A horizontal rail of routes with real numbers.
6. **Field notes.** Proof that someone rides this.
7. **Community.** Newsletter + corrections, no dark patterns.
8. **Footer sitemap** — every page reachable in one click, including legal.

### What “better than Epic” means, concretely

| Epic Road Rides | Here |
|---|---|
| Blog categories three levels deep | `/destinations/taiwan/` — one level |
| Filter returns links | Filter returns a recommendation with reasons |
| No map of the place | Map with airport, bases, climbs, shops, cafés |
| “We cycled it” in prose | Dated field notes, separate from the brief |
| Partner logos on the homepage | Partnership policy published before the logos |
| Newsletter popup | A signup that explains exactly what arrives |

---

## 3. Visual direction

The brief: Apple / Tesla / Xiaomi, 2027, not a CMS.

**Principles**

1. **One idea per screen.** Full-viewport sections, generous negative space, no dense bands.
2. **Type does the work.** Display sizes up to ~9vw, tracking tight (-0.04em), body 17–18px at
   1.6. One family (DINish), five weights, no decoration.
3. **Photography full-bleed, never boxed** inside a border on the hero.
4. **One accent.** Electric lime `#C8F14A` on ink, forest `#0F5C45` for links on paper. The
   four-stop glow is retired — gradients date fast.
5. **Motion is a hint, not a performance.** 200–400ms, ease-out, reveal-on-scroll, honour
   `prefers-reduced-motion`.
6. **Chrome recedes.** Translucent header, hairline rules, no drop shadows on text blocks.

**Palette**

| Token | Value | Use |
|---|---|---|
| Ink | `#0A0A0B` | Dark sections, text |
| Paper | `#F5F5F7` | Page background |
| White | `#FFFFFF` | Cards, panels |
| Muted | `#6E6E73` | Secondary text |
| Line | `#D8D8DE` | Hairlines |
| Accent | `#C8F14A` | Primary action, small highlights |
| Forest | `#0F5C45` | Links, quiet emphasis |
| Terrain | `#7D9D8E` at 6–10% | Background contours only |

**Type scale**

| Role | Size |
|---|---|
| Display | `clamp(3rem, 9vw, 8rem)` |
| H1 | `clamp(2.4rem, 5.5vw, 4.5rem)` |
| H2 | `clamp(1.7rem, 3vw, 2.75rem)` |
| H3 | `1.15rem` |
| Body | `1.0625rem` |
| Caption | `0.75rem`, tracked |

---

## 4. Build order

1. Design tokens + global CSS rewrite (same class contract, new look).
2. Header with mega-menu, footer sitemap.
3. Homepage.
4. Explore map page.
5. Company pages: about, contact, community, work-with-us, press.
6. Legal: terms, cookies; restyle privacy, disclosure, partner policy.
7. Verify every route, contrast, mobile widths, reduced motion.

---

## 5. Revision — 2026-12-06 (after the first build)

The first build produced a wiki that duplicated the destinations index. It has been retired.

- `/wiki/` now 301-redirects to `/destinations/`. The A–Z lives in the destinations index; the
  "wanted" list lives on `/contribute/#wanted`.
- Guides are organised by trip stage — **before**, **on the road**, **after** — instead of by CMS
  category.
- `/routes/` groups routes under the destination they belong to, and carries the official route
  libraries (Taiwan Bike, data.gov.tw, Spain by Bike, Vies Verdes, Consell de Mallorca) with
  publisher and licence.
- Terrain is now a page-wide watermark on every page, pinned to the destination's own contours
  where one exists (Taiwan → Wuling, Mallorca → Sa Calobra, Girona → Rocacorba, Queensland →
  Coot-tha) and seeded by path elsewhere.

The three questions the site is now built around: **where** (destinations, map), **what to ride**
(routes, climbs), **what you need** (before, during, after).

---

## 6. Destination brief contract (7 December 2026)

One page per place, built to answer one sentence: *“Should I go to this place, in this month,
from this base, at my level and budget — and what will I actually ride?”* Nine blocks, in this
order. Anything that does not help answer that sentence does not go on the page.

| # | Block | The answer it gives |
|---|---|---|
| 1 | Verdict strip | Month score, the three-month window, level, daily cost band, airport, one line of character |
| 2 | Year ribbon | Twelve months on one shared scale, with the basis line (station record, modelled riding days, editorial note) |
| 3 | Bases (2–4) | Why this town, price band, bike storage, link to the base page |
| 4 | What you would ride | Three or more route cards and two or more climbs, each sourced. If none exist, a named empty state — never a blank grid |
| 5 | Access | Airport, then the transfer block: operator, line, duration, bike rule, link, checked date |
| 6 | Cost | Range plus the seven assumptions (see below) |
| 7 | Events | Only events in or near the chosen window, with date status and organiser link |
| 8 | Proof | Field notes if they exist; if not, an explicit “no field note yet” and what *is* verified |
| 9 | Sources | Publisher list, checked date, correction link |

**Acceptance.** A reader can name the base and the first ride without leaving the page. Every
number is either sourced or labelled a model — no third category. No block renders empty; absence
is stated in words. Verdict strip and year ribbon are above the fold at 390 px. The page still
answers with JavaScript off. No trip planner, reviews, stays table, GPX download or event fees.

**Route card standard.** Title as the publisher names it; named start plus coordinates; distance
and ascent with attribution; surface (unknown stated, not guessed); who it suits in rider
language; character only if ridden or publisher-described; traffic or safety caveat only if
sourced; climbs linked so the numbers reconcile; source (publisher, URL, official or not); checked
date; GPX status (hosted with licence / linked / none — never “coming soon”); and one line on what
the card cannot tell you. A card built only from a publisher PDF may claim distance, ascent, start
and the publisher's grade — nothing about surface quality, traffic, scenery or whether the road is
open.

**Cost assumptions.** Checked date; currency and FX date; season; nights and trip length;
occupancy; inclusions; exclusions. All seven, or the block becomes a checklist rather than bars.
`/compare/` may only compare two places whose seven fields match.

**Climb geometry gate.** Before a profile ships: endpoints within 500 m of the named place;
computed length within ±5% of the sourced length; computed summit within ±20 m; ascent ÷ length
consistent with the stated average to 0.5 points; no `footway`/`steps`/`path`/`cycleway` segments.
Profiles are labelled “modelled from OpenStreetMap and SRTM — indicative”; the page's stated stats
stay the publisher's. A climb that fails keeps its text and gets no profile.

## 7. The page spine (7 December 2026)

Every destination brief uses the same twelve sections, in the same order, numbered in the left
margin with a section rail on wide screens. A section is either written or explicitly absent; it
is never silently dropped.

| # | Section | Holds |
|---|---|---|
| 01 | Title + kicker | Place · region · country |
| 02 | Standfirst | One sentence: what the page is and what it is for (25 words) |
| 03 | Dateline | Published, last checked, ridden or not; reading time; contents |
| 04 | The hook | Why this place, why now, what is surprising |
| 05 | Why go | Best for / avoid if, then the brief's prose |
| 06 | What this answers | The three planning questions, answered on the page |
| 07 | First-hand | Ridden notes, or a named "not ridden yet" panel |
| 08 | The plan | Months, bases, routes, climbs, access, cost, events, map, stays, guides |
| 09 | What we found | What the numbers say; no past tense unless ridden |
| 10 | The honest part | Limits and who it is not for (≥150 words) |
| 11 | Verdict | A decision and the condition that flips it (≤60 words) |
| 12 | References | REG-01 ids, numbered, licensed and dated |

Base pages keep the eleven-block dossier from §3.2 of the plan, numbered 01–11: verdict,
months, rides from this base, climbs in reach, beds, access, costs, events, map, field notes,
sources. When a block cannot be answered from data we hold, it says that in words.

Implementation: `DossierNav.astro` (dateline, contents, rail), `DossierSection.astro` (number
and rule), `References.astro` (REG-01 only), `RouteGlyph.astro` (line and profile from committed
geometry). Schema fields `standfirst`, `hook`, `honest`, `verdict`, `publishedAt`, `checkedAt`,
`riddenAt` and `references` live on the destination; `startBase` lives on the route.
