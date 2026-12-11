# DT-060, DT-061, DT-062 — who wins, how old the field is, and whether a win lasts

**Charts:** CH-052 `/charts/race-wins/`, CH-053 `/charts/peloton-age/`,
CH-054 `/charts/early-win/`. **Source:** Korf, *UCI race results 2010–2020*,
Mendeley Data V2 (`SRC-012`, CC BY 4.0). **Recipe:** `scripts/uci_rider_stats.py`.
One pass over 4,466,832 rows, 3,605,643 of them road, 3,335,393 inside the
2010–2020 window.

## What was asked

- **R4** — how many riders ever win a race?
- **R6** — is the peloton getting older?
- **R7** — does an early win predict a long career?

## The data trap this pass found

The deposit's `age` column is **not** the rider's age in the season. It is constant
for a rider across every year in the file: Jasper Philipsen is 23 in the 2016 rows
and 23 in the 2021 rows. He was born on 1998-03-02, so 23 is his age at the
extraction date, 2021-10-08. A naive median gave 36 years for 2010 and 26 for 2020,
which reads as a dramatic fall that did not happen.

**Rule adopted:** season age = column age − (2021 − season). After the correction the
2010 median is 25 and the 2019 median is 24. The rule is recorded in
`scripts/uci_rider_stats.py` and in both metas, so a later pass can re-check it
rather than rediscover it.

## DT-060 — share of ranked riders who won

One pass, ranked rows only. A winner is a rider with at least one rank-1 row in the
season. Identity is `(fullname, country)`; the deposit has no rider id.

- 51,861 distinct riders, 7,534 of them winners: **14.53%** overall.
- Season share: 12.45% (2010), 13.15% (2011), 12.79% (2012), 13.44% (2013),
  12.34% (2014), 13.26% (2015), 13.67% (2016), 12.66% (2017), 13.31% (2018),
  **14.23% (2019)**, 10.22% (2020).
- 2020 is a shortened season: 696 race-years and 9,649 ranked riders against 1,367
  and 15,344 in 2019. The lower share is a calendar effect, not a trend.

The count differs from DT-008 by up to 18 riders a season because DT-008 counts
distinct full names and this table counts (name, country) pairs. The difference is
stated in the meta; no row is imputed.

## DT-061 — median age of the field

- 3,332,678 ranked finishes carry a usable age; 2,685 are excluded by the 16–60 rule
  and counted. Coverage is 99.8% or better in every season.
- Median: 25 in 2010–2016, 24 in 2017–2019, 25 in 2020.
- Middle half (p25–p75): 22–29 in 2010, 21–28 in 2019, 22–29 in 2020.
- Mean: 25.61 in 2010, 25.71 in 2015, 24.89 in 2019, 25.67 in 2020.

The line is finish-weighted, not rider-weighted: a rider with 60 starts counts 60
times. The category mix (junior, under-23, elite) is not held constant. The honest
reading is that the middle of the UCI road field did not move by more than one year
between 2010 and 2020.

## DT-062 — first win and career length

Career length is `duration_years` from DT-011, the seasons seen inside 2010–2020.

| Group | Riders | Median | p25–p75 | 5+ seasons | Still active 2020 |
|---|---:|---:|---:|---:|---:|
| Won at 23 or younger | 4,757 | 5 | 3–8 | 58.9% | 50.0% |
| Won at 24 or older | 2,759 | 7 | 4–10 | 72.7% | 27.2% |
| Never won | 44,327 | 1 | 1–3 | 11.8% | 14.7% |
| Won, age unknown | 18 | 1 | 1–2 | 5.6% | 16.7% |

The data supports one descriptive statement: **riders with a win are seen in the
record for longer than riders without one**. The difference between early and late
winners is largely mechanical — a first win at 24 or older proves the rider was
already present — and the never-won group is dominated by one-day entrants. No
causal reading is made, and the page says so.

## Limits that ship with all three charts

- A rank is a finish. Riders who abandoned are absent; the denominator is finishers,
  not starters.
- Identity is (fullname, country). A second spelling splits one rider; two
  compatriots with one name merge.
- The window is 2010–2020. A career first seen in 2010 is left-truncated; a career
  still active in 2020 is right-censored.
- The deposit is the UCI record, not every race. A win outside it is invisible.
- Age is the deposit's own field, corrected to the season, and is not checked
  against a birth date.

## Reproduce

```sh
python3 scripts/uci_rider_stats.py
```

Writes `data/derived/rider-wins.csv` (DT-060), `peloton-age.csv` (DT-061),
`early-win.csv` (DT-062), each with a `.meta.json` carrying its sha256.
