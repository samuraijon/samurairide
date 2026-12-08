#!/usr/bin/env bun
/**
 * REG-20 — source refresh report.
 *
 * The schedule is automatic: every source carries a data grade (A/B/C), and its next review
 * date is computed from the date it was last read. The fetching is still a human job; this
 * report is the monthly worklist and exits non-zero if anything is overdue.
 *
 * Usage:
 *   bun run qms:refresh
 */
import { ALL_SOURCES, GRADE_MONTHS } from '../src/data/sources.ts';

const TODAY = new Date();
const TODAY_ISO = TODAY.toISOString().slice(0, 10);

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

const rows = ALL_SOURCES.filter((source) => !source.retired)
  .map((source) => {
    const months = GRADE_MONTHS[source.grade] ?? null;
    const due = months === null ? null : addMonths(source.accessed, months);
    const daysLeft =
      due === null
        ? null
        : Math.ceil((new Date(`${due}T00:00:00Z`) - TODAY) / 86_400_000);
    return { source, months, due, daysLeft };
  })
  .sort((a, b) => String(a.due).localeCompare(String(b.due)));

const overdue = rows.filter((row) => row.daysLeft !== null && row.daysLeft < 0);
const dueSoon = rows.filter(
  (row) => row.daysLeft !== null && row.daysLeft >= 0 && row.daysLeft <= 30
);

console.log(`Source refresh — samuraibike (REG-20)`);
console.log(`Today ${TODAY_ISO} · A monthly · B quarterly · C annually\n`);
console.log(
  'ID      Grade  Cadence  Last read   Next due    Left   Status   Source'
);
for (const { source, months, due, daysLeft } of rows) {
  const status =
    daysLeft === null ? 'NO DATE' : daysLeft < 0 ? 'OVERDUE' : daysLeft <= 30 ? 'DUE SOON' : 'ok';
  const cadence = months === null ? '?' : `${months} mo`;
  const left = daysLeft === null ? '—' : `${daysLeft} d`;
  console.log(
    `${source.id.padEnd(7)} ${String(source.grade ?? '?').padEnd(6)} ${cadence.padEnd(8)} ${source.accessed.padEnd(11)} ${String(due ?? '—').padEnd(11)} ${left.padEnd(6)} ${status.padEnd(8)} ${source.title}`
  );
}

console.log(`\n${rows.length} entries · ${overdue.length} overdue · ${dueSoon.length} due within 30 days.`);
console.log(
  'Monthly discovery sweep: search for new official catalogues, open datasets and route files;'
);
console.log(
  'log candidates, decisions and new questions in docs/qms/registers/refresh.md before adding a source.'
);

process.exitCode = overdue.length ? 1 : 0;
