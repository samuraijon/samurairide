#!/usr/bin/env bun
/**
 * The push step (D-021, REG-21).
 *
 * Every iteration ends in a commit, and every commit is published here. This is deliberately not
 * a `git push` alias: it pushes HEAD to the remote branch, asks the remote what that branch now
 * points at, and writes the ledger row only when the two agree. A push that fails, or that cannot
 * be read back, publishes nothing to the ledger and exits 1 — the register can never claim a push
 * that did not happen.
 *
 * A credential is never stored in this repository. When GITHUB_TOKEN is set, the token is handed
 * to git through a throwaway credential helper, so it stays out of .git/config, out of argv and
 * out of the log. Without it, git falls back to whatever credential helper or SSH key the machine
 * already has.
 *
 * Publishing is git over HTTPS and nothing else. The GitHub object API can create blobs, trees and
 * commits, but their content travels in the request body, so a tree this size is published by a
 * git transfer rather than by API calls (measured 8 December 2026: 340 files, 13.66 MB — REG-21
 * §4, REG-12).
 *
 * Usage:
 *   bun run qms:push             # push HEAD, verify it, record it
 *   bun run qms:push --check     # report readiness and exit without pushing
 *
 * Environment:
 *   GITHUB_TOKEN   optional fine-grained token with Contents: read and write
 *                  (GH_TOKEN and GITHUB_PAT are accepted as aliases, so whichever name the
 *                  environment offers is used; nothing is ever written to disk)
 *   QMS_REMOTE     remote name (default: origin)
 *   QMS_BRANCH     remote branch (default: main)
 */
import { appendFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const REMOTE = process.env.QMS_REMOTE || 'origin';
const BRANCH = process.env.QMS_BRANCH || 'main';
const LEDGER = 'docs/qms/registers/pushes.md';
const checkOnly = process.argv.includes('--check') || process.argv.includes('--dry-run');
const token = (process.env.GITHUB_TOKEN || process.env.GH_TOKEN || process.env.GITHUB_PAT || '').trim();
const REMOTE_REF = `refs/heads/${BRANCH}`;

const fail = (message) => {
  console.error(`qms:push — ${message}`);
  process.exit(1);
};

function git(args, { allowFailure = false } = {}) {
  try {
    return execFileSync('git', args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
  } catch (error) {
    if (allowFailure) return null;
    throw new Error(String(error.stderr ?? '').trim() || `git ${args.join(' ')} failed`);
  }
}

/** Authenticate with GITHUB_TOKEN without writing it to config, argv or the log. */
function withCredential(args) {
  if (!token) return args;
  const helper = '!f() { echo username=x-access-token; echo "password=$GITHUB_TOKEN"; }; f';
  return ['-c', 'credential.helper=', '-c', `credential.helper=${helper}`, ...args];
}

const url = git(['remote', 'get-url', REMOTE], { allowFailure: true });
if (!url) fail(`no "${REMOTE}" remote. Add one first:\n  git remote add ${REMOTE} <url>`);

const head = git(['rev-parse', 'HEAD']);
const short = git(['rev-parse', '--short', 'HEAD']);

if (git(['status', '--porcelain'])) {
  fail('the working tree has uncommitted changes — commit them first (D-019)');
}

/** The SHA the remote branch points at, or null when it cannot be read. */
function remoteTip() {
  const out = git(withCredential(['ls-remote', REMOTE, REMOTE_REF]), { allowFailure: true });
  if (!out) return null;
  return out.split(/\s+/)[0] || null;
}

const before = remoteTip();
const ahead = before ? git(['rev-list', '--count', `${before}..${head}`], { allowFailure: true }) : null;

if (checkOnly) {
  console.log('qms:push — readiness\n');
  console.log(`  remote       ${REMOTE} → ${url}`);
  console.log(`  branch       ${BRANCH}`);
  console.log(`  local HEAD   ${short}`);
  console.log(`  remote tip   ${before ? before.slice(0, 7) : 'unreadable (no credential for this remote)'}`);
  console.log(`  ahead        ${ahead ?? 'unknown'} commit(s)`);
  console.log(`  credential   ${token ? 'token from the environment' : 'none in the environment — git falls back to helpers/SSH'}`);
  console.log(`  ledger       ${LEDGER}`);
  const ready = Boolean(before) && ahead === '0';
  console.log(`\n  status       ${ready ? 'nothing to push' : 'ready to push when a credential is available'}`);
  process.exit(0);
}

// --- push ---------------------------------------------------------------------------------
try {
  git(withCredential(['push', REMOTE, `HEAD:${REMOTE_REF}`]));
} catch (error) {
  fail(
    `push failed — nothing was published and nothing was recorded.\n${error.message}\n\n` +
      'Authentication is the usual cause. Add a fine-grained token with Contents: read and write\n' +
      'under Settings → Project settings → Secrets as GITHUB_TOKEN, then run this again.'
  );
}

const after = remoteTip();
if (!after) {
  fail('the push reported success but the remote branch could not be read back — not recording it');
}
if (after !== head) {
  fail(`remote ${BRANCH} is at ${after}, local HEAD is ${head} — not recording the push`);
}

// --- record -------------------------------------------------------------------------------
const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const row = `| ${at} | \`${short}\` | \`${url}\` | \`${BRANCH}\` | \`${(before ?? '—').slice(0, 7)}\` | verified |\n`;
appendFileSync(LEDGER, row);
console.log(`Pushed ${short} to ${REMOTE}/${BRANCH}; remote tip verified at ${after.slice(0, 7)}.`);

git(['add', LEDGER]);
git([
  'commit',
  '-m',
  `Record the push of ${short} to ${REMOTE}/${BRANCH}\n\nGenerated with Codebuff 🤖\nCo-Authored-By: Codebuff <noreply@codebuff.com>`,
]);

// The ledger entry is part of the record, so it is published too; otherwise the register would
// only ever exist locally.
const ledgerHead = git(['rev-parse', 'HEAD']);
try {
  git(withCredential(['push', REMOTE, `HEAD:${REMOTE_REF}`]));
} catch (error) {
  fail(
    `${short} is published, but the ledger commit is not — ${error.message}\n` +
      `Run this again to publish ${ledgerHead.slice(0, 7)}.`
  );
}
const finalTip = remoteTip();
if (finalTip !== ledgerHead) {
  fail(`the ledger commit ${ledgerHead.slice(0, 7)} could not be verified on ${REMOTE}/${BRANCH}`);
}
console.log(`Recorded in ${LEDGER} and published as ${ledgerHead.slice(0, 7)}.`);
