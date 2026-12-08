# Changelog

All published changes. Corrections are listed as corrections, not as improvements.

## rev 17 — 2026-12-08

**Repository established.** The project is now cloned from `github.com/samuraijon/samuraibike`,
with `main` at this branch's head. The repository's earlier `main` (the trip-brief site) is
preserved intact on the branch `archive/trip-briefs`, and nothing was deleted.

- `GR-001` closed: `origin/main` equals `HEAD`.
- `NC-004` and `CA-004` closed on their own closure test, not on the existence of a remote: a
  fresh clone installed from the lockfile and rebuilt all 13 pages, including `CH-006`, with no
  help from the worktree it came from.
- `GR-013` R0 recorded as done. R1–R5 of the restoration programme still have no completion
  artefact, and `GR-017` (a scheduled refresh runner) is unblocked but unbuilt.

**Access note.** The push uses a repository-scoped write deploy key (`freebuff cloud push (chat
2ae8d69e)`, key id 172461174) because no `GITHUB_TOKEN` was present in the environment. It can be
removed from the repository's Settings → Deploy keys at any time; doing so breaks only future
pushes from this chat.

## rev 16 — 2026-12-08

**Published.** Two more charts, one of them on the first source held under the academic-citation
basis, plus the project's first predictive model with an out-of-sample error and a null baseline.

- `CH-006` The published speed plateau, and the Tour since 2008 — the Tour's recomputed winner
  speeds against the two asymptotic means published by El Helou et al. (2010), 37.85 km/h for
  1960–1992 and 40.26 km/h for 1993–2008. The 2009–2026 median is 40.56 km/h. `SRC-011`, `DT-009`.
- `CH-007` Do locals win local races? — home-win share by UCI class across 6,925 race-years,
  2010–2020, with Wilson intervals. 34% overall, 51% at Class 1 one-days, 17% at WorldTour
  one-days, 6% at the World Championships. `SRC-012`, `DT-010`.
- `GR-008` closed with the home-win logistic model: trained 2010–2017, tested 2018–2020, Brier
  0.2004 against a 0.2116 base-rate null (5.3% better), AUC 0.625. Model card in
  `docs/analysis/home-wins.md`.
- `GR-019` closed: `SRC-011` is held on `academic-citation` with a full `Cite:` string and DOI,
  and `CH-006` is derived from it. The basis is now proven by use.
- `GR-015` closed by decision: pre-2010 placements stay out of scope, with the reasons and the
  revisit trigger in `docs/data/pre-2010-placements.md`.
- `GR-018` closed: the first discovery sweep ran (6 queries, 6 candidates decided).

**Corrected.** `qms-check` rule 2 rejected any `academic-citation` row whose `url` was not an
http(s) locator. A derived table's `url` is a local path by definition, so `DT-009` could not
satisfy it even with the DOI in its notes. The check now matches §30 — "a stable URL or DOI" —
and asks for the DOI in `notes` for derived rows.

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
