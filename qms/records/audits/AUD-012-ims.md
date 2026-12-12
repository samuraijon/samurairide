# AUD-012 — IMS and de-identification audit

> Audit: AUD-012 · date: 2026-12-12 · auditor: Agent (internal) · auditee: Quality Owner
> Criteria: ISO 9001:2015 §9.2; ISO/IEC 20889:2018; ISO/IEC 29100:2011; ISO/IEC 27001:2022
> selected controls; QMS-IMS-003
> Scope: `qms/ims/`, the QMS records, the data inventory, and the built `/privacy/`, `/method/`
> and `/about/` pages.

## Independence limitation

This is an internal audit. One person holds most roles, and the auditor is the agent that helped
write the documents. It is evidence-based and the auditor cannot close its own findings, but it is
not an independent audit and it is not certification evidence.

## What was checked

1. The IMS documents exist and carry an ID, revision, owner and date.
2. The policy names ISO 9001, ISO/IEC 20889, ISO/IEC 29100 and ISO/IEC 27001.
3. The statement of applicability selects controls and gives reasons for exclusions.
4. Every dataset with personal data has an inventory row with a technique and a basis.
5. Every high residual risk has a control and an owner.
6. The site states the alignment and the technique.
7. The gate checks the IMS set.
8. The repository excludes raw data and holds no key.

## Findings

| ID | Grade | Finding | Record | Status |
|---|---|---|---|---|
| F1 | major | No IMS existed: no de-identification policy, inventory, privacy risk assessment or statement of ISO/IEC 20889, 29100 or 27001 alignment. The method page described a keyed hash but no controlled rule governed it. | NC-008 / CA-110 | closed |
| F2 | minor | The privacy page did not state the alignment, the technique or the residual risk. | NC-009 / CA-111 | closed |
| F3 | minor | The release gate had no check for the IMS documents, inventory, risk rows or site statement. | NC-010 / CA-112 | closed |
| F4 | minor | The risk register had one personal-data risk and no rows for key custody, linkage, inference, reader email or advertising consent. | NC-011 / CA-113 | closed |

## Correction evidence

- `qms/ims/README.md`, `deidentification-policy.md`, `statement-of-applicability.md`,
  `audit-checklist.md`, `data-inventory.csv` and `risk-assessment.csv` exist and are controlled.
- The policy names all four standards and states that the project is aligned, not certified.
- The inventory has 9 rows, including raw race results, published results, reader email, host logs
  and the repository.
- The risk assessment has 10 rows; every high risk has a control and an owner.
- `/privacy/` states the keyed hash, the removed identifiers, the small-group rule and the standards.
  `/method/` and `/about/` link to it.
- `qms-check` rule 28 passes. It fails when a required IMS file is missing, when the policy loses a
  standard name, or when the site statement disappears.
- `data/raw/` is gitignored; no raw personal file is tracked.

## Sample read

The audit read the privacy, method and about pages in the built site. It checked the published
tables for direct identifiers of amateur riders. The published tables use aggregate counts and
keyed identifiers; no amateur name, address, licence number or photograph was found in the sample.
This is a sample, not a proof that no re-identification is possible.

## Conclusion

The IMS conforms to the selected criteria after correction. There are **0 open major findings** and
**0 open minor findings**. One observation remains: the audit is internal and the system is not
certified against any standard.

## Next audit

AUD-013, at the annual review or when a new dataset, identifier or publication route is added.
