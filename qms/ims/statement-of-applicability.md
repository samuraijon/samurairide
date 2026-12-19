# Statement of applicability — ISO/IEC 27001:2022 subset

> QMS-IMS-002 · rev 1 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: none

This statement selects a proportionate subset of ISO/IEC 27001:2022 Annex A controls for a static
publication site with one maintainer, no reader accounts, no payments and no server-side application.
It is not a full ISMS and it is not a certification claim.

## Selected controls

| Control | Title | How it is applied | Evidence |
|---|---|---|---|
| A.5.1 | Policies for information security | This IMS set and the quality policy | `qms/ims/`, `qms/policy.md` |
| A.5.2 | Information security roles and responsibilities | Privacy Owner and Information Security Owner named | `qms/ims/README.md` |
| A.5.9 | Inventory of information and other associated assets | Dataset inventory with personal-data status | `qms/ims/data-inventory.csv` |
| A.5.10 | Acceptable use of information and other associated assets | Raw data stays out of git; derived data only | `PR-002`, `.gitignore` |
| A.5.12 | Classification of information | Public, internal, personal and restricted classes | `qms/ims/deidentification-policy.md` §5 |
| A.5.13 | Labelling of information | Licence and source labels on every chart | `qms-check` R2/R4 |
| A.5.15 | Access control | Repository access limited to the owner and the agent | GitHub access list |
| A.5.17 | Authentication information | Deploy key and account credentials held outside the repository | Repository settings |
| A.5.23 | Information security for use of cloud services | Host and GitHub are the only cloud services; their terms are recorded | `data/register.csv` |
| A.5.24 | Incident management planning and preparation | Privacy incident steps in the policy | `qms/ims/deidentification-policy.md` §9 |
| A.5.25 | Assessment and decision on information security events | Audit and `NC` grading | `qms/records/audits.csv` |
| A.5.26 | Response to information security incidents | Contain, record, correct, notify | `PR-006` |
| A.5.28 | Collection of evidence | Hashes, audit reports and gate output retained | `verification/`, `qms/records/` |
| A.5.31 | Legal, statutory, regulatory and contractual requirements | Licence gate, GDPR rights, imprint | `PR-001`, `/privacy/`, `/imprint/` |
| A.5.32 | Intellectual property rights | Licence field and attribution on every source | `data/register.csv` |
| A.5.33 | Protection of records | Records kept in git with retention rules | `qms/manual.md` §8 |
| A.5.34 | Privacy and protection of PII | De-identification policy and inventory | `qms/ims/deidentification-policy.md` |
| A.5.36 | Compliance with policies, rules and standards | Gate rule 28 and internal audit | `scripts/qms-check.mjs` |
| A.6.3 | Information security awareness, education and training | Competence record and method notes | `qms/records/competence.csv` |
| A.8.2 | Privileged access rights | Deploy key limited to the repository; no shared admin account | Repository settings |
| A.8.3 | Information access restriction | Raw data gitignored; build reads derived tables only | `.gitignore`, `PR-002` |
| A.8.4 | Access to source code | Public repository; write access limited | GitHub access list |
| A.8.7 | Protection against malware | Dependencies installed from the lockfile; no unreviewed binary | `package-lock.json` |
| A.8.8 | Management of technical vulnerabilities | Dependency updates reviewed before merge | `package.json` |
| A.8.9 | Configuration management | Build config and workflow files under version control | `.github/workflows/` |
| A.8.10 | Information deletion | Reader correspondence deleted after resolution | `qms/ims/deidentification-policy.md` §10 |
| A.8.11 | Data masking | Keyed hash, suppression and generalisation | `qms/ims/deidentification-policy.md` §6 |
| A.8.12 | Data leakage prevention | Gate scans for direct identifiers and raw files | `qms-check` R28, audit sample |
| A.8.13 | Information backup | Git remote, local raw-data mirror archives/manifest and rclone/S3 upload script ready; bucket credentials pending | `PR-007`, `GR-014`, `docs/mirror.md` |
| A.8.15 | Logging | CI logs and audit records retained | GitHub Actions, `verification/` |
| A.8.16 | Monitoring activities | Gate runs on every push; audit each release | `.github/workflows/quality.yml` |
| A.8.24 | Use of cryptography | HMAC-SHA256 for pseudonyms; SHA-256 for retrieval hashes | `qms/ims/deidentification-policy.md` §6 |
| A.8.25 | Secure development life cycle | Plan, review, gate and correction process | `PLAN-V4.md` §20 |
| A.8.26 | Application security requirements | Static site; no server input; no accounts | `/privacy/` |
| A.8.28 | Secure coding | No secrets in code; no raw data in the build | `qms-check` R28 |
| A.8.29 | Security testing in development and acceptance | Gate, link check and audit sample | `qms-check`, `AUD-012` |
| A.8.31 | Separation of development, test and production environments | Local build, CI build and published site are separate | Workflows |
| A.8.32 | Change management | `CR` before a change to data, method or process | `PR-006` |
| A.8.33 | Test information | No production personal data in tests; fixtures are synthetic or aggregate | Test files |
| A.8.34 | Protection of information systems during audit testing | Audit reads; it does not alter published data | `qms/ims/audit-checklist.md` |

## Excluded controls and reasons

| Control area | Reason for exclusion |
|---|---|
| A.7 Physical and environmental security | The project has no office, server room or physical media. The host and GitHub own the physical controls. |
| A.6.1 Screening and A.6.2 Terms of employment | One owner and one agent; no employment relationship to screen. |
| A.6.4 Disciplinary process | No employees. |
| A.6.5–A.6.8 | No employment lifecycle, remote working, event reporting or knowledge transfer beyond the records already kept. |
| A.5.19–A.5.22 Supplier and service delivery | No suppliers beyond GitHub and the host; their standard terms apply. |
| A.5.29–A.5.30 Continuity | A static site can be rebuilt from git; the raw-data mirror archives and upload script are ready, with only the owner bucket and project secrets pending, recorded as `GR-014` / `LIM-010`. |
| A.8.20–A.8.23 Network security | The host owns the network. The site serves static files over HTTPS. |
| A.8.27 Secure architecture | The site has no server-side application, session or database. |
| A.8.30 Outsourced development | No outsourced development. |

## Review

The statement is reviewed every 12 months, and when a new service, dataset or publication route is
added. A control that stops being true is a nonconformity, not a footnote.
