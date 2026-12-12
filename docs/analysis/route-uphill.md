# What share of a race route is uphill?

`CH-075`, built from `DT-026` (`data/derived/route-gradient.csv`). The table is a census of the
GPX deposit: 8,080 of 8,092 routes are at least 1 km long and carry a usable elevation trace.
Every route is smoothed over five points, and a 250 m window is moved along the trace. The share is
the distance whose window is at or above 4% gradient, divided by the route length.

## Result

- Median share: **7.66%** of route distance at 4% or steeper.
- 10th percentile: **0%**. 90th percentile: **21.87%**.
- **1,189** routes have no section at 4%; **1,041** spend at least a fifth of their distance
  there; **86** spend at least two fifths.
- The maximum is **99.45%** on the 9.8 km 2018 Tour de Romandie stage 3, a short uphill stage.

## Limit

The elevation is a DEM estimate, not a survey. A 4% threshold is a choice: many 3.9% drags count
as flat. The deposit covers 2017–2023 only. The 50%+ group is mostly short hill climbs and time
trials, so the tail is a different kind of route, not a scale of difficulty.

## Reproduction

`python3 scripts/route_gradient.py` writes `DT-026`; `scripts/emit_results.py` writes
`analysis/route-uphill/results.json`; `qms-check` rules 17, 18, 24, 25 and 26 check the register,
the reconciliation, the page, the printed figures and the mobile fallback.
