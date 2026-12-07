#!/usr/bin/env bun
/**
 * Static accessibility gate (A12).
 *
 * Not a substitute for a screen reader, and it does not claim WCAG conformance. It catches
 * the structural faults that are cheap to fix and embarrassing to ship: images without an
 * alt attribute, form controls without a label, pages with no h1 or more than one, empty
 * links and empty buttons.
 *
 * Runs against dist/, so it checks what actually published rather than what the source
 * intended.
 */
import { readdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';

const DIST = path.resolve('dist');

if (!existsSync(DIST)) {
  console.error('No dist/ — run `bun run build` first.');
  process.exit(1);
}

async function walk(dir) {
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full)));
    else if (entry.name.endsWith('.html')) out.push(full);
  }
  return out;
}

const pages = await walk(DIST);
const issues = [];
let images = 0;
let controls = 0;

let redirects = 0;

for (const page of pages) {
  const html = await readFile(page, 'utf8');
  const rel = path.relative(DIST, page);

  // A redirect stub is not a page a reader reads. /wiki/ is a deliberate 301 and its
  // generated HTML carries no headings by design — skip it, but count it so the number
  // is visible rather than quietly ignored.
  if (/http-equiv=["']?refresh/i.test(html)) {
    redirects += 1;
    continue;
  }
  const body = html.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');

  for (const match of body.matchAll(/<img\b[^>]*>/gi)) {
    images += 1;
    if (!/\balt\s*=/.test(match[0])) issues.push(`${rel}: <img> without alt — ${match[0].slice(0, 90)}`);
  }

  for (const match of body.matchAll(/<(input|select|textarea)\b[^>]*>/gi)) {
    const tag = match[0];
    if (/type\s*=\s*["'](hidden|submit|button|reset)["']/i.test(tag)) continue;
    controls += 1;
    const hasLabel = /\baria-label\s*=|\baria-labelledby\s*=|\bid\s*=/i.test(tag);
    if (!hasLabel) issues.push(`${rel}: form control without id/label — ${tag.slice(0, 90)}`);
  }

  const h1s = [...body.matchAll(/<h1\b/gi)].length;
  if (h1s === 0) issues.push(`${rel}: no <h1>`);
  if (h1s > 1) issues.push(`${rel}: ${h1s} <h1> elements`);

  for (const match of body.matchAll(/<a\b[^>]*>\s*<\/a>/gi)) {
    if (/aria-label|aria-labelledby|title=/.test(match[0])) continue;
    issues.push(`${rel}: empty link`);
  }
  for (const match of body.matchAll(/<button\b[^>]*>\s*<\/button>/gi)) {
    if (/aria-label|aria-labelledby|title=/.test(match[0])) continue;
    issues.push(`${rel}: empty button`);
  }
}

console.log('Accessibility gate — static structure only\n');
console.log(
  `Pages: ${pages.length} (${redirects} redirect stub${redirects === 1 ? '' : 's'} skipped); images: ${images}; form controls: ${controls}.`
);

if (issues.length === 0) {
  console.log('No structural issues found (alt, labels, one h1, non-empty links/buttons).');
  console.log('Not checked here: contrast, focus order, screen-reader flow — see REG-13.');
} else {
  console.log(`\n${issues.length} issue(s):`);
  for (const issue of issues) console.log(`  ✗ ${issue}`);
}

process.exit(issues.length ? 1 : 0);
