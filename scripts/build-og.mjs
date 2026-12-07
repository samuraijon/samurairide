/**
 * Build the Open Graph card.
 *
 * Source of truth is `scripts/og/card.svg` (hand-authored) plus the repo's own terrain
 * pattern (SRTM contours + OSM roads) and DINish (SIL OFL; the self-hosted WOFF2 is
 * decompressed once to TTF so the rasteriser can read it). No ImageMagick, no system
 * fonts, no network access.
 *
 *   bun run og   ->  public/og.png  (1200 x 630)
 */
import { Resvg } from '@resvg/resvg-js';
import { readFileSync, writeFileSync } from 'node:fs';

const WIDTH = 1200;
const HEIGHT = 630;

const cardPath = 'scripts/og/card.svg';
const patternPath = 'public/patterns/wuling.svg';
const outPath = 'public/og.png';

const card = readFileSync(cardPath, 'utf8');
const patternSource = readFileSync(patternPath, 'utf8');

if (!card.includes('<!--TERRAIN-->')) {
  throw new Error(`${cardPath} is missing the <!--TERRAIN--> marker`);
}

const viewBox = patternSource.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
if (!viewBox) throw new Error(`${patternPath} is missing an 0 0 W H viewBox`);

const [vbWidth, vbHeight] = [Number(viewBox[1]), Number(viewBox[2])];
// Slightly over-scale so the terrain begins under the ink fade rather than at a hard seam.
const scale = Math.min(WIDTH / vbWidth, HEIGHT / vbHeight) * 1.12;
const tx = WIDTH - vbWidth * scale;
const ty = (HEIGHT - vbHeight * scale) / 2;

const pattern = patternSource.replace(/^[\s\S]*?<svg[^>]*>/, '').replace(/<\/svg>\s*$/, '');

const terrain = `<g transform="translate(${tx.toFixed(2)} ${ty.toFixed(2)}) scale(${scale.toFixed(4)})">${pattern}</g>`;
const svg = card.replace('<!--TERRAIN-->', terrain);

const resvg = new Resvg(svg, {
  fitTo: { mode: 'width', value: WIDTH },
  font: {
    loadSystemFonts: false,
    defaultFontFamily: 'DINish',
    fontFiles: ['scripts/og/fonts/DINish-Regular.ttf', 'scripts/og/fonts/DINish-Bold.ttf'],
  },
});

const rendered = resvg.render();

if (rendered.width !== WIDTH || rendered.height !== HEIGHT) {
  throw new Error(`Expected ${WIDTH}x${HEIGHT}, rendered ${rendered.width}x${rendered.height}`);
}

const png = rendered.asPng();
writeFileSync(outPath, png);
console.log(`Wrote ${outPath} — ${rendered.width}x${rendered.height}, ${(png.length / 1024).toFixed(1)} KB`);
