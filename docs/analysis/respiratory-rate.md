# Respiratory rate — H4

> `DT-112` / `CH-088`, built 2026-12-18. H4 carried an executable status while Sport DB 2.0
> (`SRC-052`, `DS-029`, CC BY 4.0) was held but not read. The deposit's 12 cycling (CYC) sessions
> are now ingested as one row per participant and charted at `/charts/respiratory-rate/`.

## Method

- Source: `data/raw/sportdb/SportDB2.zip` (sha256 `b12b8a2a…`, matches the Mendeley API hash in
  `DS-029`), folder `SportDB2/CYC/S1` to `S12`, one `CRD1` session each.
- The BioHarness 3.0 `Data.BR` channel is the breathing-rate series at 1 Hz, in breaths/min.
  `Data.HR` and `Data.RR` are not used; the R-R channel is not respiratory rate and carries
  non-finite values in this folder.
- Rule (`scripts/sportdb_respiratory.py`):
  - parse the `Resting`, `Exercise` and `Recovery` start and end times from each `TrNote.txt`;
  - if a phase end is past the end of the series, clamp it to the last sample (S12 recovery is
    marked 2 seconds past the 3,957-sample record);
  - trim 60 seconds from both ends of every phase;
  - drop values outside 3–80 breaths/min as sensor artefacts: 4 values in the raw series
    (all 6,553.5), 2 of them inside the analysis windows;
  - `Dem.txt` gives age (18–60) and a binary `Sex` code (10 coded 0, 2 coded 1); both are
    copied to the table as sample context. The archive gives no label mapping for the code, and
    no subgroup comparison is made. Other `Dem.txt` fields are `NA` and are not copied;
    `S1`–`S12` are the source's anonymous subject codes;
  - each row is one participant: phase medians rounded to 2 decimal places, exercise minus rest
    (`rise_bpm`, 2 dp), exercise/rest ratio (3 dp), recovery-above-rest and
    recovery-above-exercise flags, analysed minutes and valid sample counts;
  - `rise_bpm` and `exercise_ratio` are computed from the unrounded phase medians before rounding.
- Table: `data/derived/sportdb-respiratory.csv` (12 rows, sha256 `301147b9…`), metadata in
  `data/derived/sportdb-respiratory.meta.json`. 51,932 of 56,254 raw 1 Hz samples are analysed.
- Descriptive census of the deposit's 12 cycling sessions; no model is fitted and no hypothesis
  test is run.

## Result

| Phase | Median of participant medians (breaths/min) | Range |
|---|---:|---:|
| Resting | 16.25 | 9.1–18.8 |
| Exercise | 34.05 | 28.9–45.55 |
| Recovery | 18.65 | 11.6–34.7 |

- Every participant rose from rest to exercise: median rise 18.27 breaths/min (18.275 before
  display rounding), median ratio 2.29 (2.2865; range 1.67–4.71).
- Recovery was above the participant's own resting median in 10 of 12 sessions; 11 of 12 fell
  below exercise. S5 stayed above exercise (recovery 34.7 against exercise 32.5); S1 and S7 sat
  slightly below rest.
- Recovery windows after trimming ranged from 3.2 to 40.8 minutes (S7 40.8; S4 19.1; S11 15.1;
  S12 9.5; eight sessions under 5 minutes), so the recovery medians describe unequal windows.

## Limits

- 12 healthy adults aged 18–60 (10 coded sex 0, 2 coded sex 1), one outdoor loop each (13.9 km,
  473 m elevation as described in the deposit paper); one session per participant and no repeat
  measures.
- Chest-strap breathing-rate estimate at 1 Hz, not laboratory gas analysis; phase boundaries are
  stopwatch marks and phase lengths are uneven.
- No subgroup is compared: the sample is small, and the archive gives no label mapping for its
  binary sex code.
- Power, speed, distance and weather are not joined; the chart cannot explain the S5 recovery
  value or test a fitness effect.

## Files

- Recipe: `scripts/sportdb_respiratory.py`.
- Table: `data/derived/sportdb-respiratory.csv`, `data/derived/sportdb-respiratory.meta.json`.
- Chart: `src/pages/charts/respiratory-rate.astro`; results:
  `analysis/respiratory-rate/results.json`.
- Catalogue row: H4, moved from Executable to Executed on 2026-12-18.
