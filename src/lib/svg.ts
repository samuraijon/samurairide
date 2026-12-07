/** Small linear-scale and path helpers for server-rendered SVG charts. */

export interface LinearScale {
  at: (value: number) => number;
  ticks: (count: number) => number[];
}

export function linear(d0: number, d1: number, r0: number, r1: number): LinearScale {
  const at = (value: number) => r0 + ((value - d0) / (d1 - d0)) * (r1 - r0);
  const ticks = (count: number) => {
    const span = (d1 - d0) / count;
    const mag = Math.pow(10, Math.floor(Math.log10(span)));
    const norm = span / mag;
    const step = (norm >= 5 ? 10 : norm >= 2 ? 5 : norm >= 1 ? 2 : 1) * mag;
    const out: number[] = [];
    for (let v = Math.ceil(d0 / step) * step; v <= d1 + 1e-9; v += step) {
      out.push(Math.round(v * 1e6) / 1e6);
    }
    return out;
  };
  return { at, ticks };
}

export function linePath(points: Array<[number, number]>): string {
  return points
    .map((p, i) => `${i === 0 ? 'M' : 'L'}${p[0].toFixed(1)} ${p[1].toFixed(1)}`)
    .join(' ');
}

export function fmt(value: number, digits = 1): string {
  return value.toFixed(digits);
}
