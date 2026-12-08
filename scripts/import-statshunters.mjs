#!/usr/bin/env bun
/**
 * StatsHunters → ridden bases.
 *
 * Reads the owner's public StatsHunters share (the hash already cited in
 * src/data/rideCoverage.json), recovers each outdoor ride's start point from the share's own
 * polyline endpoint, clusters starts into places, and writes aggregates only:
 *
 *   src/data/ridden-bases.json  one row per base: rides, km, ascent, days, visits, first/last,
 *                               month histogram, longest ride, a town-level coordinate.
 *   src/data/ridden.json        the same rides folded into the site's existing per-destination
 *                               shape, so destination pages can render their "Ridden" strip.
 *
 * What is deliberately NOT written: activity names, activity ids, timestamps beyond the date,
 * routes, polylines, or a home coordinate. Coordinates are rounded to two decimals (~1 km) and
 * the home cities are pinned to a public city centre, not to the cluster peak.
 *
 * Usage:
 *   bun scripts/import-statshunters.mjs
 *   bun scripts/import-statshunters.mjs --offline   # reuse the geocode cache, no network
 */
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.resolve(import.meta.dir, '..');
const SHARE = process.env.STATSHUNTERS_SHARE ?? 'de6fff5c82fds';
const BASE = `https://www.statshunters.com/share/${SHARE}/api`;
const OUT_BASES = path.join(ROOT, 'src/data/ridden-bases.json');
const OUT_RIDDEN = path.join(ROOT, 'src/data/ridden.json');
const COVERAGE = path.join(ROOT, 'src/data/rideCoverage.json');
const CACHE_DIR = path.join(ROOT, '.research/statshunters');
const CACHE = path.join(CACHE_DIR, 'geocode.json');
const OFFLINE = process.argv.includes('--offline');

/** Rides needed before a place counts as a base. */
const MIN_RIDES = 3;
/** Assignment radius: a start further than this from any centre is not that base. */
const ASSIGN_KM = 30;
/** Density bin, degrees (~5 km) and peak merge radius. */
const BIN_DEG = 0.05;
const MERGE_KM = 8;

/**
 * The home cities are included as destinations, but their page must never plot the house.
 * A town-level coordinate from a public gazetteer replaces the density peak for these two.
 */
const HOME_CITIES = {
  delft: { name: 'Delft', country: 'Netherlands', lat: 52.0116, lng: 4.3571 },
  brisbane: { name: 'Brisbane', country: 'Australia', lat: -27.4698, lng: 153.0251 },
};

/**
 * Bases that already have a destination page, keyed by base id and country. Everything else is
 * ridden history waiting for its page.
 */
const DESTINATIONS = {
  'calpe-spain': 'spain/calpe',
  'girona-spain': 'spain/girona',
  'palma-spain': 'spain/mallorca',
  'taipei-taiwan': 'taiwan',
  'gold-coast-australia': 'australia/south-east-queensland',
  'puerto-de-la-cruz-spain': 'spain/tenerife',
  'las-palmas-spain': 'spain/gran-canaria',
  'san-bartolome-de-tirajana-spain': 'spain/gran-canaria',
  'tias-spain': 'spain/lanzarote',
  'pajara-spain': 'spain/fuerteventura',
  'brena-baja-spain': 'spain/la-palma',
  'linkoping-sweden': 'sweden/linkoping',
  'brisbane-australia': 'australia/brisbane',
  'delft-netherlands': 'netherlands/delft',
  'oudenaarde-belgium': 'belgium/oudenaarde',
  'bormio-italy': 'italy/bormio',
  'innsbruck-austria': 'austria/innsbruck',
  'andermatt-switzerland': 'switzerland/andermatt',
  'le-bourg-d-oisans-france': 'france/le-bourg-d-oisans',
  'selva-di-val-gardena-italy': 'italy/selva-di-val-gardena',
};

/** Names the geocoder returns that are not the name the site uses. */
const NAME_FIXES = {
  calp: 'Calpe',
  'sëlva - wolkenstein - selva di val gardena': 'Selva di Val Gardena',
  'san bartolomé de tirajana': 'San Bartolomé de Tirajana',
  'saint-josse-ten-noode - sint-joost-ten-node': 'Brussels',
};

/** Centroid results that are regions, not towns: drop them rather than invent a city. */
const NOT_A_TOWN = new Set(['queensland', 'new south wales']);

/** Islands are one page each; the town is the base on that page. */
const ISLAND = {
  'puerto de la cruz': { island: 'Tenerife', country: 'Spain' },
  'las palmas': { island: 'Gran Canaria', country: 'Spain' },
  'san bartolomé de tirajana': { island: 'Gran Canaria', country: 'Spain' },
  tías: { island: 'Lanzarote', country: 'Spain' },
  pájara: { island: 'Fuerteventura', country: 'Spain' },
  'breña baja': { island: 'La Palma', country: 'Spain' },
  palma: { island: 'Mallorca', country: 'Spain' },
};

const km = (aLat, aLng, bLat, bLng) => {
  const R = 6371;
  const rad = Math.PI / 180;
  const dLat = (bLat - aLat) * rad;
  const dLng = (bLng - aLng) * rad;
  const s =
    Math.sin(dLat / 2) ** 2 +
    Math.cos(aLat * rad) * Math.cos(bLat * rad) * Math.sin(dLng / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(s));
};

const slugify = (text) =>
  text
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '');

/** Google encoded polyline → first coordinate, which is where the ride started. */
function firstPoint(encoded) {
  let i = 0;
  let lat = 0;
  let lng = 0;
  const out = [];
  while (i < encoded.length && out.length < 2) {
    for (let axis = 0; axis < 2; axis += 1) {
      let shift = 0;
      let result = 0;
      let byte;
      do {
        byte = encoded.charCodeAt(i) - 63;
        i += 1;
        result |= (byte & 0x1f) << shift;
        shift += 5;
      } while (byte >= 0x20);
      const delta = result & 1 ? ~(result >> 1) : result >> 1;
      if (axis === 0) lat += delta;
      else lng += delta;
    }
    out.push([lat / 1e5, lng / 1e5]);
  }
  return out.length ? out[out.length - 1] : null;
}

async function getJson(url) {
  const response = await fetch(url, { headers: { 'X-Requested-With': 'XMLHttpRequest' } });
  if (!response.ok) throw new Error(`${response.status} from ${url}`);
  return response.json();
}

async function allPages(endpoint) {
  const rows = [];
  for (let page = 1; page <= 40; page += 1) {
    const data = await getJson(`${BASE}/${endpoint}?page=${page}`);
    const batch = data.activities ?? [];
    rows.push(...batch);
    if (batch.length < 500) break;
  }
  return rows;
}

async function geocode(lat, lng) {
  fs.mkdirSync(CACHE_DIR, { recursive: true });
  const cache = fs.existsSync(CACHE) ? JSON.parse(fs.readFileSync(CACHE, 'utf8')) : {};
  const key = `${lat.toFixed(3)},${lng.toFixed(3)}`;
  if (cache[key]) return cache[key];
  if (OFFLINE) return { place: null, country: null };

  const url = new URL('https://nominatim.openstreetmap.org/reverse');
  url.search = new URLSearchParams({
    lat: String(lat),
    lon: String(lng),
    format: 'jsonv2',
    zoom: '10',
    addressdetails: '1',
    'accept-language': 'en',
  }).toString();
  const response = await fetch(url, {
    headers: { 'User-Agent': 'samuraibike/1.0 (ridden-base index; samuraibike.com)' },
  });
  const data = response.ok ? await response.json() : {};
  const address = data.address ?? {};
  const place =
    address.city ?? address.town ?? address.village ?? address.municipality ?? address.county ?? null;
  cache[key] = { place, country: address.country ?? null };
  fs.writeFileSync(CACHE, `${JSON.stringify(cache, null, 2)}\n`);
  await new Promise((resolve) => setTimeout(resolve, 1100));
  return cache[key];
}

const activities = await allPages('activities');
const lines = await allPages('activities/lines');
const byId = new Map(activities.map((activity) => [activity.id, activity]));

const starts = [];
let undecoded = 0;
for (const line of lines) {
  const activity = byId.get(line.id);
  if (!activity || activity.type !== 'Ride') continue;
  const point = firstPoint(line.data ?? '');
  if (!point) {
    undecoded += 1;
    continue;
  }
  starts.push({ activity, lat: point[0], lng: point[1] });
}

// 1. density peaks: 5 km cells that hold at least two rides
const bins = new Map();
for (const [index, start] of starts.entries()) {
  const key = `${Math.round(start.lat / BIN_DEG)}:${Math.round(start.lng / BIN_DEG)}`;
  if (!bins.has(key)) bins.set(key, []);
  bins.get(key).push(index);
}
const peaks = [];
for (const members of bins.values()) {
  if (members.length < 2) continue;
  const lat = members.reduce((sum, i) => sum + starts[i].lat, 0) / members.length;
  const lng = members.reduce((sum, i) => sum + starts[i].lng, 0) / members.length;
  peaks.push({ lat, lng, weight: members.length });
}

// 2. merge peaks that are the same town
const parent = peaks.map((_, i) => i);
const find = (i) => {
  while (parent[i] !== i) {
    parent[i] = parent[parent[i]];
    i = parent[i];
  }
  return i;
};
for (let i = 0; i < peaks.length; i += 1) {
  for (let j = i + 1; j < peaks.length; j += 1) {
    if (km(peaks[i].lat, peaks[i].lng, peaks[j].lat, peaks[j].lng) <= MERGE_KM) {
      const a = find(i);
      const b = find(j);
      if (a !== b) parent[b] = a;
    }
  }
}
const merged = new Map();
for (let i = 0; i < peaks.length; i += 1) {
  const root = find(i);
  if (!merged.has(root)) merged.set(root, []);
  merged.get(root).push(peaks[i]);
}
const centres = [...merged.values()].map((group) => {
  const weight = group.reduce((sum, peak) => sum + peak.weight, 0);
  return {
    lat: group.reduce((sum, peak) => sum + peak.lat * peak.weight, 0) / weight,
    lng: group.reduce((sum, peak) => sum + peak.lng * peak.weight, 0) / weight,
  };
});

// 3. assign rides to the nearest centre
const assigned = new Map(centres.map((_, index) => [index, []]));
let dropped = 0;
for (const start of starts) {
  let best = null;
  let bestKm = ASSIGN_KM;
  for (const [index, centre] of centres.entries()) {
    const d = km(start.lat, start.lng, centre.lat, centre.lng);
    if (d < bestKm) {
      bestKm = d;
      best = index;
    }
  }
  if (best === null) dropped += 1;
  else assigned.get(best).push(start);
}

// 4. aggregate, name, and merge by town
const towns = new Map();
for (const [index, rides] of assigned) {
  if (rides.length < MIN_RIDES) continue;
  const centre = centres[index];
  const { place, country } = await geocode(centre.lat, centre.lng);
  if (!place || !country || NOT_A_TOWN.has(place.toLowerCase())) continue;

  const key = `${slugify(place)}-${slugify(country)}`;
  const ridesHere = rides.map((ride) => ride.activity);
  const months = Array.from({ length: 12 }, () => 0);
  const days = new Set();
  const dates = [];
  for (const ride of ridesHere) {
    const date = String(ride.date ?? '').slice(0, 10);
    if (date) {
      days.add(date);
      dates.push(date);
      const month = Number(date.slice(5, 7));
      if (month >= 1 && month <= 12) months[month - 1] += 1;
    }
  }
  dates.sort();
  const entry = towns.get(key) ?? {
    id: null,
    name: NAME_FIXES[place.toLowerCase()] ?? place,
    country,
    lat: 0,
    lng: 0,
    rides: 0,
    km: 0,
    ascentM: 0,
    longestKm: 0,
    days: 0,
    months: Array.from({ length: 12 }, () => 0),
    first: null,
    last: null,
    rideDates: [],
    home: Boolean(HOME_CITIES[slugify(place)]),
  };
  entry.rides += ridesHere.length;
  entry.km += ridesHere.reduce((sum, ride) => sum + Number(ride.distance ?? 0), 0) / 1000;
  entry.ascentM += ridesHere.reduce((sum, ride) => sum + Number(ride.total_elevation_gain ?? 0), 0);
  entry.longestKm = Math.max(entry.longestKm, ...ridesHere.map((ride) => Number(ride.distance ?? 0) / 1000));
  entry.lat = centre.lat;
  entry.lng = centre.lng;
  entry.rideDates.push(...dates);
  for (let month = 0; month < 12; month += 1) entry.months[month] += months[month];
  if (dates.length) {
    entry.first = !entry.first || dates[0] < entry.first ? dates[0] : entry.first;
    entry.last = !entry.last || dates[dates.length - 1] > entry.last ? dates[dates.length - 1] : entry.last;
  }
  towns.set(key, entry);
}

const bases = [...towns.values()]
  .map((entry) => {
    entry.rideDates.sort();
    entry.days = new Set(entry.rideDates).size;
    let visits = entry.rideDates.length ? 1 : 0;
    for (let i = 1; i < entry.rideDates.length; i += 1) {
      const gap = (Date.parse(entry.rideDates[i]) - Date.parse(entry.rideDates[i - 1])) / 86400000;
      if (gap > 21) visits += 1;
    }
    const home = HOME_CITIES[slugify(entry.name)];
    if (home) {
      entry.lat = home.lat;
      entry.lng = home.lng;
      entry.name = home.name;
    }
    entry.id = slugify(entry.name);
    const island = ISLAND[entry.name.toLowerCase()];
    return {
      id: entry.id,
      name: entry.name,
      country: entry.country,
      island: island?.island ?? null,
      destination: DESTINATIONS[`${entry.id}-${slugify(entry.country)}`] ?? null,
      lat: Number(entry.lat.toFixed(2)),
      lng: Number(entry.lng.toFixed(2)),
      rides: entry.rides,
      km: Math.round(entry.km),
      ascentM: Math.round(entry.ascentM),
      longestKm: Math.round(entry.longestKm),
      days: entry.days,
      visits,
      first: entry.first,
      last: entry.last,
      months: entry.months,
      home: entry.home,
    };
  })
  .sort((a, b) => b.rides - a.rides || a.name.localeCompare(b.name));

const edited = new Date().toISOString().slice(0, 10);

fs.writeFileSync(
  OUT_BASES,
  `${JSON.stringify(
    {
      source: `https://www.statshunters.com/share/${SHARE}`,
      updatedAt: edited,
      method:
        'Start point of every outdoor Ride, density-clustered; aggregates only. No names, tracks, timestamps or home coordinate are written.',
      minRides: MIN_RIDES,
      assignKm: ASSIGN_KM,
      totals: {
        activities: activities.length,
        outdoorRides: starts.length,
        undecoded,
        unassigned: dropped,
        bases: bases.length,
        ridesInBases: bases.reduce((sum, base) => sum + base.rides, 0),
      },
      bases,
    },
    null,
    2
  )}\n`
);

/**
 * The existing per-destination shape. Only places that already have a destination page are
 * folded in; the rest wait for their page.
 */
/**
 * Content id per base. Islands are one page: the Canary bases fold into an island id, so the
 * page shows the island's rides rather than only the town where the cluster happened to sit.
 */
const DESTINATION_IDS = {
  calpe: 'calpe',
  girona: 'girona',
  palma: 'mallorca',
  taipei: 'taiwan',
  'gold-coast': 'south-east-queensland',
  'puerto-de-la-cruz': 'tenerife',
  'las-palmas': 'gran-canaria',
  'san-bartolome-de-tirajana': 'gran-canaria',
  tias: 'lanzarote',
  pajara: 'fuerteventura',
  'brena-baja': 'la-palma',
  linkoping: 'linkoping',
  brisbane: 'brisbane',
  delft: 'delft',
  oudenaarde: 'oudenaarde',
  bormio: 'bormio',
  innsbruck: 'innsbruck',
  andermatt: 'andermatt',
  'le-bourg-d-oisans': 'le-bourg-d-oisans',
  'selva-di-val-gardena': 'selva-di-val-gardena',
};
const destinations = {};
let publishedRides = 0;
let publishedKm = 0;
for (const base of bases) {
  const id = DESTINATION_IDS[base.id];
  if (!id) continue;
  const existing = destinations[id];
  destinations[id] = {
    destination: base.destination,
    rides: (existing?.rides ?? 0) + base.rides,
    km: (existing?.km ?? 0) + base.km,
    first: !existing?.first || base.first < existing.first ? base.first : existing.first,
    last: !existing?.last || base.last > existing.last ? base.last : existing.last,
    days: (existing?.days ?? 0) + base.days,
    visits: (existing?.visits ?? 0) + base.visits,
  };
  publishedRides += base.rides;
  publishedKm += base.km;
}

fs.writeFileSync(
  OUT_RIDDEN,
  `${JSON.stringify(
    {
      updatedAt: edited,
      rides: publishedRides,
      km: publishedKm,
      destinations,
    },
    null,
    2
  )}\n`
);

const coverage = JSON.parse(fs.readFileSync(COVERAGE, 'utf8'));
coverage.viewed = edited;
fs.writeFileSync(COVERAGE, `${JSON.stringify(coverage, null, 2)}\n`);

console.log(`StatsHunters share ${SHARE}`);
console.log(`  ${activities.length} activities, ${starts.length} outdoor ride starts, ${undecoded} undecoded`);
console.log(`  ${dropped} starts further than ${ASSIGN_KM} km from any base`);
console.log(`  ${bases.length} bases with ${MIN_RIDES}+ rides: ${bases.reduce((sum, base) => sum + base.rides, 0)} rides`);
console.log(`  folded into ${Object.keys(destinations).length} existing destination(s)`);
for (const base of bases.slice(0, 15)) {
  console.log(`  ${String(base.rides).padStart(4)}  ${base.name}, ${base.country}${base.island ? ` (${base.island})` : ''}`);
}
console.log(`Wrote ${path.relative(ROOT, OUT_BASES)} and ${path.relative(ROOT, OUT_RIDDEN)}`);
