import type { APIRoute } from 'astro';
import { adsEnabled, adsPublisher } from '../lib/ads';

/**
 * /ads.txt — the file Google reads to confirm who may sell this site's ad space.
 *
 * It lives at the domain root, which for this static build means this endpoint
 * writes dist/ads.txt. Without a publisher id the file holds a comment and no
 * authorised seller, so no one is authorised until the id is set.
 */
export const prerender = true;

export const GET: APIRoute = () => {
  const body = adsEnabled
    ? `google.com, ${adsPublisher}, DIRECT, f08c47fec0942fa0\n`
    : '# AdSense is not enabled: set PUBLIC_ADSENSE_CLIENT to publish a seller line.\n';

  return new Response(body, {
    headers: {
      'Content-Type': 'text/plain; charset=utf-8',
      'Cache-Control': 'public, max-age=3600',
    },
  });
};
