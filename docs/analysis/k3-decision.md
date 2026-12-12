# K3 — closed as an exclusion

**Question.** Do winning teams keep their kit maker longer?

**Attempt on 2026-12-12.** The season-level UCI winner table
`data/derived/uci-road-race-years.csv` has 9,749 race-years, 2010–2020, and 864 distinct
`winner_team` strings. It was joined to the 24 team lineages in `data/derived/kit-deals.csv`.

**Result.** After normalising case, accents and punctuation (`python3 scripts/k3_match.py`):

- **4 of 24** lineages match a winner string exactly.
- **7 of 24** match at a Jaccard token overlap of 0.6 or more; containment at 0.6 reaches 11.
- The others include sponsor renames and different seasons of the same team.
- The deals run 2003–2027; the winner table stops at 2020.

**Why excluded.** A chart of deal length by winner status would need most of the 24 lineages to be
assigned by a guess. A name join would decide the winner/non-winner split, which is the result. The
match rate is too low and the seasons do not cover the deals.

**Decision.** Do not build K3. This row is closed as an exclusion with the numbers above; it is not
an owner decision and not an open task.
