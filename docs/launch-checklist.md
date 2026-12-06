# Launch checklist

Nothing here is done unless it is checked off in the repo, not in someone's head.

## Blocking — the site should not go public without these

- [ ] **Domain.** Confirm `samuraibike.com` (or the real domain) and set `site` in
      `astro.config.mjs`. Every canonical, sitemap URL and RSS link depends on it.
- [ ] **Mailbox.** `hello@samuraibike.com` is currently a placeholder used on contact, community,
      press, privacy and terms. Create it or change the address everywhere.
- [ ] **Legal review.** Terms, privacy, cookies, disclosure and partner policy are working drafts.
      They need review in the operator's jurisdiction, plus a named legal entity and address in
      the footer if the site is commercial.
- [ ] **Map tiles.** `tile.openstreetmap.org` is for development only. Move to a paid provider
      (MapTiler, Stadia, Thunderforest) and update the attribution.
- [ ] **Content licence.** Decide the text licence (proposal: CC BY-SA 4.0). It is referenced in
      the terms and the contribute page and is not yet final.
- [ ] **Remove the draft banner status honestly.** Every destination is `status: draft` today.
      Do not flip a page to `live` without a real check and date.

## Monetisation

- [ ] Apply to **Stay22**, add the script once, label the hotel links, update `/cookies/` and
      `/disclosure/` in the same commit.
- [ ] Apply to **Booking.com via CJ** only when the stays directory has verified entries.
- [ ] Amazon Associates for the packing guide (low priority; one-day cookie).
- [ ] Decide on AdSense. If yes: consent manager first, then ads; never inside the reading column.
- [ ] Confirm no affiliate link exists inside a field note.

## Trust surface

- [ ] `/about/` names a human, with a photo and a location.
- [ ] `/contact/` reaches a monitored inbox.
- [ ] `/press/` has a boilerplate, facts and an image licence note.
- [ ] `/credits/` lists every photo with author, licence and source; every terrain pattern with
      data provenance.
- [ ] `/disclosure/` and `/partner-policy/` are linked from the footer and the homepage.
- [ ] A real "last checked" date appears on at least one page.

## Technical

- [ ] `bun run build` — 0 errors.
- [ ] `bun run check:links` — 0 broken internal links.
- [ ] 404 page reachable and useful.
- [ ] `/sitemap.xml`, `/rss.xml`, `/robots.txt` respond correctly on the production host.
- [ ] Canonical host enforced (one of apex/www redirects to the other).
- [ ] OG image exists (1200×630) and is referenced; Twitter card renders.
- [ ] Lighthouse: performance and accessibility ≥ 90 on a destination page at mobile width.
- [ ] Keyboard-only pass: menu panels, mobile sheet, filters, map skip.
- [ ] `prefers-reduced-motion` honoured.
- [ ] No console errors on home, explore, destination, when and guides.

## Analytics and consent

- [ ] Choose a cookieless analytics tool (or none).
- [ ] If analytics is added, update `/cookies/` before deploying.
- [ ] If ads or affiliate scripts are added, a consent banner is mandatory in the UK/EU; test
      that refusing consent does not break the site.

## Distribution

- [ ] Newsletter on a real provider (Buttondown or Substack), double opt-in, one email a month.
- [ ] Social handles reserved even if unused (Instagram first, then YouTube).
- [ ] First three posts planned: one destination, one field note, one practical guide.

## Content

- [ ] At least one destination verified end to end, with a date.
- [ ] At least one field note with a real ride behind it.
- [ ] Stays: at least one base with three verified options, or leave the honest empty state.
- [ ] Official route library links re-checked (they rot).

## After launch

- [ ] Search Console + Bing Webmaster verified; sitemap submitted.
- [ ] Uptime monitor on the homepage.
- [ ] Monthly: check broken external links, re-verify prices and opening hours on live briefs,
      and update the build log.
