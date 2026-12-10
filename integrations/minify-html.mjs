// Po buildu projde vygenerované HTML: odstraní HTML komentáře a zmenší inline skripty a styly.
// CSS, moduly a mezery v HTML minifikuje Astro samo; tohle dočišťuje zbytek. Zdrojáky zůstávají čitelné.
// Stejný kód zmenšuje při deployi i mikroweby sestavené Pythonem (viz .github/workflows/deploy.yml).
import { readdir, readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { join } from 'node:path';
import { transform } from 'esbuild';

// Bloky, ve kterých se komentáře mazat nesmí (jejich obsah není HTML)
const RAW_BLOCKS = /(<script\b[^>]*>[\s\S]*?<\/script>|<style\b[^>]*>[\s\S]*?<\/style>|<pre\b[^>]*>[\s\S]*?<\/pre>|<textarea\b[^>]*>[\s\S]*?<\/textarea>)/gi;
const COMMENT = /<!--(?!\[if\b)[\s\S]*?-->/g;
const INLINE_SCRIPT = /^(<script\b([^>]*)>)([\s\S]*?)(<\/script>)$/i;

async function minifyScript(block) {
  const m = block.match(INLINE_SCRIPT);
  if (!m) return block;
  const [, open, attrs, code, close] = m;
  // jen klasické inline skripty: ne src, ne JSON-LD, ne moduly (ty už minifikoval Vite)
  if (/\bsrc\s*=/.test(attrs) || /\btype\s*=/.test(attrs) || !code.trim()) return block;
  try {
    const out = await transform(code, { minify: true, target: 'es2017', legalComments: 'none' });
    const min = out.code.trim();
    return min && !/<\/script/i.test(min) ? open + min + close : block;
  } catch {
    return block; // při chybě nech původní skript
  }
}

const INLINE_STYLE = /^(<style\b[^>]*>)([\s\S]*?)(<\/style>)$/i;

async function minifyStyle(block) {
  const m = block.match(INLINE_STYLE);
  if (!m || !m[2].trim()) return block;
  try {
    const out = await transform(m[2], { loader: 'css', minify: true, legalComments: 'none' });
    return m[1] + out.code.trim() + m[3];
  } catch {
    return block;
  }
}

async function processHtml(html) {
  const parts = html.split(RAW_BLOCKS);
  const out = await Promise.all(
    parts.map((part, i) => {
      if (i % 2 === 0) return part.replace(COMMENT, '');
      if (/^<script/i.test(part)) return minifyScript(part);
      if (/^<style/i.test(part)) return minifyStyle(part);
      return part;
    }),
  );
  return out.join('');
}

async function* files(dir) {
  for (const entry of await readdir(dir, { withFileTypes: true })) {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) yield* files(path);
    else yield path;
  }
}

/**
 * Zmenší HTML ve složce. S `assets: true` i samostatné .css a .js (mikroweby sestavené mimo Astro);
 * knihovny třetích stran ve složce vendor/ a soubory *.min.* nechává být.
 */
export async function minifyDir(dir, { assets = false } = {}) {
  let before = 0;
  let after = 0;
  for await (const file of files(dir)) {
    const ext = file.slice(file.lastIndexOf('.') + 1);
    const isAsset = assets && (ext === 'css' || ext === 'js') && !/[\\/]vendor[\\/]|\.min\./.test(file);
    if (ext !== 'html' && !isAsset) continue;
    const source = await readFile(file, 'utf8');
    let min = source;
    if (ext === 'html') {
      min = await processHtml(source);
    } else {
      try {
        min = (await transform(source, { loader: ext, minify: true, target: ext === 'js' ? 'es2017' : undefined, legalComments: 'none' })).code;
      } catch {
        min = source; // při chybě nech původní soubor
      }
    }
    before += source.length;
    after += min.length;
    if (min !== source) await writeFile(file, min);
  }
  return { before, after };
}

export default function minifyHtml() {
  return {
    name: 'minify-html',
    hooks: {
      'astro:build:done': async ({ dir, logger }) => {
        const { before, after } = await minifyDir(fileURLToPath(dir));
        logger.info(`HTML ${(before / 1024).toFixed(1)} kB → ${(after / 1024).toFixed(1)} kB`);
      },
    },
  };
}

// Spuštění z příkazové řádky (deploy): node integrations/minify-html.mjs dist/ve-jmenu-lilie dist/kameny-zmizelych
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  for (const dir of process.argv.slice(2)) {
    const { before, after } = await minifyDir(dir, { assets: true });
    console.log(`${dir}: ${(before / 1024).toFixed(1)} kB → ${(after / 1024).toFixed(1)} kB`);
  }
}
