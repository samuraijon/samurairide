# Sportives and gran fondos — a starter event layer, and what blocks the rest

> Read 2026-12-09. Table: `data/derived/sportive-events.csv` (13 events, 14 columns).
> This is a new layer, not a recovery: `LR-004` and `LR-005` record that the old `/sportives/` and
> 24-event `/gran-fondo/` data is gone. Nothing here restores them.

## The question

Can a mass-participation layer be built from official or openly licensed sources, with a route file
and a field size that each carry a citation?

## What was done

Thirteen real events were checked by hand against their own pages: the official site, the route or
GPX page, and the timing partner. Each row stores the official URL, whether a GPX exists and on what
terms, a field size with its source, and whether results are published.

No competitor database was read. ProCyclingStats, CyclingFlash and similar sites are forbidden by
their terms and by database right, and nothing in this table comes from them.

## What the 13 events show

| | Count |
|---|---|
| Events checked | 13 |
| Official GPX confirmed | 6 |
| Official page checked, no GPX offered | 1 |
| GPX not confirmed | 6 |
| Field size with a citable source | 9 |
| Field size unknown | 4 |

**GPX confirmed (6):** Ötztaler Radmarathon, Maratona dles Dolomites, Nove Colli, La Marmotte,
Mallorca 312, Quebrantahuesos. In every case the file is offered free on the organiser's own site
with **no stated licence**. That is the central limit: free to download is not the same as free to
redistribute.

**No GPX (1):** Les 3 Ballons. Its official granfondo page was opened on 2026-12-09 and offers a
route PDF and a start plan, no track.

**Unconfirmed (6):** L'Etape du Tour, La Stelvio Santini, We Ride Flanders, Amstel Gold Toerversie,
Cape Town Cycle Tour, Tre Valli Varesine. In several of these the route is published through a
partner (Garmin Connect for the Amstel Toerversie) or the page structure changed; none was confirmed.

## The licence table, stated plainly

| What | Class | Can publish | Cannot publish |
|---|---|---|---|
| Organiser route/GPX page | B (official, no licence stated) | a measured length, climb and profile we compute ourselves | the organiser's file as our download, or a bulk mirror |
| Organiser results page, Datasport, ACN, Chronorace | C (official facts) | a placing, a winner, a field count as a cited fact | the results table as a dataset, or a bulk copy |
| UCI Gran Fondo World Series calendar page | B (official) | dates, countries, distances, series membership | the series' own database |
| Third-party timing re-index (nicolassitter.com) | D (derive-only, unclear terms) | a count labelled secondary | any row-level data |

This is why the table holds 13 rows and not 13 files. Publishing a GPX we did not create needs a
written permission per event, and none was asked for or granted on 2026-12-09.

## Built 2026-12-10

`/sportives/` and `/gran-fondo/` are live. The first is the event index: 13 rows, field size, measure,
basis, GPX status and the licence table. The second is the route-file position: the six confirmed
GPX events, their terms, and the 2% length test. Neither draws a sportive route, and both say why.

## What can be built now

1. **A measured route layer for the 6 confirmed events.** Fetch each official GPX, measure length,
   ascent and gradient with the existing route scripts, and publish *our* measurement with the
   organiser's URL as the source. This is the same rule the race pages already use: the measurement
   is ours, the route is theirs.
2. **A field-size table for 9 events.** Counts range from 1,200 (Stelvio Santini road) to 35,000
   (Cape Town, "up to"). These are counts, not rates: no event here publishes starters and finishers
   except the Ötztaler (4,284 started, 3,978 finished).
3. **A separate page family.** Mass participation must not be mixed into the UCI race pages: the
   UCI deposit holds no sportive rows (`docs/data/uci-results.md`, caveat 5).

## What cannot be built, and what would settle it

- **Participation demographics.** Only gender splits exist (Ötztaler 432 women of 4,284 starters;
  Maratona 1,006 of 8,000). Age distributions would need entry-list or timing exports, which no
  organiser publishes openly.
- **Entry-level population data.** No source found links a sportive field to the population it draws
  from. The Eurobarometer and national active-travel surveys measure cycling participation, not
  event entry, and joining the two would be an ecological inference.
- **A trend.** One edition per event is not a series. A trend needs the same event across years, and
  results are per-edition PDFs and timing portals.
- **UCI class.** Only the UCI Gran Fondo World Series events have a class (qualifier). The others are
  national or independent cyclosportives; calling them "UCI" would be false.

## The falsifiable next step

For each of the 6 confirmed GPX files, compare the measured length with the distance the organiser
states. If they differ by more than 2%, the file is not the route as run, and the row must say so.
That test is cheap, it can fail, and it decides whether a route layer is publishable at all.

## Limits of this page

13 events is a starter layer, not a census. The UCI series alone lists 36 qualifiers for 2026, and
the national calendars (FFC, FCI, RFEC, Cycling Vlaanderen) hold hundreds more. Nothing here is a
sample of them: the 13 were chosen because they are large, documented and European, which biases
every count on this page upward.
