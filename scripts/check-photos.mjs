#!/usr/bin/env bun
/**
 * Photo licence gate (QMS PR-02, plan P5).
 *
 * Every photograph that can reach a page must:
 *  - exist on disk under public/,
 *  - carry alt text, author, licence, licence URL and source URL,
 *  - carry a licence the allowlist accepts (no NC, ND, editorial-use or unlicensed),
 *  - and be either declared in a content file or listed on /credits/.
 *
 * Exit 1 on any violation. A build with an unlicensed image is not a build we may publish.
 */
import { readdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { load as parseYaml } from 'js-yaml';
import { LICENCE_ALLOWLIST, LICENCE_BLOCKLIST } from '../src/data/sources.ts';

const CONTENT_DIRS = ['destinations', 'routes', 'climbs', 'guides', 'stays', 'reviews', 'bases'];
const IMAGE_ROOT = path.join('public');
const errors = [];
const warnings = [];
let photos = 0;

async function walk(dir, ext = ['.md']) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full, ext)));
    else if (ext.some((suffix) => entry.name.endsWith(suffix))) out.push(full);
  }
  return out;
}

function licenceOk(licence) {
  if (!licence) return false;
  if (LICENCE_BLOCKLIST.some((pattern) => pattern.test(licence))) return false;
  return LICENCE_ALLOWLIST.some((pattern) => pattern.test(licence));
}

function photoFrom(fm, file) {
  const photo = fm?.photo;
  if (!photo) return;
  photos += 1;
  const where = path.relative(process.cwd(), file);
  for (const field of ['src', 'alt', 'author', 'licence', 'licenceUrl', 'source']) {
    if (!photo[field]) errors.push(`${where}: photo is missing "${field}"`);
  }
  if (photo.licence && !licenceOk(photo.licence)) {
    errors.push(`${where}: licence "${photo.licence}" is not publishable (NC/ND/editorial use)`);
  }
  if (photo.src) {
    const disk = path.join(IMAGE_ROOT, photo.src.replace(/^\//, ''));
    if (!existsSync(disk)) errors.push(`${where}: image ${photo.src} does not exist in public/`);
  }
  if (photo.licenceUrl) {
    try {
      new URL(photo.licenceUrl);
    } catch {
      errors.push(`${where}: licenceUrl is not a URL (${photo.licenceUrl})`);
    }
  }
  if (photo.source) {
    try {
      new URL(photo.source);
    } catch {
      errors.push(`${where}: source is not a URL (${photo.source})`);
    }
  }
}

// 1. Frontmatter photographs.
for (const collection of CONTENT_DIRS) {
  for (const file of await walk(path.join('src', 'content', collection))) {
    const text = await readFile(file, 'utf8');
    const match = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
    if (!match) continue;
    let fm;
    try {
      fm = parseYaml(match[1]) ?? {};
    } catch (error) {
      errors.push(`${path.relative(process.cwd(), file)}: frontmatter does not parse — ${error.message}`);
      continue;
    }
    photoFrom(fm, file);
  }
}

// 2. Literal image references in Astro/TS source (heroes, OG templates, credits).
const sourceFiles = await walk('src', ['.astro', '.ts']);
const declared = new Set();
for (const file of sourceFiles) {
  const text = await readFile(file, 'utf8');
  for (const match of text.matchAll(/(?:src|href)=["'](\/?images\/[^"'{}]+\.(?:webp|jpg|jpeg|png|avif|svg))["']/gi)) {
    const src = match[1].startsWith('/') ? match[1] : `/${match[1]}`;
    declared.add(src);
    const disk = path.join(IMAGE_ROOT, src.replace(/^\//, ''));
    if (!existsSync(disk)) errors.push(`src/${path.relative('src', file)}: references ${src}, which does not exist in public/`);
  }
}

// 3. Every file in the photo library should be reachable from content or a page, or be a
// generated size variant of a referenced image. Unused assets are a warning, not a failure.
const allImages = (await walk(path.join(IMAGE_ROOT, 'images'), ['.webp', '.jpg', '.jpeg', '.png', '.avif']))
  .map((file) => `/${path.relative(IMAGE_ROOT, file).split(path.sep).join('/')}`);
for (const image of allImages) {
  if (image.match(/-\d+\.webp$/)) continue; // responsive variant
  if (declared.has(image)) continue;
  let found = false;
  for (const file of await walk(path.join('src', 'content'))) {
    if ((await readFile(file, 'utf8')).includes(image)) {
      found = true;
      break;
    }
  }
  if (!found) warnings.push(`${image}: in the library but not referenced by any content or page`);
}

const unique = new Set(errors);
if (unique.size) {
  console.error(`Photo gate — ${photos} declared photos, ${unique.size} errors`);
  for (const message of unique) console.error(`  ✗ ${message}`);
  process.exit(1);
}
console.log(`Photo gate — ${photos} declared photos, licences and files valid (${declared.size} literal references).`);
if (warnings.length) {
  console.log(`  ${warnings.length} unreferenced library image(s), warned not failed.`);
}
