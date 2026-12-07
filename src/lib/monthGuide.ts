import type { CollectionEntry } from 'astro:content';
import { localInfoFor, type Climate } from '../data/localInfo';

/**
 * The reverse-seasonality guide.
 *
 * One source of truth: the `monthScores` and `monthNotes` already published in each destination
 * brief. Nothing here re-scores a month, writes new month copy or invents a first-hand claim.
 * A score change in a brief changes the ranking, the matrix and every month page at the next
 * build.
 *
 * If a month has a score but no note, or no score at all, it is not ranked. The pages say why
 * instead of presenting a naked number.
 */

export type MonthMeta = { index: number; name: string; slug: string; short: string };

export const MONTHS: MonthMeta[] = [
  { index: 1, name: 'January', slug: 'january', short: 'Jan' },
  { index: 2, name: 'February', slug: 'february', short: 'Feb' },
  { index: 3, name: 'March', slug: 'march', short: 'Mar' },
  { index: 4, name: 'April', slug: 'april', short: 'Apr' },
  { index: 5, name: 'May', slug: 'may', short: 'May' },
  { index: 6, name: 'June', slug: 'june', short: 'Jun' },
  { index: 7, name: 'July', slug: 'july', short: 'Jul' },
  { index: 8, name: 'August', slug: 'august', short: 'Aug' },
  { index: 9, name: 'September', slug: 'september', short: 'Sep' },
  { index: 10, name: 'October', slug: 'october', short: 'Oct' },
  { index: 11, name: 'November', slug: 'november', short: 'Nov' },
  { index: 12, name: 'December', slug: 'december', short: 'Dec' },
];

export type ScoreBand = {
  label: string;
  description: string;
  tone: 'prime' | 'very-good' | 'workable' | 'poor' | 'no-go';
};

/** The same five bands used on /when/. Do not fork this copy. */
export function bandFor(score: number): ScoreBand {
  if (score >= 5) return { label: 'Prime', description: 'Book it.', tone: 'prime' };
  if (score >= 4)
    return { label: 'Very good', description: 'Very good, with a caveat.', tone: 'very-good' };
  if (score >= 3)
    return {
      label: 'Workable',
      description: 'Workable. You will make compromises.',
      tone: 'workable',
    };
  if (score >= 2) return { label: 'Poor', description: 'Poor. Have a plan B.', tone: 'poor' };
  return { label: 'Do not go', description: 'Do not go.', tone: 'no-go' };
}

function ordinal(value: number): string {
  const suffix =
    value % 100 >= 11 && value % 100 <= 13
      ? 'th'
      : (['th', 'st', 'nd', 'rd'][value % 10] ?? 'th');
  return `${value}${suffix}`;
}

export type ClimateBasis = {
  station: string;
  period: string;
  high: number;
  low: number;
  precip: number;
  source: string;
  checked: string;
};

function climateFor(
  destination: CollectionEntry<'destinations'>,
  monthIndex: number
): ClimateBasis | null {
  const info = localInfoFor(destination.id);
  if (!info) return null;
  const climate: Climate = info.climate;
  const high = climate.high[monthIndex - 1] ?? NaN;
  const low = climate.low[monthIndex - 1] ?? NaN;
  const precip = climate.precip[monthIndex - 1] ?? NaN;
  if (![high, low, precip].every((value) => Number.isFinite(value))) return null;
  return {
    station: climate.station,
    period: climate.period,
    high,
    low,
    precip,
    source: climate.source,
    checked: info.checked,
  };
}

export type MonthEntry = {
  destination: CollectionEntry<'destinations'>;
  score: number | null;
  note: string;
  climate: ClimateBasis | null;
  hasBasis: boolean;
  missingReason: string | null;
  band: ScoreBand | null;
  rank: number | null;
  rankLabel: string | null;
  tied: boolean;
  standing: string;
};

/** Rank every briefed destination for one month, straight from the briefs. */
export function monthGuide(
  destinations: CollectionEntry<'destinations'>[],
  monthIndex: number
): MonthEntry[] {
  const entries: MonthEntry[] = destinations.map((destination) => {
    const raw = destination.data.monthScores[monthIndex - 1];
    const score = Number.isFinite(raw) ? (raw as number) : null;
    const note = (destination.data.monthNotes[String(monthIndex)] ?? '').trim();
    const hasBasis = score !== null && note.length > 0;

    return {
      destination,
      score,
      note,
      climate: climateFor(destination, monthIndex),
      hasBasis,
      missingReason: hasBasis
        ? null
        : score === null
          ? 'The brief has no score for this month.'
          : 'The brief has no month note explaining this month, so it is not ranked here.',
      band: score === null ? null : bandFor(score),
      rank: null,
      rankLabel: null,
      tied: false,
      standing: '',
    };
  });

  const scored = entries.filter((entry) => entry.hasBasis) as (MonthEntry & { score: number })[];
  scored.sort(
    (a, b) => b.score - a.score || a.destination.data.title.localeCompare(b.destination.data.title)
  );

  for (const entry of entries) {
    if (!entry.hasBasis || entry.score === null) continue;
    const rank = 1 + scored.filter((other) => other.score > entry.score!).length;
    const tied = scored.filter((other) => other.score === entry.score).length > 1;
    entry.rank = rank;
    entry.rankLabel = ordinal(rank);
    entry.tied = tied;
    entry.standing = `${ordinal(rank)} of ${scored.length}${tied ? ', tied' : ''} on the published month score.`;
  }

  return entries;
}

function compressMonths(months: MonthMeta[]): string {
  if (months.length === 0) return '—';
  const runs: string[] = [];
  let start = 0;
  for (let i = 1; i <= months.length; i += 1) {
    const current = months[i]!;
    const previous = months[i - 1]!;
    if (i === months.length || current.index !== previous.index + 1) {
      const run = months.slice(start, i);
      runs.push(run.length === 1 ? run[0]!.short : `${run[0]!.short}–${run[run.length - 1]!.short}`);
      start = i;
    }
  }
  return runs.join(', ');
}

export type BestWindow = {
  max: number | null;
  months: MonthMeta[];
  label: string;
  hasWorkableWindow: boolean;
};

/** A destination's highest-scoring months, compressed to a range label. */
export function bestWindowFor(destination: CollectionEntry<'destinations'>): BestWindow {
  const scores = destination.data.monthScores;
  const valid = scores.filter((score) => Number.isFinite(score));
  if (valid.length === 0) {
    return { max: null, months: [], label: '—', hasWorkableWindow: false };
  }
  const max = Math.max(...valid);
  const months = MONTHS.filter((month) => scores[month.index - 1] === max);
  return { max, months, label: compressMonths(months), hasWorkableWindow: max >= 3 };
}

/** One cell of the 12 × 4 season matrix. */
export function monthCell(destination: CollectionEntry<'destinations'>, monthIndex: number) {
  const raw = destination.data.monthScores[monthIndex - 1];
  const score = Number.isFinite(raw) ? (raw as number) : null;
  const note = (destination.data.monthNotes[String(monthIndex)] ?? '').trim();
  const hasBasis = score !== null && note.length > 0;
  const best = bestWindowFor(destination);

  return {
    score,
    hasBasis,
    band: score === null ? null : bandFor(score),
    isBest: score !== null && best.max !== null && score === best.max,
  };
}
