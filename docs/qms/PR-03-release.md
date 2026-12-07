# PR-03 — Release and rollback

| | |
|---|---|
| Document | PR-03 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Records | REG-07 release record, build log |

## 1. Purpose

One repeatable path from working tree to published site, with a record that proves what
shipped and how it was checked.

## 2. Pre-flight

1. `git status` — only intended files changed.
2. Content complete: no placeholder text, no “coming soon”, empty states written in words.
3. New sources registered in REG-01 with licence and access date.
4. Photos have `alt`, `author`, `licence`, `licenceUrl`, `source`, and a licence on the
   allowlist.
5. Template changes tested on one page with 0, 1 and 5 items.

## 3. Gate

```bash
bun run qms:check
bun run build
bun run check:links --internal-only
```

All three must exit 0. A warning is allowed and copied into the release record; an error is
not. Bypassing the gate is itself an NC-A and is recorded as one.

## 4. Record

Append to REG-07:

| Field | Content |
|---|---|
| Release | R-nnn |
| Date | ISO |
| Commit | short SHA |
| Pages | count, plus the ones with new content |
| Gate | pass + warning count |
| Checked by | name |
| Notes | anything a reader might notice |

## 5. Rollback

Revert the release commit, rebuild, redeploy, record the revert as an NC if any reader could
have seen the fault. Records are never deleted — a rollback is evidence.

## 6. Hotfix

For NC-A only (a wrong fact is live): fix, run the gate, deploy, record in REG-07 as `hotfix`
with a link to the NC. Do not batch an NC-A into the next feature release.

## 7. Change control for shared components

A change to a shared component or the page spine is design work (ISO 9001 §8.3): inputs,
outputs, review of empty states, verification on one page, then a regression list of ten URLs
checked before rollout. Never convert a hundred pages in one commit.
