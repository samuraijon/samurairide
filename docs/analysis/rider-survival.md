# Career survival — `CH-008` / `DT-011`

> Estimate card. Owner: Methods Reviewer · written 2026-12-08 · recipe `scripts/rider_careers.py`
> · data `DS-006` (Korf 2023, CC BY 4.0) · chart `src/pages/charts/rider-survival.astro`.

## Unit and data

| | |
|---|---|
| Unit | one rider, identified by (fullname, country) |
| Rows read | 4,466,832 — every UCI discipline |
| Road rows | 3,605,643 |
| Road rows inside the window | 3,335,367 (2010–2020) |
| Excluded | 19,247 rows for 2009 and 251,003 for 2021, counted and reported |
| Riders | **51,861** |
| Observed career ends | 42,212 |
| Right-censored | **9,649** (18.6%) |

**The deposit has no rider identifier.** The columns are sport, discipline, classification,
competition, location, category, year, class code, rank, full name, last name, first name,
country, team, gender, age, result and points. Identity is therefore `(fullname, country)`. This
is the strongest key the source supports and it is imperfect in both directions: a rider who
changes nationality or whose name is spelled two ways becomes two riders; two riders who share
a name and country become one. The chart and this card say so; the estimate never claims more
precision than the key allows.

A consequence worth stating: `DT-007` counted 51,736 distinct rider names; this table has 51,861
(name, country) pairs. The difference is the identity rule, not a data error.

## The estimate

Kaplan–Meier on observed career length, `duration = last_year − first_year + 1`, with a Greenwood
95% interval.

| Years observed | Still racing | 95% CI | At risk |
|---|---|---|---|
| 1 | 58.6% | 58.1–59.0 | 51,861 |
| 2 | 42.8% | 42.3–43.2 | 27,724 |
| 3 | 33.9% | 33.4–34.3 | 18,877 |
| 5 | 22.2% | 21.8–22.6 | 10,053 |
| 10 | 5.7% | 5.5–6.0 | 1,843 |

**Median observed career: 2 years.** 41.4% of riders appear in exactly one year.

## Three biases, and which way they push

1. **Left truncation.** The window opens in 2010. A rider already racing in 2004 is seen only
   from 2010, so short observed durations are over-counted and the curve is biased **downward**.
   This is not ignorable and cannot be corrected without pre-2010 placements (`GR-015` records
   why those are not held).
2. **Censoring.** A rider whose last year is 2020 is still active; the survival curve treats the
   career as at least that long. 9,649 riders are censored. Ignoring them would bias the curve
   **downward** further.
3. **Leaving the file is not retirement.** A rider who moves to track, cyclocross or mountain
   biking disappears from the road rows and is scored as an event.

## What this cannot say

- It cannot say how long a *professional* career lasts. The file mixes juniors, amateurs and
  one-day entrants with WorldTour riders, and carries no professional status.
- It cannot say when a career began, only when it was first seen.
- It cannot separate retirement from injury, transfer, or a gap in the source.

## Falsifier

Add a professional-status field or pre-2010 placements. If the first-year drop flattens once
one-day entrants are removed, the finding is about entry into the file, not about careers — and
the chart's title would have to change.

## Reproduce

```
python3 scripts/rider_careers.py
```

Writes `DT-011` (`data/derived/rider-careers.csv`), `data/derived/rider-survival.json` and the
manifest. The gate verifies the manifest hash and row count (`qms-check` rule 3).
