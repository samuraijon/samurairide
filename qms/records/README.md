# Records

> QMS-REC-000 · rev 2 · owner: Quality Owner · effective 2026-12-18

Records are evidence, not narrative. Each is a CSV with a fixed header; one row per event; never edited after closure except to append a closure note.

## Release gate status

**Release gate status:** PG-002 is blocked, not signed: PR-005 requires an audit sample covering all 89 release-1 charts (AUD-010 covers 74; CH-075 to CH-089 were added later), a release manifest (site version, data version, script versions), and a signature by a permitted signer who did not author the content; LIM-011 human checks must also pass.

`releases.csv` is the structured release-gate register. `PG-001` records the 2026-12-07 `release-01` gate. `PG-002` is `blocked`, with `site_version`, `data_version`, `audit`, `signed_role` and `signed` pending; its `note` field repeats the canonical statement above and records the accepted `LIM-016` limitation. `limitations.csv` holds the structured limit rows `LIM-001` to `LIM-018`, all `stated`: `LIM-016` accepts the 46.95 GB GoldenCheetah timeseries table as out of scope for release 1 because it does not fit the 32 GB workspace, release charts use the GoldenCheetah files already held, and no release step depends on the remaining 92 files; `LIM-010` remains the raw-data mirror limit for held raw data only; its four-archive set, manifest, rclone/S3 mirror script and env template are ready and extract-verified, and only a private non-GitHub bucket and project secrets remain. `management-reviews.csv` records `MR-001` for that decision; the full review remains open under `LIM-015`. PLAN §31 is the single closure owner for every remaining limitation, blocked scope decision, deferred item and release-record row; this index points there and does not keep a second open-row table.

| File | Prefix | What it holds |
|---|---|---|
| `nonconformities.csv` | `NC` | Every failure, its containment, root cause and severity |
| `change-requests.csv` | `CR` | Every change to published data, method or process, with impact analysis |
| `corrective-actions.csv` | `CA` | The action taken for an NC and its effectiveness check |
| `audits.csv` | `AUD` | Internal audit index; full reports as `AUD-*.md` |
| `releases.csv` | `PG` | Release gate records: site/data version, gate, audit, signer and date; PG-002 is blocked with the canonical release-gate note |
| `management-reviews.csv` | `MR` | Quarterly review index; `MR-001` records the LIM-016 acceptance decision, with minutes in `MR-001.md`; full MR-001 remains LIM-015 |
| `competence.csv` | — | Who may sign off at L1/L2/L3 and on what evidence |
| `limitations.csv` | `LIM` | Every owner or external limit that cannot be closed in the repo, with an owner and a trigger |

## Severity

- **major** — a published claim is wrong, unsourced, unlicensed, or a personal-data rule was broken. Blocks release; requires CAPA.
- **minor** — a process step was skipped without a wrong publication. Fix, record, check at next audit.
