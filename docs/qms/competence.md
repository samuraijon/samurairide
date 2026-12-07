# REG-10 — Competence and training

| | |
|---|---|
| Document | REG-10 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |

Sole operator: the point is not to prove competence to an auditor, it is to know where the
next mistake will come from.

| Skill | Needed for | Level | Evidence | Gap / plan |
|---|---|---|---|---|
| OSM data and BRouter routing | Route geometry | can do | 27 climb GeoJSONs; geometry experiments | Footway traces need manual review — Mt Coot-tha is known bad |
| Licence reading | Photos, route files, data | can do | REG-01 licences recorded verbatim | Keep a written note when a licence is ambiguous |
| Fact-checking and arithmetic | Verification | can do | 6 route cards reconcile; climb gate defined | No formal claim-ID habit yet |
| Astro / TypeScript / build | Site | can do | 100-page build, 0 broken links | i18n untested |
| Accessibility | Charts and maps | learning | Hidden tables, keyboard cursor | Needs an axe pass and a manual screen-reader check |
| Legal — consumer, VAT, package travel | Commercial layer | needs help | — | External advice required before P9; layer is parked |
| Mandarin editorial | Future Chinese pages | can do (native) | — | Not started |

## Training log

| Date | What | Why | Record |
|---|---|---|---|
| 2026-12-07 | ISO 9001 clause structure applied to a content pipeline | Design the QMS | This document set |
| 2026-12-07 | Licence allowlist/blocklist implemented as a build gate | Remove reliance on memory | `scripts/qms-check.mjs` |
