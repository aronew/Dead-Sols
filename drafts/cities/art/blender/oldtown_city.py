"""The far city of the old town: heavy slate towers against a violet evening sky, thin upright lines of light, a road on piers below them, blue haze at
the foot. REBUILD=1 art/place.sh oldtown_city

It repeats: the game sets copies of it side by side, every 350 cells. Pieces and depths: far_parts.py.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from far_parts import LEFT, RIGHT, Depth, Fade, bank, halo, lines_first, veil
from place_kit import Place

S = Place("oldtown_city", seed=7, palette="oldtown")
C = "oldtown_city_"
r = random.Random(58)
glows = []


# ---------------------------------------------------------------- light
def panes(w, u, z, cols, rows, mat, wide=0.9, high=0.72, gap=0.12, dim=0.16):
    """A group of windows with bars between them. (u, z) is its upper left corner."""
    k = w.depth.k
    for i in range(cols):
        for j in range(rows):
            if r.random() > 0.04:
                w.lit(u + i * wide * k, u + ((i + 1) * wide - gap) * k, z - ((j + 1) * high - gap) * k, z - j * high * k, C + (mat + "_b" if r.random() < dim else mat))


def line(w, u, z, mat, *longs, wide=0.42):
    """An upright line of light. longs: how long it is lit, how long dark, and so on, from the top down."""
    k = w.depth.k
    for i, q in enumerate(longs):
        if i % 2 == 0:
            w.lit(u, u + wide * k, z - q * k, z, C + mat)
        z -= q * k


def dashes(w, u, z, mat, n, wide=0.3, high=1.0, pitch=1.6):
    k = w.depth.k
    for i in range(n):
        if r.random() < 0.88:
            w.lit(u, u + wide * k, z - high * k * r.choice((1, 1, 1.35)), z, C + mat)
        z -= pitch * k


def screen(w, u0, u1, z0, z1, mat):
    """A plain panel that glows, in a dark frame."""
    k = w.depth.k
    w.strip(u0 - 0.4 * k, u1 + 0.4 * k, z0 - 0.4 * k, z1 + 0.4 * k, w.depth.dark, 0.06)
    w.lit(u0, u1, z0, z1, C + mat, 0.12)
    w.lit(u0, u0 + 0.13 * k, z0, z1, C + mat + "_b", 0.15); w.lit(u0, u1, z1 - 0.13 * k, z1, C + mat + "_b", 0.15)


# ---------------------------------------------------------------- what stands on the roofs
def aerial(D, x, z, h, dy, f, t=0.16):
    D.pole(x, z, z + h * D.k, t * D.k, dy, f)


def clutter(D, x0, x1, z, dy, f, n=3, chimneys=0, rail=False):
    """Boxes, two or three dark stacks, a railing, thin aerials."""
    k, w = D.k, x1 - x0
    for _ in range(n):
        q = min(r.uniform(1.0, 4.6) * k, w * 0.6); u = r.uniform(0, w - q); h = r.uniform(0.5, 1.5) * k * (1.5 if q < 2.4 * k else 1)
        D.box(x0 + u, q, z + h, z - 0.3, dy=dy + r.uniform(0, 2), d=3, fade=f, edge=0.6)
        if r.random() < 0.6:
            aerial(D, x0 + u + q * r.uniform(0.2, 0.8), z + h, r.uniform(1.4, 5.5), dy + 1, f, r.choice((0.12, 0.16)))
    u = w * r.uniform(0.55, 0.75)
    for i in range(chimneys):
        q, h = r.uniform(1.0, 1.5) * k, r.uniform(4.4, 7.2) * k
        _, s, _ = D.box(x0 + u, q, z + h, z - 0.3, dy=dy + 0.6 * i, d=2, fade=f, mat=D.dark, edge=0.6)
        if r.random() < 0.7:
            s.lit(q * 0.3, q * 0.3 + 0.22 * k, z + h * 0.62, z + h * 0.62 + 0.3 * k, C + "peach")
        u += q + r.uniform(0.7, 1.3) * k
    if rail:
        a, b = x0 + w * 0.05, x0 + w * r.uniform(0.4, 0.6)
        D.ink([(a, D.y + dy, z + 1.0 * k), (b, D.y + dy, z + 1.0 * k)], 0.7, f)
        for i in range(int((b - a) / (1.5 * k)) + 1):
            D.ink([(a + 1.5 * k * i, D.y + dy, z), (a + 1.5 * k * i, D.y + dy, z + 1.0 * k)], 0.55, f)


# ---------------------------------------------------------------- towers
def tall(D, x, w, h, dy=0.0, planes=((0.0, 0.25, 9, 2.4), (0.23, 0.58, 0, 0.0), (0.56, 0.80, 4, 1.0), (0.78, 1.0, 17, 3.0)), top=2):
    """A heavy one, higher than the picture: upright slabs of different depth side by side, notched on top. planes: (from, to, how much lower, how far back).
    Returns their fronts."""
    f, k, out = D.fade(h), D.k, []
    for i, (a, b, drop, back) in enumerate(planes):
        q, z = (b - a) * w, h - drop
        left, front, right = D.box(x + a * w, q, z, dy=dy + back, d=12 - back, fade=f, mat=D.mat if i % 2 == 0 else D.rib, edge=0.75)
        n = max(1, int(q / (2.4 * k)))
        for j in range(1, n + 1):                                      # ribs and joints
            u = q * j / (n + 1) + r.uniform(-0.3, 0.3)
            if r.random() < 0.45:
                front.strip(u, u + r.choice((0.3, 0.45, 0.9)) * k, D.low, z - r.uniform(0.8, 5) * k)
            else:
                front.seam(u, D.low, z, 0.45)
        for _ in range(2):                                             # a joint across, a dark gap
            c = r.uniform(18, max(20, z - 4)); front.ledge(c, w=0.45)
        if r.random() < 0.6:
            c = r.uniform(24, max(26, z - 6)); front.strip(0, q, c - 0.5 * k, c)
        D.box(x + a * w + q * r.uniform(0.1, 0.3), q * r.uniform(0.35, 0.55), z + r.uniform(1.0, 2.6) * k, z, dy=dy + back + 1, d=4, fade=f, edge=0.6)
        if i < top:
            aerial(D, x + (a + b) / 2 * w, z, r.uniform(4, 9), dy + back + 1.5, f)
        out.append(front)
    for _ in range(3):                                                 # small blocks that cling to its sides
        s, z = r.choice((-1, 1)), r.uniform(26, max(28, h - 14))
        D.box(x - 0.9 * k if s < 0 else x + w - 0.1 * k, 1.0 * k, z, z - r.uniform(3, 9) * k, dy=dy + 3.4, d=3, fade=f, mat=D.dark, edge=0.6)
    return out


def stepped(D, x, w, h, dy=0.0, right=True, n=3, lights=1, wall=None):
    """Behind them: a back of steps, small blocks and thin aerials on every one."""
    f, k = D.fade(h), D.k
    front, u = None, 0.0
    for i in range(n):
        q, z = w * (1 - 0.30 * i), h * (1 - 0.13 * (n - 1 - i))
        a = x if right else x + w - q
        _, s, _ = D.box(a, q, z, dy=dy - 0.05 * i, d=9, fade=f, mat=wall, edge=0.6)
        front = s
        s.seam(q * r.uniform(0.3, 0.7), D.low, z, 0.4)
        e = a + q - 0.24 * w if right else a
        if i < n - 1:
            D.box(e + 0.05 * w, 0.13 * w, z + r.uniform(0.6, 1.6) * k, z, dy=dy + 0.5, d=2, fade=f, mat=wall, edge=0.5); aerial(D, e + r.uniform(0.04, 0.2) * w, z, r.uniform(1.5, 5), dy + 1, f, 0.13)
    _, s, _ = D.box(a + q * 0.2, q * 0.5, h + 1.3 * k, h, dy=dy + 1, d=4, fade=f, mat=wall, edge=0.55)
    aerial(D, a + q * 0.32, h + 1.3 * k, r.uniform(3.5, 8), dy + 1.5, f); aerial(D, a + q * 0.62, h + 1.3 * k, r.uniform(1, 3), dy + 1.5, f, 0.12)
    for i in range(lights):
        z = h - r.uniform(1.6, 3.4) * k - 6.5 * k * i
        if r.random() < 0.3:
            panes(front, q * r.uniform(0.2, 0.6), z - 2 * k, 1, 3, r.choice(("peach", "cream")), 0.7, 1.1)
        else:
            panes(front, q * r.uniform(0.06, 0.3), z, r.choice((2, 3, 4)), r.choice((1, 1, 2)), r.choice(("peach", "peach", "cream", "green")), 0.85, 0.6)
    return front


def turned(D, xl, xc, xr, z, dl, dr, dy=0.0, notch=0.0):
    """A near one with a corner towards us, its walls go back by dl and dr. Returns the left and the right wall."""
    f, y, k = D.fade(z), D.y + dy, D.k
    left, right = D.prism([(xl, y + dl), (xc, y), (xr, y + dr)], z, fade=f, back=[(xr + xl - xc, y + dl + dr)], edge=0.95)
    for w in (left, right):
        w.ledge(z - 0.9 * k, w=0.5)
        for _ in range(max(1, int(w.long / (6 * k)))):
            w.seam(w.long * r.uniform(0.08, 0.92), D.low, z - 0.9 * k, 0.5)
        w.ledge(z - r.uniform(5, 9) * k, w=0.4)
        if w.long > 6 * k:
            u = w.long * r.uniform(0.05, 0.8); w.strip(u, u + r.uniform(0.4, 1.0) * k, D.low, z - 0.9 * k, None, 0.04)
    if notch:                                                          # a slab before its corner
        D.prism([(xc - 2.4 * k, y + dl * 2.4 * k / (xc - xl) - 0.6), (xc, y - 0.8), (xc + 3.2 * k, y + dr * 3.2 * k / (xr - xc) - 0.6)], z + notch, fade=f, mat=D.rib, edge=0.9)
    return left, right


def gate(D, x0, x1, z0, z1, dy=0.0, mat="green"):
    """A house that is a bridge between two others: railing, one long row of windows, joints."""
    f, k, q = D.fade(z1), D.k, x1 - x0
    _, w, _ = D.box(x0, q, z1, z0, dy=dy, d=7, fade=f, edge=0.9)
    D.body[D.step(f, z0, D.steps)].poly([(x0, D.y + dy + 7, z0), (x1, D.y + dy + 7, z0), (x1, D.y + dy, z0), (x0, D.y + dy, z0)], D.dark)
    D.ink([(x0, D.y + dy, z1 + 1.1 * k), (x1, D.y + dy, z1 + 1.1 * k)], 0.8, f)
    for i in range(int(q / (1.9 * k)) + 1):
        D.pole(x0 + 0.2 + 1.9 * k * i, z1, z1 + 1.1 * k, 0.2 * k, dy, f)
    n = int((q - 1.2 * k) / (1.9 * k))
    panes(w, 0.6 * k, z1 - 2.0 * k, n, 1, mat, 1.9, 0.62, 0.1); panes(w, q * r.uniform(0.1, 0.5), z1 - 3.9 * k, 1, 1, "peach", 1.1, 0.5)
    w.strip(0, q, z0, z0 + 1.6 * k); w.ledge(z0 + 1.6 * k, w=0.5); w.ledge(z1 - 3.0 * k, w=0.4)
    for u in (0.3, 0.68):
        w.seam(q * u, z0, z1, 0.4)


def low_house(D, x, w, z, dy=0.0, groups=2, n=2, d=8):
    f, k = Fade(max(z, 8), -17, 0.94, 0.9, True), D.k
    _, s, _ = D.box(x, w, z, dy=dy, d=d, fade=f, edge=0.8)
    s.ledge(z - 0.8 * k, w=0.45)
    for u in (r.uniform(0.15, 0.45), r.uniform(0.55, 0.9)):
        s.seam(u * w, D.low, z - 0.8 * k, 0.45)
    clutter(D, x + 0.4, x + w - 0.4, z, dy + (1 if d > 3 else 0.2), f, n)
    for i in range(groups):
        u, a = w * r.uniform(0.06, 0.4), z - (1.7 + 2.7 * i + r.uniform(-0.3, 0.5)) * k
        kind = r.random()
        if kind < 0.36:
            s.lit(u, min(w - 0.3, u + r.uniform(3, 8) * k), a - 0.24 * k, a, C + r.choice(("cream", "peach", "violet")))
        elif kind < 0.8:
            panes(s, u, a, max(1, min(r.choice((2, 3, 4)), int((w - u) / (1.4 * k)))), 1, r.choice(("peach", "peach", "amber", "green", "violet")), 1.3, 0.8)
        else:
            panes(s, u, a, 1, 3, r.choice(("amber", "peach")), 0.75, 0.9)
    return s


def group(D, x, dy, *each):
    """Low ones side by side, in steps. each: (width, height)."""
    for i, (w, z) in enumerate(each):
        low_house(D, x, w + 0.1, z, dy + (0.5 if D.y > 82 else 0.1) * i, 1 if w < 5 else 2, 1 if w < 5 else 3, 8 if D.y > 82 else 1.6)
        x += w


def wing(D, x, w, z, dy=0.0, lights=()):
    """A lower part that leans on a near one."""
    f, k = D.fade(z + 3), D.k
    _, s, _ = D.box(x, w, z, dy=dy, d=6, fade=f, edge=0.85, mat=r.choice((D.mat, D.rib)))
    s.ledge(z - 0.8 * k, w=0.45); s.seam(w * r.uniform(0.3, 0.7), D.low, z, 0.4)
    if r.random() < 0.7:
        D.box(x + w * 0.2, w * 0.5, z + r.uniform(0.6, 1.4) * k, z, dy=dy + 1, d=2, fade=f, edge=0.6)
    aerial(D, x + w * r.uniform(0.2, 0.8), z, r.uniform(2, 5), dy + 1, f)
    for g in lights:
        panes(s, *g)


def road(D, x0, x1, z, dy=0.0, piers=()):
    """An elevated road: railing, beam, short windows of light under it, thick piers with corbels."""
    f, k, y = Fade(3, -19, 0.94, 1.0, True), D.k, D.y + dy
    _, w, _ = D.box(x0, x1 - x0, z, z - 1.75 * k, dy=dy, d=3.4, fade=f, edge=0)
    D.ink([(x0, y, z), (x1, y, z)], 0.85, f); D.ink([(x0, y, z - 1.75 * k), (x1, y, z - 1.75 * k)], 0.7, f)
    w.ledge(z - 0.35 * k, w=0.5); w.strip(0, x1 - x0, z - 1.75 * k, z - 1.35 * k)
    D.box(x0, x1 - x0, z - 1.75 * k, z - 2.9 * k, dy=dy + 1.0, d=2.2, fade=f, mat=D.dark, edge=0)
    D.ink([(x0, y, z + 0.95 * k), (x1, y, z + 0.95 * k)], 0.85, f); D.ink([(x0, y, z + 0.5 * k), (x1, y, z + 0.5 * k)], 0.45, f)
    x = x0 + 0.6
    while x < x1:
        D.pole(x, z, z + 1.0 * k, 0.2 * k, dy, f); x += 2.45 * k
    x = x0 + 2
    while x < x1 - 4 * k:
        if r.random() < 0.62:
            D.lamp(x, x + r.uniform(1.8, 3.0) * k, z - 2.35 * k, z - 2.05 * k, C + r.choice(("cream", "peach", "cream")), dy + 0.85, f)
        x += r.uniform(5.5, 9.5) * k
    for x in piers:
        D.card([(x - 2.3 * k, z - 1.8 * k), (x + 2.3 * k, z - 1.8 * k), (x + 1.4 * k, z - 4.6 * k), (x - 1.4 * k, z - 4.6 * k)], dy + 0.3, f, edge=0.7)
        _, p, _ = D.box(x - 1.4 * k, 2.8 * k, z - 4.5 * k, dy=dy + 0.3, d=2.6, fade=f, edge=0.75); p.strip(0, 0.7 * k, D.low, z - 4.6 * k)
        u = x + 4.6 * k                                                # a lamp beside every pier
        D.pole(u, z, z + 4.4 * k, 0.17 * k, dy + 0.4, f); D.beam((u, z + 4.4 * k), (u - 1.5 * k, z + 4.6 * k), 0.15 * k, dy + 0.4, f); D.lamp(u - 1.7 * k, u - 0.8 * k, z + 4.25 * k, z + 4.45 * k, C + "cream", dy + 0.3, f)


# ---------------------------------------------------------------- the layers, the farthest first
def farthest():
    D = Depth(S, "d", 192, C + "d", C + "d_dark", cap=80, foot=8, steps=14, sink=0.92, curve=1.15, line=0)
    for x, w, h, dy in ((-118, 16, 58, 2), (-99, 10, 84, 6), (-85, 7, 66, 0), (-77, 5, 78, 0), (-69, 9, 46, 1), (-52, 14, 72, 6), (-36, 8, 52, 0), (-27, 17, 94, 8), (-6, 10, 62, 2), (6, 15, 80, 7), (24, 8, 102, 9),
                        (36, 12, 56, 1), (51, 16, 88, 7), (69, 7, 68, 3), (80, 14, 50, 0), (96, 9, 92, 8), (108, 16, 64, 2), (127, 8, 82, 6), (138, 13, 54, 0), (154, 10, 98, 9), (167, 15, 70, 3), (185, 8, 86, 7),
                        (196, 13, 60, 1), (211, 9, 76, 5), (221, 9, 48, 0)):
        f = D.fade(h)
        D.box(x, w, h, dy=dy, d=3, edge=0)
        D.box(x + w * r.uniform(0.05, 0.3), w * 0.5, h + r.uniform(2, 6), h, dy=dy, d=2, edge=0, fade=f)
        if r.random() < 0.6:
            D.box(x + w - 0.1, w * 0.4, h * r.uniform(0.7, 0.88), dy=dy, d=2, edge=0, fade=D.fade(h * 0.8))
        if r.random() < 0.7:
            D.pole(x + w * r.uniform(0.2, 0.6), h, h + r.uniform(9, 20), 0.45, dy, f)
        if r.random() < 0.4:
            z = min(h, 70) - r.uniform(5, 16)
            for i in range(r.choice((2, 3))):
                D.lamp(x + 1.2 + 1.5 * i, x + 2.4 + 1.5 * i, z - 0.8, z, C + r.choice(("peach_b", "peach_b", "green_b")), dy - 0.2, f)
    D.done()


def third():
    D = Depth(S, "c", 150, C + "c", C + "c_dark", cap=66, foot=6, steps=18, sink=0.9, curve=1.2, line=0.5)
    for x, w, h, dy, right, n in ((-120, 12, 62, 3, True, 3), (-104, 15, 78, 9, False, 3), (-88, 10, 40, 0, True, 2), (-60, 12, 52, 2, True, 3), (-44, 9, 36, 0, False, 2), (-33, 13, 68, 5, True, 3), (20, 9, 58, 4, False, 2),
                                  (33, 10, 74, 6, True, 2), (74, 10, 63, 3, False, 3), (88, 9, 46, 0, True, 2), (101, 19, 70, 6, True, 4), (124, 11, 56, 2, False, 3), (138, 14, 80, 9, True, 3), (156, 9, 48, 0, False, 2),
                                  (170, 13, 66, 5, True, 3), (186, 11, 54, 1, True, 2), (200, 16, 76, 8, False, 3), (219, 10, 60, 3, True, 3)):
        stepped(D, x, w, h, dy, right, n, r.choice((1, 1, 2)))
    D.done()


def second():
    """The tall dark ones, most of them higher than the picture."""
    D = Depth(S, "t", 108, C + "t", C + "t_dark", C + "t_roof", cap=62, foot=15, steps=34, sink=0.92, curve=1.3, soft=True, line=0.7)
    D.rib = C + "t_rib"
    # the owner's picture: the one with the double line of light, a dark one beside it; on the right the one with the wide windows and the one with the thin lines
    a = tall(D, -17, 19.5, 92, 2)
    line(a[1], 5.0, 56, "peach", 1.4, 0.4, 7.6, 0.35, 8.4, 0.3, 6); line(a[1], 7.4 * 0.98, 55, "peach", 1, 0.4, 4.4, 0.5, 2.6, 0.5, 1.2, 0.4, 8); line(a[2], 2.6, 53, "green", 1.6, 0.25, 1.2, 0.2, 3.2)
    panes(a[0], 1.2, 48, 1, 2, "peach", 0.9, 0.9)
    b = tall(D, 5, 16, 74, 5, ((0.0, 0.4, 3, 0.0), (0.38, 0.74, 0, 1.4), (0.72, 1.0, 11, 2.6)))
    dashes(b[1], 3.0, 57, "cream", 5); panes(b[0], 1.6, 46, 3, 1, "peach", 0.9, 0.6)
    c = tall(D, 43, 21, 96, 1, ((0.0, 0.17, 12, 3.0), (0.15, 0.62, 0, 0.0), (0.60, 0.84, 5, 1.2), (0.82, 1.0, 20, 3.2)))
    panes(c[1], 4.4, 59.5, 3, 4, "peach", 1.35, 1.0); line(c[1], 1.2, 60, "peach", 6.5, 0.4, 1.2); dashes(c[2], 2.0, 54, "green", 4)
    d = tall(D, 70, 17, 86, 3, ((0.0, 0.5, 0, 0.0), (0.48, 0.80, 2, 0.7), (0.78, 1.0, 13, 2.2)))
    line(d[0], 3.4, 52, "green", 10, 0.6, 1); dashes(d[0], 6.6, 58, "cream", 16, 0.28, 0.85, 1.45); dashes(d[1], 3.2, 57, "peach", 7, 0.28, 0.9, 1.5)
    e = tall(D, 104, 19, 95, 4)
    line(e[1], 2.0, 57, "violet", 9, 0.5, 5, 0.4, 2); panes(e[2], 1.4, 50, 2, 5, "peach", 0.85, 0.75); line(e[1], 5.0, 50, "peach", 3.4, 0.4, 8)
    g = tall(D, 126, 12, 66, 0, ((0.0, 0.62, 0, 0.0), (0.6, 1.0, 7, 1.6)))
    dashes(g[0], 2.0, 60, "cream", 9); panes(g[1], 1.2, 47, 2, 1, "green", 0.9, 0.6)
    h = tall(D, 150, 21, 90, 3, ((0.0, 0.28, 6, 1.6), (0.26, 0.5, 14, 2.6), (0.48, 0.82, 0, 0.0), (0.8, 1.0, 9, 2.0)))
    line(h[2], 2.0, 58, "peach", 12, 0.5, 4, 0.4, 7); line(h[2], 3.6, 58, "peach", 5, 0.4, 9, 0.4, 3); panes(h[0], 1.4, 49, 3, 2, "green", 0.95, 0.7); dashes(h[3], 1.6, 52, "cream", 6)
    i = tall(D, 178, 14, 99, 5, ((0.0, 0.34, 8, 1.8), (0.32, 1.0, 0, 0.0)))
    line(i[1], 6.6, 55, "green", 2, 0.3, 2, 0.3, 6); line(i[1], 1.8, 60, "cream", 14, 0.6, 3)
    j = tall(D, 206, 18, 82, 2)
    panes(j[1], 1.6, 58, 3, 3, "peach", 1.2, 0.95); line(j[2], 1.7, 55, "violet", 4, 0.4, 10); line(j[1], 5.2, 44, "peach", 6)
    m = tall(D, -68, 17, 94, 3, ((0.0, 0.3, 11, 2.2), (0.28, 0.72, 0, 0.0), (0.70, 1.0, 5, 1.4)))
    line(m[1], 2.2, 59, "peach", 6, 0.4, 11, 0.4, 2); dashes(m[1], 5.4, 53, "green", 7); panes(m[2], 1.3, 51, 2, 2, "cream", 0.9, 0.8)
    n = tall(D, -92, 15, 72, 0, ((0.0, 0.55, 0, 0.0), (0.53, 1.0, 9, 1.8)))
    panes(n[0], 2.0, 59, 4, 1, "peach", 1.0, 0.65); line(n[0], 6.2, 54, "violet", 7, 0.4, 3); dashes(n[1], 2.4, 48, "cream", 8)
    o = tall(D, -119, 20, 97, 4)
    line(o[1], 2.4, 60, "green", 5, 0.4, 7); line(o[1], 4.4, 58, "peach", 9, 0.4, 5, 0.4, 1.2); panes(o[2], 1.4, 52, 2, 4, "peach", 0.9, 0.85); dashes(o[0], 1.6, 48, "cream", 5)
    D.done()


def first():
    D = Depth(S, "a", 88, C + "a", C + "a_dark", C + "a_roof", cap=36, foot=-17, steps=36, sink=0.95, curve=1.2, soft=True, line=0.8, low=-55)
    D.rib = C + "a_rib"
    # the owner's picture from the left: a turned one with four groups of windows, the one with the tall screen, the gate, the one with the yellow bars and its lower wing
    w, s = turned(D, -25, -14.2, -7.6, 33.5, 5, 8, 1)
    f = D.fade(33.5)
    clutter(D, -23, -13, 33.5, 5, f, 5); clutter(D, -14, -9, 33.3, 6, f, 1, 2); wing(D, -28.6, 4.2, 24.6, 4, ((0.7, 21.6, 1, 3, "peach", 0.8, 1.1),))
    panes(w, 5.4, 30.4, 6, 2, "green", 0.92, 0.62); panes(w, 2.2, 24.6, 5, 2, "peach", 1.05, 0.72); panes(w, 9.2, 26.4, 1, 4, "amber", 0.85, 1.25); panes(w, 0.9, 30.8, 2, 1, "green", 1.0, 0.7); panes(w, 0.9, 29.4, 1, 2, "green_b", 0.5, 1.7)
    panes(s, 2.6, 26.4, 2, 3, "peach", 1.3, 1.35); panes(s, 3.4, 19.4, 1, 3, "peach", 0.9, 1.7)
    w, s = turned(D, -8.2, 4.8, 21, 25.6, 6, 2, 2)
    f = D.fade(25.6)
    wing(D, -7.4, 4, 27.0, 7); clutter(D, -3, 4, 25.4, 6, f, 2); clutter(D, 9, 20, 25.6, 4.5, f, 5)
    panes(w, 5.6, 22.6, 4, 1, "amber", 2.1, 0.55); panes(w, 10.2, 18.8, 2, 2, "amber", 1.0, 4.6, 0.3, 0); panes(s, 6.6, 23.6, 5, 1, "cream", 1.2, 0.55)
    screen(s, 4.0, 13.2, -4, 21.4, "screen"); s.strip(0, 3.0, D.low, 24.7, D.rib, 0.05); panes(s, 14.6, 3.6, 1, 4, "amber", 0.6, 1.9)
    gate(D, 20.6, 33.4, 13.6, 23.6, 4); D.box(20.8, 3.4, 13.8, dy=4.5, d=5, fade=D.fade(23)); D.box(30.6, 3.0, 13.8, dy=4.5, d=5, fade=D.fade(23))
    w, s = turned(D, 33, 38, 52, 34, 4, 2.4, 1, 3.4)
    f = D.fade(34)
    wing(D, 30.4, 3.4, 28.4, 3); clutter(D, 34, 37, 33.8, 5, f, 1); clutter(D, 42, 51, 34, 4, f, 5, 0)
    panes(s, 1.4, 27.4, 1, 2, "amber", 1.0, 5.4, 0.25, 0); panes(s, 7.0, 26.4, 1, 2, "amber", 1.0, 5.2, 0.25, 0); panes(s, 9.2, 26.4, 1, 2, "amber", 1.0, 5.2, 0.25, 0); panes(w, 1.0, 26.6, 3, 1, "cream", 1.5, 0.6)
    w, s = turned(D, 49, 52.5, 70, 30.6, 5, 1.6, 4)
    clutter(D, 54, 69, 30.6, 6, D.fade(30.6), 5, 0, True); panes(s, 3.0, 28.4, 7, 2, "green", 1.45, 0.62); panes(s, 1.6, 18.0, 3, 1, "violet", 1.3, 0.8); panes(s, 12.0, 22.0, 1, 3, "peach", 0.9, 1.2)
    wing(D, 69.6, 5.2, 21.4, 5, ((1.0, 18.6, 2, 1, "amber", 1.3, 0.7), (1.0, 15.2, 1, 3, "peach", 0.7, 1.1)))
    # to the right of it
    w, s = turned(D, 86, 99, 107, 23, 3, 8, 1); f = D.fade(23)
    clutter(D, 87, 98, 23, 4, f, 5, 0, True); clutter(D, 98, 104, 22.9, 6, f, 1, 2); wing(D, 82.4, 4.4, 15.6, 3, ((0.8, 13.0, 2, 2, "peach", 1.1, 0.8),))
    panes(w, 2.0, 20.4, 5, 1, "peach", 1.5, 0.7); panes(w, 8.6, 17.4, 3, 2, "cream", 1.0, 0.75); panes(w, 1.2, 14.4, 1, 3, "green", 0.7, 1.5); panes(s, 3.0, 18.0, 2, 3, "amber", 1.3, 1.3)
    w, s = turned(D, 131, 136, 152, 31, 6, 2.4, 1, 2.6); f = D.fade(31)
    clutter(D, 140, 151, 31, 4, f, 5); screen(s, 6.0, 12.2, 5, 26, "pink"); panes(s, 1.2, 26.6, 2, 2, "amber", 1.2, 0.9); panes(w, 1.6, 24, 2, 4, "peach", 1.3, 1.0); panes(s, 13.4, 22, 1, 4, "green", 0.8, 1.1)
    wing(D, 151.4, 5.6, 24.2, 4, ((1.2, 21.4, 3, 1, "peach", 1.1, 0.7),)); wing(D, 156.6, 3.8, 17.0, 5, ((0.8, 14.0, 1, 3, "green", 0.8, 1.0),))
    gate(D, 107, 131.5, 11.4, 18.6, 5, "amber"); D.box(117, 3.4, 11.6, dy=6, d=4, fade=D.fade(18.6))
    w, s = turned(D, 163, 179, 188, 36, 4, 8, 1); f = D.fade(36)
    clutter(D, 164, 178, 36, 5, f, 6); clutter(D, 176, 184, 35.8, 7, f, 1, 3); wing(D, 159.8, 3.8, 29.6, 4, ((0.7, 26.6, 1, 4, "amber", 0.8, 1.1),))
    panes(w, 2.2, 32.6, 7, 2, "green", 1.05, 0.62); panes(w, 11.0, 28.6, 1, 4, "peach", 0.9, 1.25); panes(w, 3.0, 26.4, 4, 2, "peach", 1.1, 0.72); panes(w, 6.0, 20.6, 5, 1, "violet", 1.3, 0.7); panes(s, 3.0, 29, 2, 3, "peach", 1.3, 1.3)
    w, s = turned(D, 209, 213, 229.4, 27, 5, 2, 2, 3); f = D.fade(27)
    clutter(D, 216, 228, 27, 5, f, 5, 2); panes(s, 1.0, 21, 1, 2, "amber", 1.0, 4.4, 0.25, 0); panes(s, 5.6, 23.6, 5, 1, "peach", 1.4, 0.7); panes(s, 11.4, 19.6, 3, 2, "green", 1.0, 0.7); panes(s, 4.6, 18, 1, 3, "peach", 0.8, 1.2)
    wing(D, 203.6, 5.8, 19.8, 4, ((1.4, 17.0, 2, 2, "cream", 1.1, 0.7),)); wing(D, 199.8, 4, 13.4, 5, ((0.8, 10.8, 1, 2, "peach", 0.8, 1.1),))
    # and to the left of the picture
    w, s = turned(D, -118, -104, -97, 28, 3, 7, 1); f = D.fade(28)
    clutter(D, -117, -105, 28, 4, f, 5, 0, True); clutter(D, -105, -99, 27.8, 6, f, 1, 2); panes(w, 2.0, 25, 6, 2, "peach", 1.05, 0.66); panes(w, 9.4, 21, 2, 2, "amber", 1.0, 3.6, 0.3, 0); panes(w, 2.6, 19.6, 3, 1, "green", 1.4, 0.7)
    panes(s, 2.4, 22, 2, 3, "cream", 1.2, 1.2)
    w, s = turned(D, -71, -66, -50, 30.4, 6, 2.2, 1, 2.8); f = D.fade(30.4)
    clutter(D, -62, -51, 30.4, 4, f, 5, 0, True); screen(s, 8.4, 13.6, 6, 25.4, "screen"); panes(s, 2.0, 26.4, 4, 1, "peach", 1.2, 0.7); panes(s, 3.0, 21.4, 1, 2, "amber", 1.0, 4.2, 0.25, 0); panes(w, 1.4, 23, 2, 3, "green", 1.2, 0.9)
    wing(D, -50.6, 4.8, 23.0, 4, ((1.0, 20.2, 1, 4, "amber", 0.8, 1.1),)); wing(D, -46.0, 3.4, 15.0, 5)
    gate(D, -97.5, -70.5, 9.6, 16.4, 5); D.box(-86, 3.2, 9.8, dy=6, d=4, fade=D.fade(16))
    # low ones, down to the haze
    group(D, -118, 0, (7, 8.2), (5, 4.6)); group(D, -95, 1, (5, 3.4), (8, 7.4), (4, 5.2)); group(D, -42, 0, (6, 9.8), (7, 6.0), (5, 2.4)); group(D, -3.4, 0, (6, 7.4), (5.4, 4.4), (2.4, 1.4)); group(D, 22.6, 2, (4.4, 9.0), (3.4, 5.6))
    group(D, 55, 0, (5, 3.0), (8, 6.8)); group(D, 72, 1, (4, 11.6), (6, 7.0), (4, 3.6)); group(D, 106, 1, (6, 4.0), (5, 8.4), (7, 5.4)); group(D, 152, 0, (4.6, 9.4), (6, 5.6)); group(D, 187, 1, (6, 11.0), (7, 7.2), (5, 4.2)); group(D, 215, 0, (8, 5.4), (4, 2.6))
    D.done()
    # the road runs before them, behind a few low ones
    R = Depth(S, "road", 83, C + "road", C + "road_dark", C + "road_roof", steps=24, line=0.8, low=-50)
    road(R, LEFT, RIGHT, -0.6, 0, (-109, -89, -69, -49.5, -30, -10.5, 9, 28.5, 48, 67.5, 87, 107, 127, 147, 167, 187, 207, 226))
    R.done()
    F = Depth(S, "front", 80.4, C + "a", C + "a_dark", C + "a_roof", steps=28, line=0.8, low=-50)
    F.rib = C + "a_rib"
    group(F, -84, 0, (6, 4.8), (5, 2.0)); group(F, 34, 0, (4, 1.8), (7, 5.4), (4, 3.2)); group(F, 95, 0, (8, 3.4), (4, 6.4)); group(F, 173, 0, (5, 5.8), (6.4, 2.6)); group(F, -62, 0.4, (6, 1.6), (4, 3.0)); group(F, 137, 0.4, (4, 2.2), (6, 1.0)); group(F, 212, 0, (5, 3.8), (4, 1.4))
    # roofs that are nearly gone in the mist, between the piers
    for x, *each in ((-106, (7, -7), (9, -10.5)), (-46, (10, -9.5), (5, -6)), (-20, (6, -12), (8, -8), (4, -10.5)), (14, (9, -7), (5, -11)), (53, (8, -11)), (70, (5, -6.5), (9, -9.5), (4, -12)),
                     (111, (10, -10), (5, -7)), (151, (7, -8), (8, -11.5)), (190, (9, -6.5), (6, -9.5))):
        for i, (w, z) in enumerate(each):
            low_house(F, x, w + 0.1, z, 0.1 * i, 1 if (i + len(each)) % 2 else 0, 2 if w > 5 else 1, 2.2)
            x += w
    F.done()


def air():
    rows = [C + "mist_" + k for k in "abcdef"]
    with S.part("haze", line=0, cast=0, sun=0) as p:
        veil(p, 189, -14, 40, rows); veil(p, 146, -14, 30, rows); veil(p, 105.5, -14, 24, rows); veil(p, 97, -20, 6, rows[1:])
        for i in range(14):
            bank(p, r, r.uniform(LEFT, RIGHT - 56), r.choice((188.5, 145.5, 105)), r.uniform(-6, 18), r.uniform(24, 56), r.uniform(1.4, 3.0), rows[4])


farthest(); third(); second(); first(); air(); lines_first(S)

if __name__ == "__main__":
    S.save()
