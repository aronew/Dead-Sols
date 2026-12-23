"""The roofs: a wooden town above the clouds. The fast way leaps from deck to deck; whoever falls lands in the arcade below.
REBUILD=1 art/place.sh roofs

Its grid is game/rooms/roofs_01.json. x and height are the cells of the room, height 0 is the floor of the door on the left.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import ac, arcade, boards, crate, door, eave, far_house, fence, flag, lantern, laundry, mist, plant, poster, sag, tank, window
from place_kit import RIM, Part, Place, bend, circle, rect, rounded

S = Place("roofs", seed=33, palette="station")
S.wide(84)
S.mirror(-4, 88, -7, 9, deep=4.6)
S.doors(0, 84, 2)
S.dry(2.8, 14.6, 6.2, -2.4, 5.6, edge=((14.68, -2.3, 6.8), (14.68, 5.4, 6.8)))
LOW = -6                                                                 # the floor of the arcade
DECKS = ((18, 27, 2), (54, 64, 1))                                         # from x, to x, height
ROOF = S.floor(33, 48)                                                     # the great roof between them: up one side and down the other


def deck(name, x0, x1, z, back=6.4, front=-1.35, left=True, right=True):
    """A broad wooden deck on heavy beams, one cell thick."""
    with S.part(name, floor=1) as p:
        p.box(x0, x1, front, back, z - 0.16, z, "wood_lip", top="wood", bottom="wood_dark")
        m = round((x1 - x0) / 0.9)
        for i in range(1, m):
            x = x0 + (x1 - x0) * i / m + S.rng.uniform(-0.07, 0.07)
            p.wire([(x, front, z + 0.004), (x, back, z + 0.004)], 0.35)
            p.wire([(x, front - 0.005, z), (x, front - 0.005, z - 0.16)], 0.45)
        for i in range(round((x1 - x0) / 1.6)):                            # joints across the boards
            x, y = S.rng.uniform(x0 + 0.5, x1 - 0.8), S.rng.uniform(front + 0.4, 3.0)
            p.wire([(x, y, z + 0.004), (x + 0.8, y, z + 0.004)], 0.35)
    with S.part(name + " beams") as p:
        for y in (front + 0.12, 1.6, back - 0.5):
            p.box(x0 + 0.05, x1 - 0.05, y, y + 0.34, z - 0.72, z - 0.16, "wood", bottom="wood_dark")
        n = max(2, round((x1 - x0) / 2.4))
        for i in range(n + 1):
            x = x0 + 0.3 + (x1 - x0 - 0.6) * i / n
            p.box(x - 0.17, x + 0.17, front - 0.14, back - 0.2, z - 0.60, z - 0.26, "wood", bottom="wood_dark")
        for x, h in ((x0 + 1.3, 0.3), (x0 + 1.42, 0.16), (x1 - 2.1, 0.4)):
            p.drip(x, z - 0.17, front + 0.12, h, "wood_drip")


def pillars(name, xs, z, y=1.75):
    """What a deck stands on, with a bracket to either side."""
    with S.part(name) as p:
        for x in xs:
            p.box(x - 0.24, x + 0.24, y, y + 0.48, LOW, z - 0.72, "wood"); p.box(x - 0.42, x + 0.42, y - 0.16, y + 0.64, LOW, LOW + 0.42, "stone")
            p.wire([(x, y - 0.006, LOW + 0.42), (x, y - 0.006, z - 0.72)], 0.35)
            for s in (-1, 1):
                p.extrude([(x + s * 0.24, z - 2.1), (x + s * 0.24, z - 1.7), (x + s * 1.25, z - 0.72), (x + s * 1.65, z - 0.72)], "xz", y + 0.1, y + 0.38, "wood")


def arcade_below():
    with S.part("low floor", floor=1) as p:
        p.slab([(12.6, -1.5), (69.4, -1.5), (69.4, 5.4), (12.6, 5.4)], LOW, 0.74)
        p.chips(13.4, 69, LOW - RIM, -1.5, "edge")
        for y in (0.95, 2.6):
            p.wire([(13, y, LOW + 0.004), (69, y, LOW + 0.004)], 0.45)
        for x in range(14, 69, 3):
            p.wire([(x + 0.4, -1.42, LOW + 0.004), (x + 0.4, 5.2, LOW + 0.004)], 0.35)
    with S.part("below") as p:
        p.box(12.6, 69.4, -1.1, 5, LOW - 14, LOW - 0.74, "stone")
        for x in range(13, 69, 7):
            p.box(x, x + 1.2, -1.35, -1.1, LOW - 14, LOW - 0.74, "stone")
        for _ in range(18):
            p.drip(S.rng.uniform(14, 68), LOW - 0.74, -1.1, S.rng.uniform(0.4, 1.8), "stone_drip")
    with S.part("arches") as p:
        for x0, x1, n in ((13, 41, 6), (41, 69, 6)):
            arcade(p, x0, x1, LOW, -0.4, 4.4, 5.2, "plaster", n, 0.95, 1.0, side="stone", rim=0.3)
        p.box(13, 69, 4.28, 5.32, -0.4, -0.12, "stone")
        for x, z, h in ((13.5, -0.4, 1.8), (22.9, -0.4, 1.2), (32.2, -0.4, 2.3), (32.35, -0.4, 1.1), (45.9, -0.4, 1.7), (55.2, -0.4, 1.3), (64.7, -0.4, 2.0)):
            p.drip(x, z, 4.4, h, "plaster_drip")
        for x, z, w, h in ((18.1, -4.3, 0.55, 1.2), (36.7, -3.4, 0.5, 0.9), (50.6, -4.6, 0.55, 1.1), (60.0, -2.7, 0.5, 0.8)):
            p.mark(p.blot(x, z, w, h, 18), 4.4, "plaster_flake")
    with S.part("arcade rail") as p:
        for i in range(6):
            for x0 in (13, 41):
                a = x0 + 0.95 + i * ((28 - 0.95) / 6)
                fence(p, a, a + (28 - 0.95) / 6 - 0.95, 4.8, LOW, 1.0, 1.8)
    with S.part("arcade lanterns", sun=0) as p:
        for i, x in enumerate((20.4, 24.9, 37.3, 42.6, 56.4, 61.5)):
            if 30 < x < 50:                                                # on the beam under the gable
                lantern(p, x, 1.42, 0.12, 0.36, "lantern" if i % 3 else "lantern_b", 0.6); p.box(x - 0.05, x + 0.05, 1.38, 1.7, 0.12, 0.20, "wood_dark")
            else:
                lantern(p, x, 1.0, 1.28 if x < 30 else 0.28, 0.36, "lantern" if i % 3 else "lantern_b", 1.5)
    with S.part("things in the arcade") as p:
        for x, y, w, h in ((21.5, 3.3, 1.0, 0.8), (22.6, 3.4, 0.8, 0.62), (21.8, 3.35, 0.8, 0.6), (43.2, 3.2, 1.1, 0.8), (59.0, 3.4, 0.9, 0.7), (60.0, 3.3, 0.9, 0.85)):
            crate(p, x, y, LOW + (0.8 if (x, h) == (21.8, 0.6) else 0), w, h, 0.8, "wood" if x != 43.2 else "cloth_b")
        for x, y in ((38.6, 3.6), (39.3, 3.4), (58.0, 3.7), (25.0, 3.6)):
            p.lathe(x, y, [(0.30, LOW), (0.38, LOW + 0.42), (0.30, LOW + 0.95)], "wood", 16, sides=["wood", "wood"])
            p.lathe(x, y, [(0.37, LOW + 0.24), (0.38, LOW + 0.32)], "frame", 16, caps=False)
        for x, h in ((17.6, 1.0), (46.4, 1.2), (47.2, 0.8), (66.2, 1.1)):
            plant(p, x, 3.6, LOW, S.rng, h, "pot" if h > 0.9 else "unit", "bush")


def start():
    """Where you come out: under a great red roof, beside a shop with its counter open."""
    deck("first deck", -9, 13, 0)
    with S.part("first house") as p:
        p.box(-9, 12.6, -0.95, 5.4, LOW - 14, -0.72, "plaster")
        for z in (-5.2, -9.4):
            p.box(-9, 12.75, -1.1, 5.5, z, z + 0.3, "stone")
        for x, h in ((3.4, 1.4), (6.9, 2.2), (7.05, 1.0), (10.8, 1.6)):
            p.drip(x, -0.9, -0.95, h, "plaster_drip")
        p.mark(p.blot(8.9, -3.2, 1.2, 0.9, 20), -0.95, "plaster_flake"); p.crack(4.9, -2.2, -0.95, 0.9)
        for x in (3.6, 9.8):
            window(p, x, -4.2, 1.5, 1.9, -0.95, "pane_lit" if x < 5 else "pane", "wood", sill="stone")
    with S.part("shop wall") as p:
        w = [(3.2, 0), (4.4, 0)]
        arc = lambda c, r, z: [(c - r * math.cos(math.pi * i / 14), z + r * math.sin(math.pi * i / 14)) for i in range(15)]
        loop = [(-9, 0), (3.0, 0)] + arc(5.0, 2.0, 2.4) + [(7.0, 0), (8.3, 0)] + arc(9.9, 1.6, 2.6) + [(11.5, 0), (12.7, 0), (12.7, 7.4), (-9, 9.8)]
        p.extrude(loop, "xz", 3.0, 3.9, "plaster", side="stone")
        for c, r, z in ((5.0, 2.0, 2.4), (9.9, 1.6, 2.6)):
            q = arc(c, r + 0.34, z)
            p.wire([(a, 2.994, b) for a, b in q], 0.55)
        p.mark(p.blot(7.6, 1.6, 0.5, 1.0, 18), 3.0, "plaster_flake"); p.mark(p.blot(12.2, 4.4, 0.5, 0.8, 18), 3.0, "plaster_flake"); p.mark(p.blot(7.9, 5.6, 0.7, 0.5, 18), 3.0, "plaster_flake")
        for x, h in ((7.5, 1.0), (12.0, 0.9), (2.6, 1.3)):
            p.drip(x, 6.6, 3.0, h, "plaster_drip")
        for u in (7.25, 12.0):                                             # wooden posts before the wall
            p.box(u, u + 0.4, 2.62, 3.0, 0, 6.6, "wood"); p.box(u - 0.12, u + 0.52, 2.5, 3.0, 0, 0.36, "stone")
            for s in (-1, 1):
                p.extrude([(u + 0.2 + s * 0.2, 4.6), (u + 0.2 + s * 0.2, 5.1), (u + 0.2 + s * 1.3, 6.5), (u + 0.2 + s * 1.7, 6.5)], "xz", 2.68, 2.94, "wood")
    with S.part("shop", sun=0, line=0.85) as p:
        p.box(2.0, 7.8, 6.6, 6.8, 0, 5.4, "warm"); p.box(2.0, 7.8, 3.9, 6.7, -0.02, 0.012, "warm_floor"); p.box(2, 7.8, 3.9, 6.6, 4.9, 5.3, "warm_deep")
        p.box(7.6, 7.8, 3.9, 6.7, 0, 5.3, "warm_dark"); p.box(2.0, 2.2, 3.9, 6.7, 0, 5.3, "warm_dark")
        for z in (1.5, 2.3, 3.1):
            p.box(2.6, 7.4, 6.2, 6.6, z, z + 0.08, "warm_dark")
            x = 2.8
            while x < 7.1:
                w, h = S.rng.uniform(0.18, 0.4), S.rng.uniform(0.25, 0.5)
                p.box(x, x + w, 6.25, 6.45, z + 0.08, z + 0.08 + h, S.rng.choice(("vend_a", "vend_b", "stripe", "warm_glare", "warm_dark")), skip="kb")
                x += w + S.rng.uniform(0.08, 0.4)
    with S.part("counter") as p:
        p.box(3.3, 6.7, 2.5, 3.5, 0, 1.0, "wood"); p.box(3.15, 6.85, 2.35, 3.6, 1.0, 1.12, "wood_top")
        for x in (4.4, 5.6):
            p.wire([(x, 2.494, 0), (x, 2.494, 1.0)], 0.5)
        crate(p, 5.6, 2.7, 1.12, 0.6, 0.4, 0.5, "cloth_c"); p.lathe(4.1, 2.9, [(0.13, 1.12), (0.2, 1.3), (0.1, 1.5), (0.12, 1.56)], "pot", 14)
    with S.part("shop lantern", sun=0) as p:
        lantern(p, 9.9, 2.9, 4.9, 0.36, "lantern_b", 0.9)
    eave(S, "great roof", 2.8, 9.9, 14.6, 6.7, -2.4, 5.6, 0.95, beams=4)
    with S.part("great banner") as p:
        flag(p, 12.9, 6.1, 1.5, 4.3, 0.9)


def great_roof():
    """A roof of red tiles, seen from its gable end: she runs up one slope, over the ridge and down the other."""
    deep = 0.42
    under = lambda x: Part._height(ROOF, x) - deep
    with S.part("great roof", floor=1) as p:
        p.ground(ROOF, -1.35, 6.4, deep=deep, top="tile_edge", ramp="tile", side="tile_edge", lip="wood_lip", smooth=True, ends="ab")
        for a, b in ((34, 40), (41, 47)):
            at = lambda x: Part._height(ROOF, x) + 0.006
            for i in range(1, 9):                                          # rows of round tiles, down the slope
                y = -1.35 + 0.9 * i
                p.wire([(a, y, at(a)), (b, y, at(b))], 0.35)
            for i in range(11):                                            # and where one lies over the next
                x = a + 6 * i / 10
                p.wire([(x, -1.22, at(x)), (x, 6.4, at(x))], 0.4); p.wire([(x, -1.356, at(x) - RIM), (x, -1.356, at(x) - deep)], 0.45)
            for _ in range(7):                                             # a few newer ones
                i, j = S.rng.randint(0, 9), S.rng.randint(0, 4)
                x0, x1, y0 = a + 0.6 * i, a + 0.6 * (i + 1), -1.35 + 0.9 * (j + 1)
                p.poly([(x0, y0, at(x0) - 0.003), (x1, y0, at(x1) - 0.003), (x1, y0 + 0.9, at(x1) - 0.003), (x0, y0 + 0.9, at(x0) - 0.003)], "tile_flake")
        for y in (0.2, 1.7, 3.2, 4.7):
            p.wire([(40, y, 4.006), (41, y, 4.006)], 0.35)
    n = len(ROOF) - 1
    with S.part("great roof boards") as p:                                 # without a top, like everything that lies under a floor
        for low, y0, y1, m in ((0.16, -1.1, 6.2, "wood_dark"), (0.48, -1.27, -1.1, "wood")):
            p.extrude([(x, z - deep + 0.02) for x, z in ROOF] + [(x, z - deep - low) for x, z in ROOF[::-1]], "xz", y0, y1, m, side="wood_dark", sides=[""] * n + ["wood"] * (n + 2))
        for x in (34.6, 36.4, 38.2, 40.5, 42.8, 44.6, 46.4):               # purlins
            p.box(x - 0.14, x + 0.14, -1.42, 6.1, under(x) - 0.42, under(x) - 0.12, "wood", bottom="wood_dark", skip="t")
        p.extrude([(40.2, 3.52), (40.8, 3.52), (40.8, 2.94), (40.5, 2.66), (40.2, 2.94)], "xz", -1.46, -1.24, "wood", sides=["", "wood", "wood", "wood", "wood"])      # the pendant under the ridge
        p.mark(circle(40.5, 3.14, 0.15, 18), -1.46, "wood_lip")
    with S.part("great gable") as p:
        q = [(35.4, 0.4), (45.6, 0.4)] + [(x, under(x) - 0.12) for x in (45.6, 41, 40, 35.4)]
        p.extrude([q, circle(40.5, 1.72, 0.66, 28)], "xz", 2.05, 2.3, "plaster", side="stone")
        p.extrude([circle(40.5, 1.72, 0.76, 28), circle(40.5, 1.72, 0.62, 28)], "xz", 1.96, 2.3, "wood")
        p.mark(circle(40.5, 1.72, 0.66, 28), 2.2, "pane_lit")
        p.box(40.46, 40.54, 2.06, 2.12, 1.08, 2.36, "wood"); p.box(39.86, 41.14, 2.06, 2.12, 1.68, 1.76, "wood")
        for x in (37.5, 43.5):
            p.box(x - 0.12, x + 0.12, 1.97, 2.05, 0.4, under(x) - 0.1, "wood")
        for a, b in ((37.62, 39.7), (43.38, 41.3)):
            p.extrude([(a, 0.45), (a, 0.75), (b, 2.5 if a < b else 2.5), (b, 2.2)], "xz", 1.98, 2.05, "wood")
        p.mark(p.blot(44.6, 0.85, 0.4, 0.35, 16), 2.05, "plaster_flake"); p.mark(p.blot(38.5, 0.75, 0.35, 0.25, 16), 2.05, "plaster_flake")
        p.box(34.5, 46.5, 1.68, 2.3, 0.08, 0.42, "wood", bottom="wood_dark")
    pillars("great roof pillars", (36.6, 40.5, 44.4), 0.80)
    with S.part("chimney on the great roof") as p:
        p.box(43.7, 44.5, 3.5, 4.3, 1.8, 4.1, "brick"); p.box(43.58, 44.62, 3.38, 4.42, 4.1, 4.32, "stone")
        p.lathe(44.1, 3.9, [(0.20, 4.32), (0.17, 4.75), (0.21, 4.78), (0.21, 4.86)], "pot", 14)


def middle():
    a, c = DECKS
    deck("second deck", *a); pillars("second pillars", (19.6, 25.4), a[2])
    great_roof()
    deck("fourth deck", *c); pillars("fourth pillars", (55.6, 62.4), c[2])
    # the second deck: an open tea house. Its roof is a step on the way up
    with S.part("tea house roof", floor=2) as p:
        p.extrude([(20, 6), (25, 6), (25.7, 5.5), (25.6, 5.36), (19.4, 5.36), (19.3, 5.5)], "xz", -0.9, 3.4, "tile", front="tile", side="tile", sides=["tile", "tile", "tile_edge", "wood_dark", "tile_edge", "tile"])
        for i in range(1, 9):
            x = 19.6 + 0.65 * i
            p.wire([(x, -0.906, 5.4), (x, -0.906, 5.98)], 0.5)
        p.wire([(19.4, -0.906, 5.66), (25.6, -0.906, 5.66)], 0.5)
        p.box(19.94, 25.06, -0.96, 3.42, 6 - RIM, 6.01, "wood_lip", top="tile_edge")
    with S.part("tea house") as p:
        for x in (20.4, 24.3):
            p.box(x, x + 0.3, 2.6, 2.9, 2, 5.36, "wood")
            for s in (-1, 1):
                p.extrude([(x + 0.15 + s * 0.15, 4.2), (x + 0.15 + s * 0.15, 4.5), (x + 0.15 + s * 0.8, 5.36), (x + 0.15 + s * 1.05, 5.36)], "xz", 2.66, 2.86, "wood")
        p.box(20.0, 25.0, 2.7, 2.86, 4.9, 5.1, "wood")
        p.box(21.3, 23.7, 2.0, 2.7, 2, 2.72, "wood"); p.box(21.15, 23.85, 1.9, 2.8, 2.72, 2.84, "wood_top")
        p.lathe(22.0, 2.3, [(0.12, 2.84), (0.2, 2.98), (0.16, 3.14), (0.05, 3.18)], "vend_b", 14); p.lathe(22.7, 2.3, [(0.05, 2.84), (0.09, 2.96)], "cloth", 10); p.lathe(23.1, 2.4, [(0.05, 2.84), (0.09, 2.96)], "cloth", 10)
        fence(p, 18.3, 26.7, 5.9, 2, 1.05, 2.1)
    with S.part("tea house lanterns", sun=0) as p:
        lantern(p, 21.0, 1.2, 5.36, 0.28, "lantern", 0.12); lantern(p, 24.1, 1.2, 5.36, 0.28, "lantern", 0.12)
    # on the ridge of the great roof: the wind pump
    with S.part("wind pump") as p:
        x, y, up = 40.5, 3.6, 0.8
        p.extrude([(x - 1.25, 3.2), (x + 1.25, 3.2), (x + 0.95, 5.5 + up), (x - 0.95, 5.5 + up)], "xz", y - 1.0, y + 1.0, "plaster"); p.box(x - 1.12, x + 1.12, y - 1.15, y + 1.15, 5.5 + up, 5.84 + up, "stone")
        p.mark(p.blot(x - 0.5, 4.2 + up, 0.7, 0.9, 18), y - 1.0, "plaster_flake")
        p.box(x - 0.24, x + 0.24, y - 0.24, y + 0.24, 5.84 + up, 6.3 + up, "tile_edge"); p.cyl((x, y, 6.3 + up), (x, y, 11.6 + up), 0.13, "deck", 12)
        p.cyl((x, y, 7.4 + up), (x, y, 7.75 + up), 0.22, "deck", 12); p.cyl((x, y, 9.3 + up), (x, y, 9.65 + up), 0.22, "deck", 12)
        p.tube(bend([(x + a, y - 0.1, b + up) for a, b in ((0.12, 9.5), (0.3, 8.9), (0.3, 7.2), (0.75, 6.6), (0.75, 5.8))], 0.3), 0.06, "deck", 8)
        p.tube([(x - 2.0, y, 11.7 + up), (x + 1.5, y, 11.7 + up)], 0.09, "deck", 10)
        p.extrude([(x + a, b + up) for a, b in ((1.1, 11.62), (2.0, 12.25), (3.3, 12.4), (3.2, 11.0), (2.0, 11.15), (1.1, 11.55))], "xz", y - 0.03, y + 0.03, "deck")
    with S.part("wind wheel", turn=(38.5, 3.35, 12.5, -34.0)) as p:          # turns in the wind
        x, y, z = 38.5, 3.35, 12.5
        for i in range(5):
            a = math.radians(90 + 72 * i)
            at = lambda r, w: (x + r * math.cos(a) - w * math.sin(a), z + r * math.sin(a) + w * math.cos(a))
            p.extrude([at(0.5, -0.10), at(2.7, -0.18), at(2.9, 0.42), at(2.4, 0.62), at(0.55, 0.22)], "xz", y - 0.03, y + 0.03, "deck")
            p.wire([(*at(0.2, 0)[:1], y - 0.04, at(0.2, 0)[1]), (at(2.6, 0.06)[0], y - 0.04, at(2.6, 0.06)[1])], 0.6)
        q = circle(x, z, 0.95, 26)
        p.extrude([q, circle(x, z, 0.85, 26)], "xz", y - 0.05, y + 0.05, "deck")
        p.cyl((x, y - 0.22, z), (x, y + 0.2, z), 0.2, "deck", 14)
    # the last deck: somebody lives here
    with S.part("small house") as p:
        p.box(55, 63, 3.6, 8.5, 1, 6.2, "plaster"); p.box(54.9, 63.1, 3.48, 8.6, 1, 1.4, "stone")
        door(p, 60.6, 1, 3.6, 1.2, 2.5, "wood"); window(p, 56.2, 2.5, 2.4, 1.7, 3.6, "pane_lit", "wood", bars=(3, 2), sill="wood_top")
        p.mark(p.blot(59.5, 4.9, 0.6, 0.7, 18), 3.6, "plaster_flake"); p.drip(62.6, 6.0, 3.6, 1.2, "plaster_drip"); p.drip(55.5, 6.0, 3.6, 0.8, "plaster_drip")
    with S.part("small roof") as p:
        p.extrude([(2.7, 5.95), (2.7, 6.2), (6.0, 8.6), (9.3, 6.2), (9.3, 5.95)], "yz", 54.4, 63.6, "tile", side="tile", sides=["tile_edge", "tile", "tile", "tile_edge", "wood_dark"])
        for i in range(1, 8):
            x = 54.4 + 1.15 * i
            p.wire([(x, 2.69, 6.21), (x, 6.0, 8.62)], 0.45)
        for k in (0.33, 0.66):
            p.wire([(54.4, 2.69 + 3.3 * k, 6.21 + 2.4 * k), (63.6, 2.69 + 3.3 * k, 6.21 + 2.4 * k)], 0.4)
        p.box(56.2, 57.1, 5.6, 6.5, 7.4, 9.7, "brick"); p.box(56.05, 57.25, 5.45, 6.65, 9.7, 9.9, "stone")
    with S.part("porch", floor=2) as p:                                   # a shade of red tiles, to land on
        p.extrude([(56, 5), (62, 5), (62.5, 4.55), (55.5, 4.55)], "xz", -0.85, 1.5, "tile", side="tile", sides=["tile", "tile_edge", "wood_dark", "tile_edge"])
        for i in range(1, 11):
            p.wire([(55.75 + 0.6 * i, -0.856, 4.6), (55.75 + 0.6 * i, -0.856, 4.98)], 0.5)
        p.box(55.94, 62.06, -0.91, 1.52, 5 - RIM, 5.01, "wood_lip", top="tile_edge")
    with S.part("porch posts") as p:
        for x in (56.3, 61.5):
            p.box(x, x + 0.2, 1.2, 1.4, 1, 4.55, "wood"); p.box(x + 0.02, x + 0.18, 1.4, 3.6, 4.35, 4.55, "wood")
        for x, h in ((55.6, 1.2), (59.4, 0.9), (63.2, 1.0)):
            plant(p, x, 3.0, 1, S.rng, h, "pot", "bush" if h > 1 else "bush_dark")


def steps():
    """What helps you over the gaps, and back up from the arcade."""
    boards(S, "step one", 14, 17, -3, LOW, (15.5,)); boards(S, "step two", 28, 33, -3, LOW, (30.5,)); boards(S, "step two middle", 29, 32, 0)
    boards(S, "step two high", 29, 32, 4); boards(S, "step three", 46, 52, -3, LOW, (47.4, 50.6)); boards(S, "step three middle", 48, 51, 0)
    boards(S, "step four", 65, 68, -3, LOW, (66.5,))
    with S.part("masts of the steps") as p:
        for x, z0, z1 in ((30.5, -3, 7.4), (49.5, -3, 8.6)):
            p.box(x - 0.13, x + 0.13, 1.24, 1.5, z0, z1, "wood"); p.box(x - 0.2, x + 0.2, 1.17, 1.57, z1, z1 + 0.12, "wood_top")
        p.box(48.6, 50.8, 1.3, 1.44, 8.0, 8.16, "wood")
    with S.part("banner in the gap") as p:
        flag(p, 49.68, 7.9, 1.0, 3.4, 1.32)
        flag(p, 30.65, 7.0, 0.85, 1.9, 1.32, "cloth_b", None)


def end():
    deck("last deck", 69, 94, 2)
    with S.part("last house") as p:
        p.box(69.4, 94, -0.95, 5.4, LOW - 14, 1.28, "plaster")
        for z in (-3.4, -7.6):
            p.box(69.25, 94, -1.1, 5.5, z, z + 0.3, "stone")
        for x, h in ((70.4, 1.7), (74.6, 1.2), (78.2, 2.0), (78.35, 1.0)):
            p.drip(x, 1.1, -0.95, h, "plaster_drip")
        p.mark(p.blot(76.4, -1.6, 1.1, 0.9, 20), -0.95, "plaster_flake"); p.crack(73.0, 0.2, -0.95, 0.9)
        for x in (71.6, 79.2):
            window(p, x, -2.4, 1.5, 1.9, -0.95, "pane" if x < 75 else "pane_dim", "wood", sill="stone")
    with S.part("last wall") as p:
        p.box(73, 94, 4.2, 9, 2, 9.4, "plaster"); p.box(72.9, 94, 4.05, 9.1, 2, 2.5, "stone"); p.box(72.8, 94, 3.9, 9.2, 9.4, 9.8, "stone")
        window(p, 74.4, 5.2, 1.5, 2.0, 4.2, "pane_lit", "wood", sill="stone"); window(p, 77.6, 5.2, 1.5, 2.0, 4.2, "pane", "wood", blind=0.5, sill="stone")
        p.mark(p.blot(76.7, 4.0, 0.6, 1.0, 18), 4.2, "plaster_flake"); p.drip(73.8, 9.4, 4.2, 1.6, "plaster_drip"); p.drip(80.2, 9.4, 4.2, 1.9, "plaster_drip")
    with S.part("last things") as p:
        fence(p, 69.4, 72.8, 5.9, 2, 1.05, 1.7)
        crate(p, 75.6, 3.1, 2); crate(p, 76.6, 3.2, 2, 0.8, 0.6); plant(p, 73.6, 3.6, 2, S.rng, 1.2)
        for x in (78.8, 79.6):
            p.lathe(x, 3.6, [(0.30, 2), (0.38, 2.42), (0.30, 2.95)], "wood", 16, sides=["wood", "wood"])
    with S.part("last roof") as p:
        p.extrude([(3.3, 9.2), (3.3, 9.5), (6.6, 12.0), (9.9, 9.5), (9.9, 9.2)], "yz", 72.4, 94, "tile", side="tile", sides=["tile_edge", "tile", "tile", "tile_edge", "wood_dark"])
        for i in range(1, 14):
            p.wire([(72.4 + 1.2 * i, 3.29, 9.51), (72.4 + 1.2 * i, 6.6, 12.02)], 0.45)
    with S.part("last banner") as p:
        flag(p, 71.2, 7.6, 1.3, 3.8, 4.6); p.box(70.4, 70.62, 4.6, 4.82, 2, 9.2, "wood"); p.box(70.5, 73.0, 4.62, 4.8, 7.6, 7.78, "wood")


def lines():
    with S.part("washing", line=0.9) as p:
        laundry(p, 14.0, 18.3, 5.2, 3.6, S.rng, 0.2, 0.4); laundry(p, 63.4, 70.4, 5.2, 5.6, S.rng, 0.4, 0.8)
    with S.part("cables", line=0.9) as p:
        for a, b, d in (((14.4, 1, 7.2), (30.5, 1.4, 7.4), 1.2), ((30.5, 1.4, 7.4), (49.8, 1.4, 8.6), 1.9), ((49.8, 1.4, 8.6), (70.5, 4.7, 9.2), 1.9), ((26.5, 6, 3.1), (34.2, 6, 1.4), 0.6)):
            sag(p, a, b, d, 1.0, 18)


def far():
    r = random.Random(4)
    with S.part("houses across", fog=0.22, line=0.9) as p:
        for x, y, z, w in ((14.5, 15, -3.4, 9), (26.5, 18, -1.2, 8), (44.5, 14, -4.0, 9), (56, 19, -0.6, 7), (66, 15, -3.0, 8)):
            far_house(p, r, x, y, z, w, 6)
    with S.part("houses further off", fog=0.5, line=0.75, cast=0) as p:
        for x, y, z, w in ((-8, 34, -2, 11), (8, 38, 2.4, 9), (22, 33, -3.4, 10), (37, 40, 3.0, 12), (54, 36, -2.6, 9), (68, 38, 2.0, 11), (84, 34, -1.6, 12)):
            far_house(p, r, x, y, z, w, 6, 7.5)
        p.box(28.6, 31.0, 40, 42.4, -20, 11.4, "plaster")                    # a bell tower
        p.extrude([(28.1, 11.4), (31.5, 11.4), (29.8, 16.6)], "xz", 39.5, 42.9, "tile")
        p.mark(rounded(29.2, 30.4, 7.6, 10.2, 0.6, 6, "cd"), 40, "wood_dark")
    with S.part("rock with a tower", fog=0.35, line=0.8, cast=0) as p:       # far out over the clouds
        o = (74, 110)
        p.extrude([(o[0] + a, b) for a, b in ((-30, -30), (30, -30), (24, -7), (19, -5), (17, 0.5), (9, 1.5), (7, 5), (-5, 5.5), (-8, 2), (-14, 1), (-17, -4), (-24, -6))], "xz", o[1], o[1] + 20, "hill_b")
        for a, w, h in ((-3.0, 3.4, 21), (-0.4, 2.2, 27), (2.4, 2.6, 17)):
            p.box(o[0] + a, o[0] + a + w, o[1] + 6, o[1] + 10, 4, h, "hill_c")
        p.box(o[0] + 0.5, o[0] + 0.8, o[1] + 7, o[1] + 7.3, 27, 33, "hill_c")
        for a, z, b, c in ((-12, -1.5, -10, -7), (4, 3, 5.5, -4), (12, 0, 13.4, -8), (-3, 2.5, -2.2, -3)):
            p.wire([(o[0] + a, o[1] - 0.1, z), (o[0] + b, o[1] - 0.1, c)], 0.7)
    mist(S, r, -40, 130, ((62, -7.5, 9.0, "mist_a"), (56, -13.0, 8.0, "mist_b"), (48, -17.5, 7.0, "mist_c")))


arcade_below(); start(); middle(); steps(); end(); lines(); far()

if __name__ == "__main__":
    S.save()
