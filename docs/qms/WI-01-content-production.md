# WI-01 — Producing a page

| Document | WI-01 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 8.1, 8.5.1, 8.5.2 |

The step-by-step for one place, one route or one climb, from a blank file to a release. If a
step is skipped, say so in the release record rather than pretending it happened.

## 1. Choose and scope

- One place, one page. A route is a card, not a page, unless it earns one.
- Check the minimum-data rule: 3 sourced routes, 2 bases, a station record, a transfer.
- If the data does not exist, the output is a `wanted` entry, not a page.

## 2. Gather and register (PR-01)

- Find the authority for each figure: distance, ascent, grade, season, transfer, cost.
- Register each source with an S-ID before writing a sentence that uses it.
- Archive anything that could vanish.

## 3. Draft (P2)

- Standfirst first: one sentence, ≤ 25 words, saying what the page is for.
- Hook: why here, why now, what is surprising. 90–120 words.
- Facts in modules, prose for judgement. Never a number without its source.
- The tense rule: planned pages use the present about sources, the conditional about riding.
- Write the discussion before the verdict: what is this place bad at?

## 4. Verify (PR-02)

- Four tests: evidence, arithmetic, date, consistency.
- Check the page against its cards; check a card against the climb it names.
- Where something cannot be verified, write the absence.

## 5. Photographs

- Licence on the allowlist (CC0, CC BY, CC BY-SA, public domain, own work).
- Alt text that describes the place, not the mood.
- Credit the author and the licence; “no photograph yet” is a valid output.

## 6. Build and check

```bash
bun run qms:check      # sources, licences, citations, staleness, claim lint
bun run build
bun run check:links --internal-only
bun run qms:a11y
```

## 7. Checklist and release

- FRM-01 completed for the page.
- REG-07 row written: release, date, commit, pages, gate, by.
- If a figure changed after publication, a dated correction line and an NC.

## 8. Stop rules

- Three sources cannot be found → no page.
- A licence is unclear → link only, or omit.
- A claim would need a measurement we cannot make → label it modelled, or cut it.
- The verdict would be the same for every place → the page is not ready; it has no argument.
