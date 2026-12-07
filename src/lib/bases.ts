import { getCollection } from 'astro:content';
import type { CollectionEntry } from 'astro:content';
import coverage from '../data/rideCoverage.json';

export type BaseEntry = CollectionEntry<'bases'>;

export const RIDE_COVERAGE = coverage;

export const BRIEFED_ACTIVITIES = coverage.briefedCountries as Record<string, number>;

/** The glob loader errors on an empty collection; keep base pages safe during setup. */
export async function getBasesSafe(): Promise<BaseEntry[]> {
  try {
    return await getCollection('bases');
  } catch {
    return [];
  }
}

export function basePath(base: BaseEntry): string {
  return `/bases/${base.data.destination}/${base.data.slug}/`;
}

export function activitiesInCountry(country: string): number {
  return BRIEFED_ACTIVITIES[country] ?? 0;
}

export function statusLabel(status: string): string {
  return status === 'live' ? 'Verified' : status === 'writing' ? 'In progress' : 'Draft';
}
