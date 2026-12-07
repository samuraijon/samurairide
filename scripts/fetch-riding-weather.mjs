#!/usr/bin/env bun
/**
 * Build src/data/ridingWeather.json from NASA POWER daily reanalysis.
 *
 * For each destination grid cell, fetch ten full years of daily precipitation, maximum
 * temperature and mean wind, then count per calendar month:
 *   dry    — precipitation < 1 mm
 *   hot    — daily maximum >= 30 °C
 *   windy  — mean wind at 2 m >= 8 m/s (~29 km/h)
 *   riding — dry AND maximum between 5 and 28 °C (our definition, stated on the page)
 *
 * NASA POWER has no restrictions on use; the project asks to be cited with the service
 * name, version and access date. This script records those in the output.
 *
 * Usage: bun scripts/fetch-riding-weather.mjs
 */
import { writeFile } from 'node:fs/promises';

const START = '20150101';
const END = '20241231';
const YEARS = 10;

const LOCATIONS = {
  taiwan: { label: 'Taipei', lat: 25.033, lon: 121.5654 },
  'south-east-queensland': { label: 'Brisbane', lat: -27.4698, lon: 153.0251 },
  mallorca: { label: 'Palma de Mallorca', lat: 39.5696, lon: 2.6502 },
  girona: { label: 'Girona Airport', lat: 41.901, lon: 2.7605 },
};

const MONTH_NAMES = [
  'January', 'February', 'March', 'April', 'May', 'June',
  'July', 'August', 'September', 'October', 'November', 'December',
];

const API = 'https://power.larc.nasa.gov/api/temporal/daily/point';
const PARAMS = 'PRECTOTCORR,T2M_MAX,WS2M';

async function fetchLocation(key, location) {
  const url =
    `${API}?parameters=${PARAMS}&community=RE` +
    `&longitude=${location.lon}&latitude=${location.lat}` +
    `&start=${START}&end=${END}&format=JSON`;

  let lastError;
  for (let attempt = 0; attempt < 3; attempt += 1) {
    try {
      const res = await fetch(url);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const json = await res.json();
      const params = json?.properties?.parameter;
      if (!params?.PRECTOTCORR || !params?.T2M_MAX || !params?.WS2M) {
        throw new Error('missing parameters in response');
      }
      return { url, params, header: json.header };
    } catch (error) {
      lastError = error;
      await new Promise((resolve) => setTimeout(resolve, 2000 * (attempt + 1)));
    }
  }
  throw new Error(`${key}: ${lastError?.message}`);
}

function monthlyCounts(params) {
  const dates = Object.keys(params.PRECTOTCORR);
  const days = Array.from({ length: 12 }, () => ({
    dry: 0, hot: 0, windy: 0, riding: 0, total: 0,
  }));

  for (const date of dates) {
    const rain = params.PRECTOTCORR[date];
    const tmax = params.T2M_MAX[date];
    const wind = params.WS2M[date];
    if ([rain, tmax, wind].some((v) => v === -999 || v == null)) continue;
    const month = Number(date.slice(4, 6)) - 1;
    const bucket = days[month];
    bucket.total += 1;

    const dry = rain < 1;
    if (dry) bucket.dry += 1;
    if (tmax >= 30) bucket.hot += 1;
    if (wind >= 8) bucket.windy += 1;
    if (dry && tmax >= 5 && tmax <= 28) bucket.riding += 1;
  }

  return days.map((bucket, index) => ({
    month: index + 1,
    name: MONTH_NAMES[index],
    dryDays: +(bucket.dry / YEARS).toFixed(1),
    hotDays: +(bucket.hot / YEARS).toFixed(1),
    windyDays: +(bucket.windy / YEARS).toFixed(1),
    ridingDays: +(bucket.riding / YEARS).toFixed(1),
  }));
}

const locations = {};
let serviceVersion = 'v2';
for (const [key, location] of Object.entries(LOCATIONS)) {
  const { url, params, header } = await fetchLocation(key, location);
  serviceVersion = header?.api?.version ?? serviceVersion;
  locations[key] = {
    ...location,
    months: monthlyCounts(params),
    apiUrl: url,
    sourceResolution:
      (header?.sources ?? []).filter((source) => source !== 'POWER').join(', ') || 'MERRA-2',
  };
  console.log(`fetched ${key} (${location.label})`);
  await new Promise((resolve) => setTimeout(resolve, 800));
}

const output = {
  source: 'NASA POWER daily point API',
  project: 'NASA Langley Research Center Prediction Of Worldwide Energy Resources (POWER)',
  sourceUrl: 'https://power.larc.nasa.gov/docs/referencing/',
  api: API,
  serviceVersion,
  accessed: new Date().toISOString().slice(0, 10),
  period: `${START.slice(0, 4)}–${END.slice(0, 4)}`,
  grid: 'native NASA POWER meteorology grid (MERRA-2 / GEOS-IT), roughly 0.5° × 0.625°',
  definition: {
    dry: 'daily precipitation < 1 mm',
    hot: 'daily maximum temperature ≥ 30 °C',
    windy: 'mean wind at 2 m ≥ 8 m/s',
    riding: 'dry, daily maximum 5–28 °C (our definition, not a forecast)',
  },
  locations,
};

await writeFile('src/data/ridingWeather.json', `${JSON.stringify(output, null, 2)}\n`);
console.log('wrote src/data/ridingWeather.json');
