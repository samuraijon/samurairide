# PR-07 — Change control

| Document | PR-07 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 6.3, 8.3.6 |

## 1. What counts as a change

| Class | Examples | Path |
|---|---|---|
| **Minor** | copy edit, new route card, new photo, typo | Direct to release (PR-03) |
| **Major** | schema field, shared component, page spine, URL structure, licence policy, scope | This procedure |
| **Emergency** | a wrong fact is live (NC-A) | Hotfix (PR-03 §6), then this procedure |

## 2. Impact assessment

Before a major change, answer in writing (five lines is enough, in the commit message):

1. **What changes** — component, field, URL, policy.
2. **How many pages** — count, not a guess.
3. **What breaks if it is wrong** — the reader-visible failure.
4. **How it is reverted** — revert commit, flag off, or both.
5. **Which requirement it serves** — R-nnn from the register.

## 3. Design review

A major change goes through PR-09 (inputs, outputs, empty states, verification). The review is
a checklist, not a meeting.

## 4. Pilot and regression list

1. Apply behind a flag or to one page first — Mallorca always carries the pilot.
2. Check the pilot's empty states: 0 items, 1 item, 5 items.
3. Before rollout, check a fixed list of ten URLs: `/`, `/destinations/`, one destination, one
   base, `/routes/`, one route, `/climbs/`, `/sources/`, `/about/`, `/404.html`.
4. Only then roll out. A hundred-page switch with no pilot is how a site breaks untraceably.

## 5. Records

| Change | Record |
|---|---|
| Minor | Release record REG-07 |
| Major | Commit message + REG-07 + decision in REG-11 if it changes policy |
| Emergency | NC in REG-06 + hotfix row in REG-07 |

## 6. Prohibited changes

- Changing a published figure without a source record (that is an NC, not an edit).
- Quietly deleting a page that has inbound links — redirect and record it.
- Loosening a gate check to make a release pass. Tightening is always allowed.
