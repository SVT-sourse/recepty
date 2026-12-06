# Turns data/recipes.txt (human-editable) into data/recipes.json for the app.
import re, json, sys
src = open('data/recipes.txt', encoding='utf8').read()
blocks = [b for b in re.split(r'^=== ', src, flags=re.M) if b.strip()]
out = []
def qty(s):
    s = s.strip()
    m = re.match(r'^(\d+(?:[.,]\d+)?)(?!\s*[–\-/]\s*\d)(?![\d/.,])\s*(.*)$', s)
    if m: return float(m.group(1).replace(',', '.')), m.group(2).strip()
    return None, s
def timer(t):
    if re.search(r'1 минуту 10 секунд', t): return round(70/60, 4)
    m = re.search(r'(\d+)\s*мин', t)
    if m: return int(m.group(1))
    m = re.search(r'(\d+(?:[.,]\d+)?)\s*час', t)
    if m: return int(float(m.group(1).replace(',', '.')) * 60)
    return None
for i, b in enumerate(blocks, 1):
    lines = b.rstrip().split('\n')
    title = lines[0].strip()
    meta = {}
    for part in lines[1].split('|'):
        part = part.strip()
        if ':' in part:
            k, v = part.split(':', 1); meta[k.strip()] = v.strip()
        elif part: meta[part] = True
    ings, steps, notes, mode = [], [], [], None
    for l in lines[2:]:
        if l.startswith('Ингредиенты:'): mode = 'i'; continue
        if l.startswith('Приготовление:'): mode = 's'; continue
        if l.startswith('Заметки:'): mode = 'n'; continue
        if not l.strip(): continue
        if mode == 'i':
            l = l.lstrip('- ').strip()
            name, _, q = l.partition(' — ')
            qv, u = qty(q) if q else (None, '')
            ings.append({'n': name.strip(), 'q': qv, 'u': u})
        elif mode == 's':
            t = re.sub(r'^\d+\.\s*', '', l).strip()
            steps.append({'t': t, 'min': timer(t)})
        elif mode == 'n':
            notes.append(l.strip())
    v = meta.get('video', '')
    out.append({'id': i, 'title': title, 'cat': meta['cat'], 'time': meta.get('time', '—'), 'serv': int(meta.get('serv', 4)),
        'mode': meta.get('mode', ''), 'freq': bool(meta.get('freq')), 'later': False, 'cooked': 0, 'last': '',
        'ings': ings, 'steps': steps, 'note': '\n'.join(notes),
        'video': {'label': 'Видео на YouTube' if 'youtu' in v else 'Видео в Яндексе' if 'yandex' in v else 'Видео по ссылке', 'url': v} if v else None,
        'url': meta.get('url', ''), 'source': meta.get('src', '')})
cats = {}
for r in out: cats[r['cat']] = cats.get(r['cat'], 0) + 1
json.dump(out, open('data/recipes.json', 'w', encoding='utf8'), ensure_ascii=False, indent=0)
print(len(out), cats)
for r in out:
    for g in r['ings']:
        if g['q'] is None and re.match(r'^\d', g['u']) and not re.search(r'[–/]', g['u']): print('CHECK', r['title'], g)
