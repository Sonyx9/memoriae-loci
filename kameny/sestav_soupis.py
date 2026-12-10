"""Ze soupisu (Hermes CSV, ověřeno proti kehila-liberec.cz) sestaví soupis.json:
kameny, které na webu ještě nemají příběh. Spuštění: python3 sestav_soupis.py zdroje/soupis_2026-12-10.csv zdroje/geo_soupis.json"""
import csv, json, re, sys, unicodedata as u, os
ROOT = os.path.dirname(os.path.abspath(__file__))
def norm(s): return ''.join(c for c in u.normalize('NFKD', s.lower()) if not u.combining(c))
def key(name):
    s = re.sub(r'\b(mudr|judr|dr)\.?\s*', '', norm(name)); w = s.split()
    return (w[0][:4], re.sub('ova$', '', w[-1])[:6])
def slug(s): return re.sub(r'[^a-z0-9]+', '-', norm(s)).strip('-')
def street(a): return norm(re.sub(r'^tř\.\s*', '', a)).replace('nam.', 'namesti').replace('ul.', '').split(' 1')[0] if False else norm(re.sub(r'^tř\.\s*', '', a))
def parts(a):
    a = norm(re.sub(r'^tř\.\s*', '', a)).replace('nam.', 'namesti').replace('ul. ', '')
    m = re.match(r'(.*?)\s*([\d/]+)?\s*(\(.*)?$', a.strip()); st = re.sub(r'\s+', ' ', m.group(1)).strip()
    return st, set(re.findall(r'\d+', m.group(2) or ''))
# Sloučení duplicit, které soupis obsahuje dvakrát
MERGE = {'Otto Friedrich Goltz': 'Otto Goltz', 'Hugo Kaiser-Mandelbaum': None}
APPROX = {'Náchodská 7', 'nám. Dr. E. Beneše 23', 'nám. Dr. E. Beneše'}  # poloha jen na ulici/náměstí
SRC26 = 'Přehled Kamenů zmizelých na portálu města Visit Liberec (rok 2026)'
D = json.load(open(os.path.join(ROOT, 'data.json'), encoding='utf-8'))
ours = {key(p['name']): s['slug'] for s in D['streets'] for p in s['persons']}
geo = json.load(open(sys.argv[2], encoding='utf-8')) if len(sys.argv) > 2 else {}
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig'), delimiter=';'))
places = {}
for r in rows:
    name = (r['jmeno'] + ' ' + r['prijmeni']).strip()
    if name in MERGE and MERGE[name]: continue
    if key(name) in ours: continue
    addr = re.sub(r'^tř\.\s*', '', r['adresa_ulice_cp']).replace('ul. ', '').strip()
    addr = {'Sokolovské nám. 9': 'Sokolovské nám. 304/9', 'nám. Dr. E. Beneše': 'nám. Dr. E. Beneše'}.get(addr, addr)
    st, num = parts(addr)
    match = next((s['slug'] for s in D['streets'] if parts(s['addr'].split(' a ')[0])[0] == st and num and num & set(re.findall(r'\d+', s['addr']))), None)
    pk = match or slug(addr)
    pl = places.setdefault(pk, {'slug': pk, 'addr': addr, 'existing': bool(match), 'persons': []})
    rok = r['datum_polozeni'][:4] or None
    srcs = [x for x in (r['zdroj_1_url'], r['zdroj_2_url']) if x and 'visitliberec' not in x]
    lat, lng = r['gps_lat'], r['gps_lng']
    if pl.get('coords') is None and lat and lng: pl['coords'] = [float(lat), float(lng)]
    pl['persons'].append({'name': 'Hugo Kaiser-Mandelbaum' if name == 'Hugo Kaiser-Mandelbaum' else name, 'year': rok,
                          'text': re.sub(r'(\D)(\d)', r'\1\2', re.sub(r'ZAVRAŽDĚN(\d)', r'ZAVRAŽDĚN \1', r['text_na_kameni'])).strip() or None,
                          'photo': r['foto_url'] or None, 'sources': srcs, 'only_city': rok == '2026' and not r['foto_url']})
for pl in places.values():
    if not pl.get('coords') and pl['addr'] in geo: pl['coords'] = geo[pl['addr']]
    if pl['addr'] in APPROX: pl['approx'] = True
    yrs = sorted({p['year'] for p in pl['persons'] if p['year']}); pl['years'] = yrs
    pl['title'] = re.sub(r'\s*[\d/]+$', '', pl['addr'])
out = sorted(places.values(), key=lambda p: norm(p['addr']))
json.dump({'zdroj': 'Soupis Hermes 2026-12-10, ověřeno proti kehila-liberec.cz (88 kamenů k 8/2026) a Visit Liberec', 'places': out},
          open(os.path.join(ROOT, 'soupis.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(out), 'míst,', sum(len(p['persons']) for p in out), 'osob')
for p in out: print(('+' if p['existing'] else ' '), p['slug'], '|', p['addr'], '|', p.get('coords'), '|', [x['name'] for x in p['persons']])
