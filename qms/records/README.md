# Records

> QMS-REC-000 · rev 2 · owner: Quality Owner · effective 2026-12-18

Records are evidence, not narrative. Each is a CSV with a fixed header; one row per event; never edited after closure except to append a closure note.

## Release gate status

**Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 88 release-1 charts (AUD-010 covers 74; CH-075 to CH-088 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

`releases.csv` is the structured release-gate register. `PG-001` records the 2026-12-07 `release-01` gate. `PG-002` is `blocked`, with `site_version`, `data_version`, `audit`, `signed_role` and `signed` pending; its `note` field repeats the canonical statement above. `limitations.csv` holds the structured limit rows `LIM-001` to `LIM-018`, all `stated`. PLAN §31 is the single closure owner for every remaining limitation, blocked scope decision, deferred item and release-record row; this index points there and does not keep a second open-row table.

| File | Prefix | What it holds |
|---|---|---|
| `nonconformities.csv` | `NC` | Every failure, its containment, root cause and severity |
| `change-requests.csv` | `CR` | Every change to published data, method or process, with impact analysis |
| `corrective-actions.csv` | `CA` | The action taken for an NC and its effectiveness check |
| `audits.csv` | `AUD` | Internal audit index; full reports as `AUD-*.md` |
| `releases.csv` | `PG` | Release gate records: site/data version, gate, audit, signer and date; PG-002 is blocked with the canonical release-gate note |
| `management-reviews.csv` | `MR` | Quarterly review index; minutes as `MR-*.md` |
| `competence.csv` | — | Who may sign off at L1/L2/L3 and on what evidence |
| `limitations.csv` | `LIM` | Every owner or external limit that cannot be closed in the repo, with an owner and a trigger |

## Severity

- **major** — a published claim is wrong, unsourced, unlicensed, or a personal-data rule was broken. Blocks release; requires CAPA.
- **minor** — a process step was skipped without a wrong publication. Fix, record, check at next audit.
