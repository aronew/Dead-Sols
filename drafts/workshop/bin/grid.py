"""Draws the grid of a room from heights (0 = the floor of the door on the left) instead of rows. x in columns, x1 not included."""
import json, os, sys

class Grid:
    def __init__(s, w, up, down):
        s.w, s.up, s.h = w, up, up + down
        s.g = [['.'] * w for _ in range(s.h)]
    def row(s, h):                       # the row of the cell whose top is at height h
        return s.up - h
    def fill(s, x0, x1, low, top, c='#'):
        for h in range(low + 1, top + 1):
            for x in range(x0, x1):
                s.g[s.row(h)][x] = c
    def boards(s, x0, x1, h):
        for x in range(x0, x1):
            s.g[s.row(h)][x] = '='
    def ramp(s, x0, x1, a, b, low=None, boards=False):
        """From height a at x0 to height b at x1. Under it solid down to low."""
        n = abs(b - a); step = (x1 - x0) // n
        assert step * n == x1 - x0, 'does not divide'
        for i in range(n):
            xa, xb = x0 + i * step, x0 + (i + 1) * step
            top = a + i + 1 if b > a else a - i
            for x in range(xa, xb):
                s.g[s.row(top)][x] = (')' if boards else '>') if b > a else ('(' if boards else '<')
            if low is not None:
                s.fill(xa, xb, low, top - 1)
    def text(s):
        return [''.join(r) for r in s.g]

def save(name, grid, **more):
    root = os.environ.get('REPO') or sys.exit('set REPO to your copy')
    p = f'{root}/game/rooms/{name}_01.json'
    d = dict(name=f'{name}_01', place=name)
    d.update(more)
    d['grid'] = grid.text()
    keep = [k for k in d if k not in ('grid', 'spots', 'birds', 'leaves')]
    out = ['{'] + [f' {json.dumps(k)}: {json.dumps(d[k])},' for k in keep]
    for k in ('spots', 'birds', 'leaves'):
        if k in d:
            out += [f' {json.dumps(k)}: [' + ('\n' + ',\n'.join('  ' + json.dumps(q) for q in d[k]) + '\n ' if k == 'spots' else ', '.join(json.dumps(q) for q in d[k])) + '],']
    out += [' "grid": [', ',\n'.join('  ' + json.dumps(r) for r in d['grid']), ' ]', '}']
    open(p, 'w').write('\n'.join(out) + '\n')
    json.load(open(p))
    for i, r in enumerate(d['grid']): print('%2d %4d %s' % (i, grid.up - i, r))
