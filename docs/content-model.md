# Content model

Six collections, defined in `src/content.config.ts` with Zod. Content is Markdown in
`src/content/<collection>/`, one file per entry, with the filename as the slug.

## Status system

Every destination carries one of:

| Status | Meaning | Indexed? |
|---|---|---|
| `draft` | Research only. Figures approximate. | No (`noindex`) |
| `writing` | Month grid and bases written; routes/stays being checked. | Yes, labelled |
| `live` | Ridden or driven, dated. | Yes |

A destination's `noindex` flag also decides whether its routes and climbs enter the sitemap.
`verifiedAt: null` renders the draft banner; a date renders "Verified <date>".

`reviews` use a separate `draft: true` flag and never affect indexing of the destination.

## Destinations

```yaml
title: Taiwan
path: taiwan                 # URL: /destinations/taiwan/
country: Taiwan
region: East Asia            # optional
summary: One-paragraph answer to "should I go?"
headline: The hook, used on cards
bestFor: [ ... ]
avoidIf: [ ... ]
disciplines: [road, gravel]  # road | gravel | mtb | family
levels: [intermediate, advanced]
monthScores: [3,3,5,5,4,2,0,0,2,5,5,4]   # exactly 12, January first
monthNotes:
  '3': Why March is the best month.
bases:
  - name: Taipei
    why: ...
    priceBand: €60–120 / night
    bikeStorage: Ask at check-in...
airports:
  - { name: Taiwan Taoyuan, code: TPE, transfer: 40–50 min by MRT }
dailyCost: { low: 55, high: 110, currency: EUR, basis: Room, meals, coffee }
flightRegion: asia
vibes: [hype, offbeat]
map:
  center: [23.9, 121.0]
  zoom: 7
  places:
    - { type: base, name: Taipei, lat: 25.033, lng: 121.5654, note: ... }
  line: [[25.0, 121.5], [24.1, 121.2]]   # indicative only
photo: { src, alt, location, author, licence, licenceUrl, source }
status: draft
noindex: true
verifiedAt: null
```

**Rules:** month scores are an editorial judgement, explained in `monthNotes`. Distances and
transfers must come from a source or be marked approximate. `bases` should be places you would
actually sleep, not every town on the map.

## Routes

`title, destination (id), summary, distanceKm, ascentM, surface (road|gravel|mixed),
difficulty 1–5, startPoint, approx, profile[], gpx?, highlights[], vibes[], map?, photo?,
verifiedAt`.

`profile` is an array of elevations for the illustrative chart. `map.line` is a dashed indicative
polyline, explicitly **not** navigation. A GPX is only hosted after the route has been ridden.

## Climbs

`title, destination, summary, lengthKm, avgGrade, maxGrade?, summitM, approx, photo?,
verifiedAt`. Same honesty rules: gradients are rounded and labelled approximate until checked.

## Guides

`title, summary, category (planning|logistics|cost|packing|gear), destination?, photo?,
updatedAt`. Guides are standalone and are grouped on `/guides/` by trip stage: before, on the
road, after.

## Field notes (`reviews`)

`title, destination, kind (trip|base), base?, summary, riddenAt, days?, distanceKm?, rating?,
author, photo?, draft`.

Only publish with a real date and real numbers. Ratings are the author's opinion and are optional.
Never mix affiliate links into a field note.

## Stays

`name, destination, type (hotel|apartment|guesthouse|hostel|campsite), priceBand,
bikeStorage, workshop, affiliateUrl?, note, verifiedAt`.

Only entries checked for bike storage belong here. An empty collection renders the honest
"not verified yet" block with plain Booking search links instead of a fabricated table.

## Adding content

1. Create the Markdown file with frontmatter matching the schema.
2. Put the body copy below the frontmatter. Destinations use H2 sections
   (Why ride here / What to expect / The honest downsides / How to shape a week).
3. Set `status` and `noindex` honestly. Draft pages are excluded from the sitemap automatically.
4. Run `bun run build` and `bun run check:links`.
5. If the page is a destination, add one photo with full attribution — the build will fail on a
   missing licence URL.

## The traps

- **Unquoted YAML dates** parse as `Date` objects. Use the `isoDate` helper (already applied) or
  quote them.
- **Deleting a content file does not clear Astro's cache.** Stale pages can persist from
  `node_modules/.astro/data-store.json`; delete that store when a page refuses to disappear.
- **Empty collections throw on glob.** Use the safe getters in `src/lib/content.ts`.
