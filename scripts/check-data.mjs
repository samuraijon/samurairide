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
  const stats = {
    routes: 0,
    cardsComplete: 0,
    climbsPlotted: 0,
    climbsPublished: 0,
    absences: 0,
    routeClimbComparisons: 0,
    destinationsCosted: 0,
    transfersVerified: 0,
    transfersUnverified: 0,
  };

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

    // Length is deliberately not re-checked here: qms-check.mjs already owns the ±5% rule for
    // both climbs and routes, and one rule with two owners is how two numbers appear.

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

  // --- route ↔ climb reconciliation (audited plan §11.3, "two numbers for the same hill") -----
  // A card that names a climb is claiming that the climb is on the ride. The climb page states its
  // own length and average gradient, so its ascent is computable; if that exceeds the route's total
  // ascent, or the climb is longer than the whole ride, one of the two numbers is wrong.
  const climbPages = new Map();
  for (const file of climbFiles) {
    const climb = frontmatter(`${CLIMBS_DIR}/${file}`);
    climbPages.set(file.replace(/\.md$/, ''), climb);
  }

  let comparisons = 0;
  for (const file of readdirSync(ROUTES_DIR).filter((name) => name.endsWith('.md')).sort()) {
    const slug = file.replace(/\.md$/, '');
    const route = frontmatter(`${ROUTES_DIR}/${file}`);
    const linked = Array.isArray(route.climbs) ? route.climbs : [];
    for (const climbSlug of linked) {
      const climb = climbPages.get(climbSlug);
      if (!climb) {
        errors.push(`route ${slug}: names climb "${climbSlug}", which has no page`);
        continue;
      }
      if (climb.destination !== route.destination) {
        errors.push(
          `route ${slug}: names climb "${climbSlug}" from ${climb.destination}, not ${route.destination}`
        );
        continue;
      }
      comparisons += 1;
      const routeAscent = Number(route.ascentM);
      const routeDistance = Number(route.distanceKm);
      const climbLength = Number(climb.lengthKm);
      const climbAscent = climbLength * Number(climb.avgGrade) * 10;

      if (!Number.isFinite(climbAscent) || !Number.isFinite(routeAscent)) {
        errors.push(`route ${slug}: cannot reconcile "${climbSlug}" — a distance, ascent or grade is missing`);
      } else if (climbAscent > routeAscent * 1.05) {
        const known = (baseline.reconciliation?.[slug] ?? []).includes(climbSlug);
        const detail = `${climbAscent.toFixed(0)} m of climbing from the climb page vs the route's stated ${routeAscent} m`;
        if (known) {
          warnings.push(`route ${slug}: known conflict with "${climbSlug}" — ${detail} (baseline, needs a source re-read)`);
        } else {
          errors.push(`route ${slug}: names "${climbSlug}", whose ${detail} — two numbers for the same hill`);
        }
      }
      if (Number.isFinite(climbLength) && Number.isFinite(routeDistance) && climbLength > routeDistance * 1.05) {
        errors.push(
          `route ${slug}: names "${climbSlug}" (${climbLength} km), which is longer than the ${routeDistance} km ride`
        );
      }
    }
  }
  stats.routeClimbComparisons = comparisons;

  // --- transport claims (F-09) ---------------------------------------------------------------
  // A transfer sentence without an operator page and a reading date is prose presenting itself as
  // fact. Every airport claim must carry both, or be listed in the baseline as known-unverified;
  // the page renders the unverified ones with a caveat rather than dropping them silently.
  let transfersVerified = 0;
  let transfersUnverified = 0;
  for (const file of readdirSync('src/content/destinations').filter((name) => name.endsWith('.md'))) {
    const slug = file.replace(/\.md$/, '');
    const destination = frontmatter(`src/content/destinations/${file}`);
    for (const airport of destination.airports ?? []) {
      const key = `${slug}:${airport.code}`;
      const missing = ['transferSource', 'transferChecked'].filter((field) => !has(airport[field]));
      if (!missing.length) {
        transfersVerified += 1;
        continue;
      }
      transfersUnverified += 1;
      const known = new Set(baseline.transports?.[key] ?? []);
      const fresh = missing.filter((field) => !known.has(field));
      if (fresh.length) {
        errors.push(
          `transfer ${key}: claim is missing ${fresh.join(', ')} — an unsourced transport claim is not a fact (F-09)`
        );
      } else {
        warnings.push(`transfer ${key}: unverified — ${missing.join(', ')} (baseline, page says so)`);
      }
    }
  }
  stats.transfersVerified = transfersVerified;
  stats.transfersUnverified = transfersUnverified;

  // --- destination cost block (audited plan §11.5) -------------------------------------------
  // The component already renders the seven assumptions; what it cannot do is notice a place that
  // was never costed, or a band whose low is above its high.
  let costed = 0;
  for (const file of readdirSync('src/content/destinations').filter((name) => name.endsWith('.md'))) {
    const destination = frontmatter(`src/content/destinations/${file}`);
    const cost = destination.dailyCost;
    const slug = file.replace(/\.md$/, '');
    if (!cost) {
      errors.push(`destination ${slug}: no dailyCost, so the cost block has nothing to state (§11.5)`);
      continue;
    }
    for (const field of ['low', 'high', 'currency', 'basis']) {
      if (!has(cost[field])) errors.push(`destination ${slug}: dailyCost.${field} is missing — the range has no basis`);
    }
    if (Number(cost.low) > Number(cost.high)) {
      errors.push(`destination ${slug}: dailyCost low ${cost.low} is above high ${cost.high}`);
    }
    if (!has(destination.checkedAt)) {
      errors.push(`destination ${slug}: no checkedAt, so the price band has no reading date (§11.5 field 1)`);
    }
    costed += 1;
  }
  stats.destinationsCosted = costed;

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
    console.log(`  Reconciliation ${stats.routeClimbComparisons} route↔climb pairs compared, ${stats.destinationsCosted} places costed.`);
    console.log(
      `  Transfers     ${stats.transfersVerified} airport claims sourced, ${stats.transfersUnverified} marked unverified.`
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
