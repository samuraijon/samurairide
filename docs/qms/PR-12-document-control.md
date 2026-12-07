# PR-12 — Control of documented information

| Document | PR-12 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 7.5.2, 7.5.3 |

## 1. Numbering

| Prefix | Type | Example |
|---|---|---|
| QM | Quality manual | QM-01 |
| PR | Procedure (a process with steps and records) | PR-04 |
| WI | Work instruction (how to do one task) | WI-01 |
| FRM | Form or checklist | FRM-01 |
| REG | Register (a list that is maintained) | REG-01 |

Numbers are permanent. A withdrawn document keeps its number and gets `Status: withdrawn`; the
number is never reused.

## 2. Every document carries a control table

| Field | Rule |
|---|---|
| Document | Its ID |
| Version | `1.0`, then `1.1` for edits, `2.0` for a change of intent |
| Owner | One name |
| Last reviewed | ISO date |
| Next review | ISO date, normally +12 months |
| Status | active / withdrawn (optional; absent means active) |

`bun run qms:status` reads these tables and reports anything overdue.

## 3. Change

- A procedure edit is a normal commit; the version and date change in the same commit.
- A change of intent (what the procedure is *for*) is a major change (PR-07) and a decision
  (REG-11).
- Obsolete text is removed, not struck through. History lives in git and in the decision log.

## 4. Availability

- Internal documents live in `docs/qms/` and are versioned with the site.
- The quality policy and the source register are public (`/about/`, `/sources/`).
- Records that contain personal data (feedback, submissions) are never public.

## 5. The deletion rule

A document that has not been used in a quarter is deleted or merged. This applies to procedures
that no longer match how the work is done, to registers nobody reads, and to this document if
the practice stops. A QMS that grows without pruning becomes fiction.
