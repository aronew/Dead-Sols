"""merge.py TARGET NAME NAME … : puts drafts from their own copies into one copy of the project: scenery, rooms, ways, and their colours at the end
of the shared palette. The places have to be built again afterwards, because the built files name colours by their row. Done again with a changed
draft, its rows stay where they are, so the other places keep theirs; only rows that are new come at the end."""
import glob, json, os, re, shutil, sys
SW = '/tmp/claude-0/s/214224207069/scratchpad/sw'; T = os.path.abspath(sys.argv[1]); names = sys.argv[2:]; F = T + '/game/art/station/palette.json'
SHARED = json.load(open(SW + '/base/game/art/station/palette.json')); LISTS = ('painted_on', 'lights', 'wet', 'soaks')
def after(text, anchor, add, start=0):
    if not add: return text
    i = text.index(anchor, start); depth, j = 0, text.index(anchor[-1], i + len(anchor) - 1)
    for k in range(j, len(text)):
        depth += {'{': 1, '[': 1, '}': -1, ']': -1}.get(text[k], 0)
        if depth == 0: break
    body = text[:k].rstrip()
    return body + (',' if body[-1] not in '{[' else '') + '\n' + add + text[len(body):]
def drop(text, n, start=0, end=None):          # takes a row out, wherever it stands between start and end
    end = len(text) if end is None else end; part = text[start:end]
    part = re.sub(r',\s*"' + n + r'"(: *\[[^\]]*\])?(?=\s*[,\]}])', '', part); part = re.sub(r'(?<=[\[{])\s*"' + n + r'"(: *\[[^\]]*\])?,', '', part)
    return text[:start] + part + text[end:]
def block(text, anchor, start=0):
    i = text.index(anchor, start); depth = 0; j = text.index(anchor[-1], i + len(anchor) - 1)
    for k in range(j, len(text)):
        depth += {'{': 1, '[': 1, '}': -1, ']': -1}.get(text[k], 0)
        if depth == 0: return j, k
line = lambda n, r, pad: f'{pad}"{n}": [' + ', '.join(f'"{c}"' for c in r) + ']'
text = open(F).read()
for name in names:
    base = json.loads(text); src = f'{SW}/{name}'; pal = json.load(open(src + '/game/art/station/palette.json'))
    old = SHARED['colours']; new = [n for n in pal['colours'] if n not in old]
    for n in old: assert pal['colours'].get(n) == old[n], f'{name} has changed the shared row {n}'
    for k in LISTS: assert [n for n in pal[k] if n not in new] == SHARED[k], f'{name}: the list {k} differs'
    wrong = [n for n in new if not n.startswith(name + '_')]; assert not wrong, wrong
    there = [n for n in new if n in base['colours']]; gone = [n for n in base['colours'] if n.startswith(name + '_') and n not in new]
    for n in there:                            # the row stays where it is and gets its new colours
        a, b = block(text, '"colours": {'); part, c = re.subn(r'("' + n + r'": *)\[[^\]]*\]', lambda m: m[1] + line(n, pal['colours'][n], '').split(': ', 1)[1], text[a:b]); assert c == 1, n
        text = text[:a] + part + text[b:]
    text = after(text, '"colours": {', ',\n'.join(line(n, pal['colours'][n], '  ') for n in new if n not in there))
    for k in LISTS:
        for n in new:
            if n in base[k]: a, b = block(text, f'"{k}": ['); text = drop(text, n, a, b + 1)
        text = after(text, f'"{k}": [', ',\n'.join(f'  "{n}"' for n in pal[k] if n in new))
    for h in pal['hours']:
        own = (h.get('grade') or {}).get('own', {}); at = text.index(f'"name": "{h["name"]}"'); was = next(x for x in base['hours'] if x['name'] == h['name']).get('grade') or {}
        for n in new:
            if n in was.get('own', {}): a, b = block(text, '"own": {', at); text = drop(text, n, a, b + 1)
        have = [n for n in new if n in own]
        if have: text = after(text, '"own": {', ',\n'.join(line(n, own[n], '     ') for n in have), at)
    now = json.loads(text)                     # and is everything there as the draft has it?
    for n in new:
        assert now['colours'][n] == pal['colours'][n] and all((n in now[k]) == (n in pal[k]) for k in LISTS), n
        for h, q in zip(pal['hours'], now['hours']): assert ((h.get('grade') or {}).get('own', {}).get(n)) == ((q.get('grade') or {}).get('own', {}).get(n)), (n, h['name'])
    took = []
    for f in glob.glob(f'{src}/art/blender/*.py') + glob.glob(f'{src}/game/rooms/*.json') + glob.glob(f'{src}/game/tests/ways/{name}*.json'):
        rel = os.path.relpath(f, src); dst = f'{T}/{rel}'
        if os.path.exists(dst) and open(dst).read() == open(f).read(): continue
        b = os.path.basename(f)
        if b.startswith(name): shutil.copyfile(f, dst); took.append(rel)
        elif not os.path.exists(dst): took.append(f'({rel}: not taken)')
        else: took.append(f'({rel}: differs, not taken)')
    print(name, len(new), 'rows,', len(there), 'of them were there;', ', '.join(took), ('; rows no longer used: ' + ' '.join(gone)) if gone else '')
open(F, 'w').write(text); print(len(json.loads(text)['colours']), 'rows in all')
