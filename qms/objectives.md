# Quality objectives

> QMS-OBJ-001 · rev 1 · owner: Quality Owner · effective 2026-12-07 · approver: Quality Owner

Reviewed at every management review (`MR`). A target that has never been measured is not an objective; every row names the instrument.

| ID | Objective | Target | Instrument | Cadence | Owner | Status |
|---|---|---|---|---|---|---|
| QO-1 | Published charts fully traceable (`CH → DT → DS → SRC`) | 100% | `qms-check` rule 1 | every build | Data Steward | active |
| QO-2 | Caption completeness: n, source, licence, method, data date | 100% | `qms-check` rule 4 | every build | Editorial Reviewer | active |
| QO-3 | Speeds computed on as-ran distance | 100% | `qms-check` rule 6 | every build | Data Steward | active |
| QO-4 | Time from confirmed error to published correction | median ≤ 7 days | `NC` log | per event | Quality Owner | active |
| QO-5 | Studies passing template check first time | ≥ 90% | `qms-check` rule 5 | per release | Editorial Reviewer | active |
| QO-6 | Release-1 charts keyboard-inspectable with text alternative | 100% | recorded manual test | per release | Publisher | active |
| QO-7 | Internal audits per release / management reviews per quarter | 1 / 1 | `AUD`, `MR` logs | per release / quarter | Auditor, Quality Owner | active |
| QO-8 | Reader comprehension: 5 first-time readers state finding + one limitation | ≥ 3 of 5 | recorded test note | per release | Editorial Reviewer | not yet measured |
| QO-9 | Class A/B sources re-verified within 12 months | 100% | `data/register.csv` verification dates | quarterly | Data Steward | active |
| QO-10 | Corrective actions effectiveness-checked before closure | 100% | `CA` log | per action | Quality Owner | active |
| QO-11 | Register rows overdue past their refresh grade at release | 0 | `qms-check` rule 13 | every build | Data Steward | active |
| QO-12 | Monthly discovery sweep run, with a logged decision for every candidate | 12 / year | `discovery-log.csv`, `candidates.csv` | monthly | Data Steward | not yet measured — no sweep has run (GR-018) |
| QO-13 | Accepted new dataset to published chart | ≤ 1 release | `candidates.csv` → `data/charts.csv` | per candidate | Editorial Reviewer | not yet measured |
| QO-14 | Published records with a direct identifier of a non-public person | 0 | gate R28 plus audit sample | every build | Privacy Owner | active |
| QO-15 | Datasets with personal data that have a current inventory and risk row | 100% | `qms/ims/data-inventory.csv`, `risk-assessment.csv` | annual and on change | Privacy Owner | active |

## Baseline at rev 1

- QO-1, QO-2, QO-3, QO-5: enforced by `scripts/qms-check.mjs`; baseline pass required before release.
- QO-6: not yet measured; release 1 must record the test.
- QO-8: not yet measured; first comprehension test due with release 1.
- QO-4, QO-9, QO-10: no events yet; the log starts with `NC-001`.
- QO-11: enforced by rule 13; 21 rows graded on 2026-12-08, none overdue.
- QO-12, QO-13: instruments exist and are empty; the first sweep is the baseline.
- QO-14, QO-15: the IMS inventory and risk assessment are the baseline; AUD-012 is the first audit.
