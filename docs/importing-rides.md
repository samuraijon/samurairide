# Importing your rides

The site marks places you have actually ridden, and tells you which bases already have history.
There are two paths: the default reads the owner's public StatsHunters share and writes aggregates
only, and an optional GPX path reads a specific export when the share is not enough.

## 1. The share API (default)

```bash
bun run import-statshunters
```

It reads the owner's own share — the hash already cited in `src/data/rideCoverage.json`:

- `/share/<hash>/api/activities?page=N` — 500 activities a page: date, distance, ascent, type,
  country.
- `/share/<hash>/api/activities/lines?page=N` — one encoded polyline per activity; the first point
  is where the ride started.

Outdoor `Ride`s only (`VirtualRide` is excluded: trainer coordinates are fictional). Start points
are grouped by 5 km density, peaks within 8 km are merged, and a ride is assigned to the nearest
base within 30 km. A place needs **at least three rides** to count as a base. Each base centre is
reverse-geocoded to a town once and cached in `.research/statshunters/geocode.json`, so later runs
are offline-safe (`--offline`).

Outputs:

- `src/data/ridden-bases.json` — one row per base: rides, km, ascent, riding days, visits,
  first/last date, month histogram, longest ride, a town-level coordinate, whether it is a home
  city, and which destination page it already has.
- `src/data/ridden.json` — the same rides folded into the destination ids that already exist, which
  is what renders the `Ridden — N rides · X km · last DATE` strip.
- `src/data/rideCoverage.json` — the `viewed` date only.

## 2. GPX export (optional)

For a specific trip, or when the share is private:

**Strava (bulk export).** Settings → My Account → *Download or Delete Your Account* →
*Request your archive*. Inside it, `activities/` holds `.gpx` or `.fit.gz` files and an
`activities.csv`.

Put GPX files in `data/rides/` (gitignored) and run:

```bash
bun run import-rides
```

That script reads the first track point of each GPX, finds the nearest documented base within
60 km, and writes aggregates. FIT files are not supported — convert them to GPX first.

## 3. What gets published

- The destination "Ridden" strip: ride count, km, last date.
- The base table on `/bases/#ridden-bases`: every place with 3+ rides, its months and its last
  visit.

Nothing else. Not activity names, not activity ids, not timestamps beyond the date, not routes,
not polylines, not the share link presented as data.

## Privacy rules

- Coordinates are written at two decimals (~1 km), and the two home cities (Delft, Brisbane) are
  pinned to a public town centre, never to the cluster peak. No published point is a home
  location.
- Raw tracks, activity names and exact timestamps stay out of the repo and out of the build.
- If you would rather not publish even the counts, delete `src/data/ridden-bases.json` and reset
  `src/data/ridden.json` to its empty state; the strips and the table disappear.
