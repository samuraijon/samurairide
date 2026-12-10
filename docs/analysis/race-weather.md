# Race-day weather: how the join was built and what it shows

> `DT-046`, `SRC-032`, `CH-038`. Built 2026-12-10 by `scripts/race_weather.py`. 1,655 rows,
> sha256 `6aafc4afe52dfe42407b8137c121240cb44e44e03c72b9805fb99146c7fccaf1`. Verification:
> `verification/race-weather.txt` (RESULT: PASS, 0 network failures).

## The question

Does the weather on the day change the winning speed? A raw scatter of speed against wind mixes
flat races in wind with hilly races in sunshine. The design here compares an edition with the same
race in its other years, so the profile is roughly held and the weather is the change.

## The join

| Step | Table | Rows |
|---|---|---|
| One-day editions with a winning time | `DT-003` `corpus.csv` | 2,500 one-day of 8,094 |
| … with a route centroid | `DT-016` `route-census.csv` | 2,498 |
| … with a result date | `DT-018` `edition-dates.csv` | 1,687 |
| … with a winner time | `DT-003` | 1,663 |
| … with a plausible winning average | rule below | 1,655 |
| … in a race with five or more editions | derived | 377 editions, 67 races |

Rejections, counted not hidden: 5,594 stage races, 811 without a date row, 24 without a winner
time, 8 whose winning average is outside 20–60 km/h. The last eight are source errors, not slow
races: one carried a 405-second winning time for a 184 km race, a second a 2.2 km prologue with a
3.4-hour time. They are rejected by a stated rule, not clipped.

## The weather

One request per edition to the Open-Meteo historical archive: the DT-016 centroid, the DT-018 date,
UTC. Daily mean temperature, daily rain sum, daily maximum wind speed and dominant wind direction.
Responses are cached under `data/raw/open-meteo/`, so a rerun republishes the same numbers without
asking the service again.

## The result

| Cut | n | Median change from the race's own median speed |
|---|---|---|
| Wind under 10.1 km/h | 78 | 0.0% |
| 10.1–14.1 km/h | 73 | +0.3% |
| 14.1–18.2 km/h | 76 | 0.0% |
| 18.2–23.4 km/h | 76 | −0.7% |
| 23.4 km/h and above | 74 | −0.4% |
| Dry, under 1 mm | 246 | 0.0% |
| Wet, 1 mm or more | 131 | −0.2% |

- Half of the editions finish within **1.85%** of their race's median speed; one in ten is more
  than **6.24%** away.
- Correlation of change with wind: **−0.145**. With temperature: −0.045. With rain: −0.019.

The weather moves the median by about one percentage point from the calmest fifth to the windiest.
The ordinary spread of a race is about twice that. This is a null result with a measured size, not
a missing result.

## What the table cannot say

- The archive is a reanalysis grid of about 9–25 km, not a station on the finish line.
- A daily maximum is not the wind at race hour, and a daily rain sum is not rain on the course.
- Headwind and tailwind are not separated: wind direction is held, but the route's bearing at the
  start is not joined here.
- The field, the route and the tactics change between editions of the same race.
- A wet edition may have been ridden more cautiously, which is behaviour, not weather.

## Next

Fetch hourly wind and rain along each route (not one point), and join the route bearing, so a
headwind component can be computed. That is the version of this chart that could show a direction
effect instead of a daily total.
