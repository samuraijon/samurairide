# Launch checklist

Nothing here is done unless it is checked off in the repo, not in someone's head. Every open
item names its blocker; a tick carries the evidence that closed it.

## Blocking — the site should not go public without these

- [ ] **Domain.** Confirm `samuraibike.com` (or the real domain) and set `site` in
      `astro.config.mjs`. — **Blocker:** the operator must confirm the real domain; it is a
      business decision, not repo truth.
- [ ] **Mailbox.** `hello@samuraibike.com` is a placeholder used on contact, community, press,
      privacy and terms. — **Blocker:** the operator must create and monitor the mailbox.
- [ ] **Legal review.** Terms, privacy, cookies, disclosure and partner policy are working
      drafts. — **Blocker:** a lawyer in the operator's jurisdiction, plus the legal entity and
      address.
- [x] **Map tiles.** Basemap is OpenFreeMap's free, keyless public vector-tile instance (Positron
      style; MIT software, ODbL data), rendered by MapLibre GL inside Leaflet. — No account, key or
      paid plan; self-host the OpenFreeMap stack if traffic outgrows the donations-funded instance.
- [ ] **Content licence.** Decide the text licence (proposal: CC BY-SA 4.0). — **Blocker:** the
      owner's decision; the site now says it is proposed, not final.
- [ ] **Remove the draft banner status honestly.** Every destination is `status: draft`. —
      **Blocker:** ground-truth verification and the owner's sign-off to flip any page to live.

## Monetisation

- [ ] Apply to **Stay22**, add the script once, label hotel links, update `/cookies/` and
      `/disclosure/` together. — **Blocker:** affiliate application and approval.
- [ ] Apply to **Booking.com via CJ** once the stays directory has verified entries. —
      **Blocker:** affiliate approval, plus verified stays (below).
- [ ] Amazon Associates for the packing guide (low priority). — **Blocker:** affiliate signup and
      approval.
- [ ] Decide on AdSense. If yes: consent manager first, then ads. — **Blocker:** the owner's
      monetisation decision and an ad account.
- [x] Confirm no affiliate link exists inside a field note — no field note is published yet, and
      no affiliate URL exists anywhere in `src/content/` (checked 2026-12-06).

## Trust surface

- [ ] `/about/` names a human, with a photo and a location. — **Blocker:** the owner must supply
      the photo and the location to publish.
- [ ] `/contact/` reaches a monitored inbox. — **Blocker:** the mailbox above.
- [x] `/press/` has a boilerplate, six key facts and an image licence note (checked 2026-12-06).
      The stale “labelled affiliates” fact is gone, and the page no longer claims the text licence
      is already final.
- [x] `/credits/` lists every photo with author, licence and source — generated from content
      frontmatter, 14 photos for 14 files, mirrored in `CREDITS.md`. The twenty terrain patterns
      are credited as a set with SRTM/OSM provenance (checked 2026-12-06).
- [x] `/disclosure/` and `/partner-policy/` are linked from the footer and the homepage (checked
      2026-12-06; the homepage funding paragraph links both).
- [x] A real "last checked" date appears — every destination source block says “Checked
      2026-12-06”.

## Technical

- [x] `bun run build` — 0 errors (65 pages, 2026-12-06).
- [x] `bun run check:links` — 0 broken internal links (10,900 links, 2026-12-06); 43 external
      discovery URLs, 36 ok, 6 restricted and all 6 marked, 1 rate-limited, 0 dead (2026-12-06).
      The reverse-seasonality hub is checked too: 12/12 month pages present, linked from the index
      and linking the other eleven months.
- [x] 404 page reachable and useful (returns 404, links back into the site; checked 2026-12-06).
- [x] `/kit/` kit planner reads Open-Meteo hourly forecasts (keyless, CC BY 4.0), credits the
      provider on `/credits/` and `/cookies/`, and falls back to station climate when the request
      fails (checked 2026-12-07).
- [ ] **Open-Meteo commercial plan.** The free forecast endpoint is non-commercial; the site may
      carry ads. — **Blocker:** if AdSense or any paid inventory is enabled, subscribe to the paid
      API or move to a provider whose terms allow it.
- [x] `/sitemap.xml` (40 URLs), `/rss.xml` (12 items) and `/robots.txt` (points at the sitemap)
      respond correctly from the built output and the dev server (2026-12-06).
- [ ] The same three respond correctly on the production host. — **Blocker:** a deployment and
      the confirmed production origin.
- [ ] Canonical host enforced (apex/www redirect). — **Blocker:** DNS/host configuration after the
      domain is confirmed.
- [x] OG image exists (1200×630) and is referenced with absolute URLs on every content page
      (checked 2026-12-06).
- [ ] Live social card renders in the Facebook/Twitter debuggers. — **Blocker:** the production
      origin, plus access to the debuggers.
- [x] Lighthouse: performance **97**, accessibility **100** on `/destinations/taiwan/` at mobile
      width. Lighthouse 12.8.2 against the built preview, Playwright Chromium 1187, mobile
      emulation, 2026-12-06. The only remaining advisory is `image-delivery` (≈86 KiB potential
      from a retina-sized WebP), which does not lower the category score.
- [x] Keyboard-only pass: menu panels, mobile sheet, filters, map skip — checked 2026-12-06 in
      Chromium 1187 **and** Firefox 1490 at 1440 and 390. “Skip the map” is reachable by Tab,
      Enter moves focus to `#site-footer`, and the next Tab is a footer link, not a Leaflet
      control (3 map controls bypassed). Mega panels open with Enter and close with Escape; the
      mobile sheet opens and closes; route filters toggle and hide 5 of 7 cards. No differences
      between engines.
- [x] `prefers-reduced-motion` honoured — with reduced motion emulated, reveal sections compute
      to opacity 1 and no transform. Fixed 2026-12-06: the media query lost to
      `html.js [data-reveal]` on specificity, leaving sections invisible for reduced-motion
      readers until they scrolled.
- [x] No console errors on home, explore, destination, when and guides — zero console or page
      errors in Chromium 1187 and Firefox 1490 at 1440 (2026-12-06).

## Analytics and consent

- [ ] Choose a cookieless analytics tool (or none). — **Blocker:** the owner's decision.
- [ ] If analytics is added, update `/cookies/` before deploying. — **Blocker:** depends on the
      analytics decision above.
- [ ] If ads or affiliate scripts are added, a consent banner is mandatory in the UK/EU. —
      **Blocker:** depends on the monetisation decisions above.

## Distribution

- [ ] Newsletter on a real provider (Buttondown or Substack), double opt-in. — **Blocker:** a
      provider account and the owner's list setup.
- [ ] Social handles reserved. — **Blocker:** the owner must create the accounts.
- [ ] First three posts planned. — **Blocker:** editorial work and the owner's publishing
      decision.

## Content

- [ ] At least one destination verified end to end, with a date. — **Blocker:** ground-truth
      checking on the ground; cannot be manufactured from the repo.
- [ ] At least one field note with a real ride behind it. — **Blocker:** the owner must ride and
      write it.
- [x] Stays: no base has three verified options, and every destination carries the honest empty
      state (“No hotel has been verified for … yet”) rather than invented picks (checked
      2026-12-06).
- [x] Official route library links re-checked (2026-12-06): 39 external discovery URLs, 34 ok,
      5 restricted by the publisher and marked as such, 0 dead.

## After launch

- [ ] Search Console + Bing Webmaster verified; sitemap submitted. — **Blocker:** the production
      domain and owner accounts.
- [ ] Uptime monitor on the homepage. — **Blocker:** a monitoring account after deployment.
- [ ] Monthly: check broken external links, re-verify prices and opening hours, update the build
      log. — **Blocker:** an ongoing operator task once the site is live.
