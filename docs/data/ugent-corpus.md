# The UGent corpus — schema, coverage, and the inclusion rule

> Prepared 2026-12-07 during R1 of the restoration programme (§21).
> Source: *Cycling Analytics Data Sets*, Figshare `10.6084/m9.figshare.24566542`, **CC BY 4.0**, 457.56 MB.
> Retrievals: `DS-003`, `DS-004`, `DS-005` in `data/register.csv`, each with a sha256.

## Why this document exists

The previous build used **945** traces. The deposit contains **8,094** courses. The rule that turned one into the other was never written down, so it died with the build (`NC-004`). This note replaces it: the rule is stated *before* derivation, and the resulting `n` is published with it. No total from the lost build is restated until it is reproduced under this rule.

## The three files

| File | Rows / members | Size | What it is |
|---|---|---|---|
| `race_results_2017_2023.csv` | 769,311 | 76.3 MB | one row per rider per race edition |
| `structured_course_data.csv` | 8,094 | 0.97 MB | OSM-derived surface, elevation and paving per course |
| `gpx_files.zip` | 8,093 | 402 MB (7.67 GB open) | the raw traces, read in place from the archive |

`race_results` columns: `Race Name, Date, Rank, Team, Name, Time, UCI points, PCS points, Team Time Trial, TimeAfterTeamTTT`.

`structured_course_data` columns: `Race Name, Distance, Street, Road, Paved, Asphalt, Path, Cycleway, Unpaved, State Road, Cobblestones, Unknown, Compacted Gravel, Off-grid (unknown), Singletrack, Access Road, Alpine, Net Gain, Lowest Elevation, Highest Elevation, Vertical Gain, Downhill`.

The elevation field is **`Vertical Gain`**, not `vertical_gain_m`. Anything quoting the old name is quoting the lost build, not the deposit.

## Coverage, measured on ingest

| Quantity | Value |
|---|---|
| Distinct race names in results | 6,394 |
| Courses in the course table | 8,094 |
| Names present in **both** | **6,378** |
| Course-only (no results) | 1,716 |
| Results-only (no course) | 16 |
| Rider-race rows on a traced course | 769,057 (99.97 %) |
| Courses with vertical gain > 0 | 8,062 |

## The inclusion rule (frozen before derivation)

An **edition** — a race or a stage, since `Race Name` carries the stage number — enters the corpus when all three hold:

1. it has at least one rider-race row in `race_results_2017_2023.csv`;
2. its `Race Name` matches a row in `structured_course_data.csv`;
3. a member with the same name exists in `gpx_files.zip`.

That yields **6,378 candidate editions**. It is deliberately broader than the old 945 and it is not a like-for-like replacement: the old corpus was narrower for a reason nobody recorded. Any chart that compares against a figure from the old build must say so until the figure is re-derived.

## Known limits, stated now rather than discovered later

- **Scope is 2017–2023.** Anything earlier is organiser- or press-sourced per race, and labelled.
- **The GPX are community traces** scraped from La Flamme Rouge, not organiser files. `geometry_source` is `community` for every row from this deposit. Organiser routes are a separate, smaller set.
- **Elevation is pre-DEM GPS.** A stage can sit a few per cent off an organiser's figure; that disagreement is reported per route, never smoothed away.
- **`Time` for team time trials** needs the `Team Time Trial` flag and `TimeAfterTeamTTT` column, or TTT stages will corrupt any speed calculation.
- **The archive is 7.67 GB open** against 7.3 GB free on this volume. GPX members are read directly out of the zip; the archive is never extracted whole.

## What comes next (R2)

1. Derive `routes.csv`: one row per edition with distance, vertical gain, bounding box, trace point count, `geometry_source`.
2. Derive `results_joined.csv`: the 769k rows with the course fields attached, plus `distance_km` and `vertical_gain_m` renamed into the project's schema.
3. Freeze both behind hashes, then run the acceptance tests in §21 R2 before any page is rebuilt.

---

## The implemented rule (supersedes the three-condition version above)

`pipeline/derive/corpus.py` now defines the corpus as:

> **Every course row in `DS-004` is an edition. An edition has results if its `Race Name` also appears in `DS-003`.**

Measured output, from the two hashed files and nothing else:

| Quantity | Value |
|---|---|
| Editions | **8,094** |
| Of which stages | 5,594 |
| With results | **6,378** |
| With a parseable winner time | 6,282 |
| Seasons | 2017–2023 (728, 1,481, 1,623, 624, 1,026, 1,242, 1,370) |
| Median distance | 145.6 km |
| Median vertical gain | 1,340 m (max 9,070 m) |

## Why this replaces the 945 rather than reproducing it

The 945 could not be reconstructed because nobody wrote down how it was chosen. This rule cannot be lost the same way: it is a function of two files whose sha256 are in the register (`DS-003`, `DS-004`), and anyone holding them gets 8,094 rows and 6,378 joins. That is the whole point — reproducibility is a property of the definition, not of the person who remembers it.

It is also **globally broader**, which is what was asked for: every professional road race in the deposit, worldwide, stages and one-days, from 2017 to 2023, not a curated subset.

## The depth limit, stated plainly

The deposit begins in **2017**. There is no licensed bulk GPX source before that:

- **La Flamme Rouge** has the depth but publishes no licence — unusable, and the deposit already contains its 2017–2023 traces.
- **cyclingstage.com** distributes free GPX under terms that forbid redistribution — Class D.
- **Organiser archives** hold individual editions (the Tour publishes route files year by year), which gives recent races, not the 1903–2016 record.
- **OSM reconstruction** can build a plausible route from start, finish and known climbs, but it is a reconstruction and is labelled `reconstructed`, never `official`.

So historical *depth* comes from **results** (Wikipedia, Wikidata, the Tour dataset already here, 1903–2026), while historical *geometry* is a 2017-onward property. Any chart that plots course shape before 2017 does not exist, and the site must say so rather than interpolate.
