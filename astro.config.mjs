import { defineConfig } from 'astro/config';

// GitHub Pages serves a project site under the repository name, not the domain
// root. `base` gives Astro's own URLs and `import.meta.env.BASE_URL` that
// prefix; scripts/pages-base.mjs adds it to the hard-coded links in dist/.
// Keep the two in step if the host or the repository name changes.
const BASE = '/samurairide';

// A preview proxy reaches the dev or preview server under its own hostname.
// Set PREVIEW_ALLOWED_HOSTS to that hostname, or to a comma-separated list;
// it is read per process and never hard-coded here. Without it, Astro keeps
// its default host check.
const previewHosts = (process.env.PREVIEW_ALLOWED_HOSTS ?? '')
  .split(',')
  .map((host) => host.trim())
  .filter(Boolean);

export default defineConfig({
  site: 'https://samuraijon.github.io',
  base: BASE,
  output: 'static',
  devToolbar: { enabled: false },
  ...(previewHosts.length ? { server: { allowedHosts: previewHosts } } : {}),
  build: {
    format: 'directory',
  },
  // The raw data mirror holds 80,000+ files. Watching it exhausts the file
  // watcher limit and kills the dev server, so it stays out of the watcher.
  vite: {
    server: {
      watch: {
        ignored: ['**/data/raw/**'],
      },
    },
  },
});
