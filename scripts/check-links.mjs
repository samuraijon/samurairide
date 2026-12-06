#!/usr/bin/env bun
/**
 * Internal link audit over dist/.
 *
 * Walks every built HTML file, extracts href/src, resolves internal paths against the static
 * output and fails on anything missing. External links, mailto/tel and bare fragments are skipped.
 */
import { readdir, readFile, stat } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';

const DIST = path.resolve('dist');
const SKIP = /^(https?:|mailto:|tel:|data:|javascript:|\/\/|#)/i;

async function walk(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full)));
    else if (entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

function resolves(target) {
  const clean = target.split('#')[0].split('?')[0];
  if (!clean.startsWith('/')) return true;
  const rel = decodeURIComponent(clean.replace(/^\//, ''));
  if (rel === '') return existsSync(path.join(DIST, 'index.html'));
  const candidates = [
    path.join(DIST, rel),
    path.join(DIST, rel, 'index.html'),
    path.join(DIST, `${rel}.html`),
  ];
  return candidates.some((candidate) => existsSync(candidate));
}

if (!existsSync(DIST)) {
  console.error('No dist/ — run `bun run build` first.');
  process.exit(1);
}

const pages = await walk(DIST);
const broken = [];
let checked = 0;

for (const page of pages) {
  const html = await readFile(page, 'utf8');
  const rel = path.relative(DIST, page);
  const matches = html.matchAll(/(?:href|src)="([^"]+)"/g);
  for (const match of matches) {
    const target = match[1];
    if (!target || SKIP.test(target)) continue;
    checked += 1;
    if (!resolves(target)) broken.push({ page: rel, target });
  }
}

const unique = [...new Map(broken.map((b) => [`${b.page}→${b.target}`, b])).values()];

console.log(`Checked ${checked} internal links across ${pages.length} pages.`);
if (unique.length === 0) {
  console.log('No broken internal links.');
  process.exit(0);
}

console.log(`\n${unique.length} broken:\n`);
for (const { page, target } of unique) console.log(`  ${page}  →  ${target}`);
process.exit(1);
