# PR-09 — Design and development

| Document | PR-09 |
|---|---|
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Clause | ISO 9001 8.3 |

Applies to the **product** side: templates, components, schema, scripts. Prose follows PR-02,
not this procedure.

## 1. Inputs (8.3.2)

| Input | Where it comes from |
|---|---|
| The reader question | Brief contract; reader emails; search terms |
| Requirement IDs | Plan §2 (R-nnn) |
| Data actually available | REG-01; what the sources publish |
| Licence constraints | PR-01 §4 |
| Accessibility constraints | REG-13 |
| Platform constraints | Static build; no server; ≤ budget in §10 |

Inputs are written down before the design. “It would be nice” is not an input.

## 2. Outputs (8.3.3)

A component or schema change plus: the empty state, the mobile behaviour, the no-JS behaviour,
and the check that proves it.

## 3. Review (8.3.4)

Before build:

- Does it work with **0, 1 and 5** items?
- Is the absence stated in words when there is no data?
- Does it survive 390 px?
- Does it work with JavaScript off?
- Does every number it shows have a source path?

## 4. Verification (8.3.5)

`bun run build` + `qms:check` + `qms:a11y` on the pilot page. A design is not “done” because it
looks right in one state.

## 5. Validation (8.3.5)

Does it answer the reader's question? Evidence, in order of strength: a reader email saying it
did; a search query that lands and stays; a correction that stops recurring. Pageviews are not
validation.

## 6. Changes (8.3.6)

Design changes go through PR-07. A schema change that breaks existing content is a major change
and needs a migration path, not a bulk edit.
