# Pedal-cycle casualties by junction detail, 2023

> `DT-047`, `SRC-030` (DfT STATS19, OGL v3), `CH-039`. Built 2026-12-10 by
> `scripts/stats19_junction.py`. Verification: `verification/cycling-junction.txt`
> (RESULT: PASS, 14,999 of 14,999 casualties placed, 0 unknown codes).

## The two junction fields

STATS19 changed its junction variable. From 2015 the new `junction_detail` puts
roundabouts, mini-roundabouts and slip roads under code 0, "not at a junction",
so a filter on it moves about a fifth of junction collisions into the non-junction
group. `junction_detail_historic` keeps the 2011 specification's ten codes, and it
is complete for 2023 — it is `-1` from 2024. This table is 2023 only, so the
historic field is the right one and nothing is imputed.

Evidence: the DfT data guide 2025, and ropensci/stats19 issue 328, which
cross-tabulates 2015–2023 and shows the 84,863 roundabout, 14,277 mini-roundabout
and 14,176 slip-road collisions sitting inside new code 0.

## The result

| Junction type | Casualties | Share | Killed | Serious | Slight | KSI % |
|---|---|---|---|---|---|---|
| T or staggered junction | 5,476 | 36.5% | 25 | 1,262 | 4,189 | 23.5 |
| Not at or within 20 m of a junction | 3,967 | 26.4% | 41 | 1,134 | 2,792 | 29.6 |
| Crossroads | 1,669 | 11.1% | 7 | 409 | 1,253 | 24.9 |
| Roundabout | 1,392 | 9.3% | 9 | 321 | 1,062 | 23.7 |
| Other junction | 987 | 6.6% | 3 | 216 | 768 | 22.2 |
| Private drive or entrance | 428 | 2.9% | 0 | 84 | 344 | 19.6 |
| Mini-roundabout | 410 | 2.7% | 0 | 87 | 323 | 21.2 |
| Unknown (self-reported only) | 318 | 2.1% | 0 | 29 | 289 | 9.1 |
| More than four arms | 254 | 1.7% | 0 | 67 | 187 | 26.4 |
| Slip road | 98 | 0.7% | 2 | 32 | 64 | 34.7 |

Overall the killed-or-seriously-injured share is 24.9% (3,696 of 14,999).

## How to read it

- **Frequency and severity disagree.** The T-junction leads the count by a wide
  margin and sits at the overall serious share. The slip road and the open road
  are the severe places, and both are where speed and turning traffic meet.
- **Small bases are fragile.** The slip road rests on 98 casualties: one more
  death moves the share by a full point. The value is printed beside every dot.
- **This is not a risk ranking.** No exposure is held — no traffic count, no
  junction inventory, no distance ridden. A common junction type collects
  casualties because it is common.

## Next

Read age, other vehicle and posted limit inside each junction type, and find an
exposure table before any junction is called dangerous rather than common.
