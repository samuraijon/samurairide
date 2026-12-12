# Closed rows that cannot produce a defensible chart

These rows are out of scope. Each one records the source or query tried, what it returned, and why
the result is not enough for a chart. They are not open tasks.

## K3 — Do winning teams keep their kit maker longer?

**Tried:** the season-level UCI winner table `data/derived/uci-road-race-years.csv` (9,749 race-years,
2010–2020, 864 distinct `winner_team` strings), joined to the 24 team lineages in
`data/derived/kit-deals.csv`.

**Returned:** after normalising case, accents and punctuation, **4 of the 24** lineages match a
winner string exactly. A Jaccard token overlap at 0.6 or more raises that to **7 of 24**; containment
at 0.6 reaches **11 of 24**. The other lineages include sponsor renames and different seasons of the
same team. Examples that still fail: Alpecin-Premier Tech, Arkéa-B&B Hotels, EF Education-EasyPost,
Lidl-Trek, Visma-Lease a Bike. The deals run 2003–2027; the winner table stops at 2020. Reproduce
with `python3 scripts/k3_match.py`.

**Why excluded:** a chart of deal length by winner status would need the 17 lineages outside the
Jaccard match to be assigned by a guess. A name join would decide the winner/non-winner split, which
is the result. The match rate is too low and the seasons do not cover the deals. See
`docs/analysis/k3-decision.md`.

## P8 — How much of the network is traffic-free?

**Tried:** OpenStreetMap Overpass API on 2026-12-12 14:22 UTC:
`rel["route"="bicycle"]["ref"="EV6"]; out ids;` returned HTTP 200 with 4,024 bytes and the relation
ids. The follow-up `rel["route"="bicycle"]["ref"="EV6"]; way(r); out tags;` first returned **HTTP
502 Bad Gateway**.

**Retried at 14:40 UTC:** `overpass-api.de` returned HTTP 200 with the JSON error **“Your queries are
permanently banned from overpass-api.de”**. Two mirrors, `overpass.kumi.systems` and
`overpass.private.coffee`, returned HTTP 200 with the OSM3S error **“runtime error: open64: 2 No
such file or directory /opt/osm/db//osm3s_osm_base”**, so neither had a database to query.

**Returned:** relation-level tags only; no way-level `highway` tags. The held
`data/derived/eurovelo-geometry.json` has coordinates and distances but no `highway` field, so it
cannot separate traffic-free path from road.

**Why excluded:** the only way to classify the 17 routes is a way-level tag query, and every public
endpoint tried either banned the query or had no database. A sample of ways would be an estimate,
not a measurement.

## N7 — How much prize money is there per kilometre, by race class?

**Tried:** the official UCI 2026 Road Financial Obligations PDF,
`https://assets.ctfassets.net/761l7gh5x5an/2x0Khm3QdhapkwrGPpQUJP/7249bc8295a607d884beeb8e8eadeb77/04.ROA_-_2026_Road_Financial_Obligations.pdf`,
fetched 2026-12-12. It returned **HTTP 200**, 526,197 bytes, 17 pages and 38,175 extracted characters.
It carries minimum prize ladders for UCI World Championships, ProSeries, Class 1, Class 2, WorldTour
and women’s classes.

**Returned:** prize money by class, but **no route distance per race**. The extracted text has **zero**
matches for “km”, “kilometre” or “distance”. The held route lengths cover the three grand tours only;
`CH-068` already charts prize money per kilometre for those. The other classes have no distance table
in the repo.

**Why excluded:** dividing a class prize fund by a maximum permitted distance would answer a
different question, and using a grand-tour distance for another class would invent the denominator.
