import { defineConfig } from 'astro/config';
import { promises as fs } from 'node:fs';
import path from 'node:path';
import { dump as dumpYaml, load as loadYaml } from 'js-yaml';

/**
 * The site is static, so there is no production write API. This middleware exists only in
 * `astro dev` and lets the local /admin editor read and write the real content files.
 *
 * POST /api/admin/save  { collection, id, frontmatter, body, removed? }
 * GET  /api/admin/page?collection=bases&id=puli
 *
 * Only the exposed frontmatter keys are rewritten; untouched YAML blocks (map, photo, profile…)
 * stay byte-for-byte as they were. The public site never gets these routes, and the build hook
 * below removes /admin and /studio from dist.
 */
const EDITABLE = new Set(['bases', 'routes']);

const KEY_LINE = /^([A-Za-z_$][\w$-]*):/;

function readFrontmatter(text) {
  const match = text.match(/^---\r?\n([\s\S]*?)\r?\n---\r?\n?/);
  if (!match) throw new Error('The file has no frontmatter.');
  return { yaml: match[1], body: text.slice(match[0].length) };
}

/** js-yaml turns unquoted ISO dates into Date objects; the browser needs plain strings. */
function plainDates(value) {
  if (value instanceof Date) return value.toISOString().slice(0, 10);
  if (Array.isArray(value)) return value.map(plainDates);
  if (value && typeof value === 'object') {
    return Object.fromEntries(Object.entries(value).map(([key, item]) => [key, plainDates(item)]));
  }
  return value;
}

function dumpKey(key, value) {
  return dumpYaml({ [key]: value }, { lineWidth: -1, noRefs: true }).replace(/\n$/, '');
}

/**
 * Rewrites only the requested top-level keys, keeping every other YAML block verbatim.
 * Returns the new frontmatter text (without the --- fences).
 */
function patchFrontmatter(yamlText, oldData, newData, removed = []) {
  const lines = yamlText.split(/\r?\n/);

  const keyRange = (key) => {
    const start = lines.findIndex((line) => KEY_LINE.test(line) && line.startsWith(`${key}:`));
    if (start === -1) return null;
    let end = start + 1;
    while (end < lines.length && !KEY_LINE.test(lines[end])) end += 1;
    return { start, end };
  };

  for (const key of removed) {
    const range = keyRange(key);
    if (range) lines.splice(range.start, range.end - range.start);
  }

  for (const [key, value] of Object.entries(newData)) {
    if (JSON.stringify(oldData[key]) === JSON.stringify(value)) continue;
    const block = dumpKey(key, value).split('\n');
    const range = keyRange(key);
    if (range) lines.splice(range.start, range.end - range.start, ...block);
    else lines.push(...block);
  }

  return lines.join('\n').replace(/\n+$/, '');
}

function json(res, statusCode, payload) {
  res.statusCode = statusCode;
  res.setHeader('content-type', 'application/json');
  res.end(JSON.stringify(payload));
}

function tooLarge(res, error) {
  json(res, 400, { ok: false, error: error instanceof Error ? error.message : 'Save failed.' });
}

function contentAdmin() {
  return {
    name: 'samuraibike-content-admin',
    apply: 'serve',
    configureServer(server) {
      server.middlewares.use('/api/admin', (req, res, next) => {
        const url = new URL(req.url ?? '/', 'http://localhost');
        const contentRoot = path.resolve(process.cwd(), 'src/content');

        const fileFor = (collection, id) => {
          if (!EDITABLE.has(collection)) throw new Error('Unknown collection.');
          if (!/^[a-z0-9][a-z0-9-]{0,80}$/.test(id)) throw new Error('Invalid page id.');
          const root = path.join(contentRoot, collection);
          const file = path.join(root, `${id}.md`);
          if (!file.startsWith(`${root}${path.sep}`)) throw new Error('Invalid path.');
          return file;
        };

        if (req.method === 'GET' && url.pathname === '/page') {
          const collection = String(url.searchParams.get('collection') ?? '');
          const id = String(url.searchParams.get('id') ?? '');
          (async () => {
            const file = fileFor(collection, id);
            const text = await fs.readFile(file, 'utf8');
            const { yaml, body } = readFrontmatter(text);
            const data = loadYaml(yaml);
            json(res, 200, { ok: true, collection, id, data: plainDates(data), body });
          })().catch((error) => tooLarge(res, error));
          return;
        }

        if (req.method === 'POST' && url.pathname === '/save') {
          const chunks = [];
          req.on('data', (chunk) => chunks.push(chunk));
          req.on('error', () => json(res, 400, { ok: false, error: 'Could not read the request.' }));
          req.on('end', () => {
            (async () => {
              const raw = Buffer.concat(chunks).toString('utf8');
              if (raw.length > 600_000) throw new Error('Request is too large.');
              const body = JSON.parse(raw);
              const collection = String(body.collection ?? '');
              const id = String(body.id ?? '');
              const frontmatter = body.frontmatter;
              const markdown = String(body.body ?? '');
              const removed = Array.isArray(body.removed)
                ? body.removed.filter((key) => typeof key === 'string')
                : [];

              if (!frontmatter || typeof frontmatter !== 'object' || Array.isArray(frontmatter)) {
                throw new Error('Frontmatter must be an object.');
              }
              if (!String(frontmatter.title ?? '').trim()) throw new Error('A title is required.');
              if (markdown.length > 400_000) throw new Error('Body is too large.');

              const file = fileFor(collection, id);
              const current = readFrontmatter(await fs.readFile(file, 'utf8'));
              const oldData = plainDates(loadYaml(current.yaml));
              const nextData = plainDates(frontmatter);
              const nextYaml = patchFrontmatter(current.yaml, oldData, nextData, removed);

              const check = loadYaml(nextYaml);
              if (!check || typeof check !== 'object' || Array.isArray(check)) {
                throw new Error('The frontmatter did not serialise to a YAML mapping.');
              }

              const text = `---\n${nextYaml}\n---\n\n${markdown.trim()}\n`;
              await fs.writeFile(file, text, 'utf8');
              json(res, 200, {
                ok: true,
                collection,
                id,
                file: `src/content/${collection}/${id}.md`,
                bytes: Buffer.byteLength(text),
              });
            })().catch((error) => tooLarge(res, error));
          });
          return;
        }

        next();
      });
    },
  };
}

/** Keep the local editor out of the published static output. */
function dropAdminFromBuild() {
  return {
    name: 'samuraibike-drop-admin',
    hooks: {
      'astro:build:done': async ({ dir }) => {
        await Promise.all(
          ['admin', 'studio'].map((page) =>
            fs.rm(new URL(`${page}/`, dir), { recursive: true, force: true })
          )
        );
      },
    },
  };
}

// TODO: confirm the production domain before launch.
export default defineConfig({
  site: 'https://samuraibike.com',
  build: {
    inlineStylesheets: 'auto',
  },
  markdown: {
    shikiConfig: { theme: 'github-light' },
  },
  vite: {
    plugins: [contentAdmin()],
  },
  integrations: [dropAdminFromBuild()],
});
