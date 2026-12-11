# The Soup — D1

> `DT-082` / `CH-071`, run 2026-12-11. D1 was blocked because §16 requires the variable dictionary
> to be committed **before** the screen runs. It was: `docs/analysis/soup-dictionary.md` at
> `1a450f3`, 13 variables, 73 pairs, five fixed exclusions.

## Method

| Step | Rule |
|---|---|
| Unit | race-edition, 2017–2023, 5,791 editions with all route and result fields |
| Variables | 13: distance, total climb, climb per km, lowest and highest point, paved share, cobbled share, starters, finishers, finish rate, winning speed, share at 6%+, steepest km |
| Exclusions | 5 definitional pairs (distance × speed, starters × finishers, and the three finish-rate identities) |
| Test | Spearman ρ on complete pairs, Fisher-z p, Benjamini–Hochberg q = 0.05 across all 73 |
| Permutation | 10,000 shuffles for every BH hit and every pair above the tenth largest \|ρ\| |
| Season control | partial Spearman by rank residualisation |
| Split-half | 2017–2019 against 2020–2023 |

## Result

- **55 of 73 pairs pass** BH at q = 0.05.
- Every permutation p is **0.0001** (no shuffle reached the observed value).
- The partial correlations differ from the raw ones by **less than 0.01** everywhere.
- Strongest: share at 6% or steeper × steepest kilometre, **ρ 0.882**, n 5,791.
- Strongest negative: climb per km × winning speed, **ρ −0.572**.
- 18 pairs fail, and **10 of those are exactly zero** because finish rate is constant.

## The defect that the screen exposed

`finishers` equals `starters` on all 6,378 rows of the corpus. Finish rate is therefore 100 for every
edition, and its ρ with anything is 0 by construction. The dictionary was frozen before the run, so
it was not edited afterwards; the page reports the zero and says why. A later dictionary version must
either find a real finisher count or drop the variable.

## What the screen means

The parcours variables are one family, not thirteen independent facts. A later model can keep one or
two climbing measures and lose little. The screen cannot say that climbing causes a slower race: a
hilly route, a high finish and a steep kilometre are three views of the same terrain.

## Files

- Dictionary: `docs/analysis/soup-dictionary.md` (commit `1a450f3`).
- Recipe: `scripts/soup.py`, with the shuffle in `scripts/perm_spearman.c`.
- Data: `data/derived/soup.csv` (73 rows), `soup.meta.json`.
- Chart: `src/pages/charts/soup.astro`.
