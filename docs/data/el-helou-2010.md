# El Helou et al. (2010) — the speed-progression study

> `SRC-011` in `data/register.csv` · `usage_basis: academic-citation` · class C ·
> verified 2026-12-08 · refresh grade R3 (annual).

## The record

El Helou N, Berthelot G, Thibault V, Tafflet M, Nassif H, Campion F, Hermine O, Toussaint J-F.
"Tour de France, Giro, Vuelta, and classic European races show a unique progression of road
cycling speed in the last 20 years." *Journal of Sports Sciences* **28**(7):789–796, 2010.
DOI [10.1080/02640411003739654](https://doi.org/10.1080/02640411003739654). Author manuscript:
HAL [`hal-01753726`](https://insep.hal.science/hal-01753726).

## What it measures

Mean race speed (distance ÷ time) for the top ten riders of eleven European races — four
one-day classics, four stage races and the three grand tours — for **8,540 performances,
1892–2008**. Each race series is fitted with a piecewise exponential model; the change points
define performance periods.

## What this project takes from it

Two published **model estimates**, and nothing else:

| Period | Window | Asymptotic mean speed |
|---|---|---|
| 3 | 1960–1992 | 37.85 km/h |
| 4 | 1993–2008 | 40.26 km/h |

Plus, as context, the reported +6.38% improvement from period 3 to period 4 and the 41.19 ±
2.03 km/h value for 2008.

These are used in `DT-009` and chart `CH-006`, which plots **our own recomputed** Tour de France
series against them. The study's finding — a level shift after 1993 — is what is being
cross-checked, not its model.

## What it does not take, and why

- **No table or figure is reproduced.** The article is under publisher copyright; the figures
  above are quoted as published facts with a full citation, in the sense of a scientific paper.
- **No dataset is held.** There is no raw file, no derived table of the article's rows, and
  nothing in `data/raw/` from this source.
- **No Tour-specific prediction.** The asymptotes describe eleven races' top ten, not the Tour.
  `CH-006` says so on the chart, in the method line and in the caveat.

## Caveats a reader should carry

1. The study ends in 2008. Anything after that is outside its window, so `CH-006` tests the shape
   of the step, not the paper's fit.
2. The model is a mean over races with different lengths, profiles and fields.
3. The authors themselves say the cause of the period-4 rise cannot be identified from speed
   alone; they discuss equipment, tactics and pharmacology without resolving it.

## Refresh

Annual (`R3`). A citation does not change, but the record does: if the article is corrected or
retracted, `CH-006` must be withdrawn and the register row re-checked. That is the point of
holding it as a source row rather than a footnote.
