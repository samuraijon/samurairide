import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';
import { getReviewsSafe } from '../lib/content';

const STATIC_PAGES = [
  '/',
  '/explore/',
  '/destinations/',
  '/routes/',
  '/climbs/',
  '/guides/',
  '/plan/',
  '/reports/',
  '/wiki/',
  '/contribute/',
  '/about/',
  '/contact/',
  '/community/',
  '/work-with-us/',
  '/press/',
  '/credits/',
  '/terms/',
  '/disclosure/',
  '/privacy/',
  '/cookies/',
  '/partner-policy/',
];

export const GET: APIRoute = async ({ site }) => {
  const base = site ?? new URL('https://samuraibike.com');

  const destinations = await getCollection('destinations');
  const indexableDestination = (id: string) => {
    const dest = destinations.find((d) => d.id === id);
    return dest ? !dest.data.noindex : false;
  };

  const urls: string[] = [...STATIC_PAGES];

  for (const dest of destinations) {
    if (!dest.data.noindex) urls.push(`/destinations/${dest.data.path}/`);
  }
  for (const route of await getCollection('routes')) {
    if (indexableDestination(route.data.destination)) urls.push(`/routes/${route.id}/`);
  }
  for (const climb of await getCollection('climbs')) {
    if (indexableDestination(climb.data.destination)) urls.push(`/climbs/${climb.id}/`);
  }
  for (const guide of await getCollection('guides')) {
    if (!guide.data.destination || indexableDestination(guide.data.destination)) {
      urls.push(`/guides/${guide.id}/`);
    }
  }

  for (const review of await getReviewsSafe()) {
    if (!review.data.draft && indexableDestination(review.data.destination)) {
      urls.push(`/reports/${review.id}/`);
    }
  }

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls
  .map((path) => `  <url><loc>${new URL(path, base).toString()}</loc></url>`)
  .join('\n')}
</urlset>`;

  return new Response(body, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
