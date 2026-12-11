# How the modern bike changed, 2012–2026

> `DT-053`, `SRC-023` (Bike Book, CC BY-SA 4.0), `CH-045`. Built 2026-12-11 by
> `scripts/bikebook_change.py`. Verification: `verification/bike-change.txt`
> (RESULT: PASS, 15 rows, 69,456 pedal-bike model-years).

## What is counted

- Every Bike Book model file with `type: bike` and `propulsion: ["foot-pedal"]`.
  E-bikes are excluded.
- A year is a key in the model's `years` object, 2012–2026. A specification is
  counted in every year the model is listed, because Bike Book repeats it.
- Each share has its own denominator: the model-years where that field is
  recorded. The columns `brake_models`, `material_models`, `gear_models` and
  `wheel_models` hold those denominators.
- Brake class takes one value per model, by priority: hydraulic disc, mechanical
  disc, rim (caliper, linear-pull, u-brake), other.
- Rear speeds come from the drivetrain strings (`12-rear`). Wheel size comes from
  `bsd`: 622 is 700c/29", 584 is 650b/27.5". Material comes from
  `frame.material`; composite is carbon.

## The shares

| Year | Model-years | Disc % | Rim % | Carbon % | Aluminium % | 12-speed % | 650b % |
|---|---|---|---|---|---|---|---|
| 2012 | 2,666 | 40.6 | 50.2 | 19.7 | 55.0 | 0.0 | 0.7 |
| 2014 | 3,432 | 43.0 | 47.6 | 22.4 | 49.6 | 0.1 | 5.6 |
| 2015 | 2,388 | 50.5 | 37.1 | 21.9 | 42.5 | 0.0 | 13.3 |
| 2018 | 3,524 | 66.5 | 29.4 | 32.4 | 47.2 | 12.3 | 25.1 |
| 2020 | 3,974 | 67.3 | 26.1 | 31.6 | 44.8 | 27.7 | 20.6 |
| 2023 | 3,828 | 72.3 | 23.6 | 30.6 | 43.1 | 39.4 | 20.1 |
| 2025 | 4,513 | 72.3 | 19.8 | 31.0 | 36.5 | 41.8 | 16.9 |
| 2026 | 19,695 | 66.4 | 20.2 | 25.9 | 35.2 | 39.8 | 16.9 |

## Reading it

- **Disc brakes won in 2015.** They were 40.6% of models with a brake record in
  2012 and 72.3% in 2025. Rim brakes fell from 50.2% to 19.8%.
- **Carbon did not take over.** It rose from 19.7% to 31.0% and stayed below
  aluminium (36.5% in 2025). Most models in the catalogue are still metal.
- **Twelve speeds arrived late and fast.** 0.0% in 2012, 1.1% in 2016, 27.7% in
  2020 and 41.8% in 2025.
- **650b was a wave, not a conquest.** It peaked at 25.1% in 2018 and fell to
  16.9% in 2025 as 700c held the majority.
- **2026 is a partial year** with a different mix: 19,695 model-years, 66.4%
  disc, 25.9% carbon. The prose stops at 2025.

## Limits

- This is the catalogue mix, not sales. A listed model is not a sold model.
- A model-year is not a launch date; a specification can be repeated for years.
- Fields are incomplete. Each share uses only the model-years that carry the
  field, and the denominators differ between panels.
- The brake class hides mixed fits and takes the highest class present.
- E-bikes are excluded by rule; a separate page can compare them.
