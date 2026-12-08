# REG-04 — Document register

| | |
|---|---|
| Document | REG-04 |
| Version | 1.5 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-12-07 |

The machine-readable control record. `bun run qms:check` verifies that every row's file exists
and that its version and review dates match the document's own control table; it also fails if a
document under `docs/qms/` is missing from this table. `bun run qms:status` reports anything
overdue.

**40 controlled documents in 34 files.** Five forms share `forms.md`, which is why the row count
and the file count differ.

| ID | Document | File | Version | Owner | Last reviewed | Next review | Status |
|---|---|---|---|---|---|---|---|
| QM-01 | Quality manual | `docs/qms/README.md` | 1.3 | Jon | 2026-12-08 | 2027-12-07 | active |
| PR-01 | Source acquisition and control | `docs/qms/PR-01-sources.md` | 1.2 | Jon | 2026-12-08 | 2027-12-07 | active |
| PR-02 | Verification and traceability | `docs/qms/PR-02-verification.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-03 | Release and rollback | `docs/qms/PR-03-release.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-04 | Nonconformity and correction | `docs/qms/PR-04-nonconformity.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-05 | Internal audit | `docs/qms/PR-05-audit.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-06 | Management review | `docs/qms/PR-06-review.md` | 1.1 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-07 | Change control | `docs/qms/PR-07-change-control.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-08 | Control of external providers | `docs/qms/PR-08-external-providers.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-09 | Design and development | `docs/qms/PR-09-design.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-10 | Reader requirements and feedback | `docs/qms/PR-10-reader-requirements.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| PR-11 | Records, retention, knowledge | `docs/qms/PR-11-records.md` | 1.2 | Jon | 2026-12-08 | 2027-12-07 | active |
| PR-12 | Control of documented information | `docs/qms/PR-12-document-control.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| WI-01 | Producing a page | `docs/qms/WI-01-content-production.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| FRM-01 | Page checklist (before release) | `docs/qms/forms.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| FRM-02 | Source record | `docs/qms/forms.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| FRM-03 | Licence record | `docs/qms/forms.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| FRM-04 | Audit checklist | `docs/qms/forms.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| FRM-05 | Management review minutes | `docs/qms/forms.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| REG-01 | Source register | `src/data/sources.ts` | 1.0 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-02 | Claims index | page frontmatter | 0.1 | Jon | 2026-12-07 | 2027-03-07 | active |
| REG-03 | Requirements R1–R24 | `docs/qms/traceability.md` | 1.0 | Jon | 2026-12-07 | 2027-03-07 | active |
| REG-04 | Document register | `docs/qms/document-register.md` | 1.5 | Jon | 2026-12-08 | 2027-12-07 | active |
| REG-05 | Risk register | `docs/qms/risks.md` | 1.2 | Jon | 2026-12-08 | 2027-06-07 | active |
| REG-06 | Nonconformities | `docs/qms/nonconformities.md` | 1.0 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-07 | Releases | `docs/qms/releases.md` | 1.0 | Jon | 2026-12-08 | 2027-06-07 | active |
| REG-08 | Échappée import manifest | `docs/qms/import-echappee.md` | 1.0 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-09 | Objectives and KPIs | `docs/qms/objectives.md` | 1.0 | Jon | 2026-12-07 | 2027-03-07 | active |
| REG-10 | Competence | `docs/qms/competence.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| REG-11 | Decision log | `docs/qms/decisions.md` | 1.4 | Jon | 2026-12-08 | 2027-03-07 | active |
| REG-12 | Verification log | `docs/qms/verification-log.md` | 1.12 | Jon | 2026-12-08 | 2027-06-07 | active |
| REG-13 | Accessibility scope | `docs/qms/accessibility.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| REG-14 | Context, scope, parties, roles | `docs/qms/context.md` | 1.0 | Jon | 2026-12-07 | 2027-12-07 | active |
| REG-15 | Tools and data versions | `docs/qms/registers/tools.md` | 1.3 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-16 | Legal and regulatory obligations | `docs/qms/registers/legal.md` | 1.0 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-17 | Reader feedback log | `docs/qms/registers/feedback.md` | 1.0 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-18 | Improvement log | `docs/qms/registers/improvement.md` | 1.3 | Jon | 2026-12-07 | 2027-06-07 | active |
| REG-19 | Audit programme | `docs/qms/registers/audit-programme.md` | 1.1 | Jon | 2026-12-07 | 2027-03-07 | active |
| REG-20 | Source refresh and discovery | `docs/qms/registers/refresh.md` | 1.2 | Jon | 2026-12-08 | 2027-06-08 | active |
| REG-21 | Push ledger | `docs/qms/registers/pushes.md` | 1.2 | Jon | 2026-12-08 | 2027-06-08 | active |

## Notes

- Two entries are not files under `docs/qms/`: REG-01 is the TypeScript source register, REG-02
  is a convention in page frontmatter. Both are marked active and are checked by the release
  gate in their own way.
- Dates in this table are the authority for `qms:status`; do not duplicate them elsewhere. The
  gate fails when a document's own control table disagrees with its row here.
- A withdrawn document stays in the table with `Status: withdrawn` and its reason in REG-11.
