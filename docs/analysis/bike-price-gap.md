# DT-056 — the like-for-like price gap for five bike features

**Chart:** CH-048, `/charts/price-gap/`. **Source:** Bike Book
(`bikeindex/bikebook`), CC BY-SA 4.0, registered as SRC-023. **Recipe:**
`scripts/bikebook_price_gap.py`. **Table:** `data/derived/bike-price-gap.csv`,
5 rows, sha256 in the meta file.

## What is compared

Every complete pedal bike with a USD list price from 2010 to 2026 is placed in a
cell: one category (road, gravel, mountain, city, BMX, track) and one model year.
Inside each cell, the models that have a feature are compared with the models
that have its base. A cell enters only when each side holds at least five models.

| Feature | Has | Base |
|---|---|---|
| Carbon frame | composite | aluminium |
| Hydraulic disc | hydraulic disc | rim brakes |
| Twelve speeds | 12 or more rear speeds | 11 or fewer |
| 700c wheels | bsd 622 | bsd 584 (650b) |
| Electronic groupset | electronic | mechanical |

The ratio is median(has) / median(base) × 100 inside the cell. The feature row
takes the median ratio across its cells, with the 25th and 75th percentiles.

## Result

| Feature | Cells | Median ratio | p25–p75 |
|---|---|---|---|
| Carbon frame | 57 | 345.5% | 281.6–420.6% |
| Hydraulic disc | 63 | 288.5% | 213.0–916.9% |
| Twelve speeds | 28 | 328.7% | 252.2–721.8% |
| 700c wheels | 35 | 110.2% | 90.5–166.7% |
| Electronic groupset | 37 | 284.4% | 245.0–315.0% |

23,419 model-years enter at least one cell. The wheel pair is the only one close
to parity: a 700c bike lists 10% above a 650b bike in the same category and year.

## What it cannot say

This is not a feature price and not a causal effect. A carbon bike usually also
carries a better groupset, wheels and finishing kit, and a hydraulic-disc bike is
usually a newer and dearer model. The gap measures the bikes that carry the
feature, not the feature alone. Options, discounts, tax and exchange rates are
outside the table, and only USD prices are used. E-bikes and framesets are
excluded, and 2026 is a partial year. The wide disc interval shows that a few
cells are extreme: the median ratio there rests on small, mixed groups.
