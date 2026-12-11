# Career survival read from the end backwards — B3

> `DT-080` / `CH-070`, built 2026-12-11. B3 was blocked because the catalogue said it needed
> per-rider-year results "not yet derived". `DT-011` already holds first and last season for all
> 51,861 riders, which is all a reverse survival curve needs: the event changes, not the data.

## Method

`scripts/reverse_survival.py` reads `DT-011` and runs Kaplan–Meier twice on the same durations:

| | Clock starts | Event | Censored |
|---|---|---|---|
| Forward (`CH-008`) | first season | last season before 2020 | still active in 2020 |
| Reverse | last season, running backwards | first season after 2010 | first season is 2010 |

The reverse curve therefore treats an observed debut as the event. A rider whose first season is
2010 is censored, because the career may have begun before the window and the reverse clock cannot
see the start.

## Result

| Year | Forward | Reverse | Difference |
|---:|---:|---:|---:|
| 1 | 58.6% | 60.5% | +1.9 points |
| 2 | 42.8% | 44.6% | +1.9 |
| 3 | 33.9% | 35.2% | +1.3 |
| 5 | 22.2% | 23.1% | +0.9 |
| 11 | 0% | 0% | 0 |

Both curves reach a median at **2 years**. The reverse reading sits about two points above the
forward one at the start and converges with it.

## What this means

The ten-year window is long compared with the median career, so length-biased sampling moves the
curve by less than two points and does not move the median. The forward curve is not materially
wrong; it is slightly conservative at short durations. That is a measured answer to a question that
was previously a caveat in `CH-008`'s caption.

It is not a claim that a professional career lasts two years. Both curves are within-window
statements about a record that starts in 2010.

## Limits

- One window (2010–2020): a career that began in 2005 or ended in 2023 is seen in part.
- Rider identity is (name, country); a nationality change splits one rider.
- A move to track or cyclocross looks like a retirement.
- The curve is unweighted: every rider counts once, not once per season.

## Files

- Recipe: `scripts/reverse_survival.py`.
- Data: `data/derived/career-reverse.csv`, `career-reverse.meta.json`.
- Chart: `src/pages/charts/reverse-survival.astro`.
- Upstream: `DT-011`, `data/derived/rider-careers.csv`.
