# TODO — what is done, what is next

> Last updated 2026-12-08, after rev 23. This is the working list; `docs/restoration/STATUS.md`
> stays the formal R0–R5 board.

## Done this pass

- **Identity and look.** Site renamed **Cycling, Measured**; light, spacious visual system
  (`src/styles/global.css`), sticky translucent header, rounded cards, one accent colour.
- **Navigation.** The only nav items are the eight branches; races, map, charts, data, method,
  about, credits and the appendices moved to the footer.
- **Home.** Hero plus the eight branches. The eleven-chart list is gone; charts live in their branch.
- **Atlas.** `/atlas/` retired to a redirect; the season table moved to `/appendix/corpus/`.
- **Map rebuilt.** Density raster at world zoom, real GPX lines from zoom 6, full DT-017 lines
  above zoom 10, monochrome CyclOSM relief by default, routes in a single ink with the linked route in blue, season filter and
  deep links. `DT-021` density grid (63,064 cells), `docs/analysis/map-layers.md`.
- **Kit brands.** `DT-022` brand profiles from the Kit Index tables (298 brands: 297 with a
  country, 40 with a founding year, 24 with an owner group) and three charts — CH-012 origins,
  CH-013 age, CH-014 ownership.
- **Giro and Vuelta winners.** `DT-024` / `SRC-015`: 188 editions parsed from Wikipedia, 1909–2025,
  with as-ran distance and winning time; `CH-015` compares all three grand tours and unblocks A5.
- **Pre-2010.** `DT-020` / `SRC-014`: 4,868 top-ten placings from 513 editions, 1900–2009,
  including every women's edition article that exists (22 editions). Published at
  `/appendix/pre-2010/`; coverage in `docs/analysis/pre2010-coverage.md`.

## Next — in order

1. **Raw-data mirror (`GR-014`).** The 457 MB and 727 MB deposits still live only in the
   worktree. Mirror them outside it before anything else; this is the cause of `NC-004`.
2. **Sportives and gran fondo.** Re-acquire a 24–35 event layer from the UCI Gran Fondo World
   Series calendar and event pages (facts only, GPX links where the organiser offers them), then
   build `/sportives/` and `/gran-fondo/`. Still the two missing R3 families.
3. **EuroVelo.** ODbL GPX (17 routes, developed sections), kept as its own share-alike artefact,
   plus network km vs development status. Unblocks I1/I2.
4. **Race route reuse.** `DT-023`: per-race overlap/Jaccard of edition lines, number of course
   changes, most-reused corridor. Then a race-page map of all editions and CH-015.
5. **Kit enrichment.** 258 of 298 brands have no founding year. A bounded Wikidata match
   (`P571`, `P17`) with a per-row source, manual review for ambiguous names, then redraw CH-013.
6. **Weather.** Open-Meteo archive joined to `DT-018` dates and `DT-016` start points (CC BY 4.0);
   wind, rain and temperature against winning speed. Cheap and high value.
7. **Safety, culture, machine, economy.** STATS19 (OGL), pageviews/Ngrams, Bike Book geometry,
   NBB XBRL. Each is a branch with no chart today.

## Known limits

- Pre-2010 is a **top-ten** dataset, not a full field; women's 22 editions are a record, not a series.
- The map draws 8,090 of 8,092 routes; two have no trace. 122 slugs collide and get a `-2` suffix.
- Density km per cell is an allocation (split evenly across touched cells), not a measurement.
- The Kit Index has no repository; the data is the extracted tables already in `data/derived/`.
- Map region files total 14 MB, fetched per 5-degree chunk; the page itself stays small.
