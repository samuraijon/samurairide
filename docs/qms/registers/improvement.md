# REG-18 — Improvement log

| Document | REG-18 |
|---|---|
| Version | 1.3 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-06-07 |
| Clause | ISO 9001 10.3 |

What changed because something was wrong or could be better, and the evidence it worked. This is
the difference between a QMS and a folder.

| Date | Source | Problem | Change | Evidence | Status |
|---|---|---|---|---|---|
| 2026-12-07 | Plan audit A4 | A published number could not be traced to a record | REG-01 in code + gate citation check + `/sources/` | 11/11 sources cited; gate exit 0 | done |
| 2026-12-07 | Plan audit A6 | “No invented content” had no test | Claim lint: a sourced card cannot state a figure its frontmatter lacks | 0 lint warnings at R-001 | done, advisory |
| 2026-12-07 | Plan audit A8 | Photo licence compliance relied on memory | Allowlist/blocklist in the gate | 16 photos checked, 0 errors | done |
| 2026-12-07 | Plan audit A12 | Accessibility asserted but not checked | `scripts/a11y-check.mjs` in the release gate | 0 structural issues, 99 documents | done |
| 2026-12-07 | Plan audit A9 | Decisions scattered across 27 sections | REG-11 decision log | D-001–D-016 | done |
| 2026-12-07 | Plan audit A5 | Requirements unmapped | R1–R24 matrix in `traceability.md` | 24 rows with check + record | done |
| 2026-12-07 | Gate warning | Six cards sourced but undated | Re-read each publisher route page; `verifiedAt` set | 6/6 distances and grades match (REG-12) | done |
| 2026-12-07 | QMS review | QMS covered traceability, not the whole standard | PR-07–PR-12, WI-01, REG-14–REG-19 | clause coverage §28 of the plan | done |
| 2026-12-07 | P2 | Climbs had researched geometry that never reached the site | `build-geometry.mjs`, committed payloads, profile + line on 7 climb pages, provenance note | 7 plotted, 2 rejected by the 5% rule, gate enforces provenance and size | done |
| 2026-12-07 | P2 | Route pages showed hand-drawn profiles with no record, while no modelled line existed | Same pipeline extended to 13 routes; six hand profiles deleted | Built HTML: gate fails a route with neither figure nor absence | done |
| 2026-12-07 | P2 review | Eleven routes were withheld because the waypoints were generic towns, not the page's own alignment | Rebuilt every waypoint set from the route markdown (villages, passes, headlands, split distances), geocoded, re-routed; 11 of 13 now plot inside 5% | Built HTML: 11 figures + provenance notes, 2 absences naming the alignment and the gross miss; `qms:check` green | done |

## Rule

An improvement without evidence is a claim. If the evidence column would say “feels better”, it
belongs in a notebook, not here.
