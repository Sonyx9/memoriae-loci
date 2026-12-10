/**
 * Sitemap index – hlavní web a mikroweby (Ve jménu lilie, Kameny zmizelých mají vlastní sitemap.xml)
 */
const SITE = 'https://memoriaeloci.cz';
const SITEMAPS = ['/sitemap.xml', '/sitemap-images.xml', '/ve-jmenu-lilie/sitemap.xml', '/kameny-zmizelych/sitemap.xml'];

export async function GET() {
  const now = new Date().toISOString().slice(0, 10);
  const entries = SITEMAPS.map((path) => `  <sitemap>
    <loc>${SITE}${path}</loc>
    <lastmod>${now}</lastmod>
  </sitemap>`).join('\n');

  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${entries}
</sitemapindex>`;

  return new Response(xml, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
}
