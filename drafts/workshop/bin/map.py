import json, sys
from PIL import Image, ImageDraw
d = json.load(open(sys.argv[1])); g = d['grid']; w, h = len(g[0]), len(g); k = 22; m = 34
assert all(len(r) == w for r in g), 'rows of different length: %s' % [(i, len(r)) for i, r in enumerate(g) if len(r) != w]
im = Image.new('RGB', (w * k + m + 8, h * k + m), '#f3ecdc'); q = ImageDraw.Draw(im); X = lambda x: m + x * k; Y = lambda y: 8 + y * k
for y in range(h + 1): q.line([X(0), Y(y), X(w), Y(y)], fill='#e2d9c4')
for x in range(w + 1): q.line([X(x), Y(0), X(x), Y(h)], fill='#e2d9c4')
for y, r in enumerate(g):
    x = 0
    while x < w:
        c = r[x]
        if c == '#': q.rectangle([X(x), Y(y), X(x + 1), Y(y + 1)], fill='#3a5550'); x += 1
        elif c == '=': q.rectangle([X(x), Y(y), X(x + 1), Y(y) + 6], fill='#b98038'); x += 1
        elif c in '<>()':
            e = x
            while e < w and r[e] == c: e += 1
            up = c in '>)'; p = [(X(x), Y(y + 1)), (X(e), Y(y)), (X(e), Y(y + 1))] if up else [(X(x), Y(y)), (X(e), Y(y + 1)), (X(x), Y(y + 1))]
            if c in '<>': q.polygon(p, fill='#58807a')
            else: q.line([p[0], p[1]], fill='#b98038', width=5)
            x = e
        else: x += 1
for a, b, top, foot in d.get('lifts', []):
    q.rectangle([X(a), Y(top), X(b), Y(foot)], outline='#2f77c9', width=2); q.rectangle([X(a), Y(foot), X(b), Y(foot) + 7], fill='#2f77c9'); q.rectangle([X(a), Y(top), X(b), Y(top) + 4], fill='#2f77c9')
for s in ('left', 'right'):
    y = d[s]; x = 0 if s == 'left' else w - 2
    q.rectangle([X(x), Y(y - 4), X(x + 2), Y(y)], outline='#c03a34', width=3)
for e in d.get('spots', []):
    x, y = e['x'], e['y']; q.ellipse([X(x) - 7, Y(y) - 34, X(x) + 7, Y(y) - 20], outline='#8a2be2', width=2); q.line([X(x), Y(y) - 20, X(x), Y(y)], fill='#8a2be2', width=2)
for x, y, c in d.get('birds', []): q.text((X(x) - 6, Y(y) - 13), 'v' * min(int(c), 4), fill='#111')
way = [tuple(map(float, p.split(','))) for p in sys.argv[3].split(';')] if len(sys.argv) > 3 and sys.argv[3] else []
if way:
    p = [(X(x), Y(y) - 12) for x, y in way]; q.line(p, fill='#d9402f', width=4, joint='curve')
    for i, c in enumerate(p): q.ellipse([c[0] - 8, c[1] - 8, c[0] + 8, c[1] + 8], fill='#d9402f'); q.text((c[0] - 3, c[1] - 6), str(i + 1), fill='white')
for y in range(h): q.text((4, Y(y) + 5), '%d' % y, fill='#555')
for x in range(0, w, 5): q.text((X(x) + 3, Y(h) + 6), '%d' % x, fill='#555')
im.save(sys.argv[2]); print(sys.argv[2], im.size)
