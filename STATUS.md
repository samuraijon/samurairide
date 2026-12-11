# STATUS — Samurai Ride rewrite

**Brief:** v23 (11 Dec 2026). **Audit:** AUD-005 (11 Dec 2026), logged in `qms/records/`.
**Last updated:** 11 December 2026. **HEAD at last update:** run `git rev-parse --short HEAD`; never quote a commit without reading it first.

## Working protocol (MIN-5, MIN-6)

1. Ask, **stop**, wait for the owner's yes **in a later message** before any change outside the repo files: visibility, default branch, deploy keys, DNS, hosting.
2. Pushing to `handbook/main` after a phase is normal work (brief rule 9). Pushing to `main` is not.
3. Read `git rev-parse HEAD` immediately before writing a report. A stale commit is a finding.
4. No summary until a phase's checks pass. Give a count and a next step, not "in progress".
5. Save state here before the context fills.

## Phase 0 — clean, restructure, audit cycle

| Item | State | Evidence |
|---|---|---|
| AUD-005 findings and CAPAs logged | done | `qms/records/audits.csv`, `nonconformities.csv` (12 rows), `corrective-actions.csv` (8 rows) |
| QMS and gate updated first | done | `scripts/qms-check.mjs` rules 19–24 |
| Cleanup (§9.2) | done | 26 root PNGs and 4 `tmp_charts_*.png` removed; `/*.png` ignored |
| Broken links | done | 2 fixed; rule 19 scans 96 links and passes |
| `editorial_data` complete | done | 74 of 74; rule 20 makes it mandatory |
| British English | done | rule 21 scans page prose; 0 findings |
| `make build` / gate pass | done | build 9,938 pages; `node scripts/qms-check.mjs` exits 0 with 0 warnings |
| `STATUS.md` | done | this file |
| Pushed to `handbook/main` | done | see the commit that adds this file |

## Phase 1 — core data build

| Item | State |
|---|---|
| Tier 0 ingest (Korf, Janssens, Bike Book, GoldenCheetah metrics, STATS19 full series) | not started |
| Wikidata cycling extract and coverage funnel | not started |
| LeTourDataSet ingest and validation | not started |

## Phase 5 — site

| Item | State |
|---|---|
| Section 8.1 page template | not started (MAJ-4) |
| `/charts/` thumbnails | not started |
| Thin race pages: enrich or `noindex` | not started |

## Phase 6 — writing and credibility

| Item | State |
|---|---|
| Trust pages | done: imprint, disclaimer, privacy, terms, corrections, accessibility, advertising |
| Methods page to §25 | done (`/method/`) |
| Credits, licences, changelog pages | credits exists; changelog page not built |

## Open majors

- **MAJ-1**: the register record of all 74 charts is now traced (`analysis/<slug>/results.json`, rule 24). The numbers printed in prose are still written inside the pages; moving them into `figures` is the rest of CA-101.
- **MAJ-2**: 23 charts have n < 100 and 13 have n < 20. Needs Tier 0 data or a census justification (Phase 1).
- **MAJ-4**: `/charts/profile-taxonomy/` is 1.2 MB of HTML because it draws 8,092 SVG points. It is not 69,159 words of prose: the audit's figure came from counting tag text, and the corrected count is about 1,000 words. The page still needs a lighter drawing method and the §8.1 template.
- **MAJ-5**: rules 19–24 exist. Severity levels print (FATAL/WARN). CI notifications and the issue-on-failure job are not built.
- **MAJ-6**: raw data still has no fetch path from a clean clone. `make fetch`, the raw mirror, the default-branch change and CI deploy each need the owner's yes.

## Blocked on the owner

- A street or postal address, KvK and VAT numbers for `/imprint/` (placeholders are live).
- Yes/no on: raw-data mirror, CI deploy target, AdSense timing, default-branch archive.
