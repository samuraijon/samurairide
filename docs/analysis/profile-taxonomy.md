# Every route's shape, in five families — C2

> `DT-081` / `DT-083` / `CH-072`, built 2026-12-11. C2 was blocked on "a full census of elevation
> series and a numeric stack for FPCA". The census now exists: all 8,092 GPX routes in `DS-005`, no
> sample. The numeric stack is 40 points per route, which is small enough for plain Python.

## Method

1. `pipeline/routes/elevation_profiles.py` reads every GPX member of `DS-005`, resamples each trace
   at 40 points by cumulative distance, and writes metres plus a min–max normalised copy. 8,092
   routes kept, 0 skipped, 0 modelled.
2. `scripts/profile_taxonomy.py` centres the 8,092 × 40 matrix and takes the eigenvectors of the
   40 × 40 covariance. This is **discrete FPCA**: the basis is the 40 sample points, not a spline.
   No smoothing is applied.
3. The first three components are clustered with k-means (20 restarts, fixed seed, k = 5).
4. Each cluster's mean normalised profile is drawn under the scatter.

## Result

| Component | Share of variation |
|---|---:|
| PC1 | 19.6% |
| PC2 | 16.8% |
| PC3 | 11.3% |
| PC4 | 5.9% |
| PC5 | 5.2% |

| Family | Routes |
|---|---:|
| 1 | 1,130 |
| 2 | 1,625 |
| 3 | 2,091 |
| 4 | 1,156 |
| 5 | 2,090 |

PC1 separates routes with one late climb from routes with early or repeated climbing. PC2 separates
flat profiles from rolling ones. The families differ less in total climb than in **where the climb
sits**, because normalisation removed the metres.

## Limits

- Shape only: a 300 m hill route and an alpine route can share a family.
- The 40 points are a resampling, not more measurement; a coarse trace stays coarse.
- k = 5 is a choice. The elbow is shallow, and 4 or 6 would also be defensible; the page states the
  k that was used rather than implying the data chose it.
- A route's profile is not its difficulty: surface, altitude and weather are absent.

## Files

- Extractor: `pipeline/routes/elevation_profiles.py` → `data/derived/route-elevation-profiles.csv`.
- Recipe: `scripts/profile_taxonomy.py` → `data/derived/route-profile-pcs.csv`, `taxonomy.meta.json`.
- Chart: `src/pages/charts/profile-taxonomy.astro`.
