#!/usr/bin/env bun
/**
 * Geocode the places the route pages name, via Nominatim (OSM), cached in
 * `.research/geocode.json`. These coordinates are only waypoints for the geometry model — they
 * are recorded here so a re-run is reproducible, not because they are published facts.
 */
import { readFileSync, writeFileSync, existsSync } from 'node:fs';

const CACHE = '.research/geocode.json';
const cache = existsSync(CACHE) ? JSON.parse(readFileSync(CACHE, 'utf8')) : {};

const places = {
  shitiping: ['Shitiping, Hualien, Taiwan', 'tw'],
  chenggong: ['Chenggong, Taitung, Taiwan', 'tw'],
  pinglin: ['Pinglin, New Taipei, Taiwan', 'tw'],
  beitou: ['Beitou, Taipei, Taiwan', 'tw'],
  yangmingshan: ['Yangmingshan, Taipei, Taiwan', 'tw'],
  shilin: ['Shilin, Taipei, Taiwan', 'tw'],
  canungra: ['Canungra, Queensland, Australia', 'au'],
  north_tamborine: ['North Tamborine, Queensland, Australia', 'au'],
  can_picafort: ['Can Picafort, Mallorca, Spain', 'es'],
  muro: ['Muro, Mallorca, Spain', 'es'],
  inca: ['Inca, Mallorca, Spain', 'es'],
  selva: ['Selva, Mallorca, Spain', 'es'],
  campanet: ['Campanet, Mallorca, Spain', 'es'],
  caimari: ['Caimari, Mallorca, Spain', 'es'],
  lluc: ['Santuari de Lluc, Mallorca, Spain', 'es'],
  port_de_pollenca: ['Port de Pollença, Mallorca, Spain', 'es'],
  formentor: ['Far de Formentor, Mallorca, Spain', 'es'],
  capdella: ['Es Capdellà, Mallorca, Spain', 'es'],
  port_andratx: ['Port dAndratx, Mallorca, Spain', 'es'],
  cala_figuera: ['Far de Cala Figuera, Mallorca, Spain', 'es'],
  galilea: ['Galilea, Mallorca, Spain', 'es'],
  estellencs: ['Estellencs, Mallorca, Spain', 'es'],
  puigpunyent: ['Puigpunyent, Mallorca, Spain', 'es'],
  valldemossa: ['Valldemossa, Mallorca, Spain', 'es'],
  soller: ['Sóller, Mallorca, Spain', 'es'],
  alcudia: ['Alcúdia, Mallorca, Spain', 'es'],
  peguera: ['Peguera, Mallorca, Spain', 'es'],
  pollenca: ['Pollença, Mallorca, Spain', 'es'],
  hualien: ['Hualien, Taiwan', 'tw'],
  taitung: ['Taitung, Taiwan', 'tw'],
  tianxiang: ['Tianxiang, Hualien, Taiwan', 'tw'],
  xindian: ['Xindian, New Taipei, Taiwan', 'tw'],
  jiaoxi: ['Jiaoxi, Yilan, Taiwan', 'tw'],
  shuishe: ['Shuishe, Nantou, Taiwan', 'tw'],
  ita_thao: ['Ita Thao, Nantou, Taiwan', 'tw'],
  puli: ['Puli, Nantou, Taiwan', 'tw'],
  wuling: ['Wuling, Nantou, Taiwan', 'tw'],
  dadaocheng: ['Dadaocheng, Taipei, Taiwan', 'tw'],
};

async function geocode(key, query, country) {
  if (cache[key]) return cache[key];
  const url = new URL('https://nominatim.openstreetmap.org/search');
  url.searchParams.set('q', query);
  url.searchParams.set('format', 'jsonv2');
  url.searchParams.set('limit', '1');
  url.searchParams.set('countrycodes', country);
  const response = await fetch(url, {
    headers: { 'User-Agent': 'samuraibike-geometry/1.0 (one-off waypoint research)' },
  });
  if (!response.ok) {
    console.log(`${key}: HTTP ${response.status}`);
    return null;
  }
  const [hit] = await response.json();
  if (!hit) {
    console.log(`${key}: no result for "${query}"`);
    return null;
  }
  const value = { lon: Number(Number(hit.lon).toFixed(5)), lat: Number(Number(hit.lat).toFixed(5)), label: hit.display_name };
  cache[key] = value;
  writeFileSync(CACHE, JSON.stringify(cache, null, 2));
  await new Promise((resolve) => setTimeout(resolve, 1100));
  return value;
}

for (const [key, [query, country]] of Object.entries(places)) {
  const hit = await geocode(key, query, country);
  if (hit) console.log(`${key.padEnd(18)} ${hit.lon},${hit.lat}  ${hit.label.split(',').slice(0, 3).join(',')}`);
}
