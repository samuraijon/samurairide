# Quality manual

> QMS-MAN-001 · rev 2 · owner: Quality Owner · effective 2026-12-12 · approver: Quality Owner · supersedes: rev 1

## 1. Scope (4.3)

> Design, production and publication of data-derived analytical content about cycling, including source qualification, derivation, de-identification, editorial production, release and correction.

**Excluded, permanently:** individual medical or health advice; individual-level personal data below the disclosure threshold; anything requiring a dataset whose licence we cannot verify.

The privacy and information-security part of the system is in [`ims/`](ims/README.md). It is aligned to ISO 9001:2015, ISO/IEC 20889:2018, ISO/IEC 29100:2011 and a proportionate subset of ISO/IEC 27001:2022. Aligned, not certified.

## 2. Context and interested parties (4.1, 4.2)

**Internal issues:** one human plus one agent; no budget for licensed data; capacity is the binding constraint; a single point of failure.
**External issues:** source owners revise pages silently and tighten terms; open datasets disappear; the cycling-stats market is crowded and low-trust; readers increasingly expect provenance.

| Interested party | Requirement | How we hear it |
|---|---|---|
| Readers | Correctness, clarity, accessibility, no paywall | Correction channel, comprehension tests, search terms |
| Data owners | Attribution, licence compliance, no misrepresentation | Register + licence field on every chart |
| Adversarial readers | Reproducibility | Published derived tables, recipes, hashes |
| Maintainer | Sustainable workload | Capped phases, six-document QMS |
| Regulators / rights holders | No personal data misuse, no unlicensed redistribution | Class A–E source taxonomy, k ≥ 10 rule, IMS policy |
| Data subjects | No direct identifier of a private person; correction and deletion on request | De-identification policy, privacy page, correction channel |

## 3. Process map (4.4)

| ID | Process | Owner | Input | Output | Measure |
|---|---|---|---|---|---|
| P1 | Source identification and qualification | Data Steward | Question, candidate sources | `SRC` row with class and licence | % sources with verified licence |
| P2 | Acquisition and retrieval | Data Steward | `SRC` row | `DS` row with hash and HTTP record | % retrievals with hash |
| P3 | Derivation and analysis | Data Steward + Methods Reviewer | `DS` row | `DT` row + recipe | % derivations reproducible from manifest |
| P4 | Editorial production | Editorial Reviewer | `DT` row | `CH` / `ST` records | % passing template check |
| P5 | Review and release | Publisher | `CH` / `ST` | `PG` record + release manifest | % releases with signed gate |
| P6 | Correction and withdrawal | Quality Owner | Report or audit finding | `NC`, `CA`, corrected `PG` | median days to correction |
| P7 | De-identification and privacy review | Privacy Owner | Dataset with personal data | Inventory row, risk row, release decision | % datasets with a current assessment |
| S1 | Document control | Quality Owner | Change | Controlled revision | % documents current |
| S2 | Competence | Quality Owner | Sign-off need | Competence record | % sign-offs by qualified role |
| S3 | Internal audit | Auditor | Release | `AUD` record | audits per release |
| S4 | Management review | Quality Owner | Audit, objectives, risks | `MR` minutes | reviews per quarter |

## 4. Roles (5.3)

| Role | Held by | Authority |
|---|---|---|
| Quality Owner | Project owner | Policy, manual, objectives, management review, CAPA closure |
| Data Steward | Owner + agent | Source qualification, retrieval, derivation |
| Methods Reviewer | Owner or qualified reviewer | Statistical method, uncertainty, causal language |
| Editorial Reviewer | Owner | Claims, framing, sensitivity, humour |
| Publisher | Agent | Executes release gate; may not approve its own content |
| Auditor | Agent under audit brief | Raises findings; may not close them |
| Privacy Owner | Quality Owner | Approves the de-identification policy, inventory and any release with personal data |
| Information Security Owner | Quality Owner | Owns the control statement, access and incident records |

**Competence (7.2):** three sign-off levels — **L1 Data** (parse, derive), **L2 Methods** (statistics, survival, uncertainty, causal language), **L3 Editorial** (claims, sensitivity, humour). A chart needs L1 + L2; a study needs L1 + L2 + L3. Competence is evidenced by having read the method note and completed one supervised review, recorded in `records/competence.csv`.

## 5. Document control (7.5)

Every controlled document carries: ID, title, revision, owner, approver, effective date, supersession and a change log. Superseded revisions are retained, never overwritten silently. Document IDs:

`QMS-POL-001` policy · `QMS-MAN-001` manual · `QMS-PR-001…008` procedures · `QMS-DOC-001` project plan · `QMS-REG-001` risk register · `QMS-OBJ-001` objectives · `QMS-IMS-000…005` IMS index, de-identification policy, statement of applicability, audit checklist, data inventory and privacy risk assessment.

## 6. Clause mapping

| Clause | Where satisfied | Evidence |
|---|---|---|
| 4.1 Context | §2 | This manual |
| 4.2 Interested parties | §2 | Table above |
| 4.3 Scope | §1 | This manual |
| 4.4 QMS and processes | §3 | Process map |
| 5.1 Leadership | Policy signed by owner | `policy.md` |
| 5.2 Policy | `policy.md`, published at `/about/` | Page + this manual |
| 5.3 Roles | §4 | Table above |
| 6.1 Risks and opportunities | `risk-register.csv` | Register |
| 6.2 Objectives | `objectives.md` | QO-1…QO-15 |
| 6.3 Planning of changes | PR-006 + `CR` log | Change records |
| 7.1 Resources | Software baseline in plan §7 | Build config |
| 7.1.5 Monitoring resources | Not applicable — no physical measurement | Justified exclusion |
| 7.1.6 Organisational knowledge | `data/register.csv`, method notes, this manual | Register |
| 7.2 Competence | §4, `records/competence.csv` | Sign-off matrix |
| 7.3 Awareness | Policy published; QMS index | `qms/README.md` |
| 7.4 Communication | `CHANGELOG.md`, corrections on site | Change log |
| 7.5 Documented information | §5 | Document headers |
| 8.1 Operational planning | Plan §14 phases; PR-004 | Phase table |
| 8.2 Requirements review | PR-004 step 1 | `ST`/`CH` input block |
| 8.3 Design and development | PR-003, PR-004; Study template | Design inputs/outputs |
| 8.4 External providers | PR-001; Class A–E taxonomy | `data/register.csv` |
| 8.5.1 Control of production | PR-002, PR-003 | Manifests, hashes |
| 8.5.2 Identification and traceability | PR-002; ID scheme | Chain + reverse index |
| 8.5.3 Property of customers/providers | Not applicable — no customer property held | Justified exclusion |
| 8.5.4 Preservation | Raw copies in `data/raw` with manifest | Retrieval records |
| 8.5.5 Post-delivery | PR-006 corrections; QO-4 | NC log |
| 8.5.6 Control of changes | PR-006; `CR` log | Change records |
| 8.6 Release | PR-005 | Signed gate record |
| 8.7 Nonconforming outputs | PR-006 | NC log + quarantine |
| 9.1 Monitoring and measurement | `objectives.md`; `scripts/qms-check.mjs` | CI + metrics |
| 9.1.2 Customer satisfaction | Correction channel, comprehension test | `MR` inputs |
| 9.1.3 Analysis and evaluation | Objectives review | `MR` |
| 9.2 Internal audit | PR-005, `AUD-001` | Audit records |
| 9.3 Management review | PR-005, `MR` minutes | Review records |
| 10.1 Improvement | This system's revision cycle | Change log |
| 10.2 Nonconformity and corrective action | PR-006 | `NC`/`CA` logs |
| 10.3 Continual improvement | Objective reset each review | `MR` |

### 6.1 IMS mapping

| Standard | Where satisfied | Evidence |
|---|---|---|
| ISO/IEC 20889:2018 | De-identification vocabulary and technique classes | `ims/deidentification-policy.md` §3, §6 |
| ISO/IEC 29100:2011 | Privacy principles, roles and individual participation | `ims/deidentification-policy.md` §4, §9 |
| ISO/IEC 27001:2022 | Proportionate Annex A subset | `ims/statement-of-applicability.md` |
| ISO 9001:2015 §9.2 | IMS audit under the same audit process | `ims/audit-checklist.md`, `AUD-012` |

## 7. Machine-enforced rules

1. Every chart record resolves `CH → DT → DS → SRC`.
2. Every `SRC` has licence, class, URL and a verification date under 12 months.
3. Every `DS` hash matches the hash recorded for its derived table's input.
4. Every chart has n, source, licence, method and data date.
5. Every study has all twelve sections non-empty and a falsifier.
6. No speed row has a non-`as_ran` distance.
7. No individual-level personal record below k = 10 is published.
8. Every controlled document has a revision and an owner.
9. Every open `NC` has an owner and a due date.
10. No direct identifier of a non-public person is published; the IMS inventory and risk rows exist.
11. The IMS documents name the standards and the site states the alignment.

Rules 1–4, 6 and 10–11 block release.

## 8. Records and retention

| Record | Location | Retention |
|---|---|---|
| Source register | `data/register.csv` | Permanent |
| Retrieval manifests | `data/raw/manifest.csv` (raw data gitignored) | Permanent |
| Derived-table manifests | `data/derived/*.meta.json` | Permanent |
| Change requests | `qms/records/change-requests.csv` | 5 years |
| Nonconformities / corrective actions | `qms/records/nonconformities.csv`, `corrective-actions.csv` | 5 years |
| Audit reports | `qms/records/audits.csv`, `AUD-*.md` | 5 years |
| Management reviews | `qms/records/management-reviews.csv` | 5 years |
| Competence | `qms/records/competence.csv` | Employment + 3 years |
| IMS inventory and risk assessment | `qms/ims/data-inventory.csv`, `qms/ims/risk-assessment.csv` | Permanent, reviewed annually |
| IMS audit | `qms/records/audits/AUD-012-ims.md` | 5 years |
| Stated limitations | `qms/records/limitations.csv` | Permanent, reviewed with the risk register |

## 9. Stated limitations

1. **Not certified.** Aligned to ISO 9001:2015, ISO/IEC 20889:2018, ISO/IEC 29100:2011 and a subset of ISO/IEC 27001:2022; no accredited body has audited this system.
2. **Audit independence (9.2).** One human holds most roles, so internal audit is not independent. Mitigation: audits are evidence-based against a fixed checklist, the auditor cannot close its own findings, and an external review is commissioned before any certification attempt.
3. **Correctness.** The standard regulates process, not truth. Falsifiers, the feasibility gate and L2 review are the controls that address correctness.
4. **Proportionality.** The QMS core is capped at six documents. The IMS adds only the minimum privacy set required by the standards. Exceeding either is a risk (`RISK-Q01`) and a review item.
5. **De-identification is risk reduction.** It does not guarantee anonymity. The residual risk and the review trigger are stated in the policy.
