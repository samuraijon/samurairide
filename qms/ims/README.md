# Integrated management system — privacy, de-identification and information security

> QMS-IMS-000 · rev 1 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: none

This is the privacy and information-security part of the management system. It sits inside the
quality system in [`../manual.md`](../manual.md), uses the same audit, nonconformity and corrective
action records, and adds the controls needed for personal data.

It is **aligned, not certified**. No accredited body has audited it against ISO/IEC 20889, ISO/IEC
29100 or ISO/IEC 27001. The quality system is aligned to ISO 9001:2015 in the same way.

## Scope

The IMS covers:

- de-identification of personal data in published race results and derived tables;
- the keyed-hash identifier used for amateur and club riders;
- suppression, generalisation and aggregation rules;
- the small set of information-security controls that protect the repository, the build and the
  published site;
- privacy incident handling and correction.

It does **not** cover:

- reader accounts, payments or a newsletter, because the site has none;
- clinical or health data, because the site publishes none;
- the host's own infrastructure controls, which are inherited from the host and are not audited by
  this project;
- certification against any standard.

## Standards and how they are used

| Standard | What it gives this project | How it is used |
|---|---|---|
| ISO 9001:2015 | Process control, document control, audit, corrective action | The existing QMS in [`../manual.md`](../manual.md) |
| ISO/IEC 20889:2018 | Vocabulary and technique classes for de-identification | The technique table in [`deidentification-policy.md`](deidentification-policy.md) |
| ISO/IEC 29100:2011 | Privacy framework and principles | The principles and roles in the policy |
| ISO/IEC 27001:2022 | Information-security management controls | A proportionate subset in [`statement-of-applicability.md`](statement-of-applicability.md) |

The standards are used as a structure for decisions and evidence. A claim of conformity is not made.

## Document map

| ID | Document | Purpose |
|---|---|---|
| QMS-IMS-000 | [`README.md`](README.md) | Scope, standards, document map and limits |
| QMS-IMS-001 | [`deidentification-policy.md`](deidentification-policy.md) | Rules for personal data and de-identification |
| QMS-IMS-002 | [`statement-of-applicability.md`](statement-of-applicability.md) | Selected ISO/IEC 27001 controls and exclusions |
| QMS-IMS-003 | [`audit-checklist.md`](audit-checklist.md) | How the IMS is audited |
| QMS-IMS-004 | [`data-inventory.csv`](data-inventory.csv) | Datasets, personal-data status and technique |
| QMS-IMS-005 | [`risk-assessment.csv`](risk-assessment.csv) | Privacy and re-identification risks |

## Roles

| Role | Held by | Authority |
|---|---|---|
| Privacy Owner | Quality Owner | Approves the policy, the inventory and any release with personal data |
| Data Steward | Owner + agent | Applies the technique, records the inventory row, keeps the key outside the repository |
| Information Security Owner | Quality Owner | Owns the control statement, access and incident records |
| Auditor | Agent under audit brief | Tests the controls; may not close its own findings |

## Records

The IMS uses the existing records in [`../records/`](../records/): `AUD`, `NC`, `CA`, `CR` and
`MR`. The inventory and risk assessment are controlled documents, not event logs. The audit report
for this system is [`../records/audits/AUD-012-ims.md`](../records/audits/AUD-012-ims.md). Every
owner or external limit is in [`../records/limitations.csv`](../records/limitations.csv), with an
owner and a trigger.

## Limits

1. **Not certified.** Alignment is a design claim, not a certificate.
2. **One person holds most roles.** The audit is internal and not independent.
3. **The host is outside the boundary.** Server logs and physical security are the host's controls.
4. **De-identification lowers risk; it does not remove it.** The policy states the residual risk and
   the review trigger rather than claiming anonymity.
5. **The IMS is proportionate.** It selects the controls that protect this static site and leaves
   the rest out with a written reason.
6. **The HMAC path is not exercised by current published data.** No current table publishes an
   individual-level amateur record. The keyed identifier is a rule for the first such table; the
   key must be created outside the repository before that table is built. The audit records this as
   a limitation, not as evidence that the control has run.
7. **Certification is an owner decision.** The system is aligned; external certification has not
   been commissioned and is not claimed.
