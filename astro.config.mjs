import { defineConfig } from 'astro/config';
import tailwind from '@astrojs/tailwind';
import { rehypeRemoveSectionHeadings } from './src/lib/rehype-remove-section-headings.ts';
import minifyHtml from './integrations/minify-html.mjs';

export default defineConfig({
  site: 'https://memoriaeloci.cz',
  integrations: [tailwind(), minifyHtml()],
  output: 'static',
  redirects: {
    '/projekty/pribehy-mest': '/ve-jmenu-lilie/',
    '/projekty/kameny-zmizelych': '/kameny-zmizelych/',
  },
  build: {
    assets: '_assets'
  },
  markdown: {
    rehypePlugins: [rehypeRemoveSectionHeadings]
  }
});
