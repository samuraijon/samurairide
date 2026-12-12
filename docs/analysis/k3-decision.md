# K3 — blocked on a stable team identity

**Question.** Do winning teams keep their kit maker longer?

**Held inputs.** `DT-004` has 70 kit deals over 24 team lineages (`data/derived/kit-deals.csv`).
`DS-006` has 3,335,389 ranked road placements for 2010–2020, with 1,613 distinct free-text team
strings. It has no team id and no stage or date field.

**Test run on 2026-12-12.** After lower-casing and removing punctuation, **6 of the 24** kit-deal
team names match a UCI road team string exactly. The other 18 do not. Examples that do not match:
Alpecin-Premier Tech, Arkéa-B&B Hotels, EF Education-EasyPost, Lidl-Trek, Movistar, Visma-Lease a
Bike. Some are sponsor renames; some are different seasons of the same lineage. A name join would
be a guess, and a guessed join would decide the winner/non-winner split.

**Second gap.** The deals run from 2003 to 2027. The results cover 2010–2020 only. A deal that
ended before 2010, or started after 2020, would have no win record at all.

**Missing input.** A per-season crosswalk from each `team_id` in `kit-deals.csv` to the team string
used in the UCI results, or a result table with a stable team id and seasons covering the deals.
Until that exists, K3 stays blocked. It is not an owner decision and not an external licence
question; it is a named data gap.

**Decision.** Do not build K3 from the held tables. Do not approximate it with a name join.
