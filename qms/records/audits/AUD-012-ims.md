# AUD-012 — IMS and de-identification audit

> Audit: AUD-012 · date: 2026-12-12 · auditor: Agent (internal) · auditee: Quality Owner
> Criteria: ISO 9001:2015 §9.2; ISO/IEC 20889:2018; ISO/IEC 29100:2011; ISO/IEC 27001:2022
> selected controls; QMS-IMS-003
> Scope: `qms/ims/`, the QMS records, the data inventory, and the built `/privacy/`, `/method/`
> and `/about/` pages.

## Independence limitation

This is an internal audit. One person holds most roles, and the auditor is the agent that helped
write the documents. It is evidence-based and the auditor cannot close its own findings, but it is
not an independent audit and it is not certification evidence. This limitation is recorded in the
table at the end; it is not an open gap.

## Method

The audit read the files in the committed tree, ran the gate, built the site, read the built pages,
searched the derived data for raw amateur names and checked the repository for tracked raw data and
key material. It then ran every item in [`../../ims/audit-checklist.md`](../../ims/audit-checklist.md)
and recorded the result for each item.

## Checklist results

| # | Check | Result | Evidence |
|---|---|---|---|
| 1 | IMS documents exist with an ID, revision, owner and date | pass | Six files in `qms/ims/` and this report; headers read. |
| 2 | The policy names ISO 9001, ISO/IEC 20889, ISO/IEC 29100 and ISO/IEC 27001 | pass | `deidentification-policy.md` §1 and §6. |
| 3 | The statement of applicability selects controls and gives reasons for exclusions | pass | `statement-of-applicability.md`: selected controls and an excluded-controls table. |
| 4 | Every dataset with personal data has an inventory row with a technique and a basis | pass | `data-inventory.csv`: 9 rows; every row has `technique` and `basis`. |
| 5 | Every high residual risk has a control and an owner | pass | `risk-assessment.csv`: 10 rows; P-01, P-04 and P-05 are high and each has a control and owner. |
| 6 | No direct identifier of a non-public person appears in a sampled published table or page | pass | Checked 10 built pages for existence (`/privacy/`, `/method/`, `/about/`, `/charts/`, `/races/`, `/data/`, `/corrections/`, `/accessibility/`, `/terms/`, `/imprint/`); read `/privacy/`, `/method/` and `/about/` in full; read 3 derived tables (`peloton-age.csv`, `letour-editions.csv`, `course-speed.csv`). A search for four raw amateur names and the team `VC Amateur Saint-Quentin` in all of `data/derived/`, `analysis/` and `dist/` returned 0 matches. |
| 7 | Every published group of people is at or above the disclosure threshold | pass | No published table carries individual-level personal data. The 9 charts with n < 10 count events, teams or prize categories, not people; the k rule is not applied to those units. |
| 8 | The key is not in the repository, a build log or a page | pass with limitation | No key file, hard-coded key variable or private key block was found. No current output uses the HMAC path, so the control has not run; limitation L3. |
| 9 | `data/raw/` is gitignored and no raw personal file is tracked | pass | `.gitignore` contains `data/raw/`; `git ls-files data/raw` returned 0 files. |
| 10 | The privacy page states the alignment and the technique | pass | Built `/privacy/` names the four standards, `HMAC-SHA256`, the key custody and the residual risk. |
| 11 | The audit record exists and names the standards | pass | This report. |
| 12 | Every finding has an `NC` and a `CA`, and the effectiveness check is recorded | pass | F1–F4 map to NC-008–NC-011 and CA-110–CA-113; all closed. |
| 13 | The gate rule for the IMS passes | pass | `node scripts/qms-check.mjs` exit 0; R28 passes. |
| 14 | Every limitation is recorded, owned and reviewed | pass | Limitations L1–L5 below. |

## Findings

| ID | Grade | Finding | Record | Status |
|---|---|---|---|---|
| F1 | major | No IMS existed: no de-identification policy, inventory, privacy risk assessment or statement of ISO/IEC 20889, 29100 or 27001 alignment. The method page described a keyed hash but no controlled rule governed it. | NC-008 / CA-110 | closed |
| F2 | minor | The privacy, method and about pages did not consistently state the alignment, the technique and the residual risk. | NC-009 / CA-111 | closed |
| F3 | minor | The release gate had no check for the IMS documents, inventory, risk rows or site statement. | NC-010 / CA-112 | closed |
| F4 | minor | The risk register had one personal-data risk and no rows for key custody, linkage, inference, reader email or advertising consent. | NC-011 / CA-113 | closed |
| F5 | minor | The QMS index listed six procedures and the `procedures.md` header stopped at PR-007 while the file holds eight; the manual clause map listed QO-1…QO-10 while `objectives.md` holds QO-1…QO-15. | NC-012 / CA-114 | closed |

## Correction evidence

- The six IMS documents exist and are controlled.
- The policy names all four standards and says “Aligned, not certified”.
- The inventory has 9 rows. The risk assessment has 10 rows.
- The plan, brief, manual, policy, IMS index and three site pages state the same basis.
- The QMS index, procedures header and manual clause map now match the files: eight procedures and
  QO-1…QO-15.
- `qms-check` rule 28 checks the plan, brief, manual, policy, IMS set, audit record, source pages
  and, after a build, the built privacy, method and about pages. It also checks the procedure and
  objective counts.
- `data/raw/` is gitignored; no raw personal file is tracked.
- The owner/external limit register is `qms/records/limitations.csv` (17 rows, each with an owner
  and a trigger).

## Sample read

The audit checked 10 built pages, read the privacy, method and about pages in full, and read three
derived tables. It searched all of `data/derived/`, `analysis/` and `dist/` for four raw amateur
names and the team `VC Amateur Saint-Quentin`; no match was found. The published tables use aggregate
counts; no amateur name, address, licence number or photograph was found in the sample. This is a
sample, not a proof that no re-identification is possible.

## Limitations

| ID | Limitation | Why it cannot be closed here | Owner | Review |
|---|---|---|---|---|
| L1 | The audit is internal and not independent. | One person holds most roles; an external auditor is outside the project. | Quality Owner | Next audit; before any certification attempt |
| L2 | The system is aligned, not certified. | Certification needs an accredited body. This is an owner decision and an external service. | Quality Owner | Management review |
| L3 | The HMAC path has not run on a published table. | No current table publishes an individual-level amateur record. The rule is ready for the first such table; a key cannot be invented or committed to prove it. | Privacy Owner | When a joined amateur table is proposed |
| L4 | Host request logs are outside the boundary. | The host owns the logs and the physical controls. | Information Security Owner | Annual |
| L5 | De-identification lowers risk but does not guarantee anonymity. | A public race result can be linked by someone who knows the race, club and date. The project suppresses small groups and states the limit. | Privacy Owner | Annual |

These are recorded limitations, not open findings. None is a gap against the checklist. The wider
owner and external set is in [`../limitations.csv`](../limitations.csv): LIM-001…LIM-017. Every row
has an owner and a trigger.

## Conclusion

The IMS conforms to the selected criteria after correction. There are **0 open checklist gaps**,
**0 open major findings** and **0 open minor findings**. Five findings were closed. Seventeen
limitations are recorded with an owner and a trigger: five IMS limits in this report and the wider
owner/external set in `qms/records/limitations.csv`. The system is aligned, not certified.

## Next audit

AUD-013, at the annual review or when a new dataset, identifier or publication route is added.
