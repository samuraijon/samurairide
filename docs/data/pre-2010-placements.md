# Placements before 2010 — the decision (`GR-015`)

> Decision record. Owner: Quality Owner · date 2026-12-08 · closes `GR-015`.
> Revisit trigger: a documented licence, or an open dataset that covers 1903–2009.

## Decision

**Pre-2010 rider placements stay out of scope for release 1.** The project holds winners for the
Tour back to 1903 (`DT-001`) and rider-level placements from 2010 (`DT-007`). It does not hold
finishing positions for the 1903–2009 editions of the Giro, the Vuelta, the monuments or the
one-day races, and it will not acquire them by scraping.

## Why this is a decision and not a delay

The gap has been open since `GR-007` was partly closed, and it sat under a closed gap rather than
an open one, which is how an unresolved question stops being asked. The options were:

| Route | Verdict |
|---|---|
| ProCyclingStats bulk export | **No.** Its terms prohibit systematic extraction, and the EU database right protects a substantial investment in the compilation independently of the terms. Fact-level citation is permitted; a copied database is not. |
| Wikipedia and race-organiser pages | **Partial only.** They give winners and occasional podiums, not fields. Building placements from them would be a manual reconstruction of ~100 years of racing with no completeness guarantee. |
| UCI official archive | **No bulk route.** Results exist as per-event documents, citable one event at a time (`usage_basis: official-facts`), not as a downloadable corpus. A parser project with a pacing budget, and not one that closes this gap this year. |
| An academic dataset | **None exists that we can find.** The open UCI-wide deposits start in 2009 (Korf) or 2017 (UGent). |
| Licence PCS | **Open.** If ProCyclingStats grants a licence, the route reopens immediately and this decision is superseded. |

## What ships instead

- Tour winners 1903–2009 are complete and are charted (`CH-001`, `CH-002`, `CH-003`, `CH-006`).
- Every statement about a pre-2010 *field* is either avoided or explicitly marked as a winner-only
  statement. No chart on this site reports a pre-2010 placing it does not hold.
- The gap is named on the site rather than hidden: `/charts/` carries "Stage-level results, all
  eras" in the blocked list, with the reason.

## What would change it

1. A written licence from ProCyclingStats, or
2. a citable academic compilation covering 1903–2009 with a DOI we can cite (`academic-citation`
   basis — derived figures only, never the dataset), or
3. an organiser archive that publishes machine-readable results for the missing decades.

Until one of those arrives, "placements 2010–2026" is the honest coverage statement: 2010–2020
UCI deposit (`DS-006`, `DT-007`), 2017–2023 UGent (`DS-003`) and 2024–2026 UCI Competition API
(`DS-031`, `DT-109`). Pre-2010 placements are out of scope for release 1 by owner decision on
2026-12-08 (`GR-015`; `LIM-017`), and this is the range in the plan (§25, GR-007) and on the
charts.

## Records

- `GR-015` — closed 2026-12-08 with this decision.
- `GR-006` — course geometry before 2017 remains an accepted limit for the same reason.
- `PR-001` — the usage basis this rests on: `prohibited` provenance is not a permission problem to
  be solved later, it is a boundary.
