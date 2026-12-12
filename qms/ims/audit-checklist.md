# IMS audit checklist

> QMS-IMS-003 · rev 1 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: none

Use this checklist for the IMS audit and for the annual review. It is evidence-based: read the file,
run the check, sample the page. Do not accept a statement in a document as proof that the control
operates.

## Scope

- `qms/ims/` documents and records;
- `qms/records/` audit, nonconformity and corrective-action rows;
- `data/derived/` tables that carry rider data;
- the built `/privacy/`, `/method/` and `/about/` pages;
- the repository tree and `.gitignore`.

## Checks

| # | Check | Evidence | Grade if it fails |
|---|---|---|---|
| 1 | The IMS documents exist and carry an ID, revision, owner and date | `qms/ims/*.md` headers | major |
| 2 | The policy names ISO 9001, ISO/IEC 20889, ISO/IEC 29100 and ISO/IEC 27001 | `deidentification-policy.md` | major |
| 3 | The statement of applicability selects controls and gives reasons for exclusions | `statement-of-applicability.md` | major |
| 4 | Every dataset with personal data has an inventory row with a technique and a basis | `data-inventory.csv` | major |
| 5 | Every high residual risk has a control and an owner | `risk-assessment.csv` | major |
| 6 | No direct identifier of a non-public person appears in a sampled published table or page | 10 pages checked, 3 pages read in full, 3 tables read | major |
| 7 | Every published group of people is at or above the disclosure threshold | sample of tables and charts | major |
| 8 | The key is not in the repository, a build log or a page | `git grep` for key names; repository settings | major |
| 9 | `data/raw/` is gitignored and no raw personal file is tracked | `.gitignore`, `git ls-files data/raw` | major |
| 10 | The privacy, method and about pages state the alignment, the technique and the residual risk | built `/privacy/`, `/method/`, `/about/` | minor |
| 11 | The audit record exists and names the standards | `qms/records/audits/AUD-012-ims.md` | major |
| 12 | Every finding has an `NC` and a `CA`, and the effectiveness check is recorded | `nonconformities.csv`, `corrective-actions.csv` | major |
| 13 | The gate rule for the IMS passes | `node scripts/qms-check.mjs` | major |
| 14 | Every limitation is recorded, owned and reviewed | audit report, `qms/ims/README.md` | major |

## Method

1. Record the commit and the date.
2. Read the documents; check the headers and the standard names.
3. Run the gate and record the result.
4. Sample the published pages and tables. Record what you read, not only the count.
5. Check the repository for raw data and secrets.
6. Grade each finding. Open an `NC` for every major or minor finding.
7. Fix, rerun the check, and record the effectiveness evidence before closing.
8. Write the report and add the row to `qms/records/audits.csv`.

## Limitations are not gaps

A limitation is a condition that the project cannot remove itself: internal audit independence, an
absent external certificate, a control that current data does not exercise, or a host control outside
the boundary. Record it with an owner and a review trigger. Do not call it closed, and do not invent
evidence for it. An unrecorded limitation is a gap; a recorded one is not.

## At the end

State the commit, the gate result, the documents read, the pages sampled, each checklist item with
its result, each finding with its grade, the closure evidence, every limitation and the next audit
date.
