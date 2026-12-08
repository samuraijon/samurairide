#!/usr/bin/env bun
/**
 * REG-20 — fetch every active source, record what actually came back, and compare fingerprints.
 *
 * This is the refresh probe, not a crawler. It makes one polite GET per active REG-01 entry,
 * follows redirects, hashes a normalised representation of the response, and writes the result
 * to a state file so the next run can show drift. It never invents a status or a fingerprint:
 * a blocked, dead or failed request is stored as such with no hash.
 *
 * Failure classes are reported, not thrown:
 *   dead       404/410
 *   blocked    401/403/451 (or a site's bot wall)
 *   rate-limited 429
 *   http-error other 4xx/5xx
 *   error      DNS, TLS, timeout or transport failure
 *   moved      final URL differs from the registered URL
 *   changed    normalised fingerprint differs from the stored one
 *   baseline   first time this source has a fingerprint
 *
 * Exit code: 1 when an active source is overdue, dead or unreachable; blocked/rate-limited,
 * moved and changed entries are reported and do not fail the run. A blocked source is a fact
 * about access, not a successful fetch.
 *
 * Usage:
 *   bun run qms:refresh
 *   bun run qms:refresh --summary qms-refresh-summary.md
 *   bun run qms:refresh --state docs/qms/registers/source-refresh-state.json --timeout 30000
 */
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { mkdir, readFile, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { ALL_SOURCES, GRADE_MONTHS, SOURCES } from '../src/data/sources.ts';

const args = process.argv.slice(2);
const valueAfter = (flag) => {
  const index = args.indexOf(flag);
  return index >= 0 ? args[index + 1] : undefined;
};

const statePath = valueAfter('--state') ?? 'docs/qms/registers/source-refresh-state.json';
const summaryPath = valueAfter('--summary');
const timeoutMs = Number(valueAfter('--timeout') ?? 30_000);
const TODAY = new Date();
const TODAY_ISO = TODAY.toISOString().slice(0, 10);
const USER_AGENT =
  'Mozilla/5.0 (compatible; samuraibike-qms/1.0; source refresh; +https://samuraibike.com/about/)';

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

function daysLeft(due) {
  if (!due) return null;
  return Math.ceil((new Date(`${due}T00:00:00Z`) - TODAY) / 86_400_000);
}

function sha256(value) {
  return `sha256:${createHash('sha256').update(value).digest('hex')}`;
}

function normaliseText(text) {
  return text
    .replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style\b[^>]*>[\s\S]*?<\/style>/gi, ' ')
    .replace(/<!--[\s\S]*?-->/g, ' ')
    .replace(/<[^>]+>/g, ' ')
    .replace(/&nbsp;|&#160;/gi, ' ')
    .replace(/&amp;/gi, '&')
    .replace(/&lt;/gi, '<')
    .replace(/&gt;/gi, '>')
    .replace(/&quot;/gi, '"')
    .replace(/&#39;/gi, "'")
    .replace(/&#\d+;/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

/** Hash the human-readable content, not the cache-busting markup around it. */
function fingerprint(contentType, buffer) {
  const type = (contentType ?? '').toLowerCase();
  if (type.includes('html') || type.includes('xml') || type.startsWith('text/')) {
    const text = normaliseText(buffer.toString('utf8'));
    if (!text) return { fingerprint: null, kind: 'empty-text' };
    return { fingerprint: sha256(`text:${text}`), kind: 'normalised-text' };
  }
  if (type.includes('json')) {
    try {
      const parsed = JSON.parse(buffer.toString('utf8'));
      return { fingerprint: sha256(`json:${JSON.stringify(parsed)}`), kind: 'normalised-json' };
    } catch {
      return { fingerprint: sha256(`bytes:${buffer.toString('base64')}`), kind: 'bytes' };
    }
  }
  return { fingerprint: sha256(`bytes:${buffer.toString('base64')}`), kind: 'bytes' };
}

function readPreviousState() {
  if (!existsSync(statePath)) return { sources: {} };
  try {
    const parsed = JSON.parse(readFileSync(statePath, 'utf8'));
    return parsed && typeof parsed === 'object' ? parsed : { sources: {} };
  } catch (error) {
    console.warn(`Could not read previous state at ${statePath}: ${error.message}`);
    return { sources: {} };
  }
}

function classifyStatus(status) {
  if (status === 401 || status === 403 || status === 451) return 'blocked';
  if (status === 429) return 'rate-limited';
  if (status === 404 || status === 410) return 'dead';
  if (status >= 400) return 'http-error';
  return null;
}

/**
 * Some sites answer 200 with a bot wall. That is blocked access, not content: never hash the
 * rejection page as if it were the source. Kept deliberately narrow and size-bounded to avoid
 * matching a legitimate article that merely says “access denied”.
 */
function isChallengePage(contentType, buffer) {
  if (!(contentType ?? '').toLowerCase().includes('html')) return false;
  if (buffer.length > 50_000) return false;
  const text = buffer.toString('utf8');
  return [
    /request rejected/i,
    /your support id is/i,
    /cf-chl-/i,
    /just a moment\.\.\./i,
    /attention required/i,
    /access denied/i,
    /captcha/i,
  ].some((pattern) => pattern.test(text));
}

async function probe(source, previous) {
  const started = Date.now();
  const base = {
    id: source.id,
    grade: source.grade,
    url: source.url,
    fetchedAt: new Date().toISOString(),
  };

  try {
    const response = await fetch(source.url, {
      redirect: 'follow',
      signal: AbortSignal.timeout(timeoutMs),
      headers: {
        'User-Agent': USER_AGENT,
        Accept: 'text/html,application/xhtml+xml,application/xml;q=0.9,application/pdf,*/*;q=0.8',
      },
    });
    const statusClass = classifyStatus(response.status);
    const finalUrl = response.url || source.url;
    const moved = finalUrl.replace(/\/$/, '') !== source.url.replace(/\/$/, '');
    const contentType = response.headers.get('content-type') ?? '';
    const baseResult = {
      ...base,
      httpStatus: response.status,
      finalUrl,
      redirected: moved,
      contentType,
      durationMs: Date.now() - started,
    };

    if (!response.ok || statusClass) {
      return {
        ...baseResult,
        outcome: statusClass ?? 'http-error',
        failure: `${response.status} ${response.statusText || 'HTTP error'}`,
        fingerprint: null,
        fingerprintKind: null,
        bytes: null,
        previousFingerprint: previous?.fingerprint ?? null,
      };
    }

    const buffer = Buffer.from(await response.arrayBuffer());
    if (isChallengePage(contentType, buffer)) {
      return {
        ...baseResult,
        outcome: 'blocked',
        failure: `HTTP ${response.status} anti-bot/interstitial page (${buffer.length} bytes)`,
        fingerprint: null,
        fingerprintKind: null,
        bytes: buffer.length,
        previousFingerprint: previous?.fingerprint ?? null,
      };
    }
    const hashed = fingerprint(contentType, buffer);
    const previousFingerprint = previous?.fingerprint ?? null;
    let outcome = 'baseline';
    if (previousFingerprint && hashed.fingerprint) {
      outcome = previousFingerprint === hashed.fingerprint ? 'unchanged' : 'changed';
    } else if (moved) {
      outcome = 'moved';
    }
    if (moved && outcome !== 'changed') outcome = 'moved';

    return {
      ...baseResult,
      outcome,
      failure: null,
      fingerprint: hashed.fingerprint,
      fingerprintKind: hashed.kind,
      bytes: buffer.length,
      previousFingerprint,
    };
  } catch (error) {
    const message =
      error?.name === 'TimeoutError'
        ? `timed out after ${Math.round(timeoutMs / 1000)}s`
        : String(error?.cause?.code ?? error?.message ?? error);
    return {
      ...base,
      httpStatus: null,
      finalUrl: null,
      redirected: false,
      contentType: null,
      durationMs: Date.now() - started,
      outcome: 'error',
      failure: message,
      fingerprint: null,
      fingerprintKind: null,
      bytes: null,
      previousFingerprint: previous?.fingerprint ?? null,
    };
  }
}

async function main() {
  const previous = readPreviousState();
  const active = SOURCES;
  const gradeRows = active.map((source) => {
    const months = GRADE_MONTHS[source.grade];
    const due = addMonths(source.accessed, months);
    return { source, months, due, left: daysLeft(due) };
  });

  console.log(`Source refresh probe — samuraibike (REG-20)`);
  console.log(`Today ${TODAY_ISO} · ${active.length} active sources · timeout ${timeoutMs / 1000}s\n`);

  const results = [];
  const queue = [...active];
  const concurrency = 3;
  async function worker() {
    while (queue.length) {
      const source = queue.shift();
      const result = await probe(source, previous.sources?.[source.id]);
      results.push(result);
      console.log(
        `${result.id} ${String(result.outcome).padEnd(12)} ${String(result.httpStatus ?? '—').padEnd(4)} ${result.finalUrl ?? result.url}`
      );
    }
  }
  await Promise.all(Array.from({ length: Math.min(concurrency, active.length) }, worker));
  results.sort((a, b) => a.id.localeCompare(b.id));

  const state = {
    version: 1,
    generatedAt: TODAY.toISOString(),
    probe: 'scripts/refresh-report.mjs',
    userAgent: USER_AGENT,
    sources: Object.fromEntries(results.map((result) => [result.id, result])),
  };
  await mkdir(path.dirname(statePath), { recursive: true });
  await writeFile(statePath, `${JSON.stringify(state, null, 2)}\n`);

  const counts = results.reduce((acc, result) => {
    acc[result.outcome] = (acc[result.outcome] ?? 0) + 1;
    return acc;
  }, {});
  const overdue = gradeRows.filter((row) => row.left !== null && row.left < 0);
  const dueSoon = gradeRows.filter((row) => row.left !== null && row.left >= 0 && row.left <= 30);
  const hardFailures = results.filter((result) => result.outcome === 'dead' || result.outcome === 'error');
  const accessWarnings = results.filter((result) =>
    ['blocked', 'rate-limited', 'http-error', 'moved', 'changed'].includes(result.outcome)
  );

  console.log('\nOutcomes:');
  for (const [outcome, count] of Object.entries(counts).sort()) console.log(`  ${outcome}: ${count}`);
  console.log(
    `\nDue: ${overdue.length} overdue, ${dueSoon.length} within 30 days. Next ${gradeRows
      .filter((row) => row.due)
      .sort((a, b) => a.due.localeCompare(b.due))[0]?.due ?? '—'}.`
  );
  console.log(`State written to ${statePath}`);

  if (accessWarnings.length) {
    console.log('\nReported access or drift warnings (not thrown):');
    for (const result of accessWarnings) {
      const detail = result.failure ?? `${result.httpStatus ?? '—'} ${result.finalUrl ?? ''}`;
      console.log(`  ${result.id} ${result.outcome}: ${detail}`);
      if (process.env.GITHUB_ACTIONS) {
        console.log(`::warning title=${result.id} ${result.outcome}::${result.id} ${detail}`);
      }
    }
  }
  if (hardFailures.length) {
    console.log('\nBlocking source failures:');
    for (const result of hardFailures) {
      console.log(`  ${result.id} ${result.outcome}: ${result.failure ?? 'no detail'}`);
      if (process.env.GITHUB_ACTIONS) {
        console.log(`::error title=${result.id} ${result.outcome}::${result.id} ${result.failure ?? ''}`);
      }
    }
  }
  if (overdue.length) {
    console.log('\nOverdue reviews:');
    for (const row of overdue) {
      console.log(`  ${row.source.id} due ${row.due} (${row.source.grade}, ${row.months} mo)`);
    }
  }

  if (summaryPath) {
    const lines = [];
    lines.push(`# QMS source refresh — ${TODAY_ISO}`);
    lines.push('');
    lines.push(
      `${active.length} active sources probed: ${Object.entries(counts)
        .map(([outcome, count]) => `${outcome} ${count}`)
        .join(', ')}.`
    );
    lines.push('');
    lines.push('| ID | Grade | HTTP | Outcome | Final URL | Fingerprint |');
    lines.push('|---|---|---|---|---|---|');
    for (const result of results) {
      const fingerprint = result.fingerprint ? result.fingerprint.slice(0, 20) : '—';
      lines.push(
        `| ${result.id} | ${result.grade} | ${result.httpStatus ?? '—'} | ${result.outcome} | ${result.finalUrl ?? result.url} | ${fingerprint} |`
      );
    }
    if (accessWarnings.length) {
      lines.push('');
      lines.push('## Warnings — reported, not thrown');
      lines.push('');
      lines.push('| ID | Class | Detail |');
      lines.push('|---|---|---|');
      for (const result of accessWarnings) {
        lines.push(
          `| ${result.id} | ${result.outcome} | ${String(result.failure ?? result.finalUrl ?? '').replaceAll('|', '\\|')} |`
        );
      }
    }
    if (hardFailures.length || overdue.length) {
      lines.push('');
      lines.push('## Blocking');
      lines.push('');
      for (const result of hardFailures) {
        lines.push(`- ${result.id} ${result.outcome}: ${result.failure ?? 'no detail'}`);
      }
      for (const row of overdue) {
        lines.push(`- ${row.source.id} review overdue since ${row.due} (${row.source.grade})`);
      }
    }
    if (dueSoon.length) {
      lines.push('');
      lines.push('## Due within 30 days');
      lines.push('');
      for (const row of dueSoon) {
        lines.push(`- ${row.source.id} ${row.due} (${row.source.grade}) — ${row.source.publisher}`);
      }
    }
    await writeFile(summaryPath, `${lines.join('\n')}\n`);
    console.log(`Summary written to ${summaryPath}`);
  }

  process.exitCode = hardFailures.length || overdue.length ? 1 : 0;
}

await main();
