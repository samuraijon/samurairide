# REG-07 — Release records

| | |
|---|---|
| Document | REG-07 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-06-07 |

Format and gate: PR-03. One row per deploy. A hotfix gets its own row and links to its NC.

| Release | Date | Commit | Pages | Gate | Build | Links | A11y | By | Notes |
|---|---|---|---|---|---|---|---|---|---|
| R-001 | 2026-12-07 | working tree (pre-deploy) | 101 | pass — 0 errors, 0 warnings | pass | 18,432 checked, 0 broken | pass, 1 redirect stub skipped | Jon | QMS v1.0 + audit closure: 11 active sources, all cited; six cards verified (REG-12) |
| R-002 | 2026-12-08 | 68d1ebd (record follows) | 110 | pass — 0 errors, 0 warnings | pass | 20,344 checked, 0 broken | pass, 1 redirect stub skipped | Jon | P4/P5: Calpe + Girona cards, cost receipt, reach rings, photo gate; render pass repaired six layout defects (REG-12) |
| R-003 | 2026-12-08 | working tree (pre-deploy) | 110 | pass — 0 errors, 0 warnings | pass | 20,344 checked, 0 broken | pass, 1 redirect stub skipped | Jon | Source grades A/B/C, overdue enforcement, REG-20 discovery sweep and question queue; 39 controlled documents |
| R-004 | 2026-12-08 | working tree (pre-deploy) | 110 | pass — 0 errors, 0 warnings | pass | 20,344 checked, 0 broken | pass, 1 redirect stub skipped | Jon | 14-source fetch probe with state fingerprints, monthly GitHub Actions workflow (dormant: no remote), dead/blocked/moved handling |
| R-005 | 2026-12-08 | working tree (pre-deploy) | 110 | pass — 0 errors, 0 warnings | pass | 20,344 checked, 0 broken | pass, 1 redirect stub skipped | Jon | Saved Markdown plan and first-full-pass audit; S-011 re-sourced to Ecovies de Girona; commit-only iteration rule (no remote) |
| R-006 | 2026-12-08 | record follows (first full pass) | 108 link-checked | pass — 0 errors, 7 baselined card warnings, 1 known Wuling conflict | pass | 20,336 checked, 0 broken | pass, 1 redirect stub skipped | Jon | Longest single pass since R-002: the data gate is now enforced inside the release gate. Climbs and routes: three profiles withdrawn (mt-coot-tha, rocacorba, els-angels) against the §11.4 tolerance, seven absences recorded with numbers, route↔climb reconciliation added to the schema and the checker (3 pairs compared, 1 known conflict recorded), destination cost blocks checked for all 5 places, events on place pages verified, `robots.txt` added, and the eleven built climb pages read from the generated HTML (REG-12 1.9) |

| R-007 | 2026-12-08 | record follows | 108 link-checked | pass — 0 errors, 13 baselined warnings | pass | 20,335 checked, 0 broken | pass, structural only | Jon | Transport claims sourced or marked unverified (4/9 sourced, 2 corrected against the operator's own page), Calpe elevation confirmed available via BRouter, no browser obtainable in this environment (REG-12 1.10) || R-008 | 2026-12-08 | record follows | 108 link-checked | pass — 0 errors, 13 baselined warnings | pass | 20,336 checked, 0 broken | pass, structural only | Jon | All nine airport rows sourced at the operator and the transport baseline emptied; the gate was shown to fail on an injected unsourced claim; four rows needed two operators and three had no operator-published duration to assert (REG-12 1.11) || R-009 | 2026-12-08 | record follows | 114 link-checked | pass — 0 errors, 7 baselined warnings | pass | 21,465 checked, 0 broken | pass, structural only | Jon | Calpe reaches ten cards from the leaflet's own panels; seven routes carry modelled lines, three carry recorded absences; the R09/R10 confusion and two wrong grades are fixed; the geometry builder can no longer republish a climb the gate rejects; the month leaderboard moved to `/when-to-go/` (REG-12 1.12) |

| R-010 | 2026-12-08 | record follows | 116 (114 link-checked) | pass — 0 errors, 7 baselined warnings | pass | 21,465 checked, 0 broken | pass, structural only | Jon | StatsHunters share imported end to end: 69 bases with 3+ rides (4,708 of 4,780 outdoor ride starts), per-base aggregates and month histograms, ridden strips live on the five existing destination pages, new `/bases/#ridden-bases` table, the share-API path documented and the "do not scrape" rule replaced with an aggregates-only policy (REG-12 1.13) |

| R-011 | 2026-12-08 | record follows | 132 (130 link-checked) | pass — 0 errors, 7 baselined card warnings | pass | 25,399 checked, 0 broken | pass, structural only | Jon | Six ridden bases published as destination pages: Tenerife (Puerto de la Cruz), Gran Canaria (Las Palmas + Maspalomas), Lanzarote, Fuerteventura and La Palma as one page per island, plus Linköping; eleven route cards with modelled lines, one recorded absence, per-island cost bands from S-025 and operator-backed transfers (REG-12 1.14) |

| R-012 | 2026-12-08 | record follows | 167 (165 link-checked) | pass — 0 errors, 7 baselined card warnings | pass | 32,187 checked, 0 broken | pass, structural only | Jon | Nine more destination pages: six ridden meccas (Oudenaarde, Bormio, Innsbruck, Andermatt, Le Bourg-d'Oisans, Selva) and three unridden Balearic islands (Menorca, Ibiza, Formentera); eighteen cards, twelve from recorded rides and six from published island stages (REG-12 1.15) |

## R-011 detail

**Scope.** The owner's six remaining Tier A ridden bases, one page per island rather than one per
cluster. Tenerife is written around Puerto de la Cruz; Gran Canaria aggregates Las Palmas and
Maspalomas; the five Mallorca/Calpe/Girona/Palma/Taipei/Gold Coast pages were not touched. The
`/bases/` table now links every mapped town row to its island page, so a town does not compete
with the page that covers it.

**Ridden data.** `scripts/import-statshunters.mjs` maps the seven clusters to six destinations and
aggregates the island towns before writing `src/data/ridden.json`: Tenerife 14 rides · 861 km ·
last 2026-02-02; Gran Canaria 18 · 1,070 · 2025-11-16; Lanzarote 5 · 377 · 2021-12-24;
Fuerteventura 4 · 167 · 2020-01-21; La Palma 3 · 301 · 2022-12-23; Linköping 17 · 440 · 2016-08-26.
Each page's strip is read from that file and matches the `/bases/#ridden-bases` row for the same
base.

**Routes.** Eleven cards from recorded rides (S-018) carry modelled lines; waypoints are sampled
from the track and BRouter `trekking` models the shape, while distance and ascent stay the ride's
own. The 105.5 km Fuerteventura interior ride is recorded as a no-extract absence
(`_rejections.json`) because no routing within 5% of it was found; the page says so. The 101 km
Las Palmas ride was replaced by the 83.6 km version that models at −2.1% rather than publishing a
line 8% short.

**Cost and transport.** All five islands cite the Promotur/ISTAC 2025 spend table (S-025) with
median and mean; Linköping is built from HotelsCombined (S-026), Numbeo (S-027) and the ECB rate
(S-028). Transfers cite TITSA 343, Global 60/91/66/90, Arrecife Bus 162, Aena's Fuerteventura bus
page, TILP 500/200 and SJ Stockholm–Linköping; each URL was fetched on 2026-12-08.

**Gate and build.** `bun run qms:release` exit 0: 132 pages, 25,399 internal links, 0 broken,
structural a11y clean, 40 controlled documents, 30/37 route cards complete, 4 climbs and 29 routes
plotted. Built HTML read per page: every strip shows the aggregated rides and kilometres above,
and every page links its two cards.

**Still open.** No photo on the six new pages; no verified stay; the Fuerteventura interior card
stays an absence until a line can be reconciled; the remaining 58 ridden bases still have no page.

## R-010 detail

**Scope.** The owner approved the public StatsHunters share as the import path, public aggregates,
inclusion of Delft and Brisbane with no home location, route cards derived from ridden loops, and
one page per island.

**Pipeline.** `scripts/import-statshunters.mjs` reads `/api/activities` and `/api/activities/lines`
from the share already cited in `src/data/rideCoverage.json`, decodes the first point of every
outdoor ride, clusters starts (5 km bins, 8 km merge, 30 km assignment, minimum three rides) and
writes `src/data/ridden-bases.json` plus the existing per-destination `src/data/ridden.json`.

**Result.** 5,349 activities read; 4,780 outdoor ride starts recovered (182 lines undecodable, 39
starts further than 30 km from any base); **69 bases** covering 4,708 rides. Brisbane (2,259) and
Delft (2,053) are the home clusters. Five existing destinations now render their strip: Calpe 17
rides · 727 km · last 2024-02-10, Girona 11 · 410 · 2021-08-09, South-East Queensland 11 · 889 ·
2024-04-14, Mallorca 6 · 443 · 2025-01-22, Taiwan 6 · 269 · 2025-08-12.

**Privacy.** Coordinates are written at two decimals and the two home cities are pinned to a public
town centre; the geocode cache that holds cluster centres is gitignored. No activity name, id,
track or exact timestamp enters the repository.

**Gate and build.** `bun run qms:release` exit 0: 116 pages, 21,465 internal links, 0 broken,
structural a11y clean, 40 controlled documents, 0 open nonconformities.

**Still open.** 64 of the 69 bases (the 47 trip bases plus the home patch) have no destination
page; each needs a sourced cost range, route cards that clear the geometry gate, and a transport
claim before it can leave `draft`.

## R-009 detail

**Gate.** 40 controlled documents; **18/25 route cards complete** with 7 baselined; **4 climb profiles,
7 withdrawn with a reason**; **7 route profiles, 3 recorded absences** (plus the two long-standing
Taiwan absences); 3 route↔climb pairs reconciled; 5 places costed; 9 airport transfer claims sourced,
0 unverified. `bun run qms:check` exit 0.

**Build and release.** `bun run build` exit 0; `bun run qms:release` exit 0 — 21,465 internal links
across 114 pages, 0 broken, structural a11y clean.

**Geometry.** `bun scripts/build-geometry.mjs` rebuilt from the leaflet-derived waypoints: 7 Calpe
routes pass the 5% distance tolerance, 3 are recorded as absences with the modelled and published
numbers and the alignment that came closest. Rebuilding is now idempotent against the gate.

**Not verified.** No browser in this environment (REG-12 1.10), so no manual accessibility pass and no
admin-surface acceptance; the a11y result remains structural only. No 301s: the host is unchosen (F-15).

## R-008 detail

**Gate.** 40 controlled documents; 12/19 cards complete with 7 baselined; 4 climb profiles, 7
withdrawn; 3 route↔climb pairs reconciled; 5 places costed; **9 airport transfer claims sourced, 0
unverified**, transport baseline empty. `bun run qms:check` exit 0.

**Gate demonstrated.** With a fresh unsourced airport row injected into `calpe.md`,
`bun scripts/check-data.mjs` exits 1 and names the row (`transfer calpe:VLC`); removing it returns
exit 0. `transports` in `data-baseline.json` is `{}`, so a new unsourced claim has nowhere to hide.

**Build and release.** `bun run build` exit 0; `bun run qms:release` exit 0 — 20,336 internal links
across 108 pages, 0 broken, structural a11y clean.

**Not verified.** Still no browser in this environment (REG-12 1.10), so no manual accessibility pass
and no admin-surface acceptance. The a11y result remains structural only.

## R-007 detail

**Gate.** 40 controlled documents; 12/19 cards complete with 7 baselined; 4 climb profiles, 7
withdrawn; 3 route↔climb pairs reconciled; 5 places costed; **4 airport transfer claims sourced and
5 marked unverified**. `bun run qms:check` exit 0.

**Build.** `bun run build` exit 0. Link and structural a11y checks run as part of `qms:release`.

**Not verified.** No browser could be started in this environment (three attempts, errors in REG-12
1.10), so neither the manual accessibility pass (R-14) nor the admin-surface acceptance (F-14) was
performed. The a11y result is structural only.

## R-006 detail

**Gate.** 14 active sources, 40 controlled documents in 34 files, 12 of 19 route cards complete
(the other 7 are listed in `src/data/data-baseline.json` with their exact missing fields), 4 climb
profiles live and 7 withdrawn with a reason, 5 places costed, 3 route↔climb pairs reconciled.

**Build and links.** `bun run build` exit 0; 20,336 internal links across 108 linked pages, none
broken; month hub 12/12 and riding-weather pages present and linked both ways; structural a11y
clean (alt, labels, one h1, non-empty links and buttons).

**Read from the generated HTML, not the source.** All eleven climb pages were inspected in
`dist/`: the four with live profiles carry a `data-route-terrain-chart` figure with 2–3 filled
`<path>` elements and the "Modelled, not published" caption; the seven withdrawn pages carry no
chart element, no caption and no empty `<figure>`. No page pairs a caption with a missing profile.

**Not in this record.** No deploy: P7 has no host, so nothing here is a live release. The manual
accessibility pass (R-14) is still open — the a11y result above is structural only.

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

## R-002 detail

**Gate.** 14 active sources, 3 pending for unpublished places; 14/14 registered sources cited.
54 content files, 12 with a source and an S-ID, 16 declared photos licence-checked. 38
controlled documents matched to 32 files both ways. Zero errors and zero warnings.

**Build.** 110 pages. The new pages are the Calpe brief, Calpe and Altea bases, four Calpe
route cards and two Girona route cards. `qms:photos` runs before the build and refuses an
image with no file, no attribution or a licence outside the allowlist.

**Links and accessibility.** 20,344 internal links across 108 pages, 0 broken; month hub
12/12 and riding weather 4/4 linked both ways. 174 images and 14 form controls pass the
structural checks; one redirect stub is skipped by design. Contrast and screen-reader flow
remain manual (REG-13).

**Render check.** The index, a destination brief, a base dossier and a route page were
rendered at 1440×900 and 390×844 on the built preview, read as images, repaired and
re-rendered. Six defects were found and fixed: coordinate order and missing map CSS in the
terrain route, map-layer bleed over the chart, the mobile hero credit collision, anchors under
the sticky header, and the receipt's small-text contrast. The final pass shows no page-level
overflow and no broken images. Details and the dated remainder are in REG-12, 8 December.

**Known limitations at release.** No Calpe climb or traffic data; six Calpe and the remaining
Girona routes lack an extract; `/when/` and `/riding-weather/` still resolve as pages until the
host provides 301s; P5's schematic/scatter/OG/then-now modules, P6's OCR and Échappée import,
P7/P8's hosting and accounts, R-16's licence, and all first-hand data remain open and dated.

## R-003 detail

**Gate.** 14 active sources, 3 pending, all graded A/B/C; 14/14 cited. 7 A-grade catalogues
due within 30 days (next 2027-01-07), 0 overdue. 39 controlled documents in 33 files; 17 risks.
`qms:check` exit 0, no errors and no warnings.

**Refresh control.** The gate computes every active source's next review from `accessed` plus
its grade cadence and fails when overdue. `bun run qms:refresh` is the monthly worklist and
exits non-zero on overdue. The negative test aged S-001 to 2025-12-01: the gate failed with an
overdue error at 2026-03-01 and the report exited 1; the date was restored and the gate
reopened. REG-20 records the monthly sweep, candidate log and Q-001–Q-007.

**Known limitation at release.** The schedule is automatic; the fetch and the discovery sweep
are still a human monthly run because the repo has no cron or crawler. The first sweep is
scheduled 2027-01-08 and has not run. Pending sources are not enforced until a page relies on
them.

## R-004 detail

**Probe.** `qms:refresh` fetched all 14 active sources. Final state: 9 unchanged, 3 moved
(S-008, S-011, S-016), 2 blocked (S-009 returns a 200 anti-bot page; S-012 returns 403). Both
blocked entries have `fingerprint: null`; no rejection page was hashed as content. S-011's
redirect to `ecoviesdegirona.cat` is logged for a human re-source decision (Q-008).

**Dead-URL test.** S-001 was temporarily pointed at a 404; the probe reported `dead`, wrote
`fingerprint: null`, continued through the other 13 sources and exited 1. After restoring the
URL, the next run reported unchanged 200 and exited 0.

**Scheduler.** `.github/workflows/qms-refresh.yml` parses as YAML, its cron is
`17 6 1 * *` (06:17 UTC on the first), and its run blocks pass `bash -n`. It runs the probe
and gate, publishes the worklist and commits the state. The repository has no git remote, no
deploy config and no CI, so the workflow is dormant until it is pushed to a GitHub host.

**Gate and build.** `bun run qms:release` exit 0: 110 pages, 20,344 internal links with 0
broken, structural a11y clean, 39 controlled documents, 0 overdue sources.

**Known limitation at release.** No host means no unattended run yet. Discovery remains a human
monthly sweep; changed fingerprints are review signals, not automatic edits.

## R-005 detail

**Plan.** The plan is saved and canonical at `docs/plan.md` (formerly the dated
`plan-2026-12-07.md`). Its first-full-pass table records steps 0–7 executed and step 8
(one-hop redirects) blocked by the absent host. The audit found one stale QMS claim — PR-11 said
everything is pushed to a remote — and corrected it instead of repeating it.

**Source.** S-011 was re-sourced after the old `viesverdes.cat` URL redirected to the same
consortium at `ecoviesdegirona.cat`. The official `/en/downloads` page returned 200; the first
probe recorded the URL change and the second recorded the new page unchanged. Q-008 is closed.
Final state: 10 unchanged, 2 moved, 2 blocked, 0 dead.

**Iteration record.** This checkout has no git remote (`git remote` returns 0). Commits
`37a28fa`, `4053296` and `7f68f48` are local records; D-020 says push is part of done only when
a remote exists, and that no push is claimed here. The missing action is to add a remote and
`git push -u origin HEAD`.

**Gate and build.** `bun run qms:release` exit 0: 110 pages, 20,344 internal links, 0 broken,
structural a11y clean, 39 controlled documents, 17 risks, 0 overdue sources.

**Still open.** No host or remote; Cloudflare redirects; the six Calpe routes without a
published extract; the remaining Girona cards without both published figures; P5's data-hungry
modules; P6's scans; P7/P8 accounts and deploy.
