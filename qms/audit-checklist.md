# Internal audit checklist

> QMS-AUD-001 · rev 2 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: rev 1

Use this for AUD-006 and every monthly surveillance audit (brief §10.4, §26).
It is the wider, slower look; `node scripts/qms-check.mjs` stays the release gate.

## Scope

- the branch pushed to `handbook/main`, not the local tree;
- the built site in `dist/`, after `npm run build`;
- the registers, `analysis/*/results.json`, `STATUS.md` and the QMS records.

## Steps

1. Read `git rev-parse HEAD` and record it. Build from a clean clone when you can.
2. Run `python3 scripts/emit_results.py`, then `node scripts/qms-check.mjs` before the build.
3. Run `npm run build`, then the gate again after the build.
4. Run `python3 scripts/audit_site.py`. It measures the built site and writes the report.
5. Run the IMS checklist in [`ims/audit-checklist.md`](ims/audit-checklist.md): documents, inventory, risk rows, key custody, raw-data exclusion and a page sample.
6. Read the findings. Each one gets a grade, a record in `qms/records/nonconformities.csv` and, if it needs work, a row in `corrective-actions.csv`.
7. Fix the majors and rerun the same steps. Do not close a finding without a measurement.
8. Add the audit row to `qms/records/audits.csv` and leave the report in `qms/records/audits/`.

## What must be measured, not assumed

| Item | Threshold |
|---|---|
| Gate | exit 0, 0 warnings |
| Rule 24 | every chart has a matching results.json record |
| Rule 29 | every `/charts/` thumbnail has a manifest entry with a valid statistic or an explicit no-preview state |
| Internal links | 0 broken |
| Images | 0 without alt text |
| Trust pages | 10 present: about, imprint, privacy, terms, disclaimer, corrections, accessibility, advertising, method, changelog |
| Table hashes | 0 mismatched |
| Chart prose | story text only (paragraphs and limits; not the chart frame, beginner/nerd boxes, branch study, chrome or data lists): every page 300–600 words, or a recorded reason. Definition and evidence: `qms/records/audits/AUD-008.md` |
| Page size | none over 500 KB without a recorded reason |
| Small samples | every n < 100 has a written note on the page |
| Owner placeholders | listed in `STATUS.md`, still marked |
| IMS documents | 6 present; policy names ISO 9001, ISO/IEC 20889, ISO/IEC 29100 and ISO/IEC 27001 |
| Personal data | 0 direct identifiers of non-public people in the sample; every group at or above 10 |
| Raw data | `data/raw/` gitignored; no tracked raw personal file |

## Grades

- **MAJOR**: wrong, unsafe or unlawful content can reach a reader, or a number cannot be traced.
- **MINOR**: a requirement is partly met, or an isolated lapse.
- **OBS**: an observation or an opportunity, no action required.

## At the end

State in the report: the commit, the gate result, the counts, each finding with its grade, and the next audit date.
