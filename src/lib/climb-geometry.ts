/**
 * Committed geometry, built by `bun scripts/build-geometry.mjs` (P2).
 *
 * Every payload carries its model (BRouter / OSM / SRTM) so the page can label a modelled line
 * as modelled. A route or climb with no payload is simply not plotted — the route pages also
 * read `_rejections.json`, so an absence comes with the number that caused it.
 */
export type Geometry = {
  slug: string;
  kind: 'climb' | 'route';
  name: string;
  startPoint: string;
  finishPoint: string;
  lengthKm: number;
  ascentM: number;
  summitM: number;
  startEle: number;
  map: { center: [number, number]; zoom: number; line: [number, number][] };
  profile: number[];
  model: { tool: string; base: string; elevation: string; built: string };
};

export type GeometryAbsence =
  | {
      reason: 'distance-tolerance';
      publishedKm: number;
      modelledKm: number;
      errorPct: number;
      alignment?: string;
      gross?: boolean;
    }
  | { reason: 'no-extract' | 'no-published-distance' };

const load = (glob: Record<string, unknown>, prefix: string) =>
  Object.fromEntries(
    Object.entries(glob)
      .filter(([path]) => !path.split('/').pop()!.startsWith('_'))
      .map(([path, value]) => [path.split('/').pop()!.replace('.json', ''), value])
  ) as Record<string, Geometry>;

const climbFiles = import.meta.glob('/src/data/climb-geometry/*.json', {
  eager: true,
  import: 'default',
}) as Record<string, unknown>;

const routeFiles = import.meta.glob('/src/data/route-geometry/*.json', {
  eager: true,
  import: 'default',
}) as Record<string, unknown>;

export const CLIMB_GEOMETRY = load(climbFiles, 'climbs');
export const ROUTE_GEOMETRY = load(routeFiles, 'routes');

export const ROUTE_ABSENCE = ((routeFiles['/src/data/route-geometry/_rejections.json'] ?? {}) as Record<
  string,
  GeometryAbsence
>);

export const geometryFor = (slug: string): Geometry | undefined => CLIMB_GEOMETRY[slug];
export const routeGeometryFor = (slug: string): Geometry | undefined => ROUTE_GEOMETRY[slug];
export const routeAbsenceFor = (slug: string): GeometryAbsence | undefined => ROUTE_ABSENCE[slug];
