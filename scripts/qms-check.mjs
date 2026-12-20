#!/usr/bin/env node
/**
 * qms-check.mjs - machine-enforced subset of the quality management system.
 *
 * Implements rules 1-4, 6, 8 and 9 of qms/manual.md section 7.
 * Rules 1-4 and 6 block release.
 *
 * Run: node scripts/qms-check.mjs
 */

import { execSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const ROOT = process.cwd();
const failures = [];
const notes = [];

const fail = (rule, message) => failures.push(`${rule}  ${message}`);
const note = (message) => notes.push(message);
const read = (p) => readFileSync(join(ROOT, p), 'utf8');
const exists = (p) => existsSync(join(ROOT, p));

function csvRows(path) {
  const text = read(path).trim();
  const lines = text.split(/\r?\n/).filter(Boolean);
  const header = splitCsv(lines[0]);
  return lines.slice(1).map((line) => {
    const cells = splitCsv(line);
    return Object.fromEntries(header.map((key, i) => [key, cells[i] ?? '']));
  });
}

function splitCsv(line) {
  const out = [];
  let cell = '';
  let quoted = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (quoted) {
      if (ch === '"' && line[i + 1] === '"') { cell += '"'; i++; }
      else if (ch === '"') quoted = false;
      else cell += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ',') { out.push(cell); cell = ''; }
    else cell += ch;
  }
  out.push(cell);
  return out;
}

const sha256 = (p) => createHash('sha256').update(readFileSync(join(ROOT, p))).digest('hex');

// ---------------------------------------------------------------------------
// Rule 1 + 4: chart registry, traceability chain, caption completeness
// ---------------------------------------------------------------------------
if (!exists('data/charts.csv')) {
  fail('R1', 'data/charts.csv missing');
} else {
  const charts = csvRows('data/charts.csv');
  const register = csvRows('data/register.csv');
  const srcIds = new Set(register.filter((r) => r.kind === 'source').map((r) => r.id));
  const dtIds = new Set(register.filter((r) => r.kind === 'derived').map((r) => r.id));

  if (charts.length === 0) fail('R1', 'no chart records');

  const list = (v) => (v || '').split(/[;,]/).map((s) => s.trim()).filter(Boolean);
  for (const chart of charts) {
    const id = chart.id || '(no id)';
    const dts = list(chart.dt_id);
    const srcs = list(chart.source_id);
    if (dts.length === 0) fail('R1', `${id}: no dt_id`);
    if (srcs.length === 0) fail('R1', `${id}: no source_id`);
    for (const dt of dts) if (!dtIds.has(dt)) fail('R1', `${id}: dt_id ${dt} not in register`);
    for (const src of srcs) if (!srcIds.has(src)) fail('R1', `${id}: source_id ${src} not in register`);
    const rel = (chart.page || '').replace(/^\//, '').replace(/\/$/, '');
    const candidates = [`src/pages/${rel}.astro`, `src/pages/${rel}/index.astro`];
    const pagePath = candidates.find((p) => exists(p));
    if (!pagePath) {
      fail('R1', `${id}: page ${chart.page} not found`);
    } else {
      const page = read(pagePath);
      if (!page.includes(`data-chart="${id}"`)) fail('R1', `${id}: page does not declare data-chart`);
      // A chart can rest on more than one chain (CH-015 plots DT-024 plus DT-001).
      // The page and the registry must name the same chains, in the same order, so
      // a two-source chart cannot ship with a one-source registry row.
      const declaredDt = list((page.match(/data-dt="([^"]*)"/) || [])[1]);
      const declaredSrc = list((page.match(/data-source-id="([^"]*)"/) || [])[1]);
      if (declaredDt.join(';') !== dts.join(';')) {
        fail('R1', `${id}: page data-dt ${declaredDt.join(';') || '(none)'} != registry ${dts.join(';')}`);
      }
      if (declaredSrc.join(';') !== srcs.join(';')) {
        fail('R1', `${id}: page data-source-id ${declaredSrc.join(';') || '(none)'} != registry ${srcs.join(';')}`);
      }
      for (const field of ['data-dt', 'data-source-id', 'data-licence', 'data-n']) {
        if (!page.includes(field)) fail('R4', `${id}: page missing ${field}`);
      }
    }
    for (const field of ['title', 'n', 'method', 'licence', 'source_id']) {
      if (!chart[field]) fail('R4', `${id}: registry missing ${field}`);
    }
  }
  note(`R1/R4 checked ${charts.length} chart records`);
}

// ---------------------------------------------------------------------------
// Rule 2: source register completeness and freshness
// ---------------------------------------------------------------------------
if (!exists('data/register.csv')) {
  fail('R2', 'data/register.csv missing');
} else {
  const register = csvRows('data/register.csv');
  const now = Date.now();
  const year = 365 * 24 * 60 * 60 * 1000;
  for (const row of register) {
    const id = row.id || '(no id)';
    if (row.kind === 'source' || row.kind === 'retrieval') {
      if (!row.url || !/^https?:\/\//.test(row.url)) fail('R2', `${id}: external supply needs an http(s) url`);
    } else if (row.kind === 'derived') {
      if (!row.url || !exists(row.url)) fail('R2', `${id}: derived artefact path missing`);
    }
    if (!row.licence) fail('R2', `${id}: licence missing`);
    if (!['A', 'B', 'C', 'D', 'E'].includes(row.class)) fail('R2', `${id}: class must be A-E`);
    // class is provenance; usage_basis is permission. Conflating them used to force
    // every source through an open licence, which excluded the academic literature.
    const BASES = ['open-licence', 'owner-authored', 'official-facts', 'academic-citation', 'permission-required', 'prohibited'];
    if (!BASES.includes(row.usage_basis)) {
      fail('R2', `${id}: usage_basis must be one of ${BASES.join(', ')}`);
    } else {
      if (row.usage_basis === 'prohibited' && row.kind === 'retrieval') {
        fail('R2', `${id}: prohibited basis cannot be held as a retrieval`);
      }
      if (['official-facts', 'academic-citation'].includes(row.usage_basis) && !/Cite:/i.test(row.notes || '')) {
        fail('R2', `${id}: ${row.usage_basis} needs a 'Cite:' string recording how it is attributed`);
      }
      // A source or retrieval must carry the citable locator in `url`; a derived
      // table's `url` is a local path by definition, so its DOI lives in `notes`.
      // §30 says "a stable URL or DOI", and both are accepted here.
      if (row.usage_basis === 'academic-citation') {
        const external = row.kind === 'source' || row.kind === 'retrieval';
        const hasDoi = /10\.\d{4,9}\/\S+/.test(row.notes || '');
        if (external && !/^https?:\/\//.test(row.url || '')) {
          fail('R2', `${id}: academic-citation needs a stable URL or DOI to cite`);
        }
        if (!external && !hasDoi) {
          fail('R2', `${id}: academic-citation derived row needs a DOI in its notes`);
        }
      }
    }
    const t = Date.parse(row.retrieved);
    if (Number.isNaN(t)) fail('R2', `${id}: retrieved date invalid`);
    else if (now - t > year) fail('R2', `${id}: verification older than 12 months`);
    if (row.kind === 'retrieval' && row.class !== 'A' && row.class !== 'B') {
      note(`${id}: class ${row.class} - confirm derived-only handling`);
    }
  }
  note(`R2 checked ${register.length} register rows`);
}

// ---------------------------------------------------------------------------
// Rule 3: derived-table manifest, hash and row count
// ---------------------------------------------------------------------------
const derivedDir = join(ROOT, 'data/derived');
if (existsSync(derivedDir)) {
  const metas = readdirSync(derivedDir).filter((f) => f.endsWith('.meta.json'));
  if (metas.length === 0) fail('R3', 'no derived-table manifests');
  for (const file of metas) {
    const meta = JSON.parse(readFileSync(join(derivedDir, file), 'utf8'));
    const id = meta.id || file;
    if (!exists(meta.path)) { fail('R3', `${id}: path ${meta.path} missing`); continue; }
    if (!exists(meta.recipe)) fail('R3', `${id}: recipe ${meta.recipe} missing`);
    const actual = sha256(meta.path);
    if (actual !== meta.output_sha256) fail('R3', `${id}: output hash mismatch`);
    const csv = read(meta.path).trim().split(/\r?\n/).length - 1;
    if (csv !== meta.rows) fail('R3', `${id}: row count ${csv} != manifest ${meta.rows}`);
    if (!Array.isArray(meta.inputs) || meta.inputs.length === 0) fail('R3', `${id}: no inputs`);
    note(`R3 ${id}: hash and ${meta.rows} rows verified`);
  }
} else {
  fail('R3', 'data/derived missing');
}

// ---------------------------------------------------------------------------
// Rule 6: no speed on a non-as-ran distance
// ---------------------------------------------------------------------------
const tour = JSON.parse(read('data/derived/tour-winners.json'));
for (const row of tour) {
  if (!row.distance_basis) fail('R6', `${row.year}: distance_basis missing`);
  const speed = row.distance_km / (row.time_s / 3600);
  if (Math.abs(Math.round(speed * 100) / 100 - row.speed_kmh) > 0.005) {
    fail('R6', `${row.year}: speed does not recompute`);
  }
}
note(`R6 checked ${tour.length} speed rows`);

// ---------------------------------------------------------------------------
// Rule 8: controlled documents carry a revision and an owner
// ---------------------------------------------------------------------------
const qmsDocs = existsSync(join(ROOT, 'qms'))
  ? readdirSync(join(ROOT, 'qms')).filter((f) => f.endsWith('.md'))
  : [];
for (const file of [...qmsDocs.map((f) => `qms/${f}`), 'PLAN-V4.md']) {
  if (!exists(file)) { fail('R8', `${file} missing`); continue; }
  const head = read(file).split(/\r?\n/).slice(0, 8).join('\n');
  if (!/rev\s+\d+/i.test(head)) fail('R8', `${file}: no revision in header`);
  if (!/owner:/i.test(head)) fail('R8', `${file}: no owner in header`);
}
note(`R8 checked ${qmsDocs.length + 1} controlled documents`);

// ---------------------------------------------------------------------------
// Rule 9: every open nonconformity has an owner and a due date
// ---------------------------------------------------------------------------
const ncPath = 'qms/records/nonconformities.csv';
if (!exists(ncPath)) {
  fail('R9', `${ncPath} missing`);
} else {
  for (const row of csvRows(ncPath)) {
    if (row.status !== 'closed') {
      if (!row.owner) fail('R9', `${row.id}: open NC has no owner`);
      if (!row.due) fail('R9', `${row.id}: open NC has no due date`);
    }
    if (!['minor', 'major'].includes(row.severity)) fail('R9', `${row.id}: severity must be minor|major`);
  }
  note(`R9 checked ${csvRows(ncPath).length} nonconformities`);
}

// ---------------------------------------------------------------------------
// Rule 10: the plan's status figures match the files
// ---------------------------------------------------------------------------
// §27 exists to stop the plan overstating what it holds. It was hand-typed and
// got three counts wrong, so the block is generated and compared here instead.
try {
  const out = execSync('python3 scripts/project_figures.py --check', { encoding: 'utf8' }).trim();
  note(`R10 ${out}`);
} catch (e) {
  fail('R10', (e.stdout || e.message || '').toString().trim().split('\n').pop() || 'plan figures do not match the files');
}

// ---------------------------------------------------------------------------
// Rule 11: charts with editorial data must label it on the page
// ---------------------------------------------------------------------------
for (const chart of (exists('data/charts.csv') ? csvRows('data/charts.csv') : [])) {
  if ((chart.editorial_data || '') !== 'yes') continue;
  const rel = (chart.page || '').replace(/^\//, '').replace(/\/$/, '');
  const pagePath = [`src/pages/${rel}.astro`, `src/pages/${rel}/index.astro`].find((p) => exists(p));
  if (pagePath && !/editorial/i.test(read(pagePath))) {
    fail('R11', `${chart.id}: registry says editorial data but the page never says so`);
  }
}
note('R11 checked editorial labelling');

// ---------------------------------------------------------------------------
// Rule 12: every registered chart has a card on /charts/
// ---------------------------------------------------------------------------
// CH-004 and CH-005 shipped while both the home page and the charts index still
// said "three charts". A build that exits 0 cannot see that; this can.
if (exists('src/pages/charts/index.astro') && exists('data/charts.csv')) {
  const index = read('src/pages/charts/index.astro');
  for (const chart of csvRows('data/charts.csv')) {
    if (!index.includes(chart.id)) {
      fail('R12', `${chart.id} has no card on /charts/ — the index understates what shipped`);
    }
  }
  note('R12 every registered chart is linked from /charts/');
}

// ---------------------------------------------------------------------------
// Rule 13: nothing on a chart is older than its refresh grade allows
// ---------------------------------------------------------------------------
// A source can change under a published number. Each register row carries an
// R1-R4 refresh grade and a due date (PR-008); this fails the release when a
// chart-linked row is overdue, so staleness is a build error, not a surprise.
try {
  const out = execSync('python3 scripts/refresh_due.py --check', { encoding: 'utf8' }).trim();
  note(`R13 ${out}`);
} catch (e) {
  fail('R13', (e.stdout || e.message || '').toString().trim().split('\n').pop() || 'refresh queue overdue (PR-008)');
}

// ---------------------------------------------------------------------------
// Rule 14: the race pages exist and every drawn line passed its own R2 test
// ---------------------------------------------------------------------------
// DT-017 earns the tolerance per route instead of inheriting it from the sample,
// and verify_race_pages.py checks the built HTML against it. This rule fails the
// release if either half is missing, so "the pages build" and "the lines are
// trustworthy" cannot drift apart.
try {
  const census = csvRows('data/derived/route-geometry-census.csv');
  const failing = census.filter((r) => r.tolerance_pass !== 'yes');
  if (failing.length) fail('R14', `DT-017: ${failing.length} route(s) fail the R2 test`);
  const meta = JSON.parse(read('data/derived/route-geometry-census.meta.json'));
  if (census.length !== meta.rows) fail('R14', `DT-017 row count ${census.length} != manifest ${meta.rows}`);

  const pages = read('verification/r2-pages.txt');
  if (!/RESULT: PASS/.test(pages)) fail('R14', 'verification/r2-pages.txt does not report PASS');
  const reported = Number((pages.match(/edition pages\s+(\d+)/) || [])[1]);
  const editions = csvRows('data/derived/corpus.csv').length;
  if (reported !== editions) fail('R14', `r2-pages reports ${reported} edition pages, corpus has ${editions}`);
  note(`R14 ${census.length} routes tolerance-checked; ${reported} edition pages verified against them`);
} catch (e) {
  fail('R14', String(e.message || e).split('\n')[0]);
}

// ---------------------------------------------------------------------------
// Rule 15: the catalogue's counts match its own rows
// ---------------------------------------------------------------------------
// §23 and GR-009 quoted "5 executed, 4 executable, 33 blocked" for two revisions
// after the rows said otherwise. A count in prose is a claim like any other, so it
// is read from the tables here instead of being trusted.
const cataloguePath = 'docs/analysis/catalogue-status.md';
if (exists(cataloguePath)) {
  const sections = {};
  let current = null;
  for (const line of read(cataloguePath).split(/\r?\n/)) {
    const head = line.match(/^## (Executed|Executable from data already held|Disposition[^\d(]*|Blocked)[^\d(]*\((\d+)\)/);
    if (head) { current = head[1]; sections[current] = { heading: Number(head[2]), rows: [] }; continue; }
    if (/^## /.test(line)) { current = null; continue; }
    if (!current || !/^\|/.test(line)) continue;
    const cells = line.split('|').map((s) => s.trim());
    const first = cells[1] || '';
    if (!first || /^Study$/i.test(first) || /^:?-{2,}$/.test(first)) continue;
    sections[current].rows.push({ first, line });
  }
  const blocked = sections['Blocked'];
  const executed = sections['Executed'];
  const executable = sections['Executable from data already held'];
  const dispositionKey = Object.keys(sections).find((k) => k.startsWith('Disposition'));
  const disposition = dispositionKey ? sections[dispositionKey] : null;
  if (!executed || !executable || (!blocked && !disposition)) {
    fail('R15', 'catalogue-status.md is missing a state section (executed, executable or disposition)');
  } else {
    // A closed catalogue has no "Blocked" section. If one reappears, the row is unresolved.
    if (blocked) fail('R15', `catalogue still has a Blocked section with ${blocked.rows.length} row(s)`);
    for (const [name, s] of Object.entries(sections)) {
      if (s.heading !== s.rows.length) {
        fail('R15', `catalogue "${name}" heading says ${s.heading}, the table has ${s.rows.length} rows`);
      }
    }
    const total =
      executed.rows.length + executable.rows.length + (blocked ? blocked.rows.length : 0) + (disposition ? disposition.rows.length : 0);
    if (total !== 42) fail('R15', `catalogue rows total ${total}, not 42`);
    // Every disposition must name a source with a URL and say what it would have measured.
    // A bare "blocked" note is the state this catalogue exists to remove.
    for (const row of executable.rows) {
      const cells = row.line.split('|').map((s) => s.trim());
      if (cells.length < 5 || !cells[2] || !cells[3]) fail('R15', `executable study "${row.first}" is not complete`);
    }
    for (const row of disposition ? disposition.rows : []) {
      if (!/https?:\/\//.test(row.line)) fail('R15', `disposition "${row.first}" names no source URL`);
      const cells = row.line.split('|').map((s) => s.trim());
      if (cells.length < 5 || !cells[2] || !cells[4]) fail('R15', `disposition "${row.first}" is not complete`);
      if (/\bblocked\b/i.test(cells[4])) fail('R15', `disposition "${row.first}" is still described as blocked`);
    }
    const chartIds = new Set(csvRows('data/charts.csv').map((c) => c.id));
    for (const row of executed.rows) {
      const id = (row.line.match(/CH-\d+/) || [])[0];
      if (!id) fail('R15', `executed study "${row.first}" names no chart`);
      else if (!chartIds.has(id)) fail('R15', `executed study "${row.first}" names ${id}, which is not registered`);
    }
    note(
      `R15 catalogue ${executed.rows.length} executed, ${executable.rows.length} executable, ${disposition ? disposition.rows.length : 0} dispositions`,
    );
  }
}

// ---------------------------------------------------------------------------
// Rule 16: both axes of every chart are labelled
// ---------------------------------------------------------------------------
// §11 says "Both axes labelled with units. No exceptions." Seven charts shipped
// with one axis title or none, which a passing build cannot see. A chart page
// must carry at least two axis titles: one per axis.
for (const chart of (exists('data/charts.csv') ? csvRows('data/charts.csv') : [])) {
  const rel = (chart.page || '').replace(/^\//, '').replace(/\/$/, '');
  const pagePath = [`src/pages/${rel}.astro`, `src/pages/${rel}/index.astro`].find((p) => exists(p));
  if (!pagePath) continue;
  const titles = (read(pagePath).match(/class="axis-title"/g) || []).length;
  if (titles < 2) fail('R16', `${chart.id}: ${titles} axis title(s); §11 requires both axes labelled`);
}
note('R16 both axes labelled on every chart');

// ---------------------------------------------------------------------------
// Rule 17: the chart register accounts for every published chart
// ---------------------------------------------------------------------------
// The study catalogue says which studies are done. It does not say what the
// state of each published chart is, or where its source, licence, n
// and method live. The register block does, and it is generated from
// data/charts.csv, so this rule compares the two and fails on any drift: a
// missing chart, a duplicate, a blank field, or a row still pending or blocked.
if (exists(cataloguePath)) {
  const REG_BEGIN = '<!-- CHART-REGISTER:BEGIN -->';
  const REG_END = '<!-- CHART-REGISTER:END -->';
  const text = read(cataloguePath);
  if (!text.includes(REG_BEGIN) || !text.includes(REG_END)) {
    fail('R17', 'catalogue-status.md has no chart register block');
  } else {
    const block = text.split(REG_BEGIN)[1].split(REG_END)[0];
    const head = block.match(/^## Chart register[^\n]*\((\d+)\)/m);
    const rows = block
      .split(/\r?\n/)
      .filter((l) => /^\|/.test(l))
      .map((l) => l.split(/(?<!\\)\|/).map((s) => s.trim()))
      .filter((c) => c[1] && !/^Chart$/i.test(c[1]) && !/^:?-{2,}$/.test(c[1]));
    const charts = csvRows('data/charts.csv');
    if (!head) fail('R17', 'chart register heading is missing its count');
    else if (Number(head[1]) !== rows.length) {
      fail('R17', `chart register heading says ${head[1]}, the table has ${rows.length} rows`);
    }
    if (rows.length !== charts.length) {
      fail('R17', `chart register has ${rows.length} rows, data/charts.csv has ${charts.length}`);
    }
    const known = new Set(charts.map((c) => c.id));
    const seen = new Set();
    const states = {};
    for (const cells of rows) {
      const [id, , state, src, lic, n, method] = cells.slice(1);
      if (!known.has(id)) fail('R17', `${id} is in the register but not in data/charts.csv`);
      if (seen.has(id)) fail('R17', `${id} appears twice in the register`);
      seen.add(id);
      states[state] = (states[state] || 0) + 1;
      if (!['executed', 'written', 'excluded'].includes(state)) {
        fail('R17', `${id}: state "${state}" is not executed, written or excluded`);
      }
      if (!src || !lic || !n || !method) fail('R17', `${id}: source, licence, n and method are all required`);
      // "Recorded" means specific enough to check: a real register id, a positive
      // sample size, and a method sentence rather than a label.
      const registerIds = new Set(csvRows('data/register.csv').map((r) => r.id));
      for (const s of src.split(';').map((v) => v.trim()).filter(Boolean)) {
        if (!registerIds.has(s)) fail('R17', `${id}: source ${s} is not in data/register.csv`);
      }
      if (!/^\d+$/.test(n) || Number(n) <= 0) fail('R17', `${id}: n "${n}" is not a positive count`);
      if (method.length < 40) fail('R17', `${id}: method is too short to say how the number was made`);
    }
    for (const c of charts) if (!seen.has(c.id)) fail('R17', `${c.id} is missing from the chart register`);
    const total = Object.values(states).reduce((a, b) => a + b, 0);
    if (total !== charts.length) fail('R17', `chart states total ${total}, not ${charts.length}`);
    note(
      `R17 chart register ${total} charts: ` +
        ['executed', 'written', 'excluded'].map((s) => `${states[s] || 0} ${s}`).join(', '),
    );
  }
}

// ---------------------------------------------------------------------------
// Rule 18: the reconciliation reconciles
// ---------------------------------------------------------------------------
// The catalogue counts two units: the studies and the published charts. Quoting one as the
// other produced a contradiction an auditor would hit first. The reconciliation
// block states the arithmetic; this rule recomputes every figure from the files
// and fails on any difference, including a chart counted twice or left over.
if (exists(cataloguePath)) {
  const REC_BEGIN = '<!-- RECONCILIATION:BEGIN -->';
  const REC_END = '<!-- RECONCILIATION:END -->';
  const text = read(cataloguePath);
  if (!text.includes(REC_BEGIN) || !text.includes(REC_END)) {
    fail('R18', 'catalogue-status.md has no reconciliation block');
  } else {
    const rec = text.split(REC_BEGIN)[1].split(REC_END)[0];
    const charts = csvRows('data/charts.csv');
    const chartIds = new Set(charts.map((c) => c.id));

    const executedBlock = text.split(/^## Executed \(\d+\)$/m)[1]?.split(/^## /m)[0] ?? '';
    const mapping = [];
    for (const line of executedBlock.split(/\r?\n/)) {
      if (!/^\|/.test(line) || !/CH-\d+/.test(line)) continue;
      const cells = line.split('|').map((s) => s.trim());
      const ids = (cells[2] || '').match(/CH-\d+/g) || [];
      if (cells[1] && ids.length) mapping.push({ study: cells[1], ids });
    }
    const studyCharts = new Set(mapping.flatMap((m) => m.ids));
    const outside = charts.map((c) => c.id).filter((id) => !studyCharts.has(id));

    const regBlock = text.split('<!-- CHART-REGISTER:BEGIN -->')[1]?.split('<!-- CHART-REGISTER:END -->')[0] ?? '';
    const states = {};
    for (const line of regBlock.split(/\r?\n/)) {
      if (!/^\| CH-/.test(line)) continue;
      const cells = line.split(/(?<!\\)\|/).map((s) => s.trim());
      states[cells[3]] = (states[cells[3]] || 0) + 1;
    }

    const dispBlock = text.split(/^## Disposition[^\n]*$/m)[1]?.split(/^## /m)[0] ?? '';
    const dispositionCount = dispBlock
      .split(/\r?\n/)
      .filter((l) => /^\|/.test(l))
      .map((l) => l.split('|').map((s) => s.trim()))
      .filter((c) => c[1] && !/^Study$/i.test(c[1]) && !/^:?-{2,}$/.test(c[1])).length;
    const execStudyBlock = text.split(/^## Executable from data already held[^\n]*$/m)[1]?.split(/^## /m)[0] ?? '';
    const executableCount = execStudyBlock
      .split(/\r?\n/)
      .filter((l) => /^\|/.test(l))
      .map((l) => l.split('|').map((s) => s.trim()))
      .filter((c) => c[1] && !/^Study$/i.test(c[1]) && !/^:?-{2,}$/.test(c[1])).length;

    const num = (label) => {
      const m = rec.match(new RegExp(`\\| ${label} \\| \\*\\*(\\d+)\\*\\* \\|`));
      return m ? Number(m[1]) : null;
    };
    const expect = {
      'Charts published': charts.length,
      'Charts that serve a charted study': studyCharts.size,
      'Charts outside the study catalogue': outside.length,
      'Studies charted': mapping.length,
      'Studies executable from data already held': executableCount,
      'Studies with a written disposition': dispositionCount,
      'Charts executed': states.executed || 0,
      'Charts written-only': states.written || 0,
      'Charts excluded': states.excluded || 0,
    };
    for (const [label, want] of Object.entries(expect)) {
      const got = num(label);
      if (got === null) fail('R18', `reconciliation row "${label}" is missing`);
      else if (got !== want) fail('R18', `reconciliation says ${label} = ${got}, the files say ${want}`);
    }

    const sumBegin = '<!-- CATALOGUE-SUMMARY:BEGIN -->';
    const sumEnd = '<!-- CATALOGUE-SUMMARY:END -->';
    if (!text.includes(sumBegin) || !text.includes(sumEnd)) {
      fail('R18', 'catalogue-status.md has no summary block');
    } else {
      const summary = text.split(sumBegin)[1].split(sumEnd)[0].replace(/^\s*>\s?/gm, '').trim();
      const studiesTotal = mapping.length + executableCount + dispositionCount;
      const expected =
        `**Current state:** **${mapping.length} executed**, **${executableCount} executable from data already held**, ` +
        `**${dispositionCount} written dispositions**. ${studiesTotal} studies = ${mapping.length} charted + ${executableCount} executable + ` +
        `${dispositionCount} with a written disposition. ${charts.length} charts = ${states.executed || 0} executed + ` +
        `${states.written || 0} written-only + ${states.excluded || 0} excluded; ${charts.length} = ${studyCharts.size} study charts + ${outside.length} outside the catalogue.`;
      if (summary !== expected) fail('R18', 'catalogue summary block does not match the files');
    }
    if (studyCharts.size + outside.length !== charts.length) {
      fail('R18', 'study charts and outside charts do not partition the chart count');
    }
    for (const id of studyCharts) if (!chartIds.has(id)) fail('R18', `study chart ${id} is not registered`);

    // The mapping table must repeat the Executed table exactly, study by study.
    const mapBlock = rec.split('### How the charted studies map to charts')[1] ?? '';
    const mapRows = mapBlock
      .split(/\r?\n/)
      .filter((l) => /^\|/.test(l))
      .map((l) => l.split('|').map((s) => s.trim()))
      .filter((c) => c[1] && !/^Study$/i.test(c[1]) && !/^:?-{2,}$/.test(c[1]));
    if (mapRows.length !== mapping.length) {
      fail('R18', `mapping table has ${mapRows.length} rows, the Executed table has ${mapping.length}`);
    }
    for (let i = 0; i < Math.min(mapRows.length, mapping.length); i++) {
      const ids = (mapRows[i][2] || '').match(/CH-\d+/g) || [];
      if (mapRows[i][1] !== mapping[i].study || ids.join(';') !== mapping[i].ids.join(';')) {
        fail('R18', `mapping row ${i + 1} does not match the Executed table`);
      }
    }

    // The outside list must name exactly the complement, with no duplicate.
    const listMatch = rec.match(/Their ids: ([^.]+)\./);
    if (!listMatch) fail('R18', 'reconciliation does not list the charts outside the catalogue');
    else {
      const listed = (listMatch[1].match(/CH-\d+/g) || []);
      if (new Set(listed).size !== listed.length) fail('R18', 'outside list repeats a chart');
      if (listed.length !== outside.length) fail('R18', `outside list has ${listed.length} ids, expected ${outside.length}`);
      for (const id of outside) if (!listed.includes(id)) fail('R18', `outside list is missing ${id}`);
    }
    note(
      `R18 reconciliation ${charts.length} charts = ${studyCharts.size} study charts + ${outside.length} outside; ` +
        `${mapping.length} studies charted, ${executableCount} executable, ${dispositionCount} dispositions; states ${states.executed || 0}/${states.written || 0}/${states.excluded || 0}`,
    );
  }
}

// ---------------------------------------------------------------------------
// Rule 19: every internal link resolves to a page or a public file
// ---------------------------------------------------------------------------
// MIN-1: two chart pages linked to slugs that never existed. A build that exits
// 0 cannot see a dead href, so the gate resolves each one against src/pages and
// public/ itself, including dynamic routes such as /races/[slug].
function walk(dir, ext) {
  const out = [];
  const full = join(ROOT, dir);
  if (!existsSync(full)) return out;
  for (const entry of readdirSync(full, { withFileTypes: true })) {
    const rel = `${dir}/${entry.name}`;
    if (entry.isDirectory()) out.push(...walk(rel, ext));
    else if (entry.name.endsWith(ext)) out.push(rel);
  }
  return out;
}

{
  const pageFiles = walk('src/pages', '.astro');
  const publicFiles = walk('public', '');
  const routes = new Set();
  const dynamic = [];
  for (const file of pageFiles) {
    let route = file.replace(/^src\/pages/, '').replace(/\.astro$/, '');
    if (route.endsWith('/index')) route = route.slice(0, -'/index'.length);
    if (route === '' || route === '/index') route = '/';
    if (route.includes('[')) {
      const pattern = route.replace(/\[[^\]]+\]/g, '[^/]+');
      dynamic.push(new RegExp(`^${pattern.replace(/\//g, '\\/')}$`));
    } else {
      routes.add(route);
      routes.add(route.replace(/\/$/, ''));
    }
  }
  const resolves = (path) => {
    if (routes.has(path) || routes.has(path.replace(/\/$/, ''))) return true;
    if (publicFiles.some((f) => f === `public${path}`)) return true;
    return dynamic.some((re) => re.test(path.replace(/\/$/, '')));
  };

  const scanFiles = [...walk('src/pages', '.astro'), ...walk('src/components', '.astro')];
  const checked = new Set();
  const broken = new Set();
  for (const file of scanFiles) {
    for (const match of read(file).matchAll(/(?:href|src)="([^"]*)"/g)) {
      let url = match[1].trim();
      if (!url.startsWith('/') || url.startsWith('//')) continue;
      if (/^(mailto:|tel:|https?:)/.test(url)) continue;
      if (url.startsWith('/api/')) continue;
      if (url.includes('{') || url.includes('}')) continue;
      url = url.split('#')[0].split('?')[0];
      if (!url || url === '#') continue;
      checked.add(url);
      if (!resolves(url)) broken.add(`${url} (${file})`);
    }
  }
  for (const b of [...broken].slice(0, 25)) fail('R19', `broken internal link ${b}`);
  if (broken.size > 25) fail('R19', `and ${broken.size - 25} more broken internal links`);
  note(`R19 ${checked.size} internal links resolved against src/pages and public/`);
}

// ---------------------------------------------------------------------------
// Rule 20: the chart register carries the editorial field too
// ---------------------------------------------------------------------------
// R4 and R17 already fail on a blank source, licence, n or method. The one field
// neither checked was editorial_data, which MIN-4 found blank on 14 charts.
if (exists('data/charts.csv')) {
  const blank = csvRows('data/charts.csv').filter((c) => !(c.editorial_data || '').trim());
  for (const c of blank.slice(0, 10)) fail('R20', `${c.id}: editorial_data is blank`);
  if (blank.length > 10) fail('R20', `and ${blank.length - 10} more charts with a blank editorial_data`);
  note(`R20 editorial_data present on ${csvRows('data/charts.csv').length - blank.length} charts`);
}

// ---------------------------------------------------------------------------
// Rule 21: British English in reader-facing prose (WARNING)
// ---------------------------------------------------------------------------
// MIN-3. This is a style issue, not a correctness one, so it prints warnings and
// never blocks a release. "Power meter" is the British cycling term and is allowed.
const warnings = [];
{
  const US = [
    'color', 'colors', 'center', 'centers', 'meter', 'meters', 'analyze', 'organize',
    'behavior', 'defense', 'favor', 'labor', 'neighbor', 'traveling', 'modeling',
  ];
  const ALLOW = [/power meters?/gi];
  const files = walk('src/pages', '.astro');
  const hits = [];
  for (const file of files) {
    let text = read(file);
    if (text.startsWith('---')) {
      const end = text.indexOf('---', 3);
      // Blank the frontmatter instead of cutting it, so reported line numbers
      // still match the file an editor will open.
      if (end !== -1) {
        const head = text.slice(0, end + 3);
        text = '\n'.repeat((head.match(/\n/g) || []).length) + text.slice(end + 3);
      }
    }
    text = text.replace(/<style[\s\S]*?<\/style>/g, '');
    text.split(/\r?\n/).forEach((line, i) => {
      if (/^\s*(import|const|let|var|function|export|return|interface|type)\b/.test(line)) return;
      if (line.includes('=>') || line.includes('${')) return;
      // CSS declarations and Leaflet style objects use `color:`, which is not prose.
      if (/\b(background-)?colou?r\s*:|\bstyle=|\.addTo\(|\bcolor:\s/.test(line)) return;
      let prose = line;
      for (const allow of ALLOW) prose = prose.replace(allow, 'ALLOWED');
      for (const word of US) {
        const re = new RegExp(`\\b${word}\\b`, 'i');
        if (re.test(prose)) hits.push(`${file}:${i + 1} "${word}"`);
      }
    });
  }
  for (const h of hits.slice(0, 15)) warnings.push(`R21 US spelling ${h}`);
  if (hits.length > 15) warnings.push(`R21 and ${hits.length - 15} more US spellings`);
  note(`R21 en-GB scan of ${files.length} pages: ${hits.length} finding(s)`);
}

// ---------------------------------------------------------------------------
// Rule 22: page size and word budgets (WARNING)
// ---------------------------------------------------------------------------
// MAJ-4: /charts/profile-taxonomy/ rendered 69,159 words. Both budgets are
// warnings here because §10.5 makes a style/size breach a quality issue, not a
// wrong or unsafe page.
if (existsSync(join(ROOT, 'dist'))) {
  const pages = walk('dist', '.html');
  let largest = { file: '', bytes: 0 };
  const heavy = [];
  for (const file of pages) {
    const body = read(file);
    const bytes = Buffer.byteLength(body);
    if (bytes > largest.bytes) largest = { file, bytes };
    if (file.startsWith('dist/charts/') && bytes > 300 * 1024) {
      // Strip SVG and scripts before counting: 8,000 scatter points are a page-weight
      // problem, not 69,000 words of prose.
      const words = body
        .replace(/<svg[\s\S]*?<\/svg>/g, ' ')
        .replace(/<script[\s\S]*?<\/script>/g, ' ')
        .replace(/<style[\s\S]*?<\/style>/g, ' ')
        .replace(/<[^>]+>/g, ' ')
        .split(/\s+/)
        .filter(Boolean).length;
      if (words > 2500) heavy.push(`${file} (${words} words)`);
    }
  }
  if (largest.bytes > 1.5 * 1024 * 1024) {
    warnings.push(`R22 ${largest.file} is ${(largest.bytes / 1024 / 1024).toFixed(2)} MB`);
  }
  for (const h of heavy.slice(0, 10)) warnings.push(`R22 over 2,500 words: ${h}`);
  note(`R22 ${pages.length} pages; largest ${largest.file} ${(largest.bytes / 1024).toFixed(0)} KB; ${heavy.length} chart page(s) over 2,500 words`);
} else {
  note('R22 dist/ absent: build first to check page budgets');
}

// ---------------------------------------------------------------------------
// Rule 23: ads may not be on while a trust page is missing
// ---------------------------------------------------------------------------
// MAJ-3: ads.txt and the AdSense tag were wired while the imprint, privacy and
// terms pages did not exist. Legal pages are required before monetisation.
{
  const TRUST = ['disclaimer', 'imprint', 'privacy', 'terms', 'corrections', 'accessibility', 'advertising'];
  const missing = TRUST.filter((p) => !exists(`src/pages/${p}.astro`));
  // Match the rule src/lib/ads.ts uses: a well-formed, non-zero publisher id.
  // The example id in that file's comment is documentation, not a live setting.
  const raw = (process.env.PUBLIC_ADSENSE_CLIENT ?? '').trim();
  const adsOn = /^ca-pub-\d{16}$/.test(raw) && !/^ca-pub-0+$/.test(raw);
  if (adsOn && missing.length) {
    fail('R23', `ads are enabled but trust pages are missing: ${missing.join(', ')}`);
  } else if (adsOn) {
    note('R23 ads enabled and all seven trust pages exist');
  } else {
    note(`R23 ads are off; the gate will fail once ads are on and a trust page is missing (${missing.length} missing)`);
  }
}

// ---------------------------------------------------------------------------
// Rule 24: every chart page is traced to analysis/<qid>/results.json
// ---------------------------------------------------------------------------
// MAJ-1: no number was traced to code. `scripts/emit_results.py` now writes the
// register record for every chart, and this rule fails when a record is missing
// or when a record and its page disagree. The numbers printed in prose are not
// yet in `figures`; that part of CA-101 stays open in qms/records/.
{
  const charts = csvRows('data/charts.csv');
  const dirs = existsSync(join(ROOT, 'analysis'))
    ? readdirSync(join(ROOT, 'analysis'), { withFileTypes: true }).filter((d) => d.isDirectory())
    : [];
  const byChart = new Map();
  for (const d of dirs) {
    const file = `analysis/${d.name}/results.json`;
    if (!exists(file)) continue;
    try {
      const rec = JSON.parse(read(file));
      byChart.set(rec.chart, { dir: d.name, rec });
    } catch {
      fail('R24', `${file} is not valid JSON`);
    }
  }
  const split = (v) => String(v ?? '').split(/[;,]/).map((s) => s.trim()).filter(Boolean).sort().join(';');
  for (const c of charts) {
    const hit = byChart.get(c.id);
    if (!hit) {
      fail('R24', `${c.id}: no analysis/<qid>/results.json`);
      continue;
    }
    const { dir, rec } = hit;
    const want = {
      title: c.title,
      page: c.page,
      datasets: split(c.dt_id),
      sources: split(c.source_id),
      licence: c.licence,
      n: String(c.n),
      method: c.method,
    };
    const got = {
      title: rec.title,
      page: rec.page,
      datasets: split(rec.datasets),
      sources: split(rec.sources),
      licence: rec.licence,
      n: String(rec.n),
      method: rec.method,
    };
    for (const k of Object.keys(want)) {
      if (got[k] !== want[k]) fail('R24', `${c.id}: results.json ${k} differs from data/charts.csv`);
    }
    if (dir !== c.page.replace(/^\/|\/$/g, '').split('/').pop()) {
      fail('R24', `${c.id}: results live in analysis/${dir}, not the page slug`);
    }
    const pageFile = `src/pages/charts/${dir}.astro`;
    if (!exists(pageFile)) {
      fail('R24', `${c.id}: ${pageFile} does not exist`);
      continue;
    }
    const src = read(pageFile);
    const attr = (name) => {
      const m =
        src.match(new RegExp(`${name}="([^"]*)"`)) ||
        src.match(new RegExp(`${name}=\\{'([^']*)'\\}`)) ||
        src.match(new RegExp(`${name}=\\{(\\d+)\\}`));
      return m ? m[1] : null;
    };
    if (attr('data-chart') !== c.id) fail('R24', `${c.id}: page does not declare data-chart="${c.id}"`);
    for (const [name, value] of [
      ['data-dt', c.dt_id],
      ['data-source-id', c.source_id],
      ['data-licence', c.licence],
    ]) {
      const declared = attr(name);
      // An expression is computed at build time; a literal must match exactly.
      if (declared !== null && declared.trim() !== value.trim()) {
        fail('R24', `${c.id}: page ${name} is "${declared}", data/charts.csv says "${value}"`);
      }
    }
    const declaredN = attr('data-n');
    if (declaredN !== null && declaredN.trim() !== c.n.trim()) {
      fail('R24', `${c.id}: page data-n is "${declaredN}", data/charts.csv says ${c.n}`);
    }

    // The table must still hash to the value the record carries.
    if (rec.table?.path) {
      const tablePath = rec.table.path;
      if (!exists(tablePath)) fail('R24', `${c.id}: table ${tablePath} is missing`);
      else {
        const actual = createHash('sha256').update(readFileSync(join(ROOT, tablePath))).digest('hex');
        if (rec.table.sha256 !== actual) {
          fail('R24', `${c.id}: ${tablePath} changed since results.json was written; run scripts/emit_results.py`);
        }
        if (rec.table.recorded_sha256 && rec.table.recorded_sha256 !== actual) {
          fail('R24', `${c.id}: ${tablePath} does not match the recipe's recorded hash`);
        }
      }
    }
    if (!rec.headline?.formatted) fail('R24', `${c.id}: results.json carries no computed headline`);
    if (rec.n < 100 && !rec.small_n_note) fail('R24', `${c.id}: n=${rec.n} < 100 and no small-sample note`);

    // The built page must show the computed figure, the table hash prefix and,
    // when the sample is small, the note. This is where a page that prints its
    // own number instead of the record's number is caught.
    const distPage = join('dist', c.page.replace(/^\/|\/$/g, ''), 'index.html');
    if (exists(distPage)) {
      const html = read(distPage)
        .replace(/&#39;|&#x27;/g, "'")
        .replace(/&quot;|&#34;/g, '"')
        .replace(/&amp;/g, '&')
        .replace(/&lt;/g, '<')
        .replace(/&gt;/g, '>');
      if (!html.includes('Computed from the data:')) fail('R24', `${c.id}: built page has no computed-figure line`);
      if (rec.headline?.formatted && !html.includes(rec.headline.formatted)) {
        fail('R24', `${c.id}: built page does not show its headline ${rec.headline.formatted}`);
      }
      if (rec.table?.sha256 && !html.includes(rec.table.sha256.slice(0, 12))) {
        fail('R24', `${c.id}: built page does not show its table hash`);
      }
      if (rec.n < 100 && rec.small_n_note && !html.includes(rec.small_n_note.slice(0, 40))) {
        fail('R24', `${c.id}: built page does not show its small-sample note`);
      }
    }
  }
  note(`R24 ${byChart.size} results.json record(s) for ${charts.length} charts, all matching the register`);
}

// ---------------------------------------------------------------------------
// Rule 25: no hand-typed figure where results.json computes one
// ---------------------------------------------------------------------------
// MAJ-1, page half. Every chart page prints its figures through
// analysis/<slug>/results.json. This rule reads the page source, takes the text
// a reader sees (not frontmatter, style, script, SVG, attributes or {...}), and
// fails when a figure is typed by hand:
//   * a value that results.json computes must be printed as an expression;
//   * any other thousands-separated or currency figure must appear in
//     data/charts-prose.csv with a reason.
// Years 1900-2030 are dates, not figures.
{
  const allow = new Set();
  if (exists('data/charts-prose.csv')) {
    for (const row of csvRows('data/charts-prose.csv')) {
      allow.add(`${row.chart}:${Number(row.value)}`);
    }
  }
  const FIG = /[€$£]?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?/y;
  const tokenise = (body) => {
    const out = [];
    let depth = 0;
    let inTag = false;
    let svg = 0;
    for (let i = 0; i < body.length; ) {
      if (body.startsWith('<svg', i)) svg++;
      if (body.startsWith('</svg', i)) svg = Math.max(0, svg - 1);
      if (body.startsWith('<style', i) || body.startsWith('<script', i)) {
        const j = body.indexOf('</', i);
        const k = j < 0 ? -1 : body.indexOf('>', j);
        i = k < 0 ? body.length : k + 1;
        continue;
      }
      const ch = body[i];
      if (ch === '<') inTag = true;
      else if (ch === '>') inTag = false;
      else if (ch === '{') depth++;
      else if (ch === '}') depth = Math.max(0, depth - 1);
      else if (
        depth === 0 &&
        !inTag &&
        svg === 0 &&
        (/\d/.test(ch) || '€$£'.includes(ch)) &&
        !/[A-Za-z]/.test(body[i - 1] ?? '')
      ) {
        FIG.lastIndex = i;
        const m = FIG.exec(body);
        if (m) {
          out.push(m[0]);
          i = FIG.lastIndex;
          continue;
        }
      }
      i++;
    }
    return out;
  };
  let checked = 0;
  for (const c of csvRows('data/charts.csv')) {
    const slug = c.page.replace(/^\/|\/$/g, '').split('/').pop();
    const file = `src/pages/charts/${slug}.astro`;
    if (!exists(file)) continue;
    const source = read(file);
    const parts = source.split('---');
    let body = parts.length >= 3 ? parts.slice(2).join('---') : source;
    // ISO dates are dates, not figures; mask them before tokenising.
    body = body.replace(/\d{4}-\d{2}-\d{2}/g, ' ');
    // The meta description is an attribute, so add its text to the scan.
    const descMatch = body.match(/description=(?:"([^"]*)"|\{`([^`]*)`\})/);
    const descText = (descMatch ? descMatch[1] ?? descMatch[2] : '').replace(/\$\{[^}]*\}/g, ' ');
    const record = JSON.parse(read(`analysis/${slug}/results.json`));
    const computed = new Map();
    for (const fig of Object.values(record.figures)) {
      const value = Number(fig.value);
      if (Number.isFinite(value)) computed.set(Math.round(value * 1e6) / 1e6, fig.formatted);
    }
    for (const token of [...tokenise(body), ...tokenise(descText)]) {
      const digits = token.replace(/^[€$£]/, '');
      const value = Number(digits.replace(/,/g, ''));
      if (!Number.isFinite(value)) continue;
      if (Number.isInteger(value) && value >= 1900 && value <= 2030) continue;
      const rounded = Math.round(value * 1e6) / 1e6;
      const headlineValue = Math.round(Number(record.headline.value) * 1e6) / 1e6;
      const figureToken = digits.includes(',') || '€$£'.includes(token[0]);
      // The headline must always be printed through F, whatever its size, so a
      // small-sample count cannot slip through. Other computed figures count as
      // duplicates only when the page writes them as a figure (thousands or
      // currency); a stray "0" or "9" in prose is not that. Every other figure
      // token needs a record or a written reason in data/charts-prose.csv.
      if (rounded === headlineValue) {
        checked++;
        fail('R25', `${c.id}: prints ${token} by hand; results.json computes it, so print it through F`);
        continue;
      }
      if (figureToken && computed.has(rounded)) {
        checked++;
        fail('R25', `${c.id}: prints ${token} by hand; results.json computes it, so print it through F`);
        continue;
      }
      if (!figureToken) continue;
      checked++;
      if (!allow.has(`${c.id}:${rounded}`)) {
        fail('R25', `${c.id}: prints ${token}, which is not in results.json or data/charts-prose.csv`);
      }
    }
  }
  note(`R25 ${checked} printed figure(s) checked against results.json; ${allow.size} allowed literal(s)`);
}

// ---------------------------------------------------------------------------
// Rule 26: the 390 px reflow (GR-020)
// ---------------------------------------------------------------------------
// The phone layout must show the key numbers, not a 900-unit drawing that scrolls
// sideways. The rule checks the component, the stylesheet and every built chart
// page, so removing the fallback or bringing back the min-width fails the gate.
{
  const frame = read('src/components/ChartFrame.astro');
  const css = read('src/styles/global.css');
  if (!frame.includes("data-mobile-list={values.length > 0 ? 'true' : 'false'}")) {
    fail('R26', 'ChartFrame does not declare the mobile key-number fallback');
  }
  if (!/\.chart-frame\[data-mobile-list="true"\] \.chart-body \{\s*display:\s*none;?\s*\}/.test(css)) {
    fail('R26', 'global.css has no mobile rule that hides the fixed-width chart body');
  }
  if (/\.chart-body svg \{\s*min-width:\s*900px;?\s*\}/.test(css)) {
    fail('R26', 'global.css still forces a 900 px chart minimum, which scrolls sideways');
  }
  if (exists('dist/charts')) {
    let pages = 0;
    for (const c of csvRows('data/charts.csv')) {
      const slug = c.page.replace(/^\/|\/$/g, '').split('/').pop();
      const page = `dist/charts/${slug}/index.html`;
      if (!exists(page)) continue;
      pages++;
      if (!read(page).includes('data-mobile-list="true"')) {
        fail('R26', `${c.id}: built chart page has no mobile key-number fallback`);
      }
    }
    note(`R26 ${pages} chart page(s) carry the mobile fallback; no fixed 900 px width`);
  } else {
    note('R26 component and stylesheet checked; no dist/ to inspect');
  }
}

// ---------------------------------------------------------------------------
// Rule 27: the kit crawl has its artefacts and a runnable entry point (GR-002/012)
// ---------------------------------------------------------------------------
{
  const images = exists('data/derived/kit-images.csv') ? csvRows('data/derived/kit-images.csv') : [];
  const palettes = exists('data/derived/kit-palettes.csv') ? csvRows('data/derived/kit-palettes.csv') : [];
  const logText = exists('data/derived/kit-crawl-log.csv') ? read('data/derived/kit-crawl-log.csv').trim() : '';
  const log = logText ? csvRows('data/derived/kit-crawl-log.csv') : [];
  if (images.length < 100) fail('R27', `kit-images.csv has ${images.length} images; the target is 100`);
  // Up to 8 colours per image. A monochrome image honestly has one row; it must
  // not be padded to eight, and no image may be missing from the palette table.
  const perImage = new Map();
  for (const row of palettes) perImage.set(row.local_path, (perImage.get(row.local_path) || 0) + 1);
  const noPalette = images.filter((r) => !perImage.has(r.local_path));
  if (noPalette.length) fail('R27', `${noPalette.length} image(s) have no palette row`);
  if (palettes.length > images.length * 8) fail('R27', `kit-palettes.csv has ${palettes.length} rows for ${images.length} images; the maximum is 8 each`);
  if (log.length === 0) fail('R27', 'kit-crawl-log.csv is missing or empty');
  const decisions = new Set(['kept', 'refused', 'skipped']);
  const bad = log.filter((r) => !decisions.has(r.decision) || !r.reason);
  if (bad.length) fail('R27', `${bad.length} crawl-log row(s) have no decision or reason`);
  const keptTitles = new Set(log.filter((r) => r.decision === 'kept').map((r) => r.commons_title));
  const unlogged = images.filter((r) => !keptTitles.has(r.commons_title));
  if (unlogged.length) fail('R27', `${unlogged.length} held image(s) have no kept row in the crawl log`);
  const branchesText = exists('src/lib/branches.ts') ? read('src/lib/branches.ts') : '';
  const paletteText = String(palettes.length).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  const fmt = (n) => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
  if (!branchesText.includes(`${images.length} archived images with ${paletteText} palette measurements`)) {
    fail('R27', `src/lib/branches.ts DT-005 note is stale (expected ${images.length} images and ${paletteText} palettes)`);
  }
  if (!branchesText.includes(`holds ${images.length} measured images against`)) {
    fail('R27', `src/lib/branches.ts gap note is stale (expected ${images.length} measured images)`);
  }
  const archiveText = exists('docs/data/kit-archive.md') ? read('docs/data/kit-archive.md') : '';
  const measuredState = `Measured state: **${images.length} images, ${paletteText} palette rows, ${log.length} crawl decisions**.`;
  if (!archiveText.includes(measuredState)) {
    fail('R27', 'docs/data/kit-archive.md measured state is stale');
  }
  const coloursText = exists('docs/data/kit-colours.md') ? read('docs/data/kit-colours.md') : '';
  if (!coloursText.includes(`holds ${images.length} images`)) {
    fail('R27', 'docs/data/kit-colours.md image count is stale');
  }
  const sourcesText = exists('docs/data/jersey-colour-sources.md') ? read('docs/data/jersey-colour-sources.md') : '';
  if (!sourcesText.includes(`**${images.length} measured images** and ${paletteText} palette rows`)) {
    fail('R27', 'docs/data/jersey-colour-sources.md count is stale');
  }
  const statusText = exists('STATUS.md') ? read('STATUS.md') : '';
  if (!statusText.includes(`\`kit-images.csv\` ${images.length} images`) ||
      !statusText.includes(`\`kit-palettes.csv\` ${paletteText} rows`) ||
      !statusText.includes(`\`kit-crawl-log.csv\` ${log.length} decisions`)) {
    fail('R27', 'STATUS.md GR-002 counts are stale');
  }
  const planText = exists('PLAN-V4.md') ? read('PLAN-V4.md') : '';
  if (!planText.includes(`**${images.length}** images and **${paletteText}** palette rows`)) {
    fail('R27', 'PLAN-V4.md GR-002 counts are stale');
  }
  const keptLog = log.filter((r) => r.decision === 'kept').length;
  const refusedLog = log.filter((r) => r.decision === 'refused').length;
  const skippedLog = log.filter((r) => r.decision === 'skipped').length;
  if (!planText.includes(`\`DT-098\` (${fmt(log.length)} rows: ${fmt(keptLog)} kept, ${fmt(refusedLog)} refused, ${fmt(skippedLog)} skipped, each with a reason)`)) {
    fail('R27', 'PLAN-V4.md GR-012 decision breakdown is stale');
  }
  const registerRows = exists('data/register.csv') ? csvRows('data/register.csv') : [];
  const regById = new Map(registerRows.map((r) => [r.id, r]));
  const src008 = regById.get('SRC-008');
  if (!src008) {
    fail('R27', 'data/register.csv has no SRC-008 row');
  } else {
    if (src008.coverage !== `${fmt(images.length)} measured images; ${paletteText} palette rows; 0 non-free`) {
      fail('R27', `SRC-008 coverage is stale (expected ${fmt(images.length)} measured images and ${paletteText} palette rows)`);
    }
    if (!/GFDL/.test(src008.licence) || !/Free Art Licence/.test(src008.licence)) {
      fail('R27', 'SRC-008 licence list is stale');
    }
    if (/103 SVGs|Flat-colour vector jersey templates/.test(src008.coverage + ' ' + src008.notes)) {
      fail('R27', 'SRC-008 still describes the old 103-SVG template sample');
    }
  }
  const dt005 = regById.get('DT-005');
  if (!dt005 || dt005.sha256 !== sha256('data/derived/kit-images.csv')) {
    fail('R27', 'DT-005 register hash is missing or stale');
  } else if (dt005.coverage !== `${fmt(images.length)} images and ${paletteText} palette rows (up to 8 per image)`) {
    fail('R27', `DT-005 coverage is stale (expected ${fmt(images.length)} images and ${paletteText} palette rows)`);
  }
  const dt098 = regById.get('DT-098');
  if (!dt098 || dt098.sha256 !== sha256('data/derived/kit-crawl-log.csv')) {
    fail('R27', 'DT-098 register hash is missing or stale');
  } else if (!dt098.coverage.startsWith(`${fmt(log.length)} candidate decisions`)) {
    fail('R27', 'DT-098 coverage is stale');
  }
  if (!exists('data/derived/kit-crawl-log.meta.json')) {
    fail('R27', 'kit-crawl-log.meta.json is missing');
  } else {
    let meta;
    try { meta = JSON.parse(read('data/derived/kit-crawl-log.meta.json')); } catch { meta = null; }
    if (!meta) {
      fail('R27', 'kit-crawl-log.meta.json is not valid JSON');
    } else {
      if (meta.rows !== log.length || meta.output_sha256 !== sha256('data/derived/kit-crawl-log.csv')) {
        fail('R27', 'kit-crawl-log.meta.json rows or output hash is stale');
      }
      const inputs = Array.isArray(meta.inputs) ? meta.inputs.map((i) => i.path || '') : [];
      const categories = ['Cycling_jerseys', 'Cycling_team_jerseys', 'Cycling_clothing'];
      const searches = ['cycling jersey', 'jersey cycling', 'cycling jersey team', 'cycling kit', 'bike jersey', 'cycling shirt', 'maillot cycling team', 'vintage cycling jersey'];
      if (inputs.length !== 11 ||
          !categories.every((c) => inputs.includes(`https://commons.wikimedia.org/wiki/Category:${c}`)) ||
          !searches.every((s) => inputs.includes(`https://commons.wikimedia.org/w/index.php?search=${s.replace(/ /g, '+')}&ns6=1`))) {
        fail('R27', 'kit-crawl-log.meta.json does not list the three categories and eight searches');
      }
      if (!Array.isArray(meta.rules) || !meta.rules.some((r) => /continuation/.test(r))) {
        fail('R27', 'kit-crawl-log.meta.json rules do not describe continuation collection');
      }
    }
  }
  const queueRows = exists('data/derived/refresh-queue.csv') ? csvRows('data/derived/refresh-queue.csv') : [];
  const queue005 = queueRows.find((r) => r.id === 'DT-005');
  if (!queue005 || !dt005 || queue005.last_verified !== dt005.last_verified || queue005.state !== 'current') {
    fail('R27', 'refresh-queue.csv DT-005 row is missing or stale');
  }
  if (!exists('.github/workflows/kit-crawl.yml')) fail('R27', 'no scheduled kit-crawl workflow');
  note(`R27 ${images.length} images, ${palettes.length} palette rows, ${log.length} crawl decisions, branch and doc counts, workflow present`);
}

// ---------------------------------------------------------------------------
// Rule 28: the IMS and de-identification set is present and consistent
// ---------------------------------------------------------------------------
// AUD-012: the privacy rule lived in prose with no controlled document, owner
// or gate. This rule makes the IMS set part of the release, not a side note.
{
  const required = [
    'qms/ims/README.md',
    'qms/ims/deidentification-policy.md',
    'qms/ims/statement-of-applicability.md',
    'qms/ims/audit-checklist.md',
    'qms/ims/data-inventory.csv',
    'qms/ims/risk-assessment.csv',
    'qms/records/audits/AUD-012-ims.md',
    'qms/records/limitations.csv',
  ];
  const missing = required.filter((p) => !exists(p));
  for (const p of missing) fail('R28', `${p} is missing`);

  if (!missing.length) {
    const standards = ['ISO 9001', 'ISO/IEC 20889', 'ISO/IEC 29100', 'ISO/IEC 27001'];
    const basisDocs = [
      'PLAN-V4.md',
      'docs/brief-rewrite-v23-extract.md',
      'qms/README.md',
      'qms/manual.md',
      'qms/policy.md',
      'qms/ims/README.md',
      'qms/ims/deidentification-policy.md',
      'qms/records/audits/AUD-012-ims.md',
    ];
    for (const file of basisDocs) {
      const text = read(file);
      for (const std of standards) {
        if (!text.includes(std)) fail('R28', `${file} does not name ${std}`);
      }
      if (!/aligned,\s*not\s*certified/i.test(text)) fail('R28', `${file} does not say aligned, not certified`);
    }

    const index = read('qms/README.md');
    if (!index.includes('QMS-PR-001…008')) fail('R28', 'QMS index does not name eight procedures');
    if (!index.includes('Eight operational procedures')) fail('R28', 'QMS index does not say eight operational procedures');
    const manual = read('qms/manual.md');
    if (!manual.includes('QO-1…QO-15')) fail('R28', 'manual clause map does not name QO-1…QO-15');
    const procedures = read('qms/procedures.md');
    if (!procedures.includes('QMS-PR-001…008')) fail('R28', 'procedures header does not name QMS-PR-001…008');

    const soa = read('qms/ims/statement-of-applicability.md');
    if (!/A\.5\.34/.test(soa)) fail('R28', 'statement of applicability has no A.5.34 privacy control');
    if (!/Excluded controls/i.test(soa)) fail('R28', 'statement of applicability has no exclusions');

    const inventory = csvRows('qms/ims/data-inventory.csv');
    if (inventory.length < 8) fail('R28', `data inventory has ${inventory.length} rows; at least 8 are expected`);
    for (const row of inventory) {
      if (!row.id || !row.dataset || !row.technique || !row.basis || !row.status) {
        fail('R28', `${row.id || '(no id)'}: inventory row is incomplete`);
      }
    }

    const risks = csvRows('qms/ims/risk-assessment.csv');
    if (risks.length < 8) fail('R28', `privacy risk assessment has ${risks.length} rows; at least 8 are expected`);
    for (const row of risks) {
      if (!row.id || !row.risk || !row.control || !row.owner) fail('R28', `${row.id || '(no id)'}: risk row is incomplete`);
      if (row.impact === 'high' && !row.control) fail('R28', `${row.id}: high risk has no control`);
    }

    const audit = read('qms/records/audits/AUD-012-ims.md');
    if (!/0 open checklist gaps/i.test(audit)) fail('R28', 'AUD-012 does not state 0 open checklist gaps');
    if (!/Limitations/i.test(audit)) fail('R28', 'AUD-012 has no limitations section');
    if (!audit.includes('qms/records/limitations.csv')) fail('R28', 'AUD-012 does not point to the limitations register');

    const limits = csvRows('qms/records/limitations.csv');
    if (limits.length < 15) fail('R28', `limitations register has ${limits.length} rows; at least 15 are expected`);
    for (const row of limits) {
      if (!row.id || !row.limitation || !row.owner || !row.trigger) {
        fail('R28', `${row.id || '(no id)'}: limitation row needs an owner and a trigger`);
      }
      if (row.status !== 'stated') fail('R28', `${row.id || '(no id)'}: limitation status must be stated`);
    }
    const limitText = limits.map((r) => r.limitation).join(' ').toLowerCase();
    for (const needle of [
      'certification', 'internal audit', 'hmac', 'host request logs', 'anonymity', 'imprint',
      'deploy host', 'adsense', 'phase 7', 'mirror', 'aud-011', 'management review',
    ]) {
      if (!limitText.includes(needle)) fail('R28', `limitations register does not name ${needle}`);
    }
    const recordsIndex = read('qms/records/README.md');
    if (!recordsIndex.includes('limitations.csv')) fail('R28', 'records index does not list the limitations register');

    const sitePages = ['src/pages/privacy.astro', 'src/pages/method.astro', 'src/pages/about.astro'];
    for (const file of sitePages) {
      const text = read(file);
      for (const std of standards) {
        if (!text.includes(std)) fail('R28', `${file} does not name ${std}`);
      }
      if (!text.includes('HMAC-SHA256')) fail('R28', `${file} does not state the HMAC-SHA256 technique`);
      if (!/aligned,\s*not\s*certified/i.test(text)) fail('R28', `${file} does not say aligned, not certified`);
      if (!/does not guarantee anonymity|lowers risk/i.test(text)) fail('R28', `${file} does not state the residual risk`);
    }

    if (exists('dist')) {
      const built = ['dist/privacy/index.html', 'dist/method/index.html', 'dist/about/index.html'];
      for (const file of built) {
        if (!exists(file)) { fail('R28', `${file} is missing after the build`); continue; }
        const html = read(file);
        for (const std of standards) {
          if (!html.includes(std)) fail('R28', `${file} does not name ${std}`);
        }
        if (!html.includes('HMAC-SHA256')) fail('R28', `${file} does not state the HMAC-SHA256 technique`);
        if (!html.includes('Aligned, not certified')) fail('R28', `${file} does not say Aligned, not certified`);
        if (!/does not guarantee anonymity|lowers risk/i.test(html)) fail('R28', `${file} does not state the residual risk`);
      }
      note(`R28 built ${built.length} pages checked for standards, technique, residual risk and the certification limit`);
    } else {
      note('R28 dist/ absent: built-page checks will run after the build');
    }

    const ignore = read('.gitignore');
    if (!/^data\/raw\/$/m.test(ignore)) fail('R28', '.gitignore does not exclude data/raw/');

    note(`R28 IMS ${required.length} documents, ${inventory.length} inventory rows, ${risks.length} privacy risks, ${limits.length} stated limitations, ${basisDocs.length} basis documents, audit present`);
  }
}

// ---------------------------------------------------------------------------
// Rule 29: the thumbnail manifest owns the slug -> statistic mapping
// ---------------------------------------------------------------------------
// The /charts/ card preview must show a statistic that describes its chart, or
// an explicit no-preview state. The mapping lives in analysis/chart-thumbs.csv;
// inline columns on ChartThumb and generic table measures fail here.
{
  const manifestPath = 'analysis/chart-thumbs.csv';
  if (!exists(manifestPath)) {
    fail('R29', `${manifestPath} is missing`);
  } else {
    const charts = csvRows('data/charts.csv');
    const rows = csvRows(manifestPath);
    const header = read(manifestPath).split(/\r?\n/)[0];
    if (header !== 'chart,slug,mode,column,label,reason') {
      fail('R29', `${manifestPath} header is "${header}", expected chart,slug,mode,column,label,reason`);
    }
    const indexSrc = exists('src/pages/charts/index.astro') ? read('src/pages/charts/index.astro') : '';
    if (/<ChartThumb\b[^>]*\bcolumn=/i.test(indexSrc)) {
      fail('R29', 'src/pages/charts/index.astro passes an inline column to ChartThumb; the manifest is the single owner');
    }
    const thumbUses = (indexSrc.match(/<ChartThumb\b/g) || []).length;
    if (thumbUses !== charts.length) {
      fail('R29', `/charts/ has ${thumbUses} ChartThumb card(s) for ${charts.length} charts`);
    }
    const generic = new Set([
      'id', 'year', 'decade', 'season', 'bucket', 'rank', 'route', 'junction_code', 'distance_km',
      'price_rows', 'team_contracts', 'start_year', 'active_from', 'active_to', 'first_year', 'last_year',
    ]);
    const structural = /(^|_)(id|year|code)$/;
    const seen = new Set();
    for (const row of rows) {
      const cid = row.chart || '(no chart)';
      const chart = charts.find((c) => c.id === cid);
      if (!chart) {
        fail('R29', `${cid}: manifest row is not a chart in data/charts.csv`);
        continue;
      }
      if (seen.has(cid)) fail('R29', `${cid}: repeated in ${manifestPath}`);
      seen.add(cid);
      const slug = chart.page.replace(/^\/|\/$/g, '').split('/').pop();
      if (row.slug !== slug) fail('R29', `${cid}: manifest slug "${row.slug}" is not "${slug}"`);
      if (!indexSrc.includes(`<ChartThumb slug="${slug}" />`)) {
        fail('R29', `${cid}: /charts/ has no <ChartThumb slug="${slug}" /> card`);
      }
      const resPath = `analysis/${slug}/results.json`;
      if (!exists(resPath)) {
        fail('R29', `${cid}: ${resPath} is missing`);
        continue;
      }
      let rec;
      try {
        rec = JSON.parse(read(resPath));
      } catch {
        fail('R29', `${cid}: ${resPath} is not valid JSON`);
        continue;
      }
      if (rec.chart !== cid) fail('R29', `${cid}: ${resPath} says chart ${rec.chart}`);
      if (row.mode === 'none') {
        if (row.column) fail('R29', `${cid}: no-preview row must not name a column`);
        if (row.label) fail('R29', `${cid}: no-preview row must not name a label`);
        if (!row.reason || row.reason.trim().length < 12) {
          fail('R29', `${cid}: no-preview row needs a reason`);
        }
      } else if (row.mode === 'stat') {
        if (!row.column) {
          fail('R29', `${cid}: statistic row needs a column`);
        } else {
          if (generic.has(row.column) || structural.test(row.column)) {
            fail('R29', `${cid}: column "${row.column}" is a structural table measure, not a chart statistic`);
          }
          const s = rec.statistics?.[row.column];
          const ok =
            s &&
            [s.min, s.max, s.median].every((v) => typeof v === 'number' && Number.isFinite(v)) &&
            s.max !== s.min;
          if (!ok) {
            fail('R29', `${cid}: column "${row.column}" has no usable numeric range in ${resPath}`);
          }
        }
        if (!row.label || row.label.trim().length < 3) {
          fail('R29', `${cid}: statistic row needs a reader label`);
        }
        if (row.reason) fail('R29', `${cid}: statistic row must not carry a no-preview reason`);
      } else {
        fail('R29', `${cid}: mode "${row.mode}" must be stat or none`);
      }
    }
    for (const c of charts) {
      if (!seen.has(c.id)) fail('R29', `${c.id}: missing from ${manifestPath}`);
    }

    if (exists('dist/charts/index.html')) {
      const html = read('dist/charts/index.html');
      if (html.includes('No numeric range')) {
        fail('R29', 'built /charts/ still shows a fallback "No numeric range" label');
      }
      const built = new Map();
      for (const m of html.matchAll(/<svg[^>]*\bclass="[^"]*\bthumb\b[^"]*"[^>]*>[\s\S]*?<\/svg>/g)) {
        const block = m[0];
        const thumb = block.match(/data-thumb="([^"]+)"/);
        if (thumb) built.set(thumb[1], block);
      }
      for (const row of rows) {
        const tag = built.get(row.chart);
        if (!tag) {
          fail('R29', `${row.chart}: built /charts/ has no thumbnail`);
          continue;
        }
        if (!tag.includes(`data-thumb-mode="${row.mode}"`)) {
          fail('R29', `${row.chart}: built thumbnail mode does not match the manifest`);
        }
        if (row.mode === 'stat') {
          if (!tag.includes(`data-thumb-column="${row.column}"`)) {
            fail('R29', `${row.chart}: built thumbnail column does not match "${row.column}"`);
          }
          if (!tag.includes(`aria-label="Range of ${row.label} in this chart`)) {
            fail('R29', `${row.chart}: built thumbnail aria-label does not match "${row.label}"`);
          }
          if (!tag.includes(`${row.label} · range, median marked`)) {
            fail('R29', `${row.chart}: built thumbnail text does not match "${row.label}"`);
          }
        } else {
          if (!tag.includes(`aria-label="No numeric preview for chart ${row.chart}"`)) {
            fail('R29', `${row.chart}: built thumbnail is not the explicit no-preview state`);
          }
          if (/Range of /.test(tag)) {
            fail('R29', `${row.chart}: built no-preview thumbnail still shows a range`);
          }
        }
      }
      if (built.size !== rows.length) {
        fail('R29', `built /charts/ has ${built.size} thumbnail(s) for ${rows.length} manifest rows`);
      }
      note(`R29 thumbnail manifest ${rows.length} cards: ${rows.filter((r) => r.mode === 'stat').length} statistics, ${rows.filter((r) => r.mode === 'none').length} explicit no-preview states`);
    } else {
      note(`R29 thumbnail manifest ${rows.length} cards validated; built-page check will run after the build`);
    }
  }
}

// ---------------------------------------------------------------------------
// Rule 30: closure records derive from PLAN section 31 and must agree with it
// ---------------------------------------------------------------------------
// PLAN section 31 is the single closure owner. R30 reads the expected release
// gate, limits, totals, workspace/raw facts, placement range and R4/R5 states
// from §31, then checks the other closure records against those expectations.
{
  const norm = (s) => s.split(/\r?\n/).map((line) => line.replace(/^\s*>\s?/, '')).join(' ').replace(/\s+/g, ' ').trim();
  const plainMd = (s) => s.replace(/`/g, '').replace(/\*/g, '').replace(/[<>]/g, '').replace(/\s+/g, ' ').trim();
  let expectedGate = '';
  const hasCanonical = (text) => expectedGate.length > 0 && norm(text).includes(expectedGate);
  const required = [
    'PLAN-V4.md',
    'STATUS.md',
    'qms/records/README.md',
    'qms/records/limitations.csv',
    'qms/records/releases.csv',
    'qms/records/management-reviews.csv',
    'qms/records/MR-001.md',
    'qms/records/change-requests.csv',
    'data/register.csv',
    'data/charts.csv',
    'docs/restoration/STATUS.md',
    'docs/restoration/loss-register.md',
    'docs/restoration/R3-pages.md',
    'docs/data/pre-2010-placements.md',
    'docs/data/uci-results.md',
    'docs/data/candidates.md',
    'docs/data/phase1-ingest.md',
    'docs/WORKLOG.md',
    'docs/mirror.md',
    'data/derived/raw-mirror-manifest.json',
    'scripts/build_raw_mirror.py',
    'scripts/mirror_raw.py',
    'mirror.env.example',
    'src/pages/about-the-data.astro',
    'src/lib/branches.ts',
    'src/pages/charts/index.astro',
    'src/pages/imprint.astro',
  ];
  for (const p of required) if (!exists(p)) fail('R30', `${p} is missing`);

  if (!required.some((p) => !exists(p))) {
    const plan = read('PLAN-V4.md');
    const status = read('STATUS.md');
    const board = read('docs/restoration/STATUS.md');
    const readme = read('qms/records/README.md');
    const pre2010 = read('docs/data/pre-2010-placements.md');
    const uci = read('docs/data/uci-results.md');
    const loss = read('docs/restoration/loss-register.md');
    const register = read('data/register.csv');
    const limitationsText = read('qms/records/limitations.csv');
    const reviewsText = read('qms/records/management-reviews.csv');
    const mrMinute = read('qms/records/MR-001.md');
    const aboutData = read('src/pages/about-the-data.astro');
    const branchesText = read('src/lib/branches.ts');
    const chartsIndex = read('src/pages/charts/index.astro');
    const reviews = csvRows('qms/records/management-reviews.csv');
    const worklog = read('docs/WORKLOG.md');
    const candidates = read('docs/data/candidates.md');
    const phase1 = read('docs/data/phase1-ingest.md');
    const planOpenEnd = plan.indexOf('\n## 1.');
    const planOpen = planOpenEnd > 0 ? plan.slice(0, planOpenEnd) : plan;
    const sec31Start = plan.indexOf('## 31.');
    const sec31 = sec31Start >= 0 ? plan.slice(sec31Start) : '';
    if (!sec31) fail('R30', 'PLAN §31 is missing');
    const planLines = sec31.split(/\r?\n/);
    const gateLine = planLines.find((line) => /^\*\*Release gate status:\*\*/.test(line.trim())) || '';
    expectedGate = norm(gateLine.replace(/^\*\*Release gate status:\*\*\s*/, ''));
    if (!expectedGate) fail('R30', 'PLAN §31 does not state the release gate status');
    const chartTotalMatch = sec31.match(/\bCharts:\s*(\d+)\b/);
    const measureTotalMatch = sec31.match(/\b(\d+)-measure table\b/);
    const expectedCharts = chartTotalMatch ? Number(chartTotalMatch[1]) : null;
    const expectedMeasures = measureTotalMatch ? Number(measureTotalMatch[1]) : null;
    if (expectedCharts === null) fail('R30', 'PLAN §31 does not state the chart total');
    if (expectedMeasures === null) fail('R30', 'PLAN §31 does not state the measure total');

    // Release-gate statement: one canonical sentence in every place it is described.
    if (!hasCanonical(planOpen)) fail('R30', 'PLAN opening does not carry the canonical release-gate sentence');
    if (!hasCanonical(sec31)) fail('R30', 'PLAN §31 does not carry the canonical release-gate sentence');
    if (!hasCanonical(status)) fail('R30', 'STATUS top does not carry the canonical release-gate sentence');
    if (!hasCanonical(readme)) fail('R30', 'qms/records/README.md does not carry the canonical release-gate sentence');
    if (!hasCanonical(board)) fail('R30', 'docs/restoration/STATUS.md does not carry the canonical release-gate sentence');
    if (!/PLAN §31 is the single closure record/.test(status)) fail('R30', 'STATUS does not point to PLAN §31 as the single closure record');
    if (!/PLAN §31/.test(board)) fail('R30', 'restoration board does not point to PLAN §31');
    if (/^## Owner actions/m.test(status)) fail('R30', 'STATUS keeps a duplicate owner-actions table');

    // No invented scope decision for R4, and no LIM-011-only release claim.
    if (/record R4 out of scope|R4.{0,80}out of scope|R4.{0,80}outside release 1|R4.{0,80}none for release 1/i.test(`${status}\n${board}\n${sec31}`)) {
      fail('R30', 'R4 is described with a release-scope decision that no owner recorded');
    }
    const closureText = `${planOpen}\n${sec31}\n${status}\n${board}\n${readme}`;
    const closureAndLimits = `${closureText}\n${limitationsText}`;
    const closureChecksText = `${sec31}\n${status}\n${board}\n${readme}\n${limitationsText}`;
    if (/outside release 1/i.test(closureText)) fail('R30', 'closure text uses "outside release 1"');
    if (/none for release 1/i.test(closureText)) fail('R30', 'closure text uses "none for release 1"');
    const lim011OnlyRe = /\bLIM-011\b[^.\n]{0,100}\b(?:only|sole|alone)\b|\b(?:only|sole|alone)\b[^.\n]{0,100}\bLIM-011\b|\bonly\s+withheld\s+sign-off\b/i;
    if (lim011OnlyRe.test(closureAndLimits)) {
      fail('R30', 'closure or limitation text treats LIM-011 as the only withheld sign-off');
    }
    if (/\b(?:only|sole)\s+PG-\d{3}\b|\breleases\.csv\b[^.\n]{0,80}\b(?:only|sole)\b|\breleases\.csv\b[^.\n]{0,80}\b(?:does not|doesn't|never)\b[^.\n]{0,40}\bPG-\d{3}\b/i.test(closureAndLimits)) {
      fail('R30', 'closure or limitation text contradicts the PG release rows');
    }

    // Limitation register and PLAN section 31 table must name the same rows.
    const limits = csvRows('qms/records/limitations.csv');
    const limitIds = limits.map((r) => r.id).filter(Boolean).sort();
    const sec31LimitIds = [...sec31.matchAll(/^\| (LIM-\d{3}) \|/gm)].map((m) => m[1]).sort();
    const expectedLimitCount = sec31LimitIds.length;
    if (!expectedLimitCount) fail('R30', 'PLAN §31 has no LIM table rows');
    if (!sec31.includes(`${expectedLimitCount} limitation rows present`)) {
      fail('R30', `PLAN §31 verified line does not state ${expectedLimitCount} limitation rows`);
    }
    if (limits.length !== expectedLimitCount) {
      fail('R30', `limitations.csv has ${limits.length} rows; PLAN §31 lists ${expectedLimitCount}`);
    }
    const badLimits = limits.filter((r) => r.status !== 'stated' || !r.owner || !r.trigger || !r.limitation || !r.review);
    if (badLimits.length) fail('R30', `${badLimits.length} limitation row(s) are incomplete or not stated`);
    if (limitIds.join(',') !== sec31LimitIds.join(',')) {
      fail('R30', `PLAN §31 LIM rows (${sec31LimitIds.join(', ')}) disagree with limitations.csv (${limitIds.join(', ')})`);
    }
    const limitRows = new Map();
    for (const line of planLines) {
      const m = line.trim().match(/^\| (LIM-\d{3}) \| (.*?) \| (.*?) \|$/);
      if (m) limitRows.set(m[1], { disposition: m[2], input: m[3] });
    }
    const badRows = [];
    for (const row of limits) {
      const planRow = limitRows.get(row.id);
      if (!planRow) continue;
      if (!planRow.disposition.includes(`Owner: ${row.owner}.`)) badRows.push(`${row.id} owner`);
      if (!planRow.disposition.includes(`Limitation: ${row.limitation}.`)) badRows.push(`${row.id} limitation`);
      if (plainMd(planRow.input) !== plainMd(row.trigger)) badRows.push(`${row.id} trigger`);
    }
    if (badRows.length) fail('R30', `PLAN §31 LIM row(s) disagree with limitations.csv: ${badRows.join(', ')}`);
    const reEsc = (s) => String(s).replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    const noDependencyRe = /no release (?:chart|step|chart or step) depends|nothing in release 1 depends/i;
    const lim016ContradictionRe = /\bLIM-016\b`?\s+(?:is\s+|remains?\s+|was\s+|still\s+)?(?:a\s+)?(?:blocked|rejected)\b|\bLIM-016\b`?[^.]{0,40}\b(?:blocks?|rejects?)\b|\b(?:blocks?|rejects?)\s+`?LIM-016\b|\b(?:blocked|rejected)\b(?:\s+[\w-]+){0,8}\s+\(?`?LIM-016\b/i;
    const lim016Plan = limitRows.get('LIM-016');
    const lim016Csv = limits.find((r) => r.id === 'LIM-016');
    const lim016Spec = lim016Plan && lim016Plan.disposition.match(/timeseries table \((\d+) files, [\d,]+ bytes; ([\d.]+) GB\)/i);
    const lim016Ws = lim016Plan && lim016Plan.disposition.match(/workspace filesystem is (\d+) GB with (\d+) GB free on (\d{4}-\d{2}-\d{2})/);
    const lim016Files = lim016Spec ? lim016Spec[1] : '';
    const lim016Gb = lim016Spec ? lim016Spec[2] : '';
    const lim016WsTotal = lim016Ws ? lim016Ws[1] : '';
    const lim016WsFree = lim016Ws ? lim016Ws[2] : '';
    const lim016WsDate = lim016Ws ? lim016Ws[3] : '';
    const lim016GbRe = lim016Gb ? new RegExp(`\\b${reEsc(lim016Gb)}\\s*GB\\b`) : null;
    const lim016FilesRe = lim016Files ? new RegExp(`\\b${reEsc(lim016Files)}\\s+files\\b|\\b${reEsc(lim016Files)}-file\\b`) : null;
    const lim016WorkspaceRe = lim016Ws ? new RegExp(`workspace filesystem is ${reEsc(lim016WsTotal)} GB with ${reEsc(lim016WsFree)} GB free on ${reEsc(lim016WsDate)}`) : null;
    const lim016BelowRe = lim016Gb ? new RegExp(`below the ${reEsc(lim016Gb)} GB needed`) : null;
    const lim016WsTotalRe = lim016WsTotal ? new RegExp(`\\b${reEsc(lim016WsTotal)}\\s*GB\\b`) : null;
    const lim016WsTotalWorkspaceRe = lim016WsTotal ? new RegExp(`(?:\\b${reEsc(lim016WsTotal)} GB workspace|workspace filesystem is ${reEsc(lim016WsTotal)} GB)`, 'i') : null;
    const lim016ExceedRe = lim016Gb && lim016WsTotal ? new RegExp(`${reEsc(lim016Gb)} GB exceeds the ${reEsc(lim016WsTotal)} GB workspace`, 'i') : null;
    if (!lim016Plan || !lim016Csv) {
      fail('R30', 'LIM-016 is missing from PLAN §31 or limitations.csv');
    } else if (!lim016Spec || !lim016Ws) {
      fail('R30', 'PLAN §31 LIM-016 does not state the file count, size and workspace constraint');
    }
    const limitWord = expectedLimitCount === 1 ? 'limit' : 'limits';
    if (!new RegExp(`\\b${expectedLimitCount} stated ${limitWord}\\b`, 'i').test(norm(planOpen))) {
      fail('R30', `PLAN opening does not state ${expectedLimitCount} stated ${limitWord}`);
    }
    if (!new RegExp(`\\b${expectedLimitCount} stated ${limitWord}\\b`, 'i').test(norm(status))) {
      fail('R30', `STATUS does not state ${expectedLimitCount} stated ${limitWord}`);
    }
    const statedLimitValues = [...norm(closureChecksText).matchAll(/\b(\d+)\s+stated\s+limitations?\b/gi)].map((m) => Number(m[1]));
    if (statedLimitValues.some((v) => v !== expectedLimitCount)) {
      fail('R30', `closure or limitation text states a limit count other than ${expectedLimitCount}`);
    }

    // releases.csv: PG statuses, gate inputs and chart count derive from PLAN §31.
    const relHeader = read('qms/records/releases.csv').split(/\r?\n/)[0];
    if (relHeader !== 'id,date,site_version,data_version,charts,qms_check,audit,signed_role,signed,status,note') {
      fail('R30', `releases.csv header is "${relHeader}", expected the closure columns with note`);
    }
    const releases = csvRows('qms/records/releases.csv');
    const gateMatch = expectedGate.match(/\b(PG-\d{3}) is (blocked|released)\b/i);
    if (!gateMatch) fail('R30', 'PLAN §31 release gate sentence does not name a blocked or released PG record');
    const planReleaseStatuses = new Map();
    for (const m of sec31.matchAll(/\b(PG-\d{3})\b\s*[`']*\(\s*[`']*(released|blocked)\b/gi)) {
      planReleaseStatuses.set(m[1], m[2].toLowerCase());
    }
    if (gateMatch) {
      const id = gateMatch[1];
      const st = gateMatch[2].toLowerCase();
      if (planReleaseStatuses.has(id) && planReleaseStatuses.get(id) !== st) {
        fail('R30', `PLAN §31 release gate status for ${id} disagrees with its LIM table row`);
      }
      planReleaseStatuses.set(id, st);
    }
    if (!planReleaseStatuses.size) fail('R30', 'PLAN §31 does not name a PG release status');
    const verifiedLine = planLines.find((line) => /^\*\*Verified for this closure/.test(line.trim())) || '';
    if (!verifiedLine) {
      fail('R30', 'PLAN §31 has no verified closure summary line');
    } else {
      const verifiedStatuses = new Map();
      for (const m of verifiedLine.matchAll(/\b(PG-\d{3})\b\s*[`']*\(\s*[`']*(released|blocked)\b/gi)) verifiedStatuses.set(m[1], m[2].toLowerCase());
      for (const [id, st] of planReleaseStatuses) {
        if (!verifiedStatuses.has(id)) fail('R30', `PLAN §31 verified line omits ${id} (${st})`);
        else if (verifiedStatuses.get(id) !== st) fail('R30', `PLAN §31 verified line says ${id} ${verifiedStatuses.get(id)}; release gate/table says ${st}`);
      }
      for (const [id, st] of verifiedStatuses) {
        if (!planReleaseStatuses.has(id) || planReleaseStatuses.get(id) !== st) fail('R30', `PLAN §31 verified line names ${id} (${st}) without a matching release gate or LIM row`);
      }
      if (/\bonly\s+PG-\d{3}\b|\bsingle\s+PG-\d{3}\b|\breleases\.csv\b[^.\n]{0,60}\bonly\b/i.test(verifiedLine)) {
        fail('R30', 'PLAN §31 verified line says releases.csv holds only one PG record');
      }
      if (/not signed/i.test(expectedGate) && !/\b(unsigned|not signed)\b/i.test(verifiedLine)) {
        fail('R30', 'PLAN §31 verified line does not record that the release gate is unsigned');
      }
      if (/release manifest/i.test(expectedGate) && !/\bno manifest\b/i.test(verifiedLine)) {
        fail('R30', 'PLAN §31 verified line does not record that no release manifest exists');
      }
      const verifiedMr = verifiedLine.match(/(\d+) management-review rows?/i);
      if (!verifiedMr) {
        fail('R30', 'PLAN §31 verified line does not state the management-review row count');
      } else if (Number(verifiedMr[1]) !== reviews.length) {
        fail('R30', `PLAN §31 verified line states ${verifiedMr[1]} management-review row(s); management-reviews.csv has ${reviews.length}`);
      }
      if (!/\bLIM-016\b[^.]*\baccept(?:ed|ance)?\b|\baccept(?:ed|ance)?\b[^.]*\bLIM-016\b/i.test(verifiedLine) || !lim016GbRe || !lim016GbRe.test(verifiedLine) || !lim016WsTotalRe || !lim016WsTotalRe.test(verifiedLine)) {
        fail('R30', `PLAN §31 verified line does not record LIM-016 acceptance and its ${lim016Gb || '?'} GB workspace reason`);
      }
      if (!/\bLIM-010\b[^;.]*\bonly\b[^;.]*\b(?:bucket|secret)/i.test(verifiedLine)) {
        fail('R30', 'PLAN §31 verified line does not record that only the LIM-010 owner bucket and project secrets remain');
      }
      if (/0 management-review rows|header-only/i.test(verifiedLine)) {
        fail('R30', 'PLAN §31 verified line still says there are no management-review rows');
      }
    }
    for (const [id, expectedStatus] of planReleaseStatuses) {
      const row = releases.find((r) => r.id === id);
      if (!row) { fail('R30', `${id} is missing from releases.csv`); continue; }
      if (row.status !== expectedStatus) fail('R30', `${id} status is "${row.status}", PLAN §31 says ${expectedStatus}`);
    }
    const planReleased = [...planReleaseStatuses].filter(([, s]) => s === 'released').map(([id]) => id).sort();
    const actualReleased = releases.filter((r) => r.status === 'released').map((r) => r.id).sort();
    if (actualReleased.join(',') !== planReleased.join(',')) {
      fail('R30', `releases.csv released rows (${actualReleased.join(', ')}) disagree with PLAN §31 (${planReleased.join(', ')})`);
    }
    if (gateMatch) {
      const pg = releases.find((r) => r.id === gateMatch[1]);
      if (!pg) {
        fail('R30', `${gateMatch[1]} is missing from releases.csv`);
      } else {
        if (!hasCanonical(pg.note || '')) fail('R30', `${gateMatch[1]} note does not carry the PLAN §31 release gate sentence`);
        const pgNote = pg.note || '';
        if (!/\bLIM-016\b/.test(pgNote) || !lim016GbRe || !lim016GbRe.test(pgNote) || !/\baccept(?:ed|ance)?\b/i.test(pgNote) || !lim016WsTotalWorkspaceRe || !lim016WsTotalWorkspaceRe.test(pgNote) || !noDependencyRe.test(pgNote)) {
          fail('R30', `${gateMatch[1]} note does not record the accepted LIM-016 limit with its workspace reason and no release dependency`);
        }
        const gateCharts = expectedGate.match(/all (\d+) release-1 charts/i);
        if (!gateCharts) {
          fail('R30', 'PLAN §31 release gate sentence does not state the release chart count');
        } else if (!new RegExp(`\\b${gateCharts[1]}\\b`).test(pg.charts || '')) {
          fail('R30', `${gateMatch[1]} charts field does not state ${gateCharts[1]} charts`);
        }
        if (/release manifest/i.test(expectedGate) && (pg.site_version !== 'pending' || pg.data_version !== 'pending')) {
          fail('R30', `${gateMatch[1]} must leave site_version and data_version pending for the release manifest`);
        }
        if (/audit sample/i.test(expectedGate) && pg.audit !== 'pending') {
          fail('R30', `${gateMatch[1]} must leave audit pending for the audit sample`);
        }
        if (/permitted signer/i.test(expectedGate) && (pg.signed_role !== 'pending' || pg.signed !== 'pending')) {
          fail('R30', `${gateMatch[1]} must leave signed_role and signed pending for the signer`);
        }
      }
    }

    // LIM-016 acceptance, LIM-010 consistency and the MR-001 decision record.
    const reviewHeader = reviewsText.split(/\r?\n/)[0];
    if (reviewHeader !== 'id,date,inputs,decisions,actions,next') {
      fail('R30', `management-reviews.csv header is "${reviewHeader}", expected id,date,inputs,decisions,actions,next`);
    }
    if (reviews.length !== 1) fail('R30', `management-reviews.csv has ${reviews.length} rows; expected the single MR-001 closure decision row`);
    const mr001 = reviews.find((r) => r.id === 'MR-001');
    if (!mr001) {
      fail('R30', 'management-reviews.csv has no MR-001 closure decision row');
    } else {
      const mrInputs = mr001.inputs || '';
      const mrDecisions = mr001.decisions || '';
      const mrText = [mr001.date, mrInputs, mrDecisions, mr001.actions, mr001.next].filter(Boolean).join(' ');
      if (!/\bLIM-016\b/.test(mrInputs) || !lim016GbRe || !lim016GbRe.test(mrInputs) || !lim016WsTotalRe || !lim016WsTotalRe.test(mrInputs)) {
        fail('R30', `MR-001 inputs do not record the LIM-016 ${lim016Gb || '?'} GB / ${lim016WsTotal || '?'} GB workspace reason`);
      }
      if (!/\bLIM-016\b/.test(mrDecisions) || !/\baccept(?:ed|ance)?\b/i.test(mrDecisions) || !lim016ExceedRe || !lim016ExceedRe.test(mrDecisions) || !/\bLIM-010\b/.test(mrDecisions) || !noDependencyRe.test(mrDecisions)) {
        fail('R30', 'MR-001 does not record LIM-016 as accepted with the workspace reason, LIM-010 scope and no release dependency');
      }
      if (!/\bLIM-016\b/.test(mrText)) fail('R30', 'MR-001 has no LIM-016 closure decision');
    }
    if (!/Accept\s+`?LIM-016`?\s+as an out-of-scope stated limitation/i.test(mrMinute) || /Reject(?:ed|ing)?\s+`?LIM-016/i.test(mrMinute) || !lim016GbRe || !lim016GbRe.test(mrMinute) || !lim016WsTotalRe || !lim016WsTotalRe.test(mrMinute) || !/\bLIM-010\b/.test(mrMinute) || !noDependencyRe.test(mrMinute)) {
      fail('R30', 'qms/records/MR-001.md does not record the LIM-016 acceptance, workspace reason, LIM-010 scope and no release dependency');
    }
    if (/management-reviews\.csv\s+is\s+header-only/i.test(closureChecksText)) {
      fail('R30', 'closure text still says management-reviews.csv is header-only');
    }
    if (lim016Plan && lim016Csv) {
      if (!/Disposition:\s*Stated limit:\s*accepted\b/i.test(lim016Plan.disposition)) fail('R30', 'PLAN §31 does not record LIM-016 as an accepted stated limit');
      if (/\bblocked\b/i.test(lim016Plan.disposition) || /\bblocked\b/i.test(lim016Csv.why_not_closed)) fail('R30', 'LIM-016 is still treated as blocked');
      for (const [where, text] of [['PLAN §31', lim016Plan.disposition], ['limitations.csv', lim016Csv.why_not_closed]]) {
        const nt = norm(text);
        if (!/\baccept(?:ed|ance)?\b/i.test(text) || !lim016GbRe || !lim016GbRe.test(text) || !lim016FilesRe || !lim016FilesRe.test(text) || !lim016WorkspaceRe || !lim016WorkspaceRe.test(nt) || !lim016BelowRe || !lim016BelowRe.test(nt)) {
          fail('R30', `LIM-016 in ${where} does not state the ${lim016Gb || '?'} GB, ${lim016Files || '?'}-file, ${lim016WsTotal || '?'} GB workspace reason`);
        }
        if (!/release charts use/i.test(text) || !/GoldenCheetah files|activities, raw_json and timeseries_exceptions/.test(text) || !noDependencyRe.test(text)) {
          fail('R30', `LIM-016 in ${where} does not state that release charts use the held GoldenCheetah files and no release step depends on the unheld files`);
        }
      }
      if (!/^None unless reopened\./i.test(lim016Csv.trigger)) fail('R30', 'LIM-016 trigger does not say it is accepted unless reopened');
    }
    const lim010Plan = limitRows.get('LIM-010');
    const lim010Csv = limits.find((r) => r.id === 'LIM-010');
    if (!lim010Plan || !lim010Csv) {
      fail('R30', 'LIM-010 is missing from PLAN §31 or limitations.csv');
    } else {
      for (const [where, text] of [['PLAN §31', lim010Plan.disposition], ['limitations.csv', lim010Csv.why_not_closed]]) {
        if (!/\bLIM-016\b/.test(text) || !/\baccept(?:ed|ance)?\b/i.test(text) || !/\bnot held\b/i.test(text) || !/held raw data only/i.test(text)) {
          fail('R30', `LIM-010 in ${where} does not align with the accepted LIM-016 limit and held-raw mirror scope`);
        }
      }
    }
    // LIM-010 raw mirror readiness: local archives and upload tooling are ready;
    // only the owner bucket and project secrets remain. Archive bytes stay
    // gitignored, so R30 validates the committed manifest and code, not backups/.
    const mirrorManifestText = read('data/derived/raw-mirror-manifest.json');
    let mirrorManifest = null;
    try {
      mirrorManifest = JSON.parse(mirrorManifestText);
    } catch {
      fail('R30', 'data/derived/raw-mirror-manifest.json is not valid JSON');
    }
    let mirrorArchiveCount = 0;
    let mirrorArchiveBytes = '';
    const mirrorEnvNames = ['MIRROR_ENDPOINT', 'MIRROR_BUCKET', 'MIRROR_KEY_ID', 'MIRROR_SECRET'];
    if (mirrorManifest) {
      if (mirrorManifest.schema !== 'raw-mirror-manifest-v1') fail('R30', 'raw mirror manifest schema is not raw-mirror-manifest-v1');
      const archives = Array.isArray(mirrorManifest.archives) ? mirrorManifest.archives : [];
      mirrorArchiveCount = archives.length;
      if (archives.length < 1 || archives.length > 6) fail('R30', 'raw mirror manifest must list 1 to 6 compressed archives');
      const names = new Set();
      for (const entry of archives) {
        if (typeof entry.name !== 'string' || !entry.name.endsWith('.tar.zst') || entry.name.includes('/') || names.has(entry.name)) {
          fail('R30', `raw mirror manifest has an invalid archive name: ${entry.name}`);
        }
        names.add(entry.name);
        if (!Number.isInteger(entry.size_bytes) || entry.size_bytes <= 0 || !Number.isInteger(entry.file_count) || entry.file_count <= 0 || !Number.isInteger(entry.uncompressed_bytes) || entry.uncompressed_bytes <= 0) {
          fail('R30', `raw mirror archive ${entry.name} has invalid size or count fields`);
        }
        if (!/^[0-9a-f]{64}$/.test(entry.sha256 || '') || !/^[0-9a-f]{64}$/.test(entry.tree_sha256 || '')) {
          fail('R30', `raw mirror archive ${entry.name} is missing a sha256 or tree_sha256`);
        }
        if (!Array.isArray(entry.roots) || !entry.roots.length) fail('R30', `raw mirror archive ${entry.name} has no content roots`);
      }
      const sumBytes = archives.reduce((n, a) => n + (a.size_bytes || 0), 0);
      const sumFiles = archives.reduce((n, a) => n + (a.file_count || 0), 0);
      const sumRawBytes = archives.reduce((n, a) => n + (a.uncompressed_bytes || 0), 0);
      if (mirrorManifest.archive_count !== archives.length || mirrorManifest.archive_bytes !== sumBytes) {
        fail('R30', 'raw mirror manifest archive count/bytes do not match its archives');
      }
      if (mirrorManifest.source_file_count !== sumFiles || mirrorManifest.source_bytes !== sumRawBytes) {
        fail('R30', 'raw mirror manifest source file count/bytes do not match its archives');
      }
      if (!/^[0-9a-f]{64}$/.test(mirrorManifest.tree_sha256 || '')) fail('R30', 'raw mirror manifest has no tree_sha256');
      if (!/raw data/i.test(mirrorManifest.scope || '') || !/LIM-016/.test(mirrorManifest.scope || '')) {
        fail('R30', 'raw mirror manifest does not scope the set to held raw data only and exclude LIM-016');
      }
      if (sumBytes > 10_000_000_000) fail('R30', 'raw mirror archives do not fit the 10 GB Backblaze B2 free tier');
      mirrorArchiveBytes = sumBytes.toLocaleString('en-US');
      const rawFact = lim010Plan && lim010Plan.disposition.match(/raw data \(([\d.]+) GB, ([\d,]+) files\)/);
      if (!rawFact) {
        fail('R30', 'PLAN §31 LIM-010 does not state raw data size and file count');
      } else {
        const rawFactFiles = Number(rawFact[2].replace(/,/g, ''));
        if (mirrorManifest.source_file_count !== rawFactFiles) {
          fail('R30', `raw mirror manifest has ${mirrorManifest.source_file_count} files; PLAN §31 LIM-010 says ${rawFactFiles}`);
        }
        for (const [where, text] of [['PLAN §31', lim010Plan.disposition], ['limitations.csv', lim010Csv.why_not_closed]]) {
          if (!new RegExp(`\\b${archives.length}\\s+(?:compressed\\s+)?archives\\b`).test(text)) {
            fail('R30', `LIM-010 in ${where} does not state the ${archives.length}-archive count from the manifest`);
          }
          if (!text.includes(mirrorArchiveBytes)) {
            fail('R30', `LIM-010 in ${where} does not state the manifest archive bytes ${mirrorArchiveBytes}`);
          }
          if (!/only remaining owner action/i.test(text) || !/private non-GitHub bucket/i.test(text)) {
            fail('R30', `LIM-010 in ${where} does not state that only the owner bucket and credentials remain`);
          }
          for (const name of mirrorEnvNames) {
            if (!text.includes(name)) fail('R30', `LIM-010 in ${where} does not name project secret ${name}`);
          }
        }
      }
    }
    const mirrorScript = read('scripts/mirror_raw.py');
    const mirrorBuild = read('scripts/build_raw_mirror.py');
    const mirrorCommon = read('scripts/raw_mirror_common.py');
    const mirrorTemplate = read('mirror.env.example');
    const mirrorDoc = read('docs/mirror.md');
    for (const [label, text] of [['scripts/build_raw_mirror.py', mirrorBuild], ['scripts/mirror_raw.py', mirrorScript]]) {
      if (!text.includes('from raw_mirror_common import')) fail('R30', `${label} does not use the shared raw mirror manifest helper`);
    }
    if (!mirrorCommon.includes('raw-mirror-manifest-v1') || !mirrorCommon.includes('def load_manifest(')) {
      fail('R30', 'scripts/raw_mirror_common.py does not own the manifest schema and validation');
    }
    for (const name of mirrorEnvNames) {
      if (!mirrorScript.includes(name)) fail('R30', `scripts/mirror_raw.py does not use ${name}`);
      if (!mirrorTemplate.includes(name)) fail('R30', `mirror.env.example does not name ${name}`);
      if (!mirrorDoc.includes(name)) fail('R30', `docs/mirror.md does not name ${name}`);
    }
    if (!/Backblaze B2/i.test(mirrorTemplate) || !/^MIRROR_ENDPOINT=https:\/\/s3\.[^\s]+\.backblazeb2\.com$/m.test(mirrorTemplate)) {
      fail('R30', 'mirror.env.example does not default to a Backblaze B2 S3 endpoint');
    }
    for (const name of ['MIRROR_BUCKET', 'MIRROR_KEY_ID', 'MIRROR_SECRET']) {
      const match = mirrorTemplate.match(new RegExp(`^${name}=(.*)$`, 'm'));
      if (!match || !/^replace-with-[a-z0-9-]+$/.test(match[1].trim())) {
        fail('R30', `mirror.env.example must keep ${name} as a placeholder, not a real credential`);
      }
    }
    for (const flag of ['--check', '--dry-run', '--local-dir', '--upload']) {
      if (!mirrorScript.includes(flag)) fail('R30', `scripts/mirror_raw.py is missing mode ${flag}`);
    }
    for (const token of ['copyto', 'lsjson', 'rclone']) {
      if (!mirrorScript.includes(token)) fail('R30', `scripts/mirror_raw.py does not implement rclone ${token} verification`);
    }
    for (const token of ['RCLONE_ZIP_SHA256', 'RCLONE_BINARY_SHA256', 'downloads.rclone.org/v1.76.1', 'derive_region', 'preflight']) {
      if (!mirrorScript.includes(token)) fail('R30', `scripts/mirror_raw.py is missing ${token} (pinned rclone bootstrap, B2 region or bucket preflight)`);
    }
    for (const token of ['tar', 'zstd', 'sha256']) {
      if (!mirrorBuild.includes(token)) fail('R30', `scripts/build_raw_mirror.py is missing ${token}`);
    }
    if (!mirrorTemplate.includes('MIRROR_REGION') || !mirrorDoc.includes('MIRROR_REGION')) {
      fail('R30', 'mirror.env.example and docs/mirror.md must name MIRROR_REGION');
    }
    if (!mirrorDoc.includes(`${mirrorArchiveCount} compressed archives`)) {
      fail('R30', `docs/mirror.md does not state the ${mirrorArchiveCount}-archive count from the manifest`);
    }
    if (mirrorArchiveBytes && !mirrorDoc.includes(mirrorArchiveBytes)) {
      fail('R30', `docs/mirror.md does not state the manifest archive bytes ${mirrorArchiveBytes}`);
    }
    if (mirrorManifest && mirrorManifest.tree_sha256 && !mirrorDoc.includes(mirrorManifest.tree_sha256)) {
      fail('R30', 'docs/mirror.md does not state the manifest source tree_sha256');
    }
    const ignoreText = read('.gitignore');
    if (!/^backups\/$/m.test(ignoreText)) fail('R30', '.gitignore does not keep backups/ out of git');
    if (!/^\.env$/m.test(ignoreText) || !/^\*\.env$/m.test(ignoreText)) fail('R30', '.gitignore does not ignore local secret env files');
    if (lim010Plan && lim010Csv) {
      for (const name of mirrorEnvNames) {
        if (!lim010Csv.trigger.includes(name)) fail('R30', `LIM-010 trigger does not name project secret ${name}`);
      }
      if (!/scripts\/mirror_raw\.py --upload/.test(lim010Csv.trigger)) {
        fail('R30', 'LIM-010 trigger does not give the upload command');
      }
    }
    const wrongGoldenSize = (text) => {
      const n = norm(text);
      const vals = [];
      for (const re of [
        /GoldenCheetah timeseries table\s*\([^)]{0,80}?(\d+(?:\.\d+)?)\s*GB/gi,
        /(\d+(?:\.\d+)?)\s*GB\s+GoldenCheetah timeseries table/gi,
      ]) {
        for (const m of n.matchAll(re)) vals.push(m[1]);
      }
      return lim016Gb ? vals.some((v) => v !== lim016Gb) : vals.length > 0;
    };
    for (const [file, text] of [
      ['PLAN opening', planOpen],
      ['STATUS.md', status],
      ['docs/restoration/STATUS.md', board],
      ['qms/records/README.md', readme],
      ['docs/data/candidates.md', candidates],
      ['docs/data/phase1-ingest.md', phase1],
      ['data/register.csv', register],
      ['src/pages/about-the-data.astro', aboutData],
      ['src/lib/branches.ts', branchesText],
      ['src/pages/charts/index.astro', chartsIndex],
    ]) {
      const nt = norm(text);
      if (!/\bLIM-016\b/.test(text) || !/\baccept(?:ed|s|ance)?\b/i.test(text) || !lim016GbRe || !lim016GbRe.test(text) || !lim016WsTotalRe || !lim016WsTotalRe.test(text) || !noDependencyRe.test(text)) {
        fail('R30', `${file} does not record the accepted LIM-016 limit, its ${lim016Gb || '?'} GB workspace reason and no release dependency`);
      }
      if (!/\bLIM-016\b[^.]{0,120}\baccept(?:ed|s|ance)?\b|\baccept(?:ed|s|ance)?\b[^.]{0,120}\bLIM-016\b/i.test(nt)) {
        fail('R30', `${file} does not state LIM-016 as accepted in the same sentence`);
      }
      if (lim016ContradictionRe.test(nt)) {
        fail('R30', `${file} contradicts the LIM-016 acceptance`);
      }
      if (wrongGoldenSize(text)) fail('R30', `${file} states a GoldenCheetah timeseries size other than ${lim016Gb || '?'} GB`);
    }

    // Blocked and deferred scope rows, and the R4 state, derive from PLAN §31.
    const scopeRows = planLines
      .map((line) => line.trim())
      .filter((line) => line.startsWith('|') && line.endsWith('|'))
      .map((line) => line.slice(1, -1).split('|').map((s) => s.trim()))
      .filter((cells) => cells.length >= 3 && cells[0] !== 'Row' && !/^[-: ]+$/.test(cells[0]) && !/^LIM-\d{3}$/.test(cells[0]))
      .map(([label, disposition, input]) => ({ label, disposition, input }));
    if (!scopeRows.length) fail('R30', 'PLAN §31 has no blocked or deferred scope rows');
    for (const row of scopeRows) {
      if (!/\b(blocked|deferred)\b/i.test(row.disposition)) fail('R30', `PLAN §31 scope row "${row.label}" is not blocked or deferred`);
      if (!row.input || !/\b(owner|publisher)\b/i.test(row.input)) fail('R30', `PLAN §31 scope row "${row.label}" has no owner input`);
    }
    const r4Row = scopeRows.find((r) => /\bR4\b/.test(r.label) || /\bR4\b/.test(r.disposition));
    const r4State = r4Row ? ((r4Row.disposition.match(/^(Blocked|Deferred|Done|Closed)\b/i) || [])[1] || '').toLowerCase() : '';
    if (!r4Row || !r4State) fail('R30', 'PLAN §31 does not record a blocked or deferred R4 state');
    const lossRefs = loss.split(/\r?\n/)
      .filter((line) => /^\| `LR-\d{3}` \|/.test(line) && /blocked/i.test(line) && /PLAN §31/i.test(line))
      .map((line) => (line.match(/^\| `(LR-\d{3})` \|/) || [])[1])
      .filter(Boolean);
    for (const id of lossRefs) {
      if (!scopeRows.some((r) => `${r.label} ${r.disposition} ${r.input}`.includes(id))) {
        fail('R30', `PLAN §31 has no blocked or deferred row for ${id}`);
      }
    }

    // Closure facts derive from PLAN §31 LIM rows and non-LIM scope rows.
    const limByPlanId = (label) => limits.find((r) => r.id === label);
    const workspaceRow = [...limitRows.entries()].find(([, row]) => /workspace filesystem is \d+ GB with \d+ GB free/.test(row.disposition));
    const workspaceMatch = workspaceRow && workspaceRow[1].disposition.match(/workspace filesystem is (\d+) GB with (\d+) GB free on (\d{4}-\d{2}-\d{2})/);
    if (!workspaceMatch) {
      fail('R30', 'PLAN §31 does not record workspace total, free space and date');
    } else {
      const [, wsTotal, wsFree, wsDate] = workspaceMatch;
      const hasWorkspace = (text) => {
        const n = norm(text);
        return n.includes(`${wsTotal} GB`) && n.includes(`${wsFree} GB free`) && n.includes(wsDate);
      };
      const wrongWorkspace = (text) => {
        const n = norm(text);
        const totals = [...n.matchAll(/(\d+)\s*GB(?:\s+total)?\s+workspace/gi)].map((m) => m[1]);
        const reverse = [...n.matchAll(/workspace[^.]{0,80}?(\d+)\s*GB(?!\s+free)/gi)].map((m) => m[1]);
        const frees = [...n.matchAll(/(\d+)\s*GB\s+free\s+on\s+\d{4}-\d{2}-\d{2}/gi)].map((m) => m[1]);
        return totals.some((v) => v !== wsTotal) || reverse.some((v) => v !== wsTotal) || frees.some((v) => v !== wsFree);
      };
      const wsCsv = limByPlanId(workspaceRow[0]);
      if (!wsCsv || !hasWorkspace(`${wsCsv.why_not_closed} ${wsCsv.trigger}`) || wrongWorkspace(`${wsCsv.why_not_closed} ${wsCsv.trigger}`)) {
        fail('R30', `limitations.csv row ${workspaceRow[0]} does not match the PLAN §31 workspace figures`);
      }
      for (const [file, text] of [
        ['STATUS.md', status],
        ['data/register.csv', register],
        ['docs/restoration/STATUS.md', board],
        ['docs/restoration/loss-register.md', loss],
        ['docs/data/candidates.md', candidates],
        ['docs/data/phase1-ingest.md', phase1],
      ]) {
        if (!hasWorkspace(text) || wrongWorkspace(text)) fail('R30', `${file} does not state the PLAN §31 workspace facts (${wsTotal} GB, ${wsFree} GB free, ${wsDate})`);
      }
    }

    const rawRow = [...limitRows.entries()].find(([, row]) => /raw data \([\d.]+ GB, [\d,]+ files\)/.test(row.disposition));
    const rawMatch = rawRow && rawRow[1].disposition.match(/raw data \(([\d.]+) GB, ([\d,]+) files\)/);
    if (!rawMatch) {
      fail('R30', 'PLAN §31 does not record the raw data size and file count');
    } else {
      const [, rawGb, rawFiles] = rawMatch;
      const hasRaw = (text) => norm(text).includes(`${rawGb} GB`) && norm(text).includes(`${rawFiles} files`);
      const wrongRaw = (text) => {
        const n = norm(text);
        return [...n.matchAll(/(?:raw data|data\/raw\/)[^.]{0,80}?([\d.]+)\s*GB/gi)].some((m) => m[1] !== rawGb)
          || [...n.matchAll(/(?:raw data|data\/raw\/)[^.]{0,80}?([\d,]+)\s+files/gi)].some((m) => m[1] !== rawFiles);
      };
      const rawCsv = limByPlanId(rawRow[0]);
      if (!rawCsv || !hasRaw(`${rawCsv.why_not_closed} ${rawCsv.trigger}`) || wrongRaw(`${rawCsv.why_not_closed} ${rawCsv.trigger}`)) {
        fail('R30', `limitations.csv row ${rawRow[0]} does not match the PLAN §31 raw data figures`);
      }
      for (const [file, text] of [
        ['STATUS.md', status],
        ['docs/restoration/STATUS.md', board],
        ['docs/restoration/loss-register.md', loss],
      ]) {
        if (!hasRaw(text) || wrongRaw(text)) fail('R30', `${file} does not state the PLAN §31 raw data figures (${rawGb} GB, ${rawFiles} files)`);
      }
    }

    const placementRow = [...limitRows.entries()].find(([, row]) => /Placements \d{4}[–-]\d{4}/.test(row.disposition));
    const placementMatch = placementRow && placementRow[1].disposition.match(/Placements (\d{4})[–-](\d{4})/);
    if (!placementMatch) {
      fail('R30', 'PLAN §31 does not record the placement range');
    } else {
      const placementRe = new RegExp(`${placementMatch[1]}[–-]${placementMatch[2]}`);
      const placementCsv = limByPlanId(placementRow[0]);
      if (!placementCsv || !placementRe.test(norm(`${placementCsv.why_not_closed} ${placementCsv.trigger}`))) {
        fail('R30', `limitations.csv row ${placementRow[0]} does not match the PLAN §31 placement range`);
      }
      for (const [file, text] of [
        ['PLAN-V4.md', plan],
        ['STATUS.md', status],
        ['qms/records/limitations.csv', limitationsText],
        ['data/register.csv', register],
        ['docs/restoration/STATUS.md', board],
        ['docs/restoration/loss-register.md', loss],
        ['docs/data/pre-2010-placements.md', pre2010],
        ['docs/data/uci-results.md', uci],
      ]) {
        if (!placementRe.test(norm(text))) fail('R30', `${file} does not state the PLAN §31 placement range (${placementMatch[1]}–${placementMatch[2]})`);
      }
      const registerPlacementRe = new RegExp(`placements[^.]{0,120}?${placementMatch[1]}[–-]${placementMatch[2]}|${placementMatch[1]}[–-]${placementMatch[2]}[^.]{0,120}?placements`, 'i');
      if (!registerPlacementRe.test(norm(register))) fail('R30', 'data/register.csv does not tie the placement range to placements');
      const expectedStart = placementMatch[1];
      const expectedEnd = placementMatch[2];
      const placementPatterns = [
        /\b(?:road\s+)?placements?\s+(?:are\s+)?held\s+(\d{4})\s*[–-]\s*(\d{4})/gi,
        /\b(\d{4})\s*[–-]\s*(\d{4})\s+placements?\s+(?:are\s+)?held/gi,
        /\bplacement coverage is\s+(\d{4})\s*[–-]\s*(\d{4})/gi,
        /\bplacements?\s+(\d{4})\s*[–-]\s*(\d{4})\b/gi,
        /\bheld (?:for|from)\s+(\d{4})\s*[–-]\s*(\d{4})/gi,
      ];
      const wrongPlacement = (text, patternIndexes) => patternIndexes.some((i) => [...norm(text).matchAll(placementPatterns[i])].some((m) => m[1] !== expectedStart || m[2] !== expectedEnd));
      const placementChecks = [
        ['PLAN §31', sec31, [0, 1, 2, 3]],
        ['STATUS.md', status, [0, 1, 2, 3]],
        ['qms/records/limitations.csv', limitationsText, [0, 1]],
        ['data/register.csv', register, [0]],
        ['docs/restoration/STATUS.md', board, [0, 1, 2, 3]],
        ['docs/restoration/loss-register.md', loss, [0, 1, 2, 3, 4]],
        ['docs/data/pre-2010-placements.md', pre2010, [0, 1, 2, 3]],
        ['docs/data/uci-results.md', uci, [0, 1, 2, 3]],
      ];
      for (const [file, text, patternIndexes] of placementChecks) {
        if (wrongPlacement(text, patternIndexes)) fail('R30', `${file} states a placement range other than ${expectedStart}–${expectedEnd}`);
      }
    }

    const charts = csvRows('data/charts.csv');
    if (expectedCharts !== null) {
      if (charts.length !== expectedCharts) fail('R30', `data/charts.csv has ${charts.length} charts; PLAN §31 states ${expectedCharts}`);
      if (!new RegExp(`\\b${expectedCharts} charts are live\\b`).test(norm(planOpen))) fail('R30', `PLAN opening does not state ${expectedCharts} charts are live`);
      if (!new RegExp(`\\b${expectedCharts} charts\\b`).test(norm(status))) fail('R30', `STATUS does not state ${expectedCharts} charts`);
      if (!new RegExp(`\\bCharts:\\s*${expectedCharts}\\b`).test(sec31)) fail('R30', `PLAN §31 does not state Charts: ${expectedCharts}`);
      const gateChartsMatch = expectedGate.match(/all (\d+) release-1 charts/i);
      if (gateChartsMatch && Number(gateChartsMatch[1]) !== expectedCharts) {
        fail('R30', `PLAN §31 release gate chart count (${gateChartsMatch[1]}) disagrees with Charts: ${expectedCharts}`);
      }
      const chartValues = [];
      for (const re of [/\b(\d+)-chart\b/gi, /\ball\s+(\d+)\s+(?:release-1\s+)?charts\b/gi, /(?<![-\w])(\d+)\s+charts\s*;/gi]) {
        for (const m of norm(closureChecksText).matchAll(re)) chartValues.push(Number(m[1]));
      }
      if (chartValues.some((v) => v !== expectedCharts)) {
        fail('R30', `closure or limitation text states a chart count other than ${expectedCharts}`);
      }
    }
    if (expectedMeasures !== null) {
      if (!new RegExp(`\\b${expectedMeasures}-measure table\\b`).test(norm(status))) fail('R30', `STATUS does not state the ${expectedMeasures}-measure table`);
      const measureValues = [...norm(closureChecksText).matchAll(/\b(\d+)-measure\b/gi)].map((m) => Number(m[1]));
      if (measureValues.some((v) => v !== expectedMeasures)) {
        fail('R30', `closure or limitation text states a measure count other than ${expectedMeasures}`);
      }
    }

    // R4 and R5 states derive from PLAN §31.
    const statusGr13 = status.split(/\r?\n/).find((line) => /^\| GR-013\b/.test(line)) || '';
    const statusGr13Cells = statusGr13.split('|').slice(1, -1).map((s) => s.trim());
    if (r4Row && r4State) {
      const statusState = statusGr13Cells[1] || '';
      if (!new RegExp(`\\bR4\\b[^;]*\\b${r4State}\\b`, 'i').test(statusState) || !/PLAN §31/.test(statusGr13)) {
        fail('R30', `STATUS GR-013 state does not record R4 as ${r4State} with PLAN §31`);
      }
      const boardR4 = board.split(/\r?\n/).find((line) => /^\|\s*\*\*R4\*\*/.test(line)) || '';
      const boardR4Cells = boardR4.split('|').slice(1, -1).map((s) => s.trim());
      if (!new RegExp(`\\b${r4State}\\b`, 'i').test(boardR4Cells[1] || '') || !/PLAN §31/.test(boardR4)) {
        fail('R30', `restoration board R4 state is not ${r4State} or does not point to PLAN §31`);
      }
      const lossR4 = loss.split(/\r?\n/).find((line) => /^\| `LR-005` \|/.test(line)) || '';
      if (lossR4 && !new RegExp(`\\b${r4State}\\b`, 'i').test(lossR4)) fail('R30', `loss register LR-005 does not record R4 as ${r4State}`);
    }
    const releaseBlocked = [...limitRows.entries()]
      .filter(([, row]) => /\bblocked\b/i.test(row.disposition) && /(gate-signoff|release record|release gate)/i.test(row.disposition))
      .map(([id]) => id)
      .sort();
    if (!releaseBlocked.length) {
      fail('R30', 'PLAN §31 has no release-blocked LIM rows for R5');
    } else {
      const r5State = [...limitRows.entries()].every(([id, row]) => !releaseBlocked.includes(id) || /\bblocked\b/i.test(row.disposition)) ? 'blocked' : 'not blocked';
      const r5Pattern = new RegExp(`\\b${r5State}\\b`, 'i');
      const statusState = statusGr13Cells[1] || '';
      const statusR5Ids = [...new Set([...statusGr13.matchAll(/\bLIM-\d{3}\b/g)].map((m) => m[0]))].sort();
      if (!/\bR5\b/.test(statusState) || !r5Pattern.test(statusState) || statusR5Ids.join(',') !== releaseBlocked.join(',') || !/PLAN §31/.test(statusGr13)) {
        fail('R30', `STATUS GR-013 does not record R5 as ${r5State} with exactly ${releaseBlocked.join(', ')} and PLAN §31`);
      }
      const boardR5 = board.split(/\r?\n/).find((line) => /^\|\s*\*\*R5\*\*/.test(line)) || '';
      const boardR5Cells = boardR5.split('|').slice(1, -1).map((s) => s.trim());
      const boardR5Ids = [...new Set([...boardR5.matchAll(/\bLIM-\d{3}\b/g)].map((m) => m[0]))].sort();
      if (!r5Pattern.test(boardR5Cells[1] || '') || !/PLAN §31/.test(boardR5) || boardR5Ids.join(',') !== releaseBlocked.join(',')) {
        fail('R30', `restoration board R5 state is not ${r5State} with exactly ${releaseBlocked.join(', ')} or does not point to PLAN §31`);
      }
    }

    // CR-046 is in the records CSV, not only in prose.
    const crs = csvRows('qms/records/change-requests.csv');
    if (!crs.some((r) => r.id === 'CR-046')) fail('R30', 'CR-046 is missing from qms/records/change-requests.csv');

    // /imprint/ stays neutral until the owner confirms the registration facts.
    const imprint = read('src/pages/imprint.astro');
    if (!/not yet supplied/i.test(imprint) || !/owner has not supplied/i.test(imprint)) {
      fail('R30', 'src/pages/imprint.astro does not use the neutral not-yet-supplied wording');
    }
    if (/(KvK|VAT)\s*[:=]\s*(NL)?\d+/i.test(imprint)) {
      fail('R30', 'src/pages/imprint.astro asserts a KvK or VAT number that is not recorded');
    }
    if (exists('dist/imprint/index.html')) {
      const builtImprint = read('dist/imprint/index.html');
      if (!/not yet supplied/i.test(builtImprint)) fail('R30', 'built /imprint/ does not show not yet supplied');
      if (/(KvK|VAT)\s*[:=]\s*(NL)?\d+/i.test(builtImprint)) fail('R30', 'built /imprint/ asserts a KvK or VAT number');
    }
    // WORKLOG historical entries must mark old closure claims as superseded.
    for (const [label, re] of [
      ['LIM-011-only sign-off claim', /\bLIM-011\b[^.\n]{0,100}\b(?:only|sole|alone)\b|\b(?:only|sole|alone)\b[^.\n]{0,100}\bLIM-011\b/i],
      ['CR-046 missing CSV row claim', /\bCR-046\b[^.\n]{0,140}\b(?:has no|had no|lacks|missing|absent|no CSV|no row)\b/i],
    ]) {
      const bad = worklog.split(/\r?\n/).find((line) => re.test(line) && !/superseded/i.test(line));
      if (bad) fail('R30', `WORKLOG has an unqualified ${label}: ${bad.trim().slice(0, 100)}`);
    }
    const gateStatusText = gateMatch ? gateMatch[2].toLowerCase() : 'status unknown';
    note(`R30 closure records agree with PLAN §31: ${expectedLimitCount} limits, ${expectedCharts} charts, ${expectedMeasures} measures, ${scopeRows.length} blocked/deferred rows, ${gateMatch ? gateMatch[1] : 'release gate'} ${gateStatusText}, CR-046 present, facts and imprint aligned`);
  }
}

// ---------------------------------------------------------------------------
// Rule 31: PLAN revision history is strictly newest-first and dates descend
// ---------------------------------------------------------------------------
// Revision labels may carry a decimal sub-revision (for example 30.1), so compare
// major and minor parts as numbers: 31 > 30.1 > 30. Dated rows run newest-first;
// undated historical rows ("—") may appear only at the end.
{
  const before = failures.length;
  if (!exists('PLAN-V4.md')) {
    fail('R31', 'PLAN-V4.md missing');
  } else {
    const plan = read('PLAN-V4.md');
    const lines = plan.split(/\r?\n/);
    const start = lines.findIndex((line) => /^## Revision history\s*$/.test(line));
    if (start < 0) {
      fail('R31', 'PLAN-V4.md has no "## Revision history" section');
    } else {
      let end = lines.findIndex((line, i) => i > start && /^##\s+/.test(line));
      if (end < 0) end = lines.length;
      const rows = [];
      let tableStarted = false;
      for (let i = start + 1; i < end; i++) {
        const line = lines[i];
        if (!/^\|/.test(line)) {
          if (tableStarted && line.includes('|')) {
            fail('R31', `PLAN revision history has a malformed table row at line ${i + 1}: ${line.trim().slice(0, 80)}`);
          }
          continue;
        }
        if (/^\|\s*Rev\s*\|/i.test(line)) { tableStarted = true; continue; }
        if (/^\|(?:\s*:?-+:?\s*\|)+$/.test(line)) continue;
        const m = line.match(/^\|\s*([0-9]+(?:\.[0-9]+)?)\s*\|\s*([^|]*?)\s*\|/);
        if (!m) {
          fail('R31', `PLAN revision history has an unparseable table row at line ${i + 1}: ${line.trim().slice(0, 80)}`);
          continue;
        }
        rows.push({ rev: m[1], date: m[2].trim(), line: i + 1 });
      }
      if (rows.length === 0) {
        fail('R31', 'PLAN revision history table has no revision rows');
      } else {
        const revKey = (s) => {
          const [major, minor = '0'] = s.split('.');
          return [Number(major), Number(minor)];
        };
        const cmp = (a, b) => (a[0] !== b[0] ? a[0] - b[0] : a[1] - b[1]);
        for (let i = 1; i < rows.length; i++) {
          const prev = rows[i - 1];
          const cur = rows[i];
          if (cmp(revKey(prev.rev), revKey(cur.rev)) <= 0) {
            fail('R31', `PLAN revision history is out of order: rev ${cur.rev} (line ${cur.line}) follows rev ${prev.rev} (line ${prev.line}); revisions must be strictly descending, newest first`);
          }
        }
        const header = plan.match(/^>\s*\*\*QMS-DOC-001\*\*\s*·\s*rev\s+([0-9]+(?:\.[0-9]+)?)/m);
        if (!header) {
          fail('R31', 'PLAN-V4.md header has no QMS-DOC-001 revision number');
        } else if (cmp(revKey(header[1]), revKey(rows[0].rev)) !== 0) {
          fail('R31', `PLAN header rev ${header[1]} does not match the first history row rev ${rows[0].rev}`);
        }
        let lastDated = null;
        let undatedStarted = false;
        for (const row of rows) {
          if (/^[—–-]$/.test(row.date)) {
            undatedStarted = true;
            continue;
          }
          const dm = row.date.match(/^(\d{4})-(\d{2})-(\d{2})$/);
          let validDate = false;
          if (dm) {
            const [y, m, d] = [Number(dm[1]), Number(dm[2]), Number(dm[3])];
            const dt = new Date(Date.UTC(y, m - 1, d));
            validDate = dt.getUTCFullYear() === y && dt.getUTCMonth() === m - 1 && dt.getUTCDate() === d;
          }
          if (!validDate) {
            fail('R31', `PLAN revision history has an invalid date "${row.date}" for rev ${row.rev} (line ${row.line})`);
            continue;
          }
          if (undatedStarted) {
            fail('R31', `PLAN revision history has a dated row (rev ${row.rev}, ${row.date}) after an undated row; undated rows must be last`);
          }
          if (lastDated && row.date > lastDated.date) {
            fail('R31', `PLAN revision history dates are out of order: rev ${row.rev} (${row.date}, line ${row.line}) is newer than preceding rev ${lastDated.rev} (${lastDated.date}, line ${lastDated.line}); dates must be newest first`);
          }
          lastDated = row;
        }
        if (failures.length === before) {
          note(`R31 PLAN revision history ${rows.length} rows strictly descending (newest first) and dates newest-first`);
        }
      }
    }
  }
}

// ---------------------------------------------------------------------------
// Report
// ---------------------------------------------------------------------------
console.log('QMS check — ISO 9001:2015 and IMS aligned\n');
for (const n of notes) console.log(`  ok   ${n}`);
for (const w of warnings) console.log(`  WARN ${w}`);

if (failures.length === 0) {
  console.log(`\nPASS: release rules 1-4 and 6 satisfied. ${warnings.length} warning(s)\n`);
  process.exit(0);
}

console.log('');
for (const f of failures) console.log(`  FAIL ${f}`);
console.log(`\n${failures.length} failure(s). Release blocked. ${warnings.length} warning(s)\n`);
process.exit(1);
