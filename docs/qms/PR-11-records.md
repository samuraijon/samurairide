# PR-11 — Records, retention, customer property and knowledge

| Document | PR-11 |
|---|---|
| Version | 1.1 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 7.5.3, 7.1.6, 8.5.3, 8.5.4, 8.5.5 |

## 1. Records and retention

| Record | Where | Keep for | Why |
|---|---|---|---|
| Source register (REG-01) | `src/data/sources.ts` | permanent | Proof of what was cited, and when |
| Archived source copies | `.research/archive/` | permanent | Publishers delete pages |
| Release records (REG-07) | `docs/qms/releases.md` | permanent | What shipped, when, checked by whom |
| Nonconformities (REG-06) | `docs/qms/nonconformities.md` | permanent | Pattern detection |
| Verification log (REG-12) | `docs/qms/verification-log.md` | permanent | Turns a date into evidence |
| Reader feedback (REG-18) | `docs/qms/registers/feedback.md` | 24 months | Trend, then delete |
| Contributor GPX and photos | outside the repo until used | delete after use, or 12 months | Theirs, not ours |
| Analytics | host dashboard | 26 months | Privacy policy commitment |

Deletion is real: a record past retention is removed, not archived forever “just in case”.

## 2. Customer property (8.5.3)

A reader's GPX, photograph or Strava link is **their property and personal data**.

- Not republished without explicit permission.
- Not passed to a third party.
- Deleted on request, and after the purpose is served.
- Attribution agreed before publication.

## 3. Preservation (8.5.4)

- Everything in git. Every iteration ends in a commit, and a push immediately follows when a
  remote exists.
- **This checkout has no git remote (checked 8 December 2026), so its commits are local only.**
  No push is claimed. When a remote is added, `git push -u origin HEAD` closes the gap; until then
  the commit hash is the record and the limitation is stated in REG-12.
- Derived data (geometry, climate snapshots) cached in the repo so the site can be rebuilt if an
  API disappears.
- One offsite archive, refreshed quarterly.
- No unrecorded local state: if it matters, it is committed.

## 4. Post-delivery (8.5.5)

Publication is not the end. Corrections, link rot, seasonal changes and stale figures are
post-delivery activity, handled by PR-04 and the release gate.

## 5. Organisational knowledge (7.1.6)

| Knowledge | Lives in |
|---|---|
| Why decisions were made | REG-11 |
| How to do the work | PR-01–PR-12, WI-01 |
| What was checked and what could not be | REG-12 |
| Where everything is | REG-04 document register |
| Gotchas (Coot-tha footways, licence ambiguity, TDZ output) | Inline comments where the code is |

The test of this section: could a competent stranger rebuild the site and keep it honest from
these documents alone? If not, the gap is a missing document, not a missing person.
