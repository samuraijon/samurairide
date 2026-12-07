# PR-02 — Verification and traceability

| | |
|---|---|
| Document | PR-02 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-12-07 |
| Records | FRM-01, REG-01, REG-02 |

## 1. Purpose

Make every published claim checkable in two hops: page → claim → source.

## 2. What is a claim

Anything a reader could act on and later find wrong:

- numbers (distance, ascent, gradient, price, temperature, transfer time);
- identities (this is route A2; this is the official start);
- permissions (bikes on this train; this pass is open in June);
- superlatives (“the highest paved road”) — these are claims with a source or they are cut.

Opinion is allowed. It is labelled as opinion and never wears a number.

## 3. The four tests

Every claim passes all four before it publishes.

| Test | Question | Fail action |
|---|---|---|
| **Evidence** | Which S-ID says this, and does it say exactly this? | Source it or cut it |
| **Arithmetic** | Do the numbers reconcile? (ascent ÷ length ≈ average gradient; totals sum; ranges ordered) | Recompute or drop the derived figure |
| **Date** | When was this read, and is it still plausible? | Re-check or mark it stale |
| **Consistency** | Does the page agree with the card, the card with the climb, the climb with the map? | Fix the outlier, log an NC-B |

## 4. Recording

- The page or card carries `source` (publisher, url, checked) and `sourceId` (S-nnn).
- The S-ID must exist in REG-01 and match the URL — the gate enforces it.
- Claim IDs (C-nnn) are used where a page makes several distinct claims from different
  sources; the convention is one C-ID per paragraph that carries a number.
- Derived figures (our computed ascent, our gradient) are labelled *modelled* and name the
  inputs, never presented as the publisher's.

## 5. The tense rule

A page that has not been ridden uses the present tense about the *source* and the conditional
about the *ride*: “the Consell grades it medium”, “the descent is described as technical”.
Past tense (“we rode”, “the road was quiet”) is reserved for a dated field note. This is the
cheapest honesty control on the site: a reader can hear the difference.

## 6. Absence

A missing fact is stated, not smoothed over:

- no route card → “No route card yet.” and a link to what exists;
- no field note → “Nothing written up yet.”;
- no verified hotel → “No hotel has been verified” and a search link, not a fake pick.

An empty state is a valid output of verification.

## 7. Records

- FRM-01 checklist, completed before a page enters the release.
- Gate output — registered sources, missing IDs, stale dates.
