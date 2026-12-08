#!/usr/bin/env bun
/**
 * The release gate (QMS PR-03).
 *
 * Checks what a build cannot: that every published figure resolves to a source in REG-01,
 * that the register and the site cite each other, that no image carries a licence we cannot
 * use, that a sourced card's prose does not outrun its own numbers, and that nothing is stale.
 *
 * Usage:
 *   bun scripts/qms-check.mjs           # gate
 *   bun scripts/qms-check.mjs --json    # machine-readable summary
 *
 * Exit 1 on any error. Warnings never fail the gate; they are the audit's raw material.
 */
import { readdir, readFile } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import path from 'node:path';
import { load as parseYaml } from 'js-yaml';
import {
  ALL_SOURCES,
  SOURCES,
  PENDING_SOURCES,
  GRADE_MONTHS,
  LICENCE_ALLOWLIST,
  LICENCE_BLOCKLIST,
  sourceById,
  sourceByUrl,
} from '../src/data/sources.ts';

const CONTENT_DIRS = ['routes', 'destinations', 'climbs', 'bases', 'stays', 'reviews', 'guides'];
const NUMERIC_COLLECTIONS = new Set(['routes', 'climbs']);
const STALE_DAYS = 365;
const TODAY = new Date();

const errors = [];
const warnings = [];
const stats = {
  files: 0,
  withSource: 0,
  withSourceId: 0,
  photos: 0,
  citations: 0,
  refreshDueSoon: 0,
  refreshOverdue: 0,
  nextRefresh: null,
};

const fail = (message) => errors.push(message);
const warn = (message) => warnings.push(message);

function daysSince(dateString) {
  const then = new Date(`${dateString}T00:00:00Z`);
  if (Number.isNaN(then.valueOf())) return null;
  return Math.floor((TODAY - then) / 86_400_000);
}

/** Calendar months, clamping to the last day of a shorter month. */
function addMonths(dateString, months) {
  const start = new Date(`${dateString}T00:00:00Z`);
  if (Number.isNaN(start.valueOf())) return null;
  const day = start.getUTCDate();
  const target = new Date(Date.UTC(start.getUTCFullYear(), start.getUTCMonth() + months, 1));
  const lastDay = new Date(
    Date.UTC(target.getUTCFullYear(), target.getUTCMonth() + 1, 0)
  ).getUTCDate();
  target.setUTCDate(Math.min(day, lastDay));
  return target.toISOString().slice(0, 10);
}

async function walk(dir, extensions) {
  if (!existsSync(dir)) return [];
  const out = [];
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) out.push(...(await walk(full, extensions)));
    else if (extensions.some((ext) => entry.name.endsWith(ext))) out.push(full);
  }
  return out;
}

function frontmatter(text) {
  const match = text.match(/^---\r?\n([\s\S]*?)\r?\n---/);
  if (!match) return { fm: null, body: text };
  try {
    return { fm: parseYaml(match[1]) ?? {}, body: text.slice(match[0].length) };
  } catch (error) {
    return { fm: { __parseError: String(error.message ?? error) }, body: '' };
  }
}

function licenceOk(licence) {
  if (!licence) return false;
  if (LICENCE_BLOCKLIST.some((pattern) => pattern.test(licence))) return false;
  return LICENCE_ALLOWLIST.some((pattern) => pattern.test(licence));
}

// --- 1. register integrity ---------------------------------------------------------------
const seen = new Set();
for (const source of ALL_SOURCES) {
  if (!/^S-\d{3}$/.test(source.id)) fail(`REG-01: bad id "${source.id}" (must be S-nnn)`);
  if (seen.has(source.id)) fail(`REG-01: duplicate id ${source.id}`);
  seen.add(source.id);
  try {
    new URL(source.url);
  } catch {
    fail(`REG-01 ${source.id}: invalid url ${source.url}`);
  }
  if (!/^\d{4}-\d{2}-\d{2}$/.test(source.accessed)) {
    fail(`REG-01 ${source.id}: accessed must be YYYY-MM-DD`);
  }
  if (!(source.grade in GRADE_MONTHS)) {
    fail(`REG-01 ${source.id}: grade must be A, B or C (REG-20)`);
    continue;
  }
  if (source.retired) continue;

  const months = GRADE_MONTHS[source.grade];
  const due = addMonths(source.accessed, months);
  if (!due) continue;
  if (!stats.nextRefresh || due < stats.nextRefresh) stats.nextRefresh = due;
  // Pending entries are not relied on by a page yet; their due date is reported but not enforced.
  if (source.pending) continue;

  const daysLeft = Math.ceil((new Date(`${due}T00:00:00Z`) - TODAY) / 86_400_000);
  if (daysLeft < 0) {
    stats.refreshOverdue += 1;
    fail(
      `REG-01 ${source.id}: review overdue since ${due} (grade ${source.grade}, every ${months} month(s)) — re-read it and update accessed, or retire it`
    );
  } else if (daysLeft <= 30) {
    stats.refreshDueSoon += 1;
  }
}

// --- 2. register ↔ site (both directions) --------------------------------------------------
// A registered source must be cited somewhere in src/; a cited URL must be registered.
const corpusFiles = await walk(path.join('src'), ['.ts', '.astro', '.md', '.json']);
let corpus = '';
for (const file of corpusFiles) {
  if (path.normalize(file).endsWith(path.normalize('src/data/sources.ts'))) continue;
  corpus += await readFile(file, 'utf8');
}

for (const source of SOURCES) {
  if (!corpus.includes(source.url)) {
    fail(
      `REG-01 ${source.id} is registered but nothing in src/ cites it — cite it or move it to PENDING_SOURCES`
    );
  } else {
    stats.citations += 1;
  }
}
for (const source of PENDING_SOURCES) {
  if (corpus.includes(source.url)) {
    warn(
      `REG-01 ${source.id} is marked pending but is now cited — move it into the active register`
    );
  }
}

// --- 3. content ---------------------------------------------------------------------------
for (const collection of CONTENT_DIRS) {
  const dir = path.join('src', 'content', collection);
  for (const file of await walk(dir, ['.md'])) {
    stats.files += 1;
    const { fm, body } = frontmatter(await readFile(file, 'utf8'));
    if (!fm) continue;
    const rel = path.relative(process.cwd(), file);
    if (fm.__parseError) {
      fail(`${rel}: frontmatter does not parse — ${fm.__parseError}`);
      continue;
    }

    if (fm.source?.url) {
      stats.withSource += 1;
      const registered = sourceByUrl(fm.source.url);
      if (!registered) {
        fail(`${rel}: source.url is not in REG-01 — add it to src/data/sources.ts (${fm.source.url})`);
      } else if (fm.sourceId && fm.sourceId !== registered.id) {
        fail(
          `${rel}: sourceId ${fm.sourceId} does not match the registered id ${registered.id} for that url`
        );
      }
      if (!fm.source.checked) warn(`${rel}: source has no checked date`);
    }

    if (fm.sourceId) {
      stats.withSourceId += 1;
      const source = sourceById(fm.sourceId);
      if (!source) fail(`${rel}: sourceId ${fm.sourceId} does not exist in REG-01`);
    }
    if (fm.source && !fm.sourceId) {
      warn(`${rel}: has a source but no sourceId — add the S-number so the page can cite it`);
    }

    if (fm.verifiedAt) {
      const age = daysSince(fm.verifiedAt);
      if (age === null) fail(`${rel}: verifiedAt is not a date (${fm.verifiedAt})`);
      else if (age > STALE_DAYS) warn(`${rel}: verified ${fm.verifiedAt} (${age} days ago) — re-check`);
    } else if (fm.source) {
      warn(`${rel}: sourced content with no verifiedAt — nothing can go stale if nothing is dated`);
    }

    if (fm.photo) {
      stats.photos += 1;
      if (!fm.photo.licence) fail(`${rel}: photo has no licence`);
      else if (!licenceOk(fm.photo.licence)) {
        fail(`${rel}: photo licence "${fm.photo.licence}" is not publishable (NC/ND/editorial use)`);
      }
      for (const field of ['alt', 'author', 'source', 'licenceUrl']) {
        if (!fm.photo[field]) fail(`${rel}: photo is missing "${field}"`);
      }
    }

    // Claim lint (A6): a sourced card may not state a distance/ascent/grade in prose that its
    // own frontmatter does not carry. Catches prose drifting away from the verified figures.
    if (NUMERIC_COLLECTIONS.has(collection) && fm.source) {
      const allowed = new Set();
      for (const [key, value] of Object.entries(fm)) {
        if (typeof value === 'number') {
          allowed.add(String(value));
          allowed.add(value.toLocaleString('en-GB'));
        }
      }
      for (const match of body.matchAll(/(\d[\d,]*(?:\.\d+)?)\s*(km|m|%)\b/g)) {
        const value = match[1];
        if (!allowed.has(value) && !allowed.has(value.replace(/,/g, ''))) {
          warn(
            `${rel}: prose states "${match[0]}" which is not one of the card's own figures — check it against the source`
          );
        }
      }
    }
  }
}

// --- documented information (REG-04) -------------------------------------------------------
{
  const { readFileSync, existsSync, readdirSync } = await import('node:fs');
  const { basename } = await import('node:path');
  const registerPath = 'docs/qms/document-register.md';
  if (!existsSync(registerPath)) {
    errors.push(`${registerPath}: the document register is missing`);
  } else {
    const field = (text, label) => {
      const match = text.match(new RegExp(`^\\| ${label} \\| (.+?) \\|$`, 'm'));
      return match ? match[1].trim() : null;
    };
    const listed = new Set();
    let documents = 0;
    for (const line of readFileSync(registerPath, 'utf8').split('\n')) {
      if (!line.trim().startsWith('|')) continue;
      const cells = line.split('|').slice(1, -1).map((cell) => cell.trim());
      if (cells.length < 8 || !/^[A-Z]+-\d/.test(cells[0])) continue;
      documents += 1;
      const [id, , fileCell, version, , reviewed, next] = cells;
      if (!/^\d{4}-\d{2}-\d{2}$/.test(reviewed) || !/^\d{4}-\d{2}-\d{2}$/.test(next)) {
        errors.push(`REG-04: ${id} has a malformed review date`);
      }
      const file = fileCell.replace(/`/g, '');
      if (!file.endsWith('.md')) continue; // REG-01 / REG-02 are not markdown registers
      if (!existsSync(file)) {
        errors.push(`REG-04: ${id} points at ${file}, which does not exist`);
        continue;
      }
      listed.add(basename(file));
      const head = readFileSync(file, 'utf8').split('\n').slice(0, 20).join('\n');
      const agree = (label, expected, actual) => {
        if (!actual) {
          errors.push(`REG-04: ${id} is registered, but ${file} has no ${label} in its control table`);
        } else if (actual !== expected) {
          errors.push(`REG-04: ${id} says ${label} "${expected}", ${file} says "${actual}"`);
        }
      };
      agree('Version', version, field(head, 'Version'));
      agree('Last reviewed', reviewed, field(head, 'Last reviewed'));
      agree('Next review', next, field(head, 'Next review'));
    }
    const onDisk = readdirSync('docs/qms', { recursive: true })
      .map((entry) => String(entry))
      .filter((entry) => entry.endsWith('.md'));
    for (const entry of onDisk) {
      if (!listed.has(basename(entry))) {
        errors.push(`docs/qms/${entry} is a controlled document but is missing from REG-04`);
      }
    }
    if (documents < 10) errors.push(`REG-04: only ${documents} controlled documents found`);
    stats.documents = documents;
    stats.documentFiles = onDisk.length;
  }
}

// --- climb geometry (P2, REG-15) -----------------------------------------------------------
{
  const { readFileSync, existsSync, readdirSync, statSync } = await import('node:fs');
  const dir = 'src/data/climb-geometry';
  if (existsSync(dir)) {
    let plotted = 0;
    // `_rejections.json` is the record of withdrawn profiles, not a profile.
    for (const file of readdirSync(dir).filter((name) => name.endsWith('.json') && !name.startsWith('_'))) {
      const slug = file.replace('.json', '');
      const path = `${dir}/${file}`;
      const climbPath = `src/content/climbs/${slug}.md`;
      if (!existsSync(climbPath)) {
        errors.push(`geometry ${file} has no climb page (${climbPath})`);
        continue;
      }
      const geo = JSON.parse(readFileSync(path, 'utf8'));
      const published = Number(
        readFileSync(climbPath, 'utf8').match(/^lengthKm:\s*([\d.]+)/m)?.[1] ?? 'NaN'
      );
      if (Number.isNaN(published)) {
        errors.push(`${climbPath}: no lengthKm to check ${file} against`);
      } else if (Math.abs(geo.lengthKm - published) / published > 0.05) {
        errors.push(
          `geometry ${file}: modelled ${geo.lengthKm} km vs published ${published} km — over 5% (P2 done-when)`
        );
      }
      if (!geo.model?.tool || !geo.model?.base || !geo.model?.built) {
        errors.push(`geometry ${file}: no model provenance (REG-15)`);
      }
      if ((geo.profile?.length ?? 0) < 50) errors.push(`geometry ${file}: profile has fewer than 50 points`);
      if ((geo.map?.line?.length ?? 0) < 20) errors.push(`geometry ${file}: line has fewer than 20 points`);
      if (statSync(path).size > 12 * 1024) errors.push(`geometry ${file}: over the 12 KB budget`);
      plotted += 1;
    }
    stats.climbsPlotted = plotted;
  }
}

// --- route geometry (P2, REG-15) -----------------------------------------------------------
{
  const { readFileSync, existsSync, readdirSync, statSync } = await import('node:fs');
  const dir = 'src/data/route-geometry';
  if (!existsSync(dir)) {
    errors.push(`${dir}: no route geometry directory — routes have neither lines nor recorded absences`);
  } else {
    const rejectionPath = `${dir}/_rejections.json`;
    const rejections = existsSync(rejectionPath) ? JSON.parse(readFileSync(rejectionPath, 'utf8')) : {};
    const covered = new Set(Object.keys(rejections));
    let plotted = 0;

    for (const file of readdirSync(dir).filter((name) => name.endsWith('.json') && !name.startsWith('_'))) {
      const slug = file.replace('.json', '');
      const path = `${dir}/${file}`;
      const md = `src/content/routes/${slug}.md`;
      if (!existsSync(md)) {
        errors.push(`route geometry ${file} has no route page (${md})`);
        continue;
      }
      const geo = JSON.parse(readFileSync(path, 'utf8'));
      const published = Number(readFileSync(md, 'utf8').match(/^distanceKm:\s*([\d.]+)/m)?.[1] ?? 'NaN');
      if (Number.isNaN(published)) {
        errors.push(`${md}: no distanceKm to check ${file} against`);
      } else if (Math.abs(geo.lengthKm - published) / published > 0.05) {
        errors.push(`route geometry ${file}: modelled ${geo.lengthKm} km vs published ${published} km — over 5%`);
      }
      if (!geo.model?.tool || !geo.model?.base || !geo.model?.built) {
        errors.push(`route geometry ${file}: no model provenance (REG-15)`);
      }
      if ((geo.profile?.length ?? 0) < 50) errors.push(`route geometry ${file}: profile has fewer than 50 points`);
      if ((geo.map?.line?.length ?? 0) < 20) errors.push(`route geometry ${file}: line has fewer than 20 points`);
      if (statSync(path).size > 12 * 1024) errors.push(`route geometry ${file}: over the 12 KB budget`);
      covered.add(slug);
      plotted += 1;
    }

    for (const file of readdirSync('src/content/routes').filter((name) => name.endsWith('.md'))) {
      const slug = file.replace('.md', '');
      const text = readFileSync(`src/content/routes/${file}`, 'utf8');
      if (!covered.has(slug)) {
        errors.push(`route ${slug} has neither a modelled line nor a recorded absence in _rejections.json`);
      }
      if (/^profile:\s*\[.+\]/m.test(text)) {
        errors.push(`route ${slug} still carries a hand-entered profile`);
      }
    }

    for (const [slug, absence] of Object.entries(rejections)) {
      if (!existsSync(`src/content/routes/${slug}.md`)) errors.push(`_rejections.json names ${slug}, which is not a route`);
      if (absence.reason === 'distance-tolerance' && !(absence.publishedKm > 0 && absence.modelledKm > 0)) {
        errors.push(`_rejections.json: ${slug} has no numbers for its stated absence`);
      }
    }

    stats.routesPlotted = plotted;
  }
}

// --- data gate (PR-01, PR-02, WI-01) -------------------------------------------------------
// The route-card standard and the climb-consistency rule live in check-data.mjs: one rule, one
// owner. Known debt is in src/data/data-baseline.json, so this fails on regressions only.
{
  const { checkData } = await import('./check-data.mjs');
  const data = checkData();
  for (const message of data.errors) errors.push(message);
  for (const message of data.warnings) warnings.push(message);
  stats.data = data.stats;
}

// --- output -------------------------------------------------------------------------------
const summary = {
  errors: errors.length,
  warnings: warnings.length,
  stats,
  checkedAt: new Date().toISOString(),
};

if (process.argv.includes('--json')) {
  console.log(JSON.stringify({ ...summary, errors, warnings }, null, 2));
} else {
  console.log('QMS release gate — samuraibike\n');
  console.log(
    `Register: ${SOURCES.length} active, ${PENDING_SOURCES.length} pending for unpublished places (REG-01).`
  );
  console.log(
    `Refresh: ${stats.refreshDueSoon} due in the next 30 days, ${stats.refreshOverdue} overdue; next ${stats.nextRefresh ?? '—'} (REG-20).`
  );
  console.log(
    `Content: ${stats.files} files, ${stats.withSource} with a source, ${stats.withSourceId} with an S-ID, ${stats.photos} photos.`
  );
  console.log(`Citations: ${stats.citations}/${SOURCES.length} registered sources cited in src/.`);
  console.log(
    `Documents: ${stats.documents ?? 0} controlled in ${stats.documentFiles ?? 0} files (REG-04, matched both ways).`
  );
  console.log(
    `Geometry: ${stats.climbsPlotted ?? 0} climbs and ${stats.routesPlotted ?? 0} routes plotted from modelled line data (P2).`
  );
  if (stats.data) {
    console.log(
      `Data: ${stats.data.cardsComplete}/${stats.data.routes} route cards complete; ${stats.data.climbsPlotted} climb profiles live, ${stats.data.absences} withdrawn with a reason.\n`
    );
  } else {
    console.log('');
  }

  if (errors.length) {
    console.log(`ERRORS (${errors.length}) — the gate is closed:`);
    for (const message of errors) console.log(`  ✗ ${message}`);
    console.log('');
  }
  if (warnings.length) {
    console.log(`Warnings (${warnings.length}) — logged, not blocking:`);
    for (const message of warnings) console.log(`  ! ${message}`);
    console.log('');
  }
  if (!errors.length) console.log('Gate open. Nothing published is untraceable or unlicensed.');
}

process.exit(errors.length ? 1 : 0);
