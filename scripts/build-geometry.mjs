#!/usr/bin/env bun
/**
 * Geometry builder — climbs and routes, one pipeline.
 *
 * Reads researched BRouter extracts (`.research/*-geometry/*.geojson`), and writes the compact
 * payloads the site renders: a 100-point elevation profile and a simplified line, tagged with
 * the model that produced them (REG-15). Route extracts that do not exist yet are fetched from
 * the BRouter public service with the waypoints in ROUTE_WAYPOINTS; a route whose modelled
 * distance is more than 5% away from the published figure is skipped, loudly, and the page
 * states the absence instead (REG-12).
 */
import { readdirSync, readFileSync, writeFileSync, mkdirSync, statSync, existsSync } from 'node:fs';

const CLIMB_SRC = '.research/climb-geometry';
const ROUTE_SRC = '.research/route-geometry';
const CLIMB_OUT = 'src/data/climb-geometry';
const ROUTE_OUT = 'src/data/route-geometry';
const MAX_POINTS = 120;
const MAX_KB = 12;
const TOLERANCE = 0.05;
const BUILT = '2026-12-07';
const API = 'https://brouter.de/brouter';

mkdirSync(CLIMB_OUT, { recursive: true });
mkdirSync(ROUTE_OUT, { recursive: true });
mkdirSync(ROUTE_SRC, { recursive: true });

/**
 * [lng, lat] waypoints taken from each route page's own description, in the order the page
 * describes. Start and end repeat on a loop. Coordinates are waypoints for the model, not
 * published facts; the towns and landmarks they stand for are named in the route markdown.
 */
/** Human description of the alignment tried, for the page and the register when a route is withheld. */
const ROUTE_ALIGNMENT = {
  'taroko-gorge-hualien': 'Hualien to Tianxiang on Route 8, the one-way ride the page describes',
  'mount-tamborine-climb': 'Canungra to North Tamborine, the nearest named foot of the climb the page admits it has not fixed',
};

const ROUTE_WAYPOINTS = {
  // “from the emitting centres of the Alcúdia and Pollença bays … out to the Formentor lighthouse
  // and back the same way”: Can Picafort round trip along both bays.
  'far-de-formentor': [[3.152, 39.768], [3.135, 39.853], [3.082, 39.908], [3.211, 39.96], [3.016, 39.877], [3.135, 39.853], [3.152, 39.768]],
  // “linking the bay at Can Picafort and Platja d'Alcúdia with the villages of the Raiguer”.
  'llogarets-del-raiguer': [[3.152, 39.768], [3.056, 39.737], [2.911, 39.72], [2.895, 39.755], [2.966, 39.775], [3.016, 39.877], [3.135, 39.853], [3.152, 39.768]],
  // Northern Tramuntana loop from the bays; the page promises secondary roads for the climbs.
  'serra-de-tramuntana-nord': [[3.135, 39.853], [3.016, 39.877], [3.04, 39.895], [2.884, 39.823], [2.905, 39.77], [2.911, 39.72], [3.01, 39.643], [3.056, 39.737], [3.152, 39.768], [3.135, 39.853]],
  // Calvià coast to the Tramuntana south: Peguera, Andratx, Sóller, Valldemossa.
  'serra-de-tramuntana-sud': [[2.44, 39.535], [2.421, 39.575], [2.7151, 39.7663], [2.622, 39.71], [2.44, 39.535]],
  // “a lighthouse route — fars — shaped by the headlands”: Capdellà, Andratx, Port, Cala Figuera.
  'fars-de-ponent': [[2.44, 39.535], [2.47, 39.57], [2.421, 39.575], [2.389, 39.545], [2.366, 39.509], [2.389, 39.545], [2.528, 39.625], [2.47, 39.57], [2.44, 39.535]],
  // “the chapels above the Calvià coast”: Capdellà, Puigpunyent, Galilea, Estellencs, Andratx.
  'esglesietes-de-ponent': [[2.44, 39.535], [2.47, 39.57], [2.505, 39.565], [2.49, 39.6], [2.528, 39.625], [2.53, 39.61], [2.484, 39.642], [2.421, 39.575], [2.44, 39.535]],
  // “From Xindian it climbs steadily through tea country to Pinglin, then over the ridge to Jiaoxi.”
  'bei-yi-highway': [[121.54194, 24.96739], [121.71119, 24.93739], [121.77135, 24.82365]],
  // “Route 11 runs south from Hualien … Hualien to Shitiping is about 70 km … Shitiping to Taitung 110.”
  'east-coast-hualien-taitung': [[121.61973, 23.99134], [121.48, 23.62], [121.50956, 23.48266], [121.44, 23.3], [121.38044, 23.10531], [121.1506, 22.75537]],
  // “Leave Hualien on Route 8 … Turn around at Tianxiang.”
  'taroko-gorge-hualien': [[121.61973, 23.99134], [121.49396, 24.18251]],
  // “Ride anticlockwise … descend to Ita Thao and follow the east shore back.”
  'sun-moon-lake-loop': [[120.91186, 23.86604], [120.925, 23.88], [120.93368, 23.8471], [120.908, 23.852], [120.91186, 23.86604]],
  // “Follow the Tamsui river north to Beitou, then climb … to Yangmingshan”, descend to Shilin.
  'taipei-riverside-yangmingshan': [[121.5119, 25.05845], [121.445, 25.17], [121.50138, 25.13242], [121.5491, 25.15273], [121.52421, 25.09184], [121.5119, 25.05845]],
  'wuling-pass-from-puli': [[120.96915, 23.96667], [121.27614, 24.13711]],
  // “A hinterland climb … the exact start point [is] still to verify.” Canungra is the western foot.
  'mount-tamborine-climb': [[153.14191, -28.03859], [153.20586, -27.92263]],
};

const round = (value, places) => Number(Number(value).toFixed(places));

const haversine = (a, b) => {
  const toRad = (degrees) => (degrees * Math.PI) / 180;
  const [lon1, lat1] = a;
  const [lon2, lat2] = b;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return 2 * 6371008.8 * Math.asin(Math.sqrt(h));
};

const simplify = (line, max) => {
  if (line.length <= max) return line;
  const step = (line.length - 1) / (max - 1);
  return Array.from({ length: max }, (_, i) => line[Math.round(i * step)]);
};

const publishedKm = (kind, slug) => {
  const path = kind === 'climb' ? `src/content/climbs/${slug}.md` : `src/content/routes/${slug}.md`;
  try {
    const match = readFileSync(path, 'utf8').match(/^distanceKm:\s*([\d.]+)/m) ?? readFileSync(path, 'utf8').match(/^lengthKm:\s*([\d.]+)/m);
    return match ? Number(match[1]) : null;
  } catch {
    return null;
  }
};

async function fetchRoute(slug) {
  const waypoints = ROUTE_WAYPOINTS[slug];
  if (!waypoints) return null;
  const path = `${ROUTE_SRC}/${slug}.geojson`;
  if (existsSync(path)) return JSON.parse(readFileSync(path, 'utf8'));
  const url = `${API}?${new URLSearchParams({
    lonlats: waypoints.map(([lon, lat]) => `${lon},${lat}`).join('|'),
    profile: 'trekking',
    alternativeidx: '0',
    format: 'geojson',
  })}`;
  const response = await fetch(url, { headers: { 'User-Agent': 'samuraibike-geometry/1.0' } });
  if (!response.ok) {
    console.log(`  ! ${slug}: BRouter answered ${response.status}`);
    return null;
  }
  const body = await response.text();
  writeFileSync(path, body);
  await new Promise((resolve) => setTimeout(resolve, 1200));
  return JSON.parse(body);
}

/** Turn a BRouter FeatureCollection into the payload the site renders. */
function payload(kind, slug, feature, name, startPoint, finishPoint) {
  const coordinates = feature.geometry.coordinates;
  const props = feature.properties;
  const line = coordinates.map(([lon, lat]) => [lon, lat]);

  const distances = [0];
  for (let i = 1; i < coordinates.length; i += 1) {
    distances.push(distances[i - 1] + haversine(coordinates[i - 1], coordinates[i]));
  }
  const total = distances[distances.length - 1] || 1;
  const profile = Array.from({ length: 100 }, (_, i) => {
    const target = (i / 99) * total;
    let index = distances.findIndex((distance) => distance >= target);
    if (index < 1) index = 1;
    const before = distances[index - 1];
    const span = distances[index] - before || 1;
    const t = (target - before) / span;
    const elevation = coordinates[index - 1][2] + (coordinates[index][2] - coordinates[index - 1][2]) * t;
    return Math.round(elevation);
  });

  const simplified = simplify(line, MAX_POINTS).map(([lon, lat]) => [round(lon, 5), round(lat, 5)]);
  const centre = simplified[Math.floor(simplified.length / 2)];
  const lengthKm = round(Number(props['track-length']) / 1000, 2);

  return {
    slug,
    kind,
    name,
    startPoint,
    finishPoint,
    lengthKm,
    ascentM: Math.round(Number(props['filtered ascend'])),
    summitM: Math.round(Math.max(...profile)),
    startEle: profile[0],
    map: { center: [centre[1], centre[0]], zoom: 11, line: simplified },
    profile,
    model: {
      tool: props.creator ?? 'BRouter public service',
      base: 'OpenStreetMap',
      elevation: 'SRTM 30 m',
      built: BUILT,
    },
  };
}

const rows = [];
const rejections = {};

function write(kind, slug, geometry) {
  const dir = kind === 'climb' ? CLIMB_OUT : ROUTE_OUT;
  const path = `${dir}/${slug}.json`;
  writeFileSync(path, JSON.stringify(geometry));
  const kb = statSync(path).size / 1024;
  rows.push({ kind, slug, km: geometry.lengthKm, points: geometry.map.line.length, kb });
  if (kb > MAX_KB) console.log(`  ! ${slug} is ${kb.toFixed(1)} KB, over the ${MAX_KB} KB budget`);
}

function accept(kind, slug, lengthKm, extra = '') {
  const published = publishedKm(kind, slug);
  if (!published) {
    console.log(`skip ${slug}: no published distance to check against`);
    if (kind === 'route') rejections[slug] = { reason: 'no-published-distance' };
    return false;
  }
  const error = Math.abs(lengthKm - published) / published;
  if (error > TOLERANCE) {
    console.log(
      `skip ${slug}: modelled ${lengthKm} km vs published ${published} km — ${(error * 100).toFixed(1)}% out, over the ${TOLERANCE * 100}% tolerance${extra ? ` (${extra})` : ''}`
    );
    if (kind === 'route') {
      rejections[slug] = {
        reason: 'distance-tolerance',
        publishedKm: published,
        modelledKm: lengthKm,
        errorPct: Number(((error * 100).toFixed(1))),
        alignment: ROUTE_ALIGNMENT[slug] ?? 'the route\u2019s published start and finish',
        gross: error > 0.25,
      };
    }
    return false;
  }
  return true;
}

// --- climbs --------------------------------------------------------------------------------
for (const file of readdirSync(CLIMB_SRC).filter((name) => name.endsWith('.final.json'))) {
  const slug = file.replace('.final.json', '');
  const raw = JSON.parse(readFileSync(`${CLIMB_SRC}/${file}`, 'utf8'));
  if (!raw.profile?.length || !raw.map?.line?.length) continue;
  if (!accept('climb', slug, raw.lengthKm)) continue;
  write('climb', slug, {
    slug,
    kind: 'climb',
    name: raw.name,
    startPoint: raw.startPoint,
    finishPoint: raw.finishPoint,
    lengthKm: raw.lengthKm,
    ascentM: raw.ascentM,
    summitM: raw.summitM,
    startEle: Math.round(raw.startEle),
    map: {
      center: [round(raw.map.center[0], 4), round(raw.map.center[1], 4)],
      zoom: raw.map.zoom,
      line: simplify(raw.map.line, MAX_POINTS).map(([lng, lat]) => [round(lng, 5), round(lat, 5)]),
    },
    profile: raw.profile.map((metres) => Math.round(metres)),
    model: { tool: 'BRouter public service', base: 'OpenStreetMap', elevation: 'SRTM 30 m', built: BUILT },
  });
}

// --- routes --------------------------------------------------------------------------------
for (const slug of Object.keys(ROUTE_WAYPOINTS)) {
  const collection = await fetchRoute(slug);
  if (!collection?.features?.length) {
    console.log(`skip ${slug}: no extract and no usable response`);
    rejections[slug] = { reason: 'no-extract' };
    continue;
  }
  const feature = collection.features[0];
  const content = readFileSync(`src/content/routes/${slug}.md`, 'utf8');
  const start = content.match(/^startPoint:\s*(.+)$/m)?.[1].trim() ?? '';
  const finish = content.match(/^finishPoint:\s*(.+)$/m)?.[1].trim() ?? '';
  const geometry = payload('route', slug, feature, slug, start, finish);
  if (!accept('route', slug, geometry.lengthKm)) continue;
  write('route', slug, geometry);
}

writeFileSync(`${ROUTE_OUT}/_rejections.json`, JSON.stringify(rejections, null, 2));

const byKind = (kind) => rows.filter((row) => row.kind === kind);
console.log(`Route absences recorded: ${Object.keys(rejections).length} (${ROUTE_OUT}/_rejections.json)`);
console.log(`\nClimb payloads: ${byKind('climb').length}; route payloads: ${byKind('route').length}`);
for (const row of rows.sort((a, b) => a.kind.localeCompare(b.kind) || a.slug.localeCompare(b.slug))) {
  console.log(
    `  ${row.kind.padEnd(5)} ${row.slug.padEnd(30)} ${String(row.km).padStart(6)} km  ${String(row.points).padStart(3)} pts  ${row.kb.toFixed(1)} KB`
  );
}
