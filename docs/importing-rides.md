# Importing your rides

The site can mark places you have actually ridden, and tell you which bases already have
history. Nothing here is fetched automatically: there is no Strava login and no API token in
this project, and there should not be.

## 1. Get your data out

**Strava (bulk export).** Settings → My Account → *Download or Delete Your Account* →
*Request your archive*. Strava emails a zip. Inside it, `activities/` holds `.gpx` or
`.fit.gz` files and there is an `activities.csv`.

**StatsHunters.** Individual routes can be downloaded as GPX. If you can get a bulk GPX
export, the same pipeline reads it.

FIT files are not supported — convert them to GPX, or ask and the script can be extended.

## 2. Put it in the project

```
data/rides/
  activities.csv        (optional, from the Strava export root)
  1234567890.gpx        (or .gpx.gz)
  ...
```

`data/rides/` and `data/strava/` are gitignored. Raw activity data should never be committed:
it reveals where you sleep.

## 3. Run the import

```bash
bun scripts/import-rides.ts
```

It reads the first track point of each GPX, finds the nearest documented base within 60 km,
and writes:

- `src/data/ridden.json` — **aggregates only**: ride count, total km, first/last date, and
  which base. No coordinates, no activity names, no timestamps beyond the date.
- `data/rides/unmatched.json` — start points (rounded to ~1 km) for rides that did not match a
  base. Gitignored. Use it to spot places that deserve an article.

## 4. What the site does with it

Destination pages show a small "Ridden" line when there is data:

> Ridden — 8 rides · 420 km · last 2025-11-08

Nothing is published until you run the import, and deleting `src/data/ridden.json` back to
its empty state removes it.

## Privacy note

The aggregate is deliberately thin: it cannot locate a home, a route, or a time of day.
If you would rather not publish even the counts, keep the import local and don't commit
`src/data/ridden.json`.
