# REG-09 — Objectives and KPIs

| | |
|---|---|
| Document | REG-09 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-03-07 |

Baseline re-measured 2026-12-07 after the QMS release. Zeros are recorded as zeros; an
unmeasured metric is marked *not measured*, never estimated.

| # | Objective | Metric | Target | 2026-12-07 | How measured |
|---|---|---|---|---|---|
| O-01 | Every published source is registered | cited URLs missing from REG-01 | 0 | 0 | `bun run qms:check` |
| O-02 | Every sourced card carries an S-ID | cards with `source` but no `sourceId` | 0 | 0 | `bun run qms:check` |
| O-03 | Nothing stale | sourced pages with `verifiedAt` > 365 days | 0 | 0 (all six 2026-12-07) | `bun run qms:check` |
| O-04 | No unpublishable licences | photos failing the allowlist | 0 | 0 | `bun run qms:check` |
| O-05 | Register and site cite each other | registered-but-uncited, cited-but-unregistered | 0 / 0 | 0 / 0 (11/11) | `bun run qms:check` |
| O-06 | Links work | broken internal links | 0 | 0 of 18,432 | `bun run check:links --internal-only` |
| O-07 | Structure is accessible | static a11y issues | 0 | 0 across 99 documents | `bun run qms:a11y` |
| O-08 | Nothing ships unrecorded | releases with a REG-07 entry | 100% | 1 (R-001) | manual |
| O-09 | Corrections are fast | median hours to fix an NC-A | < 24 | not measured | REG-06 |
| O-10 | The audit finds something | audit findings per quarter | ≥ 3 | 14 in the first audit | PR-05 |
| O-11 | Claim lint becomes blocking | lint warnings at release | 0, then flip to error | 0 (advisory) | `bun run qms:check` |
| O-12 | Pages answer the question | new pages passing FRM-01 | 100% | not measured | FRM-01 |

## Notes

- O-01 to O-07 and O-11 are executable today; the rest are habits.
- Traffic, revenue and rankings are business metrics, not quality objectives. A page can be
  popular and wrong.
- A target met for two quarters is raised or retired. A KPI nobody acts on is deleted.

## Review log

| Date | O-01 | O-02 | O-03 | O-05 | O-07 | Note |
|---|---|---|---|---|---|---|
| 2026-12-07 (am) | 0 | 6 warnings | 0 | not checked | not measured | QMS v1.0 baseline |
| 2026-12-07 (pm) | 0 | 0 | 0 | 0/0 | 0 | warnings closed by verification, not waived |
