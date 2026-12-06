/**
 * Import ride history into the site.
 *
 * Reads GPX files from data/rides/ (Strava bulk export, StatsHunters export, or anything
 * else that emits GPX), matches each ride to the nearest documented base, and writes
 * aggregate counts to src/data/ridden.json.
 *
 * What is deliberately NOT written: coordinates, timestamps beyond the ride date, names
 * of private activities, or anything that could locate a home. Unmatched start points are
 * written to data/rides/unmatched.json, which is gitignored, so you can eyeball them and
 * decide whether a place deserves an article.
 *
 * Run: bun scripts/import-rides.ts
 */
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import yaml from 'js-yaml';

const ROOT = path.resolve(import.meta.dir, '..');
const RIDE_DIR = path.join(ROOT, 'data/rides');
const OUT = path.join(ROOT, 'src/data/ridden.json');
const UNMATCHED = path.join(ROOT, 'data/rides/unmatched.json');
const DEST_DIR = path.join(ROOT, 'src/content/destinations');
const MATCH_KM = 60;

type Base = { destination: string; name: string; lat: number; lng: number };
type Ride = { file: string; lat: number; lng: number; date?: string; km: number; name?: string };

const haversine = (aLat: number, aLon: number, bLat: number, bLon: number) => {
  const R = 6371;
  const dLat = ((bLat - aLat) * Math.PI) / 180;
  const dLon = ((bLon - aLon) * Math.PI) / 180;
  const s =
    Math.sin(dLat / 2) ** 2 +
    Math.cos((aLat * Math.PI) / 180) * Math.cos((bLat * Math.PI) / 180) * Math.sin(dLon / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(s));
};

function loadBases(): Base[] {
  const bases: Base[] = [];
  for (const file of fs.readdirSync(DEST_DIR).filter((f) => f.endsWith('.md'))) {
    const text = fs.readFileSync(path.join(DEST_DIR, file), 'utf8');
    const m = text.match(/^---\n([\s\S]*?)\n---/);
    if (!m) continue;
    let data: any;
    try {
      data = yaml.load(m[1]);
    } catch {
      continue;
    }
    const id = file.replace(/\.md$/, '');
    for (const place of data?.map?.places ?? []) {
      if (place.type === 'base' && typeof place.lat === 'number' && typeof place.lng === 'number') {
        bases.push({ destination: id, name: place.name, lat: place.lat, lng: place.lng });
      }
    }
  }
  return bases;
}

/** Minimal CSV reader that respects quoted fields. */
function parseCsv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let row: string[] = [];
  let field = '';
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') {
        field += '"';
        i++;
      } else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ',') {
      row.push(field);
      field = '';
    } else if (c === '\n') {
      row.push(field);
      rows.push(row);
      row = [];
      field = '';
    } else if (c !== '\r') field += c;
  }
  if (field || row.length) {
    row.push(field);
    rows.push(row);
  }
  const [head, ...body] = rows;
  if (!head) return [];
  return body
    .filter((r) => r.length === head.length)
    .map((r) => Object.fromEntries(head.map((h, i) => [h.trim(), r[i]])));
}

function csvIndex(): Map<string, Record<string, string>> {
  const idx = new Map<string, Record<string, string>>();
  const candidates = [
    path.join(RIDE_DIR, 'activities.csv'),
    path.join(ROOT, 'data/strava/activities.csv'),
  ];
  for (const file of candidates) {
    if (!fs.existsSync(file)) continue;
    for (const row of parseCsv(fs.readFileSync(file, 'utf8'))) {
      const filename = row['Filename'] ?? '';
      if (!filename) continue;
      const key = path.basename(filename).replace(/\.gz$/, '');
      idx.set(key, row);
    }
  }
  return idx;
}

function readGpx(file: string): { points: [number, number][]; date?: string } {
  const raw = fs.readFileSync(file);
  const text = file.endsWith('.gz') ? zlib.gunzipSync(raw).toString('utf8') : raw.toString('utf8');
  const points: [number, number][] = [];
  for (const m of text.matchAll(/<trkpt\b([^>]*)>/g)) {
    const attrs = m[1];
    const lat = attrs.match(/\blat="([-\d.]+)"/);
    const lon = attrs.match(/\blon="([-\d.]+)"/);
    if (lat && lon) points.push([parseFloat(lat[1]), parseFloat(lon[1])]);
  }
  const date = text.match(/<time>(\d{4}-\d{2}-\d{2})/)?.[1];
  return { points, date };
}

function walk(dir: string): string[] {
  if (!fs.existsSync(dir)) return [];
  const out: string[] = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...walk(full));
    else if (/\.gpx(\.gz)?$/i.test(entry.name)) out.push(full);
  }
  return out;
}

function trackKm(points: [number, number][]): number {
  const step = Math.max(1, Math.floor(points.length / 2000));
  let km = 0;
  for (let i = step; i < points.length; i += step) {
    km += haversine(points[i - step][0], points[i - step][1], points[i][0], points[i][1]);
  }
  return km;
}

const bases = loadBases();
const csv = csvIndex();
const files = walk(RIDE_DIR);

const byDestination: Record<
  string,
  { rides: number; km: number; first?: string; last?: string; bases: Record<string, number> }
> = {};
const unmatched: { lat: number; lng: number; date?: string; km: number }[] = [];

for (const file of files) {
  const { points, date: gpxDate } = readGpx(file);
  if (points.length === 0) continue;
  const [lat, lng] = points[0];

  const key = path.basename(file).replace(/\.gz$/, '');
  const row = csv.get(key.replace(/\.gpx$/, ''));
  const date = row?.['Activity Date']?.slice(0, 10) || gpxDate;
  const km = row?.['Distance'] ? parseFloat(row['Distance']) / 1000 : trackKm(points);

  let best: Base | null = null;
  let bestKm = Infinity;
  for (const base of bases) {
    const d = haversine(lat, lng, base.lat, base.lng);
    if (d < bestKm) {
      bestKm = d;
      best = base;
    }
  }

  if (!best || bestKm > MATCH_KM) {
    unmatched.push({ lat: Math.round(lat * 100) / 100, lng: Math.round(lng * 100) / 100, date, km });
    continue;
  }

  const entry = (byDestination[best.destination] ??= { rides: 0, km: 0, bases: {} });
  entry.rides += 1;
  entry.km += km;
  entry.bases[best.name] = (entry.bases[best.name] ?? 0) + 1;
  if (date) {
    if (!entry.first || date < entry.first) entry.first = date;
    if (!entry.last || date > entry.last) entry.last = date;
  }
}

for (const entry of Object.values(byDestination)) entry.km = Math.round(entry.km);

const totalRides = Object.values(byDestination).reduce((a, b) => a + b.rides, 0) + unmatched.length;
const totalKm = Math.round(
  Object.values(byDestination).reduce((a, b) => a + b.km, 0) +
    unmatched.reduce((a, b) => a + b.km, 0)
);

fs.writeFileSync(
  OUT,
  JSON.stringify(
    {
      updatedAt: new Date().toISOString().slice(0, 10),
      rides: totalRides,
      km: totalKm,
      destinations: byDestination,
    },
    null,
    2
  ) + '\n'
);

fs.mkdirSync(path.dirname(UNMATCHED), { recursive: true });
fs.writeFileSync(UNMATCHED, JSON.stringify(unmatched, null, 2) + '\n');

console.log(`Read ${files.length} GPX file(s) from data/rides/`);
for (const [id, entry] of Object.entries(byDestination)) {
  console.log(
    `  ${id}: ${entry.rides} rides · ${entry.km} km · ${entry.first ?? '—'} to ${entry.last ?? '—'}`
  );
}
console.log(`  unmatched: ${unmatched.length} (see data/rides/unmatched.json)`);
console.log(`Wrote ${path.relative(ROOT, OUT)}`);
