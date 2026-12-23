"""The old bridge: stone, water and one great ring. Broad decks to fight on, broken in two places, and shallow water below.
REBUILD=1 art/place.sh bridge

Its grid is game/rooms/bridge_01.json. x and height are the cells of the room, height 0 is the floor of the door on the left.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import arcade, boards, eave, flag, lantern, leaves, sag, stroke
from place_kit import Place, bend, circle, rect, rounded

S = Place("bridge", seed=47, palette="station")
S.wide(78)
S.mirror(-4, 82, -8, 8, deep=4.6)
S.doors(0, 78, 4)
S.dry(2.8, 15.4, 6.6, -2.4, 5.6)
LOW = -7                                                                 # the water
DECKS = ((-9, 21, 0), (37, 55, 0))                                         # whole pieces of the bridge


def deck(name, x0, x1, z, back=3.4):
    """A stretch of the bridge: pale coping stones, and a band of blocks below them."""
    with S.part(name, floor=1) as p:
        p.slab([(x0, -1.5), (x1, -1.5), (x1, back), (x0, back)], z, 0.55, top="stone", side="stone", lip="lip", bevel=0.09)
        x = x0 + 1.0
        while x < x1 - 0.8:                                                # joints of the coping
            p.wire([(x, -1.506, z - 0.09), (x, -1.506, z - 0.55)], 0.6); p.wire([(x, -1.42, z + 0.004), (x + S.rng.uniform(-0.1, 0.1), back, z + 0.004)], 0.35)
            x += S.rng.uniform(2.2, 3.4)
        p.wire([(x0, 0.9, z + 0.004), (x1, 0.9, z + 0.004)], 0.35)
        p.chips(x0 + 0.8, x1 - 0.8, z - 0.09, -1.5, "stone", 0.6, 0.3, seams=False)
    with S.part(name + " band") as p:
        p.box(x0 + 0.1, x1 - 0.1, -1.2, back - 0.1, z - 1.9, z - 0.55, "navy", bottom="navy"); p.box(x0 + 0.04, x1 - 0.04, -1.32, back - 0.05, z - 0.85, z - 0.55, "navy_edge")
        x = x0 + 1.6
        while x < x1 - 1:
            p.wire([(x, -1.206, z - 0.85), (x, -1.206, z - 1.9)], 0.45)
            x += 3.1


def pier(p, x, z, w=2.5, back=3.1):
    """A pier of the bridge, with the two curved bands of cut stone that run down it."""
    p.box(x - w / 2, x + w / 2, 1.35, back, LOW - 1, z - 1.9, "stone")
    p.box(x - w / 2 - 0.18, x + w / 2 + 0.18, 1.2, back + 0.1, LOW - 1, LOW + 0.9, "stone"); p.box(x - w / 2 - 0.26, x + w / 2 + 0.26, 1.1, back + 0.1, LOW + 0.9, LOW + 1.12, "lip")
    for s in (-1, 1):
        q = [(x + s * 0.34, LOW + 1.12), (x + s * 0.34, z - 3.2)] + [(x + s * (0.34 + 0.9 * (1 - math.cos(math.radians(a)))), z - 3.2 + 1.0 * math.sin(math.radians(a))) for a in range(15, 91, 15)]
        p.wire([(a, 1.344, b) for a, b in q], 0.6)
    for zz in (LOW + 2.6, LOW + 4.2):
        p.wire([(x - w / 2, 1.344, zz), (x - 0.34, 1.344, zz)], 0.45); p.wire([(x + 0.34, 1.344, zz), (x + w / 2, 1.344, zz)], 0.45)


def arch(p, a, b, z):
    """The flat arch between two piers, dark inside."""
    n, r = 12, 1.5
    q = [(a, z - 1.9), (a, z - 1.9 - r)] + [(a + r * (1 - math.cos(math.radians(t))), z - 1.9 - r + (r - 0.25) * math.sin(math.radians(t))) for t in range(10, 91, 10)]
    q += [(b - r * (1 - math.cos(math.radians(t))), z - 1.9 - r + (r - 0.25) * math.sin(math.radians(t))) for t in range(90, 9, -10)] + [(b, z - 1.9 - r), (b, z - 1.9)]
    p.extrude(q, "xz", 1.5, 2.9, "navy", side="navy")


def bridge():
    for i, (x0, x1, z) in enumerate(DECKS):
        deck(f"deck {i + 1}", x0, x1, z)
    with S.part("piers") as p:
        for x in (2.0, 11.0, 19.6, 38.4, 46.0, 53.6):
            pier(p, x, 0)
        for a, b in ((-7, 0.75), (3.25, 9.75), (12.25, 18.35), (39.65, 44.75), (47.25, 52.35)):
            arch(p, a, b, 0)
    with S.part("drips") as p:
        for x, h in ((3.4, 0.8), (7.7, 0.5), (12.9, 1.0), (13.05, 0.5), (17.0, 0.7), (40.4, 0.9), (44.2, 0.6), (50.1, 1.0)):
            p.drip(x, -0.85, -1.2, h, "navy_drip")
    # what is left between them: two stumps, and blocks that have come down
    with S.part("stumps", floor=1) as p:
        for x0, x1, z in ((26, 32, -1), (59, 63, 2)):
            p.slab([(x0, -1.3), (x1, -1.3), (x1, 3.0), (x0, 3.0)], z, 0.5, top="stone", side="stone", lip="lip", bevel=0.09)
            p.chips(x0 + 0.3, x1 - 0.3, z - 0.09, -1.3, "stone", 1.0, 0.3)
        for x0, x1, z in ((21, 24, -4), (33, 36, -4), (55, 58, -4)):
            p.slab([(x0, -1.2), (x1 - 0.15, -1.2), (x1, 1.9), (x0 + 0.1, 2.2)], z, 0.6, top="stone", side="stone", lip="lip", bevel=0.07)
            p.chips(x0 + 0.2, x1 - 0.2, z - 0.07, -1.2, "stone", 1.0, 0.3)
    with S.part("stump walls") as p:
        p.extrude([(26.15, -1.5), (26.9, -2.6), (27.1, LOW - 1), (31.0, LOW - 1), (31.2, -2.8), (31.85, -1.5)], "xz", -1.05, 2.9, "stone")
        p.extrude([(59.1, 1.5), (62.9, 1.5), (62.9, LOW - 1), (59.1, LOW - 1)], "xz", -1.05, 2.9, "stone")
        for zz in (-3.4, -5.2):
            p.wire([(27.0, -1.056, zz), (31.1, -1.056, zz)], 0.5)
        for zz in (0.1, -1.7, -3.5, -5.3):
            p.wire([(59.1, -1.056, zz), (62.9, -1.056, zz)], 0.5)
        for x, z0, z1 in ((28.6, -1.5, -3.4), (30.0, -3.4, -5.2), (28.2, -5.2, -7), (60.6, 1.5, 0.1), (61.8, 0.1, -1.7), (60.2, -1.7, -3.5), (61.4, -3.5, -5.3)):
            p.wire([(x, -1.056, z0), (x, -1.056, z1)], 0.5)
        for x0, x1 in ((21.15, 23.8), (33.15, 35.8), (55.15, 57.8)):
            p.box(x0, x1, -1.0, 1.8, LOW - 1, -4.6, "stone"); p.wire([((x0 + x1) / 2 + 0.3, -1.006, -4.6), ((x0 + x1) / 2 + 0.3, -1.006, LOW)], 0.5); p.wire([(x0, -1.006, -5.8), (x1, -1.006, -5.8)], 0.5)
    boards(S, "planks", 27, 31, 3)
    with S.part("plank posts") as p:
        for x in (27.4, 30.6):
            p.box(x - 0.13, x + 0.13, 1.24, 1.5, -1, 6.4, "wood"); p.box(x - 0.2, x + 0.2, 1.17, 1.57, 6.4, 6.52, "wood_lip")
        p.box(27.0, 31.0, 1.3, 1.44, 5.8, 5.98, "wood")
        flag(p, 28.4, 5.7, 1.2, 2.2, 1.32, "cloth_b", None)
    with S.part("parapets") as p:                                          # low walls at the back of the decks
        for x0, x1, z in ((14.4, 20.6, 0), (37.4, 41.4, 0), (50.4, 54.6, 0), (64.4, 70.0, 4)):
            p.box(x0, x1, 2.7, 3.15, z, z + 0.95, "stone"); p.box(x0 - 0.08, x1 + 0.08, 2.6, 3.25, z + 0.95, z + 1.15, "lip", front="stone")
            for x in (x0 + 0.1, x1 - 0.5):
                p.box(x - 0.12, x + 0.52, 2.5, 3.3, z, z + 1.45, "stone"); p.box(x - 0.2, x + 0.6, 2.42, 3.38, z + 1.45, z + 1.62, "lip", front="stone")


def water():
    with S.part("water", floor=1) as p:
        p.box(-9, 90, -1.5, 14, LOW - 0.12, LOW, "fall_shade", top="floor")
    with S.part("weir") as p:
        p.box(-9, 90, -1.42, 0, LOW - 1.1, LOW - 0.12, "fall"); p.box(-9, 90, -1.62, -1.3, LOW - 1.6, LOW - 0.9, "stone", top="stone")
        x = -8.4
        while x < 89:
            w = S.rng.uniform(0.2, 0.7)
            p.mark(rect(x, x + w * 0.35, LOW - 0.95, LOW - 0.16), -1.42, "fall_shade")
            x += w + S.rng.uniform(0.3, 1.1)
        p.box(-9, 90, -1.5, 2, LOW - 16, LOW - 1.5, "navy")
        for x in range(-6, 90, 8):
            p.box(x, x + 1.3, -1.75, -1.5, LOW - 16, LOW - 1.6, "navy_edge")
        for _ in range(16):
            p.drip(S.rng.uniform(-3, 80), LOW - 1.6, -1.5, S.rng.uniform(0.6, 2.2), "navy_drip")
    with S.part("stones in the water") as p:
        for x, y, w, h in ((5.4, 3.6, 1.6, 0.7), (6.7, 3.1, 0.9, 0.4), (15.2, 3.9, 1.4, 0.6), (24.8, 3.0, 1.2, 0.55), (42.4, 3.4, 1.8, 0.8), (43.9, 3.0, 0.8, 0.35), (49.8, 3.8, 1.3, 0.6), (65.8, 3.4, 1.5, 0.7), (73.0, 3.6, 1.2, 0.5)):
            p.extrude([(x, LOW - 0.1), (x + 0.12 * w, LOW + 0.7 * h), (x + 0.42 * w, LOW + h), (x + 0.8 * w, LOW + 0.82 * h), (x + w, LOW + 0.3 * h), (x + w, LOW - 0.1)], "xz", y, y + 0.8, "stone")


def pavilion():
    """Where you come out: dark wood, a long banner, a roof that points over the valley."""
    with S.part("pavilion") as p:
        for x in (3.6, 13.2):
            p.box(x - 0.62, x + 0.62, 2.1, 3.3, 0, 0.5, "stone"); p.box(x - 0.52, x + 0.52, 2.2, 3.2, 0.5, 0.95, "stone"); p.box(x - 0.6, x + 0.6, 2.12, 3.28, 0.95, 1.1, "lip", front="stone")
            p.box(x - 0.40, x + 0.40, 2.3, 3.1, 1.1, 6.0, "navy"); p.wire([(x - 0.22, 2.294, 1.1), (x - 0.22, 2.294, 5.4)], 0.5); p.wire([(x + 0.22, 2.294, 1.1), (x + 0.22, 2.294, 5.4)], 0.5)
            p.box(x - 0.55, x + 0.55, 2.2, 3.2, 5.4, 5.62, "navy_edge"); p.box(x - 0.8, x + 0.8, 2.0, 3.3, 6.0, 6.35, "navy"); p.box(x - 1.15, x + 1.15, 1.85, 3.4, 6.35, 6.7, "navy")
        p.box(-9, 14.2, 2.3, 3.1, 6.7, 7.5, "navy"); p.box(-9, 14.4, 2.15, 3.2, 7.5, 7.75, "navy_edge")
        for x in (5.4, 7.0, 8.6, 10.2, 11.8):
            p.wire([(x, 2.294, 6.7), (x, 2.294, 7.5)], 0.5)
        p.box(5.0, 11.8, 2.6, 2.8, 0.0, 0.75, "navy", top="navy_edge"); p.box(4.8, 12.0, 2.5, 2.9, 0.75, 0.92, "navy_edge")
        for x in (6.2, 7.4, 8.6, 9.8, 11.0):
            p.box(x - 0.08, x + 0.08, 2.52, 2.62, 0, 0.75, "navy_edge")
    with S.part("pavilion roof") as p:                                     # its edge curves up at the end
        q = [(2.8, 7.75), (12.4, 7.75), (14.6, 7.95), (16.2, 8.45), (17.0, 9.0)]
        up = [(17.25, 9.3), (16.3, 9.25), (14.6, 8.85), (12.4, 8.7), (2.8, 8.7)]
        p.extrude(q + up, "xz", -2.3, 5.4, "navy", front="navy", side="navy", sides=["navy"] * 4 + ["navy_edge"] * 6)
        for y in (-1.6, 0.4, 2.0, 4.0):
            p.box(2.8, 13.2, y, y + 0.3, 7.45, 7.75, "navy_edge", bottom="navy")
        for i in range(17):
            x = 3.4 + 0.72 * i
            z = 7.75 if x < 12.4 else 7.75 + (x - 12.4) * 0.12
            p.wire([(x, -2.306, z + 0.42), (x, -2.306, z + 0.95)], 0.55)
        p.wire([(2.8, -2.306, 8.17), (12.4, -2.306, 8.17), (14.6, -2.306, 8.38), (16.3, -2.306, 8.82)], 0.6)
        p.box(2.8, 14.0, 0.6, 2.2, 8.7, 9.7, "navy"); p.box(2.8, 14.5, 0.3, 2.5, 9.7, 10.0, "navy_edge")
        p.box(2.8, 13.0, 0.9, 1.9, 10.0, 18.0, "navy")
    with S.part("pavilion banner") as p:
        flag(p, 9.0, 6.4, 1.35, 4.7, 1.7)
    with S.part("pavilion lamp", sun=0) as p:
        lantern(p, 5.8, 1.6, 7.4, 0.34, "lantern_b", 1.1)


def tree():
    with S.part("maple trunk") as p:
        p.tube(bend([(43.2, 4.6, -7), (43.6, 4.4, -2.0), (42.4, 4.0, 1.6), (43.4, 3.9, 4.4), (42.6, 3.8, 6.4)], 1.4), 0.34, "trunk", 12, r2=0.15)
        for q in ([(43.3, 3.9, 3.6), (41.4, 3.7, 5.2), (39.8, 3.6, 6.4)], [(43.3, 3.9, 4.6), (45.4, 3.7, 6.0), (47.2, 3.6, 6.8)], [(42.7, 3.8, 6.0), (43.6, 3.8, 7.6), (44.2, 3.7, 8.6)], [(42.7, 3.8, 6.0), (41.2, 3.8, 7.4), (40.6, 3.7, 8.4)]):
            p.tube(q, 0.13, "trunk", 8, r2=0.04)
    with S.part("maple leaves", line=0.75) as p:
        leaves(p, ((39.6, 4.0, 6.9, 3.6, 1.7), (47.4, 4.1, 7.1, 3.6, 1.7), (43.4, 4.3, 8.9, 4.8, 2.3), (41.0, 3.5, 8.5, 3.2, 1.6), (45.6, 3.5, 8.3, 3.4, 1.7), (38.4, 3.3, 6.0, 1.9, 0.9), (48.6, 3.3, 6.2, 1.9, 0.9), (43.2, 3.2, 7.4, 3.0, 1.4), (44.0, 3.4, 10.4, 2.6, 1.3)), S.rng, n=40)
        for _ in range(26):
            u, v = S.rng.uniform(37.5, 50), S.rng.uniform(-0.6, 3.0)
            p.poly([(u, v, 0.008), (u + 0.13, v - 0.03, 0.008), (u + 0.19, v + 0.07, 0.008), (u + 0.06, v + 0.1, 0.008)], "leaf")


def end():
    """Up to the next door: broad steps and a wall."""
    with S.part("landing", floor=1) as p:
        p.slab([(63, -1.5), (90, -1.5), (90, 5.4), (63, 5.4)], 4, 0.6, top="stone", side="stone", lip="lip", bevel=0.09)
        p.chips(63.6, 89, 3.91, -1.5, "stone", 0.6, 0.3)
        for x in range(66, 90, 4):
            p.wire([(x + 0.2, -1.4, 4.004), (x + 0.2, 5.4, 4.004)], 0.35)
        p.wire([(63.2, 0.9, 4.004), (90, 0.9, 4.004)], 0.35)
    with S.part("landing wall") as p:
        p.box(63.15, 90, -1.25, 5, LOW - 1, 3.4, "stone"); p.box(63.05, 90, -1.4, 5, 2.4, 3.4, "navy"); p.box(63.0, 90, -1.46, 5, 2.4, 2.6, "navy_edge")
        p.box(63.0, 90, -1.45, 5, LOW - 1, LOW + 0.9, "stone")
        for i, zz in enumerate((1.0, -0.6, -2.2, -3.8, -5.4)):
            p.wire([(63.15, -1.256, zz), (90, -1.256, zz)], 0.45)
            for k in range(7):
                x = 64.2 + 3.6 * k + (1.8 if i % 2 else 0)
                p.wire([(x, -1.256, zz), (x, -1.256, zz + (1.4 if i == 0 else 1.6))], 0.45)
        for x, h in ((64.6, 1.6), (69.2, 1.1), (69.35, 2.2), (74.0, 1.4)):
            p.drip(x, 2.4, -1.25, h, "stone_drip")
        p.cyl((67.0, -1.3, -2.6), (67.0, -1.05, -2.6), 0.85, "navy", 26); p.cyl((67.0, -1.42, -2.6), (67.0, -1.3, -2.6), 1.05, "stone", 26, cap="stone")   # an outlet
        q = circle(67.0, -2.6, 0.74, 26)
        p.mark(q, -1.42, "navy")
        p.extrude([(66.5, -2.75), (67.5, -2.75), (67.42, LOW), (66.58, LOW)], "xz", -1.5, -1.44, "fall"); p.mark(rect(66.72, 66.82, LOW + 0.2, -2.9), -1.5, "fall_shade"); p.mark(rect(67.12, 67.18, LOW + 0.5, -3.1), -1.5, "fall_shade")
    with S.part("post with a red cloth") as p:
        x, y = 70.8, 2.6
        p.box(x - 0.55, x + 0.55, y - 0.55, y + 0.55, 4, 4.7, "stone"); p.box(x - 0.65, x + 0.65, y - 0.65, y + 0.65, 4.7, 4.9, "lip", front="stone")
        p.box(x - 0.36, x + 0.36, y - 0.36, y + 0.36, 4.9, 6.5, "stone"); p.box(x - 0.48, x + 0.48, y - 0.48, y + 0.48, 6.5, 6.72, "lip", front="stone"); p.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 6.72, 7.1, "stone")
        p.box(x - 0.40, x + 0.40, y - 0.40, y + 0.40, 5.9, 6.2, "banner")
        for a, b in ((0.0, 0.0), (0.34, 0.12)):
            p.extrude([(x - 0.3, 6.18 - a * 0.4), (x - 1.0, 5.98 - a), (x - 1.9, 5.5 - a), (x - 2.7, 5.55 - a + b), (x - 2.45, 5.3 - a), (x - 1.8, 5.18 - a), (x - 0.95, 5.66 - a), (x - 0.3, 5.95 - a * 0.4)], "xz", y - 0.46 - b, y - 0.42 - b, "banner")
    with S.part("high wall") as p:
        p.box(72.2, 92, 4.4, 9, 4, 12.6, "stone"); p.box(72.0, 92, 4.2, 9.2, 12.6, 13.0, "lip", front="stone"); p.box(72.0, 92, 4.2, 9.2, 4, 4.5, "stone")
        for z in (6.4, 8.4, 10.4):
            p.wire([(72.2, 4.394, z), (92, 4.394, z)], 0.45)
        q = rounded(73.3, 75.5, 5.0, 11.2, 1.0, 8, "cd")
        p.mark(q, 4.4, "navy"); p.wire([(a, 4.38, b) for a, b in q + q[:1]], 0.9)
        p.drip(76.4, 12.6, 4.4, 2.0, "stone_drip"); p.drip(72.8, 12.6, 4.4, 1.2, "stone_drip")


def ring():
    """The great ring over the valley, and the river that falls through it."""
    cx, cz, y, R, r = 30.0, 7.4, 30, 9.0, 7.0
    f = dict(fog=0.16, line=0.9)
    with S.part("ring", **f) as p:
        p.extrude([circle(cx, cz, R, 72), circle(cx, cz, r, 72)], "xz", y, y + 3.5, "stone")
        q = circle(cx, cz, R - 0.7, 72)
        p.wire([(a, y - 0.02, b) for a, b in q + q[:1]], 0.6)
        for a in (0, 45, 90, 135, 180, 225, 315):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.wire([(cx + r * c, y - 0.02, cz + r * s), (cx + R * c, y - 0.02, cz + R * s)], 0.6)
        p.box(cx - 0.9, cx - 0.35, y - 0.3, y + 3, cz + r - 0.4, cz + R + 1.4, "navy"); p.box(cx + 0.35, cx + 0.9, y - 0.3, y + 3, cz + r - 0.4, cz + R + 1.4, "navy")
    with S.part("ring towers", **f) as p:
        for s in (-1, 1):
            a, b = cx + s * (R - 0.8), cx + s * (R + 3.6)
            p.box(min(a, b), max(a, b), y + 0.4, y + 5, LOW - 14, cz + R - 2.4, "stone")
            p.wire([(cx + s * (R + 0.9), y + 0.38, LOW - 5), (cx + s * (R + 0.9), y + 0.38, cz + 5), (cx + s * (R + 2.6), y + 0.38, cz + 5), (cx + s * (R + 2.6), y + 0.38, LOW - 5)], 0.6)
            a, b = cx + s * (R - 1.2), cx + s * (R + 4.6)
            z = cz + R - 2.4
            p.box(min(a, b), max(a, b), y, y + 5.5, z, z + 1.1, "banner"); p.box(min(a, b), max(a, b), y - 0.1, y + 5.6, z + 0.95, z + 1.15, "navy_edge")
            for i in range(7):
                u = min(a, b) + 0.4 + i * 0.85
                p.wire([(u, y - 0.02, z), (u, y - 0.02, z + 0.95)], 0.5)
            low, high = cx + s * (R - 1.6), cx + s * (R + 5.6)
            p.extrude([(low, z + 1.15), (high, z + 1.15), (high + s * 0.7, z + 1.9), (high - s * 1.0, z + 1.75), (high - s * 1.8, z + 2.3), (low, z + 2.3)], "xz", y - 0.8, y + 6, "navy", side="navy_edge")
        p.extrude([(cx - 7.4, cz + R + 1.4), (cx + 7.4, cz + R + 1.4), (cx + 8.6, cz + R + 2.3), (cx + 6.6, cz + R + 2.2), (cx + 5.4, cz + R + 3.4), (cx - 5.4, cz + R + 3.4), (cx - 6.6, cz + R + 2.2), (cx - 8.6, cz + R + 2.3)], "xz", y - 1.2, y + 6, "navy", side="navy_edge")
        for i in range(17):
            u = cx - 5.6 + 0.7 * i
            p.wire([(u, y - 1.22, cz + R + 1.9), (u, y - 1.22, cz + R + 3.2)], 0.45)
        for s in (-1, 1):
            p.box(cx + s * 3.6 - 1.3, cx + s * 3.6 + 1.3, y - 0.2, y + 3, cz + R - 0.9, cz + R + 1.4, "banner")
            for i in range(5):
                p.wire([(cx + s * 3.6 - 1.0 + 0.5 * i, y - 0.22, cz + R - 0.9), (cx + s * 3.6 - 1.0 + 0.5 * i, y - 0.22, cz + R + 1.4)], 0.5)
    with S.part("dam", **f) as p:
        p.box(cx - R - 0.8, cx + R + 0.8, y + 1.0, y + 6, LOW - 14, cz - r + 0.3, "stone")
        for z in (-1.4, -3.8, -6.2):
            p.wire([(cx - R - 0.8, y + 0.98, z), (cx + R + 0.8, y + 0.98, z)], 0.5)
        for s in (-1, 1):                                                  # pipes that curve away from the ring
            p.tube(bend([(cx + s * 1.9, y + 0.4, cz - r - 0.2), (cx + s * 3.6, y + 0.4, cz - r - 0.2), (cx + s * 3.6, y + 0.4, -3.2), (cx + s * 7.6, y + 0.4, -3.2), (cx + s * 7.6, y + 0.4, -14)], 1.3), 0.42, "stone", 12)
            p.box(cx + s * 1.75 - 0.75, cx + s * 1.75 + 0.75, y - 0.5, y + 2, cz - r - 0.9, cz - r + 0.5, "stone")
    with S.part("waterfall", line=0.7, **{"fog": 0.05}) as p:
        a, b = cx - 1.0, cx + 1.0
        p.extrude([(a, cz - r + 0.42), (b, cz - r + 0.42), (b + 0.18, -16), (a - 0.18, -16)], "xz", y - 0.35, y + 0.6, "fall")
        for i, (u, z, h) in enumerate(((-0.72, -0.4, 3.4), (-0.4, -2.6, 5.0), (-0.1, -0.2, 2.2), (0.18, -4.2, 6.0), (0.5, -1.2, 3.0), (0.74, -5.0, 5.0), (-0.62, -7.0, 4.0), (0.05, -8.6, 5.0), (0.44, -9.8, 4.0))):
            p.mark(rect(cx + u, cx + u + 0.11, z - h, z), y - 0.35, "fall_shade")


def ridge(rng, x0, x1, humps, step=0.7, rough=0.5):
    """The outline of a wooded hill: (middle, height, half its width)."""
    n = round((x1 - x0) / step)
    out = []
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        z = max(h * max(0.0, 1 - ((x - c) / w) ** 2) ** 0.8 for c, h, w in humps)
        out.append((x, z + (rng.uniform(0.0, rough) if i % 2 else -rng.uniform(0, rough * 0.4))))
    return out


def valley():
    r = random.Random(9)
    how = dict(cast=0, sun=0)
    with S.part("far hills", line=0.55, **how) as p:
        for deep, foot, humps, mat in ((190, -46, ((-70, 62, 74), (10, 74, 66), (74, 58, 60), (150, 76, 76)), "hill_c"), (130, -40, ((-52, 46, 56), (24, 38, 44), (82, 52, 52), (140, 44, 46)), "hill_b")):
            q = [(x, foot + z) for x, z in ridge(r, -120, 200, humps, 4.5, 1.6)]
            p.mark([(-120, foot - 60), (200, foot - 60)] + q[::-1], deep, mat)
    with S.part("old aqueduct", fog=0.45, line=0.7, cast=0) as p:
        arcade(p, -40, 128, -46, -4.0, 74, 80, "stone", 14, 3.0, 5.0)
        p.box(-40, 128, 73, 81, -4.0, -2.4, "stone")
    with S.part("near hills", line=0.75, **how) as p:
        for deep, foot, humps, mat in ((44, -30, ((-6, 38, 25), (66, 36, 24), (96, 40, 26)), "hill_a"), (26, -24, ((0, 20, 15), (56, 19, 13), (76, 27, 17)), "hill_tree")):
            q = [(x, foot + z) for x, z in ridge(r, -40, 120, humps, 0.62, 0.75)]
            p.mark([(-40, foot - 20), (120, foot - 20)] + q[::-1], deep, mat)


bridge(); water(); pavilion(); tree(); end(); ring(); valley()

if __name__ == "__main__":
    S.save()
