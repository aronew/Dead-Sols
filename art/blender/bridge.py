"""The old bridge: stone, water and one great ring. Broad decks to fight on, broken in two places, and shallow water below.
REBUILD=1 art/place.sh bridge

Its grid is game/rooms/bridge_01.json. x and height are the cells of the room, height 0 is the floor of the door on the left.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import arcade, boards, cliff, flag, lantern, maple, mist, old_roof, pine, range_, shutters, slope
from place_kit import RIM, Part, Place, bend, circle, rect, rounded

S = Place("bridge", seed=47, palette="station")
S.wide(78)
S.mirror(-4, 82, -8, 8, deep=4.6)
S.doors(0, 78, 4)
S.dry(2.8, 15.4, 6.6, -2.4, 5.6, edge=((3, -2.34, 7.8), (13, -2.34, 7.8)))
S.says["city"] = 0                                                         # here mountains hide it
LOW = -7                                                                 # the water
DECKS = ((-9, 21, 0),)                                                     # whole pieces of the bridge
HUMP = S.floor(37, 55)                                                     # and one that goes up and over: stairs, a level top, stairs


def deck(name, x0, x1, z, back=3.4):
    """A stretch of the bridge: pale coping stones, and a band of blocks below them."""
    with S.part(name, floor=1) as p:
        p.slab([(x0, -1.5), (x1, -1.5), (x1, back), (x0, back)], z, 0.55, top="stone", side="stone", lip="lip")
        x = x0 + 1.0
        while x < x1 - 0.8:                                                # joints of the coping
            p.wire([(x, -1.506, z - RIM), (x, -1.506, z - 0.55)], 0.6); p.wire([(x, -1.42, z + 0.004), (x + S.rng.uniform(-0.1, 0.1), back, z + 0.004)], 0.35)
            x += S.rng.uniform(2.2, 3.4)
        p.wire([(x0, 0.9, z + 0.004), (x1, 0.9, z + 0.004)], 0.35)
        p.chips(x0 + 0.8, x1 - 0.8, z - RIM, -1.5, "stone", 0.6, 0.3, seams=False)
    with S.part(name + " band") as p:
        p.box(x0 + 0.1, x1 - 0.1, -1.2, back - 0.1, z - 1.9, z - 0.55, "navy", bottom="navy"); p.box(x0 + 0.04, x1 - 0.04, -1.32, back - 0.05, z - 0.85, z - 0.55, "navy_edge")
        x = x0 + 1.6
        while x < x1 - 1:
            p.wire([(x, -1.206, z - 0.85), (x, -1.206, z - 1.9)], 0.45)
            x += 3.1


def pier(p, x, z, w=2.5, back=3.1):
    """A pier of the bridge, with the two curved bands of cut stone that run down it."""
    p.box(x - w / 2, x + w / 2, 1.35, back, LOW - 1, z - 1.9, "stone")
    p.box(x - w / 2 - 0.18, x + w / 2 + 0.18, 1.2, back + 0.1, LOW - 1, LOW + 0.9, "stone"); p.box(x - w / 2 - 0.26, x + w / 2 + 0.26, 1.1, back + 0.1, LOW + 0.9, LOW + 1.12, "coping")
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


def step(x):
    """The height of the step at x on the hump."""
    z = Part._height(HUMP, x)
    return z if z in (0, 2) else round(z * 4) / 4


def hump():
    """The high part of the bridge: a flight up, a level top, a flight down, on one great round arch. With the water it makes a full circle."""
    mid, r = 46.0, 6.3
    with S.part("hump", floor=1) as p:
        p.ground(HUMP, -1.5, 3.4, deep=0.55, top="stone", side="stone", ends="ab")
        for x in (43.6, 45.2, 46.9, 48.5):
            p.wire([(x, -1.42, 2.004), (x + S.rng.uniform(-0.1, 0.1), 3.4, 2.004)], 0.35); p.wire([(x, -1.506, 2 - RIM), (x, -1.506, 1.45)], 0.6)
        p.wire([(42.3, 0.9, 2.004), (49.7, 0.9, 2.004)], 0.35)
        p.chips(42.6, 49.4, 2 - RIM, -1.5, "stone", 0.7, 0.3, seams=False)
    curve = [(37.1 + 17.8 * i / 24, 0.10 - 21.25 + math.sqrt(21.25 ** 2 - (37.1 + 17.8 * i / 24 - mid) ** 2)) for i in range(25)]      # its underside
    line = [(max(37.1, min(54.9, x)), z) for x, z in HUMP]
    with S.part("hump band") as p:
        p.extrude(curve + [(x, z - 0.55) for x, z in line[::-1]], "xz", -1.2, 3.3, "navy", side="navy")
        p.extrude([(x, z - 0.86) for x, z in line] + [(x, z - 0.55) for x, z in line[::-1]], "xz", -1.32, 3.35, "navy_edge", side="navy_edge")
        for x in (39.4, 42.0, 44.7, 47.4, 50.0, 52.6):
            z = Part._height(line, x)
            p.wire([(x, -1.206, z - 0.86), (x, -1.206, 0.10 - 21.25 + math.sqrt(21.25 ** 2 - (x - mid) ** 2))], 0.45)
        for x, h in ((40.4, 0.5), (44.2, 0.6), (50.1, 0.9)):
            p.drip(x, Part._height(line, x) - 0.86, -1.2, h, "navy_drip")
    foot = LOW - 0.1
    ring = lambda q, a0, a1, n: [(mid + q * math.cos(math.radians(a0 + (a1 - a0) * i / n)), foot + q * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    with S.part("hump arch") as p:
        side = [(x, z - 0.3) for x, z in curve]
        half = len(side) // 2
        for s in (0, 1):                                                   # the wall on both sides of the opening
            q = ring(r, 180, 90, 18) if s == 0 else ring(r, 0, 90, 18)
            top = side[:half + 1] if s == 0 else side[half:][::-1]
            e = 37.35 if s == 0 else 54.65
            loop = [(e, foot - 1), (q[0][0], foot - 1)] + q + top[::-1]
            loop = [(max(37.35, min(54.65, x)), z) for x, z in loop]
            p.extrude(loop if s == 0 else loop[::-1], "xz", 1.35, 3.1, "stone", side="stone")
        for n in range(19):                                                # the stones of the arch
            a, b = 180 * n / 19, 180 * (n + 1) / 19
            u, v = r - 0.02, r + (0.95 if n % 2 == 0 else 0.72)
            q = [(mid + k * math.cos(math.radians(t)), foot + k * math.sin(math.radians(t))) for k, t in ((u, a), (v, a), (v, (a + b) / 2), (v, b), (u, b), (u, (a + b) / 2))]
            p.extrude(q[::-1], "xz", 1.2, 1.5, "stone", side="stone")
        for x in (38.5, 53.5):
            p.box(x - 1.35, x + 1.35 - (0.35 if x < mid else 0), 1.1, 3.2, foot - 1, LOW + 0.9, "stone"); p.box(x - 1.43, x + 1.43 - (0.35 if x < mid else 0), 1.0, 3.2, LOW + 0.9, LOW + 1.12, "coping", front="stone")
        for x0, x1, zz in ((37.35, 38.9, -4.4), (37.35, 39.6, -2.7), (53.1, 54.65, -4.4), (52.4, 54.65, -2.7)):
            p.wire([(x0, 1.344, zz), (x1, 1.344, zz)], 0.45)
    with S.part("hump parapets") as p:                                     # broken open in the middle, where the maple grows
        for x0, x1 in ((38.0, 43.0), (49.0, 54.0)):
            a, b = x0 + 0.34, x1 - 0.34                                    # from post to post
            q = [(a, Part._height(HUMP, a))] + [(x, z) for x, z in HUMP if a < x < b] + [(b, Part._height(HUMP, b))]
            p.extrude(q + [(x, z + 0.95) for x, z in q[::-1]], "xz", 2.7, 3.15, "stone", side="stone")
            p.extrude([(x, z + 0.95) for x, z in q] + [(x, z + 1.15) for x, z in q[::-1]], "xz", 2.6, 3.25, "coping", side="stone", front="stone")
            for x in (x0, x1):
                z = Part._height(HUMP, x)
                p.box(x - 0.34, x + 0.34, 2.5, 3.35, z - 0.1, z + 1.45, "stone"); p.box(x - 0.42, x + 0.42, 2.42, 3.43, z + 1.45, z + 1.62, "coping", front="stone")


def bridge():
    for i, (x0, x1, z) in enumerate(DECKS):
        deck(f"deck {i + 1}", x0, x1, z)
    with S.part("piers") as p:
        for x in (2.0, 11.0, 19.6):
            pier(p, x, 0)
        for a, b in ((-7, 0.75), (3.25, 9.75), (12.25, 18.35)):
            arch(p, a, b, 0)
    with S.part("drips") as p:
        for x, h in ((3.4, 0.8), (7.7, 0.5), (12.9, 1.0), (13.05, 0.5), (17.0, 0.7)):
            p.drip(x, -0.85, -1.2, h, "navy_drip")
    hump()
    # what is left between them: two stumps, and blocks that have come down
    with S.part("stumps", floor=1) as p:
        for x0, x1, z in ((26, 32, -1), (59, 63, 2)):
            p.slab([(x0, -1.3), (x1, -1.3), (x1, 3.0), (x0, 3.0)], z, 0.5, top="stone", side="stone", lip="lip")
            p.chips(x0 + 0.3, x1 - 0.3, z - RIM, -1.3, "stone", 1.0, 0.3)
        for x0, x1, z in ((21, 24, -4), (33, 36, -4), (55, 58, -4)):
            p.slab([(x0, -1.2), (x1 - 0.15, -1.2), (x1, 1.9), (x0 + 0.1, 2.2)], z, 0.6, top="stone", side="stone", lip="lip")
            p.chips(x0 + 0.2, x1 - 0.2, z - RIM, -1.2, "stone", 1.0, 0.3)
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
            p.box(x - 0.13, x + 0.13, 1.24, 1.5, -1, 6.4, "wood"); p.box(x - 0.2, x + 0.2, 1.17, 1.57, 6.4, 6.52, "wood_top")
        p.box(27.0, 31.0, 1.3, 1.44, 5.8, 5.98, "wood")
        flag(p, 28.4, 5.7, 1.2, 2.2, 1.32, "cloth_b", None)
    with S.part("parapets") as p:                                          # low walls at the back of the decks
        for x0, x1, z in ((14.4, 20.6, 0), (64.4, 70.0, 4)):
            p.box(x0, x1, 2.7, 3.15, z, z + 0.95, "stone"); p.box(x0 - 0.08, x1 + 0.08, 2.6, 3.25, z + 0.95, z + 1.15, "coping", front="stone")
            for x in (x0 + 0.1, x1 - 0.5):
                p.box(x - 0.12, x + 0.52, 2.5, 3.3, z, z + 1.45, "stone"); p.box(x - 0.2, x + 0.6, 2.42, 3.38, z + 1.45, z + 1.62, "coping", front="stone")


def water():
    with S.part("water", floor=1) as p:
        p.box(-9, 90, -1.5, 14, LOW - 0.12, LOW, "fall", top="water")
        foam = [(x, 1.1, 1.62) for x in (2.0, 11.0, 19.6, 38.4, 53.6)] + [(22.5, -1.0, 1.5), (34.5, -1.0, 1.5), (56.5, -1.0, 1.5), (29.05, -1.05, 2.15), (61.0, -1.05, 2.05)]
        for x, y, w in foam:                                               # pale water around everything that stands in it
            for a, b, h in ((-w - 0.22, w + 0.16, 0.10), (-w * 0.7, w * 0.35, 0.22)):
                q = [(x + a + (b - a) * i / 10, y - h * (0.55 + 0.45 * math.sin(i * 2.1 + x))) for i in range(11)]
                p.poly([(u, v, LOW + 0.012) for u, v in q] + [(x + b, y + 0.05, LOW + 0.012), (x + a, y + 0.05, LOW + 0.012)], "fall")
    with S.part("weir") as p:
        p.box(-9, 90, -1.42, 0, LOW - 1.1, LOW - 0.12, "fall"); p.box(-9, 90, -1.62, -1.3, LOW - 1.6, LOW - 0.9, "stone", top="stone")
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
            p.box(x - 0.62, x + 0.62, 2.1, 3.3, 0, 0.5, "stone"); p.box(x - 0.52, x + 0.52, 2.2, 3.2, 0.5, 0.95, "stone"); p.box(x - 0.6, x + 0.6, 2.12, 3.28, 0.95, 1.1, "coping", front="stone")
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
    up = 1.5                                                               # it looks over the high part of the bridge
    grow = lambda q: [(x, y, z + up) for x, y, z in q]
    with S.part("maple trunk") as p:
        p.tube(bend([(43.2, 4.6, -7)] + grow([(43.6, 4.4, -2.0), (42.4, 4.0, 1.6), (43.4, 3.9, 4.4), (42.6, 3.8, 6.4)]), 1.4), 0.36, "trunk", 12, r2=0.15)
        for q in ([(43.3, 3.9, 3.6), (41.4, 3.7, 5.2), (39.4, 3.6, 6.3), (37.6, 3.6, 6.5)], [(43.3, 3.9, 4.6), (45.4, 3.7, 6.0), (47.6, 3.6, 6.7), (49.4, 3.6, 6.4)], [(42.7, 3.8, 6.0), (43.6, 3.8, 7.6), (44.4, 3.7, 8.8)], [(42.7, 3.8, 6.0), (41.2, 3.8, 7.4), (40.4, 3.7, 8.5)], [(40.9, 3.7, 5.5), (39.9, 3.6, 5.2), (38.6, 3.6, 5.3)]):
            p.tube(grow(q), 0.13, "trunk", 8, r2=0.035)
    with S.part("maple leaves", line=0.6) as p:
        spots = ((39.3, 3.9, 6.9, 4.0, 1.5), (47.7, 3.9, 7.1, 4.2, 1.5), (43.3, 4.1, 8.9, 5.2, 2.2), (40.6, 3.7, 8.3, 3.4, 1.5), (46.0, 3.7, 8.3, 3.6, 1.6), (37.7, 3.3, 6.2, 2.0, 0.9), (49.7, 3.3, 6.2, 2.0, 0.9), (44.2, 3.6, 10.4, 3.2, 1.3), (43.0, 4.3, 7.5, 3.6, 1.3), (42.0, 4.0, 9.7, 2.6, 1.1))
        maple(p, [(x, y, z + up, w, h) for x, y, z, w, h in spots], S.rng)
        for _ in range(30):                                                # some have come down
            u, v, t, r = S.rng.uniform(37.4, 50.5), S.rng.uniform(-0.7, 2.4), S.rng.uniform(0, 6), S.rng.uniform(0.10, 0.16)
            if step(u - r) == step(u + r):
                p.poly([(u + r * m * math.cos(t + g), v + 0.6 * r * m * math.sin(t + g), step(u) + 0.008) for g, m in ((0, 1.0), (0.8, 0.45), (1.6, 0.9), (2.8, 0.5), (3.9, 0.9), (4.9, 0.45))], S.rng.choice(("leaf", "leaf_b")))


def end():
    """Up to the next door: broad steps and a wall."""
    with S.part("landing", floor=1) as p:
        p.slab([(63, -1.5), (90, -1.5), (90, 5.4), (63, 5.4)], 4, 0.6, top="stone", side="stone", lip="lip")
        p.chips(63.6, 89, 4 - RIM, -1.5, "stone", 0.6, 0.3)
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
        p.extrude([(66.5, -2.75), (67.5, -2.75), (67.42, LOW), (66.58, LOW)], "xz", -1.5, -1.44, "fall"); 
    with S.part("post with a red cloth") as p:
        x, y = 70.8, 2.6
        p.box(x - 0.55, x + 0.55, y - 0.55, y + 0.55, 4, 4.7, "stone"); p.box(x - 0.65, x + 0.65, y - 0.65, y + 0.65, 4.7, 4.9, "coping", front="stone")
        p.box(x - 0.36, x + 0.36, y - 0.36, y + 0.36, 4.9, 6.5, "stone"); p.box(x - 0.48, x + 0.48, y - 0.48, y + 0.48, 6.5, 6.72, "coping", front="stone"); p.box(x - 0.3, x + 0.3, y - 0.3, y + 0.3, 6.72, 7.1, "stone")
        p.box(x - 0.40, x + 0.40, y - 0.40, y + 0.40, 5.9, 6.2, "banner")
        for a, b in ((0.0, 0.0), (0.34, 0.12)):
            p.extrude([(x - 0.3, 6.18 - a * 0.4), (x - 1.0, 5.98 - a), (x - 1.9, 5.5 - a), (x - 2.7, 5.55 - a + b), (x - 2.45, 5.3 - a), (x - 1.8, 5.18 - a), (x - 0.95, 5.66 - a), (x - 0.3, 5.95 - a * 0.4)], "xz", y - 0.46 - b, y - 0.42 - b, "banner")
    with S.part("high wall") as p:
        p.box(72.2, 92, 4.4, 9, 4, 12.6, "stone"); p.box(72.0, 92, 4.2, 9.2, 12.6, 13.0, "coping", front="stone"); p.box(72.0, 92, 4.2, 9.2, 4, 4.5, "stone")
        for z in (6.4, 8.4, 10.4):
            p.wire([(72.2, 4.394, z), (92, 4.394, z)], 0.45)
        q = rounded(73.3, 75.5, 5.0, 11.2, 1.0, 8, "cd")
        p.mark(q, 4.4, "navy"); p.wire([(a, 4.38, b) for a, b in q + q[:1]], 0.9)
        p.drip(76.4, 12.6, 4.4, 2.0, "stone_drip"); p.drip(72.8, 12.6, 4.4, 1.2, "stone_drip")


def ring():
    """The great ring over the valley: an old gatehouse is built around it, and a river falls through."""
    cx, cz, y, R, r = 30.0, 7.4, 30.0, 9.0, 7.0
    f = dict(fog=0.10, line=0.85)
    ringed = lambda k, a0, a1: [(cx + k * math.cos(math.radians(a)), y - 0.02, cz + k * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 5)]
    with S.part("gatehouse", **f) as p:
        wall = [(cx - 16.4, LOW - 40), (cx - 14.8, cz + 5.6), (cx - 10.4, cz + 5.6), (cx - 10.4, cz + 9.0), (cx + 10.4, cz + 9.0), (cx + 10.4, cz + 5.6), (cx + 14.8, cz + 5.6), (cx + 16.4, LOW - 40)]
        p.extrude([wall, circle(cx, cz, R - 0.6, 64)], "xz", y + 1.3, y + 6, "stone")
        for s in (-1, 1):                                                 # towers: a flat pillar at each edge, a pipe between them
            for a, b in ((10.4, 11.5), (13.7, 14.8)):
                p.box(min(cx + s * a, cx + s * b), max(cx + s * a, cx + s * b), y + 0.7, y + 2, cz - 5.0, cz + 5.6, "stone")
            p.box(min(cx + s * 10.4, cx + s * 14.8), max(cx + s * 10.4, cx + s * 14.8), y + 0.6, y + 2, cz + 4.6, cz + 5.6, "stone")
            u = cx + s * 12.6
            p.box(u - 0.55, u + 0.55, y + 0.5, y + 1.3, cz + 3.4, cz + 4.1, "stone")
            p.tube(bend([(u, y + 0.9, cz + 3.4), (u, y + 0.9, cz - 4.2), (u + s * 2.6, y + 0.9, cz - 6.4), (u + s * 2.6, y + 0.9, LOW - 30)], 1.6), 0.28, "stone", 10)
        for x, z, h in ((cx - 9.0, cz + 9.0, 1.6), (cx + 8.3, cz + 9.0, 1.1), (cx - 14.2, cz + 5.6, 2.0), (cx + 11.0, cz + 4.6, 1.4)):
            p.drip(x, z, y + 1.3, h, "stone_drip", 0.07)
        p.crack(cx - 8.6, cz + 7.6, y + 1.3, 1.4, 0.6); p.crack(cx + 9.4, cz + 3.0, y + 1.3, 1.2, 0.6)
    with S.part("ring", **f) as p:
        p.extrude([circle(cx, cz, R, 72), circle(cx, cz, r, 72)], "xz", y, y + 3.8, "stone", side="dam")
        for a0, a1 in ((8, 82), (98, 172), (190, 252), (288, 350)):
            p.wire(ringed(R - 0.45, a0 // 5 * 5, a1 // 5 * 5), 0.7)
        for a in (180, 0):
            c = math.cos(math.radians(a))
            for d in (-0.9, 0.9):
                p.wire([(cx + c * r, y - 0.02, cz + d), (cx + c * R, y - 0.02, cz + d)], 0.7)
        for s in (-1, 1):                                                 # two dark beams hold its crown
            p.box(cx + s * 1.0 - 0.42, cx + s * 1.0 + 0.42, y - 0.5, y + 4, cz + r - 0.9, cz + R + 2.6, "navy")
        p.box(cx - 0.7, cx + 0.7, y - 0.2, y + 3.5, cz + r + 0.7, cz + r + 1.15, "navy_edge")
    with S.part("gatehouse roofs", **f) as p:
        z = cz + 9.0
        for s in (-1, 1):
            a, b = cx + s * 5.0, cx + s * 10.0
            shutters(p, min(a, b), max(a, b), z + 0.1, z + 2.3, y + 1.0)
            for u in (4.6, 10.4):
                p.box(cx + s * u - 0.45, cx + s * u + 0.45, y + 0.6, y + 5, z - 0.3, z + 2.9, "navy")
        p.box(cx - 11.4, cx + 11.4, y + 0.5, y + 5, z + 2.3, z + 3.0, "navy")
        for i in range(12):
            u = cx - 11.0 + 2.0 * i
            p.box(u - 0.22, u + 0.22, y - 0.3, y + 0.6, z + 2.45, z + 2.95, "navy_edge")
        old_roof(p, cx, z + 3.0, 13.6, 2.7, y - 1.3, y + 7)
        for s in (-1, 1):
            u, w = cx + s * 12.6, cz + 5.6
            shutters(p, u - 1.8, u + 1.8, w + 0.1, w + 1.3, y + 1.0)
            p.box(u - 2.4, u - 1.8, y + 0.7, y + 5, w, w + 1.6, "navy"); p.box(u + 1.8, u + 2.4, y + 0.7, y + 5, w, w + 1.6, "navy")
            old_roof(p, u, w + 1.5, 3.3, 1.25, y - 0.4, y + 6, 0.5)
    with S.part("dam", **f) as p:
        top = cz - r + 0.3
        p.box(cx - 10.2, cx - 1.7, y + 0.8, y + 6, LOW - 40, top, "dam"); p.box(cx + 1.7, cx + 10.2, y + 0.8, y + 6, LOW - 40, top, "dam")
        p.box(cx - 1.7, cx + 1.7, y + 2.6, y + 6, LOW - 40, top, "dam")
        for s in (-1, 1):
            a, b = cx + s * 1.7, cx + s * 10.6
            p.box(min(a, b), max(a, b), y + 0.4, y + 1.2, top - 0.2, top + 0.35, "stone")
            p.box(min(a, a + s * 1.9), max(a, a + s * 1.9), y - 0.7, y + 1.4, top - 1.2, top + 0.6, "stone")
            p.tube(bend([(cx + s * 2.2, y + 0.4, top - 1.9), (cx + s * 5.4, y + 0.4, top - 1.9), (cx + s * 7.0, y + 0.4, top - 4.6), (cx + s * 9.6, y + 0.4, top - 4.6), (cx + s * 9.6, y + 0.4, LOW - 30)], 1.2), 0.40, "stone", 12)
            for u in (4.4, 7.4):
                p.wire([(cx + s * u, y + 0.78, top - 6.0), (cx + s * u, y + 0.78, LOW - 30)], 0.5)
    with S.part("waterfall", fog=0.04, line=0.6, sun=0) as p:
        top = cz - r + 0.26
        p.extrude([(cx - 1.72, top), (cx + 1.72, top), (cx + 1.55, top - 1.6), (cx + 1.35, LOW - 40), (cx - 1.35, LOW - 40), (cx - 1.55, top - 1.6)], "xz", y - 0.3, y + 3.7, "fall", side="fall")


def valley():
    r = random.Random(9)
    how = dict(cast=0, sun=0)
    with S.part("mountains", line=0.4, **how) as p:
        for deep, low, high, step, mat in ((230, 6, 34, 34, "hill_c"), (160, -4, 17, 24, "hill_b")):
            q = range_(r, -230, 310, step, low, high)
            p.mark([(-230, -200), (310, -200)] + q[::-1], deep, mat)
    with S.part("towers beyond the mountains", fog=0.72, line=0.3, **how) as p:     # the city is out there
        for x, w, h in ((-112, 17, 52), (-94, 10, 38), (128, 19, 58), (150, 12, 41), (232, 16, 50)):
            p.mark(rounded(x, x + w, -60, h, 2.5, 5, "cd"), 260, "tower_a" if w > 12 else "tower_b")
            p.mark(rect(x + w * 0.46, x + w * 0.54, h, h + 9), 260, "tower_a")
    with S.part("old aqueduct", fog=0.42, line=0.6, cast=0) as p:
        arcade(p, -72, 220, -60, 9.0, 92, 98, "stone", 21, 4.0, 5.0)
        p.box(-74, 222, 91, 99, 9.0, 11.0, "stone")
    with S.part("woods", line=0.5, **how) as p:
        slope(p, r, [(-80, 6), (-40, 9), (-14, 1), (6, -5), (24, -9), (40, -5), (58, 1), (72, -4), (90, -9), (112, -7), (134, -2), (160, 6)], 62, "hill_a", 2.2)
    with S.part("cliffs", line=0.7, **how) as p:
        cliff(p, r, [(39, -30), (41, -15), (44, -10), (45.4, -3), (48.5, -0.5), (51, 6.0), (54, 7.4), (57.5, 12.6), (62, 13.6), (65, 9.2), (67.4, 7.6), (69, 1.4), (72.5, -0.4), (75, -8), (80, -11), (84, -22), (90, -30)], 40)
        cliff(p, r, [(-60, 12), (-44, 9), (-30, 12.5), (-20, 9.5), (-13, 10.4), (-7, 6.2), (-2, 5.4), (1.4, 0.6), (5.2, -0.8), (8, -6), (12, -8), (15, -16), (18, -34)], 41, tilt=0.30)
    with S.part("pines", line=0.5, **how) as p:
        for x, z, s, l in ((46.6, -2.2, 4.4, -0.22), (51.6, 6.2, 5.0, -0.18), (57.0, 11.6, 4.6, -0.14), (63.6, 11.8, 5.2, 0.10), (70.6, 0.6, 4.4, 0.16), (77.6, -9.6, 4.6, 0.2), (-12.4, 9.8, 5.0, 0.16), (-5.4, 5.6, 4.6, 0.20), (3.0, 0.0, 4.4, 0.24), (9.8, -7.0, 4.2, 0.2)):
            pine(p, r, x, z, 38.6, s, "hill_tree", l)
    with S.part("near woods", line=0.6, **how) as p:
        slope(p, r, [(-40, 7), (-22, 4.6), (-10, 2.4), (-1, -1.6), (6, -4.6), (12, -8.4), (20, -13), (30, -17), (40, -14), (47, -9.4), (54, -6.4), (62, -7.4), (70, -9.0), (80, -7.6), (92, -3.4), (118, 3)], 25, "hill_tree", 1.15)
    mist(S, r, -80, 170, ((56, -13.5, 6.0, "mist_c"),))


bridge(); water(); pavilion(); tree(); end(); ring(); valley()

if __name__ == "__main__":
    S.save()
