import { defineConfig } from 'astro/config';

export default defineConfig({
  // La compression CSS réécrit « animation-timeline » sous une forme que Chrome ignore : elle reste coupée.
  vite: { build: { cssMinify: false } },
  site: 'https://rivollia.com',
  trailingSlash: 'ignore',
  build: { format: 'file', assets: 'fichiers', inlineStylesheets: 'never' },
  devToolbar: { enabled: false },
});
