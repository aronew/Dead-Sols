"""The far city of the harbour: slim towers on a rainy night, dark at the top, lost in blue haze at the foot. REBUILD=1 art/place.sh harbour_city

It repeats: the game sets copies of it side by side, every 350 cells. Pieces and depths: far_parts.py.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from far_parts import LEFT, RIGHT, Depth, Fade, bank, halo, lines_first, ripples, veil
from place_kit import Place

S = Place("harbour_city", seed=23, palette="harbour")
C = "harbour_city_"
PALE = [C + "win", C + "win", C + "win_b", C + "win_b", C + "win_c"]
DIM = [C + "win_b", C + "win_c", C + "win_c"]
WARM = [C + "warm", C + "warm", C + "warm_b"]
r = random.Random(41)
glows = []                                                             # x, depth, height, how large, colour: painted at the end, the farthest first


def fades(D, top, sink):
    return D.fade(top, **({"sink": sink} if sink else {}))


# ---------------------------------------------------------------- what stands on the roofs
def aerial(D, x, z, h, t=0.2, dy=0.0, lamp=None, f=None):
    k = D.k
    D.pole(x, z, z + h * k, t * k, dy, f or D.fade(z))
    if lamp:
        D.lamp(x - t * 0.8 * k, x + t * 0.8 * k, z + h * k, z + (h + 0.3) * k, C + lamp, dy - 0.1, D.fade(z))


def mast(D, x, z, core, dy=-0.05, f=None):
    """An aerial with a lit core, thin dark poles beside it."""
    k, f = D.k, f or D.fade(z)
    for u, h in ((-1.05, 1.7), (-0.6, 3.0), (0.62, 2.5), (1.15, 1.3)):
        D.pole(x + u * k, z, z + h * k, 0.15 * k, dy + 0.3, f)
    if core == "coral":
        D.pole(x, z, z + 3.5 * k, 0.8 * k, dy, f)
        bits = ((0.2, 0.5, 3.1, "coral"), (0.1, 3.5, 9.0, "line"), (0.17, 9.0, 9.4, "coral"))
    else:
        bits = ((0.17, 0.2, 2.6, "cyan"), (0.36, 2.7, 4.3, "cyan"), (0.12, 4.3, 7.8, "line"))
    for q, a, b, mat in bits:
        D.lamp(x - q * k, x + q * k, z + a * k, z + b * k, C + mat, dy - 0.1, f)
    glows.append((x, D.y + dy - 0.4, z + 2.4 * k, 3.4 * k, core))


def crown(D, x, w, z, d, dy, f, house=(0.2, 0.5), h=2.2, tall=7.0, lamp=None, more=2):
    """A house for the lifts with a smaller one on it, boxes, thin aerials. Returns the middle and the height of the upper house."""
    k = D.k
    a, q = x + w * house[0], w * house[1]
    D.box(a, q, z + h * k, z, dy=dy + 1.5, d=max(1.5, d * 0.5), fade=f)
    b, e = a + q * r.uniform(0.12, 0.4), q * r.uniform(0.34, 0.5)
    D.box(b, e, z + (h + 1.2) * k, z + h * k, dy=dy + 2, d=max(1.0, d * 0.3), fade=f, edge=0.7)
    for _ in range(more):
        u, s = x + w * r.choice((r.uniform(0.03, 0.16), r.uniform(0.74, 0.9))), r.uniform(0.5, 1.1) * k
        D.box(u, min(s, x + w - u), z + r.uniform(0.4, 0.9) * k, z, dy=dy + 0.8, d=1, fade=f, edge=0.6)
    if tall:
        aerial(D, b + e * 0.3, z + (h + 1.2) * k, tall, 0.2, dy + 2, lamp, f)
        aerial(D, b + e * 0.8, z + (h + 1.2) * k, tall * 0.42, 0.14, dy + 2, None, f)
        aerial(D, x + w * (0.88 if house[0] < 0.4 else 0.1), z, tall * 0.55, 0.16, dy + 1.5, None, f)
    return b + e / 2, z + (h + 1.2) * k


# ---------------------------------------------------------------- towers
def wall_tower(D, x, w, h, d=14, dy=0.0, ribs=2, sink=0.55, side=0.0, side_h=0.8, column=None, line=(), rows=0):
    """A broad dark one, most of them higher than the picture, with a lower one that leans on it. side: how much of the width that is, below 0 on the left."""
    f = D.fade(h, sink=sink)
    q = abs(side) * w
    x0, w0 = (x + q, w - q) if side < 0 else (x, w - q)
    if side:
        z = h * side_h
        g = D.fade(z, sink=sink)
        _, low, _ = D.box(x if side < 0 else x + w0 - 0.1, q + 0.1, z, dy=dy + 3, d=d - 4, fade=g, mat=D.dark, roof=D.roof)
        low.seam(q * 0.5, D.low, z - 1.2, 0.45); low.ledge(z - 1.2, w=0.45)
        aerial(D, (x if side < 0 else x + w0) + q * 0.6, z, 4.5, 0.18, dy + 5, None, g)
        low.row(r, q * 0.2, z - 6, (0.9, 0.9, -0.9, 0.9)[:max(2, int(q / 1.3))], DIM)
    left, front, right = D.box(x0, w0, h, dy=dy, d=d, fade=f)
    crown(D, x0, w0, h, d, dy, f, (0.16, 0.55), 2.8, 8)
    for i in range(ribs):
        u = w0 * (i + 0.62) / (ribs + 0.24)
        front.strip(u, u + 0.45, D.low, h - 1.2); front.seam(u + 1.4, D.low, h - 1.2, 0.4)
    front.ledge(h - 1.2, w=0.5)
    left.seam(d * 0.5, D.low, h, 0.4); right.seam(d * 0.5, D.low, h, 0.4)
    if column:                                                         # one long column of windows
        u, top, n, mats = column
        front.strip(u - 0.3, u + 1.0, D.low, h - 2.5)
        front.dashes(r, u, top, n, mats, 0.72, 1.55, 2.2)
    if line:                                                           # a thin line of light down its edge, broken here and there
        u, z, *longs = line
        for i, q in enumerate(longs):
            if i % 2 == 0:
                front.lit(u, u + 0.18, z - q, z, C + "line")
            z -= q
        front.lit(u - 0.05, u + 0.23, z - 1.1, z - 0.4, C + "warm")
    for i in range(rows):
        front.row(r, r.uniform(1.0, max(1.1, w0 - 5.0)), 14 + (min(h, 58) - 19) * (i + r.uniform(0.1, 0.9)) / rows, r.choice(((1.0, 1.0, 1.0), (0.8, 0.8, -0.8, 1.2), (1.7, 0.8), (0.8, 0.8, 0.8, 0.8))), WARM if r.random() < 0.4 else DIM)
    return front


def slim_tower(D, x, w, h, d=9, dy=0.0, wing=0.0, wing_h=0.75, core=None, rows=20, at=0.4, wide=1.33, panes=2, mats=PALE, sink=None, lamp=None, tall=7.0):
    """A slim one with lit landings over each other, a small house on top and an aerial."""
    f, k = fades(D, h, sink), D.k
    if wing:
        z = h * wing_h
        _, low, _ = D.box(x + w - 0.1, wing, z, dy=dy + 2.5, d=d, fade=fades(D, z, sink))
        low.dashes(r, wing * 0.45, z - 3 * k, 3, DIM); aerial(D, x + w + wing * 0.7, z, 2.6, 0.16, dy + 4, None, f)
    left, front, right = D.box(x, w, h, dy=dy, d=d, fade=f)
    if core:
        D.box(x + w * 0.36, 2.1 * k, h + 1.8 * k, h, dy=dy + 1.5, d=d - 4, fade=f)
        front_x = x + w * 0.36 + 1.05 * k
        for u in (-0.42, 0.18):
            D.lamp(front_x + u * k, front_x + (u + 0.24) * k, h + 0.8 * k, h + 1.15 * k, C + "win", dy + 1.35, f)
        mast(D, front_x, h + 1.8 * k, core, dy + 1.4, f); aerial(D, x + w * 0.12, h, 1.6, 0.14, dy + 2, None, f)
    else:
        crown(D, x, w, h, d, dy, f, (0.3, 0.5), 1.7, tall, lamp, 1)
    u = w * at
    if rows:
        front.strip(u - 0.3 * k, u + (wide + 0.3) * k, D.low, h - 1.8 * k, D.pane)
        front.ladder(r, u, u + wide * k, h - 2.6 * k, rows, mats, panes)
    front.seam(w * 0.87, D.low, h, 0.45); left.seam(d * 0.5, D.low, h, 0.35)
    return front


def corner_tower(D, x, a, b, h, turn=28, dy=0.0, core=None, step=0.82, rows=11, mats=PALE, sink=None, column=9, lamp=None):
    """It stands with a corner towards us, so its roof slants: a lower shoulder on the left, houses on top, a wide lit stair on the right."""
    f, k = fades(D, h, sink), D.k
    if step:
        g = fades(D, h * step, sink)
        D.corner(x - a * 0.5, a * 0.7, b * 0.5, turn, h * step, dy=dy + a * 0.55, fade=g); aerial(D, x - a * 0.7, h * step, 2.4, 0.16, dy + a * 0.8, None, g)
    left, right = D.corner(x, a, b, turn, h, dy=dy, fade=f)
    D.corner(x + b * 0.06, a * 0.62, b * 0.62, turn, h + 1.5 * k, h - 0.3, dy=dy + a * 0.18, fade=f)
    D.corner(x + b * 0.05, a * 0.36, b * 0.34, turn, h + 3.3 * k, h + 1.3 * k, dy=dy + a * 0.3, fade=f)
    top = x + b * 0.1
    if core:
        D.lamp(top - 0.18 * k, top + 0.18 * k, h + 2.0 * k, h + 2.5 * k, C + "win", dy + a * 0.18, f)
        mast(D, top, h + 3.2 * k, core, dy + a * 0.28, f)
    else:
        aerial(D, top, h + 3.2 * k, 6.5, 0.2, dy + a * 0.28, lamp, f)
    for u, q, t in ((0.52, 4.6, 0.19), (0.8, 3.9, 0.24), (0.68, 1.6, 0.13), (0.93, 1.2, 0.13), (-0.18, 1.3, 0.14)):
        aerial(D, x + b * u, h, q, t, dy + (4 if u > 0 else a * 0.4), "warm" if q > 4 else None, f)
    if rows:
        s = 3.35 * k
        u = max(b * 0.24, b * 0.86 - s)
        right.strip(u - 0.35 * k, u + s + 0.35 * k, D.low, h - 1.0 * k, D.pane)
        right.ladder(r, u, u + s, h - 1.7 * k, rows, mats, 3, 1.07, 0.47, 0.03)
    if column:
        left.dashes(r, a * 0.24, h - 9 * k, column, DIM); left.dashes(r, a * 0.7, h - (9 + 1.65 * column) * k, 2, PALE)
        left.row(r, a * 0.22, h - 2.6 * k, (0.75, 0.75), PALE)
    left.seam(a * 0.5, D.low, h, 0.35); right.seam(b * 0.93, D.low, h, 0.4)
    return left, right


def shoulder_tower(D, x, w, h, dy=0.0, d=12, sink=None, rows=4):
    """The left part ends lower and climbs in a round shoulder to the right one."""
    f, k = fades(D, h, sink), D.k
    low = h - 3.9 * k
    left, front, right = D.box(x, w, low, dy=dy, d=d, fade=f)
    a, b = x + w * 0.17, x + w * 0.8
    pts = [(b - (b - a) * math.cos(math.pi / 2 * i / 8) ** 0.9, low + (h - low) * math.sin(math.pi / 2 * i / 8) ** 1.15) for i in range(9)]
    D.box(b, x + w - b, h + 0.3 * k, low - 0.5, dy=dy + 0.02, d=d, fade=f)
    D.card([(b + 0.02, low - 0.1), (b + 0.02, h)] + pts[::-1], dy + 0.03, f)
    D.ink([(p[0], D.y + dy, p[1]) for p in pts], 0.9, f)
    aerial(D, x + w * 0.93, h + 0.3 * k, 2.6, 0.3, dy + 2, None, f); aerial(D, x + w * 0.84, h + 0.3 * k, 1.1, 0.16, dy + 2, None, f)
    for i in range(rows):
        front.row(r, w * r.uniform(0.1, 0.26), low - (2.2 + 3.5 * i + r.uniform(-0.5, 0.8)) * k, r.choice(((0.75, 0.75, -0.6, 0.75, 0.75), (0.75, 0.75, 1.1), (0.7, 1.1, 0.7, 0.7), (0.75, -0.75, 1.1, 0.7))), PALE + WARM[:1])
    front.dashes(r, w * 0.36, low - 18 * k, 5, DIM); front.seam(w * 0.62, D.low, low, 0.45); front.seam(w * 0.86, D.low, h, 0.4)
    return front


def steps_tower(D, x, w, h, dy=0.0, d=12, n=3, right=True, sink=None, column=0, much=0.0, lamp=None):
    """Set back three times, each piece slimmer."""
    f, k = fades(D, h, sink), D.k
    for i in range(n):
        q, z = w * (1 - 0.27 * i), h * (1 - 0.13 * (n - 1 - i))
        u = x if right else x + w - q
        _, front, _ = D.box(u, q, z, dy=dy - 0.06 * i, d=d - 2 * i, fade=f)
        front.seam(q * 0.5, D.low, z, 0.4); front.ledge(z - 0.8 * k, w=0.4)
        if i < n - 1:
            aerial(D, u + q * (0.93 if right else 0.07), z, 2.2 + i, 0.15, dy + 2, None, f)
    crown(D, u, q, h, d - 2 * n, dy, f, (0.2, 0.55), 1.6, 6.5, lamp, 1)
    if column:
        front.dashes(r, q * 0.66, h - 3.2 * k, column, PALE)
    if much:
        front.scatter(r, q * 0.08, q * 0.92, max(16, h - 40 * k), h - 3 * k, DIM, much)
    return front


def needle(D, x, h, dy=0.0):
    """The landmark: higher than all others, with two rings of light."""
    f, k = D.fade(h), D.k
    D.card([(x - 2.3 * k, D.low), (x + 2.3 * k, D.low), (x + 0.75 * k, h * 0.66), (x - 0.75 * k, h * 0.66)], dy, f, edge=0.7)
    D.card([(x - 0.7 * k, h * 0.6), (x + 0.7 * k, h * 0.6), (x + 0.36 * k, h), (x - 0.36 * k, h)], dy + 0.1, f, edge=0.6)
    for u in (-0.3, 0.3):
        D.ink([(x + u * 3.2 * k, D.y + dy - 0.03, D.low), (x + u * 1.2 * k, D.y + dy - 0.03, h * 0.6)], 0.4, f)
    for z, q in ((h * 0.655, 5.0 * k), (h * 0.76, 3.2 * k)):
        D.card([(x - q * 0.42, z - 1.5 * k), (x + q * 0.42, z - 1.5 * k), (x + q, z), (x - q, z)], dy - 0.2, f, D.dark)
        D.card([(x - q, z), (x + q, z), (x + q * 0.94, z + 0.95 * k), (x - q * 0.94, z + 0.95 * k)], dy - 0.2, f, edge=0.6)
        D.card([(x - q * 0.66, z + 0.95 * k), (x + q * 0.66, z + 0.95 * k), (x + q * 0.5, z + 1.9 * k), (x - q * 0.5, z + 1.9 * k)], dy - 0.1, f)
        n = 9
        for i in range(n):
            u, e = x - q * 0.9 + 1.8 * q * i / n, 1.8 * q / n
            if r.random() < 0.85:
                D.lamp(u + 0.06 * k, u + e - 0.06 * k, z + 0.28 * k, z + 0.66 * k, C + r.choice(("warm", "warm", "win", "warm_b")), dy - 0.35, f)
        glows.append((x, D.y + dy - 0.6, z + 0.5 * k, q * 1.3, "warm"))
    mast(D, x, h, "coral", dy, f)


def twins(D, x, w, gap, h1, h2, sink=0.78):
    """Two of a kind with lit bridges between them."""
    f = D.fade(max(h1, h2), sink=sink)
    for u, h in ((x, h1), (x + w + gap, h2)):
        _, front, _ = D.box(u, w, h, d=8, fade=f)
        crown(D, u, w, h, 8, 0, f, (0.25, 0.5), 1.8, 6.5, "coral" if h == h1 else None, 1)
        front.strip(w * 0.42, w * 0.42 + 0.45, D.low, h - 1.6); front.ladder(r, w * 0.56, w * 0.56 + 1.3, h - 3, 26, PALE); front.seam(w * 0.2, D.low, h, 0.4)
    for z in (h2 * 0.42, h2 * 0.7):
        D.box(x + w - 0.2, gap + 0.4, z + 1.9, z, dy=1.5, d=4, fade=f)
        n = int(gap / 0.8)
        for i in range(n):
            if r.random() < 0.9:
                D.lamp(x + w + gap * i / n + 0.07, x + w + gap * (i + 1) / n - 0.07, z + 0.55, z + 1.35, C + r.choice(("warm", "warm", "warm_b")), 1.4, f)


# ---------------------------------------------------------------- by the water
def house(D, x, w, h, dy=0.0, d=9, rows=2, f=None, warm=0.22):
    """A low long one: rows of small windows, boxes and railings on its roof."""
    f, k = f or D.fade(h + 2), D.k
    left, front, right = D.box(x, w, h, dy=dy, d=d, fade=f)
    for _ in range(1 + int(w / 9)):
        u, q = r.uniform(0.04, 0.8), r.choice((0.7, 1.2, 1.9, 3.0)) * k
        z = r.uniform(0.5, 1.0 if q < 1 else 1.7) * k
        D.box(x + w * u, min(q, w * (0.97 - u)), h + z, h, dy=dy + 1, d=3, fade=f, edge=0.7)
    aerial(D, x + w * r.uniform(0.1, 0.9), h, r.uniform(1.2, 3.4), 0.13, dy + 2, None, f)
    if w > 11:                                                         # a railing along a part of it
        a = x + w * r.uniform(0.05, 0.4); b = a + w * 0.45; y = D.y + dy + 0.1
        D.ink([(a, y, h + 0.45), (b, y, h + 0.45)], 0.45, f)
        for i in range(int((b - a) / 1.6) + 1):
            D.ink([(a + 1.6 * i, y, h), (a + 1.6 * i, y, h + 0.45)], 0.4, f)
    for j in range(rows):
        z, u = h - (1.0 + 1.35 * j) * k, w * r.uniform(0.04, 0.2)
        while u < w * 0.85:
            s, n = r.choice((0.6, 0.95, 1.3)) * k, r.randint(3, 8)
            m = WARM if r.random() < warm else r.choice((PALE, DIM, DIM))
            c = r.choice(m)
            for _ in range(n):
                if u + s > w * 0.96:
                    break
                if r.random() < 0.88:
                    front.lit(u, u + s, z - 0.42 * k, z, c if r.random() < 0.75 else r.choice(m))
                u += s + 0.13 * k
            u += r.uniform(0.8, 0.3 * w + 1)
    for u in (r.uniform(0.2, 0.45), r.uniform(0.55, 0.85)):
        front.seam(w * u, D.low, h, 0.4)
    return front


def tiers(D, x, rad, z, dy=0.0, low=-1.9, floors=3):
    """A round house in two or three tiers with bands of warm windows, the way they stand at the quay."""
    f = Fade(z + 6, -9, 0.6, 1.0)
    three, two = ((1.0, 0.0, 0.40, 0.42, 0.75), (0.84, 0.40, 0.74, 0.36, 0.9), (0.58, 0.74, 1.0, 0.4, 0.8)), ((0.8, 0.0, 0.52, 0.4, 0.6), (1.0, 0.52, 1.0, 0.3, 0.92))
    for q, a, b, tall, share in three if floors == 3 else two:
        z0, z1, n = low + (z - low) * a, low + (z - low) * b, 24
        walls = D.drum(x, rad * q, z1, z0 if a else None, dy=dy + rad * (1 - q), n=n, flat=0.8, fade=f, edge=0.8, mat=C + "b_dark")
        D.drum(x, rad * q + 0.35, z1 + 0.12, z1 - 0.55, dy=dy + rad * (1 - q) - 0.35, n=n, flat=0.8, fade=f, edge=0.6, mat=C + "b", roof=C + "b_roof")
        hi = z1 - (z1 - z0) * 0.28
        for j in range(2, n - 2):
            if r.random() < share:
                walls[j].lit(0.05, walls[j].long - 0.05, hi - (z1 - z0) * tall, hi, C + r.choice(("warm", "warm", "warm", "warm_b")), 0.06)
    D.box(x - rad * 0.16, rad * 0.32, z + 1.0, z, dy=dy + rad * 0.7, d=3, fade=f); aerial(D, x + rad * 0.1, z + 1.0, 3.5, 0.16, dy + rad * 0.8, "coral", f)
    glows.append((x, D.y + dy - 0.5, z * 0.52, rad * 1.5, "warm"))


def crane(D, x, h, way=1, dy=0.0):
    """A crane for containers, its arm over the water."""
    f = Fade(h + 6, -7, 0.75, 1.0)
    for u in (0, 5.6):
        D.pole(x + u * way, -2, h, 0.42, dy, f)
    D.beam((x - 0.3 * way, h * 0.45), (x + 5.9 * way, h * 0.45), 0.4, dy, f); D.beam((x, h * 0.45), (x + 5.6 * way, h), 0.2, dy, f); D.beam((x, 0.6), (x + 5.6 * way, 0.6), 0.3, dy, f)
    D.beam((x - 10.5 * way, h), (x + 8.5 * way, h), 0.6, dy, f); D.box(min(x + 1.5 * way, x + 3.5 * way), 2, h + 1.2, h, dy=dy + 0.3, d=1, fade=f, edge=0.5)
    D.pole(x, h, h + 5, 0.34, dy, f); D.beam((x, h + 5), (x - 9.8 * way, h + 0.3), 0.13, dy, f); D.beam((x, h + 5), (x + 8 * way, h + 0.3), 0.13, dy, f)
    for u, z in ((0, h + 5), (-10.5 * way, h + 0.35)):
        D.lamp(x + u - 0.2, x + u + 0.2, z, z + 0.4, C + "coral", dy - 0.1, f)


def ship(D, x, dy=-2.4):
    """A freighter at the quay, asleep."""
    f = Fade(12, -8, 0.5, 1.0)
    D.card([(x + 1.6, -3.0), (x + 32, -3.0), (x + 34.5, 1.4), (x + 0.4, 1.4)], dy, f, D.dark, edge=0.8); D.ink([(x + 0.6, D.y + dy - 0.02, 0.7), (x + 34, D.y + dy - 0.02, 0.7)], 0.5, f)
    D.box(x + 2.4, 4.4, 6.2, 1.4, dy=dy + 0.3, d=3, fade=f); D.box(x + 1.8, 5.6, 5.0, 4.6, dy=dy + 0.1, d=3, fade=f, edge=0.6); D.box(x + 4.2, 1.3, 7.8, 6.2, dy=dy + 0.6, d=1, fade=f)
    for i in range(6):
        D.lamp(x + 2.7 + 0.66 * i, x + 3.2 + 0.66 * i, 5.4, 5.8, C + r.choice(("warm", "warm", "win_b")), dy + 0.15, f)
    aerial(D, x + 5.4, 7.8, 2.6, 0.13, dy + 0.6, "coral", f); aerial(D, x + 33.4, 1.4, 2.2, 0.13, dy + 0.3, "warm", f)
    for u, n in ((9, 3), (12.6, 2), (16.2, 3), (19.8, 4), (23.4, 3), (27, 1)):
        for j in range(n):
            D.box(x + u, 3.45, 1.4 + 1.15 * (j + 1), 1.4 + 1.15 * j, dy=dy + 0.3, d=2, fade=f, edge=0.5, mat=r.choice((D.mat, D.mat, D.dark, D.roof)))


def stacks(D, x, n, dy=0.0):
    """Containers in heaps."""
    f = Fade(7, -7, 0.7, 1.0)
    for i in range(n):
        for j in range(r.choice((1, 2, 2, 3, 4))):
            D.box(x + 3.6 * i + r.uniform(0, 0.12), 3.45, -1.7 + 1.2 * (j + 1), -1.7 + 1.2 * j, dy=dy, d=2, fade=f, edge=0.55, mat=r.choice((D.mat, D.mat, D.dark, D.roof)))


# ---------------------------------------------------------------- the layers, the farthest first
def farthest():
    D = Depth(S, "d", 196, C + "d", cap=105, foot=12, steps=16, sink=0.93, curve=1.15, line=0)
    for x, w, h, dy in ((-119, 15, 78, 2), (-101, 10, 58, 0), (-88, 17, 108, 5), (-68, 9, 70, 1), (-56, 8, 92, 6), (-45, 18, 64, 3), (-24, 11, 104, 6), (-10, 15, 74, 0), (8, 8, 88, 4),
                        (21, 17, 112, 7), (41, 9, 66, 1), (53, 8, 96, 5), (64, 16, 80, 2), (84, 11, 118, 7), (98, 9, 62, 0), (110, 18, 90, 4), (131, 9, 72, 2), (143, 14, 106, 6),
                        (161, 9, 60, 1), (173, 16, 84, 3), (193, 12, 100, 6), (208, 8, 68, 0), (219, 11, 88, 4)):
        f = D.fade(h)
        D.box(x, w, h, dy=dy, d=3, edge=0)
        if r.random() < 0.7:
            D.box(x + w * 0.2, w * 0.5, h + 4, h, dy=dy, d=2, edge=0, fade=f); D.box(x + w * 0.32, w * 0.22, h + 6.5, h + 4, dy=dy, d=2, edge=0, fade=f); D.pole(x + w * 0.42, h + 6.5, h + 17, 0.4, dy, f)
        if r.random() < 0.6:
            D.box(x + w - 0.1, w * 0.35, h * 0.82, dy=dy, d=2, edge=0, fade=D.fade(h * 0.82))
    D.done()


def third():
    D = Depth(S, "c", 150, C + "c", C + "c_dark", C + "c_roof", cap=85, foot=8, steps=22, sink=0.92, curve=1.2, line=0.5, pane=C + "c_pane")
    for x, w, h, dy, kind in ((-118, 9, 66, 4, "steps"), (-105, 12, 92, 8, "box"), (-89, 6.5, 52, 0, "slim"), (-79, 10, 74, 6, "box"), (-65, 8.5, 58, 2, "steps"), (-52, 13, 96, 9, "box"), (-35, 7, 62, 3, "slim"),
                              (-25, 10, 80, 7, "box"), (-11, 7, 55, 1, "slim"), (0.5, 13, 98, 10, "box"), (17, 8, 70, 4, "slim"), (28, 11, 54, 0, "steps"), (42, 7.5, 86, 8, "box"), (52, 9, 63, 3, "slim"),
                              (66, 13, 102, 10, "box"), (82, 7, 64, 5, "steps"), (92, 9.5, 48, 0, "box"), (105, 8, 90, 8, "slim"), (116, 14, 68, 4, "box"), (133, 7, 104, 9, "box"), (143, 10, 56, 1, "slim"),
                              (157, 8.5, 76, 6, "steps"), (169, 12, 94, 9, "box"), (184, 6.5, 60, 2, "slim"), (194, 10, 82, 7, "box"), (208, 7.5, 53, 0, "steps"), (219, 10.5, 88, 6, "slim")):
        if kind == "steps":
            steps_tower(D, x, w, h, dy, 8, right=r.random() < 0.5, column=r.choice((0, 7)), much=r.choice((0, 0.14)))
        elif kind == "slim":
            slim_tower(D, x, w, h, 7, dy, rows=r.randint(9, 20), panes=r.choice((1, 2)), mats=DIM, tall=5.5, lamp=r.choice((None, "warm")))
        else:
            f = D.fade(h)
            _, front, _ = D.box(x, w, h, dy=dy, d=8)
            crown(D, x, w, h, 8, dy, f, (0.2, 0.45), 2.4, 7, None, 1); front.strip(w * 0.66, w * 0.66 + 0.7, D.low, h - 2); front.seam(w * 0.3, D.low, h, 0.4)
            if r.random() < 0.5:
                front.dashes(r, w * 0.36, min(h, 74) - 6, 8, DIM)
            else:
                front.scatter(r, w * 0.06, w * 0.62, 22, min(h, 78) - 4, DIM, 0.13)
    for _ in range(16):                                                # thin lines of light deep in the gaps
        x, z, q = r.uniform(LEFT, RIGHT), r.uniform(8, 60), r.uniform(1.5, 6)
        D.lamp(x, x + 0.22, z, z + q, C + "line", -0.6, D.fade(70))
    D.done()


def second():
    D = Depth(S, "b", 116, C + "b", C + "b_dark", C + "b_roof", cap=68, foot=2, steps=28, sink=0.92, curve=1.25, line=0.6, pane=C + "b_pane")
    # the gap of the reference picture: a slim lit stair with a coral mast, and behind it the tall one with the cyan mast
    slim_tower(D, 1.2, 6.4, 45, wing=2.8, wing_h=0.70, core="coral", rows=25, at=0.42)
    corner_tower(D, 12.2, 7.2, 10.2, 52.5, 24, dy=9, core="cyan", step=0.80, rows=17)
    slim_tower(D, 76.5, 5.2, 49, wing=2.6, wing_h=0.70, rows=3, lamp="warm")
    steps_tower(D, 84, 7.6, 58, 5, right=False, column=11)
    needle(D, 106, 76, 4)
    corner_tower(D, -10.5, 6.6, 8, 41, 32, dy=3, step=0.7, rows=13)
    slim_tower(D, -24, 7.6, 62, dy=8, rows=16, wide=2.4, panes=3)
    shoulder_tower(D, -38, 10, 47, dy=2)
    steps_tower(D, -53, 10.5, 71, 8, column=12, lamp="coral")
    slim_tower(D, -64.5, 6, 38, wing=3.4, rows=18, mats=WARM + DIM)
    corner_tower(D, -79, 8, 10.5, 60, 24, dy=8, core="coral", rows=15)
    steps_tower(D, -97, 8, 46, 1, right=False, much=0.2)
    slim_tower(D, -112, 6.8, 66, dy=9, rows=22, lamp="warm")
    steps_tower(D, 26, 9.5, 63, 8, column=11); slim_tower(D, 40, 6, 50, dy=2, rows=14); steps_tower(D, 53, 9, 74, 9, right=False, much=0.12)
    slim_tower(D, 65.5, 5.4, 36, dy=0, rows=16, mats=WARM + DIM)
    steps_tower(D, 94, 6.4, 40, 0, column=8)
    slim_tower(D, 117, 6.8, 57, dy=5, wing=3, rows=26, core="cyan"); steps_tower(D, 131, 10.5, 72, 9, much=0.14); corner_tower(D, 148.5, 6.4, 8, 48, 30, dy=2, rows=14)
    slim_tower(D, 160, 6, 64, dy=7, rows=17); shoulder_tower(D, 171, 9.5, 39, dy=1); steps_tower(D, 184, 8, 56, 5, right=False, column=10)
    slim_tower(D, 196, 6.4, 44, dy=1, wing=3, rows=20, mats=PALE + WARM[:1]); corner_tower(D, 211, 7.4, 9, 67, 27, dy=9, core="coral", rows=15)
    steps_tower(D, 221, 7.4, 50, 3, column=9)
    D.done()


def first():
    D = Depth(S, "a", 88, C + "a", C + "a_dark", C + "a_roof", cap=62, foot=-4, steps=36, sink=0.78, curve=1.35, line=0.7, pane=C + "a_pane")
    steps_tower(D, -119, 8.5, 55, 1, sink=0.8, column=10); wall_tower(D, -108.5, 13, 76, dy=5, side=0.34, rows=1)
    shoulder_tower(D, -88, 8.6, 45, dy=1, sink=0.8)
    wall_tower(D, -76, 14.5, 92, dy=6, side=-0.36, side_h=0.62, line=(6.2, 66, 16, 2.4, 9, 5, 3), rows=1)
    corner_tower(D, -50.5, 6.2, 7.6, 53, 26, dy=1, rows=15, sink=0.8)
    wall_tower(D, -37, 13.5, 96, dy=7, side=0.3, side_h=0.7, rows=2); steps_tower(D, -21.8, 7.6, 60, 2, sink=0.74)
    # the reference picture: a dark one with a column of warm windows, then the gap; at its other side a small one with two aerials and the one with the round shoulder
    wall_tower(D, -6.5, 8.6, 88, dy=6, ribs=1, column=(6.3, 57, 14, WARM))
    f = D.fade(22, sink=0.8)
    _, small, _ = D.box(8.6, 4.0, 22, d=6, fade=f)
    small.ladder(r, 1.7, 3.0, 20.2, 9, PALE, 2); aerial(D, 9.3, 22, 1.8, 0.26, lamp="coral"); aerial(D, 10.2, 22, 1.4, 0.14); aerial(D, 10.6, 22, 1.4, 0.14); aerial(D, 11.6, 22, 3.0, 0.2)
    shoulder_tower(D, 13.2, 8.2, 37, dy=1, sink=0.72)
    wall_tower(D, 27.5, 15, 84, dy=5, side=-0.3, rows=2); wall_tower(D, 45.5, 10.5, 98, dy=8, ribs=1, line=(8.6, 70, 22, 3, 12))
    steps_tower(D, 69.5, 9, 63, 2, sink=0.72); wall_tower(D, 81.5, 14.5, 94, dy=6, side=0.28, side_h=0.74, column=(6.4, 60, 16, WARM))
    slim_tower(D, 111, 6.4, 45, wing=2.8, rows=25, core="coral", sink=0.8); wall_tower(D, 124.5, 13, 78, dy=5, side=0.36, side_h=0.7, rows=2)
    corner_tower(D, 149.5, 7, 8.2, 57, 30, dy=4, core="cyan", rows=16, sink=0.8)
    twins(D, 165, 6.4, 6.2, 62, 54)
    wall_tower(D, 197, 14.5, 95, dy=7, side=-0.32, side_h=0.66, column=(6.6, 60, 9, PALE)); steps_tower(D, 214, 8.4, 41, 1, right=False, sink=0.8, column=9)
    D.done()


def by_the_water():
    B = Depth(S, "small", 100, C + "c", C + "c_dark", C + "c_roof", cap=30, foot=-4, steps=12, sink=0.93, curve=1.1, line=0.55, pane=C + "c_pane")
    for x, w, h, n in ((-108, 5, 15, 5), (-97, 8, 10, 2), (-70, 4.6, 17, 6), (-60, 9, 9, 2), (-47, 5.4, 13, 3), (-17, 7, 11, 3), (-6, 4.4, 16, 6), (22.5, 5.6, 12, 4), (33, 8, 9, 2), (42, 4.2, 18, 7), (70, 7, 10, 3),
                       (79, 4.8, 15, 5), (97, 9, 11, 2), (120, 5, 17, 6), (132, 7.6, 10, 3), (139, 4.4, 14, 4), (178, 8, 10, 2), (189, 4.8, 16, 6), (205, 7, 12, 3), (221, 5, 14, 5)):
        f = B.fade(h + 4)
        _, front, _ = B.box(x, w, h, dy=r.uniform(0, 2), d=5, fade=f)
        if w < 6:                                                      # a small lit one with an aerial
            front.ladder(r, w * 0.2, w * 0.8, h - 1.4, n + 2, PALE, 3, 1.15, 0.62, 0.0); aerial(B, x + w * 0.5, h, 3.2, 0.13, 1, None, f); B.box(x + w * 0.3, w * 0.4, h + 0.8, h, dy=0.5, d=2, fade=f)
        else:
            front.row(r, w * 0.12, h - 1.6, (0.9,) * n, DIM); front.row(r, w * 0.3, h - 3.2, (0.9,) * n, DIM); B.box(x + w * 0.55, w * 0.25, h + 1.3, h, dy=0.5, d=2, fade=f)
    B.done()
    D = Depth(S, "low", 83, C + "low", C + "low_dark", C + "low_roof", cap=12, foot=-9, steps=18, sink=0.8, curve=1.0, line=0.65)
    for x, w, h, n in ((-119, 17, 4.6, 2), (-102.5, 7, 7.2, 3), (-96, 15, 2.6, 1), (-62, 12, 5.4, 2), (-50.5, 6, 8.4, 3), (-45, 9, 3.2, 1), (-12, 8, 6.6, 3), (-4.4, 21, 3.6, 2), (16, 6.6, 6.2, 3), (22, 18, 4.4, 2),
                       (68, 13, 3.0, 1), (80.5, 7.4, 7.8, 3), (87.4, 16, 4.8, 2), (112, 9, 5.6, 2), (120.6, 19, 3.4, 1), (139, 5.6, 8.0, 3), (170, 14, 4.2, 2), (183.6, 7, 7.0, 3), (190, 18, 3.2, 1),
                       (207.6, 9, 6.2, 2), (216, 13, 3.8, 2)):
        house(D, x, w, h, dy=r.uniform(0.2, 2), rows=n)
    tiers(D, -26, 8.2, 11, 0.8); tiers(D, 58, 9.6, 5.6, 0.5, floors=2); tiers(D, 156, 9, 13, 0.8)
    crane(D, -72, 11, 1, 0.2); crane(D, -80.5, 11, 1, 0.6); crane(D, 107, 10.5, -1, 0.2); ship(D, 113)
    stacks(D, -80, 5, -0.4); stacks(D, 100.6, 3, -0.4); stacks(D, 40.5, 4, -0.5); stacks(D, 129, 3, 0.4)
    # the quay with its lamps, and the water that begins there
    q, y = Fade(6, -9, 0.75, 1.0), 81.6
    D.card([(LEFT, -2.4), (RIGHT, -2.4), (RIGHT, -1.7), (LEFT, -1.7)], y - 83, q, D.dark, edge=0.5)
    W = Depth(S, "water", y, C + "water", steps=46)                      # bright with mist at the quay, darker the nearer it comes
    for i in range(40):
        a, b = -2.4 - 0.62 * i, -3.02 - 0.62 * i
        W.body[int(46 * (0.86 - 0.70 * (i / 39) ** 0.55))].poly([(LEFT, y, b if i < 39 else D.low), (RIGHT, y, b if i < 39 else D.low), (RIGHT, y, a), (LEFT, y, a)], C + "water")
    W.done()
    lamps = []
    x = LEFT + 3
    while x < RIGHT:
        warm = r.random() < 0.7
        D.pole(x, -1.7, -0.5, 0.12, y - 83 - 0.02, q); D.lamp(x - 0.17, x + 0.17, -0.6, 0.1, C + ("warm" if warm else "win"), y - 83 - 0.1, q)
        lamps.append((x, 0.55, "wet_warm" if warm else "wet")); x += r.uniform(6, 13)
    D.done()
    return lamps + [(-26 + u, 1.6, "wet_warm") for u in (-5, -1.5, 2.2, 5.6)] + [(58 + u, 1.5, "wet_warm") for u in (-4, 0, 3.6)] + [(156 + u, 1.7, "wet_warm") for u in (-6, -2, 2.5, 6)]


def air(lamps):
    """Light one can see through: the haze over the farthest towers, what glows round the lamps and what they leave on the water."""
    rows = [C + "mist_" + k for k in "abcdef"]
    with S.part("haze", line=0, cast=0, sun=0) as p:
        for i, (y, top) in enumerate(((190, 62), (140, 44), (109, 27))):
            veil(p, y, -8, top, rows[i:])
            for g in sorted((g for g in glows if (190, 140, 109, 0)[i] > g[1] >= (140, 109, 0)[i]), key=lambda g: -g[1]):
                halo(p, *g[:4], C + "halo_" + g[4], C + "halo_soft")
        for i in range(17):
            bank(p, r, r.uniform(LEFT, RIGHT - 46), 81.5, r.choice((-3.4, -5.5, -8, -11, -15, -20)) + r.uniform(-1, 1), r.uniform(18, 46), r.uniform(0.7, 1.5), rows[4])
        for x, w, mat in lamps:
            ripples(p, r, x, 81.4, -2.7, w, C + mat)


farthest(); third(); second(); first(); air(by_the_water()); lines_first(S)

if __name__ == "__main__":
    S.save()
