/**
 * Build-time data layer for the race and edition pages.
 *
 * Everything here comes from registered tables: DT-003 (editions and courses),
 * DT-017 (the Douglas–Peucker census) and DT-018 (edition dates). The polylines
 * are DT-017's declared payload. Parsing happens once per build because Astro
 * keeps module state across pages.
 */

import corpusRaw from '../../data/derived/corpus.csv?raw';
import censusRaw from '../../data/derived/route-geometry-census.csv?raw';
import datesRaw from '../../data/derived/edition-dates.csv?raw';
import polylinesJson from '../../data/derived/route-polylines.json';
import { decodePolyline } from './polyline';

export interface Edition {
  name: string;
  /** Unique per row: two editions can share a name (Gent-Wevelgem men/women). */
  key: string;
  season: string;
  isStage: boolean;
  distanceKm: number | null;
  gainM: number | null;
  lowestM: number | null;
  highestM: number | null;
  starters: number | null;
  finishers: number | null;
  winnerSeconds: number | null;
  geometrySource: string;
}

export interface CensusRow {
  routeId: string;
  distanceKm: number | null;
  drawnVertices: number;
  toleranceDeg: number;
  medianDevKm: number;
  maxDevKm: number;
  tolerancePass: boolean;
}

export interface Dates {
  first: string;
  last: string;
  resultRows: number;
}

export interface Race {
  title: string;
  slug: string;
  editions: Edition[];
}

function parseCsv(text: string): Record<string, string>[] {
  const rows: string[][] = [];
  let field = '';
  let row: string[] = [];
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const ch = text[i];
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ',') { row.push(field); field = ''; }
    else if (ch === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else if (ch !== '\r') field += ch;
  }
  if (field.length || row.length) { row.push(field); rows.push(row); }
  const head = rows.shift() ?? [];
  return rows
    .filter((r) => r.length === head.length)
    .map((r) => Object.fromEntries(head.map((h, i) => [h, r[i]])));
}

const num = (v: string | undefined): number | null => {
  if (v === undefined) return null;
  const t = v.trim();
  if (t === '') return null;
  const n = Number(t);
  return Number.isFinite(n) ? n : null;
};

/** 32-bit FNV-1a, used only to keep slugs unique when two titles normalise alike. */
function hash(text: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) {
    h ^= text.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h.toString(16).padStart(8, '0').slice(0, 6);
}

export function slugify(text: string): string {
  return text
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/['’]/g, '')
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 60) || 'race';
}

/** The race a name belongs to: year and stage suffix removed. */
export function raceTitle(name: string): string {
  return name
    .replace(/^\d{4}\s+/, '')
    .replace(/\s+(Stage|Etappe|Rit)\s+\d+[a-z]?$/i, '')
    .replace(/\s*-\s*(ITT|TTT)$/i, '')
    .trim();
}

const nameCounts = new Map<string, number>();
export const duplicateNames = new Set<string>();
for (const r of parseCsv(corpusRaw)) {
  const n = (r.race_name ?? '').trim();
  const seen = (nameCounts.get(n) ?? 0) + 1;
  nameCounts.set(n, seen);
  if (seen > 1) duplicateNames.add(n);
}

const occurrence = new Map<string, number>();
export const editions: Edition[] = parseCsv(corpusRaw).map((r) => ({
  name: (r.race_name ?? '').trim(),
  key: (() => {
    const n = (r.race_name ?? '').trim();
    const i = occurrence.get(n) ?? 0;
    occurrence.set(n, i + 1);
    return `${n}#${i}`;
  })(),
  season: (r.season ?? '').trim(),
  isStage: r.is_stage === '1',
  distanceKm: num(r.distance_km),
  gainM: num(r.vertical_gain_m),
  lowestM: num(r.lowest_m),
  highestM: num(r.highest_m),
  starters: num(r.starters),
  finishers: num(r.finishers),
  winnerSeconds: num(r.winner_time_s),
  geometrySource: r.geometry_source ?? '',
}));

export const census = new Map<string, CensusRow>(
  parseCsv(censusRaw).map((r) => [
    (r.route_id ?? '').trim(),
    {
      routeId: (r.route_id ?? '').trim(),
      distanceKm: num(r.distance_km),
      drawnVertices: num(r.drawn_vertices) ?? 0,
      toleranceDeg: num(r.tolerance_deg) ?? 0,
      medianDevKm: num(r.median_dev_km) ?? 0,
      maxDevKm: num(r.max_dev_km) ?? 0,
      tolerancePass: r.tolerance_pass === 'yes',
    },
  ]),
);

export const dates = new Map<string, Dates>(
  parseCsv(datesRaw).map((r) => [
    (r.race_name ?? '').trim(),
    { first: r.first_date ?? '', last: r.last_date ?? '', resultRows: num(r.result_rows) ?? 0 },
  ]),
);

const encodedPolylines = polylinesJson as Record<string, string>;
const decodedCache = new Map<string, [number, number][]>();

function decodedLine(routeId: string): [number, number][] | null {
  const cached = decodedCache.get(routeId);
  if (cached) return cached;
  const encoded = encodedPolylines[routeId];
  if (!encoded) return null;
  const line = decodePolyline(encoded);
  decodedCache.set(routeId, line);
  return line;
}

export const races: Race[] = (() => {
  const byTitle = new Map<string, Edition[]>();
  for (const e of editions) {
    const title = raceTitle(e.name);
    const list = byTitle.get(title) ?? [];
    list.push(e);
    byTitle.set(title, list);
  }
  return [...byTitle.entries()]
    .map(([title, list]) => ({ title, slug: `${slugify(title)}-${hash(title)}`, editions: list }))
    .sort((a, b) => a.title.localeCompare(b.title));
})();

export const raceBySlug = new Map(races.map((r) => [r.slug, r]));

/** "3h 07m" from a winning time in seconds; null when the deposit has none. */
export function winnerTime(seconds: number | null): string | null {
  if (!seconds || seconds <= 0) return null;
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.round((seconds % 3600) / 60);
  return `${hours}h ${String(minutes).padStart(2, '0')}m`;
}

/** Metres of climbing per 100 km, rounded; null when either field is missing. */
export function climbPer100(gainM: number | null, distanceKm: number | null): number | null {
  if (gainM === null || !distanceKm) return null;
  return Math.round((gainM / distanceKm) * 100);
}

export function editionSlug(e: Edition): string {
  return `${slugify(e.name)}-${hash(e.key)}`;
}

/** True when two editions share a name, so one deposited trace cannot be attributed. */
export function routeAmbiguous(name: string): boolean {
  return duplicateNames.has(name.trim());
}

export function raceOf(name: string): Race {
  const title = raceTitle(name);
  const race = raceBySlug.get(`${slugify(title)}-${hash(title)}`);
  if (!race) throw new Error(`race not found for ${name}`);
  return race;
}

/** The drawn line, only when DT-017 says this route passed the R2 test. */
export interface RouteMap {
  path: string;
  start: [number, number];
  end: [number, number];
  width: number;
  height: number;
}

/**
 * Project one route into an SVG viewBox with a cosine correction for longitude.
 * Kept here rather than in page frontmatter so the geometry is written once and
 * can be checked without rendering a page.
 */
export function routeMap(name: string, maxWidth = 720, height = 300, pad = 24): RouteMap | null {
  const line = drawableLine(name);
  if (!line || line.length < 2) return null;
  const lats = line.map((p) => p[1]);
  const lons = line.map((p) => p[0]);
  const minLat = Math.min(...lats);
  const maxLat = Math.max(...lats);
  const minLon = Math.min(...lons);
  const midLat = (minLat + maxLat) / 2;
  const kx = Math.cos((midLat * Math.PI) / 180);
  const spanX = (Math.max(...lons) - minLon) * kx || 1e-6;
  const spanY = maxLat - minLat || 1e-6;
  // Fit the frame to the route instead of letterboxing a north-south stage into a
  // wide box: height is fixed, width follows the shape, clamped to a sane band.
  const width = Math.max(220, Math.min(maxWidth, Math.round((height * spanX) / spanY)));
  const scale = Math.min((width - 2 * pad) / spanX, (height - 2 * pad) / spanY);
  const offX = pad + (width - 2 * pad - spanX * scale) / 2;
  const offY = pad + (height - 2 * pad - spanY * scale) / 2;
  const project = (p: [number, number]): [number, number] => [
    offX + (p[0] - minLon) * kx * scale,
    offY + (maxLat - p[1]) * scale,
  ];
  const path = line
    .map((p, i) => {
      const [x, y] = project(p);
      return `${i === 0 ? 'M' : 'L'}${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(' ');
  return {
    path,
    start: project(line[0]),
    end: project(line[line.length - 1]),
    width,
    height,
  };
}

export function drawableLine(name: string): [number, number][] | null {
  if (routeAmbiguous(name)) return null;   // one trace, two editions: do not guess
  const row = census.get(name.trim());
  if (!row || !row.tolerancePass) return null;
  return decodedLine(name.trim());
}

export function speedKmh(e: Edition): number | null {
  if (!e.distanceKm || !e.winnerSeconds || e.winnerSeconds <= 0) return null;
  return e.distanceKm / (e.winnerSeconds / 3600);
}

export function formatDate(iso: string): string {
  if (!iso) return '';
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return iso;
  return parsed.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
}

export function dateRange(name: string): string {
  const d = dates.get(name.trim());
  if (!d || !d.first) return '';
  return d.first === d.last ? formatDate(d.first) : `${formatDate(d.first)} – ${formatDate(d.last)}`;
}
