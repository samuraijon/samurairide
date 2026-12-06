/** Absolute URL for canonical and JSON-LD. */
export function abs(site: URL | undefined, path: string): string {
  const base = site ?? new URL('https://samuraibike.com');
  return new URL(path, base).toString();
}

export type Crumb = { name: string; path: string };

export function breadcrumbs(items: Crumb[], site: URL | undefined) {
  return {
    '@context': 'https://schema.org',
    '@type': 'BreadcrumbList',
    itemListElement: items.map((item, i) => ({
      '@type': 'ListItem',
      position: i + 1,
      name: item.name,
      item: abs(site, item.path),
    })),
  };
}

export function articleLd(opts: {
  site: URL | undefined;
  path: string;
  title: string;
  description: string;
  updated?: string;
  author?: string;
  type?: 'Article' | 'HowTo' | 'Place';
}) {
  const type = opts.type ?? 'Article';
  return {
    '@context': 'https://schema.org',
    '@type': type,
    headline: opts.title,
    description: opts.description,
    url: abs(opts.site, opts.path),
    ...(opts.updated ? { dateModified: opts.updated } : {}),
    ...(opts.author
      ? { author: { '@type': 'Person', name: opts.author } }
      : { author: { '@type': 'Organization', name: 'samuraibike' } }),
    publisher: { '@type': 'Organization', name: 'samuraibike' },
    isAccessibleForFree: true,
  };
}
