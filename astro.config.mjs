import { defineConfig } from 'astro/config';

// TODO: confirm the production domain before launch.
export default defineConfig({
  site: 'https://samuraibike.com',
  build: {
    inlineStylesheets: 'auto',
  },
  markdown: {
    shikiConfig: { theme: 'github-light' },
  },
});
