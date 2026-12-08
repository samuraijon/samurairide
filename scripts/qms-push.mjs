#!/usr/bin/env bun
/**
 * The push step (D-021, REG-21).
 *
 * Every iteration ends in a commit, and every commit is published here. This is deliberately not
 * a `git push` alias: it reads what the remote branch points at, pushes `HEAD` only when there is
 * a delta, reads the branch back, and writes the ledger row only when the two agree. A push that
 * fails, or that cannot be read back, publishes nothing to the ledger and exits 1 — the register
 * can never claim a push that did not happen. No SHA is ever written from anything but a read.
 *
 * Two cases, both settled from inside this sandbox:
 *
 *   (a) The remote tip already equals `git rev-parse HEAD`. The iteration is closed: the command
 *       verifies the commit and its tree, writes the REG-21 row with the observed remote SHA and
 *       tree, publishes that ledger commit, and exits 0.
 *   (b) There is a delta. The command pushes it, reads it back, and records it the same way. If
 *       the push is refused, it writes nothing, exits 1, and names the mechanism that can move
 *       the bytes instead — the Actions relay (`.github/workflows/qms-relay.yml`).
 *
 * A credential is never stored in this repository. Two forms are supported, neither of them a
 * file in the tree:
 *
 *   - an environment token (`GITHUB_TOKEN`, or `GH_TOKEN`/`GITHUB_PAT`), handed to git through a
 *     throwaway credential helper so it stays out of `.git/config`, out of argv and out of the log;
 *   - an SSH key in the machine's `~/.ssh`, used when the remote is an `ssh://`/`git@` URL or when
 *     `~/.ssh/config` maps `github.com` to it. This is what makes the command work with no secret
 *     from the owner at all: the key is a repository-scoped deploy key, held outside the repo.
 *
 * Reads fall back to the public GitHub API when git cannot reach the remote. For a private
 * repository an unauthenticated read is refused with HTTP 404 `Not Found`; that refusal is quoted
 * verbatim and the step exits 1 rather than guessing.
 *
 * Usage:
 *   bun run qms:push             # close the iteration: verify, push if needed, record
 *   bun run qms:push --check     # report readiness and exit without pushing or writing
 *
 * Environment:
 *   GITHUB_TOKEN   optional fine-grained token with Contents: read and write
 *   QMS_REMOTE     remote name (default: origin)
 *   QMS_BRANCH     remote branch (default: main)
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { execFileSync } from 'node:child_process';

const REMOTE = process.env.QMS_REMOTE || 'origin';
const BRANCH = process.env.QMS_BRANCH || 'main';
const LEDGER = 'docs/qms/registers/pushes.md';
const checkOnly = process.argv.includes('--check') || process.argv.includes('--dry-run');
const token = (process.env.GITHUB_TOKEN || process.env.GH_TOKEN || process.env.GITHUB_PAT || '').trim();
const REMOTE_REF = `refs/heads/${BRANCH}`;
const FOOTER = 'Generated with Codebuff 🤖\nCo-Authored-By: Codebuff <noreply@codebuff.com>';

const fail = (message) => {
  console.error(`qms:push — ${message}`);
  process.exit(1);
};

function git(args, { allowFailure = false } = {}) {
  const run = gitCapture(args);
  if (!run.ok && !allowFailure) throw new Error(run.err || `git ${args.join(' ')} failed`);
  return run.ok ? run.out : null;
}

function gitCapture(args) {
  try {
    const out = execFileSync('git', args, { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim();
    return { ok: true, out, err: '' };
  } catch (error) {
    return {
      ok: false,
      out: String(error.stdout ?? '').trim(),
      err: [String(error.stderr ?? '').trim(), String(error.message ?? '').trim()].filter(Boolean).join('\n'),
    };
  }
}

/** Authenticate with GITHUB_TOKEN without writing it to config, argv or the log. */
function withCredential(args) {
  if (!token) return args;
  const helper = '!f() { echo username=x-access-token; echo "password=$GITHUB_TOKEN"; }; f';
  return ['-c', 'credential.helper=', '-c', `credential.helper=${helper}`, ...args];
}

/** owner/repo from either an https or an ssh remote URL. */
function ownerRepo(remoteUrl) {
  const match = /github\.com[:/]([^/]+)\/([^/]+?)(?:\.git)?$/.exec(remoteUrl);
  return match ? { owner: match[1], repo: match[2] } : null;
}

async function api(path) {
  const response = await fetch(`https://api.github.com${path}`, {
    headers: {
      accept: 'application/vnd.github+json',
      'user-agent': 'samuraibike-qms-push',
      ...(token ? { authorization: `Bearer ${token}` } : {}),
    },
  });
  const body = await response.text();
  return { status: response.status, body };
}

const url = git(['remote', 'get-url', REMOTE], { allowFailure: true });
if (!url) fail(`no "${REMOTE}" remote. Add one first:\n  git remote add ${REMOTE} <url>`);

const head = git(['rev-parse', 'HEAD']);
const short = git(['rev-parse', '--short', 'HEAD']);
const localTree = git(['rev-parse', 'HEAD^{tree}']);

if (git(['status', '--porcelain'])) {
  fail('the working tree has uncommitted changes — commit them first (D-019)');
}

/**
 * What the remote branch points at, observed now: the SHA, and the tree when the API supplied it.
 * Throws with the quoted evidence when the remote cannot be read.
 */
async function readRemote() {
  const viaGit = gitCapture(withCredential(['ls-remote', REMOTE, REMOTE_REF]));
  if (viaGit.ok && viaGit.out) {
    const sha = viaGit.out.split(/\s+/)[0];
    const tree = git(['rev-parse', `${sha}^{tree}`], { allowFailure: true });
    return { sha, tree: tree || null, how: 'git ls-remote' };
  }

  const target = ownerRepo(url);
  if (target) {
    const ref = await api(`/repos/${target.owner}/${target.repo}/git/ref/heads/${BRANCH}`);
    if (ref.status === 200) {
      const sha = JSON.parse(ref.body).object.sha;
      const commit = await api(`/repos/${target.owner}/${target.repo}/git/commits/${sha}`);
      const tree = commit.status === 200 ? JSON.parse(commit.body).tree.sha : null;
      return { sha, tree, how: 'GitHub API GET /git/ref + /git/commits' };
    }
    const detail = `HTTP ${ref.status} from GET /repos/${target.owner}/${target.repo}/git/ref/heads/${BRANCH}\n  body: ${ref.body.replace(/\s+/g, ' ').trim()}`;
    throw new Error(
      `the remote branch could not be read, so nothing is recorded.\n  ${detail}\n` +
        `  git ls-remote: ${(viaGit.err || '(no output)').replace(/\n/g, '\n  ')}`
    );
  }
  throw new Error(`the remote branch could not be read, so nothing is recorded.\n  git ls-remote: ${viaGit.err}`);
}

let remote;
try {
  remote = await readRemote();
} catch (error) {
  fail(error.message);
}

const closureOnly = (() => {
  const parent = git(['rev-parse', 'HEAD^'], { allowFailure: true });
  if (!parent) return false;
  const names = (git(['diff', '--name-only', parent, 'HEAD'], { allowFailure: true }) || '').split('\n').filter(Boolean);
  return names.length === 1 && names[0] === LEDGER;
})();

if (checkOnly) {
  console.log('qms:push — readiness\n');
  console.log(`  remote       ${REMOTE} → ${url}`);
  console.log(`  branch       ${BRANCH}`);
  console.log(`  local HEAD   ${short}`);
  console.log(`  local tree   ${localTree}`);
  console.log(`  remote tip   ${remote.sha.slice(0, 7)} (${remote.how})`);
  console.log(`  remote tree  ${remote.tree ? remote.tree.slice(0, 7) : 'not reported'}`);
  console.log(`  ahead        ${remote.sha === head ? '0 (iteration already closed)' : 'there is a delta to push'}`);
  console.log(`  credential   ${token ? 'token from the environment' : 'none in the environment — git uses the machine key (SSH)'}`);
  console.log(`  ledger       ${LEDGER}`);
  console.log(`\n  status       ${remote.sha === head ? 'closed — re-running records nothing' : 'ready to push'}`);
  process.exit(0);
}

// --- case (a): the remote already carries this commit ---------------------------------------
if (remote.sha === head) {
  const tree = remote.tree || localTree;
  if (tree !== localTree) {
    fail(`remote ${BRANCH} is at ${head} but its tree ${tree} is not local ${localTree} — not recording`);
  }
  console.log(`Remote ${REMOTE}/${BRANCH} already carries ${head} (${remote.how}).`);
  console.log(`  commit tree ${tree} = local HEAD^{tree} — every path, blob and mode is identical.`);

  if (closureOnly) {
    console.log('  the commit on top only writes the ledger, so this push is already recorded — nothing to add.');
  } else if (readFileSync(LEDGER, 'utf8').includes(head.slice(0, 7))) {
    console.log(`  ${short} already has a row in ${LEDGER} — nothing to add.`);
  } else {
    record({ before: remote.sha, tree, how: remote.how, alreadyPublished: true });
  }

  console.log(`\nIteration closed: ${REMOTE}/${BRANCH} = ${head}, tree ${tree}.`);
  process.exit(0);
}

// --- case (b): a real delta ------------------------------------------------------------------
const ahead = git(['rev-list', '--count', `${remote.sha}..${head}`], { allowFailure: true }) ?? 'some';
const beforeSha = remote.sha;
console.log(`Remote ${REMOTE}/${BRANCH} is at ${beforeSha.slice(0, 7)}; local HEAD is ${short} (${ahead} ahead).`);

const push = gitCapture(withCredential(['push', REMOTE, `HEAD:${REMOTE_REF}`]));
if (!push.ok) {
  fail(
    `push failed — nothing was published and nothing was recorded.\n${push.err}\n\n` +
      'This machine has no credential that the remote accepts. The mechanism that can move these\n' +
      'bytes is the Actions relay: `.github/workflows/qms-relay.yml` on branch `qms-publish`,\n' +
      'which downloads a bundle this workspace produced and pushes it with its own token\n' +
      '(REG-21 §1 rule 6, §4). A token in the environment (`GITHUB_TOKEN`, Contents: read and write)\n' +
      'or a repo-scoped deploy key in `~/.ssh` is the other route; neither is stored in the repository.'
  );
}

remote = await (async () => {
  try {
    return await readRemote();
  } catch (error) {
    fail(`the push reported success but the branch could not be read back — not recording.\n${error.message}`);
  }
})();

if (remote.sha !== head) {
  fail(`remote ${BRANCH} is at ${remote.sha}, local HEAD is ${head} — not recording the push`);
}

record({ before: beforeSha, tree: remote.tree || localTree, how: remote.how, alreadyPublished: false });
console.log(`\nClosed: ${REMOTE}/${BRANCH} = ${git(['rev-parse', 'HEAD'])}.`);

/**
 * Append a row to the §3 ledger table, not to the end of the file: the register's history is a
 * table, and a row written after §5 would be evidence filed in the wrong drawer.
 */
function insertRow(row) {
  const lines = readFileSync(LEDGER, 'utf8').split('\n');
  const start = lines.findIndex((line) => /^## 3\./.test(line));
  if (start === -1) throw new Error(`§3 not found in ${LEDGER}`);
  let last = -1;
  for (let i = start + 1; i < lines.length; i += 1) {
    if (/^## /.test(lines[i])) break;
    if (lines[i].startsWith('|')) last = i;
  }
  if (last === -1) throw new Error(`§3 table not found in ${LEDGER}`);
  lines.splice(last + 1, 0, row);
  writeFileSync(LEDGER, lines.join('\n'));
}

/**
 * Write the row, commit it as the ledger commit, publish that commit too, and verify it.
 * `before` is the tip this row's push started from; `alreadyPublished` means the row records a
 * verification of a commit that was already on the branch when this command started.
 */
function record({ before, tree, how, alreadyPublished }) {
  const at = new Date().toISOString().replace(/\.\d+Z$/, 'Z');
  const result = alreadyPublished
    ? `**verified — \`qms:push\`.** \`${REMOTE}/${BRANCH}\` was read with ${how} and already carried this commit; commit tree \`${tree}\` = local \`HEAD^{tree}\`. Recorded without pushing.`
    : `**verified — \`qms:push\`.** Pushed to \`${REMOTE}/${BRANCH}\` and read back with ${how}: remote tip \`${git(['rev-parse', 'HEAD'])}\` = local \`git rev-parse HEAD\`; commit tree \`${tree}\` = local \`HEAD^{tree}\`.`;
  const beforeCell = before ? `\`${before.slice(0, 7)}\`` : '—';
  insertRow(`| ${at} | \`${short}\` | \`${url}\` | \`${BRANCH}\` | ${beforeCell} | ${result} |`);
  console.log(`  row written to ${LEDGER} §3`);

  git(['add', LEDGER]);
  git(['commit', '-m', `Record the verified push of ${short} to ${REMOTE}/${BRANCH}\n\n${result}\n\n${FOOTER}`]);
  const ledgerHead = git(['rev-parse', 'HEAD']);

  const pushLedger = gitCapture(withCredential(['push', REMOTE, `HEAD:${REMOTE_REF}`]));
  if (!pushLedger.ok) {
    fail(
      `${short} is published, but the ledger commit ${ledgerHead.slice(0, 7)} is not — ${pushLedger.err}\n` +
        'Nothing was invented: the row exists locally and is not yet on the branch. Publish it with the\n' +
        'Actions relay, then run this again to verify.'
    );
  }
  const tip = gitCapture(withCredential(['ls-remote', REMOTE, REMOTE_REF]));
  const tipSha = tip.ok ? tip.out.split(/\s+/)[0] : null;
  if (tipSha !== ledgerHead) {
    fail(`the ledger commit ${ledgerHead.slice(0, 7)} could not be verified on ${REMOTE}/${BRANCH} (saw ${tipSha ?? 'nothing'})`);
  }
  console.log(`  ledger commit ${ledgerHead.slice(0, 7)} published and verified on ${REMOTE}/${BRANCH}`);
}
