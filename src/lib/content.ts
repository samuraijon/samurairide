import { getCollection } from 'astro:content';
import type { CollectionEntry } from 'astro:content';

/**
 * The glob loader errors when a collection contains no files. `stays` deliberately ships
 * empty until accommodation has actually been visited, so return [] instead of failing
 * the build.
 */
export async function getStaysSafe(): Promise<CollectionEntry<'stays'>[]> {
  try {
    return await getCollection('stays');
  } catch {
    return [];
  }
}
