"""The canal: down a slipway, through shallow water that mirrors everything, and up the stairs on the other side. It runs deep into the
picture, between green slopes and rows of houses, under a great arch with a train on it. On the left boats are for hire, on the right there
is a tea house, with terraces that stand on stilts over the stairs.
REBUILD=1 art/place.sh canal

Its grid is game/rooms/canal_01.json, and the ground is read from it. x and height are the cells of the room, height 0 is the floor of the
door on the left. The water stands at -8, between x = 29 and 47. Nothing under it is ever seen: art/ink/place.py cuts it off.
"""
import math
import os
import random
import sys
from functools import partial

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from parts import (boards, crate, crowns, door, evening, far_house, fence, gantry, lantern, laundry, neon, plant, poster, sag, slope, stroke, window, windows)
from place_kit import RIM, Part, Place, bend, circle, rect, rounded

S = Place("canal", seed=91, palette="station")
S.wide(84)
S.mirror(-4, 88, -8, 18, deep=4.6)
S.doors(0, 84, 3)
WATER, L0, L1, END = -8.0, 29.0, 47.0, 74.0                                # its height, its two banks, and how far it goes. The city begins at 82
S.pool(L0, L1, WATER, END)
WALL, CURB = 4.6, 5.0                                                      # the fronts of the houses, and the low wall behind both banks
LEFT, RIGHT = S.floor(-9, 29), S.floor(47, 93)
R = random.Random(12)
house, inside, tiles = (partial(f, S) for f in (parts.house, parts.inside, parts.tiles))


def at(x):
    """The height of the ground at x."""
    return WATER if L0 <= x <= L1 else Part._height(LEFT if x < L0 else RIGHT, x)


# ------------------------------------------------------------ the ground
def banks():
    with S.part("slipway", floor=1) as p:
        p.ground(LEFT, -1.5, CURB, deep=0.82, top="floor", side="edge", ramp="stone", smooth=True)
        p.chips(-8, 9.6, -RIM, -1.5, "edge", 0.8)
        for x in range(-7, 10, 3):
            p.wire([(x + 0.4, -1.38, 0.004), (x + 0.4, CURB, 0.004)], 0.35)
        p.wire([(-9, 0.95, 0.004), (10, 0.95, 0.004)], 0.4)
        for a, b in ((10, 18), (21, 29)):                                  # joints of the slabs
            for x in (a + 2, a + 4, a + 6):
                p.wire([(x, -1.38, at(x) + 0.004), (x, CURB, at(x) + 0.004)], 0.45)
            p.wire([(a, 1.1, at(a) + 0.004), (b, 1.1, at(b) + 0.004)], 0.4)
        p.wire([(19.5, -1.38, -3.996), (19.5, CURB, -3.996)], 0.35)
    with S.part("rails of the slipway") as p:                              # the boats are pulled up on them
        for y in (2.3, 3.7):
            line = [(x, z) for x, z in LEFT if x >= 10] + [(31.0, -9.0)]
            p.extrude([(x, z + 0.10) for x, z in line] + [(x, z - 0.02) for x, z in line[::-1]], "xz", y, y + 0.14, "rail", side="rail")
        for a, b in ((10, 18), (21, 29)):
            for i in range(8):
                x = a + 0.5 + i
                p.poly([(x - 0.09, 1.95, at(x - 0.09) + 0.02), (x + 0.09, 1.95, at(x + 0.09) + 0.02), (x + 0.09, 4.2, at(x + 0.09) + 0.02), (x - 0.09, 4.2, at(x - 0.09) + 0.02)], "wood_dark")
    with S.part("right bank", floor=1) as p:
        p.ground(RIGHT, -1.5, CURB, deep=0.82, top="floor", side="edge", step="stone", riser="stone")
        p.chips(76, 92, 3 - RIM, -1.5, "edge", 0.8)
        for x in (56.6, 59.4, 78.4, 81.4, 84.4, 87.4):
            p.wire([(x, -1.38, at(x) + 0.004), (x, CURB, at(x) + 0.004)], 0.35)
        p.wire([(75.4, 0.95, 3.004), (93, 0.95, 3.004)], 0.4)
    with S.part("curbs") as p:
        for line in ([q for q in LEFT if q[0] >= 10], [(47, -8)] + [q for q in RIGHT if 47 < q[0] <= 75]):
            line = sorted(set(line))
            up = [(x, z + 0.62) for x, z in line]
            p.extrude([(line[0][0], line[0][1] - 0.4)] + [(line[-1][0], line[-1][1] - 0.4)] + up[::-1], "xz", CURB, CURB + 0.45, "stone", side="coping")
        for x in (10.0, 19.5, 28.8, 47.2, 58.0, 75.0):                     # posts
            z = at(x)
            p.box(x - 0.34, x + 0.34, CURB - 0.12, CURB + 0.57, z - 0.4, z + 1.0, "stone"); p.box(x - 0.42, x + 0.42, CURB - 0.2, CURB + 0.65, z + 1.0, z + 1.16, "coping")
    with S.part("handrails") as p:
        p.rail(RIGHT, 47.8, 54.6, 4.55, "rail", 1.05, 1.9, 0.05); p.rail(RIGHT, 61.6, 74.6, 4.55, "rail", 1.05, 2.0, 0.05)


def tide(p, a, b, y, mat, most, high=0.42):
    """The dark band at the foot of a wall that stands in water."""
    up, x, w = [], a, 0.0
    while x < b + 0.001:
        w = 0.7 * w + R.uniform(-0.05, 0.05)
        up.append((x, max(min(WATER + high + w, most(x)), WATER + 0.02))); x += 0.55
    up.append((b, up[-1][1]))
    p.mark([(a, WATER - 0.1), (b, WATER - 0.1)] + up[::-1], y, mat)


def quay():
    """The cut through both banks is a wall that stands in the water."""
    for name, line in (("left quay", LEFT), ("right quay", RIGHT)):
        with S.part(name) as p:
            p.below(line, -1.05, 4, WATER - 0.4, "under")
            a, b = line[0][0], line[-1][0]
            x = a + 1.0
            while x < b - 1.4:
                if at(x + 0.5) > WATER + 2.2:
                    p.extrude([(x, WATER - 0.4), (x + 1.0, WATER - 0.4), (x + 1.0, at(x + 1.0) - 0.80), (x, at(x) - 0.80)], "xz", -1.32, -1.05, "under")
                x += 6.0
            for z in range(-7, 3):                                         # courses of stone
                xs = [a + (b - a) * i / 300 for i in range(301)]
                run = [q for q in xs if at(q) - 1.0 > z + 0.4]
                if len(run) > 3:
                    p.wire([(run[0], -1.056, z + 0.4), (run[-1], -1.056, z + 0.4)], 0.4)
            for i in range(30):
                q = S.rng.uniform(a + 1, b - 1)
                if at(q) > WATER + 1.6:
                    p.drip(q, at(q) - 0.95, -1.05, S.rng.uniform(0.4, 1.5), "under_drip")
    with S.part("wet foot of the walls", line=0) as p:                     # up to where the water stands in spring
        for a, b in ((-9, 26.6), (49.4, 93)):
            tide(p, a, b, -1.06, "under_drip", lambda x: at(x) - 0.9)
    with S.part("outlets") as p:
        for x, z, r in ((14.6, -5.6, 0.62), (66.6, -5.0, 0.72), (56.4, -6.2, 0.34), (72.6, -2.4, 0.34), (6.0, -3.0, 0.34)):
            p.cyl((x, -1.42, z), (x, -1.05, z), r + 0.13, "edge", 28, cap="edge"); p.mark(circle(x, z, r, 28), -1.42, "navy")
            if r > 0.5:
                p.extrude([(x - r * 0.62, z - r * 0.72), (x + r * 0.62, z - r * 0.72), (x + r * 0.56, WATER - 0.05), (x - r * 0.56, WATER - 0.05)], "xz", -1.66, -1.5, "fall")
    with S.part("water marks") as p:                                       # how high it stands
        for x in (26.4, 50.6):
            p.box(x - 0.17, x + 0.17, -1.4, -1.05, WATER - 0.3, at(x) - 0.84, "cloth")
            for i in range(0, 6, 2):
                z = WATER + 0.3 * i
                if z + 0.32 < at(x) - 0.84:
                    p.mark(rect(x - 0.17, x + 0.17, z, z + 0.3), -1.4, "banner")
    with S.part("rings in the wall", line=0.8) as p:
        for x in (11.5, 23.0, 54.0, 62.2, 74.0):
            z = max(at(x) - 1.7, WATER + 0.8)
            q = circle(x, z, 0.24, 18); p.wire([(u, -1.2, v) for u, v in q + q[:1]], 1.6); p.box(x - 0.09, x + 0.09, -1.2, -1.05, z + 0.18, z + 0.34, "flange")


def green():
    """The slopes behind the curbs: rows of bushes, one behind the other. Below them a towpath along the water."""
    with S.part("towpaths") as p:
        for a, b in ((26.4, L0), (L1, 49.6)):
            p.box(a, b, CURB + 0.4, END, WATER - 0.3, -6.9, "stone", top="coping", skip="k")
            q = b + 0.004 if a < 28 else a - 0.004
            for y in range(9, int(END), 5):
                p.wire([(a, y, -6.896), (b, y, -6.896)], 0.5); p.wire([(q, y + 2.5, WATER), (q, y + 2.5, -6.9)], 0.5)
            for y in range(8, int(END), 9):                                # rings to tie a boat to
                c = [(q, y + 0.2 * math.cos(math.tau * i / 14), -7.3 + 0.2 * math.sin(math.tau * i / 14)) for i in range(15)]
                p.wire(c, 0.8)
    tones = ("bush", "bush_dark", "hill_tree", "bush_dark", "bush", "hill_tree")
    for i, y in enumerate((6.4, 9.0, 12.5, 17.0, 22.0, 34.0, 40.0, 47.0, 55.0, 64.0, 71.0)):
        fog = max(0.0, min(0.42, (y - 8) * 0.0060))
        r = R.uniform(0.75, 1.0) * (1 + y * 0.012)
        with S.part("green %d" % i, fog=fog, line=0.8, cast=1 if y < 24 else 0) as p:
            up = lambda: R.uniform(-0.2, 0.5) + (0.4 if y > 12 else 0.0)
            for path in ([(9.4, 0.1 + up()), (13.5, -1.5 + up()), (18.5, -3.4 + up()), (23.0, -5.6 + up()), (26.6, -7.0)],
                         [(49.4, -7.0), (53.0, -5.4 + up()), (58.0, -3.5 + up()), (64.0, -1.2 + up()), (70.0, 1.2 + up()), (75.2, 3.0 + up())]):
                slope(p, R, path, y, tones[i % 6], r, WATER - 0.2)
                for _ in range(9 if y < 24 else 3):                        # tufts
                    x = R.uniform(path[0][0] + 1, path[-1][0] - 1)
                    z = Part._height(path, x) - R.uniform(0.7, 2.0)
                    if z > WATER + 1.6:
                        k = 0.16 * (1 + y * 0.03)
                        p.wire([(x - k, y - 0.02, z), (x - k * 0.4, y - 0.02, z + k * 0.8), (x + k * 0.3, y - 0.02, z + k * 0.2), (x + k, y - 0.02, z + k)], 0.6)


# ------------------------------------------------------------ what she can climb
def on_stilts(name, x0, x1, xs, z, ys, r=0.12, brace=True):
    """Wooden posts under a deck, down to the ground or into the water, tied together below."""
    with S.part(name) as p:
        for x in xs:
            for y in ys:
                g = at(x)
                p.box(x - r, x + r, y - r, y + r, g - 0.3, z - 0.42, "wood")
                if g > WATER:
                    p.box(x - r * 2, x + r * 2, y - r * 2, y + r * 2, g - 0.3, g + 0.14, "stone")
        if brace:
            for y in ys:
                for a, b in zip(xs, xs[1:]):
                    low = max(at(a), at(b)) + 0.9
                    if z - low > 1.6:
                        k = low + (z - 0.42 - low) * 0.42
                        p.box(a, b, y - 0.05, y + 0.05, k - 0.09, k + 0.09, "wood", skip="lr")


def slip_deck():
    """The deck of the boat house: it goes on where the street ends."""
    boards(S, "slip deck", 13, 20, 0, front=-0.9, back=1.6); on_stilts("slip deck posts", 13, 20, (13.6, 16.5, 19.4), 0, (1.42,))
    S.dry(13, 20, 0, -0.9, 1.6)
    with S.part("slip deck fence") as p:
        fence(p, 13.15, 19.85, 1.46, 0, 0.95, 2.2)
        q = (15.35, 1.32, 0.55)                                            # a life ring
        ring = [(q[0] + 0.36 * math.cos(math.tau * i / 22), q[2] + 0.36 * math.sin(math.tau * i / 22)) for i in range(22)]
        hole = [(q[0] + 0.19 * math.cos(math.tau * i / 16), q[2] + 0.19 * math.sin(math.tau * i / 16)) for i in range(16)]
        p.extrude([ring, hole], "xz", q[1], q[1] + 0.1, "cloth")
        for a in (20, 110, 200, 290):
            u = [math.radians(a + d) for d in (-16, 16)]
            p.mark([(q[0] + r * math.cos(b), q[2] + r * math.sin(b)) for r, b in ((0.19, u[0]), (0.36, u[0]), (0.36, u[1]), (0.19, u[1]))], q[1], "banner")
    with S.part("oars") as p:                                              # leaning on the fence
        for x, lean in ((17.6, 0.5), (18.1, 0.62)):
            p.tube([(x, 1.2, 0.02), (x + lean, 1.32, 2.1)], 0.035, "wood_top", 6)
            p.mark([(x + lean - 0.04, 2.06), (x + lean + 0.10, 2.06), (x + lean + 0.34, 2.86), (x + lean + 0.10, 2.92)], 1.3, "banner")
        crate(p, 13.5, 0.62, 0.0, 0.8, 0.55, 0.7, "cloth_b")
    with S.part("lamp on the slip deck", sun=0) as p:
        p.box(19.72, 19.88, 1.38, 1.54, 0.9, 3.3, "wood"); p.box(18.9, 19.86, 1.42, 1.50, 3.16, 3.28, "wood"); lantern(p, 19.02, 1.46, 3.16, 0.27, "lantern_b", 0.12)


def side_boat(p, x0, x1, y0, y1, z, h, low="banner", up="cloth"):
    """A small boat seen from its side. z: its keel."""
    w = x1 - x0
    q = lambda u, v: (x0 + w * u, z + h * v)
    out = [q(0.07, 0.0), q(0.74, 0.0), q(0.90, 0.30), q(1.0, 1.32), q(0.84, 1.04), q(0.60, 0.90), q(0.30, 0.90), q(0.0, 1.06)]
    p.extrude(out, "xz", y0, y1, up, side=low, sides=[low, low, up, "wood_dark", "wood_dark", "wood_dark", "wood_dark", up])
    p.mark([q(0.07, 0.0), q(0.74, 0.0), q(0.90, 0.30), q(0.94, 0.62), q(0.60, 0.42), q(0.03, 0.46)], y0, low)
    p.mark([q(0.0, 1.06), q(0.0, 0.94), q(0.30, 0.79), q(0.60, 0.79), q(0.85, 0.93), q(0.985, 1.18), q(1.0, 1.32), q(0.84, 1.04), q(0.60, 0.90), q(0.30, 0.90)], y0, "wood", 0.02)
    p.wire([(*q(0.05, 0.22)[:1], y0 - 0.012, q(0.05, 0.22)[1]), (q(0.60, 0.20)[0], y0 - 0.012, q(0.6, 0.20)[1]), (q(0.88, 0.40)[0], y0 - 0.012, q(0.88, 0.40)[1])], 0.45)


def hoist():
    """It lifts boats out of the water. One hangs in it."""
    gantry(S, "hoist deck", 24, 32, 1, 0, ())
    S.dry(24, 32, 1, -0.74, 1.3)
    with S.part("hoist") as p:
        for x in (24.7, 31.3):
            for y in (1.55, 3.55):
                g = at(x) - 0.4
                p.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, g, 0.95, "deck")
                if at(x) > WATER:
                    p.box(x - 0.36, x + 0.36, y - 0.36, y + 0.36, g, at(x) + 0.22, "stone")
            zs = [at(x) + 0.6, at(x) + 0.6 + (0.4 - at(x)) * 0.48, 0.6]
            for i, (a, b) in enumerate(zip(zs, zs[1:])):                   # crossed struts between the two legs
                p.tube([(x, 1.55, a), (x, 3.55, b)], 0.05, "deck", 6); p.tube([(x, 3.55, a), (x, 1.55, b)], 0.05, "deck", 6)
                p.box(x - 0.07, x + 0.07, 1.6, 3.5, b - 0.07, b + 0.07, "deck")
        for y in (1.55, 3.55):
            p.box(24.4, 31.6, y - 0.12, y + 0.12, 0.48, 0.92, "stripe", skip=""); p.stripes(24.5, 26.0, 0.52, 0.88, y - 0.12, "cloth", 3)
        for x, s in ((24.9, 1), (31.1, -1)):                               # corner struts
            p.extrude([(x, -0.9), (x, -0.55), (x + s * 1.05, 0.48), (x + s * 1.4, 0.48)], "xz", 1.5, 1.6, "deck")
        for x in (26.3, 29.7):                                             # the trolleys and what hangs from them
            p.box(x - 0.34, x + 0.34, 1.7, 3.4, 0.24, 0.48, "pipe"); p.cyl((x, 2.45, 0.02), (x, 2.75, 0.02), 0.22, "flange", 16)
            p.wire([(x - 0.12, 2.5, 0.0), (x - 0.12, 2.5, -1.9)], 1.5); p.wire([(x + 0.12, 2.5, 0.0), (x + 0.12, 2.5, -1.9)], 1.5)
            p.box(x - 0.16, x + 0.16, 2.4, 2.7, -2.12, -1.86, "stripe")
            p.wire([(x, 2.5, -2.1), (x, 1.88, -2.75)], 1.5); p.wire([(x, 2.6, -2.1), (x, 3.32, -2.75)], 1.5)
            p.box(x - 0.08, x + 0.08, 1.86, 1.90, -3.82, -2.72, "cloth_c", skip="k")
        p.cyl((24.86, 1.3, -3.4), (25.5, 1.3, -3.4), 0.24, "flange", 16); p.box(24.8, 24.9, 1.0, 1.6, -3.75, -3.05, "pipe"); p.box(25.46, 25.56, 1.0, 1.6, -3.75, -3.05, "pipe")      # the winch
        q = circle(24.7, -3.4, 0.42, 22); p.wire([(u, 1.0, v) for u, v in q + q[:1]], 2.0); p.wire([(24.28, 1.0, -3.4), (25.12, 1.0, -3.4)], 1.3); p.wire([(24.7, 1.0, -3.82), (24.7, 1.0, -2.98)], 1.3)
    with S.part("boat in the hoist") as p:
        side_boat(p, 25.4, 30.9, 1.95, 3.25, -3.78, 0.98)


def gauge_house():
    """The old pier in the water, and the small house on it from which the height of the water was read."""
    with S.part("pier", floor=1) as p:
        p.ground([(41, -5), (44, -5)], -1.5, 5.2, deep=0.62, top="floor", side="edge", ends="ab"); p.chips(41, 44, -5 - RIM, -1.5, "edge", 0.6)
    with S.part("pier stones") as p:
        p.box(41.14, 43.86, -1.34, 5.0, WATER - 0.4, -5.6, "stone", skip="t")
        for i, z in enumerate((-6.2, -6.8, -7.4)):
            p.wire([(41.14, -1.346, z), (43.86, -1.346, z)], 0.45); p.wire([(41.134, -1.34, z), (41.134, 5.0, z)], 0.45)
            for k in range(3):
                x = 41.6 + 0.9 * k + (0.45 if i % 2 else 0.0)
                p.wire([(x, -1.346, z), (x, -1.346, z + 0.6)], 0.45)
        for x, h in ((41.7, 0.8), (42.9, 1.2), (43.5, 0.6)):
            p.drip(x, -5.62, -1.34, h, "stone_drip")
        tide(p, 41.14, 43.86, -1.345, "stone_drip", lambda x: -6, 0.34)
        q = circle(42.5, -6.35, 0.24, 18); p.wire([(u, -1.5, v) for u, v in q + q[:1]], 1.6); p.box(42.41, 42.59, -1.5, -1.34, -6.17, -6.0, "flange")
    boards(S, "gauge deck", 37, 44, -1, front=-0.9, back=1.66)
    S.dry(37, 44, -1, -0.9, 1.66)
    on_stilts("gauge deck posts", 37, 41, (37.5, 39.9), -1, (1.48,), 0.13)
    with S.part("gauge deck struts") as p:
        p.extrude([(41.0, -3.4), (41.0, -3.0), (39.9, -1.6), (39.9, -1.95)], "xz", 1.42, 1.56, "wood")
    with S.part("gauge house") as p:
        x0, x1, y0, y1 = 41.3, 43.9, 1.76, 4.5
        p.box(x0, x1, y0, y1, -5.0, 2.0, "brick")
        for x in (x0 - 0.05, x1 - 0.25):                                   # pale corners
            p.box(x, x + 0.30, y0 - 0.05, y0 + 0.3, -5.0, 2.0, "plaster", skip="tb")
        p.box(x0 - 0.05, x0 + 0.02, y0 + 0.28, y0 + 0.31, -5, 2, "plaster", skip="tbkr")
        p.box(x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.1, -5.0, -4.7, "stone"); p.box(x0 - 0.09, x1 + 0.09, y0 - 0.09, y1 + 0.05, -1.42, -1.16, "plaster"); p.box(x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.1, 1.74, 2.0, "plaster")
        door(p, 42.05, -4.98, y0, 1.1, 2.35, "wood"); door(p, 41.75, -1.0, y0, 0.95, 2.05, "wood", lamp=False)
        window(p, 42.98, -0.35, 0.62, 1.2, y0, "pane_lit", "wood", (2, 2), "plaster")
        for i in range(3):                                                 # and two windows over the water, on the left
            y = 2.55 + 0.0 * i
        for z in (-3.6, 0.0):
            g = "pane_lit" if z > -1 else "pane_dim"
            for m, d, e in (("wood", 0.10, 0.012), (g, 0.0, 0.024)):
                p.poly([(x0 - e, y0 + 1.0 - d, z - d), (x0 - e, y0 + 1.0 - d, z + 1.2 + d), (x0 - e, y0 + 1.9 + d, z + 1.2 + d), (x0 - e, y0 + 1.9 + d, z - d)], m)
            p.wire([(x0 - 0.03, y0 + 1.45, z), (x0 - 0.03, y0 + 1.45, z + 1.2)], 0.8); p.box(x0 - 0.2, x0, y0 + 0.85, y0 + 2.05, z - 0.24, z - 0.1, "plaster")
        for i in range(7):                                                 # a few bricks that show
            x, z = S.rng.uniform(x0 + 0.4, x1 - 0.7), S.rng.choice((-2.3, -1.9, -2.05, 1.35, 1.5))
            p.wire([(x, y0 - 0.006, z), (x + 0.34, y0 - 0.006, z), (x + 0.34, y0 - 0.006, z + 0.13), (x, y0 - 0.006, z + 0.13), (x, y0 - 0.006, z)], 0.4)
    with S.part("gauge house roof") as p:
        a, b, c, d, z, top = 40.75, 44.45, 1.2, 5.05, 2.0, 4.1
        m = ((a + b) / 2, (c + d) / 2, top)
        p.box(a, b, c, d, z, z + 0.16, "tile_edge", bottom="wood_dark", skip="t")
        for q in (((a, c), (b, c)), ((b, c), (b, d)), ((b, d), (a, d)), ((a, d), (a, c))):
            p.poly([(*q[0], z + 0.16), (*q[1], z + 0.16), m], "tile")
        for i in range(1, 6):
            u = a + (b - a) * i / 6
            p.wire([(u, c - 0.005, z + 0.16), ((u + m[0]) / 2, (c + m[1]) / 2, z + 0.17 + (top - z - 0.16) / 2)], 0.4)
        p.lathe(m[0], m[1], [(0.13, top - 0.12), (0.16, top + 0.06), (0.05, top + 0.2)], "coping", 12)
        p.box(m[0] - 0.03, m[0] + 0.03, m[1] - 0.03, m[1] + 0.03, top + 0.1, top + 1.25, "frame")              # a weathervane: a heron
        p.mark([(m[0] - 0.7, top + 1.12), (m[0] - 0.22, top + 1.18), (m[0] + 0.1, top + 1.08), (m[0] + 0.5, top + 1.30), (m[0] + 0.24, top + 1.36), (m[0] - 0.05, top + 1.52), (m[0] - 0.12, top + 1.78), (m[0] - 0.46, top + 1.74),
                (m[0] - 0.2, top + 1.66), (m[0] - 0.2, top + 1.42), (m[0] - 0.3, top + 1.24)], m[1] - 0.03, "frame")
    with S.part("gauge deck fence") as p:
        fence(p, 37.12, 41.1, 1.54, -1, 0.95, 2.0)
    with S.part("lamp on the gauge deck", sun=0) as p:
        p.box(37.04, 37.2, 1.46, 1.62, -0.1, 2.0, "wood"); p.box(37.06, 38.0, 1.50, 1.58, 1.86, 1.98, "wood"); lantern(p, 37.88, 1.54, 1.86, 0.27, "lantern", 0.12)


def terrace(name, x0, x1, z, xs, back=4.2):
    """Wooden boards on stilts, with seats under a paper umbrella, as they stand over rivers in summer."""
    boards(S, name, x0, x1, z, front=-0.9, back=back); on_stilts(name + " stilts", x0, x1, xs, z, (1.5, back - 0.35))
    S.dry(x0, x1, z, -0.9, back, 2)
    with S.part(name + " fence") as p:
        fence(p, x0 + 0.12, x1 - 0.12, back - 0.14, z, 0.95, 2.1)


def umbrella(name, x, y, z, r=1.5, h=2.7):
    with S.part(name) as p:
        p.cyl((x, y, z), (x, y, z + h + 0.36), 0.05, "wood_dark", 8)
        p.lathe(x, y, [(r, z + h - 0.62), (r, z + h - 0.54), (0.10, z + h + 0.12), (0.10, z + h + 0.26), (0.03, z + h + 0.34)], "banner", 24, caps=False, sides=["cloth", "banner", "wood_dark", "wood_dark"])
        p.lathe(x, y, [(0.05, z + h + 0.02), (r - 0.01, z + h - 0.60)], "banner", 24, caps=False)              # and its inside
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            p.tube([(x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), z + h - 0.75), (x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a), z + h - 0.42)], 0.018, "wood_top", 4)
        for i in range(24):                                                # ribs
            a = math.tau * (i + 0.5) / 24
            p.wire([(x + r * math.cos(a), y + r * math.sin(a), z + h - 0.535), (x + 0.1 * math.cos(a), y + 0.1 * math.sin(a), z + h + 0.125)], 0.4)
        ring = [(x + r * 0.62 * math.cos(math.tau * i / 30), y + r * 0.62 * math.sin(math.tau * i / 30), z + h - 0.54 + 0.66 * (1 - (r * 0.62 - 0.1) / (r - 0.1)) + 0.01) for i in range(31)]
        p.wire(ring, 0.7)


def seat(p, x, y, z, w=1.7, d=0.95):
    """A low bench under a red cloth."""
    for u in (x + 0.12, x + w - 0.22):
        for v in (y + 0.08, y + d - 0.18):
            p.box(u, u + 0.1, v, v + 0.1, z, z + 0.36, "wood")
    p.box(x, x + w, y, y + d, z + 0.36, z + 0.46, "wood"); p.box(x + 0.16, x + w - 0.16, y - 0.02, y + d + 0.02, z + 0.24, z + 0.485, "banner")


def terraces():
    terrace("low terrace", 48, 56, 1, (48.6, 52.0, 55.4)); terrace("high terrace", 60, 67, 2, (60.6, 63.5, 66.4))
    umbrella("umbrella", 50.4, 2.95, 1, 1.5); umbrella("umbrella above", 65.0, 2.95, 2, 1.35, 2.5)
    with S.part("seats") as p:
        for x, z in ((49.2, 1), (52.6, 1), (62.2, 2)):
            seat(p, x, 2.35, z)
        for x, y, z in ((52.0, 2.9, 1), (64.3, 2.7, 2)):                   # a small table with a pot of tea
            p.box(x - 0.34, x + 0.34, y - 0.3, y + 0.3, z + 0.40, z + 0.47, "wood_top"); p.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, z, z + 0.4, "wood_dark")
            p.lathe(x - 0.1, y, [(0.07, z + 0.47), (0.12, z + 0.55), (0.09, z + 0.64), (0.03, z + 0.68)], "cloth_b", 12); p.lathe(x + 0.17, y - 0.1, [(0.04, z + 0.47), (0.05, z + 0.55)], "cloth", 8)
    with S.part("lanterns on the terraces", sun=0) as p:
        for x0, x1, z, n in ((48.15, 55.85, 1, 7), (60.15, 66.85, 2, 6)):
            y, top = 4.06, z + 3.1
            for x in (x0, x1):
                p.box(x - 0.06, x + 0.06, y - 0.06, y + 0.06, z + 0.9, top + 0.12, "wood")
            sag(p, (x0, y, top), (x1, y, top), 0.34, 0.8, 14)
            for i in range(n):
                t = (i + 0.5) / n
                lantern(p, x0 + (x1 - x0) * t, y, top - 0.34 * 4 * t * (1 - t), 0.22, "lantern" if i % 2 else "lantern_b", 0.08, 14)
        for x, z in ((49.6, 0.58), (54.4, 0.58), (62.0, 1.58), (65.0, 1.58)):      # and under them, over the stairs
            lantern(p, x, 1.9, z, 0.25, "lantern_b", 0.35)
    with S.part("plants on the terraces") as p:
        for x, y, z, h in ((55.3, 3.4, 1, 0.9), (48.7, 3.5, 1, 0.7), (60.7, 3.4, 2, 0.8)):
            plant(p, x, y, z, S.rng, h)


def willow(name, x, y, top, w, h, trunk, layers=4):
    """A willow: a few leaning crowns, one behind the other, out of which long strands hang. trunk: its way up from the ground."""
    with S.part(name + " trunk") as p:
        p.tube(bend(trunk, 1.0), 0.34, "trunk", 12, r2=0.13)
        a = Vector(trunk[-1])
        for d in ((-1.9, -0.3, 1.0), (1.7, 0.2, 0.8), (-0.6, 0.1, 1.4)):
            b = a + Vector(d)
            p.tube(bend([tuple(Vector(trunk[-2]).lerp(a, 0.6)), tuple(a.lerp(b, 0.5) + Vector((0, 0, 0.25))), tuple(b)], 0.5), 0.12, "trunk", 8, r2=0.04)
    with S.part(name, line=0.62) as p:
        for i in range(layers):
            t = i / max(layers - 1, 1)                                     # 0 the hindmost, 1 the nearest
            d = y + 1.1 * (1 - t) - 0.5
            c = x + (R.uniform(-0.10, 0.10) + (0.12 if i % 2 else -0.12)) * w
            wide, high = w * (0.98 - 0.13 * t), top - 0.55 * t * h * 0.4
            n = round(wide / 0.42)
            edge = [(c - wide / 2 * math.cos(math.pi * k / 12), high - 0.30 * h + 0.30 * h * math.sin(math.pi * k / 12) ** 0.75) for k in range(13)]
            low = []
            for k in range(n):
                u = (k + 0.5) / n
                q = c + wide / 2 - wide * u
                roof = high - 0.30 * h + 0.30 * h * math.sin(math.pi * u) ** 0.75
                long = h * (0.52 + 0.30 * abs(2 * u - 1)) * R.uniform(0.62, 1.10) * (0.80 + 0.30 * (1 - t))
                lean = -0.22 - 0.10 * long + R.uniform(-0.08, 0.08)
                low += [(q + 0.20, roof - long * R.uniform(0.42, 0.62)), (q + 0.12 + lean * 0.7, roof - long * 0.86), (q + lean, roof - long), (q - 0.05 + lean * 0.62, roof - long * 0.80)]
                if k % 2 == i % 2:
                    p.wire([(q, d - 0.02, roof - 0.12 * h), (q + lean * 0.35, d - 0.02, roof - long * 0.5), (q + lean * 0.8, d - 0.02, roof - long * 0.9)], 0.7)
            p.mark([edge[0]] + crowns(R, edge, 0.34)[1:-1] + [edge[-1]] + low, d, "bush" if i % 2 else "bush_dark")
            for row, (k, m) in enumerate(((0.80, "bush_dark" if i % 2 else "hill_tree"), (0.52, "bush"))):         # shorter ones over them
                s, n2 = wide * k, round(wide * k / 0.40)
                top2 = high - (0.16 + 0.10 * row) * h * 0.4
                e2 = [(c - s / 2 * math.cos(math.pi * j / 12), top2 - 0.24 * h * k + 0.24 * h * k * math.sin(math.pi * j / 12) ** 0.75) for j in range(13)]
                l2 = []
                for j in range(n2):
                    u = (j + 0.5) / n2
                    q = c + s / 2 - s * u
                    roof = top2 - 0.24 * h * k + 0.24 * h * k * math.sin(math.pi * u) ** 0.75
                    long = h * (0.30 + 0.16 * abs(2 * u - 1)) * R.uniform(0.55, 1.15)
                    lean = -0.14 - 0.10 * long + R.uniform(-0.06, 0.06)
                    l2 += [(q + 0.19, roof - long * R.uniform(0.3, 0.5)), (q + 0.10 + lean * 0.6, roof - long * 0.84), (q + lean, roof - long), (q - 0.06 + lean * 0.55, roof - long * 0.76)]
                p.mark(e2 + l2, d - 0.10 * (row + 1), m)


def lanterns_across(y=8.6):
    """A string of paper lanterns from bank to bank."""
    with S.part("lanterns across", sun=0) as p:
        a, b, top, drop = 27.6, 48.4, -0.6, 1.5
        for x in (a, b):
            p.box(x - 0.10, x + 0.10, y - 0.10, y + 0.10, -6.95, top + 0.3, "wood"); p.box(x - 0.16, x + 0.16, y - 0.16, y + 0.16, top + 0.3, top + 0.4, "wood_top")
        sag(p, (a, y, top), (b, y, top), drop, 0.8, 26)
        n = 15
        for i in range(n):
            t = (i + 0.5) / n
            lantern(p, a + (b - a) * t, y, top - drop * 4 * t * (1 - t), 0.27, ("lantern", "lantern_b", "lantern")[i % 3], 0.08, 12)


# ------------------------------------------------------------ boats on the water
def quad(p, ps, mat, want, smooth=True):
    """Four corners, turned so that one sees them from the side they are wanted."""
    a, b, c = (Vector(q) for q in ps[:3])
    n = (b - a).cross(c - a)
    p.face(p.pts(ps if n.dot(Vector(want)) > 0 else ps[::-1]), mat, smooth)


def hull(p, x, y0, y1, w, h, out="wood", rim="wood_top", inside="wood_dark"):
    """A boat that points away from the viewer: broad behind, with a raised bow."""
    keys = ((0, 0.80, 1.0), (0.2, 0.94, 0.94), (0.45, 1.0, 0.92), (0.65, 0.93, 0.98), (0.82, 0.66, 1.14), (0.94, 0.30, 1.34), (1.0, 0.05, 1.46))
    rows = []
    for t, k, up in keys:
        y, a, z = y0 + (y1 - y0) * t, w / 2 * k, WATER + h * up
        rows.append((y, a, z))
    for (ya, wa, za), (yb, wb, zb) in zip(rows, rows[1:]):
        for s in (-1, 1):
            quad(p, [(x + s * wa * 0.74, ya, WATER - 0.2), (x + s * wa, ya, za), (x + s * wb, yb, zb), (x + s * wb * 0.74, yb, WATER - 0.2)], out, (s, 0, 0))
            ia, ib = max(wa - 0.09, 0.0), max(wb - 0.09, 0.0)
            quad(p, [(x + s * wa, ya, za), (x + s * wb, yb, zb), (x + s * ib, yb, zb), (x + s * ia, ya, za)], rim, (0, 0, 1), False)
            quad(p, [(x + s * ia, ya, za), (x + s * ib, yb, zb), (x + s * ib * 0.8, yb, WATER + 0.10), (x + s * ia * 0.8, ya, WATER + 0.10)], inside, (-s, 0, 0.2))
        p.poly([(x - wa * 0.8, ya, WATER + 0.10), (x + wa * 0.8, ya, WATER + 0.10), (x + wb * 0.8, yb, WATER + 0.10), (x - wb * 0.8, yb, WATER + 0.10)], inside)
    y, a, z = rows[0]
    p.poly([(x - a * 0.74, y - 0.004, WATER - 0.2), (x + a * 0.74, y - 0.004, WATER - 0.2), (x + a, y - 0.004, z), (x - a, y - 0.004, z)], out)
    p.wire([(x - a * 0.92, y - 0.012, WATER + h * 0.62), (x + a * 0.92, y - 0.012, WATER + h * 0.62)], 0.5)
    for t in (0.24, 0.55):                                                 # seats
        q = y0 + (y1 - y0) * t
        p.box(x - w * 0.44, x + w * 0.44, q, q + 0.24, WATER + h * 0.62, WATER + h * 0.74, "wood_top")


def boats():
    with S.part("rowing boats") as p:
        hull(p, 45.75, 8.6, 13.4, 1.7, 0.60, "banner"); hull(p, 45.7, 21.0, 25.8, 1.7, 0.60, "cloth_b"); hull(p, 45.8, 40.0, 44.8, 1.7, 0.60, "cloth")
        for y in (8.6, 21.0):
            for d in (0.0, 0.5):
                p.tube([(45.2 + d, y + 0.3, WATER + 0.55), (45.7 + d, y + 3.6, WATER + 0.72)], 0.03, "wood_top", 6)
            sag(p, (45.75, y + 4.7, WATER + 0.9), (47, y + 5.8, -7.3), 0.2, 0.8, 8)
    x, y0, y1 = 31.3, 13.0, 23.0
    with S.part("pleasure boat") as p:                                     # a long one with a roof and lanterns, for an evening on the water
        hull(p, x, y0, y1, 3.1, 0.78, "wood", "wood_top")
        for y in (y0 + 0.9, y0 + 3.0, y0 + 5.1, y0 + 7.2):
            for s in (-1, 1):
                p.box(x + s * 1.16 - 0.05, x + s * 1.16 + 0.05, y, y + 0.1, WATER + 0.6, WATER + 2.2, "wood")
        for s in (-1, 1):
            p.box(x + s * 1.16 - 0.04, x + s * 1.16 + 0.04, y0 + 0.9, y0 + 7.3, WATER + 1.02, WATER + 1.12, "wood")
        c = [(x + 1.62 * math.cos(math.pi * k / 10), WATER + 2.16 + 0.52 * math.sin(math.pi * k / 10)) for k in range(11)]
        p.extrude(c + [(x - 1.62, WATER + 2.06), (x + 1.62, WATER + 2.06)], "xz", y0 + 0.5, y0 + 7.8, "wood_dark", side="navy_edge", sides=["navy_edge"] * 10 + ["wood", "wood_dark", "wood"])
        for y in (y0 + 2.4, y0 + 4.2, y0 + 6.0):
            p.wire([(a, y, b + 0.006) for a, b in c], 0.4)
        sag(p, (x - 1.0, y0 + 0.4, WATER + 0.8), (29, y0 - 1.2, -7.3), 0.25, 0.8, 8)
    with S.part("inside the pleasure boat", sun=0) as p:
        p.box(x - 1.0, x + 1.0, y0 + 7.0, y0 + 7.1, WATER + 0.7, WATER + 2.05, "warm")
        p.box(x - 0.45, x + 0.45, y0 + 2.0, y0 + 6.2, WATER + 0.62, WATER + 0.78, "warm_dark", top="warm_floor")
        for i in range(3):
            lantern(p, x - 1.15 + 1.15 * i, y0 + 0.4, WATER + 2.1, 0.19, "lantern", 0.05, 12)
        for i in range(5):
            lantern(p, x + 1.66, y0 + 1.6 + 1.4 * i, WATER + 2.12, 0.17, "lantern", 0.05, 10)


# ------------------------------------------------------------ the great arch, and what crosses it
def arch_bridge(y0=27.0, y1=32.6, c=38.0, a=19.5, b=10.6, deck=8.0):
    """a: half as wide as the arch, b: how high it is."""
    spring = -5.4
    n = 44
    curve = lambda a_, b_: [(c - a_ * math.cos(math.pi * i / n), spring + b_ * math.sin(math.pi * i / n)) for i in range(n + 1)]
    inner, outer = curve(a, b), curve(a + 1.7, b + 1.15)
    with S.part("great arch", fog=0.05) as p:
        p.extrude(inner + outer[::-1], "xz", y0, y1, "plaster", side="plaster", sides=["plaster"] * (2 * n + 2))
        for i in range(2, n, 3):
            p.wire([(inner[i][0], y0 - 0.02, inner[i][1]), (outer[i][0], y0 - 0.02, outer[i][1])], 0.45)
        for x in (c - a - 1.0, c + a + 1.0):                               # the two piers it stands on
            p.box(x - 1.5, x + 1.5, y0 - 0.5, y1 + 0.5, WATER - 0.4, deck - 1.0, "plaster"); p.box(x - 1.8, x + 1.8, y0 - 0.8, y1 + 0.8, spring - 1.4, spring - 0.6, "coping")
            p.wire([(x, y0 - 0.51, spring), (x, y0 - 0.51, deck - 1.0)], 0.4)
    height = lambda x: spring + (b + 1.15) * math.sqrt(max(0.0, 1 - ((x - c) / (a + 1.7)) ** 2))
    with S.part("spandrels", fog=0.05) as p:                               # small arches carry the deck
        for s in (-1, 1):
            for i in range(5):
                x = c + s * (7.4 + 2.9 * i)
                low, r = height(abs(x - c) + c), 1.05
                p.box(x - 0.4, x + 0.4, y0 + 0.4, y1 - 0.4, low - 0.4, deck - 0.9, "plaster", skip="tb")
                u0, u1 = sorted((x + s * 0.4, x + s * 2.5))
                top = deck - 0.9
                q = [(u0, top)] + [(u0 + (u1 - u0) * (1 - math.cos(math.pi * k / 10)) / 2, top - 1.05 + r * math.sin(math.pi * k / 10) * 0.8) for k in range(11)] + [(u1, top)]
                if height(x + s * 1.4) < top - 1.4:
                    p.extrude(q, "xz", y0 + 0.4, y1 - 0.4, "plaster")
        for x0, x1 in ((c - a - 14.5, c - a - 2.5), (c + a + 2.5, c + a + 14.5)):      # the arches over the banks
            m = 18
            w = (x1 - x0) / 2
            q = [(x0, WATER), (x0, deck - 6.4)] + [(x0 + w * (1 - math.cos(math.pi * k / m)), deck - 6.4 + 4.4 * math.sin(math.pi * k / m)) for k in range(m + 1)] + [(x1, deck - 6.4), (x1, WATER), (x1 + 0.05, WATER), (x1 + 0.05, deck - 0.9), (x0 - 3, deck - 0.9), (x0 - 3, WATER)]
            p.extrude(q, "xz", y0 + 0.2, y1 - 0.2, "plaster")
    with S.part("deck", fog=0.05) as p:
        p.box(-34, 122, y0, y1, deck - 0.9, deck, "plaster", bottom="stone"); p.box(-34, 122, y0 - 0.35, y0 + 0.1, deck - 0.12, deck + 0.14, "coping")
        p.box(-34, 122, y0 - 0.15, y0 + 0.1, deck + 0.14, deck + 1.1, "plaster"); p.box(-34, 122, y0 - 0.25, y0 + 0.2, deck + 1.1, deck + 1.28, "coping")
        for i in range(52):
            x = -33 + 3 * i
            p.box(x - 0.16, x + 0.16, y0 - 0.30, y0 - 0.15, deck + 0.14, deck + 1.1, "plaster", skip="k")
    with S.part("wear of the bridge", fog=0.05) as p:                      # the rain has run down it for a hundred years
        for _ in range(34):
            x = S.rng.uniform(-20, 96)
            p.drip(x, deck + 0.1, y0 - 0.16, S.rng.uniform(0.4, 1.0), "plaster_drip", 0.07)
        for s in (-1, 1):
            for k in range(5):
                x = c + s * (a + 1.0) + S.rng.uniform(-1.2, 1.2)
                p.drip(x, deck - 1.0, y0 - 0.5, S.rng.uniform(1.2, 4.2), "plaster_drip", 0.10)
    with S.part("ivy on the bridge", fog=0.07, line=0.6) as p:
        for x, w, h, top in ((c + a + 1.4, 3.6, 7.4, deck + 1.45), (c - a - 6.4, 7.0, 4.0, deck + 1.5), (c + a + 13.0, 9.0, 4.6, deck + 1.5), (c - a + 1.6, 3.0, 3.2, deck + 1.4)):
            for i, (k, m) in enumerate(((1.0, "bush_dark"), (0.62, "bush"))):
                hang = [(0.50, 0.06), (0.44, 0.30), (0.33, 0.34), (0.27, 0.80), (0.19, 0.95), (0.12, 0.50), (0.0, 0.28), (-0.10, 0.62), (-0.17, 0.74), (-0.25, 0.36), (-0.36, 0.44), (-0.45, 0.22), (-0.50, 0.02)]
                rise = [(-0.48, 0.0), (-0.36, 0.55), (-0.18, 0.35), (0.0, 0.75), (0.17, 0.40), (0.33, 0.60), (0.48, 0.05)]
                low = [(x + w * u * (0.8 + 0.2 * k), top - 0.2 - h * v * k * R.uniform(0.85, 1.12)) for u, v in hang]
                up = [(x + w * u * (0.8 + 0.2 * k), top - 0.2 + v * (0.7 + 0.3 * k) - 0.3 * i) for u, v in rise]
                p.mark(crowns(R, up, 0.40) + crowns(R, low, 0.36), y0 - 0.58 - 0.05 * i, m)
    with S.part("lamps on the bridge", fog=0.05, sun=0) as p:
        for i in range(8):
            x = -14.5 + 15 * i
            p.box(x - 0.09, x + 0.09, y0 - 0.1, y0 + 0.08, deck + 1.2, deck + 3.7, "frame"); p.lathe(x, y0, [(0.16, deck + 3.7), (0.34, deck + 3.86), (0.34, deck + 4.34), (0.10, deck + 4.6)], "eve_c", 12, sides=["frame", "eve_c", "frame"])
    with S.part("masts on the bridge", fog=0.06) as p:
        for i in range(9):
            x = -22 + 15 * i
            p.box(x - 0.11, x + 0.11, y1 - 0.5, y1 - 0.28, deck, deck + 6.6, "rail"); p.box(x - 0.07, x + 0.07, y0 + 1.4, y1 - 0.4, deck + 5.6, deck + 5.74, "rail")
            p.wire([(x, y0 + 1.6, deck + 5.6), (x, y0 + 1.6, deck + 5.1)], 0.8)
        for z in (5.1, 5.6):
            p.wire([(-34, y0 + 1.6, deck + z), (122, y0 + 1.6, deck + z)], 0.7)


def express(y=28.4, z=8.2):
    """A train that comes over the bridge now and then."""
    with S.part("express", fog=0.05, ride=(186, 0, 12.5)) as p:
        for i in range(4):
            a, b = -74 + 12.4 * i, -74 + 12.4 * i + 12.0
            p.extrude(rounded(a, b, z + 0.5, z + 3.7, 0.55, 4, "cd"), "xz", y, y + 2.6, "cloth", side="train_top")
            p.box(a, b, y - 0.02, y, z + 0.75, z + 1.25, "banner", skip="k"); p.box(a + 0.3, b - 0.3, y + 0.2, y + 2.4, z, z + 0.5, "train_low")
            for k in range(6):
                u = a + 0.75 + 1.86 * k
                p.mark(rounded(u, u + 1.3, z + 1.7, z + 2.9, 0.16, 3), y, "window", 0.012)
            for k in (3.62, 7.35):
                p.wire([(a + k, y - 0.03, z + 0.6), (a + k, y - 0.03, z + 3.2)], 0.6)
            p.box(a + 2, a + 5, y + 0.5, y + 2.1, z + 3.7, z + 3.95, "train_top"); p.box(a + 7, a + 10, y + 0.5, y + 2.1, z + 3.7, z + 3.95, "train_top")
            if i < 3:
                p.box(b, b + 0.4, y + 0.4, y + 2.2, z + 0.7, z + 3.3, "train_low")


def red_bridge(y=60.0, z=3.4):
    """Far behind: a red one."""
    with S.part("red bridge", fog=0.30, cast=0) as p:
        p.box(6, 78, y, y + 4, z - 0.8, z, "banner", top="deck")
        for s in range(18):
            x = 6 + 4 * s
            p.extrude([(x, z), (x + 0.35, z), (x + 2.18, z + 4.0), (x + 1.82, z + 4.0)], "xz", y, y + 0.3, "banner"); p.extrude([(x + 4, z), (x + 3.65, z), (x + 1.82, z + 4.0), (x + 2.18, z + 4.0)], "xz", y, y + 0.3, "banner")
        p.box(7.6, 76.4, y, y + 0.4, z + 3.9, z + 4.3, "banner")
        for x in (24, 52):
            p.box(x - 0.9, x + 0.9, y + 0.3, y + 3.7, WATER, z - 0.8, "stone"); p.box(x - 1.3, x + 1.3, y - 0.1, y + 4.1, z - 1.5, z - 0.8, "coping")


# ------------------------------------------------------------ houses along the water
def side_house(name, side, x, y0, y1, foot, h, wall, roof, fog, deep=10.0, storeys=2, flat=False):
    """side: 1 stands on the left bank and looks right, -1 the other way round. x: its wall along the water. It reaches from y0 to y1."""
    a, b = (x - deep, x) if side > 0 else (x, x + deep)
    e = 0.012 * side
    with S.part(name, fog=fog, cast=1 if y0 < 26 else 0) as p:
        p.box(a, b, y0, y1, foot - 4, foot + h, wall, skip="kb")
        for s in range(storeys):
            z = foot + 1.0 + (h - 0.9) / storeys * s
            y = y0 + R.uniform(0.7, 1.2)
            while y + 1.5 < y1 - 0.4:
                g = "pane" if R.random() < 0.4 else evening(y * 1.31 + x, z)
                q = x + e
                for m, d, k in (("frame", 0.12, 1.0), (g, 0.0, 2.0)):
                    v = [(x + e * k, y - d, z - d), (x + e * k, y + 1.4 + d, z - d), (x + e * k, y + 1.4 + d, z + 1.45 + d), (x + e * k, y - d, z + 1.45 + d)]
                    p.poly(v if side > 0 else v[::-1], m)
                p.box(min(x, x + 0.22 * side), max(x, x + 0.22 * side), y - 0.2, y + 1.6, z - 0.28, z - 0.14, "coping")
                y += R.choice((2.2, 2.5, 3.1))
            u = a + 1.0 if side > 0 else a + 0.8                            # and the end that looks at us
            while u + 1.2 < b - 0.5:
                window(p, u, z, 1.15, 1.4, y0, "pane" if R.random() < 0.4 else evening(u * 1.7, z + y0), "frame", (2, 1), "coping")
                u += 2.6
        for _ in range(3):
            p.drip(R.uniform(a + 0.5, b - 0.5), foot + h - 0.1, y0, R.uniform(0.6, 1.6), wall.replace("lab_wall", "lab") + "_drip")
        if flat:
            p.box(a - 0.15, b + 0.15, y0 - 0.15, y1 + 0.15, foot + h, foot + h + 0.3, "coping")
    if not flat:
        with S.part(name + " roof", fog=fog, cast=1 if y0 < 26 else 0) as p:
            m, r, z = (a + b) / 2, deep * 0.24, foot + h
            p.extrude([(a - 0.7, z - 0.16), (b + 0.7, z - 0.16), (b + 0.7, z + 0.10), (m, z + r), (a - 0.7, z + 0.10)], "xz", y0 - 0.6, y1 + 0.4, roof, front="wood_dark", side=roof, sides=["wood_dark", "tile_edge", roof, roof, "tile_edge"])
            p.extrude([(a - 0.7, z - 0.16), (m, z + r - 0.28), (b + 0.7, z - 0.16), (b + 0.7, z + 0.10), (m, z + r + 0.02), (a - 0.7, z + 0.10)], "xz", y0 - 0.66, y0 - 0.6, "tile_edge")
            q = b + 0.7 if side > 0 else a - 0.7
            y = y0 + 0.8
            while y < y1:
                p.wire([(q, y, z + 0.11), (m, y, z + r + 0.01)], 0.4)
                y += 1.5


def houses():
    row = lambda y: min(0.40, max(0.0, (y - 12) * 0.0070))
    left = ((14.0, 21.5, 7.2, "brick", 2, 0), (22.6, 26.4, 5.2, "plaster", 1, 0), (34.0, 43.0, 8.6, "plaster", 2, 0), (44.0, 52.0, 6.4, "wood", 2, 0), (53.4, 64.5, 11.0, "brick", 3, 1),
            (66.0, 75.0, 7.4, "plaster", 2, 0))
    right = ((15.0, 25.6, 9.4, "plaster", 3, 1), (34.2, 41.0, 6.4, "brick", 2, 0), (42.0, 53.0, 8.6, "plaster", 2, 0), (54.0, 64.6, 6.8, "wood", 2, 0), (66.0, 76.0, 11.0, "wall", 3, 1))
    for i, (y0, y1, h, wall, n, flat) in enumerate(left):
        side_house("left house %d" % i, 1, 7.4 - 0.5 * (i % 2), y0, y1, 0.0, h, wall, "tile", row(y0), 10.0, n, bool(flat))
    for i, (y0, y1, h, wall, n, flat) in enumerate(right):
        side_house("right house %d" % i, -1, 77.6 + 0.6 * (i % 2), y0, y1, 3.0, h, wall, "tile", row(y0), 10.0, n, bool(flat))
    with S.part("railings along the streets", line=0.8) as p:              # between the houses and the slope
        for x, z in ((9.6, 0.0), (75.6, 3.0)):
            for y0, y1 in ((5.6, 26.0), (34.0, 64.0)):
                p.box(x - 0.05, x + 0.05, y0, y1, z + 1.0, z + 1.12, "rail"); p.box(x - 0.03, x + 0.03, y0, y1, z + 0.5, z + 0.58, "rail")
                for i in range(int((y1 - y0) / 2) + 1):
                    p.box(x - 0.05, x + 0.05, y0 + 2 * i - 0.05, y0 + 2 * i + 0.05, z - 0.3, z + 1.0, "rail")
        for a, b, z in ((-6, 9.8, 0.0), (75.4, 90, 3.0)):
            p.box(a, b, CURB, END, z - 0.5, z, "asphalt", skip="kb")
    for name, text, x, y, top, k, mat, arm in (("sign hotel", "ホテル", 8.7, 35.2, 9.4, 1.9, "neon_b", 6.9), ("sign camera", "カメラ", 76.0, 35.4, 11.4, 1.7, "neon_a", 77.6), ("sign games", "ゲーム", 75.9, 45.0, 14.0, 2.4, "neon_c", 77.6),
                                               ("sign fish", "サカナ", 8.9, 16.6, 6.6, 1.1, "neon_a", 7.4), ("sign coffee", "コーヒー", 76.1, 17.2, 11.8, 1.2, "neon_b", 77.6)):
        neon(S, name, text, x, y, top, k, mat, arm, 0.5)
    with S.part("houses at the end", fog=0.42, cast=0, line=0.8) as p:
        x = 4.0
        while x < 80:
            w = R.uniform(7, 10)
            far_house(p, R, x, END + 1.6 + R.uniform(0, 2), R.uniform(-1.5, 3.5), w, 6, 4.0, 14.0, R.choice(("plaster", "plaster", "wall", "brick")))
            x += w + R.uniform(0.3, 1.4)
        p.box(-20, 110, END, END + 1.2, WATER - 0.3, -4.0, "stone", top="coping")


def boat_house():
    """Boats for hire. Its floor goes on as the deck over the slipway."""
    house("boat house", -9, 7.6, -0.9, 6.6, "plaster", ((1.2, 6.2, 0.0, 2.9),), back=11.4, band=3.45); inside("boat house inside", 1.2, 6.2, 0, 2.9, 8.4)
    with S.part("boat house things", sun=0, line=0.8) as p:
        side_boat(p, 1.6, 5.2, 7.2, 8.0, 1.75, 0.6, "banner", "cloth")                       # a boat on the wall
        for i in range(5):                                                                    # oars in a rack
            x = 1.55 + 0.26 * i
            p.box(x, x + 0.05, 7.9, 8.0, 0.2, 1.5, "wood_top"); p.mark([(x - 0.05, 1.05), (x + 0.10, 1.05), (x + 0.13, 1.62), (x - 0.08, 1.62)], 7.88, ("banner", "cloth_b")[i % 2])
        p.box(3.4, 5.9, 5.6, 6.4, 0, 0.95, "wood"); p.box(3.3, 6.0, 5.5, 6.5, 0.95, 1.05, "wood_top")
        p.lathe(5.4, 5.9, [(0.12, 1.05), (0.14, 1.3), (0.04, 1.42)], "cloth_b", 12)
        for i in range(3):
            p.box(3.6 + 0.3 * i, 3.84 + 0.3 * i, 5.8, 6.1, 1.05, 1.2 + 0.08 * i, ("sign", "cloth_c", "banner")[i])
    with S.part("boat house front") as p:
        for x in (1.05, 6.2):
            p.box(x, x + 0.15, WALL - 0.1, WALL, 0, 3.0, "wood", skip="k")
        p.box(1.05, 6.35, WALL - 0.12, WALL, 2.9, 3.1, "wood", skip="k")
        n = 10                                                             # a striped awning
        for i in range(n):
            a = 0.9 + 5.6 * i / n
            m = "cloth_b" if i % 2 else "cloth"
            p.extrude([(a, 3.32), (a + 5.6 / n, 3.32), (a + 5.6 / n, 3.26), (a, 3.26)], "xz", WALL - 0.02, WALL, m)
            p.poly([(a, WALL - 1.3, 2.72), (a + 5.6 / n, WALL - 1.3, 2.72), (a + 5.6 / n, WALL - 0.02, 3.32), (a, WALL - 0.02, 3.32)], m)
            p.poly([(a, WALL - 1.3, 2.44), (a + 5.6 / n, WALL - 1.3, 2.44), (a + 5.6 / n, WALL - 1.3, 2.72), (a, WALL - 1.3, 2.72)], m)
        windows(p, S, (-1.2, 1.7, 4.6), (4.3,), 1.7, 1.45, WALL, 0.5, 0.0, bars=(2, 2)); poster(p, 6.65, 1.1, 0.6, 0.95, WALL, S.rng); poster(p, 0.0, 1.2, 0.7, 1.0, WALL, S.rng)
        p.tube([(7.25, 4.42, -0.3), (7.25, 4.42, 6.5)], 0.07, "pipe", 8)
        for y in (5.9, 8.4):                                               # windows over the slipway
            for z, g in ((0.95, "pane"), (4.2, "pane_lit")):
                for m, d, e in (("frame", 0.12, 0.012), (evening(y, z) if g == "pane" else g, 0.0, 0.024)):
                    p.poly([(7.6 + e, y - d, z - d), (7.6 + e, y + 1.5 + d, z - d), (7.6 + e, y + 1.5 + d, z + 1.5 + d), (7.6 + e, y - d, z + 1.5 + d)], m)
                p.wire([(7.63, y + 0.75, z), (7.63, y + 0.75, z + 1.5)], 0.8); p.box(7.6, 7.85, y - 0.2, y + 1.7, z - 0.28, z - 0.14, "coping")
        p.extrude([(WALL, 6.55), (11.4, 6.55), (8.0, 8.35)], "yz", 7.3, 7.6, "plaster")       # its gable
        crate(p, 6.55, 3.6, 0, 0.85, 0.6, 0.75); crate(p, 6.62, 3.66, 0.6, 0.7, 0.5, 0.6, "cloth_b")
    tiles("boat house roof", -9.0, 7.7, 6.65, 3.7, 12.3, 1.9)
    neon(S, "sign boats", "ボート", 8.5, 3.1, 5.9, 0.95, "neon_b", None)
    with S.part("post of the sign") as p:
        p.box(8.40, 8.60, 3.2, 3.4, 0, 2.0, "frame"); p.box(8.2, 8.8, 3.0, 3.6, 0, 0.12, "frame")
    with S.part("lanterns of the boat house", sun=0) as p:
        for x in (0.7, 6.55):
            lantern(p, x, 3.5, 3.1, 0.3, "lantern", 0.18)


def tea_house():
    """Two wooden floors with a view over the water."""
    house("tea house", 78.2, 94, 2.1, 9.9, "wood", ((79.4, 83.2, 3.0, 5.7),), back=11.4, band=6.55); inside("tea house inside", 79.4, 83.2, 3.0, 5.7, 8.0)
    with S.part("tea house things", sun=0, line=0.8) as p:
        for z in (3.9, 4.65):                                              # tins of tea
            p.box(79.6, 83.0, 7.4, 7.9, z, z + 0.06, "warm_dark")
            x = 79.8
            while x < 82.7:
                h, w = S.rng.uniform(0.3, 0.46), S.rng.uniform(0.2, 0.3)
                p.box(x, x + w, 7.5, 7.7, z + 0.06, z + 0.06 + h, S.rng.choice(("vend_b", "banner", "cloth_b", "vend_a", "warm_glare")), skip="kb"); x += w + 0.08
        p.box(81.0, 83.0, 5.6, 6.3, 3.0, 3.9, "wood"); p.box(80.9, 83.1, 5.5, 6.4, 3.9, 4.0, "wood_top"); p.lathe(81.6, 5.9, [(0.16, 4.0), (0.2, 4.18), (0.13, 4.34), (0.04, 4.4)], "frame", 14)
    with S.part("tea house front") as p:
        for x in (79.25, 83.2):
            p.box(x, x + 0.15, WALL - 0.1, WALL, 3, 5.8, "wood_dark", skip="k")
        for i in range(1, 40):                                             # planks
            x = 78.2 + 0.4 * i
            if not 79.2 < x < 83.4:
                p.wire([(x, WALL - 0.006, 3.0), (x, WALL - 0.006, 6.55)], 0.35)
        p.box(78.15, 94, WALL - 0.08, WALL, 9.1, 9.3, "wood_top", skip="k"); p.box(78.15, 94, WALL - 0.10, WALL, 3.0, 3.3, "wood_dark", skip="k")
        p.box(79.1, 83.5, WALL - 0.8, WALL, 5.95, 6.1, "tile_edge", bottom="wood_dark")
        for i in range(5):                                                 # a short curtain
            a = 79.46 + 0.75 * i
            p.extrude([(a, 5.68), (a + 0.72, 5.68), (a + 0.70, 4.86 + 0.05 * (i % 2)), (a + 0.02, 4.84)], "xz", WALL - 0.02, WALL + 0.02, "navy_edge")
        p.mark(circle(81.3, 5.28, 0.27, 24), WALL - 0.02, "cloth", 0.012); p.mark([(81.13, 5.32), (81.47, 5.32), (81.42, 5.14), (81.18, 5.14)], WALL - 0.02, "navy", 0.02)      # with a cup on it
        for x in (79.0, 80.9, 82.8):
            window(p, x, 7.1, 1.35, 1.75, WALL, "pane_lit" if x != 80.9 else "pane", "wood", (3, 3), "wood_top")
        fence(p, 78.4, 85.0, WALL - 0.75, 6.75, 0.75, 1.6); p.box(78.3, 85.2, WALL - 0.85, WALL, 6.62, 6.75, "wood", skip="k")
        for y in (5.5, 8.3):                                               # wide windows over the water
            for z, g in ((3.9, "pane_lit"), (7.2, "pane_dim" if y < 6 else "pane_lit")):
                for m, d, e in (("wood_dark", 0.12, 0.012), (g, 0.0, 0.024)):
                    p.poly([(78.2 - e, y - d, z - d), (78.2 - e, y - d, z + 1.6 + d), (78.2 - e, y + 2.1 + d, z + 1.6 + d), (78.2 - e, y + 2.1 + d, z - d)], m)
                for k in (0.7, 1.4):
                    p.wire([(78.17, y + k, z), (78.17, y + k, z + 1.6)], 0.8)
                p.wire([(78.17, y, z + 0.8), (78.17, y + 2.1, z + 0.8)], 0.8); p.box(77.95, 78.2, y - 0.2, y + 2.3, z - 0.28, z - 0.14, "wood_top")
        p.extrude([(WALL, 9.8), (11.4, 9.8), (8.0, 11.7)], "yz", 78.2, 78.5, "wood")
        plant(p, 78.9, 4.05, 3, S.rng, 0.9); plant(p, 83.75, 4.0, 3, S.rng, 0.8)
    tiles("tea house roof", 78.1, 94, 9.95, 3.7, 12.3, 2.0)
    with S.part("lanterns of the tea house", sun=0) as p:
        for i in range(4):
            lantern(p, 79.3 + 1.32 * i, 3.75, 6.0, 0.27, "lantern" if i % 2 else "lantern_b", 0.1)


banks(); quay(); green(); slip_deck(); hoist(); gauge_house(); terraces(); lanterns_across(); boats(); arch_bridge(); express(); red_bridge(); houses(); boat_house(); tea_house()
willow("willow", 57.6, 3.9, 6.6, 7.6, 7.4, [(59.2, 4.2, -4.4), (58.9, 4.1, -1.6), (58.0, 4.0, 1.0), (57.7, 3.9, 4.0)])
S.save()
