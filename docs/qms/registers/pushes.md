# REG-21 — Push ledger

| | |
|---|---|
| Document | REG-21 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-08 |
| Next review | 2027-06-08 |

Every commit that leaves this checkout is recorded here. `bun run qms:push` is the supported way
to publish: it pushes `HEAD` to `origin/main`, reads that branch back with `git ls-remote`, and
writes a row **only** when the remote tip equals the local commit. A push that fails, or that
cannot be read back, writes nothing and exits non-zero. This file is therefore evidence, not
intent.

## 1. The rule (D-021)

1. Every iteration ends in one commit (D-019) and one push.
2. The push is made with `bun run qms:push`, from a clean tree. The step refuses a dirty tree:
   a gate that passes on an uncommitted tree proves nothing about what was published.
3. A row may only say `verified` when the remote branch was read back after the push and matched
   the local commit SHA.
4. The credential is never stored here. `qms:push` reads an optional `GITHUB_TOKEN` from the
   environment and passes it to git through a throwaway credential helper, so nothing lands in
   `.git/config`, in argv or in a log. Repository secrets belong in Settings → Project settings →
   Secrets, never in a file in this repository.
5. A blocked push is recorded in §4 with its evidence and dated. It is not written into §3.

## 2. Remote

| Remote | URL | Published branch | Why |
|---|---|---|---|
| `origin` | `https://github.com/samuraijon/samuraibike.git` | `main` | Canonical public record of the source and the host for the monthly Actions workflow |

The repository is private and was created on 6 December 2026. Its `main` tip at setup was
`931a789`, which is this branch's root commit, so publishing is a fast-forward, not a rewrite of
published history.

## 3. Ledger

| Pushed at (UTC) | Commit | Remote | Branch | Remote tip before | Result |
|---|---|---|---|---|---|
| — | — | — | — | — | no verified push recorded yet |

## 4. Blocked attempts

Kept so the gap is a record rather than a memory. A blocked attempt is never counted as a push.

| Date (UTC) | Commit | Blocked by | Evidence |
|---|---|---|---|
| 2026-12-08 | local `main` work after `627d0ad` | no git credential in this environment | `qms:push` → `fatal: could not read Username for 'https://github.com': No such device or address`, exit 1, and no row was written here; `git ls-remote origin` fails the same way; `ssh -T git@github.com` → `Permission denied (publickey)`; no credential helper on `PATH`; `GITHUB_TOKEN` unset. Unblock: add `GITHUB_TOKEN` (Contents: read and write) under Settings → Project settings → Secrets, then run `bun run qms:push` |

## 5. What this does not prove

A verified row proves the remote branch carries that commit. It does not prove the site builds or
deploys: that is `bun run qms:release` and, later, the host's own build. Deployment is P7 and has
no account yet.
