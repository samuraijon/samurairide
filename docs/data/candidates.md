# Candidate queue — acquisition result (2026-12-18)

> Source: `data/candidates.csv` (6 rows) · manifest `data/manifests/acquisitions.csv` ·
> register `data/register.csv` · owner: Data Steward.

The rule applied is `PR-001` plus the workspace size budget: a candidate is acquired only when
its usage basis is open licence, official facts or academic citation **and** the files fit the
workspace (32 GB total; 22 GB free on 2026-12-18 at closure). No candidate is left waiting for the owner to choose a topic.

## Result

| Candidate | Registry | Licence / basis | Size check | Decision | Evidence |
|---|---|---|---|---|---|
| LeTourDataSet | GitHub | MIT, `open-licence` | 4 CSVs, 1.31 MB — fits | **acquired** | `data/raw/letour/`; `SRC-046`, `DS-020`, `DT-086`, `DT-087`; all four files match the GitHub master blob hashes on 2026-12-18; 118 editions; 6/6 ingest checks; 198 cross-check rows (179 agree, 19 differ) |
| tw-cycling-data | GitHub | CC BY 4.0, `open-licence` | 4 files, 8.93 MB — fits | **acquired** | `data/raw/tw-cycling/`; `SRC-050`, `DS-026`; release `dataset-v2026.11.06`; sha256 matches `CHECKSUMS.txt` and `datapackage.json`; 210,691 rows × 20 columns, 2009–2026, 221 races, 317 race-years; JSON 210,691 records |
| GCRPD | Kaggle | Kaggle terms; derivative of CC BY 4.0 sources | not downloaded | **rejected** | duplicate of `DS-003`, `DS-006` and LeTourDataSet, all held directly |
| Cycling World Championships 1927–2024 | Kaggle | unknown; ProCyclingStats scrape | not downloaded | **rejected** | prohibited provenance: a bulk scrape of a competitor database |
| cyclingdata | R package (copy at `will-ball/cyclingdata`) | MIT; published stage facts | 332 KB tarball, 320 KB `.rda` — fits | **acquired** | `data/raw/cyclingdata/`; `SRC-053`, `DS-030`, `DT-108`; original `jenslemb/cyclingdata` and pkgdown site return 404 on 2026-12-18; copy preserves Jens Lemb's commits (v0.2.0, MIT); `cyclingdata.rda` parses to 11,125 stages × 18 columns, 1903–2024, 11 races, 118 years; owner decision 2026-12-18: published stage facts, not PCS database content |
| UCI results and rankings | uci.org / UCI Competition API | `official-facts`; federation copyright on presentation and PDFs | 2,419 competitions, 26,805 events — fits | **acquired** | `data/raw/uci/api/`; `SRC-054`, `DS-031`, `DT-109`; seasons 2024: 786, 2025: 797, 2026: 836; 1,367,575 result rows (1,277,471 ranked), 35,382 distinct riders; 0 errors; `DT-109` 26,805 event rows; owner approved the per-event parser project on 2026-12-18 |

## Acquired details

### LeTourDataSet

- Four CSVs in `data/raw/letour/` (gitignored): `men_riders.csv`, `men_stages.csv`,
  `women_riders.csv`, `women_stages.csv`; 1,308,852 bytes.
- All four files match the GitHub `master` blob hashes on 2026-12-18.
- 118 editions (113 men 1903–2026, 5 women 2022–2026); 6/6 ingest checks pass; 198 cross-check
  rows against `DT-001`, 179 agree and 19 differ (the as-ran 2025 and 2026 routes).
- Licence: MIT. Registered as `SRC-046`, `DS-020`, `DT-086`, `DT-087`.

### tw-cycling-data

- Release `dataset-v2026.11.06` in `data/raw/tw-cycling/` (gitignored): `CHECKSUMS.txt`,
  `datapackage.json`, `tw-cycling-results.csv.gz`, `tw-cycling-results.json.gz`; 8,929,120 bytes.
- Licence: CC BY 4.0, stated in `DATASET.md`, `DATASET.en.md`, `docs/API.md`, `CITATION.cff`
  (`license: CC-BY-4.0`) and `datapackage.json` (`licenses: CC-BY-4.0`). There is still no
  `LICENSE` file; the licence is explicit in the dataset documentation and the machine-readable
  package metadata.
- Both data files match `CHECKSUMS.txt` and `datapackage.json` sha256. The CSV parses to
  210,691 rows × 20 columns, 2009–2026, 221 races, 317 race-years; the JSON parses to 210,691
  records. Names are masked (`name_masked`); no external identifiers.
- Registered as `SRC-050`, `DS-026`.

### GoldenCheetah OpenData (Tier 0, not a candidate)

- `data/raw/goldencheetah/` now holds the README, athletes table, activities table (9 shards,
  2,473,457,311 bytes), raw_json table (80 files, 2,772,164,506 bytes) and timeseries_exceptions
  file (3,683,410 bytes): 90 files, 5,249,305,227 bytes.
- Every file's sha256 matches the LFS sha256 in `DT-095`.
- The 92-file timeseries table (46,950,388,626 bytes; 46.95 GB) is not held: it does not fit
  the 32 GB workspace (22 GB free on 2026-12-18) and is an accepted out-of-scope limit for
  release 1 (`LIM-016`). Release charts use the GoldenCheetah files already held; nothing in
  release 1 depends on downloading the remaining 92 files.
- Registered as `SRC-027`, `DS-022`, `DS-027`, `DT-095`; `DT-040` now reads
  `data/raw/goldencheetah/activities/part-00000.parquet` instead of `/tmp`.

### cyclingdata

- Owner decision 2026-12-18: take the package again and use the published stage facts, not
  ProCyclingStats database content. The original `jenslemb/cyclingdata` repository and
  `jenslemb.github.io/cyclingdata` returned HTTP 404 on 2026-12-18. The copy at
  `will-ball/cyclingdata` preserves Jens Lemb's commits (v0.2.0, MIT, 2024–2025).
- `data/raw/cyclingdata/` (gitignored) holds the package tarball (332,419 bytes, sha256
  `9e1d909f…`), `data/cyclingdata.rda` (320,191 bytes, sha256 `3c61467b…`) and the parsed
  CSV (1,629,159 bytes, sha256 `d3dc721e…`; embedded newlines in `stage` collapsed to spaces).
- The R data frame parses to **11,125 stages × 18 columns**, 1903–2024, 11 races, 118 years,
  dates 1903-07-01 to 2024-09-08. It carries stage characteristics (race, year, stage, date,
  departure, arrival, parcours type, distance, vertical meters, profile score, startlist
  quality, winner speed, win type); it has **no rider-level result rows**.
- Licence: MIT (package). Usage basis: `open-licence`; the stage facts are used as published
  facts. Registered as `SRC-053`, `DS-030`, `DT-108`; derived table
  `data/derived/cyclingdata-stages.csv`.

### UCI road results 2024–2026 (Competition API)

- Owner approved the per-event parser project on 2026-12-18. The official UCI Competition
  API behind the uci.org results pages exposes road results per event.
- `scripts/uci_api_fetch.py` fetched all ROA competitions for seasons 2024, 2025 and 2026:
  2,419 competitions (2024: 786, 2025: 797, 2026: 836), 26,805 events with results,
  1,367,575 result rows (1,277,471 ranked), 35,382 distinct riders, 0 errors.
- Raw responses stay in `data/raw/uci/api/` (gitignored): competition lists, details,
  results-availability and event results per season, plus the flattened placements file
  `placements_2024_2026.csv.gz` (1,367,575 rows, sha256 `74cf033a9d4cb40378fd5983d1f32812bae512dd0872949890beedee2e733a64`).
- `scripts/uci_api_ingest.py` writes `DT-109` (`data/derived/uci-road-2024-2026.csv`),
  26,805 event rows, sha256 `1e303e48999b9fb775610caf7586ade44fce03a683e6cc86258759e4ab4cce92`. Registered as `SRC-054`, `DS-031`, `DT-109`.
- Licence/basis: `official-facts`; the UCI publishes the results and the site cites them as
  facts. 2017–2023 placements remain held via `DS-003`; 2010–2020 via `DS-006`.

### Other open sources in PLAN §25

| Source | Licence | Size | Location | Register |
|---|---|---|---|---|
| MMASH 1.0.0 (PhysioNet, doi:10.13026/cerq-fc86) | ODC ODbL 1.0, `open-licence` | 24.6 MB; 22 subjects, 153 zip members | `data/raw/mmash/`; `MMASH.zip` and `LICENSE.txt` match `SHA256SUMS.txt` | `SRC-051`, `DS-028` |
| Sport DB 2.0 (Mendeley Data V2, doi:10.17632/kzkjkt7mx2.2) | CC BY 4.0, `open-licence` | 177.8 MB; 504 zip members, 168 datasets, 11 sports, 12 cycling datasets | `data/raw/sportdb/`; both files match the Mendeley API sha256; fetched through the browser download because the public URL is behind a Cloudflare challenge | `SRC-052`, `DS-029` |

## Blocked or accepted items and what the owner must decide

| Item | Reason | What the owner must decide |
|---|---|---|
| GoldenCheetah timeseries table | 46.95 GB across 92 parquet files; does not fit the 32 GB workspace (22 GB free on 2026-12-18); accepted out-of-scope limit for release 1 (`LIM-016`); release charts use held GoldenCheetah files and no release step depends on the remaining 92 files | Accepted; no action for release 1. Reopen only if a larger workspace, or an expanded LIM-010 mirror scope, with at least 47 GB free plus headroom is supplied (PLAN §31, `LIM-016`) |
| Raw-data mirror off this worktree | Local mirror set ready (`backups/mirror/`: 4 archives, 6.26 GB; manifest `data/derived/raw-mirror-manifest.json`; `scripts/mirror_raw.py`; template `mirror.env.example`); only a private non-GitHub bucket and project secrets remain (`LIM-010`); the owner declined GitHub as the destination on 2026-12-18; covers held raw data only, not the accepted unheld `LIM-016` table | Create bucket and add secrets; see `docs/mirror.md` and PLAN §31 (`LIM-010`) |
| Road placements before 2010 | Out of scope for release 1 (owner decision 2026-12-08, `GR-015`; no open bulk source; `LIM-017`) | No action now; reopen only on the inputs in PLAN §31 (`LIM-017`) |

## What changed in the repo

- `data/register.csv`: `SRC-050`, `DS-026`, `DS-027`, `SRC-051`, `DS-028`, `SRC-052`, `DS-029`,
  `SRC-053`, `DS-030`, `DT-108`, `SRC-054`, `DS-031`, `DT-109` added; `SRC-027`, `DS-022`,
  `DT-090`, `DT-095` updated.
- `data/manifests/acquisitions.csv`: one row per acquired bundle with provenance, licence, size,
  location and verification (9 rows).
- `data/derived/tier0-inventory.csv`: 38 rows, 37 present, 1 missing (timeseries).
- `data/derived/goldencheetah-deposit.csv`: `held` now marks the 92 held files.
- `data/derived/cyclingdata-stages.csv` (`DT-108`) and `data/derived/uci-road-2024-2026.csv`
  (`DT-109`) added; `scripts/cyclingdata_ingest.py`, `scripts/uci_api_fetch.py` and
  `scripts/uci_api_ingest.py` added.
- `data/derived/rider-power.meta.json` and `scripts/riders_power.py`: read the held activities
  shard instead of `/tmp`.
- `STATUS.md`, `PLAN-V4.md` (rev 43), `docs/WORKLOG.md`, `docs/data/uci-results.md`,
  `qms/records/limitations.csv` (`LIM-010`, `LIM-016`, `LIM-017`),
  `qms/records/change-requests.csv` (`CR-035`, `CR-036`),
  `qms/records/discovery-log.csv` (`DL-007`, `DL-008`).
