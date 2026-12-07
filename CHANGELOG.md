# Changelog

All published changes. Corrections are listed as corrections, not as improvements.

## release-01 — 2026-12-07

**Published.** Three charts on Tour de France history, built from DT-001 (98 editions, 1903–2026).

- `CH-001` Winning speed and route length — scatter with 1990–2026 OLS, distance small multiple.
- `CH-002` Age of the winner — scatter with ±4-year rolling median.
- `CH-003` Winning span — years between first and last title for repeat winners.

**Recorded as blocked, not approximated:** career survival (needs rider-season data with censoring), stage-level results across all eras (no open bulk source), doping "caught vs not" (no clean denominator).

**Corrections carried into this release**

- 2025 Tour distance corrected from 3,320 km (planned) to 3,301.9 km (as-ran); speed 43.68 → 43.44 km/h. `NC-001`, `CR-001`.
- Distance basis added to the dataset schema: `as_ran` | `as_reported`, with source and note per row. `CR-001`.
- Plan revision 6: QMS added, release gate formalised, design inputs defined. `AUD-001`, `CR-002`.
- Arithmetic claim about the slowest Tour corrected: the slowest is 55% of the fastest, and the fastest is 83% quicker. `NC-003`.

**Quality records**

- `qms-check`: pass (rules 1–4, 6, 8, 9).
- Build: 9 pages, no `NaN`, CSV and JSON endpoints served.
- Audit: `AUD-001` — plan partially conformed; corrective action `CR-002` closed.
