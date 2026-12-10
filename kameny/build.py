#!/usr/bin/env python3
"""Mikroweb Kameny zmizelých v Liberci -> dist/kameny-zmizelych/

Data:   kameny/data.json (sestav_data.py), kameny/transporty.json
Vzhled: návrh na plátně „Kameny zmizelých – návrh webu“ (PT Serif + Lato, žlutá Lilie #f2c94c, červená loga #FF6A3D)
Spuštění: python3 kameny/build.py --out dist/kameny-zmizelych
Prostředí: PRODUCTION=1 -> indexace + sitemap.xml (jinak noindex),
           HEAD_SNIPPET / BODY_SNIPPET -> GTM a cookie lišta (lilie/head.html, lilie/body.html)
"""
import argparse, html, json, os, re, shutil, unicodedata
from datetime import date

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://memoriaeloci.cz'
BASE = '/kameny-zmizelych/'
ORG = SITE + '/#organization'
import hashlib
VER = {f: hashlib.md5(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f), 'rb').read()).hexdigest()[:8] for f in ('style.css', 'app.js')}  # cache-busting
NAME = 'Kameny zmizelých v Liberci'
PROD = os.environ.get('PRODUCTION') == '1'
YT_ROZHLAS = '-WHjSK5xux0'

e = lambda s: html.escape(str(s), quote=True)
AC = ' aria-current="page"'
LZ = ' loading="lazy" decoding="async"'
U = lambda p='': BASE + p
A = lambda p='': SITE + BASE + p


def norm(s):
    s = unicodedata.normalize('NFD', s)
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()


def surname(n):
    return n.split()[-1]


def osob(n):
    return f"{n} {'osoba' if n == 1 else ('osoby' if 1 < n < 5 else 'osob')}"


def kamenu(n):
    return f"{n} {'kámen' if n == 1 else ('kameny' if 1 < n < 5 else 'kamenů')}"


def snippet(var):
    p = os.environ.get(var)
    return open(p, encoding='utf-8').read() if p and os.path.exists(p) else ''


LOGO = open(os.path.join(ROOT, 'static', 'memoriae-loci.svg'), encoding='utf-8').read() if os.path.exists(os.path.join(ROOT, 'static', 'memoriae-loci.svg')) else ''


def logo(cls, color=None):
    svg = re.sub(r'<\?xml[^>]*>', '', LOGO).strip()
    if color: svg = svg.replace('#FF6A3D', color)
    return svg.replace('<svg ', f'<svg class="{cls}" aria-hidden="true" focusable="false" ', 1)


NAV = [('o-stolpersteinech/', 'O Stolpersteinech'), ('mista/', 'Místa a příběhy'), ('prispet/', 'Přispět')]
HUB = ('mista/', 'jmena/', 'transporty/')


def page(path, title, desc, body, graph=(), crumbs=None, extra_head='', og_image=None):
    url = A(path)
    cur = 'mista/' if (path in HUB or path.count('/') == 1 and path not in dict(NAV) and path) else path
    nav = ''.join(f'<a href="{U(p)}"{AC if p == cur else ""}>{t}</a>' for p, t in NAV)
    nav += '<a href="https://memoriaeloci.cz/kontakt/">Kontakt <span aria-hidden="true">↗</span></a>'
    bc = [('Memoriae Loci', SITE + '/'), ('Kameny zmizelých', A())] + (crumbs or [])
    g = [{'@type': 'WebSite', '@id': A() + '#web', 'url': A(), 'name': NAME, 'alternateName': ['Stolpersteine Liberec', 'Stolpersteine Reichenberg'],
          'inLanguage': 'cs', 'publisher': {'@id': ORG}},
         {'@type': 'BreadcrumbList', '@id': url + '#breadcrumbs', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(bc)]}]
    g += list(graph)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': g}, ensure_ascii=False).replace('</', '<\\/')
    og = f'<meta property="og:image" content="{SITE}{U(og_image)}">' if og_image else ''
    return f'''<!DOCTYPE html>
<html lang="cs">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
{'' if PROD else '<meta name="robots" content="noindex, follow">'}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="cs_CZ">
<meta property="og:url" content="{url}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">{og}
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#1a2238">
<link rel="icon" href="{U('memoriae-loci.svg')}" type="image/svg+xml">
<link rel="preload" href="{U('fonts/pt-serif-latin-700-normal.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{U('style.css')}?v={VER['style.css']}">
{extra_head}
<script type="application/ld+json">{ld}</script>
{snippet('HEAD_SNIPPET')}
</head>
<body>
<a class="skip" href="#obsah">Přeskočit na obsah</a>
<div class="mlbar"><div class="mlbar__in">
<a class="mlbar__logo" href="/">Memoriae Loci</a>
<details class="mlbar__dd"><summary>Projekty</summary><ul><li><a href="{U()}" aria-current="page">Kameny zmizelých</a></li><li><a href="/ve-jmenu-lilie/">Ve jménu lilie</a></li><li><a href="/projekty/liberecke-pribehy/">Liberecké příběhy</a></li><li><a href="/projekty/zapomenuta-mista-liberec/">Zapomenutá místa</a></li><li class="mlbar__all"><a href="/projekty/">Všechny projekty</a></li></ul></details>
</div></div>
<header class="hdr"><div class="wrap hdr__in">
<a class="brand" href="{U()}">{logo('brand__logo')}<span><b>Kameny zmizelých</b><small>Stolpersteine v Liberci</small></span></a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
<nav class="nav" id="nav" aria-label="Hlavní menu">{nav}</nav>
</div></header>
<main id="obsah">
{body}
</main>
{FOOTER}
<script src="{U('app.js')}?v={VER['app.js']}" defer></script>
{snippet('BODY_SNIPPET')}
</body>
</html>
'''


FOOTER = f'''<footer class="ftr"><div class="ftr__in">
<div class="ftr__cols">
<div><h2 class="ftr__h">O Liberci</h2><p class="ftr__small">Liberec byl založený ve 14. století jako malá vesnice řemeslníků a obchodníků a postupně se díky textilnímu průmyslu stal prosperujícím městem. V průběhu 19. století se vyvinul v průmyslové centrum Rakousko-Uherska. Osudové změny však přišly ve 20. století po druhé světové válce. I přes to všechno si Liberec udržel svůj jedinečný charakter.</p></div>
<div><p class="ftr__org">Memoriae Loci, z.ú. {{LOGO_W}}</p><p class="ftr__small">Právní forma: Zapsaný ústav<br>IČO: 21168415<br><a href="mailto:lukas.koula@memoriaeloci.cz">lukas.koula@memoriaeloci.cz</a><br>U 257/KSUL Krajský soud v Ústí nad Labem<br>Č. účtu: 384868895/0600</p></div>
<div><h2 class="ftr__h">Důležité odkazy</h2><ul class="ftr__links">
<li><a href="/nase-vize/">Naše vize</a></li><li><a href="/probehle-akce/">Proběhlé akce</a></li>
<li><a href="/zasady-ochrany-osobnich-udaju/">Zásady ochrany osobních údajů</a></li><li><a href="/zasady-cookies/">Zásady cookies</a></li>
<li><button type="button" data-cc-open>Nastavení cookies</button></li>
<li><a href="https://or.justice.cz/ias/ui/vypis-sl-firma?subjektId=1228147" rel="noopener">Zápis v OR</a></li>
<li><a href="https://or.justice.cz/ias/ui/vypis-sl-firma?subjektId=1228147" rel="noopener">Výroční zprávy</a></li>
<li><a href="/podporte-nas/">Možnost podpory projektu</a></li></ul></div>
</div>
<p class="ftr__bottom">Tvořeno s láskou k historii | Memoriae Loci, z.ú. {date.today().year} © Všechna práva vyhrazena | <a href="https://lukaskoula.com/liberec/">Lukáš Koula</a></p>
</div></footer>'''

SUPPORT = f'''<section class="support" aria-labelledby="podpora">
<p class="kicker">Podpořte projekt</p>
<h2 id="podpora">Pomozte pokládat další kameny</h2>
<p>Každý příspěvek pomáhá rozšiřovat tyto památníky, které připomínají hrůzy holocaustu a pronásledování. Společně můžeme zajistit, aby jména nevinných obětí nezmizela z paměti.</p>
<a class="btn btn--wide" href="{U('prispet/')}">Přispět</a>
</section>'''

SEARCH_SVG = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20 16.5 16.5"/></svg>'


def hub_head(cur, kicker, h1, lead, ph, label, info, crumb):
    tabs = ''.join(f'<a href="{U(p)}"{AC if p == cur else ""}>{t}</a>' for p, t in [('mista/', 'Místa'), ('jmena/', 'Jména A–Z'), ('transporty/', 'Transporty')])
    return f'''<section class="phead"><div class="wrap">
<p class="crumbs"><a href="{U()}">Kameny zmizelých</a> › {crumb}</p>
<p class="kicker">{kicker}</p><h1>{h1}</h1><p class="lead">{lead}</p>
<form class="search" role="search" data-search>
<label for="hledat">{label}</label>
<div class="search__box">{SEARCH_SVG}<input id="hledat" type="search" placeholder="{ph}" autocomplete="off"></div>
<p class="search__info" data-search-info aria-live="polite">{info}</p>
</form>
<nav class="tabs" aria-label="Rozcestník">{tabs}</nav>
</div></section>
<p class="empty wrap" data-search-empty hidden>Nic jsme nenašli. Zkuste jen část jména nebo název ulice.</p>'''


def img_tag(im, alt, cls='', sizes='100vw', lazy=True):
    if not im: return ''
    return (f'<img class="{cls}" src="{U(im["src"])}" width="{im["w"]}" height="{im["h"]}" alt="{e(alt)}"'
            f'{LZ if lazy else ""}>')


def video(vid, title):
    return (f'<div class="video" data-yt="{e(vid)}"><button type="button" class="video__play">'
            f'<span class="video__icon" aria-hidden="true"></span><span>Přehrát video<small>{e(title)} · YouTube</small></span></button></div>')


def build(out):
    D = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
    TR = json.load(open(os.path.join(ROOT, 'transporty.json'), encoding='utf-8'))
    streets = sorted(D['streets'], key=lambda s: norm(s['title']))
    people = [(p, s) for s in streets for p in s['persons']]
    announced = [(n, s) for s in streets for n in s.get('announced', [])]
    n_people = len(people); n_places = sum(1 for s in streets if s['persons'])
    SP = json.load(open(os.path.join(ROOT, 'soupis.json'), encoding='utf-8'))['places']
    extras = [x for x in SP if not x['existing']]
    ext = {x['slug']: x for x in SP if x['existing']}
    n_all = n_people + sum(len(x['persons']) for x in SP)
    n_allp = len(streets) + len(extras)
    def enames(s): return [q['name'] for q in ext.get(s['slug'], {}).get('persons', [])]
    T, PT = TR['transporty'], TR['osoby']

    os.makedirs(out, exist_ok=True)
    shutil.copytree(os.path.join(ROOT, 'static'), out, dirs_exist_ok=True, ignore=shutil.ignore_patterns('roboto-*', 'LICENSE-Roboto*', 'favicon.svg'))
    shutil.copy(os.path.join(ROOT, 'style.css'), out)
    shutil.copy(os.path.join(ROOT, 'app.js'), out)
    global FOOTER
    FOOTER = FOOTER.replace('{LOGO_W}', logo('ftr__logo', '#ffffff'))
    pages = {}

    def pin_points(ss):
        pts = []
        for s in ss:
            groups = {}
            for p in s['persons']:
                groups.setdefault(tuple(p['coords']), []).append(p['name'])
            if enames(s) and s.get('coords'):
                groups.setdefault(tuple(s['coords']), []).extend(enames(s))
            for c, names in groups.items():
                pts.append({'lat': c[0], 'lng': c[1], 'title': s['title'], 'addr': s['addr'], 'names': names,
                            'href': U(s['slug'] + '/'), 'img': U(s['photo']['src']) if s.get('photo') else '',
                            'count': kamenu(len(names)), 'btn': 'Číst příběhy' if s['persons'] else 'Zobrazit místo'})
        return pts

    def extra_points():
        return [{'lat': x['coords'][0], 'lng': x['coords'][1], 'title': x['addr'], 'addr': 'položeno ' + ', '.join(x['years']) if x['years'] else 'Liberec',
                 'names': [q['name'] for q in x['persons']], 'href': U('mista/') + '#m-' + x['slug'], 'img': '',
                 'count': kamenu(len(x['persons'])), 'btn': 'Zobrazit kameny'} for x in extras if x.get('coords')]

    SRCL = [('kehila-liberec', 'Židovská obec Liberec'), ('visitliberec', 'Visit Liberec (město Liberec)'), ('cs.wikipedia', 'Wikipedie'),
            ('de.wikipedia', 'Wikipedie (německá)'), ('vets.cz', 'Spolek pro VPM'), ('rozhlas.cz', 'Český rozhlas'), ('kraj-lbc', 'Liberecký kraj'),
            ('liberec.cz', 'Město Liberec'), ('stolpersteinecz', 'Stolpersteine CZ')]
    KEH = 'https://www.kehila-liberec.cz/NEW/pyStolpensteine.aspx'
    VL = 'https://www.visitliberec.eu/turisticke-cile/socharske-objekty/?view=min&cat=zajimavosti_a_cile&detail=23528'
    def srcs_of(x):
        out = []
        for q in x['persons']:
            for u_ in ([KEH] if q['year'] != '2026' else []) + q['sources'] + [VL]:
                if u_ not in out: out.append(u_)
        lab = lambda u_: next((l for k, l in SRCL if k in u_), u_.split('/')[2])
        seen, res = set(), []
        for u_ in out:
            if lab(u_) in seen: continue
            seen.add(lab(u_)); res.append(f'<a href="{e(u_)}" rel="noopener">{e(lab(u_))}</a>')
        return ', '.join(res)

    def stones_ul(x):
        li = ''
        for q in x['persons']:
            meta = (f' · položen {q["year"]}' if q['year'] else '')
            foto = f' · <a href="{e(q["photo"])}" rel="noopener">foto kamene</a>' if q.get('photo') else ''
            txt = f'<span class="mini__txt">{e(q["text"])}</span>' if q.get('text') else ''
            li += f'<li><b>{e(q["name"])}</b><span class="mini__meta">{meta}{foto}</span>{txt}</li>'
        return f'<ul class="mini__list">{li}</ul><p class="mini__src">Zdroje: {srcs_of(x)}</p>'

    def mini(x):
        yrs = ', '.join(x['years'])
        return (f'<article class="mini" id="m-{x["slug"]}" data-item data-text="{e(norm(x["addr"] + " " + " ".join(q["name"] for q in x["persons"])))}">'
                f'<p class="card__tag">{kamenu(len(x["persons"]))}{" · položeno " + yrs if yrs else ""} · příběh připravujeme</p>'
                f'<h3>{(chr(60) + "a href=" + chr(34) + U(x["slug"] + "/") + chr(34) + chr(62) + e(x["addr"]) + "</a>") if x["existing"] else e(x["addr"])}</h3>{stones_ul(x)}</article>')

    def mapbox(pts, h, cls=''):
        return f'<div class="map {cls}" style="height:{h}px" data-points="{e(json.dumps(pts, ensure_ascii=False))}" role="region" aria-label="Mapa Kamenů zmizelých v Liberci"></div>'

    def card(s):
        nl = [p['name'] for p in s['persons']] + enames(s)
        names = ', '.join(nl)
        cnt = kamenu(len(nl)) + ('' if s['persons'] else ' · příběh připravujeme')
        ph = s.get('photo_sm') or s.get('photo')
        pic = img_tag(ph, f'Kameny zmizelých – {s["title"]}, Liberec', 'card__img') if ph else '<div class="card__img card__img--none">Fotografie zatím chybí</div>'
        return (f'<article class="card" data-item data-text="{e(norm(s["title"] + " " + s["addr"] + " " + names))}">{pic}'
                f'<p class="card__tag">{cnt}</p><h3><a href="{U(s["slug"] + "/")}">{e(s["title"])}</a></h3>'
                f'<p class="card__addr">{e(s["addr"])}</p><p class="card__names">{e(names)}</p>'
                f'<a class="btn btn--y btn--sm" href="{U(s["slug"] + "/")}" aria-label="{"Číst příběhy" if s["persons"] else "Zobrazit místo"} – {e(s["title"])}">{"Číst příběhy" if s["persons"] else "Zobrazit místo"}</a></article>')

    def place_node(s):
        n = {'@type': 'LandmarksOrHistoricalBuildings', '@id': A(s['slug'] + '/') + '#misto', 'name': f'Kameny zmizelých – {s["addr"]}, Liberec',
             'address': {'@type': 'PostalAddress', 'streetAddress': s['addr'], 'addressLocality': 'Liberec', 'addressCountry': 'CZ'},
             'url': A(s['slug'] + '/')}
        if s.get('coords') and not s.get('approx'):
            n['geo'] = {'@type': 'GeoCoordinates', 'latitude': s['coords'][0], 'longitude': s['coords'][1]}
        if s.get('photo'): n['image'] = SITE + U(s['photo']['src'])
        return n

    # ------------------------------------------------------------------ úvod
    feat = [s for s in streets if s['persons']][:9]
    hero_pts = pin_points(streets) + extra_points()
    home = f'''<section class="hero"><div class="wrap hero__in">
<div><p class="kicker">Stolpersteine · paměť místa</p><h1>Kameny zmizelých v Liberci</h1>
<p class="lead">Stolpersteine, pro které se vžil český název Kameny zmizelých, se dají doslova přeložit jako „kameny, o které je třeba klopýtnout“. V Liberci (německy Reichenberg) jich podle Židovské obce Liberec leželo k srpnu 2026 už 88 a v roce 2026 přibyly další. Kameny pokládá Židovská obec Liberec, Katedra historie TUL a další partneři – my je mapujeme a soupis všech míst držíme na jednom místě.</p>
<a class="btn" href="{U('mista/')}">Kde kameny najdete</a>
<span class="rule" aria-hidden="true"></span>
<p class="small">Malé mosazné desky v chodníku před domy, kde oběti nacismu naposledy svobodně žily.</p>
<a class="btn btn--y" href="{U('o-stolpersteinech/')}">O Stolpersteinech</a></div>
<div class="hero__media"><div class="frame"><img src="{U('img/liberec-mir-narodum.webp')}" srcset="{U('img/liberec-mir-narodum-sm.webp')} 800w, {U('img/liberec-mir-narodum.webp')} 1400w" sizes="(min-width: 980px) 560px, 100vw" width="1400" height="931" alt="Nápis „Mír národům celého světa“ na fasádě domu v centru Liberce" fetchpriority="high"></div><p class="caption">Nápis „Mír národům celého světa“ na fasádě domu v centru Liberce</p></div>
</div></section>
<section class="dark"><img class="dark__bg" src="{U(streets[[s["slug"] for s in streets].index("bendlova-ulice")]["photo"]["src"])}" alt="" aria-hidden="true" loading="lazy">
<div class="wrap dark__in"><div class="dark__box" aria-hidden="true"></div>
<div class="dark__txt"><p class="kicker kicker--light">Paměť místa</p><h2>Jména, která nezmizí</h2>
<ul class="checks"><li>Mapujeme všech {n_allp} míst v ulicích Liberce, další doplňujeme</li><li>{n_all} jmen v rejstříku, u {n_people} z nich už s životním příběhem</li><li>Poloha každého místa na mapě, fotografie kamenů a zdroje</li><li>Životní data, transporty a osudy rodin</li></ul>
<a class="btn btn--y" href="{U('mista/')}">Mapa všech míst</a></div></div></section>
<section class="sec" id="ulice"><div class="wrap"><h2 class="sec__t">Příběhy podle ulic</h2>
<div class="grid">{''.join(card(s) for s in feat)}</div>
<p class="center"><a class="btn" href="{U('mista/')}">Zobrazit všechna místa</a></p></div></section>
{SUPPORT}'''
    pages[''] = page('', f'{NAME} – mapa a příběhy obětí | Stolpersteine',
        'Kameny zmizelých (Stolpersteine) v Liberci: mapa míst, příběhy obětí nacismu, fotografie kamenů, transporty a rejstřík jmen.',
        home, [{'@type': 'CollectionPage', '@id': A() + '#page', 'url': A(), 'name': NAME, 'inLanguage': 'cs', 'isPartOf': {'@id': A() + '#web'},
                'about': {'@type': 'Thing', 'name': 'Stolpersteine', 'sameAs': 'https://cs.wikipedia.org/wiki/Stolpersteine'},
                'spatialCoverage': {'@type': 'City', 'name': 'Liberec', 'alternateName': 'Reichenberg', 'sameAs': 'https://cs.wikipedia.org/wiki/Liberec'},
                'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': A(s['slug'] + '/'), 'name': s['title']} for i, s in enumerate(streets)]}}],
        og_image=streets[0]['photo']['src'] if streets[0].get('photo') else None)

    # ------------------------------------------------------------------ místa
    mista = hub_head('mista/', 'Stolpersteine v Liberci', 'Místa a příběhy', f'Na mapě najdete všechna místa v Liberci, kde Kameny zmizelých leží. U {n_places} z nich si přečtete příběhy lidí, které připomínají; u ostatních uvádíme jména, rok pokládky a zdroje a příběhy postupně doplňujeme.',
                     'Např. Steiner nebo Bendlova', 'Hledat jméno nebo ulici', f'{n_allp} míst, {n_all} jmen', 'Místa a příběhy')
    mista += f'''<section class="sec sec--tight"><div class="wrap">{mapbox(hero_pts, 520)}<p class="caption">Klikněte na špendlík – otevře se karta místa s fotografií a odkazem na příběhy.</p>
<div class="ptabs" role="tablist" aria-label="Seznam míst">
<button type="button" role="tab" id="tab-pribehy" aria-controls="pribehy" aria-selected="true">Místa s příběhem <span>{n_places}</span></button>
<button type="button" role="tab" id="tab-dalsi-mista" aria-controls="dalsi-mista" aria-selected="false" tabindex="-1">Další místa <span>{n_allp - n_places}</span></button></div>
<div class="ptab" id="pribehy" role="tabpanel" aria-labelledby="tab-pribehy"><div class="grid grid--list" data-list>{''.join(card(s) for s in streets if s['persons'])}</div></div>
<div class="ptab" id="dalsi-mista" role="tabpanel" aria-labelledby="tab-dalsi-mista" hidden>
<p class="sec__lead">Příběhy lidí z těchto míst připravujeme. Jména a adresy uvádíme podle soupisu Židovské obce Liberec (88 kamenů k srpnu 2026) a přehledu města Liberec, který uvádí i rok pokládky; pokládky z roku 2026 zatím jen podle přehledu města.</p>
<div class="minis" data-list>{''.join(mini(x) for x in sorted(extras + [ext[s['slug']] for s in streets if not s['persons'] and s['slug'] in ext], key=lambda x: norm(x['addr'])))}</div></div></div></section>{SUPPORT}'''
    pages['mista/'] = page('mista/', 'Mapa Kamenů zmizelých v Liberci – místa a příběhy',
        'Mapa míst v Liberci, kde leží Kameny zmizelých (Stolpersteine): adresy, fotografie kamenů a jména obětí nacismu.',
        mista, [{'@type': 'CollectionPage', '@id': A('mista/') + '#page', 'url': A('mista/'), 'name': 'Místa a příběhy', 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs',
                 'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': place_node(s)} for i, s in enumerate(streets)]
                    + [{'@type': 'ListItem', 'position': len(streets) + i + 1, 'item': {'@type': 'LandmarksOrHistoricalBuildings', '@id': A('mista/') + '#m-' + x['slug'],
                        'name': f'Kameny zmizelých – {x["addr"]}, Liberec', 'url': A('mista/') + '#m-' + x['slug'],
                        'address': {'@type': 'PostalAddress', 'streetAddress': x['addr'], 'addressLocality': 'Liberec', 'addressCountry': 'CZ'},
                        **({'geo': {'@type': 'GeoCoordinates', 'latitude': x['coords'][0], 'longitude': x['coords'][1]}} if x.get('coords') and not x.get('approx') else {})}}
                       for i, x in enumerate(extras)]}}],
        crumbs=[('Místa a příběhy', A('mista/'))])

    # ------------------------------------------------------------------ detail místa
    for s in streets:
        path = s['slug'] + '/'
        blocks, persons_ld = [], []
        for p in s['persons']:
            codes = PT.get(p['name'], [])
            tr = ''.join(f'<li><b>{c}</b> · {T[c][0]} · {T[c][1]} → {T[c][2]}</li>' for c in codes)
            trh = f'<div class="osoba__tr"><h3>Transporty</h3><ul>{tr}</ul></div>' if tr else (f'<p class="osoba__note">{e(TR["poznamky"][p["name"]])}</p>' if p['name'] in TR['poznamky'] else '')
            src = ''.join(f'<p class="osoba__src">{e(x)}</p>' for x in p.get('sources_note', []))
            fig = (f'<figure class="osoba__img">{img_tag(p["image"], "Kámen zmizelých – " + p["name"])}<figcaption>Kámen zmizelých: {e(p["name"])}</figcaption></figure>' if p.get('image') else '')
            maps = f'https://www.google.com/maps/search/?api=1&query={p["coords"][0]},{p["coords"][1]}'
            txt = ''.join(f'<p>{e(t)}</p>' for t in p['text'])
            blocks.append(f'<section class="osoba" id="{p["id"]}"><h2>{e(p["name"])}</h2><div class="osoba__in">{fig}<div class="osoba__txt">{txt}{src}{trh}'
                          f'<p><a class="btn btn--y btn--sm" href="{maps}" rel="noopener">Podívat se v mapách</a></p></div></div></section>')
            persons_ld.append({'@type': 'Person', '@id': A(path) + '#' + p['id'], 'name': p['name'], 'url': A(path) + '#' + p['id'],
                               **({'image': SITE + U(p['image']['src'])} if p.get('image') else {})})
        if s['slug'] in ext:
            x = ext[s['slug']]
            h = 'Další kameny na této adrese' if s['persons'] else 'Kameny na této adrese'
            blocks.append(f'<section class="osoba mini mini--in" id="dalsi"><h2>{h}</h2><p>Příběhy připravujeme. Jména a údaje z kamenů uvádíme podle dostupných soupisů.</p>{stones_ul(x)}</section>')
        note = f'<p class="note">{e(s["note"])}</p>' if s.get('note') else ''
        vids = ''.join(video(v['id'], v.get('title') or s['title']) for v in s.get('videos', []))
        side = ''.join(f'<li><a href="{U(x["slug"] + "/")}"{AC if x is s else ""}>{e(x["title"])}</a></li>' for x in streets)
        names = [p['name'] for p in s['persons']] + enames(s)
        fam = []
        for sn in sorted(set(surname(n) for n in names), key=lambda x: (x.endswith('ová'), x)):
            if not any(norm(sn)[:4] == norm(f)[:4] for f in fam): fam.append(sn)
        facts = [('Adresa', s['addr'] + ', Liberec'), ('Počet kamenů', kamenu(len(names))), ('Připomínaní lidé', ', '.join(names))]
        dates = sorted(set(T[c][0] for n in names for c in PT.get(n, [])), key=lambda d: (d.split('. ')[2], int(d.split('. ')[1]), int(d.split('.')[0])))
        if dates: facts.append(('Deportace', f'{dates[0]} – {dates[-1]}' if len(dates) > 1 else dates[0]))
        fbox = '<dl class="facts">' + ''.join(f'<div><dt>{k}</dt><dd>{e(v)}</dd></div>' for k, v in facts) + '</dl>'
        body = f'''<div class="wrap post"><article class="post__main">
<p class="crumbs"><a href="{U()}">Kameny zmizelých</a> › <a href="{U('mista/')}">Místa a příběhy</a> › {e(s['title'])}</p>
<h1>{e(s['title'])}, Liberec</h1>
{fbox}
{img_tag(s['photo'], 'Kameny zmizelých v chodníku – ' + s['addr'] + ', Liberec', 'post__photo', lazy=False) if s.get('photo') else ''}
{mapbox(pin_points([s]), 260)}
{vids}{note}
{''.join(blocks)}
</article>
<aside class="side"><h2>Místa</h2><ul>{side}</ul><a class="btn btn--sm" href="{U('mista/')}">Všechna místa</a></aside></div>
{SUPPORT}'''
        title = (f'{s["title"]} – Kameny zmizelých v Liberci: {", ".join(fam)}' if fam else f'{s["title"]} – Kameny zmizelých v Liberci')
        desc = (f'Kameny zmizelých na adrese {s["addr"]} v Liberci připomínají {", ".join(names)}. Životní příběhy, transporty, fotografie kamenů a mapa.'
                if s['persons'] else f'Kameny zmizelých na adrese {s["addr"]} v Liberci připomínají {", ".join(names)}. Údaje z kamenů, zdroje a mapa.')
        art = {'@type': 'Article', '@id': A(path) + '#article', 'headline': f'Kameny zmizelých – {s["addr"]}, Liberec', 'inLanguage': 'cs',
               'mainEntityOfPage': A(path), 'publisher': {'@id': ORG}, 'about': persons_ld or [{'@type': 'Thing', 'name': 'Stolpersteine'}],
               'contentLocation': place_node(s), 'isPartOf': {'@id': A() + '#web'}}
        if s.get('published'): art['datePublished'] = s['published']
        if s.get('photo'): art['image'] = SITE + U(s['photo']['src'])
        pages[path] = page(path, title, desc, body, [{'@type': 'WebPage', '@id': A(path) + '#page', 'url': A(path), 'name': title, 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs'}, art],
                           crumbs=[('Místa a příběhy', A('mista/')), (s['title'], A(path))], og_image=s['photo']['src'] if s.get('photo') else None)

    # ------------------------------------------------------------------ jména
    allp = [(p['name'], s['addr'], U(s['slug'] + '/') + '#' + p['id'], s, p['id']) for p, s in people]
    allp += [(q['name'], x['addr'] + (' · ' + q['year'] if q['year'] else ''), (U(x['slug'] + '/') + '#dalsi') if x['existing'] else (U('mista/') + '#m-' + x['slug']), None, None) for x in SP for q in x['persons']]
    allp.sort(key=lambda x: (norm(surname(x[0])), norm(x[0])))
    groups = {}
    for it in allp: groups.setdefault(norm(surname(it[0]))[0].upper(), []).append(it)
    letters = ''.join(f'<a href="#pismeno-{k}">{k}</a>' for k in groups)
    gh = ''
    for k, items in groups.items():
        li = ''.join(f'<li data-item data-text="{e(norm(n + " " + ad))}"><a href="{h}">{e(surname(n))} {e(" ".join(n.split()[:-1]))}</a><span>{e(ad)}{"" if pid else " · příběh připravujeme"}</span></li>' for n, ad, h, s, pid in items)
        gh += f'<section class="letter" id="pismeno-{k}" data-group><h2>{k}</h2><ul>{li}</ul></section>'
    jm = hub_head('jmena/', 'Rejstřík jmen', 'Jména A–Z', f'Všichni lidé, které v Liberci připomínají Kameny zmizelých, abecedně podle příjmení. U každého jména najdete místo, kde leží jeho kámen, a u části z nich i životní příběh.',
                  'Např. Steiner, Rosenbach nebo Husova', 'Hledat jméno nebo ulici', f'{len(allp)} jmen', 'Jména A–Z')
    jm += f'<section class="sec sec--tight"><div class="wrap"><nav class="letters" aria-label="Písmena">{letters}</nav><div class="letters__grid" data-list>{gh}</div></div></section>{SUPPORT}'
    pages['jmena/'] = page('jmena/', 'Jména obětí na Kamenech zmizelých v Liberci (A–Z)',
        'Rejstřík jmen obětí nacismu, které v Liberci připomínají Kameny zmizelých (Stolpersteine). Abecedně, s adresou kamene a odkazem na příběh.',
        jm, [{'@type': 'CollectionPage', '@id': A('jmena/') + '#page', 'url': A('jmena/'), 'name': 'Jména A–Z', 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs',
              'mainEntity': {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'item': {'@type': 'Person', '@id': A(s['slug'] + '/') + '#' + pid, 'name': n, 'url': A(s['slug'] + '/') + '#' + pid}} for i, (n, ad, h, s, pid) in enumerate(x for x in allp if x[4])]}}],
        crumbs=[('Jména A–Z', A('jmena/'))])

    # ------------------------------------------------------------------ transporty
    who = {}
    for n, codes in PT.items():
        for c in codes: who.setdefault(c, []).append(n)
    link = {p['name']: U(s['slug'] + '/') + '#' + p['id'] for p, s in people}
    rows = ''
    for c, (d, a, b, cnt) in T.items():
        if c not in who: continue
        ppl = ', '.join(f'<a href="{link[n]}">{e(n)}</a>' if n in link else e(n) for n in who[c])
        rows += (f'<div class="trow" data-item data-text="{e(norm(" ".join([c, d, a, b] + who[c])))}"><span class="trow__code">{e(c)}</span>'
                 f'<div class="trow__date"><b>{d}</b><span>{cnt} osob v transportu</span></div><div class="trow__route">{e(a)} → {e(b)}</div><div class="trow__names">{ppl}</div></div>')
    tr = hub_head('transporty/', 'Deportace libereckých obětí', 'Transporty', f'Kudy vedla cesta lidí, které připomínají liberecké Kameny zmizelých. {len(who)} transportů z let 1941–1944, seřazených podle data.',
                  'Např. Steiner, Bk nebo Treblinka', 'Hledat jméno, transport nebo místo', f'{len(who)} transportů, 1941–1944', 'Transporty')
    tr += f'''<section class="sec sec--tight"><div class="wrap"><div class="tlist" data-list>{rows}</div>
<p class="caption">Hermann Fischler byl deportován z Kolomyje (Polsko) do Dachau. U ohlášených jmen z Údolní a Vítězné ulice údaje o transportu zatím nemáme. Označení a data transportů vycházejí z evidence terezínských transportů.</p></div></section>{SUPPORT}'''
    pages['transporty/'] = page('transporty/', 'Transporty libereckých obětí holocaustu 1941–1944',
        f'Transporty, kterými byli deportováni lidé připomínaní Kameny zmizelých v Liberci: {len(who)} transportů 1941–1944 – Terezín, Lodž, Malý Trostinec, Treblinka, Osvětim.',
        tr, [{'@type': 'WebPage', '@id': A('transporty/') + '#page', 'url': A('transporty/'), 'name': 'Transporty', 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs',
              'about': {'@type': 'Thing', 'name': 'Deportace Židů z protektorátu Čechy a Morava'}}],
        crumbs=[('Transporty', A('transporty/'))])

    # ------------------------------------------------------------------ o stolpersteinech
    FAQ = [
        ('Co jsou Kameny zmizelých?', 'Kameny zmizelých (německy Stolpersteine) jsou betonové kostky o velikosti 10 × 10 cm s mosaznou deskou se jménem a životními daty oběti nacistického pronásledování. Pokládají se do chodníku před dům, kde člověk naposledy svobodně žil.'),
        ('Kdo kameny v Liberci pokládá?', 'Kameny v Liberci pokládá především Židovská obec Liberec, některé ve spolupráci s Katedrou historie Technické univerzity v Liberci a dalšími partnery. Memoriae Loci kameny mapuje, sbírá příběhy lidí, které připomínají, a soupis všech míst drží na jednom místě.'),
        ('Kdo je autorem projektu?', 'Německý umělec Gunter Demnig. První Stolperstein položil před radnici v Kolíně nad Rýnem v prosinci 1992.'),
        ('Kde najdu Kameny zmizelých v Liberci?', f'Podle Židovské obce Liberec leželo v Liberci k srpnu 2026 celkem 88 kamenů a v roce 2026 přibyly další. Všechna místa, která evidujeme (nyní {n_allp} míst a {n_all} jmen), najdete na mapě v sekci Místa a příběhy.'),
        ('Koho kameny připomínají?', 'Většina Stolpersteine připomíná židovské oběti holocaustu. Jsou ale i kameny pro Sinti a Romy, homosexuály, tělesně nebo mentálně postižené, svědky Jehovovy, politické odpůrce a členy odboje.'),
    ]
    faq_html = ''.join(f'<details class="faq"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    about = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="{U()}">Kameny zmizelých</a> › O Stolpersteinech</p>
<p class="kicker">Kameny, o které je třeba klopýtnout</p><h1>O Stolpersteinech</h1>
<p class="lead">Malý památník v chodníku před domem, kde člověk naposledy svobodně žil. Jméno, data a osud – na místě, kolem kterého chodíme každý den.</p></div></section>
<section class="sec sec--tight"><div class="wrap cols2"><div class="prose">
<p>Stolpersteine, pro které se vžil český název Kameny zmizelých, se dají doslova přeložit jako „kameny, o které je třeba klopýtnout“. Jedná se o betonovou dlažební kostku o velikosti 10×10 centimetrů s mosaznou deskou, na které se nachází jméno a životní data obětí nacistického vyhlazování nebo pronásledování.</p>
<p>Tento památník má mimo jiné také připomínat barbarské chování nacistického režimu v Německu, kdy byly v mnoha případech použity náhrobní desky z židovských hřbitovů jako materiál pro stavbu chodníků. Stolpersteine jsou nechráněné vůči přírodním podmínkám i lidskému faktoru. Dnes je na světě položeno více než 100 000 Stolpersteine a jde o největší decentralizovaný památník na světě.</p>
<p>Autorem tohoto konceptu je Gunter Demnig, který zasadil první Stolperstein před radnici v Kolíně nad Rýnem v prosinci 1992. Projekt dal vzniknout myšlence, že by si každá z obětí zasloužila vlastní památník.</p>
<blockquote>„Člověk je zapomenut ve chvíli, kdy je zapomenuto jeho jméno.“<cite>Talmud, citovaný Gunterem Demnigem</cite></blockquote>
<p>Většina Stolpersteine připomíná židovské oběti holocaustu. Jsou zde ale i takové, které připomínají Sinti a Romy, homosexuály, tělesně nebo mentálně postižené, svědky Jehovovy, mormony, lidi tmavé pleti, členy komunistické i sociálně demokratické strany, členy protinacistického odboje, křesťanské opozice, Zednáře a v neposlední řadě také vojáky bojující proti nacismu.</p>
<h2>Časté otázky</h2>{faq_html}
</div><div>{video(YT_ROZHLAS, 'Stolpersteine – Český rozhlas Liberec')}<p class="caption">Zdroj videa: Český rozhlas Liberec – <a href="https://liberec.rozhlas.cz/" rel="noopener">liberec.rozhlas.cz</a></p>
<div class="statbox"><p class="statbox__n">52+</p><p>kamenů v Liberci (stav 11/2021, Český rozhlas)</p><a class="btn btn--y" href="{U('mista/')}">Místa a příběhy</a></div></div></div></section>
{SUPPORT}'''
    pages['o-stolpersteinech/'] = page('o-stolpersteinech/', 'Co jsou Kameny zmizelých (Stolpersteine)? | Liberec',
        'Co jsou Kameny zmizelých (Stolpersteine), kdo je autorem projektu, koho připomínají a kde je najdete v Liberci.',
        about, [{'@type': 'AboutPage', '@id': A('o-stolpersteinech/') + '#page', 'url': A('o-stolpersteinech/'), 'name': 'O Stolpersteinech', 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs',
                 'about': {'@type': 'Thing', 'name': 'Stolpersteine', 'sameAs': 'https://cs.wikipedia.org/wiki/Stolpersteine'}},
                {'@type': 'FAQPage', '@id': A('o-stolpersteinech/') + '#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}],
        crumbs=[('O Stolpersteinech', A('o-stolpersteinech/'))])

    # ------------------------------------------------------------------ přispět
    pr = f'''<section class="phead"><div class="wrap"><p class="crumbs"><a href="{U()}">Kameny zmizelých</a> › Přispět</p>
<p class="kicker">Podpořte Kameny zmizelých</p><h1>Přispět</h1>
<p class="lead">Každý příspěvek pomáhá rozšiřovat tyto památníky, které připomínají hrůzy holocaustu a pronásledování. Společně můžeme zajistit, aby jména nevinných obětí nezmizela z paměti.</p></div></section>
<section class="dark dark--give"><div class="wrap give">
<div><p class="kicker kicker--light">Finanční dar</p><h2>Pomozte pokládat další kameny</h2>
<dl class="acct"><dt>Číslo účtu</dt><dd class="acct__big">384868895/0600</dd><dt>IBAN</dt><dd>CZ84 0600 0000 0003 8486 8895</dd><dt>BIC</dt><dd>AGBACZPP</dd><dt>Příjemce</dt><dd>Memoriae Loci, z. ú.</dd></dl>
<p class="muted">Na vyžádání vystavíme potvrzení o daru.</p><a class="btn btn--y" href="https://memoriaeloci.cz/kontakt/">Potvrzení o daru ↗</a></div>
<figure class="qr"><img src="{U('img/qr-platba.webp')}" width="248" height="248" alt="QR kód pro platbu daru Memoriae Loci"><figcaption>QR platba</figcaption></figure>
</div></section>
<section class="sec"><div class="wrap cols2"><div><h2>Proč to děláme</h2><p>V Československu došlo v prvních poválečných letech k výrazným změnám v oblasti politické, sociální a národnostní. Liberec, před okupací jedno z nejvýznamnějších center českých Němců, se po osvobození výrazně proměnil. Původní obyvatelé zmizeli a s nimi i ti, kteří byli Norimberskými zákony označeni za Židy – cíleně z „paměti“ města. Tento proces „zapomínání“ byl završen po únoru 1948. Cílem projektu je tento deficit napravit.</p></div>
<div><h2>Další cesty podpory</h2><div class="ways">
<article><h3>Partnerství</h3><p>Podpořte naše projekty nebo se na nich podílejte.</p><a href="https://memoriaeloci.cz/kontakt/">Napsat nám ↗</a></article>
<article><h3>Dobrovolnictví</h3><p>Zapojte se do naší práce – rádi vás uvítáme v týmu.</p><a href="https://memoriaeloci.cz/kontakt/">Připojit se ↗</a></article></div></div></div></section>'''
    pages['prispet/'] = page('prispet/', 'Přispějte na Kameny zmizelých v Liberci', 'Podpořte pokládání Kamenů zmizelých v Liberci – číslo účtu, QR platba a potvrzení o daru. Memoriae Loci, z. ú.',
        pr, [{'@type': 'WebPage', '@id': A('prispet/') + '#page', 'url': A('prispet/'), 'name': 'Přispět', 'isPartOf': {'@id': A() + '#web'}, 'inLanguage': 'cs'}],
        crumbs=[('Přispět', A('prispet/'))])

    for path, h in pages.items():
        os.makedirs(os.path.join(out, path), exist_ok=True)
        open(os.path.join(out, path, 'index.html'), 'w', encoding='utf-8').write(h)

    # ------------------------------------------------------------------ přesměrování starých URL (stolpersteine.memoriaeloci.cz/* -> /kameny-zmizelych/*)
    red = {'kde-kameny-najdete/': U('mista/'), 'prispejte-na-stolpersteine/': U('prispet/'), 'kontakt/': 'https://memoriaeloci.cz/kontakt/',
           'category/kameny-zmizelych/': U(), 'category/kameny-zmizelych/page/2/': U(), 'author/lukas/': U(), 'author/lukas/page/2/': U()}
    for s in streets:
        if s.get('published'): red[s['published'].replace('-', '/') + '/' + s['slug'] + '/'] = U(s['slug'] + '/')
    for o, n in red.items():
        os.makedirs(os.path.join(out, o), exist_ok=True)
        full = n if n.startswith('http') else SITE + n
        open(os.path.join(out, o, 'index.html'), 'w', encoding='utf-8').write(
            f'<!DOCTYPE html><html lang="cs"><head><meta charset="utf-8"><title>Přesměrování</title><meta name="robots" content="noindex">'
            f'<link rel="canonical" href="{full}"><meta http-equiv="refresh" content="0; url={n}"></head><body><a href="{n}">Pokračovat</a></body></html>')
    if PROD:
        urls = ''.join(f'<url><loc>{A(p)}</loc></url>' for p in pages)
        open(os.path.join(out, 'sitemap.xml'), 'w').write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    print(f'{len(pages)} stránek, {len(red)} přesměrování, {n_people} příběhů, {n_all} jmen na {n_allp} místech -> {out} ({"ostrý" if PROD else "noindex"})')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='dist/kameny-zmizelych')
    build(ap.parse_args().out)
