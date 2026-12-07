# Traceability — requirement → page → check → record

| | |
|---|---|
| Document | REG-03 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-03-07 |

Shorter than the manual, and the part that is actually enforced.

## The chain

```
S-nnn   source        src/data/sources.ts     publisher, licence, accessed, usedFor
  ↓
C-nnn   claim         page text              "A2 is 96 km / 990 m"
  ↓
R-nnn   requirement   plan §2                "distance is attributed to the publisher"
```

A reader-visible number must be reachable in **two hops**: page → claim → S-ID. If it is not,
it does not publish.

## What is enforced by code

| Check | Where | Failure mode | Record |
|---|---|---|---|
| Every cited URL is registered | content frontmatter | gate closes | REG-07 |
| `sourceId` matches the URL | content frontmatter | gate closes | REG-07 |
| S-IDs unique and well-formed | REG-01 | gate closes | REG-01 |
| Every active source is cited somewhere in `src/` | register ↔ site | gate closes | REG-07 |
| No pending source is quietly published | register ↔ site | warning | REG-07 |
| Photo licence publishable | frontmatter | gate closes | REG-07 |
| Attribution fields present | frontmatter | gate closes | REG-07 |
| Sourced card's prose does not outrun its own figures | routes/climbs body | warning (advisory) | REG-09 O-11 |
| Nothing stale | `verifiedAt` | warning | REG-07 |
| Links resolve | built HTML | gate closes | REG-07 |
| Structure accessible | built HTML | gate closes | REG-13 |

## Requirement matrix — R1 to R24

Every requirement in the plan's register now maps to somewhere in the repo and something that
checks it. Status is the requirement's own state, not the QMS's: a mapped requirement can still
be unfinished work (R3, R5, R6, R9, R14, R15, R18, R22).

| ID | Implemented in | Checked by | Record | Status |
|---|---|---|---|---|
| R1 | `global.css` `--accent #4a7ebb` | Design review; token grep | — | done |
| R2 | `global.css` tokens, no lime | Token grep | — | done |
| R3 | Destination page layout | FRM-01 + visual review | checklist | partial — equal grids remain |
| R4 | Components at 390 px | Manual, not re-measured | — | done, unverified this quarter |
| R5 | `Map.astro`, `RouteTerrain.astro` | Audit item; hardcoded hex still present | REG-06 | open — mapped, not fixed (P5) |
| R6 | Duplicated `COLOURS` objects | Audit item | REG-06 | open — mapped, not fixed (P5) |
| R7 | Collections: 5 destinations, 13 routes, 11 climbs, 12 bases | Content counts in gate output | REG-09 | partial |
| R8 | `/when-to-go/` + 12 month pages | Link check (month hub both ways) | REG-07 | done |
| R9 | `stays` collection, honest empty state | FRM-01 item 5 | checklist | partial — no verified stays |
| R10 | `/explore/` | Link check | REG-07 | done |
| R11 | `/terms/`, `/privacy/`, `/cookies/`, `/disclosure/` | Link check | REG-07 | done |
| R12 | `source`/`sourceId` + gate | `qms:check` | REG-07 | done — enforced |
| R13 | Terrain profiles, guide bodies | Link check | REG-07 | done |
| R14 | Terrain generator outside repo | — | — | blocked |
| R15 | `ridden.json` | Import script | — | blocked — no export |
| R16 | Disclosure page | Link check | REG-07 | partial — no sponsor slot |
| R17 | `docs/monetisation.md` | Document review | — | decided |
| R18 | Plain search links, labelled | Manual | — | blocked — no accounts |
| R19 | — | — | — | deferred (P8) |
| R20 | Build + link check | `qms:release` | REG-07 | done |
| R21 | Components at 390 px / 44 px | a11y gate (structure only) | REG-13 | done, manual pending |
| R22 | — | — | — | blocked — no device |
| R23 | `docs/`, `docs/qms/` | Document register | REG-04 | done |
| R24 | This workspace | Build runs here | REG-07 | resolved |

## Adding a figure

1. Read the source; register it if new (PR-01).
2. Add `source` and `sourceId` to the content file.
3. If derived by us, label it **modelled** and name the inputs.
4. `bun run qms:check` — it will reject an unknown URL or a mismatched ID.
5. Run the release gate (PR-03) and record it.

## Adding a page type

Every new template inherits FRM-01. If it shows a number, its schema needs `source`/`sourceId`
before it can ship.

## Where the records live

| Record | File |
|---|---|
| Sources | `src/data/sources.ts`, rendered at `/sources/` |
| Requirements | plan §2, this matrix |
| Releases | `docs/qms/releases.md` |
| Verification detail | `docs/qms/verification-log.md` |
| Nonconformities | `docs/qms/nonconformities.md` |
| Decisions | `docs/qms/decisions.md` |
