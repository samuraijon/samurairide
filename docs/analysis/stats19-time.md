# DT-057/058/059 — the hour, the month and the countryside

**Charts:** CH-049 `/charts/casualty-hour/`, CH-050 `/charts/casualty-month/`,
CH-051 `/charts/casualty-rural/`. **Source:** DfT STATS19 2023, casualty and
collision tables, OGL v3.0 (`SRC-029`, `SRC-030`). **Recipe:**
`scripts/stats19_time.py`. **Tables:** `data/derived/cycling-hour.csv`,
`cycling-month.csv`, `cycling-rural.csv`.

## Question

When in the year, and where, do pedal-cycle casualties happen — and does the
share of serious harm move with the count?

## Sample

14,999 pedal-cycle casualties (`casualty_type == 1`) in Great Britain in 2023.
Every casualty joins its collision row on `collision_index`. No casualty is
missing an hour, a month or an area, and none has a missing collision row.
Severity is the reported severity; KSI is fatal plus serious.

## Method

The collision table carries `time` (HH:MM), `date` (DD/MM/YYYY) and
`urban_or_rural_area` (1 urban, 2 rural, 3 unallocated, -1 missing). The hour is
read as the hour only; the month from the date; the area from the collision.
Counts are joined to severity. The hour and month pages draw two aligned panels:
a count panel and a KSI-share panel, never a dual axis. The month panel divides
the count by the days in the month so February is not penalised.

## Findings

- **Hour.** 17:00 is the peak with 1,421 casualties (9.5% of the year); 08:00 is
  second with 1,416. All-day KSI share is 24.9%. The eight hours from 22:00 to
  05:59 hold 945 casualties (6.3%) but 31.8% of them were killed or seriously
  injured. Among hours with 300+ casualties, 10:00 has the highest KSI share,
  32.9%.
- **Month.** June is the busiest month (1,711; 57.0 a day) and December the
  quietest (897; 28.9 a day). May–October holds 8,751 casualties (58.3%).
  August has the highest KSI share (29.1%) against 24.9% for the year.
- **Area.** Rural areas hold 2,487 casualties (16.6%) but 938 of the 3,728 KSI
  (25.2%) and 50 of the 87 deaths (57.5%). The KSI share is 37.7% rural against
  22.3% urban.

## Limits

- One year only. The work list asked for a three-year mean for the month; only
  2023 is held, so the page says "one year" rather than averaging.
- STATS19 counts casualties, not exposure. It holds no distance, trips or rider
  counts, so neither the hour nor the area comparison is a risk per mile.
- Reported severity is used, not the adjusted severity. Reporting practice
  differs by area and by police force.
- The hour is the collision time, not the time the casualty was reported.
- No cause is coded in this cut. Darkness, speed, alcohol and road design are
  not separated.

## Reproduce

```
python3 scripts/stats19_time.py
```

Raw files default to `data/raw/stats19/cas2023.csv` and `collision2023.csv`
(gitignored); the script downloads them there if absent. Each table's meta file
carries its sha256.
