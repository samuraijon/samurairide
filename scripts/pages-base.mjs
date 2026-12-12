// GitHub Pages serves a project site from a sub-path (`/samurairide/`), not the
// domain root. Astro prefixes the URLs it generates, but the pages also hold
// hard-coded root-absolute links (`/charts/`, `/images/...`). This pass adds the
// base path to those links after the build, and leaves everything else alone.
//
// Run by `npm run build`. PAGES_BASE must match `base` in astro.config.mjs.
import { readdir, readFile, writeFile, copyFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { join } from 'node:path';

const BASE = (process.env.PAGES_BASE ?? '/samurairide').replace(/\/+$/, '');
const DIST = 'dist';

if (!existsSync(DIST)) {
  console.error('pages-base: dist/ is missing; run astro build first');
  process.exit(1);
}

if (!BASE || BASE === '/') {
  console.log('pages-base: no sub-path, dist/ left unchanged');
  process.exit(0);
}

const prefix = (url) => {
  if (!url.startsWith('/') || url.startsWith('//')) return url;
  if (url === BASE || url.startsWith(`${BASE}/`)) return url;
  return BASE + url;
};

const rewriteSrcset = (value) =>
  value
    .split(',')
    .map((part) => {
      const [url, ...rest] = part.trim().split(/\s+/);
      return [prefix(url), ...rest].join(' ');
    })
    .join(', ');

const rewrite = (html) => {
  let hits = 0;
  const count = (before, after) => {
    if (before !== after) hits += 1;
    return after;
  };
  let out = html;
  out = out.replace(/\b(href|src)="(\/[^"]*)"/g, (m, attr, url) => {
    const fixed = prefix(url);
    return count(m, `${attr}="${fixed}"`);
  });
  out = out.replace(/\bsrcset="([^"]*)"/g, (m, value) => {
    const fixed = rewriteSrcset(value);
    return count(m, `srcset="${fixed}"`);
  });
  // Inline styles and <style> blocks: url(/images/...) and url('/images/...').
  out = out.replace(/url\((['"]?)(\/[^)'"]*)\1\)/g, (m, quote, url) => {
    const fixed = prefix(url);
    return count(m, `url(${quote}${fixed}${quote})`);
  });
  return { html: out, hits };
};

const walk = async (dir) => {
  const entries = await readdir(dir, { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) files.push(...(await walk(full)));
    else files.push(full);
  }
  return files;
};

const files = (await walk(DIST)).filter((file) => file.endsWith('.html'));
let pages = 0;
let links = 0;
for (const file of files) {
  const before = await readFile(file, 'utf8');
  const { html, hits } = rewrite(before);
  if (hits > 0) {
    await writeFile(file, html);
    links += hits;
    pages += 1;
  }
}

// GitHub Pages looks for 404.html at the root; the directory format writes
// 404/index.html. Copy it so an unknown path still gets the styled page.
const notFound = join(DIST, '404', 'index.html');
if (existsSync(notFound)) {
  await copyFile(notFound, join(DIST, '404.html'));
}

console.log(`pages-base: ${BASE} added to ${links} URL group(s) across ${pages} of ${files.length} pages`);
