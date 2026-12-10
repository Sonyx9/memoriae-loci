# Memoriae Loci – web memoriaeloci.cz

Statický web neziskové organizace Memoriae Loci, z.ú. (Liberec). Běží na GitHub Pages.

## Z čeho se web skládá

| Část | Adresa | Zdroj |
|---|---|---|
| Hlavní web | `/` | Astro + Tailwind, složka `src/` |
| Ve jménu lilie | `/ve-jmenu-lilie/` | repo `Sonyx9/skaut-osa` (sestaví se při deployi) |
| Kameny zmizelých | `/kameny-zmizelych/` | `kameny/build.py` v tomto repu |

Společnou hlavičku mikrowebů (měření, souhlas s cookies, lišta Memoriae Loci) drží `lilie/head.html` a `lilie/body.html`.

## Lokální vývoj

```bash
npm install
npm run dev      # http://localhost:4321
npm run build    # výstup v dist/
```

Mikroweb Kameny zmizelých: `python3 kameny/build.py --out dist/kameny-zmizelych`.

## Nasazení

Push do větve `main` spustí `.github/workflows/deploy.yml`: sestaví hlavní web, oba mikroweby a nasadí `dist/` na GitHub Pages.
Po změně v repu `skaut-osa` je potřeba deploy spustit znovu (Actions → Deploy to GitHub Pages → Run workflow).

## Kde co upravit

- **Články:** `src/content/articles/*.md` – návod v `README-ARTICLES.md`
- **Projekty:** `src/lib/projects.ts`
- **Nadcházející akce na úvodu:** `src/lib/events.ts`
- **Proběhlé akce:** `src/lib/pastEvents.ts`
- **Partneři:** `src/components/Partners.astro`
- **Bankovní spojení a QR:** `src/components/SupportCard.astro`
- **Měření a cookies:** `src/layouts/BaseLayout.astro`, `src/components/CookieConsent.astro`

Při buildu se z HTML odstraňují komentáře a zmenšují inline skripty (`integrations/minify-html.mjs`).
