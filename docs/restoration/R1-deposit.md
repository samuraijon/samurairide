# R1 — deposit re-acquired and verified

> `GR-013` R1. Done-when: *manifest row with sha256; `n` stated and published.*
> Evidence: `verification/deposit-hashes.txt`, produced by `python3 scripts/verify_deposit.py --write`.

## The check, not the claim

A register row with a hash is a claim until something re-hashes the bytes. The script reads
`data/register.csv`, hashes each held retrieval in 1 MiB chunks (nothing is loaded whole), and
exits non-zero on a mismatch or a missing file. Run on 2026-12-08:

| Retrieval | File | Bytes | sha256 | Result |
|---|---|---|---|---|
| `DS-001` | `data/raw/tour-winners.html` | 830,201 | `bd194642…4e1ec` | ok |
| `DS-003` | `data/raw/ugent/race_results_2017_2023.csv` | 76,292,032 | `faf0e837…125ef` | ok |
| `DS-004` | `data/raw/ugent/structured_course_data.csv` | 966,661 | `99ba6b18…4c3fc` | ok |
| `DS-005` | `data/raw/ugent/gpx_files.zip` | 402,527,012 | `d3c83163…99003` | ok |
| `DS-006` | `data/raw/uci/results_2021_10_08.csv` | 727,417,652 | `9c2e62ff…ebcdb` | ok |
| `DS-002` | — | — | — | **gap**: Wikidata API responses were never archived |

**5 files checked, 0 failures.** The one gap is named rather than hidden: `DS-002` is an API batch
whose responses were not stored, so `DT-001` can only be rebuilt by re-running the query, not by
re-hashing a file. That is recorded in the register notes and counts against `GR-014`, not against
R1's hash check.

## `n` stated and published

R1 also asks that the sample size be stated and published, not left in a script:

| Table | `n` | Where it is published |
|---|---|---|
| `DT-001` Tour winners | 98 editions | `§27` figure block, every Tour chart caption |
| `DT-003` corpus | 8,094 editions, 6,378 with results | `§27`, `/data/` |
| `DT-007` UCI race-years | 9,749 | `§27`, `CH-007` method line |
| `DT-008` coverage by year | 11 years, 3,335,389 placements | `§27` |
| `DT-002` jersey palettes | 103 | `§27` |
| `DT-011` rider careers | 51,861 riders | `CH-008` caption and card |
| `DT-012` route geometry | 203 routes sampled of 8,092 | this file and `docs/restoration/R2-routes.md` |

## What R1 does not cover

The deposit is a 2023 snapshot and organiser GPX files rotate. `DS-005` is verified byte-for-byte
against what we asked for, not against what the 2023 race actually rode. `§21` capture-on-sight is
satisfied for the bytes we hold and not for any route we do not.
