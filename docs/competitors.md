# The competition, and where this site beats them

Checked 6 December 2026. Names and structures are from the sites' own about pages and public
profiles; no LinkedIn scraping beyond what is publicly visible in search results.

## Epic Road Rides

**Who:** Clare Dewey, founded 2018, UK-based, small team plus contributors.

**What it is:** a cycling-holiday blog with a destination library. Reported 130+ destinations,
plus inspiration, multi-day routes, events, planning and packing. Known for detailed,
first-hand, opinion-led guides and a partner wall of tourism boards and operators.

**Structure:** homepage (hero → spotlight → four-control trip finder → nine category tiles →
"Other Useful Stuff" → team → email capture → partners → legal), `/destinations/<country>/<place>/`,
`/cycling-blog/category/...` for everything editorial, `/get-involved/` for about/community.

**Strengths:** enormous coverage; a named human; genuine first-hand authority; partner
relationships; a clean, trustworthy editorial voice.

**Weaknesses:** taxonomy sprawl (three levels before a place), nine equally-weighted tiles so
nothing is prioritised, map toggle is a list, no structured stats per route, no separation
between researched briefs and ridden reports, and a homepage that is a wall of links.

## Cycling Destination

**Who:** Sander Kolsloot, founder and editor-in-chief, Utrecht, 2–10 people. Dutch-first, with an
English edition. Contributors include named riders (Ruth Koops, the Mountain High Chasers, Dennis
Knuist, Stijn Pappot).

**What it is:** inspiration plus practical trip planning for road and gravel riders from the
Netherlands. Not a blog with a filter — it has a **trip finder** (country + month), a
**weather planner** ("good cycling weather in December"), a **stays directory** of
cycling-friendly accommodation they say they have tested, partner-labelled destination content,
GPX sharing and a Substack newsletter.

**Structure:** `/bestemmingen/<country>/<region>/<place>/`, `/verhalen/` (stories) as a CMS feed,
`/beklimmingen/` (climbs), `/bikepacking/`, `/gravel/`, `/overnachten/` (stays),
`/partner/<name>/`, `/over-ons/`, `/community/`, `/wanneer-gaan/`.

**Strengths:** the weather planner is a genuinely useful product; stays are a commercial and
editorial asset; partners are labelled and integrated; a real human and contributors; strong
Dutch-market focus.

**Weaknesses:** Dutch-first limits reach; story-feed homepage ages quickly; destination pages mix
inspiration, commerce and logistics without a clear hierarchy; geometry is text and images rather
than maps; no structured, comparable scoring beyond prose.

## What we have copied (deliberately)

- A month planner (`/when/`) built from the same month scores as the briefs.
- A stays section on every destination, with price bands and bike-storage notes.
- Labelled partnerships and a public partner policy.
- A named human on the about page.

## Where this site is already better

| Them | Us |
|---|---|
| Blog feed as the homepage | A map, three explicit entry points, and a chosen featured place |
| Category taxonomy three levels deep | `/destinations/taiwan/` |
| Prose only | Structured stats, month scores, elevation profiles, real maps |
| "We rode it" in marketing copy | Separate, dated field notes; briefs carry a visible status |
| 130 destinations of varying depth | Four briefs with an explicit verification state |
| No comparison | Month scoring across places, on a shared scale |

## The gap to close

1. **Coverage.** Four places is not a library. The next ten should be chosen for search demand and
   ridability, not sentiment.
2. **Stays.** Their "Approved" directory is a moat. Ours is a schema and an honest empty state.
3. **Events.** Neither site does this well. A calendar of sportives and gran fondos is a
   defensible page type.
4. **Language.** Dutch-first is their advantage; English-first is ours. A second language is a
   later decision, not a launch one.
5. **Distribution.** They have a newsletter and social accounts. We have neither live.

## Live audit, 6 December 2026

The current page-by-page audit of the live competitors — and the comparison with this site — is in
[`audit-2026-12-06.md`](audit-2026-12-06.md). It records what was built from the findings:
`/compare/`, `/events/`, `/start-here/`, `/search/` and the navigation changes.

The complete location inventory and the match/beat/trail verdict are in
[`destination-benchmark.md`](destination-benchmark.md): 137 Epic Road Rides pages, 151 English
Cycling Destination pages, and the official-source atlas behind the expansion shortlist.
