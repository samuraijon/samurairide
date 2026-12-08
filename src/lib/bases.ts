import { getCollection } from 'astro:content';
import type { CollectionEntry } from 'astro:content';
import coverage from '../data/rideCoverage.json';
import riddenBases from '../data/ridden-bases.json';

export type BaseEntry = CollectionEntry<'bases'>;

export const RIDE_COVERAGE = coverage;

/** A place the owner has ridden from at least three times. Aggregates only. */
export type RiddenBase = {
  id: string;
  name: string;
  country: string;
  island: string | null;
  destination: string | null;
  lat: number;
  lng: number;
  rides: number;
  km: number;
  ascentM: number;
  longestKm: number;
  days: number;
  visits: number;
  first: string | null;
  last: string | null;
  months: number[];
  home: boolean;
};

export const RIDDEN_BASES = riddenBases.bases as RiddenBase[];
export const RIDDEN_TOTALS = riddenBases.totals as {
  activities: number;
  outdoorRides: number;
  undecoded: number;
  unassigned: number;
  bases: number;
  ridesInBases: number;
};
export const RIDDEN_UPDATED = riddenBases.updatedAt;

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
