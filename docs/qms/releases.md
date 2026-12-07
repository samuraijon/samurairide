# REG-07 — Release records

| | |
|---|---|
| Document | REG-07 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-06-07 |

Format and gate: PR-03. One row per deploy. A hotfix gets its own row and links to its NC.

| Release | Date | Commit | Pages | Gate | Build | Links | A11y | By | Notes |
|---|---|---|---|---|---|---|---|---|---|
| R-001 | 2026-12-07 | working tree (pre-deploy) | 101 | pass — 0 errors, 0 warnings | pass | 18,432 checked, 0 broken | pass, 1 redirect stub skipped | Jon | QMS v1.0 + audit closure: 11 active sources, all cited; six cards verified (REG-12) |

## R-001 detail

**Gate.** 11 active sources, 5 pending for places not yet published. 45 content files, 6 with a
source and an S-ID, 16 photos licence-checked. Citations 11/11 — every active register entry is
cited somewhere in `src/`, and every cited URL is registered. Zero warnings at release.

**The six warnings from the previous release are closed, not waived.** Each of the six Mallorca
cards was re-read against its publisher route page on 2026-12-07; distances and grades match;
`verifiedAt` is set to that date; the ascent residual is recorded in REG-12. The gate was not
loosened — the checks it runs today are strictly more than yesterday's (register↔site citation,
claim lint, accessibility).

**Build.** 101 pages in 6.19 s.

**Links.** 18,432 internal links across 99 HTML documents; 0 broken; month hub 12/12 and riding
weather 4/4 linked both ways.

**Accessibility.** 99 documents, 165 images and 14 form controls checked, 0 structural issues. One
redirect stub (`/wiki/`) skipped by design.

**Known limitations at release.** Manual screen-reader and contrast pass deferred (REG-13).
Claim lint is advisory (REG-09 O-11). The five pending sources are not published anywhere.
