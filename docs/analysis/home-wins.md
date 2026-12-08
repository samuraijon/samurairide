# Home-win model — `GR-008`

> Model card for the first predictive model in the project. Owner: Methods Reviewer ·
> written 2026-12-08 · recipe `scripts/home_wins.py` · data `DT-007` / `DS-006` (CC BY 4.0).

## The question

If a professional road race is held in country X, how often is it won by a rider from X —
and does the UCI class of the race predict that better than the base rate alone?

This closes `GR-008` ("No predictive model"): a model trained on held data, with a stated
out-of-sample error and a null baseline. It is deliberately modest. A model that cannot beat
"always predict the average" is not a model, it is a table with extra steps, and the baseline
is what makes the difference visible.

## Unit and data

| | |
|---|---|
| Unit of observation | one race-year (a whole race, stages pooled) |
| Rows | 6,925 after exclusions |
| Source | `DS-006` — Korf (2023), UCI race results 2010–2020, Mendeley V2, CC BY 4.0 |
| Derived | `DT-007` (`data/derived/uci-road-race-years.csv`), `DT-010` (`data/derived/home-wins-by-class.csv`) |
| Target | home win = the winner's country equals the race's location country |
| Base rate | 35.9% in 2010–2017, 29.3% in 2018–2020 |

**Excluded:** `CN - National Championships` (2,824 race-years) and 4 rows with no winner
country. A national championship is contested only by that country's riders, so a "home win"
there is true by construction; keeping it would teach the model a tautology and inflate every
error metric. The exclusion is a design decision, not a data cleaning step, and it is stated on
the chart.

## Features

Intercept, year (centred at 2015, per 5 years), women's race (1/0), Junior (1/0), Under 23
(1/0), and a dummy for each UCI class with at least 150 race-years. The largest class
(`2.2 - Stages - Class 2`, 1,352 rows) is the reference level, so each class coefficient is
read against it.

## Fit and test

Logistic regression, fitted by iteratively reweighted least squares with a ridge penalty of
1e-6, 60 iterations maximum. The split is **by time**: trained on 2010–2017 (5,278 rows),
tested on 2018–2020 (1,647 rows). A random split would let the model see the same races in
both halves and overstate its accuracy.

## Results

| Metric (2018–2020 holdout) | Model | Null (train base rate) |
|---|---|---|
| Brier score | **0.2004** | 0.2116 |
| Log loss | **0.5886** | 0.6147 |
| AUC | **0.625** | 0.500 |

The model improves on the null by **5.3%** in Brier score. In-sample Brier is 0.2141 against a
null of 0.2301, so the gap is not a holdout artefact.

Coefficients of interest (log-odds, relative to a Class 2 stage race):

| Feature | Coefficient | Reading |
|---|---|---|
| `1.2 one-day` | +0.85 | a home rider is markedly more likely to win |
| `1.1 one-day` | +0.83 | same |
| `2.UWT stage race` | −0.75 | top-level stage races are the least local |
| `1.UWT one-day` | −0.78 | same |
| `2.Ncup stage race` | −1.10 | Nations' Cup: national teams, not national winners |
| women's race | −0.54 | fewer home wins, consistent with more international fields |
| year (per 5y) | −0.03 | the effect is not moving much across the decade |

## What this model does not do

- It does not use starters. The deposit has no start list, so the model cannot separate
  "few locals entered" from "locals entered and were beaten". That is the single biggest
  limitation, and it is the test that would settle the mechanism.
- A race's `location` is a country code, not a course. Nationality is not residence.
- Race-years pool stages, so a grand tour is one observation, not twenty-one.
- It predicts a probability, not a winner. At AUC 0.625 it is useful for describing a class
  gradient and useless for picking a rider.

## Falsifier

Add starter nationalities: if the class gradient vanishes once the share of local starters is
held fixed, the chart is measuring entry, not performance. Until then the finding is stated as
compositional.

## Reproduce

```
python3 scripts/home_wins.py
```

Writes `DT-010`, `data/derived/home-wins.json` (chart rows and fit) and the manifest. The gate
checks the manifest hash and row count (`qms-check` rule 3).
