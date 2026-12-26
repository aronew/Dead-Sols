"""The roof shrine: a small shrine on a flat roof between high houses, in the rain. REBUILD=1 art/place.sh shrine

Its grid is game/rooms/shrine_01.json: 28 wide, level wet ground, open sky, closed on the right by the wall of the next house.
The picture is read from left to right: the red gate before the pale city, two stone lanterns, two foxes on one stone, and before the dark
doors of the little shrine stands what there is to find, one thing or two. Both beams of the gate can be stood on. The end of the roof,
from x 21.7 on, is empty before the blind wall: there stands the capsule (art/blender/capsule.py).
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import crowns, sag, smooth, window, windows
from place_kit import RIM, Place, bend, circle, rect, rounded
from road_parts import capsule_shade

S = Place("shrine", seed=7, palette="station")
S.wide(28)
S.mirror(-4, 32, 0, 14, deep=2.0, px=40)
S.doors(0, 28, None)
S.dry(13.5, 21.6, 4.4, 3.4, 9.0)
F, END, BACK = -1.5, 25.0, 4.7                                             # the front of the roof, the wall on the right, the parapet at its back
CX = 17.55                                                                 # the middle of the shrine. It stands further back, so it looks as if it were right behind x = 17.3
RED, WOOD, COPPER = "palmhouse_red", "small1_wood", "store_sign"
HALF, DOOR = 3.1, 1.47                                                      # half as wide as the shrine and as its doors
BAYS = ((CX - HALF + 0.43, CX - DOOR - 0.30), (CX + DOOR + 0.30, CX + HALF - 0.43))      # the lattice windows, the light behind them
R = S.rng
MID = 8.5                                                                  # the middle of the gate
GATE = (MID - 1.75, MID + 1.75)
LAMPS = ((8.95, 2.30, 1.0), (12.85, 1.80, 1.0))                               # x, depth, size. They line the way, one is seen through the gate


def oval(p, x, y, a, b, mat, z=0.0, n=32):
    p.poly([(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n), z + 0.014) for i in range(n)], mat)


# ================================================================== the roof she walks on
def roof():
    with S.part("roof", floor=1) as p:
        p.ground([(-10, 0), (END, 0)], F, BACK + 0.3, deep=0.75, top="deck", side="edge")
        def slabs(x0, x1, y0, y1, step):                                   # big smooth slabs: they are what mirrors the light
            x = x0
            while x < x1 - 0.3:
                w = min(R.uniform(*step), x1 - x)
                w = x1 - x if x1 - x - w < step[0] * 0.6 else w
                k = [R.uniform(0.0, 0.05) for _ in range(4)]
                p.poly([(x + 0.045 + k[0], y0 + 0.035, 0.010), (x + w - 0.045 - k[1], y0 + 0.035, 0.010), (x + w - 0.045 - k[2], y1 - 0.035, 0.010), (x + 0.045 + k[3], y1 - 0.035, 0.010)], "floor")
                x += w
        slabs(2.6, 23.4, -1.26, 0.98, (1.7, 2.6))
        for a, b in ((0.98, 2.15), (2.15, 3.3), (3.3, 4.5)):
            slabs(MID - 1.2, MID + 1.2, a, b, (2.4, 2.4))
        for a, b in ((0.98, 2.1), (2.1, 3.2)):
            slabs(CX - 1.35, CX + 1.35, a, b, (1.2, 1.5))
    with S.part("roof behind the shrine") as p:
        p.box(13.5, END, BACK + 0.3, 9.6, -0.75, 0, "deck"); p.box(13.5, END, 9.3, 9.6, 0, 0.92, "edge", skip="b")
    with S.part("house below") as p:
        p.below([(-10, 0), (END + 14, 0)], F + 0.22, 9.6, -16, "under", 0.75)
        for z in (-2.1,):
            p.box(-10, END + 14, F + 0.10, F + 0.22, z - 0.16, z, "under", skip="k")
        for x in (-6.0, -2.4, 1.2, 4.8, 8.4, 12.0, 15.6, 19.2, 22.8, 26.4):
            p.box(x, x + 0.5, F + 0.08, F + 0.22, -16, -0.75, "under", skip="ktb")
        for x in (3.2, 11.1, 20.3):
            p.drip(x, -0.78, F + 0.22, 1.1, "under_drip", 0.05)
    with S.part("railing") as p:
        for a, b in ((-10, MID - 1.72), (MID + 1.72, 14.2)):
            p.box(a, b, BACK - 0.06, BACK + 0.3, 0, 0.17, "edge", skip="b")
            p.railing(a + 0.1, b + (0.06 if a < 0 else -0.1), BACK + 0.12, 0.17, "navy", h=0.95, step=1.75, r=0.045) if a < 0 else p.railing(a - 0.06, b - 0.1, BACK + 0.12, 0.17, "navy", h=0.95, step=1.75, r=0.045)
        for x in (MID - 1.5, MID + 1.5):                                   # two stone posts: here the stairs come up from the street, through the gate
            p.box(x - 0.17, x + 0.17, BACK - 0.08, BACK + 0.28, 0, 1.28, "stone", skip="b"); p.box(x - 0.22, x + 0.22, BACK - 0.13, BACK + 0.33, 1.28, 1.36, "stone")
            p.extrude([(x - 0.17, 1.36), (x + 0.17, 1.36), (x, 1.56)], "xz", BACK - 0.08, BACK + 0.28, "stone")


# ================================================================== what the wet path shows
def reflections():
    """The path is a mirror, but a low one: of a thing behind it one would only see the foot. So the reflections are painted, the way a
    background painter does it: a streak of its own light under every lamp, red under the gate. These faces look away from the viewer,
    who therefore never sees them; the mirror picture takes them. It knows only the first 255 rows of the palette: what has a later one is open sky in it."""
    lie = lambda x: 16.45 + (x - 16.45) * 0.83                            # where a thing that stands as deep as the shrine lies in it
    with S.part("what the wet path shows", sun=0, cast=0, line=0) as p:
        def streak(x0, x1, z0, z1, mat, k=0):
            y = 1.0095 - 0.0018 * k                                       # just deep enough for the mirror, before everything else
            p.poly([(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], mat)
        streak(lie(CX - HALF) - 0.2, lie(CX + HALF) + 0.2, 0.14, 1.3, "wood_dark")
        for u, v in BAYS:
            streak(lie(u), lie(v), 0.22, 1.3, "pane_dim", 1); streak(lie(u) + 0.16, lie(v) - 0.16, 0.30, 1.3, "pane_lit", 2)
        streak(24.55, 32, 0.0, 1.3, "wall")
        for x in GATE:
            streak(x - 0.29, x + 0.29, 0.12, 1.3, "ferry_red", 2)
        for x, _, k in LAMPS:
            streak(x - 0.40 * k, x + 0.40 * k, 0.10, 1.3, "pane_dim", 3); streak(x - 0.23 * k, x + 0.23 * k, 0.14, 1.3, "lamp", 4)


# ================================================================== the red gate
def gate():
    c, y = MID, 1.32
    with S.part("gate posts") as p:
        for s, x in zip((-1, 1), GATE):
            p.cyl((x, y, 0.9), (x - s * 0.05, y, 5.365), 0.235, RED, 18, r2=0.20)
            p.lathe(x, y, [(0.285, 0.10), (0.285, 0.84), (0.25, 0.92)], "navy", 18)
            p.box(x - 0.46, x + 0.46, y - 0.375, y + 0.45, 0, 0.13, "stone", skip="b")
        p.box(c - 0.17, c + 0.17, y - 0.08, y + 0.14, 4.02, 5.40, RED)
        p.box(c - 0.43, c + 0.43, y - 0.38, y - 0.10, 4.40, 5.54, "navy", skip="k")
        p.mark(rounded(c - 0.34, c + 0.34, 4.49, 5.45, 0.04, 2), y - 0.38, "hall_gold", 0.004); p.mark(rounded(c - 0.29, c + 0.29, 4.54, 5.40, 0.03, 2), y - 0.38, "navy", 0.008)
        p.mark([(c + a, 4.94 + b) for a, b in drop(1.0)], y - 0.38, "hall_gold", 0.012)
    with S.part("lower beam", floor=2) as p:                               # it runs before the posts, so its pale rim is one line
        a, b, z = c - 2.5, c + 2.5, 4.045
        p.box(a, b, y - 0.25, y + 0.25, z - 0.44, z - RIM, RED, skip="t"); p.box(a, b, y - 0.27, y + 0.27, z - RIM, z, "lip", top=RED, bottom=RED)
    with S.part("upper beam", floor=2) as p:
        a, b, z = c - 3.5, c + 3.5, 6.175
        rise = lambda u: 0.34 * max(0.0, (abs(u - c) - 2.25) / 1.25) ** 2.3
        us = [a + (b - a) * i / 20 for i in range(21)]
        lean = lambda u, k: u + (k if u > c else -k) * (abs(u - c) / 3.5) ** 6
        band = lambda lo, hi, k0, k1: [(lean(u, k0), z + lo + rise(u)) for u in us] + [(lean(u, k1), z + hi + rise(u)) for u in us[::-1]]
        p.extrude(band(-0.82, -0.44, -0.42, -0.30), "xz", y - 0.26, y + 0.20, RED, smooth=True)
        p.extrude(band(-0.44, -0.10, -0.22, 0.02), "xz", y - 0.30, y + 0.28, "navy", smooth=True)
        p.extrude(band(-0.10, 0.0, 0.03, 0.05), "xz", y - 0.33, y + 0.31, "lip", smooth=True)


def drop(k):
    """The sign of the shrine: a drop of rain."""
    return [(0.0, 0.34 * k)] + [(0.20 * k * math.cos(math.radians(a)), k * (-0.06 + 0.20 * math.sin(math.radians(a)))) for a in range(30, -211, -20)]


# ================================================================== lanterns, foxes, pine
def lantern(p, light, x, y, k=1.0):
    B = lambda a, b, c, d, z0, z1, mat, **own: p.box(x + a * k, x + b * k, y + c * k, y + d * k, z0 * k, z1 * k, mat, **own)
    L = lambda prof, n, mat="stone": p.lathe(x, y, [(r * k, z * k) for r, z in prof], mat, n)
    B(-0.40, 0.40, -0.36, 0.36, 0, 0.15, "stone", skip="b")
    L([(0.32, 0.15), (0.27, 0.27), (0.16, 0.36), (0.145, 0.62), (0.145, 1.02), (0.20, 1.14)], 14)
    L([(0.24, 1.14), (0.40, 1.26), (0.40, 1.34)], 6)
    light.box(x - 0.215 * k, x + 0.215 * k, y - 0.215 * k, y + 0.215 * k, 1.34 * k, 1.78 * k, "lamp", skip="tb")
    for a in (-0.25, 0.18):
        for c in (-0.25, 0.18):
            B(a, a + 0.07, c, c + 0.07, 1.34, 1.78, "stone", skip="tb")
    B(-0.02, 0.02, -0.245, -0.215, 1.34, 1.78, "stone", skip="ktb"); B(-0.18, 0.18, -0.245, -0.215, 1.54, 1.58, "stone", skip="klr")
    L([(0.58, 1.78), (0.56, 1.86), (0.30, 2.04), (0.13, 2.14)], 6)
    L([(0.08, 2.14), (0.12, 2.22), (0.10, 2.31), (0.01, 2.42)], 10)


def lanterns():
    with S.part("stone lanterns") as p, S.part("light of the lanterns", sun=0) as q:
        for x, y, k in LAMPS:
            lantern(p, q, x, y, k)
    with S.part("light round the lanterns", sun=0, line=0) as p:
        for x, y, k in LAMPS:
            for i, r in enumerate((1.06, 0.82)):
                p.mark(circle(x, 1.56 * k, r * k, 40), y + 0.45 - 0.03 * i, "small1_halo", 0.01)
    with S.part("light of the lanterns on the ground", sun=0, floor=1, line=0) as p:
        for x, y, k in LAMPS:
            oval(p, x, y, 1.05 * k, 0.78, "small1_pool")


def fox(p, x, y, z, way, k=1.0):
    """A stone fox that sits upright. way: 1, it looks to the right."""
    P = lambda q: [(x + way * a * k, z + b * k) for a, b in q]
    tail = smooth([(-0.30, 0.06), (-0.60, 0.16), (-0.80, 0.52), (-0.70, 0.96), (-0.74, 1.30), (-0.88, 1.62), (-0.58, 1.44), (-0.44, 1.10), (-0.46, 0.74), (-0.36, 0.46)], 4)
    p.extrude(P(tail), "xz", y + 0.02, y + 0.20, "stone")
    p.wire([(a, y + 0.01, b) for a, b in P(smooth([(-0.62, 0.36), (-0.62, 0.70), (-0.56, 1.02), (-0.66, 1.34)], 4))], 0.6)
    body = smooth([(0.02, 0.0), (-0.38, 0.0), (-0.47, 0.18), (-0.40, 0.46), (-0.22, 0.76), (-0.08, 1.02), (0.0, 1.22)], 4) + smooth([(0.30, 1.18), (0.36, 0.98), (0.34, 0.74), (0.28, 0.46), (0.27, 0.16), (0.44, 0.12), (0.47, 0.0)], 4)
    p.extrude(P(body), "xz", y - 0.20, y + 0.20, "stone")
    p.wire([(a, y - 0.21, b) for a, b in P(smooth([(0.04, 0.02), (0.10, 0.22), (0.02, 0.44), (-0.16, 0.52), (-0.26, 0.44)], 4))], 0.7)
    p.wire([(a, y - 0.21, b) for a, b in P([(0.12, 0.14), (0.27, 0.14)])], 0.5)
    head = [(0.0, 1.16), (-0.05, 1.30), (0.0, 1.46), (0.02, 1.52), (0.0, 1.86), (0.15, 1.60), (0.22, 1.59), (0.27, 1.90), (0.37, 1.56), (0.44, 1.45), (0.68, 1.33), (0.71, 1.27), (0.66, 1.21), (0.42, 1.19), (0.28, 1.10)]
    p.extrude(P(head), "xz", y - 0.15, y + 0.15, "stone")
    p.wire([(a, y - 0.16, b) for a, b in P([(0.40, 1.40), (0.31, 1.38), (0.25, 1.42)])], 1.0); p.wire([(a, y - 0.16, b) for a, b in P([(0.68, 1.24), (0.50, 1.25)])], 0.6)
    bib = smooth([(-0.06, 1.18), (0.13, 1.11), (0.34, 1.17), (0.45, 0.98), (0.36, 0.74), (0.18, 0.70), (0.02, 0.84), (-0.10, 1.02)], 3, True)[:-1]
    p.extrude(P(bib), "xz", y - 0.235, y + 0.235, "hall_leaf")
    p.wire([(a, y - 0.245, b) for a, b in P([(0.10, 1.06), (0.08, 0.86)])], 0.5); p.wire([(a, y - 0.245, b) for a, b in P([(0.26, 1.06), (0.28, 0.82)])], 0.5)


def foxes():
    """Two of them on one stone, beside the way: the big one looks to the shrine, the small one at whoever comes in. Two long cases can stand at
    14.6 and 20, and a weapon hangs in the air over each: so nothing tall is behind them."""
    x, y = 11.22, 2.95
    with S.part("foxes") as p:
        for r, d, a, b in ((1.06, 0.50, 0, 0.20), (0.92, 0.38, 0.20, 0.98), (1.02, 0.47, 0.98, 1.14)):
            p.box(x - r, x + r, y - d, y + d, a, b, "stone", **({"skip": "b"} if a == 0 else {}))
        fox(p, x + 0.26, y, 1.14, 1, 1.0); fox(p, x - 0.60, y - 0.10, 1.14, -1, 0.55)


def pine():
    x, y = 4.55, 2.7
    with S.part("pine, pot and trunk") as p:
        p.lathe(x, y, [(0.42, 0), (0.42, 0.10), (0.55, 0.34), (0.60, 0.62), (0.66, 0.64), (0.66, 0.76), (0.58, 0.76)], "navy_edge", 18)
        p.lathe(x, y, [(0.57, 0.70), (0.50, 0.80)], "bush_dark", 14)
        p.tube(bend([(x - 0.05, y, 0.7), (x + 0.34, y, 1.35), (x - 0.42, y + 0.05, 1.95), (x + 0.10, y, 2.60), (x + 0.90, y - 0.05, 3.05)], 0.5, 5), 0.17, "trunk", 10, r2=0.05)
        for a, b, c in (((x - 0.18, y, 1.80), (x - 0.70, y, 2.05), (x - 1.10, y, 2.02)), ((x + 0.05, y, 1.62), (x + 0.75, y - 0.05, 1.86), (x + 1.15, y, 1.84)), ((x + 0.05, y, 2.55), (x - 0.35, y, 2.95), (x - 0.62, y, 3.02))):
            p.tube(smooth([a, b, c], 4), 0.065, "trunk", 8, r2=0.03)
    with S.part("pine, needles", line=0.8) as p:
        for i, (u, v, w, h) in enumerate(((-1.12, 2.04, 1.25, 0.42), (1.18, 1.84, 1.15, 0.38), (-0.66, 3.02, 1.20, 0.44), (0.98, 3.04, 1.75, 0.60), (0.12, 3.50, 1.20, 0.46))):
            c, z = x + u, v
            top = [(c - w / 2 * math.cos(math.pi * k / 10), z + h * max(0.0, math.sin(math.pi * k / 10)) ** 0.8) for k in range(11)]
            low = [(c - w / 2, z), (c - w * 0.18, z - h * 0.20), (c + w * 0.22, z - h * 0.14), (c + w / 2, z)]
            q = crowns(R, top, 0.20) + crowns(R, low, 0.17)[::-1]
            q = q[:len(q)]
            y0 = y - 0.35 - 0.06 * i
            p.extrude(q, "xz", y0, y0 + 0.55, "bush")
            p.mark([(a, b) for a, b in low] + [(c + w * 0.36, z + h * 0.24), (c - w * 0.05, z + h * 0.10), (c - w * 0.36, z + h * 0.26)], y0, "bush_dark", 0.01)


# ================================================================== the shrine
def shrine():
    x0, x1 = CX - HALF, CX + HALF
    with S.part("shrine, base", floor=0) as p:
        p.box(x0 - 0.35, x1 + 0.35, 4.0, 9.4, 0, 0.55, "stone"); p.box(CX - 1.45, CX + 1.45, 3.62, 4.0, 0, 0.37, "stone"); p.box(CX - 1.6, CX + 1.6, 3.24, 3.62, 0, 0.18, "stone")
        p.box(x0 - 0.12, x1 + 0.12, 4.25, 9.2, 0.55, 0.80, WOOD)
        for i in range(1, 8):
            x = x0 - 0.12 + (x1 - x0 + 0.24) * i / 8
            p.wire([(x, 4.24, 0.58), (x, 4.24, 0.80)], 0.4)
    with S.part("shrine, house") as p:
        p.box(x0 + 0.15, x1 - 0.15, 5.7, 9.0, 0.8, 4.4, WOOD)
        for x in (x0 + 0.28, CX - DOOR - 0.15, CX + DOOR + 0.15, x1 - 0.28):      # posts
            p.box(x - 0.13, x + 0.13, 4.45, 4.71, 0.8, 4.12, WOOD); p.box(x - 0.13, x + 0.13, 5.55, 5.7, 0.8, 4.4, WOOD, skip="k")
            p.box(x - 0.18, x + 0.18, 4.40, 4.76, 0.8, 0.94, "store_brass", skip="b")
        p.box(x0 + 0.02, x1 - 0.02, 4.42, 4.70, 4.12, 4.42, WOOD); p.box(x0 + 0.1, x1 - 0.1, 5.5, 5.7, 3.72, 4.0, WOOD, skip="k")
        for a, b in ((CX - DOOR, CX - DOOR / 2), (CX - DOOR / 2, CX), (CX, CX + DOOR / 2), (CX + DOOR / 2, CX + DOOR)):      # the doors, shut and dark: before them a bright thing is seen well
            p.box(a + 0.015, b - 0.015, 5.62, 5.7, 0.86, 3.70, WOOD, skip="k")
            for z in (0.98, 3.46):
                p.box(a + 0.02, b - 0.02, 5.58, 5.62, z, z + 0.13, WOOD, skip="klr")
        for s in (-1, 1):
            p.box(CX + s * 0.10 - 0.04, CX + s * 0.10 + 0.04, 5.55, 5.62, 1.86, 2.60, "store_brass", skip="k")
    with S.part("light in the shrine", sun=0) as p:
        for a, b in BAYS:
            p.mark(rect(a, b, 1.10, 3.72), 5.69, "pane_dim", 0.0); p.mark(rect(a, b, 1.70, 3.72), 5.69, "pane_lit", 0.006); p.mark(rect(a, b, 2.55, 3.72), 5.69, "lamp", 0.012)
    with S.part("light from the lattice", sun=0, line=0) as p:             # it falls on the porch and down the steps
        for a, b in BAYS:
            p.poly([(a - 0.12, 4.26, 0.812), (b + 0.12, 4.26, 0.812), (b, 5.56, 0.812), (a, 5.56, 0.812)], "small1_pool")
    with S.part("lattice") as p:
        for a, b in BAYS:
            n = 5
            for i in range(n + 1):
                u = a + (b - a) * i / n
                p.box(u - 0.026, u + 0.026, 5.60, 5.66, 1.10, 3.72, WOOD, skip="ktb")
            for z in (1.10, 1.95, 2.80, 3.66):
                p.box(a, b, 5.58, 5.66, z - 0.03, z + 0.03, WOOD, skip="klr")
            p.box(a, b, 5.60, 5.7, 0.8, 1.07, WOOD, skip="k")
    rope(x0, x1)
    copper(x0, x1)


def rope(x0, x1):
    """A thick rope of rice straw: slanting strands, each lying a little over the one before, thick in the middle."""
    y, a, b = 4.12, x0 + 0.10, x1 - 0.10
    at = lambda t: (a + (b - a) * t, 4.14 - 0.34 * math.sin(math.pi * t))
    thick = lambda t: 0.085 + 0.185 * max(0.0, math.sin(math.pi * t)) ** 0.8
    ts, t = [], 0.012
    while t < 0.99:
        ts.append(t); t += (0.05 + 0.80 * thick(t)) / (b - a)
    with S.part("straw rope", sun=0, line=0.9) as p:
        for i, t in enumerate(ts):
            (x, z), r = at(t), thick(t)
            (u, v), (u2, v2) = at(max(0, t - 0.01)), at(min(1, t + 0.01))
            c, s = (u2 - u) / math.hypot(u2 - u, v2 - v), (v2 - v) / math.hypot(u2 - u, v2 - v)
            q, w = [], 0.04 + 0.62 * r
            for k in range(9):
                h = -1 + k / 4
                q.append((0.62 * r * h + w * max(0.0, 1 - h * h) ** 0.42, r * h))
            for k in range(8, -1, -1):
                h = -1 + k / 4
                q.append((0.62 * r * h - w * max(0.0, 1 - h * h) ** 0.42, r * h))
            q = [q[k] for k in range(len(q)) if k == 0 or math.hypot(q[k][0] - q[k - 1][0], q[k][1] - q[k - 1][1]) > 1e-4]
            q = q[:-1] if math.hypot(q[0][0] - q[-1][0], q[0][1] - q[-1][1]) < 1e-4 else q
            p.mark([(x + c * m - s * n, z + s * m + c * n) for m, n in q], y - 0.004 * i, "hall_gold", 0.0)
        for t in (0.20, 0.5, 0.80):                                        # tufts of straw
            (x, z), r = at(t), thick(t)
            p.lathe(x, y + 0.10, [(0.17, z - r - 0.50), (0.10, z - r - 0.14), (0.06, z - r + 0.06)], "hall_gold", 10)
    with S.part("shade of the rope", sun=0, line=0) as p:
        n = 24
        under, mid = [], []
        for i in range(n + 1):
            (x, z), r = at(i / n), thick(i / n)
            under.append((x, z - r)); mid.append((x, z - 0.30 * r))
        for i in range(n):
            p.mark([under[i], under[i + 1], mid[i + 1], mid[i]], y - 0.004 * len(ts) - 0.02, "small1_dark", 0.0)
    with S.part("paper zigzags", sun=0) as p:
        w, h, s, o = 0.21, 0.29, 0.07, 0.06
        for t in (0.09, 0.35, 0.65, 0.91):
            (x, z), r = at(t), thick(t)
            x, z = x - 0.17, z - r + 0.05
            t1, t2 = -0.74 * h, -1.48 * h
            q = [(0, 0), (w, -s), (w, t1 - s * o / w), (2 * w - o, t1 - s), (2 * w - o, t1 - h - s), (w, t1 - h - s * o / w), (w, t2 - h - s), (0, t2 - h), (0, t2), (w - o, t2 - s * (w - o) / w), (w - o, -h - s * (w - o) / w), (0, -h)]
            p.mark([(x + a, z + b) for a, b in q], y - 0.004 * len(ts) - 0.06, "hall_cream", 0.0)


def copper(x0, x1):
    """The roof: a broad front slope that flows out to the eaves, with corners that turn up, and a curved gable over the doors."""
    half = 3.88
    slope = [(3.62, 4.62), (3.95, 4.78), (4.40, 5.08), (4.90, 5.52), (5.40, 6.08), (5.85, 6.70), (6.20, 7.30)]      # depth, height
    side = [half - 0.02, half - 0.34, half - 0.66, half - 0.94, half - 1.14, half - 1.28, half - 1.36]
    lift = lambda t: 0.62 * max(0.0, (abs(t) - 0.52) / 0.48) ** 2.2
    curl = (1.0, 0.72, 0.44, 0.20, 0.06, 0.0, 0.0)                         # the turned up corners fade out towards the ridge
    at = lambda k, t: (CX + t * side[k], slope[k][0], slope[k][1] + 1.06 * curl[k] * lift(t))
    m = 24
    with S.part("copper roof") as p:
        rows = [p.pts([at(k, -1 + 2 * i / m) for i in range(m + 1)]) for k in range(7)]
        for A, B in zip(rows, rows[1:]):
            for i in range(m):
                p.face((A[i], A[i + 1], B[i + 1], B[i]), COPPER, True)
        for s in (-1, 1):                                                  # its ends, seen a little from the side
            for k in range(6):
                a, b = at(k, s), at(k + 1, s)
                c, d = (b[0] - s * 0.05, b[1] + 0.25, b[2] - 0.32), (a[0] - s * 0.05, a[1] + 0.25, a[2] - 0.32)
                p.poly([a, d, c, b] if s > 0 else [a, b, c, d], COPPER)
        n = 15
        for i in range(1, n):                                              # its seams
            t = 2 * i / n - 1
            p.wire([(x, y - 0.012, z + 0.014) for x, y, z in (at(k, t) for k in range(7))], 0.45)
        for k in (2, 4):
            p.wire([(x, y - 0.012, z + 0.014) for x, y, z in (at(k, -1 + 2 * i / m) for i in range(m + 1))], 0.4)
        # the edge of the eaves, thick, its ends turned up
        us = [-1 + 2 * i / 28 for i in range(29)]
        k = half + 0.02
        low = [(CX + t * k, 4.36 + lift(t)) for t in us]
        up = [(CX + t * (k + 0.05), 4.66 + 1.06 * lift(t)) for t in us]
        p.extrude(low + up[::-1], "xz", 3.42, 3.66, COPPER, side=COPPER)
        p.extrude([(a, b - 0.13) for a, b in low[2:-2]] + low[2:-2][::-1], "xz", 3.52, 3.66, WOOD, side=WOOD)
        p.poly([(CX - half + 0.2, 3.60, 4.36), (CX - half + 0.2, 6.4, 4.60), (CX + half - 0.2, 6.4, 4.60), (CX + half - 0.2, 3.60, 4.36)], WOOD)
        # the ridge
        b = side[-1]
        p.box(CX - b - 0.16, CX + b + 0.16, 5.98, 6.42, 7.22, 7.52, COPPER); p.box(CX - b - 0.26, CX + b + 0.26, 5.90, 6.50, 7.52, 7.62, COPPER)
        for i in range(5):                                                 # logs across it
            u = CX + (i - 2) * 0.92
            p.cyl((u, 5.70, 7.74), (u, 6.70, 7.74), 0.12, WOOD, 12, cap="store_brass")
        for s in (-1, 1):                                                  # crossed boards at its ends
            u = CX + s * (b + 0.10)
            for d in (-1, 1):
                p.extrude([(u - d * 0.10 - 0.07, 7.40), (u - d * 0.10 + 0.07, 7.40), (u + d * 0.42 + 0.07, 8.52), (u + d * 0.42 - 0.07, 8.62)], "xz", 5.86 + 0.09 * d, 5.95 + 0.09 * d, WOOD)
    with S.part("curved gable") as p:
        w = 1.95
        bell = lambda t: 0.98 * (0.5 + 0.5 * math.cos(math.pi * min(1.0, abs(t) * 1.02))) ** 1.15 + 0.16 * max(0.0, abs(t) - 0.72) / 0.28 * 0.8
        ts = [-1 + 2 * i / 32 for i in range(33)]
        out = [(CX + t * w, 4.62 + bell(t) + 0.17) for t in ts]
        inn = [(CX + t * (w - 0.03), 4.56 + bell(t) - 0.06) for t in ts]
        p.extrude(inn + out[::-1], "xz", 2.98, 3.30, COPPER, side=COPPER)
        i2 = [(CX + t * (w - 0.12), 4.56 + bell(t) - 0.20) for t in ts]
        p.extrude(i2 + inn[::-1], "xz", 3.06, 3.30, WOOD, side=WOOD)
        p.extrude([(CX - w * 0.72, 4.40), (CX + w * 0.72, 4.40)] + [q for q in i2[::-1] if abs(q[0] - CX) < w * 0.72 and q[1] > 4.40], "xz", 3.20, 3.40, WOOD)
        p.mark([(CX + a, 4.88 + b) for a, b in drop(1.12)], 3.20, "hall_gold", 0.01)
        for a, b in zip(out, out[1:]):                                     # and its back runs into the slope
            p.poly([(a[0], 3.30, a[1]), (b[0], 3.30, b[1]), (b[0], 5.0, b[1]), (a[0], 5.0, a[1])], COPPER)


# ================================================================== the houses round it
def neighbour():
    """The blind wall that closes the roof on the right, with a pipe and one lit window high up."""
    with S.part("blind wall") as p:
        p.box(END, END + 14, F, 12.5, 0, 24, "wall", skip="b"); p.box(END, END + 14, F, F + 0.4, -0.75, 0, "wall", skip="klrtb")
        p.box(END - 0.07, END, F + 0.02, 9.3, 0, 0.62, "stone", skip="rbk")
        for z in (5.2, 9.6, 13.4):
            p.wire([(END - 0.006, F, z), (END - 0.006, 12.5, z)], 0.5); p.wire([(END, F - 0.006, z), (END + 14, F - 0.006, z)], 0.5)
        p.tube([(END - 0.16, -0.95, 0), (END - 0.16, -0.95, 24)], 0.10, "pipe", 10)
        for z in (1.4, 4.4, 7.4, 10.4):
            p.cyl((END - 0.16, -0.95, z), (END - 0.16, -0.95, z + 0.16), 0.15, "pipe", 10)
        y0, y1, z0, z1 = 2.5, 4.5, 6.6, 8.9
        for a, b, c, d in ((y0 - 0.12, y0, z0 - 0.12, z1 + 0.12), (y1, y1 + 0.12, z0 - 0.12, z1 + 0.12), (y0, y1, z1, z1 + 0.12), (y0, y1, z0 - 0.12, z0)):
            p.box(END - 0.12, END, a, b, c, d, "frame", skip="r")
        p.box(END - 0.32, END, y0 - 0.22, y1 + 0.22, z0 - 0.26, z0 - 0.12, "stone", skip="r"); p.box(END - 0.62, END, y0 - 0.3, y1 + 0.3, z1 + 0.30, z1 + 0.40, "fascia", skip="r")
        p.box(END - 0.10, END, (y0 + y1) / 2 - 0.05, (y0 + y1) / 2 + 0.05, z0, z1, "frame", skip="r"); p.box(END - 0.10, END, y0, y1, z0 + 1.5, z0 + 1.58, "frame", skip="r")
        side = lambda y0, y1, y2, y3, z0, z1, mat: p.poly([(END - 0.004, y0, z1), (END - 0.004, y3, z0), (END - 0.004, y2, z0), (END - 0.004, y1, z1)][::-1], mat)
        for y, w, z, h in ((2.35, 0.10, 6.34, 1.7), (2.62, 0.05, 6.34, 0.9), (4.6, 0.12, 6.34, 2.2), (6.9, 0.10, 12.4, 3.4), (7.5, 0.05, 12.4, 1.5), (0.1, 0.12, 11.8, 3.0), (-0.5, 0.05, 11.8, 1.4)):
            side(y, y + w, y + w * 0.62, y + w * 0.38, z - h, z, "wall_drip")      # where the rain has run down for years
        for x, h in ((26.1, 2.6), (26.35, 1.2), (28.7, 3.1), (31.2, 1.8)):
            p.drip(x, 9.55, F, h, "wall_drip", 0.06)
    with S.part("lit window", sun=0) as p:
        q = lambda a, b, c, d: [(END - 0.02, a, c), (END - 0.02, a, d), (END - 0.02, b, d), (END - 0.02, b, c)]
        p.poly(q(2.5, 4.5, 6.6, 8.9), "pane_lit"); p.poly([(u - 0.01, v, w) for u, v, w in q(2.5, 4.5, 6.6, 7.2)], "pane_dim")


def houses():
    with S.part("house on the left", fog=0.46) as p:
        p.box(-16, 2.9, 11, 14, -14, 13.5, "plaster"); p.box(-16.2, 3.1, 10.8, 14.2, 13.5, 13.9, "stone")
        windows(p, S, (-2.1, 0.5), (-1.2, 2.6, 6.4, 10.0), 1.5, 1.9, 11, 0.45, 0.4)
        p.tube([(2.5, 10.8, -10), (2.5, 10.8, 13.5)], 0.12, "pipe", 8)
    with S.part("lower roofs", fog=0.58) as p:
        for x, y, w, z, m in ((-4, 26, 9.5, 1.5, "plaster"), (6.4, 30, 7.0, -1.4, "wall"), (11.5, 24, 8.0, 0.4, "plaster"), (1.0, 36, 9.0, 4.2, "wall"), (13.6, 38, 6.5, 6.6, "plaster"), (21.5, 30, 8.0, 1.6, "wall"), (31.0, 42, 9.0, 7.0, "plaster")):
            p.box(x, x + w, y, y + 6, -16, z, m); p.box(x - 0.3, x + w + 0.3, y - 0.3, y + 6, z, z + 0.4, "stone")
            for i in range(int(w / 2.4)):
                p.mark(rect(x + 0.9 + 2.4 * i, x + 2.1 + 2.4 * i, z - 2.4, z - 0.9), y, "pane_dim" if (i + int(x)) % 3 == 0 else "pane")
    with S.part("cables", line=0.8) as p:
        for a, b, d in (((-6, 9.5, 11.6), (END - 0.16, 6.0, 12.6), 1.0), ((-6, 9.5, 11.2), (END - 0.16, 6.0, 12.1), 1.15)):
            sag(p, a, b, d, 0.8, 20)
            p.box(b[0], END, b[1] - 0.09, b[1] + 0.09, b[2] - 0.14, b[2] + 0.12, "fascia", skip="r")      # what holds it at the wall


roof(); reflections(); gate(); lanterns(); foxes(); pine(); shrine(); neighbour(); houses()
capsule_shade(S, 23.0)

if __name__ == "__main__":
    S.save()
