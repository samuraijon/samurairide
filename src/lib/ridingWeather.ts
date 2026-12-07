import ridingWeather from '../data/ridingWeather.json';
import { MONTHS, type MonthMeta } from './monthGuide';

/**
 * The riding-weather layer.
 *
 * One source of truth: `src/data/ridingWeather.json` already backs the table on every
 * destination brief. This module only derives summaries from it — it does not re-score a
 * month or turn modelled counts into a forecast.
 */

export type RidingMonth = {
  month: number;
  name: string;
  dryDays: number;
  hotDays: number;
  windyDays: number;
  ridingDays: number;
};

export type RidingLocation = {
  id: string;
  label: string;
  lat: number;
  lon: number;
  months: RidingMonth[];
};

type RawLocation = Omit<RidingLocation, 'id'>;

const rawLocations = ridingWeather.locations as unknown as Record<string, RawLocation>;

/** Alphabetical by station label, so every page and table uses the same order. */
export const RIDING_LOCATIONS: RidingLocation[] = Object.entries(rawLocations)
  .map(([id, location]) => ({ id, ...location }))
  .sort((a, b) => a.label.localeCompare(b.label));

export const RIDING_WEATHER = {
  period: ridingWeather.period,
  source: ridingWeather.source,
  sourceUrl: ridingWeather.sourceUrl,
  accessed: ridingWeather.accessed,
  grid: ridingWeather.grid,
  definition: ridingWeather.definition as Record<'dry' | 'hot' | 'windy' | 'riding', string>,
};

export function ridingFor(id: string): RidingLocation | undefined {
  return RIDING_LOCATIONS.find((location) => location.id === id);
}

export type RidingTone = 'w4' | 'w3' | 'w2' | 'w1' | 'w0';

export type RidingBand = {
  key: RidingTone;
  label: string;
  description: string;
};

/** The bands are day-count bins, not the 0–5 editorial month scores. */
export function ridingBand(days: number): RidingBand {
  if (days >= 25)
    return {
      key: 'w4',
      label: '25+ days',
      description: 'At least 25 modelled riding days in the month.',
    };
  if (days >= 20)
    return {
      key: 'w3',
      label: '20–24 days',
      description: 'Twenty to twenty-four modelled riding days.',
    };
  if (days >= 15)
    return {
      key: 'w2',
      label: '15–19 days',
      description: 'Fifteen to nineteen modelled riding days.',
    };
  if (days >= 10)
    return {
      key: 'w1',
      label: '10–14 days',
      description: 'Ten to fourteen modelled riding days.',
    };
  return {
    key: 'w0',
    label: 'Under 10 days',
    description: 'Fewer than ten modelled riding days.',
  };
}

function compressMonths(months: MonthMeta[]): string {
  if (months.length === 0) return '—';
  const runs: string[] = [];
  let start = 0;
  for (let i = 1; i <= months.length; i += 1) {
    const current = months[i];
    const previous = months[i - 1]!;
    if (!current || current.index !== previous.index + 1) {
      const run = months.slice(start, i);
      runs.push(run.length === 1 ? run[0]!.short : `${run[0]!.short}–${run[run.length - 1]!.short}`);
      start = i;
    }
  }
  return runs.join(', ');
}

export type RidingWindow = {
  max: number;
  months: MonthMeta[];
  label: string;
};

/** A location's best month(s) by modelled riding days; ties stay tied. */
export function bestRidingWindow(location: RidingLocation): RidingWindow {
  const max = Math.max(...location.months.map((month) => month.ridingDays));
  const months = MONTHS.filter(
    (month) => location.months[month.index - 1]?.ridingDays === max
  );
  return { max, months, label: max > 0 ? compressMonths(months) : '—' };
}

export type RidingTotals = {
  dry: number;
  hot: number;
  windy: number;
  riding: number;
};

export function ridingTotals(location: RidingLocation): RidingTotals {
  return location.months.reduce(
    (totals, month) => ({
      dry: totals.dry + month.dryDays,
      hot: totals.hot + month.hotDays,
      windy: totals.windy + month.windyDays,
      riding: totals.riding + month.ridingDays,
    }),
    { dry: 0, hot: 0, windy: 0, riding: 0 }
  );
}

export type RidingLeader = {
  month: MonthMeta;
  max: number;
  winners: RidingLocation[];
  runnerUp: { location: RidingLocation; value: number } | null;
};

/** For each month, the station(s) with the most modelled riding days. */
export function ridingLeaders(): RidingLeader[] {
  return MONTHS.map((month) => {
    const index = month.index - 1;
    const ranked = RIDING_LOCATIONS.map((location) => ({
      location,
      value: location.months[index]?.ridingDays ?? 0,
    })).sort(
      (a, b) => b.value - a.value || a.location.label.localeCompare(b.location.label)
    );
    const max = ranked[0]?.value ?? 0;
    const winners = ranked.filter((entry) => entry.value === max).map((entry) => entry.location);
    const next = ranked.find((entry) => entry.value < max) ?? null;
    return {
      month,
      max,
      winners,
      runnerUp: next ? { location: next.location, value: next.value } : null,
    };
  });
}

export function formatDays(value: number): string {
  return value.toFixed(1);
}
