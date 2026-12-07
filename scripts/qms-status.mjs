#!/usr/bin/env bun
/**
 * QMS status report (QM-01 §7).
 *
 * Reads the registers and reports what is overdue: document reviews, open nonconformities,
 * risks not reviewed in six months, and the next audit. It changes nothing and publishes
 * nothing — it is the management side of the system, where the gate is the production side.
 *
 * Usage:
 *   bun scripts/qms-status.mjs            # report, exit 0
 *   bun scripts/qms-status.mjs --strict   # exit 1 if anything is overdue
 */
import { readFileSync, existsSync } from 'node:fs';

const TODAY = new Date('2026-12-07T00:00:00Z');
const STRICT = process.argv.includes('--strict');

const read = (file) => (existsSync(file) ? readFileSync(file, 'utf8') : '');
const rows = (text) =>
  text
    .split('\n')
    .filter((line) => line.trim().startsWith('|'))
    .map((line) => line.split('|').slice(1, -1).map((cell) => cell.trim()))
    .filter((cells) => cells.length > 1 && !cells.every((cell) => /^:?-+:?$/.test(cell)))
    .filter((cells) => !/^\|?\s*---/.test(cells[0]));

const days = (a, b) => Math.round((a - b) / 86_400_000);
const date = (value) => {
  const parsed = new Date(`${value}T00:00:00Z`);
  return Number.isNaN(parsed.valueOf()) ? null : parsed;
};

const overdue = [];
const notes = [];

// --- documents ----------------------------------------------------------------------------
const registerRows = rows(read('docs/qms/document-register.md')).filter((cells) => /^[A-Z]+-\d/.test(cells[0]));
for (const cells of registerRows) {
  const [id, , , , , , next, status] = cells;
  if (status && /withdrawn/i.test(status)) continue;
  const due = date(next);
  if (!due) {
    notes.push(`${id}: no next-review date`);
    continue;
  }
  const delta = days(due, TODAY);
  if (delta < 0) overdue.push(`${id} review overdue by ${-delta} days (was due ${next})`);
}

// --- nonconformities ----------------------------------------------------------------------
const ncRows = rows(read('docs/qms/nonconformities.md')).filter((cells) => /^NC-\d/.test(cells[0]));
const openNCs = ncRows.filter((cells) => {
  const closed = cells[cells.length - 1];
  return !closed || closed === '—' || closed === '-';
});

// --- risks --------------------------------------------------------------------------------
const riskRows = rows(read('docs/qms/risks.md')).filter((cells) => /^R-\d/.test(cells[0]));
const staleRisks = riskRows.filter((cells) => {
  const last = date(cells[cells.length - 1]);
  return !last || days(TODAY, last) > 180;
});

// --- audit --------------------------------------------------------------------------------
const auditText = read('docs/qms/registers/audit-programme.md');
const nextAuditMatch = auditText.match(/Next scheduled audit:\s*(\d{4}-\d{2}-\d{2})/);
const nextAudit = nextAuditMatch ? date(nextAuditMatch[1]) : null;
if (nextAudit && days(TODAY, nextAudit) > 0) {
  overdue.push(`internal audit overdue since ${nextAuditMatch[1]}`);
}

// --- audit → management review ordering ---------------------------------------------------
const reviewMatch = read('docs/qms/PR-06-review.md').match(/Next management review:\s*([^\n]+)/);
const reviewDates = reviewMatch
  ? [...reviewMatch[1].matchAll(/\d{4}-\d{2}-\d{2}/g)].map((match) => date(match[0]))
  : [];
for (const cells of rows(auditText).filter((row) => /^A-\d{4}-\d{2}/.test(row[0]))) {
  const planned = date(cells[1]);
  if (!planned) {
    notes.push(`${cells[0]}: no planned date`);
    continue;
  }
  if (!reviewDates.some((review) => review && review > planned)) {
    overdue.push(`${cells[0]} (${cells[1]}) has no management review after it`);
  }
}

// --- report -------------------------------------------------------------------------------
console.log('QMS status — samuraibike\n');
console.log(`Documents in REG-04: ${registerRows.length}`);
console.log(`Nonconformities: ${ncRows.length} total, ${openNCs.length} open`);
console.log(`Risks: ${riskRows.length} total, ${staleRisks.length} not reviewed in 180 days`);
console.log(`Next internal audit: ${nextAuditMatch ? nextAuditMatch[1] : 'not scheduled'}`);
console.log(`Next management review: ${reviewMatch ? reviewMatch[1] : 'not scheduled'}`);
console.log('');

if (overdue.length) {
  console.log(`OVERDUE (${overdue.length}):`);
  for (const item of overdue) console.log(`  ✗ ${item}`);
} else {
  console.log('No document or audit reviews overdue.');
}

if (openNCs.length) {
  console.log(`\nOpen nonconformities:`);
  for (const cells of openNCs) console.log(`  ${cells[0]} [${cells[2]}] ${cells[3] ?? ''} — ${cells[4] ?? ''}`);
}

if (staleRisks.length) {
  console.log(`\nRisks due for review:`);
  for (const cells of staleRisks) console.log(`  ${cells[0]} ${cells[1]}`);
}

if (notes.length) {
  console.log(`\nNotes:`);
  for (const note of notes) console.log(`  · ${note}`);
}

process.exit(STRICT && (overdue.length || openNCs.length) ? 1 : 0);
