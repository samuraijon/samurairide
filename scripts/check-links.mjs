#!/usr/bin/env bun
/**
 * Link audit.
 *
 * 1. Internal: walks every built HTML file, resolves href/src against dist/ and fails on
 *    anything missing.
 * 2. External: fetches every discovery URL declared in src/data/officialRoutes.ts and
 *    src/data/localInfo.ts (routes, climate, traffic, transport, stay). A 404/410, DNS
 *    failure or other hard error fails the audit. A bot-blocking status (202/401/403/405/406/
 *    429/503/999) is a "restricted" result: the link may stay, but the data entry must mark it
 *    `restricted: true` so the page tells the reader it was not confirmed from here.
 *
 * Usage:
 *   bun scripts/check-links.mjs                 # internal + external
 *   bun scripts/check-links.mjs --internal-only # skip network (offline/fast)
 */
import { readdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { OFFICIAL_ROUTES } from '../src/data/officialRoutes.ts';
import { LOCAL_INFO } from '../src/data/localInfo.ts';
import { EVENTS } from '../src/data/events.ts';
import { MONTHS } from '../src/lib/monthGuide.ts';
import { RIDING_LOCATIONS } from '../src/lib/ridingWeather.ts';

const DIST = path.resolve('dist');
const SKIP = /^(https?:|mailto:|tel:|data:|javascript:|\/\/|#)/i;
const INTERNAL_ONLY = process.argv.includes('--internal-only');

const CONCURRENCY = 4;
const TIMEOUT_MS = 25_000;
const RETRIES = 4;
const UA =
  'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36 samuraibike-linkaudit/1.0';
const RESTRICTED_STATUSES = new Set([202, 401, 403, 405, 406, 503, 999]);
const THROTTLE_STATUSES = new Set([429]);
const BACKOFF_MS = [4000, 8000, 16000, 20000];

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

/** Every external URL the sourced blocks can render, with a human label for failures. */
function discoveryUrls() {
  const urls = new Map();
  const add = (url, label, entry) => {
    if (!urls.has(url)) urls.set(url, { url, label, entry });
  };

  for (const route of OFFICIAL_ROUTES) {
    add(route.url, `route: ${route.publisher} — ${route.name}`, route);
  }
  for (const event of EVENTS) {
    add(event.url, `event: ${event.name}`, event);
  }
  for (const [id, info] of Object.entries(LOCAL_INFO)) {
    add(info.climate.source, `${id}: climate`, info.climate);
    add(info.traffic.basisSource.url, `${id}: traffic peaks`, info.traffic.basisSource);
    add(info.traffic.counts.url, `${id}: traffic counts`, info.traffic.counts);
    for (const fact of info.transport) add(fact.source, `${id}: transport — ${fact.label}`, fact);
    if (info.stay) add(info.stay.source, `${id}: stay`, info.stay);
    for (const base of info.bases ?? []) {
      add(base.climate.source, `${id}/${base.name}: climate`, base.climate);
      for (const fact of base.transport) {
        add(fact.source, `${id}/${base.name}: transport — ${fact.label}`, fact);
      }
    }
  }
  return [...urls.values()];
}

async function fetchOnce(url) {
  try {
    const res = await fetch(url, {
      redirect: 'follow',
      headers: {
        'user-agent': UA,
        accept: 'text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8',
        'accept-language': 'en',
      },
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    const status = res.status;
    await res.body?.cancel().catch(() => {});
    return { status, finalUrl: res.url };
  } catch (error) {
    return { status: 0, error: error?.name === 'TimeoutError' ? 'timeout' : String(error?.message ?? error) };
  }
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

// Wikimedia rate-limits bursts from one IP. Keep one request in flight per host, with a gap.
const hostChains = new Map();
function byHost(url, task) {
  const host = new URL(url).host;
  const previous = hostChains.get(host) ?? Promise.resolve();
  const next = previous.then(async () => {
    const result = await task();
    await sleep(1200);
    return result;
  });
  hostChains.set(host, next.catch(() => {}));
  return next;
}

async function checkExternal(entry) {
  let result;
  for (let attempt = 0; attempt < RETRIES; attempt += 1) {
    result = await byHost(entry.url, () => fetchOnce(entry.url));
    // Retry transient network failures and rate limits. Wikimedia briefly answers 429
    // when it sees a burst; that is a throttle, not a publisher block or a dead link.
    if (result.status === 0 || THROTTLE_STATUSES.has(result.status) || result.status === 503) {
      if (attempt < RETRIES - 1) await sleep(BACKOFF_MS[attempt] ?? 20_000);
      continue;
    }
    break;
  }
  let kind = 'ok';
  if (result.status >= 200 && result.status < 300 && result.status !== 202) kind = 'ok';
  else if (RESTRICTED_STATUSES.has(result.status)) kind = 'restricted';
  else if (THROTTLE_STATUSES.has(result.status)) kind = 'throttled';
  else kind = 'dead';
  return { ...entry, ...result, kind };
}

async function pool(items, limit, worker) {
  const results = new Array(items.length);
  let next = 0;
  async function run() {
    while (next < items.length) {
      const index = next++;
      results[index] = await worker(items[index]);
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, run));
  return results;
}

if (!existsSync(DIST)) {
  console.error('No dist/ — run `bun run build` first.');
  process.exit(1);
}

// --- internal -------------------------------------------------------------------------------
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

const uniqueBroken = [...new Map(broken.map((b) => [`${b.page}→${b.target}`, b])).values()];
console.log(`Checked ${checked} internal links across ${pages.length} pages.`);
console.log(uniqueBroken.length === 0 ? 'No broken internal links.' : `\n${uniqueBroken.length} broken internal links:\n`);

for (const { page, target } of uniqueBroken) console.log(`  ${page}  →  ${target}`);

// --- reverse-seasonality hub ----------------------------------------------------------------
const MONTH_SLUGS = MONTHS.map((month) => month.slug);
const monthHubIssues = [];
const hubIndex = path.join(DIST, 'when-to-go', 'index.html');

if (!existsSync(hubIndex)) {
  monthHubIssues.push('missing /when-to-go/ index');
} else {
  const html = await readFile(hubIndex, 'utf8');
  for (const slug of MONTH_SLUGS) {
    if (!html.includes(`href="/when-to-go/${slug}/"`)) {
      monthHubIssues.push(`/when-to-go/ does not link /when-to-go/${slug}/`);
    }
  }
}

for (const slug of MONTH_SLUGS) {
  const file = path.join(DIST, 'when-to-go', slug, 'index.html');
  if (!existsSync(file)) {
    monthHubIssues.push(`missing /when-to-go/${slug}/`);
    continue;
  }
  const html = await readFile(file, 'utf8');
  for (const other of MONTH_SLUGS) {
    if (other === slug) continue;
    if (!html.includes(`href="/when-to-go/${other}/"`)) {
      monthHubIssues.push(`/when-to-go/${slug}/ does not link /when-to-go/${other}/`);
    }
  }
  if (!html.includes('href="/when-to-go/"')) {
    monthHubIssues.push(`/when-to-go/${slug}/ does not link the index`);
  }
}

const monthPagesPresent = MONTH_SLUGS.filter((slug) =>
  existsSync(path.join(DIST, 'when-to-go', slug, 'index.html'))
).length;
console.log(
  `Month hub: ${monthPagesPresent}/${MONTH_SLUGS.length} month pages present; ${
    monthHubIssues.length === 0 ? 'index and months linked both ways' : `${monthHubIssues.length} issue(s)`
  }.`
);
for (const issue of monthHubIssues) console.log(`  ${issue}`);

// --- riding-weather hub ---------------------------------------------------------------------
const WEATHER_IDS = RIDING_LOCATIONS.map((location) => location.id);
const weatherIssues = [];
const weatherHub = path.join(DIST, 'riding-weather', 'index.html');

if (!existsSync(weatherHub)) {
  weatherIssues.push('missing /riding-weather/ index');
} else {
  const html = await readFile(weatherHub, 'utf8');
  for (const id of WEATHER_IDS) {
    if (!html.includes(`href="/riding-weather/${id}/"`)) {
      weatherIssues.push(`/riding-weather/ does not link /riding-weather/${id}/`);
    }
  }
}

for (const id of WEATHER_IDS) {
  const file = path.join(DIST, 'riding-weather', id, 'index.html');
  if (!existsSync(file)) {
    weatherIssues.push(`missing /riding-weather/${id}/`);
    continue;
  }
  const html = await readFile(file, 'utf8');
  for (const other of WEATHER_IDS) {
    if (other === id) continue;
    if (!html.includes(`href="/riding-weather/${other}/"`)) {
      weatherIssues.push(`/riding-weather/${id}/ does not link /riding-weather/${other}/`);
    }
  }
  if (!html.includes('href="/riding-weather/"')) {
    weatherIssues.push(`/riding-weather/${id}/ does not link the index`);
  }
}

const weatherPagesPresent = WEATHER_IDS.filter((id) =>
  existsSync(path.join(DIST, 'riding-weather', id, 'index.html'))
).length;
console.log(
  `Riding weather: ${weatherPagesPresent}/${WEATHER_IDS.length} destination pages present; ${
    weatherIssues.length === 0 ? 'index and destinations linked both ways' : `${weatherIssues.length} issue(s)`
  }.`
);
for (const issue of weatherIssues) console.log(`  ${issue}`);

if (INTERNAL_ONLY) {
  process.exit(
    uniqueBroken.length === 0 && monthHubIssues.length === 0 && weatherIssues.length === 0 ? 0 : 1
  );
}

// --- external -------------------------------------------------------------------------------
const discovery = discoveryUrls();
console.log(`\nFetching ${discovery.length} external discovery URLs (official routes, climate, traffic, transport)…`);

const external = await pool(discovery, CONCURRENCY, checkExternal);
const ok = external.filter((r) => r.kind === 'ok');
const restricted = external.filter((r) => r.kind === 'restricted');
const throttled = external.filter((r) => r.kind === 'throttled');
const dead = external.filter((r) => r.kind === 'dead');
const unmarked = restricted.filter((r) => r.entry?.restricted !== true);
const stale = ok.filter((r) => r.entry?.restricted === true);

console.log(
  `External: ${ok.length} ok, ${restricted.length} restricted, ${throttled.length} unverified (rate-limited), ${dead.length} dead.`
);

if (restricted.length > 0) {
  console.log('\nRestricted (kept as official links; page must flag them):');
  for (const r of restricted) {
    const marked = r.entry?.restricted === true ? 'marked' : 'NOT MARKED';
    console.log(`  ${r.status}  ${r.url}  [${r.label}] — ${marked}`);
  }
}

if (throttled.length > 0) {
  console.log('\nUnverified this run — the host rate-limited the audit after retries (not dead):');
  for (const r of throttled) console.log(`  ${r.status}  ${r.url}  [${r.label}]`);
}

if (stale.length > 0) {
  console.log('\nNote: these are marked restricted but answered 200 on this run (kept; re-check wording):');
  for (const r of stale) console.log(`  ${r.status}  ${r.url}  [${r.label}]`);
}

if (dead.length > 0) {
  console.log('\nDead:');
  for (const r of dead) {
    console.log(`  ${r.status || r.error}  ${r.url}  [${r.label}]`);
  }
}

if (unmarked.length > 0) {
  console.log('\nRestricted URLs missing `restricted: true` in the data (add it so the page says so):');
  for (const r of unmarked) console.log(`  ${r.url}  [${r.label}]`);
}

const failed =
  uniqueBroken.length > 0 ||
  monthHubIssues.length > 0 ||
  weatherIssues.length > 0 ||
  dead.length > 0 ||
  unmarked.length > 0;
process.exit(failed ? 1 : 0);
