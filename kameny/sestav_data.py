"""Sestaví kameny/data.json (v2): 9 ulic ze starého webu (data_v1.json) + 8 ulic z pamet-liberec.webnode.at.
Fotky z _pamet-liberec/img -> static/img/{slug}/ (webp). Spouští se ručně, výstup se commituje."""
import json, os, re
from PIL import Image, ImageOps
R = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(R, '..', '_pamet-liberec')
v1 = {s['slug']: s for s in json.load(open(os.path.join(R, 'data_v1.json')))['streets']}
geo = json.load(open(os.path.join(P, 'geo.json')))
def txt(page): return [l for l in open(os.path.join(P, 'text', page + '.txt')).read().split('\n')[1:] if l.strip()]
SKIP = re.compile(r'^(Více informací|Soubor (docx|pdf)|DOWNLOAD)')
SRC = re.compile(r'^Tato informace je založena')
def persons_from(page, names):
    """names: [(display_name, start_regex, image, addr)]"""
    out, cur = [], None
    for line in txt(page)[1:]:
        if SKIP.match(line) or re.match(r'^[A-ZÚŽŠČŘ][^,]{0,40}\d+/\d+, Liberec', line) or re.match(r'^náměstí Dr', line):
            continue
        hit = next((n for n in names if re.match(n[1], line)), None)
        if hit and (cur is None or cur['name'] != hit[0]):
            cur = {'name': hit[0], 'text': [], 'sources_note': [], 'image': hit[2], 'addr': hit[3]}; out.append(cur)
        if cur is None: continue
        (cur['sources_note'] if SRC.match(line) else cur['text']).append(line.replace('  ', ' ').replace('Siegried', 'Siegfried'))
    return out
G = lambda a: geo[a][:2]
NEW = [
 dict(slug='gutenbergova', title='Gutenbergova ulice', addr='Gutenbergova 272/5', page='ulice-gutenbergova', photo='ulice-gutenbergova/gutenbergova.jpg', coords=G('Gutenbergova 272/5'),
      names=[('Alois Soudek', r'Alois Soudek', 'ulice-gutenbergova/A_Soudek.JPG', ''), ('Berta Soudková', r'Berta Soudková', 'ulice-gutenbergova/B_Soudková.JPG', '')]),
 dict(slug='holeho', title='Holého ulice', addr='Holého 843/8', page='ulice-holeho', photo='ulice-holeho/holeho.JPG', coords=G('Holého 843/8'),
      names=[('Josefína Ledererová', r'Josefína Ledererová', 'ulice-holeho/J_Ledererová.JPG', '')]),
 dict(slug='na-okruhu', title='Na Okruhu', addr='Na Okruhu 907/13 a 937/15', page='ulice-na-okruhu', photo='ulice-na-okruhu/na okruhu.jpg', coords=G('Na Okruhu 907/13'),
      names=[('Robert Benda', r'Robert Benda', 'ulice-na-okruhu/Robert_Benda.JPG', 'Na Okruhu 907/13'), ('Else Bendová', r'Else Bendová', 'ulice-na-okruhu/Else_Bendová.JPG', 'Na Okruhu 907/13'),
             ('Paul Fischl', r'Paul Fischl', 'ulice-na-okruhu/Paul_Fischl.JPG', 'Na Okruhu 937/15'), ('Gertrude Fischlová', r'Gertrude Fischlová', 'ulice-na-okruhu/Gertrude_Fischl.JPG', 'Na Okruhu 937/15'),
             ('Liese Fischlová', r'Liese Fischlová', 'ulice-na-okruhu/Liese_Fischl.JPG', 'Na Okruhu 937/15')],
      coords_by={'Na Okruhu 937/15': G('Na Okruhu 937/15')}),
 dict(slug='u-vody', title='U Vody', addr='U Vody 4 (dům byl zbořen)', page='ulice-u-vody', photo='ulice-u-vody/u vody.jpg', coords=G('U Vody 4'), approx=True,
      names=[('Tila Lieberová', r'Tila Lieberová', 'ulice-u-vody/Tila_Lieberová.JPG', ''), ('Josef Fischler', r'Josef Fischler', 'ulice-u-vody/Josef Fischler.JPG', ''),
             ('Hermann Fischler', r'Hermann Fischler', 'ulice-u-vody/Hermann Fischler.JPG', ''), ('Hana Fischlerová', r'Hana Fischlerová', 'ulice-u-vody/Hana Fischlerová.JPG', '')]),
 dict(slug='udolni', title='Údolní ulice', addr='Údolní 903/7', page='ulice-udolni', photo=None, coords=G('Údolní 903/7'), status='nejasne',
      names=[], announced=['Elise Perlmannová', 'Gertrude Erika Perlmannová', 'Hans Peter Perlmann']),
 dict(slug='vitezna', title='Vítězná ulice', addr='Vítězná 731/22', page='ulice-vitezna', photo=None, coords=G('Vítězná 731/22'), status='nejasne',
      names=[], announced=['Wilhelm Schur']),
 dict(slug='zakopnicka', title='Zákopnická ulice', addr='Zákopnická 360/13', page='ulice-zakopnicka', photo='ulice-zakopnicka/zákopnická.jpg', coords=G('Zákopnická 360/13'),
      names=[('Fritz Taussig', r'Fritz Taussig', 'ulice-zakopnicka/Fritz Taussig.JPG', ''), ('Marie Taussigová', r'Marie Taussigová', 'ulice-zakopnicka/Marie Taussigová.JPG', ''),
             ('Hanna Taussigová', r'Hanna Taussigová', 'ulice-zakopnicka/Hanna Taussigová.JPG', '')]),
 dict(slug='zborovska', title='Zborovská ulice', addr='Zborovská 839/8', page='ulice-zborovska', photo='ulice-zborovska/zborovská.jpg', coords=G('Zborovská 839/8'),
      names=[('Emil Lederer', r'Emil Lederer', 'ulice-zborovska/Emil Rederer.JPG', ''), ('Ida Ledererová', r'Ida Ledererová', 'ulice-zborovska/Ida Ledererová.JPG', '')]),
]
OLD = {  # slug: (adresa, fotka ulice, {jméno: fotka kamene})
 '1-maje': ('1. máje 79/18', 'a1-maje/prvni_maj.jpg', {'Siegfried Freund': 'a1-maje/IMG_2382-7.JPG', 'Klara Freund': 'a1-maje/IMG_2383-4.JPG'}),
 'bendlova-ulice': ('Bendlova 1130/15 a 1132/17', 'bendlova/bendlova.jpg', {'Adele Königstein': 'bendlova/IMG_2407.JPG', 'Edith Königstein': 'bendlova/IMG_2408.JPG', 'Jaroslav Rosenbach': 'bendlova/J_Rosenbach.JPG', 'Blanka Rosenbach': 'bendlova/Blanka Rosenbachová.JPG', 'Heřman Rosenbach': 'bendlova/Heřman Rosenbach.JPG', 'Karel Rosenbach': 'bendlova/Karel Rosenbach.JPG', 'Anna Rosenbach': 'bendlova/Anna Rosenbachová.JPG'}),
 'namesti-dr-edvarda-benese': ('nám. Dr. E. Beneše 2/10, 462/27 a 6/14', 'namesti-dr-e-benese/namesti.jpg', {'Friedrich Sommer': 'namesti-dr-e-benese/Sommer.JPG', 'Oskar Basch': 'namesti-dr-e-benese/Basch.JPG', 'Walter Schürmacher': 'namesti-dr-e-benese/Schnurmacher.JPG', 'Alfred Kraus': 'namesti-dr-e-benese/Kraus.JPG'}),
 'husova': ('Husova 986/89', 'ulice-husova/husova.jpg', {'Margharete Steiner': 'ulice-husova/M_Steiner.JPG', 'Alice Steiner': 'ulice-husova/Alice_Steiner.JPG', 'Suzanne Steiner': 'ulice-husova/Suzanne_Steiner.JPG', 'Peter Steiner': 'ulice-husova/Petr_Steiner.JPG'}),
 'jablonecka': ('Jablonecká 7/22', 'ulice-jablonecka/jablonecka.jpg', {'Otto Goltz': 'ulice-jablonecka/Otto_Goltz.JPG', 'Anna Goltz': 'ulice-jablonecka/Anna_Goltz1.png'}),
 'kozinova': ('Kozinova 693/10', 'ulice-kozinova/kozinova.jpg', {'Františka Pokorná': 'ulice-kozinova/Pokorná.JPG'}),
 'masarykova': ('Masarykova 522/15', 'ulice-masarykova/masarykova.jpg', {'Berta Soyková': 'ulice-masarykova/Berta Soyková.JPG', 'Ludvík Soyka': 'ulice-masarykova/Ludvík Soyka.JPG', 'Melania Soyková': 'ulice-masarykova/Melanie Soyková.JPG'}),
 'na-ladech': ('Na Ladech 526/31', 'ulice-na-ladech/na ladech.jpg', {'Ester Fischler': 'ulice-na-ladech/Ester Fischlerová.JPG'}),
 'prazska': ('Pražská 36/152', 'ulice-prazska/pražská.jpg', {'Josef Treulich': 'ulice-prazska/Josef Treulich.JPG', 'Hedwiga Treulichová': 'ulice-prazska/Hedwiga Treulich.JPG', 'Hannah Luise Treulich': 'ulice-prazska/Hanna Luise Treulich.JPG'}),
}
NAME_FIX = {'Walter Schürmacher': 'Walter Schnürmacher'}  # podle nápisu na kameni (fotka)
def img(src, slug, name, w):
    if not src: return None
    os.makedirs(os.path.join(R, 'static', 'img', slug), exist_ok=True)
    out = f'img/{slug}/{name}.webp'
    im = ImageOps.exif_transpose(Image.open(os.path.join(P, 'img', src))).convert('RGB'); im.thumbnail((w, w))
    im.save(os.path.join(R, 'static', out), 'WEBP', quality=78, method=6)
    return {'src': out, 'w': im.width, 'h': im.height}
def slugify(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s); s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')
streets = []
for slug, (addr, photo, stones) in OLD.items():
    s = v1[slug]; ps = []
    for p in s['persons']:
        n = NAME_FIX.get(p['name'], p['name'])
        if n != p['name']: p['text'] = [t.replace(p['name'], n) for t in p['text']]
        ps.append({'name': n, 'id': slugify(n), 'text': p['text'], 'coords': p['coords'], 'addr': '', 'sources_note': [],
                   'image': img(stones.get(p['name']), slug, slugify(n), 700), 'note': p.get('note', '')})
    streets.append({'slug': slug, 'title': s['title'], 'addr': addr, 'coords': ps[0]['coords'], 'photo': img(photo, slug, 'misto', 1400), 'photo_sm': img(photo, slug, 'misto-sm', 700),
                    'videos': s['videos'], 'persons': ps, 'status': 'polozen', 'published': s['published']})
for d in NEW:
    ps = []
    for p in persons_from(d['page'], d['names']):
        c = d.get('coords_by', {}).get(p['addr'], d['coords'])
        ps.append({'name': p['name'], 'id': slugify(p['name']), 'text': p['text'], 'coords': c, 'addr': p['addr'], 'sources_note': p['sources_note'],
                   'image': img(p['image'], d['slug'], slugify(p['name']), 700), 'note': ''})
    streets.append({'slug': d['slug'], 'title': d['title'], 'addr': d['addr'], 'coords': d['coords'], 'approx': d.get('approx', False),
                    'photo': img(d['photo'], d['slug'], 'misto', 1400), 'photo_sm': img(d['photo'], d['slug'], 'misto-sm', 700), 'videos': [], 'persons': ps, 'status': d.get('status', 'polozen'),
                    'announced': d.get('announced', []), 'published': None})
# poznámky k ověření
for s in streets:
    if s['slug'] == 'u-vody': s['note'] = 'Ester Fischlerová je v seznamu u této adresy i v ulici Na Ladech – ověřujeme, zda jde o jednu osobu.'
    if s['slug'] in ('udolni', 'vitezna'): s['note'] = 'Pokládka byla ohlášena na podzim 2019. Ověřujeme, zda kameny leží.'
im = Image.open(os.path.join(R, '..', 'public', 'images', 'qr-platba.jpg')).convert('RGB'); im.thumbnail((496, 496)); im.save(os.path.join(R, 'static', 'img', 'qr-platba.webp'), 'WEBP', quality=90)
json.dump({'v': 2, 'streets': streets}, open(os.path.join(R, 'data.json'), 'w'), ensure_ascii=False, indent=1)
for s in streets: print(f"{s['slug']:28} {len(s['persons'])} os. foto={'ano' if s['photo'] else 'ne'} kameny={sum(1 for p in s['persons'] if p['image'])} text={sum(len(' '.join(p['text'])) for p in s['persons'])}")
print('osob:', sum(len(s['persons']) for s in streets))
