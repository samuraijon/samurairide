import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://samurairide.com',
  output: 'static',
  devToolbar: { enabled: false },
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
