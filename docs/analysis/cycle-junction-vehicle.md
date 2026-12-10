# Junction type by other vehicle, 2023

> `DT-049`, `SRC-030` (DfT STATS19, OGL v3), `CH-041`. Built 2026-12-10 by
> `scripts/stats19_junction_vehicle.py`. Verification: `verification/cycling-junction-vehicle.txt`
> (RESULT: PASS, 14,999 of 14,999 casualties placed, 0 without a junction code, 0 without a
> vehicle row).

## The join

Two rules already published on their own pages are used together:

- junction: `junction_detail_historic`, the 2011 specification, complete for 2023 (`DT-047`);
- other vehicle: any other vehicle row in the same collision, excluding pedal cycles, grouped by
  DfT `vehicle_type` codes (`DT-043`). No other row means "no motor vehicle"; two or more other
  vehicles are their own group.

Each cell is a share of that junction type's casualties, so every row adds to 100%.

## The shares

| Junction | n | car or taxi | van or lorry | motorcycle | bus or coach | other | no motor vehicle | 2+ vehicles |
|---|---|---|---|---|---|---|---|---|
| Not at/within 20 m | 3,967 | 71.4 | 10.5 | 2.1 | 1.8 | 2.1 | 9.6 | 2.5 |
| Roundabout | 1,392 | 86.6 | 8.1 | 1.0 | 1.2 | 0.4 | 1.9 | 0.9 |
| Mini-roundabout | 410 | 87.3 | 7.8 | 0.7 | 1.0 | 0.5 | 2.4 | 0.2 |
| T or staggered | 5,476 | 80.2 | 9.4 | 2.4 | 1.6 | 1.2 | 3.9 | 1.4 |
| Slip road | 98 | 77.6 | 9.2 | 3.1 | 3.1 | 1.0 | 3.1 | 3.1 |
| Crossroads | 1,669 | 79.3 | 9.7 | 2.4 | 1.6 | 1.4 | 3.7 | 1.9 |
| More than four arms | 254 | 74.4 | 12.6 | 2.8 | 1.2 | 1.6 | 5.1 | 2.4 |
| Private drive | 428 | 86.0 | 8.2 | 1.9 | 0.5 | 1.2 | 1.6 | 0.7 |
| Other junction | 987 | 79.0 | 8.8 | 2.4 | 2.1 | 1.8 | 4.1 | 1.7 |
| Unknown | 318 | 70.4 | 11.0 | 3.5 | 0.6 | 1.6 | 12.0 | 0.9 |

## Reading it

- The car or taxi is the other vehicle in seven to nine of every ten casualties at almost every
  junction. That is a fact about the vehicle mix of British roads, not a ranking of danger.
- The informative part is the second vehicle. Van or lorry is highest at junctions of more than
  four arms (12.6%) and lowest at mini-roundabouts (7.8%).
- "No motor vehicle" is highest away from a junction (9.6%) and at self-reported unknown junctions
  (12.0%), and lowest at roundabouts (1.9%).
- The roundabouts hold the most car-dominated casualties of any junction type.

## Limits

No exposure is held, so these are shares of casualties, not risk. The slip road has 98 casualties
and a single casualty moves each of its shares by a full point. Every label is police-coded.
