"""rows.py COPY < rows.json : adds colours of your own to the palette of this copy, or changes those you added. Only names that begin with the
place's name and an underscore. Existing rows are never touched. Format of rows.json (all but "rain" is optional):
{ "ferry_hull":  { "rain": ["#lit", "#shadow", "#underside", "#ink"],            a rainy day: the hour everything starts from
                   "night": ["#lit", "#shadow", "#underside"],                   where lamps shine on it at night: what they make of it
                   "kind": "" },
  "ferry_glow":  { "rain": ["#fff0c0"], "kind": "light" },                       shines by itself, the same at every hour: lamps, screens, lit panes
  "ferry_name":  { "rain": [ ... ], "kind": "painted" },                         a flat mark on a wall: no outline, no shadow of its own
  "ferry_beam":  { "rain": ["#ffe7b40a"], "night": ["#ffdc9a3a"], "kind": "clear" } }    light or shade one can see through: 8 digits, the last two say how much
Other hours are worked out from the rainy day. "hours": {"Dusk": [...], ...} overrules single ones (names: Rain, Morning, Noon, First light, Golden,
Dusk, Afterglow, Rain night, Sunrise, Forenoon, Night)."""
import json, os, re, sys
copy = os.path.abspath(sys.argv[1]); name = os.path.basename(copy); F = copy + '/game/art/station/palette.json'
sys.path.insert(0, copy + '/art')
from hours import through, lab, back
new = json.load(sys.stdin); text = open(F).read()
for n in new:
    assert re.fullmatch(name + r'_[a-z_]+', n), f'{n}: the name has to begin with {name}_ and to have small letters only'
text = re.sub(r',?\n +"(' + '|'.join(new) + r')"(: \[[^\]]*\])?(?=[,\n])', '', text)       # its own old rows
pal = json.loads(text)
ON = {'Rain': 0, 'Morning': 0, 'Noon': 0, 'First light': .9, 'Golden': .05, 'Dusk': .6, 'Afterglow': .95, 'Rain night': 1, 'Sunrise': .4, 'Forenoon': 0, 'Night': 1}
mix = lambda a, b, k: back(lab(a) * (1 - k) + lab(b) * k)
def clear(a, b, k):
    v = [[int(q[i:i + 2], 16) for i in (1, 3, 5, 7)] for q in (a, b)]
    return '#' + ''.join('%02x' % round(p * (1 - k) + q * k) for p, q in zip(*v))
rows = {}
for n, r in new.items():
    kind, rain, night, own = r.get('kind', ''), r['rain'], r.get('night'), r.get('hours', {}); rows[n] = {}
    for h, k in ON.items():
        if h in own: q = own[h]
        elif kind == 'clear': q = [clear(rain[0], (night or rain)[0], k)]
        elif kind == 'light': q = [mix(rain[0], (night or rain)[0], k)] * 4 if len(rain[0]) == 7 else rain
        else:
            assert len(rain) == 4, f'{n}: four colours: lit, shadow, underside, ink'
            q = through(pal, n, list(rain))[h]
            if night: q = [mix(q[i], night[i], k) for i in range(3)] + [q[3]]
        rows[n][h] = q
    if len(rows[n]['Rain']) == 1: rows[n]['Rain'] = rows[n]['Rain'] * 4
    if kind == 'light': rows[n] = {h: (q * 4)[:4] for h, q in rows[n].items()}
line = lambda n, r, pad: f'{pad}"{n}": [' + ', '.join(f'"{c}"' for c in r) + ']'
def after(text, anchor, add, start=0):
    if not add: return text
    i = text.index(anchor, start); depth, j = 0, text.index(anchor[-1], i + len(anchor) - 1)
    for k in range(j, len(text)):
        depth += {'{': 1, '[': 1, '}': -1, ']': -1}.get(text[k], 0)
        if depth == 0: break
    body = text[:k].rstrip()
    return body + (',' if body[-1] not in '{[' else '') + '\n' + add + text[len(body):]
of = lambda *k: ',\n'.join(f'  "{n}"' for n, r in new.items() if r.get('kind', '') in k)
text = after(text, '"painted_on": [', of('painted', 'clear')); text = after(text, '"lights": [', of('light', 'clear'))
text = after(text, '"soaks": [', of('soaks'))
text = after(text, '"colours": {', ',\n'.join(line(n, rows[n]['Rain'], '  ') for n in rows))
for h in list(ON)[1:]:
    text = after(text, '"own": {', ',\n'.join(line(n, rows[n][h], '     ') for n in rows), text.index(f'"name": "{h}"'))
after_ = json.loads(text); assert [k for k in after_['colours'] if k not in new] == list(pal['colours']); open(F, 'w').write(text); print(len(after_['colours']), 'rows, of which yours:', ' '.join(new))
