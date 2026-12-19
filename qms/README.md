# Quality management system — index

> QMS-DOC-000 · rev 2 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: rev 1

This is the quality management system for Samurai Ride. The project plan is complete; Phase 7 and the full MR-001 review are owner-only and are stated limits (MR-001 records the LIM-016 acceptance decision; full review open under LIM-015). The system is aligned to ISO 9001:2015, clause for clause, and to ISO/IEC 20889, ISO/IEC 29100 and a proportionate ISO/IEC 27001 subset for privacy and de-identification. **Aligned, not certified.** Certification requires an accredited certification body, an external stage-1 and stage-2 audit, and a period of records; this system is built so that such an audit is a review rather than a rebuild.

The system is deliberately small: a six-document quality core, a minimum IMS set for privacy and de-identification, seven record types, and a script that enforces the parts a machine can check.

## Document map

| ID | Document | Purpose |
|---|---|---|
| QMS-POL-001 | [`policy.md`](policy.md) | Quality policy, published on the site |
| QMS-MAN-001 | [`manual.md`](manual.md) | Scope, context, process map, roles, clause mapping, records |
| QMS-PR-001…008 | [`procedures.md`](procedures.md) | Eight operational procedures |
| QMS-DOC-001 | [`../PLAN-V4.md`](../PLAN-V4.md) | The project plan, under document control |
| QMS-REG-001 | [`risk-register.csv`](risk-register.csv) | Risk and opportunity register |
| QMS-OBJ-001 | [`objectives.md`](objectives.md) | Quality objectives, targets and measures |
| QMS-IMS-000…005 | [`ims/`](ims/README.md) | De-identification policy, ISO/IEC 27001 subset, inventory and privacy risks |
| — | [`records/`](records/) | Nonconformities, change requests, audits, reviews, corrective actions |

## Record prefixes

`SRC` source · `DS` retrieval · `DT` derived table · `CH` chart · `ST` study · `PG` page · `CR` change request · `NC` nonconformity · `CA` corrective action · `AUD` audit · `MR` management review · `RISK` risk · `QO` objective.

Traceability chain, both directions: `SRC → DS → DT → CH → ST → PG`. The reverse index answers "if this source changes, what must be re-checked?"

## What is machine-enforced

`node scripts/qms-check.mjs` runs in CI and before every release. It enforces the rules in [`manual.md` §7](manual.md): traceability links, caption completeness, retrieval hashes against derived files, the as-ran distance rule, template completeness, document ownership, open nonconformities having an owner and a due date, and the IMS documents and site statement.

## Honest limitations

1. **Aligned, not certified.** Never described otherwise.
2. **Internal audit is not independent.** One human holds most roles; the agent audits against a fixed brief and cannot close its own findings. Recorded in the manual as a limitation with mitigation.
3. **ISO 9001 does not make analysis correct.** Only the falsifier rule, the feasibility gate and a competent methods reviewer do that.
4. **The QMS can outgrow the project.** The quality core is capped at six documents; the IMS adds only the minimum privacy set. If either grows further, cut the system, not the charts.
5. **The IMS is aligned, not certified.** ISO/IEC 20889, 29100 and 27001 are used as structure, not as a certificate.
