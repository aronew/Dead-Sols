#!/usr/bin/env python3
"""Draws the maps of the district as pictures: every place as its real grid, the road in red, the side ways in yellow, a star for every find.

  python3 tools/plan/draw.py 17 OUT.png                  one map
  python3 tools/plan/draw.py 1,2,3,4,5,6 OUT.png         a sheet, all in one scale
  FILE=other.json python3 tools/plan/draw.py ...         maps from another file

The lines are her real way. tools/plan/maps.js walks through each map for them; what it finds is kept in build/plan/ until a room or the map changes.
"""
import hashlib
import json
import math
import os
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '../..')
GAME = os.path.join(ROOT, 'game')
FILE = os.environ.get('FILE', os.path.join(GAME, 'district/maps.json'))
KEPT = os.path.join(ROOT, 'build/plan')
INK, PAPER, CREAM, SOFT, RED, GOLD = '#050a09', '#0f1a18', '#f3ead6', '#c3cdc2', '#c8432f', '#efb342'
# the air and the ground of a room: on the road, beside it, a small room, a crossing, where she starts and where the train stands
TONES = {'road': ('#86a097', '#22332f'), 'side': ('#c79a45', '#4a3a1c'), 'find': ('#d8ab55', '#5a4420'), 'cross': ('#566c65', '#1a2825'), 'station': ('#b3bfae', '#2c3c37'), 'train': ('#b3bfae', '#2c3c37')}
NAMES = {'station': 'STATION', 'cistern': 'STORM DRAIN', 'decks': 'CAR PARK', 'palmhouse': 'PALM HOUSE', 'store': 'STORE', 'steps': 'STREET OF STAIRS', 'theatre': 'THEATRE', 'platform': 'TRAIN', 'bridge': 'BRIDGE',
         'market': 'MARKET', 'ferry': 'CAR FERRY', 'aquarium': 'AQUARIUM', 'roofs': 'ROOFTOPS', 'canal': 'CANAL', 'yard': 'YARD', 'keys': 'KEYS', 'shrine': 'SHRINE', 'band': 'BAND', 'arcade': 'ARCADE'}
OTHER = {'>': '<', '<': '>', ')': '(', '(': ')'}
Q = 2                                                       # drawn so many times larger, then made small


def font(size, bold=800):
    return ImageFont.truetype(os.path.join(GAME, 'fonts/SairaCondensed-%d.woff' % bold), int(size))


def room(name):
    """A place as its file has it, or turned round."""
    d = json.load(open(os.path.join(GAME, 'rooms', name.replace('~', '') + '_01.json')))
    w = len(d['grid'][0])
    if name.endswith('~'):
        d['grid'] = [''.join(OTHER.get(c, c) for c in reversed(r)) for r in d['grid']]
        d['left'], d['right'] = d.get('right', -1), d.get('left', -1)
        d['lifts'] = [[w - q[1], w - q[0]] + q[2:] for q in d.get('lifts', [])]
        if 'find' in d:
            d['find'][0] = w - d['find'][0]
    d['doors'] = [[0, d.get('left', -1)], [1, d.get('right', -1)]]
    return d


def rounded(points, near=0.3):
    """A calm line: points close to each other, each the middle of its neighbours."""
    p = np.array([[x + 0.5, y - 1.05] for x, y in points], float)
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    keep = np.concatenate([[True], np.diff(far) > 1e-6])
    at = np.linspace(0, far[-1], max(int(far[-1] / near), 2))
    q = np.stack([np.interp(at, far[keep], p[keep][:, i]) for i in (0, 1)], 1)
    n = 6
    e = np.vstack([np.repeat(q[:1], n, 0), q, np.repeat(q[-1:], n, 0)])
    k = np.hanning(2 * n + 3)[1:-1]
    return np.stack([np.convolve(e[:, i], k / k.sum(), 'valid') for i in (0, 1)], 1)


class Sheet:
    """A picture and where a map lies on it: k points for one cell, x0, y0 the corner of the map."""

    def __init__(self, im, k, x0, y0):
        self.im, self.d, self.k, self.x0, self.y0 = im, ImageDraw.Draw(im), k, x0, y0

    def at(self, x, y):
        return self.x0 + x * self.k, self.y0 + y * self.k

    def box(self, x, y, w, h, fill):
        (a, b), (c, d) = self.at(x, y), self.at(x + w, y + h)
        a, b, c, d = round(a), round(b), round(c), round(d)
        if c > a and d > b:
            self.d.rectangle([a, b, c - 1, d - 1], fill=fill)

    def dot(self, x, y, r, fill):
        a, b = self.at(x, y)
        self.d.ellipse([a - r * self.k, b - r * self.k, a + r * self.k, b + r * self.k], fill=fill)

    def line(self, p, fill, wide):
        for x, y in p:
            self.dot(x, y, wide / 2, fill)

    def shape(self, p, fill):
        self.d.polygon([self.at(*v) for v in p], fill=fill)


def span(d):
    """The rows of a room one ever sees."""
    return max(d.get('cam_top', -3), -3), min(d.get('cam_bottom', len(d['grid'])), len(d['grid']))


def paint_room(s, e, d):
    kind = 'cross' if e.get('cross') else 'station' if e['name'] == 'station' else e['role']
    air, solid = TONES[kind]
    g, w, x0, y0 = d['grid'], len(d['grid'][0]), e['x'], e['y']
    top, end = span(d)
    s.box(x0, y0 + top, w, end - top, air)
    for r in range(len(g)):
        a, b = max(r, top), min(r + 1, end)
        x = 0
        while b > a and x < w:                              # what stands side by side is one box
            c, n = g[r][x], x
            while n < w and g[r][n] == c:
                n += 1
            if c == '#':
                s.box(x0 + x, y0 + a, n - x, b - a, solid)
                if r == 0 and top < 0:
                    s.box(x0 + x, y0 + top, n - x, -top, solid)
            elif c == '=':
                s.box(x0 + x, y0 + r, n - x, 0.42, solid)
            elif c in '><':
                s.shape([(x0 + x, y0 + r + 1), (x0 + n, y0 + r), (x0 + n, y0 + r + 1)] if c == '>' else [(x0 + x, y0 + r), (x0 + x, y0 + r + 1), (x0 + n, y0 + r + 1)], solid)
            x = n
    for a, b, t, f, *_ in d.get('lifts', []):               # rails, and the platform on its way
        for x in (a + 0.3, b - 0.5):
            s.box(x0 + x, y0 + t, 0.2, f - t, solid)
        s.box(x0 + a, y0 + t + (f - t) * 0.55, b - a, 0.8, GOLD if kind == 'cross' else '#d9cfae')


def star(s, x, y, r):
    s.dot(x, y, r + 0.7, INK)
    s.dot(x, y, r, GOLD)
    q = [(math.sin(i * math.pi / 5) * r * (0.72 if i % 2 == 0 else 0.32), -math.cos(i * math.pi / 5) * r * (0.72 if i % 2 == 0 else 0.32)) for i in range(10)]
    s.shape([(x + u, y + v) for u, v in q], CREAM)


def train(s, x, y):
    """The carriage at the platform, its floor at y."""
    s.box(x - 0.6, y - 6.6, 25.2, 7.0, INK)
    s.box(x, y - 6, 24, 5.8, '#5d7a72')
    for i in range(5):
        s.box(x + 1.6 + i * 4.4, y - 5, 3.2, 2.5, '#f6d58d')
    s.box(x, y - 1.7, 24, 0.9, RED)


def arrows(s, p, every, fill):
    """Small marks on the road that say which way it goes."""
    far = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))])
    for q in np.arange(every * 0.5, far[-1] - 12, every):
        i = int(np.searchsorted(far, q))
        a, b = p[max(i - 4, 0)], p[min(i + 4, len(p) - 1)]
        u = (b - a) / max(np.hypot(*(b - a)), 1e-6)
        v, m = np.array([-u[1], u[0]]), p[i]
        s.shape([m + u * 1.25, m - u * 0.75 + v * 1.0, m - u * 0.2, m - u * 0.75 - v * 1.0], fill)


def paint(s, m, crossings, lines, size, arrow, small=True):
    rooms = [(e, crossings[e['cross']] if e.get('cross') else room(e['name'])) for e in m['rooms']]
    for e, d in rooms:                                      # a dark edge round all of them first, so that they hold together
        top, end = span(d)
        s.box(e['x'] - 0.9, e['y'] + top - 0.9, len(d['grid'][0]) + 1.8, end - top + 1.8, INK)
    for e, d in rooms:
        paint_room(s, e, d)
    for a, da, b, db, what, way in m['links']:              # the ways through the walls
        e, d = rooms[a]
        side, row = d['doors'][da][:2]
        s.box(e['x'] + (len(d['grid'][0]) if side else 0) - 2, e['y'] + row - 4, 4, 4, '#f1cd8c' if what == 'side' else '#dfe6d8')
    e, d = rooms[-1]
    train(s, e['x'] + 26, e['y'] + d['doors'][0][1])
    ways = [(rounded(p), GOLD) for p in lines['sides']] + [(rounded(lines['road']), RED)]
    for p, _ in ways:
        s.line(p, INK, 2.6)
    for p, c in ways:
        s.line(p, c, 1.6)
    if arrow:
        arrows(s, ways[-1][0], arrow, CREAM)
    x, y = ways[-1][0][0]
    for r, c in ((2.6, INK), (1.9, RED), (0.8, CREAM)):
        s.dot(x, y, r, c)
    busy = [ways[i][0] for i in range(len(ways))]
    for e, d in rooms:
        if e['role'] == 'find':
            x, y, r = e['x'] + d['find'][0], e['y'] + 6.0, 4.4 if e.get('big') else 3.4
            star(s, x, y, r)
            busy.append(np.array([[x + r * i, y + r * k] for i in (-1, 0, 1) for k in (-1, 0, 1)]))
    busy = np.vstack(busy)
    f = font(size)
    for e, d in rooms:                                      # the names, in the corner that is free
        if e.get('cross') or (e['role'] == 'find' and not small):
            continue
        t, (top, end), w = NAMES[e['name'].replace('~', '')], span(d), len(d['grid'][0])
        b, pad = f.getbbox(t), size * 0.26
        wide, high = (b[2] + 2 * pad) / s.k, (b[3] - b[1] + 2 * pad) / s.k
        spots = [(e['x'] + (w - wide if right else 0), e['y'] + (end - high if low else top)) for low in (0, 1) for right in (0, 1)]
        hit = [int(((busy[:, 0] > x - 1.6) & (busy[:, 0] < x + wide + 1.6) & (busy[:, 1] > y - 1.6) & (busy[:, 1] < y + high + 1.6)).sum()) for x, y in spots]
        door = int(e['role'] == 'find' and e['name'].endswith('~'))      # in a small room the name stands at the door, away from the star
        x, y = spots[min(range(4), key=lambda i: hit[i] + 5 * (i ^ door))]
        s.box(x, y, wide, high, PAPER)
        x, y = s.at(x, y)
        s.d.text((x + pad, y + pad - b[1]), t, font=f, fill=GOLD if e['role'] in ('side', 'find') else CREAM)


# ------------------------------------------------------------------ her ways
def lines_of(maps, crossings):
    """Her way through each of these maps, from build/plan/ or from the planner."""
    tools = ''.join(open(os.path.join(HERE, f)).read() for f in ('plan2d.js', '../ways.js')) + '2'
    known, todo = {}, []
    for m in maps:
        parts = [tools, json.dumps([m['rooms'], m['links']])]
        for e in m['rooms']:
            parts.append(json.dumps(crossings[e['cross']]) if e.get('cross') else open(os.path.join(GAME, 'rooms', e['name'].replace('~', '') + '_01.json')).read())
        m['kept'] = os.path.join(KEPT, 'lines_%s.json' % hashlib.md5(''.join(parts).encode()).hexdigest()[:16])
        if os.path.exists(m['kept']):
            known[m['id']] = json.load(open(m['kept']))
        else:
            todo.append(m)
    if todo:
        out = subprocess.run(['node', os.path.join(HERE, 'maps.js'), 'lines', ','.join(str(m['id']) for m in todo)], capture_output=True, text=True, env={**os.environ, 'FILE': FILE})
        if out.returncode:
            sys.exit(out.stderr or out.stdout)
        os.makedirs(KEPT, exist_ok=True)
        found = json.loads(out.stdout)
        for m in todo:
            known[m['id']] = found[str(m['id'])]
            json.dump(known[m['id']], open(m['kept'], 'w'))
    return known


# ------------------------------------------------------------------ the pictures
def extent(m, crossings):
    """The part of a map that is drawn: columns and rows."""
    a = []
    for e in m['rooms']:
        d = crossings[e['cross']] if e.get('cross') else room(e['name'])
        top, end = span(d)
        a.append((e['x'], e['y'] + top, e['x'] + len(d['grid'][0]), e['y'] + end))
    a = np.array(a)
    return a[:, 0].min() - 1, a[:, 1].min() - 1, a[:, 2].max() + 1, a[:, 3].max() + 1


def up(m):
    """So much higher than she starts stands the train."""
    return m['rooms'][0]['y'] + room('station')['spawn'][1] - m['rooms'][-1]['y'] - room('platform')['left']


def one(m, crossings, lines, out, wide=2400):
    x0, y0, x1, y1 = extent(m, crossings)
    side, head = wide * 0.035, wide * 0.085
    k = (wide - 2 * side) / (x1 - x0)
    im = Image.new('RGB', (wide * Q, int((head + (y1 - y0) * k + side) * Q)), PAPER)
    paint(Sheet(im, k * Q, (side - x0 * k) * Q, (head - y0 * k) * Q), m, crossings, lines, 26 * Q, 34)
    d, f = ImageDraw.Draw(im), font(84 * Q)
    t = 'MAP %d' % m['id']
    d.text((side * Q, 38 * Q), t, font=f, fill=CREAM)
    d.text((side * Q + f.getlength(t) + 28 * Q, 74 * Q), '%d seconds of plain running to the train, which stands %d cells higher than she starts' % (round(lines['secs']), up(m)), font=font(42 * Q, 500), fill=SOFT)
    im.resize((im.width // Q, im.height // Q), Image.LANCZOS).save(out)
    print(out, im.width // Q, im.height // Q)


def sheet(maps, crossings, lines, out, wide=2700, across=3):
    ex = [extent(m, crossings) for m in maps]
    side, gap = 60, 54
    cell = (wide - 2 * side - gap * (across - 1)) / across
    k = min(cell / max(e[2] - e[0] for e in ex), 3.2)
    rows = [ex[i:i + across] for i in range(0, len(ex), across)]
    highs = [max(e[3] - e[1] for e in r) * k + 112 for r in rows]
    im = Image.new('RGB', (wide * Q, int((sum(highs) + 70) * Q)), PAPER)
    d, f, g = ImageDraw.Draw(im), font(44 * Q), font(26 * Q, 500)
    y = 44
    for r, h in enumerate(highs):
        for c, e in enumerate(rows[r]):
            m, x = maps[r * across + c], side + c * (cell + gap)
            t = str(m['id'])
            d.text((x * Q, y * Q), t, font=f, fill=CREAM)
            d.text((x * Q + f.getlength(t) + 12 * Q, (y + 16) * Q), '%d seconds, %d up' % (round(lines[m['id']]['secs']), up(m)), font=g, fill=SOFT)
            paint(Sheet(im, k * Q, (x - e[0] * k) * Q, (y + 66 - e[1] * k) * Q), m, crossings, lines[m['id']], 15 * Q, 0, False)
        y += h
    im.resize((im.width // Q, im.height // Q), Image.LANCZOS).save(out)
    print(out, im.width // Q, im.height // Q)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    book = json.load(open(FILE))
    chosen = [next(m for m in book['maps'] if m['id'] == int(v)) for v in sys.argv[1].split(',')]
    ways = lines_of(chosen, book['crossings'])
    if len(chosen) == 1:
        one(chosen[0], book['crossings'], ways[chosen[0]['id']], sys.argv[2])
    else:
        sheet(chosen, book['crossings'], ways, sys.argv[2])
