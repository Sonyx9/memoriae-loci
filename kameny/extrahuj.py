"""Jednorázově: z archivu Wayback (_stolpersteine-archiv/html) vytáhne data do kameny/data.json."""
import re, html, json, glob, os
A = '_stolpersteine-archiv/html/'
def txt(h):
    h = re.sub(r'<br\s*/?>', '\n', h)
    return re.sub(r'[ \t]+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()
def paras(h):
    return [t for t in (txt(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', h, re.S)) if t]
def content(s):
    i = s.find('class="entry-content"'); j = s.find('<div id="sidebar"')
    if i < 0: i = s.find('id="main-content"')
    return s[i:j if j > i else len(s)]
streets = []
for f in sorted(glob.glob(A + '20*.html')):
    s = open(f, encoding='utf-8').read()
    slug = os.path.basename(f)[11:-5]
    title = txt(re.search(r'<h1 class="entry-title">(.*?)</h1>', s, re.S).group(1))
    date = os.path.basename(f).split('_')[:3]
    c = content(s)
    videos = re.findall(r'youtube\.com/embed/([\w-]+)', c)
    vtitles = re.findall(r'<iframe[^>]*title="([^"]+)"[^>]*youtube', c)
    persons = []
    blocks = re.split(r'(?=<h2)', c)
    for b in blocks[1:]:
        name = txt(re.search(r'<h2[^>]*>(.*?)</h2>', b, re.S).group(1))
        if not name: continue
        body = b.split('</h2>', 1)[1]
        body = body.split('<h2')[0]
        maps = re.findall(r'href="(https://maps\.[^"]+)"', body)
        imgs = sorted(set(re.sub(r'-\d+x\d+(?=\.\w+$)', '', u) for u in re.findall(r'(https?://stolpersteine\.memoriaeloci\.cz/wp-content/uploads/[^"\s]+\.(?:jpe?g|png|webp))', body, re.I)))
        persons.append({'name': name, 'text': [p for p in paras(body) if p != 'Podívat se v mapách'], 'maps': maps[0] if maps else None, 'old_images': [u.split('/uploads/')[1] for u in imgs]})
    streets.append({'slug': slug, 'title': title, 'published': '-'.join(date), 'videos': [{'id': v, 'title': t} for v, t in zip(videos, vtitles + [''] * 9)], 'persons': persons})
pages = {}
for slug in ['o-stolpersteinech', 'kde-kameny-najdete', 'prispejte-na-stolpersteine', 'kontakt', 'index']:
    s = open(A + slug + '.html', encoding='utf-8').read()
    c = content(s)
    pages[slug] = {'headings': [txt(h) for h in re.findall(r'<h[1-4][^>]*>(.*?)</h[1-4]>', c, re.S)], 'paras': paras(c), 'links': sorted(set(re.findall(r'href="(https?://(?!stolpersteine\.memoriaeloci)[^"]+)"', c)))}
json.dump({'streets': streets, 'pages': pages}, open('kameny/data.json', 'w'), ensure_ascii=False, indent=1)
for st in streets: print(st['title'], st['published'], len(st['videos']), [ (p['name'], bool(p['maps']), len(p['old_images'])) for p in st['persons']])
