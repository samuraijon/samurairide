# SEO

The site is a static build with clean, readable URLs and one canonical host. This document is the
contract for anything that touches indexing.

## URLs

```
/                                   Home
/explore/                           Map
/when/                              Month planner
/destinations/                      Index
/destinations/<path>/               One place, flat: /destinations/taiwan/
/routes/                            Library, grouped by destination
/routes/<slug>/                     One route
/climbs/  /climbs/<slug>/
/rides/<vibe>/                      hype | hipster | offbeat | mainstream
/guides/  /guides/<slug>/
/reports/  /reports/<slug>/
/find/                              Trip finder (noindex)
/plan/
/about/ /contact/ /community/ /work-with-us/ /press/
/terms/ /privacy/ /cookies/ /disclosure/ /partner-policy/
/credits/
```

Trailing slash on every page. No dates, no `/blog/`, no category taxonomy. A place lives at one
URL for its whole life.

## Canonicals and meta

`Base.astro` sets, on every page:

- `<title>`, `<meta name="description">`, canonical (`new URL(Astro.url.pathname, Astro.site)`).
- Open Graph `type`, `title`, `description`, `url`, `site_name`; Twitter `summary`.
- `theme-color` `#0a1726`, RSS alternate link, favicon.
- JSON-LD supplied per page.

`Astro.site` is currently `https://samuraibike.com` in `astro.config.mjs`. Change it in one place
before launch; every canonical and sitemap URL follows.

## Indexing rules

| Page | Indexed | Why |
|---|---|---|
| Destinations with `status: live` | Yes | Verified |
| Destinations with `status: writing` | Yes, with a banner | Labelled work in progress |
| Destinations with `noindex: true` | No | Draft research |
| Routes/climbs of a noindexed destination | No | Inherit the parent's flag |
| `/find/` | No | A tool, not a landing page |
| `/reports/` entries with `draft: true` | No | Unpublished field notes |
| Legal, company, credits | Yes | Trust surface |

The sitemap is generated in `src/pages/sitemap.xml.ts`. It includes the static page list plus only
indexable destinations, routes, climbs, guides and published field notes. **Adding a page means
adding it to `STATIC_PAGES`**, otherwise it will not be submitted.

`robots.txt` allows everything and points at the sitemap.

## Structured data

- Home: `WebSite` + `BreadcrumbList`.
- Destinations, routes, guides, reports: `Article` (via `articleLd`) + `BreadcrumbList`.
- Everything else: `BreadcrumbList`.

Not yet implemented, and worth adding once content justifies it: `TouristDestination` for
destinations, `SportsActivityLocation` for stays, `FAQPage` for the packing guide, `ItemList` for
route collections. Do not add `Review`/`AggregateRating` markup for editorial scores — Google
treats self-serving review markup strictly, and these are not user reviews.

## Internal linking

The hierarchy is a hub-and-spoke, not a blog:

- `/destinations/` links every brief; each brief links its routes, climbs, guides, field notes and
  stays.
- `/routes/` groups by destination and links back to each brief.
- `/when/` and `/find/` cross-link places by month and constraints.
- Footer exposes every top-level page plus legal in one click.
- Mega-menu panels carry the same links with context, not a duplicate of the footer.

Every page should be reachable within two clicks of the homepage.

## Content rules that affect search

- One `<h1>` per page, containing the place or the question.
- Descriptions are written, not generated; 140–160 characters.
- Images have descriptive `alt`; decorative patterns are `aria-hidden`.
- Draft pages are `noindex, follow` so links still pass through.
- No keyword-stuffed titles; the pattern is `Thing — benefit | samuraibike`.

## Performance

- Static HTML, one CSS file, no client framework. JS is limited to the map, filters, menu and
  reveal observer.
- Leaflet CSS/JS load only where a map renders.
- Card images are `loading="lazy"`; the hero is `fetchpriority="high"`.
- Terrain SVGs are 100–200 KB each and three rotate per page; gzip/brotli makes them small. If
  Core Web Vitals suffer, reduce to one pattern per page before optimising anything else.

## Checks

```bash
bun run build
bun run check:links     # every internal href/src resolves
```

Manual, monthly: `site:samuraibike.com` for stray noindex pages; Search Console coverage; sitemap
fetch; a crawl with JS disabled to confirm content is in the HTML.
