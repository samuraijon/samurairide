# REG-08 — Échappée import manifest

| | |
|---|---|
| Document | REG-08 |
| Version | 1.0 |
| Owner | Jon |
| Last reviewed | 2026-12-07 |
| Next review | 2027-06-07 |

Source: `https://samuraijon.com/echappee/` (S-015, own work, read 2026-12-07). Treated as
**externally provided data** (ISO 9001 §8.4) and as a **lead**, never as evidence.

Statuses: `imported` (in the site), `staged` (extracted, not verified), `dropped` (with reason).

## Destinations

| Échappée page | Target id | Season window as published | Status | Gate remaining |
|---|---|---|---|---|
| `d/mallorca.html` | `spain/mallorca` | late Feb–May, Sep–Oct | imported | 6 routes done; 10 official left |
| `d/girona.html` | `spain/girona` | Mar–Jun, Sep–Nov | staged | 4–5 routes, 2 more bases |
| `d/costa-blanca.html` | `spain/calpe` | Nov–May, peak Mar–mid May | staged | 10 routes, bases, station, transfer |
| `d/taiwan.html` | `taiwan` | Oct–Dec, Mar–May | imported | geometry for 4 climbs |
| `d/seq.html` | `australia/south-east-queensland` | all year, best Apr–Oct | imported | Coot-tha re-route, 2 routes |
| `d/benelux.html` | `netherlands-belgium` | late Mar–mid May, good to Oct | staged | new destination |
| `d/french-alps.html` | `france/alps` | Jun–Sep, passes from late May/Jun | staged | new destination |
| `d/italian-alps.html` | `italy/dolomites` | Jun–Sep | staged | new destination |
| `d/swiss-austrian-alps.html` | `switzerland-austria` | Jun–Sep | staged | new destination |
| `d/pyrenees.html` | `france/pyrenees` | May–Oct | staged | new destination |
| `d/canaries.html` | `spain/canaries` | Nov–Apr | staged | new destination |
| `d/australia.html` | `australia/victoria` | Oct–Apr | staged | new destination |

Season windows are recorded as **leads**. Where they conflict with `monthScores`, the scored
figure wins and the prose is attributed to Échappée as opinion.

## Climbs

Extracted with region and summit altitude, all marked approximate on the source. None may
publish a profile until the climb gate passes (endpoints, length ±5%, summit ±20 m, ascent
consistent, no footway segments).

| Climb | Region | Altitude (as published) | Status |
|---|---|---|---|
| Col du Galibier | French Alps | 2,642 m | staged — altitude to confirm |
| Alpe d'Huez | French Alps | 1,850 m | staged |
| Col de l'Iseran | French Alps | 2,764 m | staged |
| Passo dello Stelvio | Italian Alps | 2,757 m | staged |
| Passo Gavia | Italian Alps | 2,621 m | staged |
| Mortirolo | Italian Alps | 1,852 m | staged |
| Passo Giau | Dolomites | 2,236 m | staged |
| Tre Cime di Lavaredo | Dolomites | 2,320 m | staged |
| Col du Tourmalet | Pyrenees | 2,115 m | staged |
| Col d'Aubisque | Pyrenees | 1,709 m | staged |
| Wuling | Taiwan | 3,275 m | imported (brief exists) |
| Sa Calobra | Mallorca | 682 m | imported (brief exists) |
| Coll de Rates | Costa Blanca | 626 m | staged |
| Mount Teide | Tenerife | 2,300 m | staged |
| Pico de las Nieves | Gran Canaria | 1,949 m | staged |
| Mount Hotham | Victoria | 1,860 m | staged |
| Mount Buffalo | Victoria | 1,500 m | staged |
| kunanyi / Mt Wellington | Tasmania | 1,271 m | staged |
| Rocacorba | Girona | 970 m | imported (climb exists) |
| O'Reilly's | Gold Coast | 930 m | staged |

The full extracted list (~40) is in `.research/echappee/climbs.md` when the import runs.

## Race calendar

Twelve months of pro races and gran fondos, each linked to a destination. **Structure
imported; evidence not.** Every entry needs a date, series, official link and checked date
before it appears in `/events/`. Until then the calendar is a content plan.

## Photographs

Six band images plus a portrait, referenced as `images/bands/*.jpg`. Recorded as `kind: own`
once authorship is confirmed; they replace Commons photography on the pages they cover.

## Dropped

| Item | Reason |
|---|---|
| Pricing tiers (€390 / €450 / €650) | Commercial layer parked; promises a service the site does not offer |
| “I plan and book it all” | Same; also creates package-travel exposure |
| Enquiry form and Chinese commercial pages | Parked with the commercial layer |
| “Where the pros live and train” | Unsourced superlative; opinion at best |
