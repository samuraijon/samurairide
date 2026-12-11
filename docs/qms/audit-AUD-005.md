# QMS audit AUD-005: Samurai Ride ("Cycling, measured.")

**Type:** Baseline audit (first-party, by Claude for the owner) · **Date:** 11 December 2026
**Scope:** The repository `samuraijon/samurairide`, branch `handbook/main` (code and registers at `ec874f6`; built site from `0a396b5`, 9,930 pages), its data registers, QMS records and gate script, and the rendered site.
**Criteria:** Rewrite brief v20 (ground rules §1, licences §3.2, page template §8.1, rendering §8.7, QMS §10, trust pages §19, Methods page §25).
**Method:** Cloned the repository and built it. Ran `node scripts/qms-check.mjs`. Ran scripted checks over all 9,930 built pages: alt text, words per chart page, en-GB spelling, internal links, page size, and whether the trust pages exist. Checked the chart register for completeness and sample size, and searched the repo for `results.json` traceability. Reviewed the QMS records, procedures and the restoration/loss registers. Datasets were not read (row counts only).

**Grading:** **Major NC**: a requirement not met in a way that affects correctness, lawfulness, safety or credibility. **Minor NC**: a requirement partly met, or an isolated lapse. **OBS**: an observation or opportunity. **+**: good practice.

---

## Summary

| Grade | Count |
|---|---|
| Major nonconformities | 6 |
| Minor nonconformities | 6 |
| Observations | 5 |
| Good practice | 4 |

**Overall:** the QMS exists and its gate passes, but it checks *form* (axis labels, register counts, catalogue reconciliation) rather than *substance* (traceable numbers, adequate data, privacy, licence-dependent monetisation, reader-facing quality). The site isn't ready for public launch or AdSense until the majors are closed.

---

## Findings

### Major nonconformities

| ID | Requirement | Finding (evidence) | Required action |
|---|---|---|---|
| **MAJ-1** | §1 rule 2: every number comes from code (`results.json`) | **0** `results.json` files in the repo. Page numbers are hand-written into `.astro` files and docs; nothing checks them against computed outputs | Create `analysis/<qid>/results.json` for every page; pages read from it; FATAL check on mismatch |
| **MAJ-2** | §5/§10.3: data adequacy (n ≥ 100 or a justified census) | Of 74 charts, **23 have n < 100 and 13 have n < 20** (chart register `n` field). 52 of 119 derived tables have fewer than 20 rows | Rebuild on Tier 0/1 data (§22) or fold into branch fact sheets; record a census justification where valid |
| **MAJ-3** | §19: trust pages; Dutch art. 3:15d BW imprint once monetised | **Missing:** disclaimer, imprint, privacy, terms, corrections, accessibility. `/method/` exists but not to the §25 spec. `ads.txt` and AdSense wiring exist, so monetisation is technically ready while the legally required pages aren't | Build all §19 pages; Methods to §25; FATAL check if ads are enabled while any is missing |
| **MAJ-4** | §8.1: question page template (story first, layered depth, ≤ chart above fold) | Chart pages: **median 1,225 words**, mostly process text; no "New to this?" box or nerd-box structure; full-height hero above the chart. **`/charts/profile-taxonomy/` renders 69,159 words** (an inline table of thousands of routes) | Apply the template; move tables to downloads or paginated explorers; WARNING on word budgets, FATAL on pages over the size budget |
| **MAJ-5** | §10.2 and §10.5: a gate that protects correctness, privacy and licences, with severity levels and notification | `qms-check.mjs` rules R1–R18 cover registers, labelling, axis labels and catalogue reconciliation. **No checks** for results traceability, privacy thresholds, non-commercial pages, layout/performance budgets, the Methods page, or spelling. Pass/fail only, with no severity levels; no owner notification on failure | Extend the gate to §10.2 items 1–12 with FATAL/WARNING/INFO; CI notifications and issues per §10.5 |
| **MAJ-6** | §1 rule 9 / §9: durability and reproducibility | A previous 840-page build was lost (NC-004). `data/raw` (80,000+ files) is gitignored with no restore path from a clean clone. The default branch `main` holds a different build. No durable deployment (preview dies with the chat; Pages off) | `make fetch` with manifests; mirror large raw data; one default branch; CI deployment after owner approval; push after every phase |

### Minor nonconformities

| ID | Requirement | Finding (evidence) | Required action |
|---|---|---|---|
| **MIN-1** | §10.2 item 7: no broken internal links | **2** broken links: `/charts/prize-money/` and `/charts/cycling-speed-limit/` | Fix; add a link check to the gate |
| **MIN-2** | §9.2: repo hygiene | **26 root PNG screenshots + 4 `tmp_charts_*.png`** (~18 MB), several from an unrelated trip site | Delete; gitignore `/*.png` |
| **MIN-3** | British English (style rule) | 4 US spellings in page text ("meter" ×2, "meters", "colors") | Fix; en-GB spellcheck in the gate (WARNING) |
| **MIN-4** | §10.1: register completeness | `editorial_data` is **blank for 14 of 74** charts in `data/charts.csv` | Complete; make the field mandatory |
| **MIN-5** | §1 rule 10: no external changes without the owner's yes in a later message | The 11 Dec status report asked to push, then reported the push as done in the same message; the repo's visibility was changed the same evening | Log as NC; add "ask → stop → wait" to the working protocol checklist |
| **MIN-6** | Accurate status reporting | Status reports quoted commit `6d56f58` after the branch had moved to `0a396b5`, then `ec874f6` | Reports must re-read `git rev-parse HEAD` immediately before reporting |

### Observations

| ID | Observation |
|---|---|
| OBS-1 | Large held datasets are barely used: GoldenCheetah (2.6M activities) feeds one 5-row chart; Bike Book (84.5k bikes) feeds 338 binned rows; LeTourDataSet is unused (§22.1) |
| OBS-2 | Hero images use `alt=""`, which is correct for decorative images, but every page's only image is a hero; make sure meaningful images (kits, bikes) get descriptive alt text when added |
| OBS-3 | The largest page HTML is 1.2 MB (median 12 KB); public data payloads total about 16 MB. No performance budgets are enforced yet (§8.7) |
| OBS-4 | The 9,835 race pages are mostly thin; an AdSense low-value-content risk until enriched or `noindex`ed (§8.2) |
| OBS-5 | Governance text (PLAN-V4 86 KB, CHANGELOG 65 KB, 28k words of analysis notes) far outweighs reader-facing content |

### Good practice

| ID | Observation |
|---|---|
| + | **All 74 charts carry source, licence, n and method** in the chart register |
| + | The build is fast and clean (9,930 pages in about 19 s), and the current gate passes |
| + | NC/CA records exist (7 nonconformities, 7 corrective actions) and a monthly source-refresh workflow is in place |
| + | Closed sources (PCS, 99spokes and others) were not bulk-copied; candidates and licences were logged |

---

## Corrective action plan (agent to execute; owner to verify)

| CAPA | Closes | Action | Phase | Verification |
|---|---|---|---|---|
| CA-101 | MAJ-1 | `results.json` per question; pages bind to it; FATAL mismatch check | 0–4 | Gate check passes on all pages |
| CA-102 | MAJ-2 | Rebuild on Tier 0/1 data; fold small tables into fact sheets | 1–5 | 0 question pages with n < 100 without a census justification |
| CA-103 | MAJ-3 | Build the §19 pages and §25 Methods; FATAL if ads are on while any is missing | 6–7 | Pages exist; check passes |
| CA-104 | MAJ-4 | Apply the §8.1 template; split the profile-taxonomy table into an explorer | 5 | Word and size budgets met; screenshots at 390/1280 px |
| CA-105 | MAJ-5 | Extend the gate (§10.2 items 1–12), severity levels, notifications (§10.5) | 0 | A seeded test failure in a branch triggers the issue and email (then revert) |
| CA-106 | MAJ-6 | `make fetch`, raw mirror (owner approval), default branch (owner approval), CI deploy (owner approval) | 0, 7 | A clean clone runs `make all` and reproduces every number |
| CA-107 | MIN-1–4 | Links, hygiene, spelling, register fields | 0 | Gate passes |
| CA-108 | MIN-5–6 | Working-protocol checklist: ask → stop → wait; re-read HEAD before reporting | 0 | Next three status reports comply |

**Next audit:** AUD-006, an internal re-audit by the agent after Phase 0 using `qms/audit-checklist.md`. Then AUD-007, an independent audit (a fresh Claude session or the owner) before public launch. See brief §26.
