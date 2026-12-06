import type { APIRoute } from 'astro';
import { getCollection } from 'astro:content';

const escape = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

export const GET: APIRoute = async ({ site }) => {
  const base = site ?? new URL('https://samuraibike.com');
  const guides = await getCollection('guides');
  const routes = await getCollection('routes');

  const items = [
    ...guides.map((g) => ({
      title: g.data.title,
      description: g.data.summary,
      link: new URL(`/guides/${g.id}/`, base).toString(),
      date: new Date(g.data.updatedAt),
    })),
    ...routes.map((r) => ({
      title: r.data.title,
      description: r.data.summary,
      link: new URL(`/routes/${r.id}/`, base).toString(),
      date: new Date('2026-12-06'),
    })),
  ].sort((a, b) => b.date.getTime() - a.date.getTime());

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>samuraibike</title>
    <description>Independent cycling trip briefs.</description>
    <link>${base.toString()}</link>
${items
  .map(
    (item) => `    <item>
      <title>${escape(item.title)}</title>
      <description>${escape(item.description)}</description>
      <link>${item.link}</link>
      <pubDate>${item.date.toUTCString()}</pubDate>
    </item>`
  )
  .join('\n')}
  </channel>
</rss>`;

  return new Response(body, {
    headers: { 'Content-Type': 'application/xml; charset=utf-8' },
  });
};
