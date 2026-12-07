import raw from '../../data/derived/tour-winners.json';

export interface Edition {
  year: number;
  rider: string;
  country: string;
  team: string;
  distance_km: number;
  time_s: number;
  speed_kmh: number;
  birth_date: string;
  age: number;
  distance_basis: string;
  distance_source: string;
  distance_note: string;
}

export const editions = raw as unknown as Edition[];

export const cleanName = (name: string) => name.replace(/\s*\(cyclist\)\s*$/, '');

export function mean(values: number[]): number {
  return values.reduce((a, b) => a + b, 0) / values.length;
}

export function median(values: number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

export interface Fit {
  slope: number;
  intercept: number;
  r2: number;
  at: (x: number) => number;
}

/** Ordinary least squares on a numeric pair. Descriptive only - no causal claim. */
export function linearFit(
  rows: Edition[],
  xKey: 'year' | 'speed_kmh' | 'distance_km' | 'age',
  yKey: 'year' | 'speed_kmh' | 'distance_km' | 'age',
): Fit {
  const xs = rows.map((r) => r[xKey]);
  const ys = rows.map((r) => r[yKey]);
  const mx = mean(xs);
  const my = mean(ys);
  let num = 0;
  let den = 0;
  for (let i = 0; i < xs.length; i++) {
    num += (xs[i] - mx) * (ys[i] - my);
    den += (xs[i] - mx) ** 2;
  }
  const slope = num / den;
  const intercept = my - slope * mx;
  const ssTot = ys.reduce((acc, y) => acc + (y - my) ** 2, 0);
  const ssRes = ys.reduce((acc, y, i) => acc + (y - (intercept + slope * xs[i])) ** 2, 0);
  return { slope, intercept, r2: 1 - ssRes / ssTot, at: (x: number) => intercept + slope * x };
}

/** Median of ages within +/- halfWindow years of each edition. */
export function rollingMedian(rows: Edition[], halfWindow: number): Array<[number, number]> {
  return rows.map((row) => {
    const near = rows.filter((r) => Math.abs(r.year - row.year) <= halfWindow).map((r) => r.age);
    return [row.year, median(near)] as [number, number];
  });
}

export interface Career {
  rider: string;
  country: string;
  wins: number;
  first: number;
  last: number;
  span: number;
}

export function careers(): Career[] {
  const map = new Map<string, Career>();
  for (const row of editions) {
    const rider = cleanName(row.rider);
    const existing = map.get(rider);
    if (existing) {
      existing.wins += 1;
      existing.first = Math.min(existing.first, row.year);
      existing.last = Math.max(existing.last, row.year);
    } else {
      map.set(rider, { rider, country: row.country, wins: 1, first: row.year, last: row.year, span: 0 });
    }
  }
  return [...map.values()].map((c) => ({ ...c, span: c.last - c.first }));
}

export const summary = (() => {
  const fastest = editions.reduce((a, b) => (b.speed_kmh > a.speed_kmh ? b : a));
  const slowest = editions.reduce((a, b) => (b.speed_kmh < a.speed_kmh ? b : a));
  const youngest = editions.reduce((a, b) => (b.age < a.age ? b : a));
  const oldest = editions.reduce((a, b) => (b.age > a.age ? b : a));
  const repeat = careers().filter((c) => c.wins > 1);
  const repeatEditions = editions.filter((r) => (careers().find((c) => c.rider === cleanName(r.rider))?.wins ?? 0) > 1).length;
  return {
    editions: editions.length,
    meanAge: mean(editions.map((r) => r.age)),
    fastest,
    slowest,
    youngest,
    oldest,
    winners: careers().length,
    repeatWinners: repeat.length,
    repeatShare: (repeatEditions / editions.length) * 100,
    asRan: editions.filter((r) => r.distance_basis === 'as_ran').length,
  };
})();
