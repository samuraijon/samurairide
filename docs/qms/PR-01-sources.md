# PR-01 — Source acquisition and control

| | |
|---|---|
| Document | PR-01 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Records | REG-01 (`src/data/sources.ts`), REG-08 for imports |

## 1. Purpose

Control what counts as evidence, who published it, what its licence allows, and when it was
read — before any of it reaches a page.

## 2. What counts as a source

| Rank | Type | May be cited for |
|---|---|---|
| 1 | The authority itself — tourism board, council, ministry, race organiser, station record | The figures it publishes |
| 2 | Open data and open-licensed files — OSM, NASA, open government portals | Geometry, elevation, inventories |
| 3 | Reputable secondary — Wikipedia/Wikivoyage, guidebooks | Context and transport notes, labelled as secondary |
| 4 | A person's own site, forum, blog, AI output | **Leads only. Never evidence.** |

A beta marketing site is rank 4 even when it is your own. That is why the Échappée import
(REG-08) re-sources every fact.

## 3. Procedure

1. **Find.** Record the URL, the publisher and what the page actually says.
2. **Qualify.** Is this the authority for the figure? If not, find the authority.
3. **Licence.** Read the licence, not the footer's vibe. Record it verbatim.
4. **Access date.** Today's date in ISO form. Never the publication date.
5. **Register.** Add to `src/data/sources.ts` with the next free S-number. Never renumber.
6. **Archive.** For anything that could vanish (a PDF, a timetable), save a copy under
   `.research/archive/` and note the path in the entry's `usedFor`.

## 4. Licence decisions

| Licence | Publish the figure | Host the file | Redraw it |
|---|---|---|---|
| Public domain / CC0 | yes | yes | yes |
| CC BY / CC BY-SA | yes, with attribution | yes, with attribution | yes, share-alike |
| ODbL (OSM) | yes | yes | yes, attribution + share-alike |
| CC BY-NC / NC-SA | yes, cite | **no** | **no** (commercial site) |
| All rights reserved | yes, cite and link | **no** | **no** |
| “Editorial use only” | only with written permission on file | no | no |
| Unknown | treat as all rights reserved | no | no |

The site will carry advertising, so NC is out. That is a decision, not an oversight.

## 5. External provision

Publisher data is externally provided product (ISO 9001 §8.4). We do not audit the publisher;
we record what they said, when, and under what licence — and we tell the reader when a figure
is theirs rather than ours. Where a publisher blocks automated checks (`restricted: true`),
the page must say it was not confirmed from here.

## 6. Retirement

Sources are never deleted. Set `retired: true` and add one line in `usedFor` explaining why.
A page citing a retired source fails the gate until it is re-sourced.

## 7. Records

- REG-01 — every entry, with licence and access date.
- Gate output — the check that every cited URL is registered.
