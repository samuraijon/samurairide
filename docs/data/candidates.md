# Candidate queue — acquisition result (2026-12-18)

> Source: `data/candidates.csv` (6 rows) · manifest `data/manifests/acquisitions.csv` ·
> register `data/register.csv` · owner: Data Steward.

The rule applied is `PR-001` plus the workspace size budget: a candidate is acquired only when
its usage basis is open licence, official facts or academic citation **and** the files fit the
27 GB workspace. No candidate is left waiting for the owner to choose a topic.

## Result

| Candidate | Registry | Licence / basis | Size check | Decision | Evidence |
|---|---|---|---|---|---|
| LeTourDataSet | GitHub | MIT, `open-licence` | 4 CSVs, 1.31 MB — fits | **acquired** | `data/raw/letour/`; `SRC-046`, `DS-020`, `DT-086`, `DT-087`; all four files match the GitHub master blob hashes on 2026-12-18; 118 editions; 6/6 ingest checks; 198 cross-check rows (179 agree, 19 differ) |
| tw-cycling-data | GitHub | CC BY 4.0, `open-licence` | 4 files, 8.93 MB — fits | **acquired** | `data/raw/tw-cycling/`; `SRC-050`, `DS-026`; release `dataset-v2026.11.06`; sha256 matches `CHECKSUMS.txt` and `datapackage.json`; 210,691 rows × 20 columns, 2009–2026, 221 races, 317 race-years; JSON 210,691 records |
| GCRPD | Kaggle | Kaggle terms; derivative of CC BY 4.0 sources | not downloaded | **rejected** | duplicate of `DS-003`, `DS-006` and LeTourDataSet, all held directly |
| Cycling World Championships 1927–2024 | Kaggle | unknown; ProCyclingStats scrape | not downloaded | **rejected** | prohibited provenance: a bulk scrape of a competitor database |
| cyclingdata | CRAN/R package | unclear; ProCyclingStats scrape | not downloaded | **blocked** | no open licence and the source is gone: `jenslemb.github.io/cyclingdata` returns 404, no CRAN package, no GitHub repository under `jenslemb` (only `jenslemb/lactate`) on 2026-12-18 |
| UCI results and rankings | uci.org | `official-facts`; federation copyright on PDFs | no bulk file | **blocked** | the road results tab is a JavaScript page with no file or export links; no bulk download; facts are citable one event at a time; 2017–2023 placements are already held via `DS-003`; 2024–2026 would need a per-event parser project |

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
- The 92-file timeseries table (46,950,388,626 bytes) is not held: larger than the 27 GB
  workspace (`LIM-016`).
- Registered as `SRC-027`, `DS-022`, `DS-027`, `DT-095`; `DT-040` now reads
  `data/raw/goldencheetah/activities/part-00000.parquet` instead of `/tmp`.

### Other open sources in PLAN §25

| Source | Licence | Size | Location | Register |
|---|---|---|---|---|
| MMASH 1.0.0 (PhysioNet, doi:10.13026/cerq-fc86) | ODC ODbL 1.0, `open-licence` | 24.6 MB; 22 subjects, 153 zip members | `data/raw/mmash/`; `MMASH.zip` and `LICENSE.txt` match `SHA256SUMS.txt` | `SRC-051`, `DS-028` |
| Sport DB 2.0 (Mendeley Data V2, doi:10.17632/kzkjkt7mx2.2) | CC BY 4.0, `open-licence` | 177.8 MB; 504 zip members, 168 datasets, 11 sports, 12 cycling datasets | `data/raw/sportdb/`; both files match the Mendeley API sha256; fetched through the browser download because the public URL is behind a Cloudflare challenge | `SRC-052`, `DS-029` |

## Blocked items and what the owner must decide

| Item | Reason | What the owner must decide |
|---|---|---|
| GoldenCheetah timeseries table | 46.95 GB across 92 parquet files; larger than the 27 GB workspace (`LIM-016`) | Nothing for the held tables; to hold it, provide a larger workspace or choose the off-worktree mirror (`LIM-010`) |
| Raw-data mirror off this worktree | Needs a destination and access (`LIM-010`) | Where the mirror lives (for example Hugging Face or a GitHub release) and how access is given |
| UCI results 2024–2026 | No bulk export and no open licence; per-event PDFs only (`LIM-017`) | Whether to approve a per-event parser project; it is not a bulk download |
| cyclingdata R package | No open licence, source gone, ProCyclingStats provenance | No decision needed; it stays refused unless the author republishes with an open licence and non-PCS provenance |

## What changed in the repo

- `data/register.csv`: `SRC-050`, `DS-026`, `DS-027`, `SRC-051`, `DS-028`, `SRC-052`, `DS-029`
  added; `SRC-027`, `DS-022`, `DT-090`, `DT-095` updated.
- `data/manifests/acquisitions.csv`: one row per acquired bundle with provenance, licence, size,
  location and verification.
- `data/derived/tier0-inventory.csv`: 38 rows, 37 present, 1 missing (timeseries).
- `data/derived/goldencheetah-deposit.csv`: `held` now marks the 92 held files.
- `data/derived/rider-power.meta.json` and `scripts/riders_power.py`: read the held activities
  shard instead of `/tmp`.
- `STATUS.md`, `PLAN-V4.md` (rev 42), `docs/WORKLOG.md`, `qms/records/limitations.csv`
  (`LIM-016`, `LIM-017`), `qms/records/change-requests.csv` (`CR-035`),
  `qms/records/discovery-log.csv` (`DL-007`).
