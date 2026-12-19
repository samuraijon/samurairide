# Colour of the peloton — the twelve families, and why the lines went

> `CH-005`, rebuilt 2026-12-08. Table `DT-019` (`data/derived/colour-teams.csv`, 284 team-seasons,
> recipe `scripts/colour_families.py`, hash in `data/register.csv`). Replaces the six-of-thirteen
> line chart the page carried from rev 11.

## What the old page plotted

`colour-share.csv` expanded the Kit Index colour spans into sex × season × colour shares and the chart
drew the **top six by total team-seasons** as twelve lines (men solid, women dashed). Thirteen colour
names were in the record; seven were never drawn, and the six that were came from a `slice(0, 6)` in the
page, not from a stated inclusion rule.

Three things were wrong with that form, independent of the data:

1. **It hid half the field.** Green, light blue, purple, silver, yellow and pink were recorded and absent.
2. **A line over 7–15 teams reads as a trend.** One team changing kit moves a share by 7–14 points; the
   year-to-year wiggle is the field size, not the peloton.
3. **Editorial spans were drawn solid.** The Kit Index marks spans without a source key as editorial;
   the old chart said so in the caveat but drew them identically (the §11 / R11 rule applied in words
   only). Most men's rows before 2016 have `sourced_teams = 0`.

## What it plots now

One row per team-season, one of the twelve families the Kit Index itself publishes, and a `sourced`
flag copied from the span's source key. Above the fold: a stacked composition of every family, men and
women in aligned panels, 2010–2026, no smoothing and no interpolation. Below it: a waffle where one
square is one recorded team (solid = sourced span, outlined = editorial) for 2013, 2026 men and 2017,
2026 women; then twelve small multiples, one panel per family, with a shared year axis and the peak
share printed per panel.

## The mapping is a decision, and it is recorded

13 names → 12 families: **light blue and turquoise → blue, silver → grey**. Everything else is
one-to-one. The merge moves counts, which is why it lives in the recipe and the dataset manifest rather
than in the page.

## What the rebuilt chart shows

- **Blue is the most-held family** across the record: 59 of 284 team-seasons; navy 48, red 47, white 36.
- **Eleven of the twelve families appear.** Brown never does.
- **The largest single share is 40%** — blue, 4 of 10 men's teams, 2013. The women's maximum is 67%
  (navy, 2 of 3 teams, 2017), which is a small field rather than a trend.
- **The recent record is the credible one:** 13–15 men's teams a season from 2022, and 11 of the 13
  spans in 2026 carry a source key.

## What it still cannot say

Which team a colour belongs to without opening a square's title; secondary and trim colours, which need
the archived jersey images (`DT-005`, 600 images) rather than the dominant-colour record; and anything about
the full peloton, because the record holds 7–15 teams a season against roughly 20 WorldTeams.
