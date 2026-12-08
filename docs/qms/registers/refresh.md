# REG-20 — Source refresh and discovery register

| | |
|---|---|
| Document | REG-20 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-06-08 |

The schedule that keeps the corpus current. Every entry in REG-01 carries a data grade; the
grade fixes how often it must be re-read. The release gate computes the next date from the last
read date and **fails when an active source is overdue**. `bun run qms:refresh` prints the
worklist without running a build.

## 1. Data grades

| Grade | What it covers | Cadence | Why |
|---|---|---|---|
| **A** | A figure a reader acts on and the publisher revises: signed route catalogues, route distances and ascents, official network lists | monthly | A changed route or closure is a wrong answer, not a stale detail |
| **B** | Supporting or modelled data that moves slowly: OSM/SRTM geometry, climate normals, weather APIs, transfer notes | quarterly | It can drift, but usually not within a month |
| **C** | Archival, licence and context: photo licences, the owner's own beta, an old leaflet kept for reference | annually | The cost of re-reading exceeds the risk of drift |

The machine-readable source of truth is `GRADE_MONTHS` in `src/data/sources.ts` (A = 1 month,
B = 3, C = 12). This table explains the choice; it does not duplicate the dates. A source with
no grade fails the gate.

## 2. What “refresh” means by data family

| Family | Authority record | Grade | The refresh action |
|---|---|---|---|
| Publisher route catalogues and cards | REG-01 official entries (S-003, S-004, S-009, S-011, S-013, S-014) | A | Re-read the publisher page or PDF; compare distance, ascent, grade and route identity. A difference is an NC-A and the card is corrected, not silently overwritten |
| Transfer and orientation notes | S-016 and the base page transfer blocks | B | Check the operator, line, duration and bike rule; update the page and the access note |
| Climate and weather | S-005, S-006, S-017 | B | Re-pull the normals or API window; compare the twelve monthly figures; record the station and period |
| Route and climb geometry | S-001, S-002 and `src/data/route-geometry/` | B | Re-run the geometry build; the 5% gate decides whether a line still ships; no line is edited by hand to fit |
| Photographs and licences | S-008, photo frontmatter, `check-photos.mjs` | C | Re-open the file page; confirm author, licence and attribution; remove the image if the licence changed |
| Leads and own material | S-015, REG-08 | C | Re-check the source; a lead never becomes evidence without a publisher re-source |
| QMS documents | REG-04 | per REG-04 | Annual or six-monthly by document, not by this register |

Geometry and climate are deliberately B, not A: they are expensive to rebuild and change
slowly. Route catalogues are A because that is where a wrong number changes a reader's day.

## 3. Schedule and enforcement

1. The gate reads `accessed` and the grade, adds the cadence, and reports the next date.
2. An active source past its due date is an **error**, not a warning. The fix is to re-read the
   source and update `accessed` — or retire the entry with a reason. Changing the date without
   reading is a false record; the audit samples this.
3. A source due within 30 days is listed but does not block a release.
4. Pending sources are reported but not enforced: no page relies on them yet.
5. There is no cron in this repository. The schedule is automatic; the fetch is a monthly
   human task started with `bun run qms:refresh`. If the site later gets a scheduler, it runs
   that script and the discovery checklist, not an unrecorded crawler.

## 4. Discovery sweep

Run monthly, about 45 minutes, after `qms:refresh`:

- official tourism, council and ministry route catalogues for the five places;
- open-data portals (data.gov.tw, European data portals, regional GIS) for new route or
  elevation datasets;
- OpenStreetMap route relations and cycle-network changes;
- cycling federations, race organisers and tourism boards for new editions;
- one deliberate search outside the current five places, to test the cohort order in plan §13.

A candidate is logged here before it changes anything. Rank it with PR-01 §2 (1 authority,
2 open data, 3 secondary, 4 lead). Only rank 1–2 can become evidence; rank 3 is context; rank 4
stays a lead. Every accepted candidate gets a `pending` REG-01 entry and, if it raises a
product question, a Q-number below.

| Date | Sweep | Candidates found | Decision | Next sweep |
|---|---|---|---|---|
| 2026-12-08 | Baseline established; the first monthly sweep has **not** run | — | — | 2027-01-08 |

## 5. Questions queue

New questions raised by a sweep, a reader or an audit. A question is not a task until it has an
owner and a place in the plan; this table is the holding area, not a second backlog.

| ID | Question | Raised | State | Where it resolves |
|---|---|---|---|---|
| Q-001 | Do the six unpublished Calpe routes (R03–R06, R08, R09) have a waypoint set that routers within 5%? | 2026-12-08 | open | P4, `_rejections.json` |
| Q-002 | Is there a published Calpe climb profile for Coll de Rates or Cumbre del Sol? | 2026-12-08 | blocked — no measured profile found | P2/P4 |
| Q-003 | Does any Calpe publisher release hourly or seasonal traffic counts? | 2026-12-08 | blocked — leaflet has none | P4 |
| Q-004 | Which Girona brochure rides publish both distance and ascent? | 2026-12-08 | open | P4, S-013 |
| Q-005 | Which bases have a verified transfer leg suitable for the access schematic? | 2026-12-08 | open | P5, REG-01 |
| Q-006 | Can the owner export ridden activities from StatsHunters or Strava? | 2026-12-08 | blocked — needs the owner's file | P10 |
| Q-007 | Which new place meets the minimum-data rule first (3 routes, 2 bases, station, transfer)? | 2026-12-08 | open — first sweep | P10 |

## 6. Records

- **REG-01** — every entry, its grade and the date it was last read.
- **Gate output** — next due date, due-soon list and overdue errors.
- **This register** — each sweep and each candidate decision, dated.
- **REG-12** — the verification entry when a refresh changes a published figure.
