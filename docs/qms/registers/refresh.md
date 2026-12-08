# REG-20 — Source refresh and discovery register

| | |
|---|---|
| Document | REG-20 |
| Version | 1.1 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-06-08 |

The schedule that keeps the corpus current. Every entry in REG-01 carries a data grade; the
grade fixes how often it must be re-read. The release gate computes the next date from the last
read date and **fails when an active source is overdue**. `bun run qms:refresh` now **fetches
every active source**, records the HTTP result and a content fingerprint in
`docs/qms/registers/source-refresh-state.json`, and prints the worklist without running a
build.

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
5. `qms:refresh` makes one polite GET per active source (redirects followed, 30 s timeout,
   identifying user agent), then writes status, final URL, content type, size, fingerprint,
   outcome and duration to the state file. It never writes a fingerprint for a response it did
   not receive: a blocked source has `fingerprint: null`.
6. A fingerprint is the SHA-256 of normalised visible text for HTML/XML/text, stable JSON for
   JSON, and raw bytes for PDFs. A different fingerprint is `changed`; it is a review signal,
   not an automatic edit.
7. The scheduler is `.github/workflows/qms-refresh.yml`: GitHub Actions, monthly cron
   `17 6 1 * *` (06:17 UTC on the first), which runs the probe, the QMS gate, publishes the
   worklist to the job summary and uploads logs and state. **The repository currently has no
   git remote, deploy config or CI, so this workflow is dormant until it is pushed to a GitHub
   host.** No scheduler can run unattended without a host; this file is the scheduler that fits
   GitHub once the repository has one.

### 3.1 Reported failure classes

These are classifications, not exceptions. The probe keeps going and writes the state.

| Outcome | Meaning | Exit |
|---|---|---|
| `dead` | 404/410 — URL no longer resolves | **1** |
| `error` | DNS, TLS, timeout or transport failure | **1** |
| `blocked` | 401/403/451, or a 200 anti-bot/interstitial page (detected, never hashed as content) | 0 — warning |
| `rate-limited` | 429 | 0 — warning |
| `http-error` | any other 4xx/5xx | 0 — warning |
| `moved` | final URL differs from the registered URL | 0 — warning |
| `changed` | fingerprint differs from the stored one | 0 — warning |
| `baseline` | first fingerprint for this source | 0 |

Overdue reviews still exit 1. A blocked or changed source does not fail the monthly job, but it
appears in the job summary, the artifact and the state file; a dead or unreachable source does.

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
| Q-008 | S-011 now redirects to `ecoviesdegirona.cat`; should the register and Girona citations move to the new operator URL? | 2026-12-08 | resolved — same consortium; register moved to its official `/en/downloads` page | P4, S-011 |
| Q-009 | S-009 returns a 200 anti-bot page to the probe. Is there an accessible official endpoint for the Taiwan route data, or is manual re-reading the only route? | 2026-12-08 | blocked — probe is refused | P6 |

## 6. Records

- **REG-01** — every entry, its grade and the date it was last read.
- **`source-refresh-state.json`** — per-source HTTP status, final URL, fingerprint and outcome; committed so the next run can show drift.
- **Gate output** — next due date, due-soon list and overdue errors.
- **GitHub Actions artifact** — the monthly summary, probe log and gate log (once a host exists).
- **This register** — each sweep and each candidate decision, dated.
- **REG-12** — the verification entry when a refresh changes a published figure.
