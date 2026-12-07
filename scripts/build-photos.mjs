#!/usr/bin/env bun
/**
 * Generate responsive WebP variants for the Wikimedia photographs in public/images.
 *
 * Writes `<name>-<width>.webp` next to each JPEG and records the intrinsic size and
 * variant list in src/data/photoSizes.json, which Photo.astro reads for srcset/sizes.
 *
 * Usage: bun scripts/build-photos.mjs
 */
import { readdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import sharp from 'sharp';

const DIR = 'public/images';
const WIDTHS = [480, 800, 1400];

const files = (await readdir(DIR)).filter((file) => file.endsWith('.jpg')).sort();
const images = {};

for (const file of files) {
  const input = path.join(DIR, file);
  const { width, height } = await sharp(input).metadata();
  const targets = [...new Set(WIDTHS.map((w) => Math.min(w, width)))].sort((a, b) => a - b);
  const variants = [];

  for (const target of targets) {
    const out = path.join(DIR, `${file.replace(/\.jpg$/, '')}-${target}.webp`);
    await sharp(input)
      .resize({ width: target, withoutEnlargement: true })
      .webp({ quality: 65, effort: 4 })
      .toFile(out);
    variants.push({ width: target, src: `/${path.relative('public', out)}` });
  }

  images[`/images/${file}`] = { width, height, variants };
  console.log(`${file}: ${width}x${height}, ${variants.map((v) => v.width).join('/')}`);
}

await writeFile(
  'src/data/photoSizes.json',
  `${JSON.stringify({ generated: new Date().toISOString().slice(0, 10), images }, null, 2)}\n`
);
console.log(`wrote src/data/photoSizes.json for ${files.length} photos`);
