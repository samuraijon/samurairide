/**
 * Distance and pointing helpers for base pages (P3).
 *
 * Everything here works on coordinates we already hold: a base's frontmatter, the first
 * point of a modelled route line, and the highest sampled point of a modelled climb. Nothing
 * is geocoded at build time and no coordinate is invented — a route or climb without
 * geometry simply has no point, and the page says so.
 */
export type LatLng = [number, number];

const RAD = Math.PI / 180;

/** Great-circle distance in km. */
export function haversineKm(a: LatLng, b: LatLng): number {
  const dLat = (b[0] - a[0]) * RAD;
  const dLng = (b[1] - a[1]) * RAD;
  const lat1 = a[0] * RAD;
  const lat2 = b[0] * RAD;
  const h =
    Math.sin(dLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(dLng / 2) ** 2;
  return 6371 * 2 * Math.asin(Math.min(1, Math.sqrt(h)));
}

export function nearest<T extends { lat: number; lng: number }>(
  point: LatLng,
  candidates: T[]
): { item: T; km: number } | undefined {
  let best: { item: T; km: number } | undefined;
  for (const item of candidates) {
    const km = haversineKm(point, [item.lat, item.lng]);
    if (!best || km < best.km) best = { item, km };
  }
  return best;
}

/** Geometry lines are stored [lng, lat]; Leaflet and this module want [lat, lng]. */
export function lineToLatLng(line: [number, number][]): LatLng[] {
  return line.map(([lng, lat]) => [lat, lng] as LatLng);
}

/**
 * The start of a ride: the first modelled point when there is one, otherwise the first
 * published waypoint. Returns undefined rather than guessing.
 */
export function routeStartPoint(route: {
  map?: { line?: [number, number][]; places?: { type: string; lat: number; lng: number }[] };
}): LatLng | undefined {
  const geometry = (route as { geometry?: { map?: { line?: [number, number][] } } }).geometry;
  if (geometry?.map?.line?.length) return lineToLatLng(geometry.map.line)[0];
  if (route.map?.line?.length) return [...route.map.line[0]] as LatLng;
  const start = route.map?.places?.find((place) => place.type === 'start');
  return start ? [start.lat, start.lng] : undefined;
}

/** The summit of a climb: the highest sampled point in its own modelled line, if plotted. */
export function climbSummit(geometry?: {
  map?: { line?: [number, number][] };
  profile?: number[];
}): LatLng | undefined {
  const line = geometry?.map?.line;
  const profile = geometry?.profile;
  if (!line?.length || !profile?.length) return undefined;
  let index = 0;
  for (let i = 1; i < profile.length; i += 1) if (profile[i] > profile[index]) index = i;
  const at = Math.round((index / (profile.length - 1)) * (line.length - 1));
  const [lng, lat] = line[Math.min(at, line.length - 1)];
  return [lat, lng];
}

/** A compact "12 km from the base" label, rounded to whole kilometres. */
export function reachLabel(km: number): string {
  return km < 1 ? 'under 1 km' : `${Math.round(km)} km`;
}
