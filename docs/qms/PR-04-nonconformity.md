# PR-04 — Nonconformity and correction

| | |
|---|---|
| Document | PR-04 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Records | REG-06 |

## 1. Purpose

Catch wrong output, fix it fast, publish the correction, and change something so it does not
happen again.

## 2. Classes and service levels

| Class | Definition | Example | Fix within |
|---|---|---|---|
| **NC-A** | A reader could be misled or harmed | wrong distance, wrong price, wrong licence, wrong country | 24 hours |
| **NC-B** | A claim with no source, or an unsourced superlative | “the best climb in Spain” | 7 days |
| **NC-C** | Something broken | 404, missing image, unreadable map | 7 days |
| **NC-D** | Cosmetic | typo, spacing, inconsistent capitalisation | next release |

## 3. Correction, not deletion

- Fix the page.
- Add a dated correction line where the fact lives: “Corrected 12 Dec 2026: the ascent was
  990 m, not 1,090 m.”
- Add the entry to `/corrections/` when it exists.
- Log it in REG-06 with class, page, what was wrong, what changed.

## 4. Root cause and prevention

One line each. The prevention is always one of three things:

1. a **check** (a gate rule or a script assertion),
2. a **template change** (the shape makes the mistake impossible),
3. a **procedure edit** (the step that was skipped becomes explicit).

If the prevention is “be more careful”, it is not a prevention.

## 5. Repeat nonconformities

Two NCs of the same class in a quarter trigger a management review item. Three trigger a
change to the process, not another apology.

## 6. Complaints

A reader's email is an NC report with a free severity assessment. Reply within 48 hours even
when the fix takes longer. Thank them, fix it, tell them when it is live.
