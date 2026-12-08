# PR-01 — Source acquisition and control

| | |
|---|---|
| Document | PR-01 |
| Version | 1.2 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-12-07 |
| Records | REG-01 (`src/data/sources.ts`), REG-08 for imports, REG-20 for refresh and discovery |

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

## 7. Refresh cadence

Every source carries a data grade, and the grade sets its review interval: **A** monthly,
**B** quarterly, **C** annually (REG-20 §1). The next date is computed from `accessed` plus the
cadence; it is not typed into a second table.

- `bun run qms:refresh` fetches every active source, writes `docs/qms/registers/source-refresh-state.json` with its HTTP status, final URL, content fingerprint and outcome, and prints the worklist: ID, grade, last read, next due, days left.
- It classifies `dead`, `blocked`, `rate-limited`, `http-error`, `error`, `moved`, `changed` and `baseline` without throwing. A blocked response has no fingerprint; the probe never hashes a rejection page as content. Dead or unreachable sources exit 1; blocked, moved and changed sources are warnings in the summary and state.
- `bun run qms:check` **fails** when an active source is past its due date. The only valid fixes
  are to re-read it and update `accessed`, or to retire it with a reason.
- A source due within 30 days is reported, not blocking. Pending sources are reported but not
  enforced until a page relies on them.
- Moving `accessed` without reading the source is a false record and is treated as an NC-A.
- The monthly scheduler is `.github/workflows/qms-refresh.yml`. It runs the probe and the gate,
  publishes the worklist, and commits the state file. It is dormant until this repository has a
  GitHub remote; no host exists today.

## 8. Discovery

Once a month, after the refresh worklist, run the sweep in REG-20 §4: official catalogues,
open-data portals, OSM route changes, federations and one place outside the current five. Log
every candidate with its PR-01 rank and decision before it touches the register. Accepted
candidates enter REG-01 as `pending`; a question they raise goes in REG-20 §5, not into a page.
No lead becomes evidence without a publisher re-source.

## 9. Records

- REG-01 — every entry, with licence, grade and access date.
- REG-20 — the schedule, each discovery sweep, candidates and the questions queue.
- `source-refresh-state.json` — the machine-readable result of the latest probe.
- Gate output — the check that every cited URL is registered and every source is current.
