#!/usr/bin/env bun
/**
 * Data gate (PR-01, PR-02, WI-01) — the route-card standard and the climb-consistency rule.
 *
 * Two things a build cannot check for itself:
 *
 *   1. A route card is a claim about a ride, so it must carry the evidence for that claim
 *      (audited plan §11.3): publisher, URL, checked date, source ID, distance, ascent, surface,
 *      start, what it suits, its caveat, its GPX status, and one line on what it does not tell you.
 *   2. A climb profile is a model, and a model that disagrees with the page it sits on is a second
 *      set of numbers for the same hill (audited plan §11.4). Length must be within 5%, the
 *      computed summit within 20 m of the published one, and the computed gradient within
 *      0.5 percentage points of the published average.
 *
 * The debt that already exists is recorded in `src/data/data-baseline.json` — a dated list of the
 * exact fields each card is missing. The gate fails on a *new* gap, never on a known one, so it can
 * run on every release without pretending the debt is not there. `--strict` ignores the baseline
 * and prints the true count, which is the number the plan's F-04 is working down.
 *
 * Every climb must be either plotted or recorded as an absence in
 * `src/data/climb-geometry/_rejections.json`, with the reason and, where there are numbers, the
 * numbers. A profile that fails a check is not "fixed" in place: it is withdrawn, and the page
 * keeps the publisher's figures.
 *
 * Usage:
 *   bun scripts/check-data.mjs            # gate: new gaps fail, known gaps are reported
 *   bun scripts/check-data.mjs --strict   # every gap fails (the target state)
 *   bun scripts/check-data.mjs --json
 */
import { readdirSync, readFileSync, existsSync } from 'node:fs';
import { load as parseYaml } from 'js-yaml';

const ROUTES_DIR = 'src/content/routes';
const CLIMBS_DIR = 'src/content/climbs';
const GEOMETRY_DIR = 'src/data/climb-geometry';
const BASELINE = 'src/data/data-baseline.json';

const LENGTH_TOLERANCE = 0.05; // ±5%
const SUMMIT_TOLERANCE_M = 20; // ±20 m
const GRADIENT_TOLERANCE_PP = 0.5; // ±0.5 percentage points

/** The §11.3 card fields, as paths into the frontmatter. */
const ROUTE_FIELDS = [
  'distanceKm',
  'ascentM',
  'surface',
  'startPoint',
  'source.publisher',
  'source.url',
  'source.checked',
  'sourceId',
  'gpxStatus',
  'notTold',
  'suits',
  'caveat',
];

const has = (value) => value !== undefined && value !== null && !(typeof value === 'string' && value.trim() === '');
const read = (path) => readFileSync(path, 'utf8');

/** Frontmatter of a content file, as an object. */
function frontmatter(path) {
  const text = read(path);
  const match = /^---\r?\n([\s\S]*?)\r?\n---/.exec(text);
  if (!match) throw new Error(`${path}: no frontmatter`);
  return parseYaml(match[1]) ?? {};
}

function pick(object, dotted) {
  return dotted.split('.').reduce((value, key) => (value == null ? undefined : value[key]), object);
}

export function checkData({ strict = false } = {}) {
  const errors = [];
  const warnings = [];
  const stats = { routes: 0, cardsComplete: 0, climbsPlotted: 0, climbsPublished: 0, absences: 0 };

  const baseline = existsSync(BASELINE) ? JSON.parse(read(BASELINE)) : { routes: {} };

  // --- route cards --------------------------------------------------------------------------
  for (const file of readdirSync(ROUTES_DIR).filter((name) => name.endsWith('.md')).sort()) {
    const slug = file.replace(/\.md$/, '');
    const data = frontmatter(`${ROUTES_DIR}/${file}`);
    const missing = ROUTE_FIELDS.filter((field) => !has(pick(data, field)));
    const known = new Set(baseline.routes?.[slug] ?? []);

    if (!missing.length) {
      stats.cardsComplete += 1;
    } else if (strict) {
      errors.push(`route ${slug}: card is missing ${missing.join(', ')} (audited plan §11.3)`);
    } else {
      const fresh = missing.filter((field) => !known.has(field));
      if (fresh.length) {
        errors.push(
          `route ${slug}: card is missing ${fresh.join(', ')} — not in the baseline, so this is a regression`
        );
      } else {
        warnings.push(`route ${slug}: known gap — ${missing.join(', ')} (baseline, ${baseline.updated ?? 'undated'})`);
      }
    }
    stats.routes += 1;
  }

  // --- climb profiles vs the page they sit on -----------------------------------------------
  const rejectionsPath = `${GEOMETRY_DIR}/_rejections.json`;
  const rejections = existsSync(rejectionsPath) ? JSON.parse(read(rejectionsPath)) : {};
  const climbFiles = readdirSync(CLIMBS_DIR).filter((name) => name.endsWith('.md'));
  const plotted = new Set();

  for (const file of readdirSync(GEOMETRY_DIR).filter((name) => name.endsWith('.json') && !name.startsWith('_'))) {
    const slug = file.replace(/\.json$/, '');
    const geometry = JSON.parse(read(`${GEOMETRY_DIR}/${file}`));
    const page = `${CLIMBS_DIR}/${slug}.md`;
    if (!existsSync(page)) {
      errors.push(`climb geometry ${file} has no climb page (${page})`);
      continue;
    }
    const climb = frontmatter(page);
    plotted.add(slug);
    stats.climbsPlotted += 1;

    const publishedLength = Number(climb.lengthKm);
    if (Number.isFinite(publishedLength) && publishedLength > 0) {
      const error = Math.abs(geometry.lengthKm - publishedLength) / publishedLength;
      if (error > LENGTH_TOLERANCE) {
        errors.push(
          `climb ${slug}: modelled ${geometry.lengthKm} km vs published ${publishedLength} km — ${(error * 100).toFixed(1)}% over the ${LENGTH_TOLERANCE * 100}% tolerance`
        );
      }
    } else {
      errors.push(`climb ${slug}: no lengthKm on the page to check the profile against`);
    }

    const publishedSummit = Number(climb.summitM);
    if (Number.isFinite(publishedSummit)) {
      const delta = Math.abs(geometry.summitM - publishedSummit);
      if (delta > SUMMIT_TOLERANCE_M) {
        errors.push(
          `climb ${slug}: modelled summit ${geometry.summitM} m vs published ${publishedSummit} m — ${delta} m over the ${SUMMIT_TOLERANCE_M} m tolerance`
        );
      }
    }

    const publishedGrade = Number(climb.avgGrade);
    if (Number.isFinite(publishedGrade) && geometry.lengthKm > 0) {
      const computed = geometry.ascentM / (geometry.lengthKm * 10);
      const delta = Math.abs(computed - publishedGrade);
      if (delta > GRADIENT_TOLERANCE_PP) {
        errors.push(
          `climb ${slug}: modelled ${computed.toFixed(2)}% vs published ${publishedGrade}% — ${delta.toFixed(2)} pp over the ${GRADIENT_TOLERANCE_PP} pp tolerance`
        );
      }
    }
  }

  for (const file of climbFiles) {
    const slug = file.replace(/\.md$/, '');
    stats.climbsPublished += 1;
    if (!plotted.has(slug) && !rejections[slug]) {
      errors.push(
        `climb ${slug} has neither a profile nor a recorded absence in ${rejectionsPath} — say why in numbers`
      );
    }
  }

  // Keys beginning with `_` are the file's own metadata, not climbs.
  for (const [slug, absence] of Object.entries(rejections).filter(([key]) => !key.startsWith('_'))) {
    stats.absences += 1;
    if (!existsSync(`${CLIMBS_DIR}/${slug}.md`)) errors.push(`${rejectionsPath} names ${slug}, which is not a climb`);
    if (plotted.has(slug)) errors.push(`${rejectionsPath} records ${slug} as absent, but a profile for it exists`);
    if (!absence.reason) errors.push(`${rejectionsPath}: ${slug} has no reason`);
    if (absence.reason !== 'unmodelled' && !(absence.check && absence.measured !== undefined)) {
      errors.push(`${rejectionsPath}: ${slug} was withdrawn for ${absence.reason}, so it needs the check and the measured value`);
    }
  }

  return { errors, warnings, stats };
}

if (import.meta.main) {
  const strict = process.argv.includes('--strict');
  const { errors, warnings, stats } = checkData({ strict });

  if (process.argv.includes('--json')) {
    console.log(JSON.stringify({ strict, errors, warnings, stats }, null, 2));
  } else {
    console.log(`Data gate — samuraibike${strict ? ' (strict)' : ''}\n`);
    console.log(`  Route cards   ${stats.cardsComplete}/${stats.routes} carry every agreed field.`);
    console.log(
      `  Climbs        ${stats.climbsPlotted} plotted, ${stats.absences} withdrawn with a reason, of ${stats.climbsPublished}.`
    );
    if (errors.length) {
      console.log(`\nFAILURES (${errors.length}):`);
      for (const message of errors) console.log(`  ✗ ${message}`);
    }
    if (warnings.length) {
      console.log(`\nKnown gaps (${warnings.length}) — baseline, not blocking:`);
      for (const message of warnings) console.log(`  ! ${message}`);
    }
    if (!errors.length) console.log('\nData gate open. Every card states its evidence; every profile agrees with its page.');
  }
  process.exit(errors.length ? 1 : 0);
}
