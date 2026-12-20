# GoldenCheetah timeseries — storage decision and work plan

> Date: 2026-12-20 · Owner: Quality Owner · Status: active, post-release-1 dataset work
> Decision: keep **one** repository. Do not split GoldenCheetah across more GitHub
> repositories. Stream the 92 raw shards one at a time and commit only derived tables.

## Why more GitHub repositories do not solve this

The GoldenCheetah OpenData timeseries table is **92 parquet shards, 46,950,388,626
bytes (46.95 GB)**. The workspace volume is 37 GB with **20 GB free** on 2026-12-20.
Raw files also stay out of Git (`data/raw/` is gitignored), so repository count does not
change the disk available to the workspace.

GitHub is not a large-file store for this job:

- Git refuses any single file larger than **100 MiB**; a repository is recommended to stay
  under **1 GB**, and GitHub strongly recommends under **5 GB**
  ([about large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github)).
- Git LFS on GitHub Free includes **10 GiB of account-wide storage**, not 10 GiB per
  repository. 46.95 GB is about five times that quota, and a per-file LFS cap is 2 GB on
  Free/Pro ([LFS billing](https://docs.github.com/billing/managing-billing-for-git-large-file-storage/about-billing-for-git-large-file-storage),
  [LFS limits](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage)).
- Splitting one dataset over several repositories would not add LFS quota, would not add
  local disk, and would make the single source register, hashes and rebuild commands harder
  to keep in one place. It is not a good idea.

The project already has the right architecture: one repository for code and small derived
tables; raw data on the source (Hugging Face) or, when held, in a private object-store
mirror (`LIM-010`, non-GitHub). The owner declined GitHub as the raw-data mirror destination
in `CR-036`.

## What to do instead

The timeseries table is already hosted at
`https://huggingface.co/datasets/GoldenCheetah/opendata-test` and every shard has a byte
size and LFS SHA-256 in `DT-095` (`data/derived/goldencheetah-deposit.csv`). The recipe
`scripts/goldencheetah_timeseries.py`:

1. downloads **one shard at a time** into gitignored `tmp/goldencheetah-timeseries/raw/`;
2. checks its size and SHA-256 against `DT-095`;
3. streams the shard in parquet row groups with bounded memory;
4. writes a compact per-shard summary and deletes the raw shard;
5. merges the summaries into `DT-119` and updates `data/register.csv`.

Peak local disk for three workers is about **1.5 GB of temporary shard files**; total
network transfer is 46.95 GB once. No second repository, no LFS quota and no full raw copy
are needed. `LIM-016` stays as the accepted limit for the raw table (not held); each derived
chart is added through the normal catalogue and closure records.

## Reproduce

```sh
python3 -m pip install pyarrow numpy
python3 scripts/goldencheetah_timeseries.py --all --workers 3
python3 scripts/goldencheetah_timeseries.py --merge-only
```

Three workers need about 1.5 GB of temporary shard disk plus the 4.0 MB derived table.
Completed per-shard summaries in gitignored `tmp/` are skipped on a rerun; `--force`
rebuilds them.

## Work plan

| Step | Work | State |
|---|---|---|
| 1 | Record the storage decision: one repo, no multi-repo split; GitHub limits and workspace facts | done — this page |
| 2 | Add the shard verifier/streamer and build `DT-119`, one row per activity reaching 3,000 kJ, with early (<1,000 kJ) and late (>=3,000 kJ) time-weighted mean power | done — all 92 shards verified and streamed; 31,729 rides from 2,512,109 activities |
| 3 | Use `DT-119` for the H2 durability study; add a `PREREG` entry before testing the relationship and a chart only if the result is publishable | done — PR-002 at `73688ad`, `DT-120` (27,585 complete rides), `CH-089` at `/charts/durability/`; secondary work association failed as registered |
| 4 | Re-check H3 20 km TT pacing: register an explicit proxy rule before testing | done — PR-003 at `3bdda55` registered free-text time-trial activity titles (`activities.sport`), the 18–22 km band and quality thresholds; 8 of 92 timeseries shards streamed and deleted; `DT-121` (18 rides, 7 athletes), `CH-090` at `/charts/tt-pacing/`; the above-threshold start claim failed as registered |
| 5 | Reopen `LIM-016` only if the owner supplies a workspace or mirror with at least 47 GB free plus headroom | not reopened |

## Progress log

- 2026-12-20: completed the 92-shard stream with three workers. Every shard's size and
  SHA-256 matched `DT-095`; each raw shard was deleted after its row groups were read. The
  stream covered **13,295,542,039 samples** and **2,512,109 activities**. `DT-119`
  (`data/derived/goldencheetah-activity-work.csv`, 4.0 MB, sha256
  `2406ce7bb06ec4e8ef282089171750cc6f84bb0fc5c32e0d9b8158a9f36ac8e0`) holds **31,729 rides**
  at or above 3,000 kJ from **2,600 athletes**; **27,585** have both early and late windows
  of at least 600 s, power coverage of at least 95% and a `power_change_pct`. The meta and
  register row `DT-119` carry the same counts.
- The raw shard directory is empty after the run; only the small per-shard summaries in
  gitignored `tmp/goldencheetah-timeseries/summary/` remain for a resume. No new GitHub
  repository was created and no raw file was committed.
- 2026-12-20: H2 durability registered as PR-002 in `docs/analysis/PREREG.md` at `73688ad`
  before any outcome aggregate was computed. `scripts/goldencheetah_durability.py` filtered
  `DT-119` to the 27,585 complete rides (2,476 athletes) and wrote `DT-120`
  (`data/derived/goldencheetah-durability.csv`, sha256
  `c4b0f0bf7aa85a5b7bddb957806719adf8438d770d41a93237ce5f43feb6680d`). Median within-ride
  `power_change_pct` is -12.4% (95% athlete-cluster bootstrap CI -13.1% to -11.7%); 76.31% of
  rides declined and 55.92% fell by at least 10%. The secondary Spearman association with
  `work_kj` was positive (+0.1588, CI +0.1388 to +0.1790), so that pre-registered secondary
  expectation failed. Chart `CH-089` is `/charts/durability/`; no raw shard was fetched,
  held or committed.
- 2026-12-20: H3 20 km TT pacing re-checked and resolved. The held `activities.sport` field is
  free text that often holds the activity title, and 21 rides match a time-trial term in the
  18.0–22.0 km band. PR-003 was committed at `3bdda55` before any per-second outcome was read,
  fixing the title and session-modifier terms, `cp_setting` requirement, coverage floor, half-split
  rule, bootstrap and falsifier; the hash is recorded at `38d5c2b`. `scripts/goldencheetah_tt_pacing.py`
  removed one recovery-titled ride and one ride without `cp_setting` (19 candidates from 8
  athletes), then streamed only the 8 shards holding those athletes (7, 17, 21, 37, 56, 66, 79,
  91 of 92; verified against `DT-095`, deleted after reading). One candidate failed the 95%
  power-coverage floor, leaving 18 rides from 7 athletes in `DT-121`
  (`data/derived/goldencheetah-tt-pacing.csv`, sha256
  `d17948b8645860cd819764d9e6d1abccca518611fbde995492abdfaeddbdba1b`). Median first-half
  power is 54.35% of recorded CP (95% athlete-cluster bootstrap CI 53.40% to 107.90%), only
  27.78% start above CP (95% CI 8.57% to 85.71%), and median first-minus-second-half power is
  +2.35 W (CI -22.20 to +19.10 W; Bland–Altman mean -9.67 W, SD 30.12 W, LoA -68.71 to
  +49.37 W): the registered above-threshold claim failed and the result is descriptive only.
  Chart `CH-090` is `/charts/tt-pacing/`.
