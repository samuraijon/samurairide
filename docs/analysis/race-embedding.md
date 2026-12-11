# Races by route shape, and how stable the map is — C3

> `DT-084` / `CH-073`, built 2026-12-11. C3 was blocked on the same census as C2 and on "a stated
> embedding method and a stability test". Both now exist, and the stability result is published even
> though it is weak.

## Method

- Keep races with **at least four editions** and **at least two in each odd/even half**: 621 races.
- Each edition sits at its first three profile components from `DT-083`. A race is the mean of its
  editions.
- Embed the race means with a second PCA; draw the first two axes.
- Stability: build one embedding from odd-year editions and one from even-year editions, compute all
  20,000 pairwise distances in each, and take the Spearman correlation of the two distance lists.

## Result

**0.324.** About a third of the distance ordering survives splitting the editions in half. A race
with four editions is being characterised by two editions per side, so this is a test of the sample,
not only of the method: the map is reproducible in its broad families and not in its fine positions.

The page labels eight races (Milano–Sanremo, Liège–Bastogne–Liège, Il Lombardia, Strade Bianche,
Amstel Gold, Gent–Wevelgem, Paris–Tours, Tirreno–Adriatico stage 6) and states the stability figure in
the caption, the lede and the values list.

## What it does and does not say

- It does say that route shape alone does not identify a race: sprint races and summit finishes
  separate, but many races overlap.
- It does not say a race "is" its route. Surface, distance, field and history are absent.
- A stage race enters as separate stages, so a stage's position is not the race's.

## Limits

- 621 of 8,092 routes qualify; most races have one or two editions in the deposit.
- The embed is linear (PCA). A curved family would be split across a line.
- 20,000 pairwise distances are correlated, not independent, so the figure is a descriptive
  stability, not a significance test.

## Files

- Recipe: `scripts/profile_taxonomy.py` → `data/derived/race-embedding.csv`, `taxonomy.meta.json`.
- Chart: `src/pages/charts/race-embedding.astro`, `docs/analysis/profile-taxonomy.md`.
