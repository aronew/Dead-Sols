"""The steps: a street of stairs up a hillside. A shop, a laundry, a square with a ginkgo, a canal, a bath house, and on top the view.
REBUILD=1 art/place.sh steps

Its grid is game/rooms/steps_01.json, and the ground is read from it. x and height are the cells of the room, height 0 is the floor
of the door on the left.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import (GINKGO, ac, boards, canopy, crate, door, far_house, fence, flag, gantry, lantern, laundry, leaves, maple, mist, neon, pine, plant, poster, sag, shutter, slope,
                   stroke, tank, window, windows, word)
from place_kit import RIM, Part, Place, bend, circle, rect, rounded

S = Place("steps", seed=73, palette="station")
S.wide(86)
S.mirror(-4, 90, -1, 27, deep=4.6)
S.doors(0, 86, 15)
S.dry(4, 8, 3, -0.7, 4.6); S.dry(19, 23, 8, -0.7, 4.6); S.dry(61, 66, 15, -0.9, 4.6)
WALL, LOW = 4.6, -16.0                                                     # the fronts of the houses, and how far down the hill goes
LINE = S.floor(-9, 95)                                                     # the ground she walks on
R = random.Random(5)


def at(x):
    """The height of the ground at x."""
    return Part._height(LINE, x)


def tread(x):
    """The height of the step at x."""
    for (a, za), (b, zb) in zip(LINE, LINE[1:]):
        if a <= x <= b and abs(zb - za) > 0.4 * (b - a):
            return za + round((x - a) / (b - a) * abs(zb - za) * 4) / 4 * (1 if zb > za else -1)
    return at(x)


# ------------------------------------------------------------ the street
def street():
    with S.part("street", floor=1) as p:
        p.ground(S.floor(-9, 44), -1.5, WALL, top="floor", side="edge", step="stone", riser="stone")
        for x0, x1, z in ((-8, 7.6, 0), (16.6, 23.6, 4), (30.6, 39.6, 7)):
            p.chips(x0, x1, z - RIM, -1.5, "edge", 0.8)
            for y in (0.95, 2.7):
                p.wire([(x0, y, z + 0.004), (x1, y, z + 0.004)], 0.4)
            for x in range(math.ceil(x0), math.floor(x1), 3):
                p.wire([(x + 0.4, -1.38, z + 0.004), (x + 0.4, WALL, z + 0.004)], 0.35)
        for x, y, z in ((5.2, 1.9, 0), (21.2, 1.8, 4)):                    # manholes
            for r in (0.62, 0.5):
                p.wire([(x + r * math.cos(math.tau * i / 28), y + 0.9 * r * math.sin(math.tau * i / 28), z + 0.006) for i in range(29)], 0.6)
    with S.part("street beyond the canal", floor=1) as p:
        p.ground(S.floor(50, 95), -1.5, WALL, top="floor", side="edge", step="stone", ramp="stone", riser="stone")
        for x0, x1, z in ((62.4, 67.6, 11), (78.6, 94, 15)):
            p.chips(x0, x1, z - RIM, -1.5, "edge", 0.8)
            p.wire([(x0, 0.95, z + 0.004), (x1, 0.95, z + 0.004)], 0.4)
            for x in range(math.ceil(x0), math.floor(x1), 3):
                p.wire([(x + 0.4, -1.38, z + 0.004), (x + 0.4, WALL, z + 0.004)], 0.35)
    with S.part("handrails") as p:
        for x0, x1 in ((8.2, 15.8), (24.2, 29.8), (40.2, 43.6), (50.4, 61.6), (68.4, 77.6)):
            p.rail(LINE, x0, x1, 3.3, "rail", 1.1, 2.0, 0.05)


def bridge():
    """A small red bridge over the canal."""
    with S.part("bridge", floor=1) as p:
        p.ground([(44, 5), (50, 5)], -1.5, 2.9, deep=0.62, top="floor", side="edge")
        for x in (45.2, 46.4, 47.6, 48.8):
            p.wire([(x, -1.38, 5.004), (x, 2.9, 5.004)], 0.35)
    with S.part("arch of the bridge") as p:
        n = 16
        q = [(44, 4.38), (44, 2.2)] + [(44.0 + 3.0 * (1 - math.cos(math.pi * i / n)), 2.2 + 1.75 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(50, 2.2), (50, 4.38)]
        p.extrude(q, "xz", -1.2, 2.6, "stone", side="stone")
        for i in range(1, n, 2):
            a = math.pi * i / n
            c, s = -math.cos(a), math.sin(a)
            p.wire([(47 + 3.0 * c, -1.206, 2.2 + 1.75 * s), (47 + 3.35 * c, -1.206, min(4.36, 2.2 + 2.1 * s))], 0.5)
        p.drip(45.1, 4.38, -1.2, 0.7, "stone_drip"); p.drip(48.7, 4.38, -1.2, 0.9, "stone_drip")
    with S.part("red railing") as p:
        for y in (2.55,):
            for i in range(5):
                x = 44.2 + 1.4 * i
                p.box(x - 0.11, x + 0.11, y - 0.11, y + 0.11, 5, 6.2, "banner"); p.lathe(x, y, [(0.15, 6.2), (0.17, 6.28), (0.10, 6.46), (0.01, 6.56)], "coping", 12)
            for z in (5.36, 5.98):
                p.box(44.2, 49.8, y - 0.055, y + 0.055, z, z + 0.11, "banner")
            for i in range(20):
                x = 44.5 + 0.28 * i
                p.box(x - 0.025, x + 0.025, y - 0.025, y + 0.025, 5.47, 5.98, "banner", skip="tb")


def hill():
    """What carries the street: a wall as old as the hill, with rooms behind it."""
    dark = lambda x0, x1: [(x0, LOW), (x1, LOW)] + [(x, z - 0.80) for x, z in S.floor(x0, x1)[::-1]]
    with S.part("hill") as p:
        p.extrude(dark(-9, 43.9), "xz", -1.05, 4, "under"); p.extrude(dark(50.1, 95), "xz", -1.05, 4, "under")
        for x0, x1 in ((-9, 43.9), (50.1, 95)):                            # buttresses
            x = x0 + 1.4
            while x < x1 - 1.2:
                p.extrude([(x, LOW), (x + 1.0, LOW), (x + 1.0, at(x + 1.0) - 0.80), (x, at(x) - 0.80)], "xz", -1.32, -1.05, "under")
                x += 6.0
        for _ in range(26):
            x = S.rng.uniform(-6, 92)
            if not 43 < x < 51:
                p.drip(x, at(x) - 0.82 - 0.12, -1.05, S.rng.uniform(0.5, 1.8), "under_drip")
        for z in range(-12, 14, 2):                                        # courses of stone
            for x0, x1 in ((-9, 43.9), (50.1, 95)):
                xs = [x0 + (x1 - x0) * i / 200 for i in range(201)]
                run = [x for x in xs if at(x) - 1.1 > z]
                if len(run) > 3 and run[-1] - run[0] > 2:
                    a = run[0]
                    for u, v in zip(run, run[1:] + [None]):
                        if v is None or v - u > 0.6:
                            p.wire([(a, -1.056, z), (u, -1.056, z)], 0.4)
                            a = v
    with S.part("rooms in the hill") as p:                                 # small windows; some light up at dusk
        for x, z in ((12.6, -0.4), (14.0, -0.4), (18.6, 1.6), (20.0, 1.6), (26.6, 2.9), (32.4, 4.1), (33.8, 4.1), (37.6, 4.1), (55.4, 5.0), (56.8, 5.0), (56.8, 2.6), (60.2, 6.6), (64.6, 7.9), (66.0, 7.9),
                     (74.2, 8.8), (75.6, 8.8), (80.4, 11.8), (81.8, 11.8)):
            window(p, x, z, 0.9, 1.15, -1.05, "pane", bars=(2, 1), sill="stone")
        door(p, 22.0, -0.6 + 0.4, -1.05, 1.0, 2.3, "wood"); p.box(21.4, 23.6, -1.55, -1.05, -0.55, -0.35, "stone")
        door(p, 70.0, 6.6, -1.05, 1.0, 2.3, "wood"); p.box(69.4, 71.6, -1.55, -1.05, 6.25, 6.45, "stone")
        ac(p, 34.9, -1.05, 4.2); ac(p, 58.2, -1.05, 5.2); ac(p, 77.4, -1.05, 9.4)
        for x, z in ((35.8, 0.8), (66.9, 5.0), (15.6, -3.0)):              # outlets
            p.cyl((x, -1.32, z), (x, -1.05, z), 0.55, "stone", 22, cap="stone"); p.mark(circle(x, z, 0.42, 22), -1.32, "navy")
            p.extrude([(x - 0.24, z - 0.12), (x + 0.24, z - 0.12), (x + 0.2, z - 7), (x - 0.2, z - 7)], "xz", -1.4, -1.34, "fall")
    with S.part("pipes on the hill") as p:
        for x0, x1, down, r, m in ((9, 24, 1.55, 0.13, "pipe"), (24, 43.6, 1.9, 0.10, "stripe"), (50.4, 72, 1.6, 0.13, "pipe"), (72, 95, 1.75, 0.10, "stripe")):
            xs = [x0] + [x for x, _ in LINE if x0 < x < x1] + [x1]
            way = [(x, -1.2, at(x) - down) for x in xs]
            p.tube(bend([(x0, -0.8, way[0][2])] + way + [(x1, -0.8, way[-1][2])], 0.3), r, m, 8)
            for x in (x0, x1):
                p.cyl((x, -1.12, at(x) - down), (x, -1.05, at(x) - down), r + 0.10, "flange", 14)
            for i in range(1, round((x1 - x0) / 4)):
                x = x0 + 4 * i
                p.box(x - 0.05, x + 0.05, -1.36, -1.05, at(x) - down - r - 0.05, at(x) - down + r + 0.05, "flange")
    with S.part("green on the hill", line=0.7) as p:                       # what grows out of the cracks and hangs down
        for x, w, h in ((10.4, 1.3, 1.5), (17.0, 1.0, 1.0), (28.6, 1.2, 1.7), (42.3, 1.5, 1.8), (51.2, 1.4, 2.0), (59.4, 1.0, 1.3), (68.9, 1.3, 1.6), (84.6, 1.2, 1.2)):
            z = at(x) - 0.84
            for i in range(9):
                u = x + w * (i / 8 - 0.5)
                l = h * R.uniform(0.45, 1.0) * (1 - 0.5 * abs(i / 8 - 0.5) * 2)
                p.mark([(u - 0.10, z), (u + 0.12, z), (u + 0.15, z - l * 0.6), (u + 0.02, z - l), (u - 0.11, z - l * 0.55)], -1.12 - 0.02 * (i % 3), "bush_dark" if i % 3 else "bush")


# ------------------------------------------------------------ houses
def house(name, x0, x1, foot, top, mat, holes=(), back=9.0, band=None):
    """A front with openings, and the walls behind it."""
    with S.part(name) as p:
        p.extrude([rect(x0, x1, foot, top)] + [rect(*h) for h in holes], "xz", WALL, WALL + 0.35, mat, side=mat)
        p.box(x0, x0 + 0.3, WALL + 0.35, back, foot, top, mat); p.box(x1 - 0.3, x1, WALL + 0.35, back, foot, top, mat)
        p.box(x0, x1, back, back + 0.3, foot, top, mat)
        if band:
            p.box(x0 - 0.05, x1 + 0.05, WALL - 0.14, WALL, band, band + 0.2, "stone", skip="k")
        for _ in range(max(2, round((x1 - x0) / 3))):
            p.drip(S.rng.uniform(x0 + 0.4, x1 - 0.4), top - 0.1, WALL, S.rng.uniform(0.6, 1.7), mat.replace("lab_wall", "lab") + "_drip")


def inside(name, x0, x1, z0, z1, back=7.6, mats=("warm", "warm_dark", "warm_floor", "warm_deep")):
    """A room that is always lit."""
    with S.part(name, sun=0, line=0.8) as p:
        p.box(x0 - 0.3, x1 + 0.3, back, back + 0.2, z0, z1 + 0.3, mats[0]); p.box(x0 - 0.3, x0, WALL + 0.35, back, z0, z1 + 0.3, mats[1]); p.box(x1, x1 + 0.3, WALL + 0.35, back, z0, z1 + 0.3, mats[1])
        p.box(x0 - 0.3, x1 + 0.3, WALL, back, z0 - 0.02, z0 + 0.012, mats[2]); p.box(x0 - 0.3, x1 + 0.3, WALL + 0.35, back, z1, z1 + 0.2, mats[3])


def tiles(name, x0, x1, z, y0=3.7, y1=9.4, rise=2.1, mat="tile"):
    """A red roof with its eaves towards the street. z: the eaves."""
    ym = (y0 + y1) / 2
    with S.part(name) as p:
        p.extrude([(y0, z - 0.14), (y0, z + 0.12), (ym, z + rise), (y1, z + 0.12), (y1, z - 0.14), (ym, z + rise - 0.5)], "yz", x0 - 0.45, x1 + 0.45, mat, side=mat,
                  sides=["tile_edge", mat, mat, "tile_edge", "wood_dark", "wood_dark"])
        k = (rise - 0.12) / (ym - y0)
        n = round((x1 - x0 + 0.9) / 0.62)
        for i in range(1, n):                                              # rows of round tiles
            x = x0 - 0.45 + (x1 - x0 + 0.9) * i / n
            p.wire([(x, y0 - 0.01, z - 0.10), (x, y0 - 0.01, z + 0.13), (x, ym, z + rise + 0.01)], 0.4)
        for t in (0.34, 0.67):
            y = y0 + (ym - y0) * t
            p.wire([(x0 - 0.45, y, z + 0.13 + k * (y - y0)), (x1 + 0.45, y, z + 0.13 + k * (y - y0))], 0.35)
        p.box(x0 - 0.55, x1 + 0.55, ym - 0.16, ym + 0.16, z + rise - 0.06, z + rise + 0.22, "tile_edge")
        for _ in range(3):
            i = S.rng.randint(1, n - 2)
            a, b = (x0 - 0.45 + (x1 - x0 + 0.9) * j / n for j in (i, i + 1))
            u, v = y0 + (ym - y0) * 0.36, y0 + (ym - y0) * 0.65
            p.poly([(a, u, z + 0.135 + k * (u - y0)), (b, u, z + 0.135 + k * (u - y0)), (b, v, z + 0.135 + k * (v - y0)), (a, v, z + 0.135 + k * (v - y0))], "tile_flake")
    with S.part(name + " rafters") as p:
        n = round((x1 - x0) / 0.9)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            p.box(x - 0.07, x + 0.07, y0 + 0.1, WALL, z - 0.30, z - 0.13, "wood", skip="kt")


def shop():
    """The corner shop at the foot of the stairs."""
    house("shop", -9, 9.3, -0.9, 6.5, "plaster", ((3.1, 8.3, 0.0, 2.75),), band=3.25)
    inside("shop inside", 3.1, 8.3, 0, 2.75)
    with S.part("shop things", sun=0, line=0.8) as p:
        for z in (0.55, 1.25, 1.95):                                       # shelves full of bottles and tins
            p.box(3.4, 8.0, 7.1, 7.55, z, z + 0.06, "warm_dark")
            x = 3.5
            while x < 7.8:
                w = S.rng.uniform(0.11, 0.2)
                h = S.rng.uniform(0.28, 0.48)
                m = S.rng.choice(("vend_a", "vend_b", "stripe", "neon_c", "cloth_b", "bone", "warm_glare", "banner"))
                p.box(x, x + w, 7.15, 7.35, z + 0.06, z + 0.06 + h, m, skip="kb")
                if S.rng.random() < 0.6:
                    p.box(x + w * 0.3, x + w * 0.7, 7.2, 7.3, z + 0.06 + h, z + 0.13 + h, "sign_ink", skip="kb")
                x += w + S.rng.uniform(0.02, 0.07)
        p.box(3.3, 5.4, 5.2, 5.9, 0, 0.86, "wood"); p.box(3.2, 5.5, 5.1, 6.0, 0.86, 0.95, "wood_top")
        for i in range(4):                                                 # sweets in jars
            x = 3.55 + 0.48 * i
            p.lathe(x, 5.4, [(0.17, 0.95), (0.19, 1.1), (0.19, 1.32), (0.12, 1.4)], ("vend_a", "neon_b", "cloth_b", "bone")[i], 14); p.lathe(x, 5.4, [(0.13, 1.4), (0.13, 1.48)], "stripe", 12)
    canopy(S, "shop canopy", 4, 8, 3, "banner", "cloth", wall=WALL)
    with S.part("shop outside") as p:
        p.box(2.95, 3.1, WALL - 0.1, WALL, 0, 2.85, "wood", skip="k"); p.box(8.3, 8.45, WALL - 0.1, WALL, 0, 2.85, "wood", skip="k"); p.box(2.95, 8.45, WALL - 0.12, WALL, 2.75, 2.95, "wood", skip="k")
        p.box(5.8, 7.9, 3.3, 4.2, 0, 0.82, "unit"); p.box(5.75, 7.95, 3.25, 4.25, 0.82, 0.92, "frame"); p.mark(rect(5.9, 7.8, 0.12, 0.7), 3.3, "cloth_b")      # the ice box
        p.mark(circle(6.4, 0.42, 0.2, 18), 3.3, "cloth", 0.012)
        stroke(p, [(6.9, 0.52), (7.55, 0.52)], 0.07, 3.3, "cloth"); stroke(p, [(6.9, 0.32), (7.3, 0.32)], 0.07, 3.3, "cloth")
        windows(p, S, (3.4, 6.2), (4.1,), 1.9, 1.5, WALL, 0.5, 0.0, bars=(3, 1)); poster(p, 8.62, 1.0, 0.55, 0.85, WALL, S.rng)
        p.tube([(9.0, 4.45, -0.4), (9.0, 4.45, 6.3)], 0.07, "pipe", 8)
        for z in (1.6, 3.6, 5.6):
            p.cyl((9.0, 4.45, z), (9.0, 4.45, z + 0.12), 0.11, "flange", 8)
    with S.part("shop balcony") as p:                                      # plants in front of the upper windows
        p.box(3.0, 8.5, WALL - 0.75, WALL, 3.62, 3.76, "wood", skip="k"); fence(p, 3.0, 8.5, WALL - 0.7, 3.76, 0.72, 1.8)
        for x, h in ((3.5, 0.7), (4.3, 0.55), (7.4, 0.8), (8.0, 0.6)):
            plant(p, x, WALL - 0.38, 3.76, S.rng, h)
    tiles("shop roof", 2.0, 9.4, 6.55)
    with S.part("shop chimney") as p:
        p.box(7.4, 8.2, 6.6, 7.4, 7.6, 9.9, "brick"); p.box(7.3, 8.3, 6.5, 7.5, 9.9, 10.1, "stone"); p.cyl((7.8, 7.0, 10.1), (7.8, 7.0, 10.6), 0.2, "pot", 12)
    with S.part("shop lanterns", sun=0) as p:
        lantern(p, 4.25, -0.2, 2.8, 0.26, "lantern", 0.1); lantern(p, 7.75, -0.2, 2.8, 0.26, "lantern_b", 0.1)


def garden():
    """A walled garden above the first stairs. Its boards look over the street."""
    with S.part("garden wall") as p:
        p.box(9.4, 16.3, WALL, 11, -0.9, 6.55, "stone"); p.box(9.3, 16.3, WALL - 0.14, WALL + 0.5, 6.55, 6.8, "coping", front="stone")
        for i, z in enumerate((1.2, 2.5, 3.8, 5.1)):                       # big blocks
            p.wire([(9.4, WALL - 0.006, z), (16.3, WALL - 0.006, z)], 0.5)
            for k in range(4):
                x = 10.2 + 1.8 * k + (0.9 if i % 2 else 0)
                if x < 16.2:
                    p.wire([(x, WALL - 0.006, z), (x, WALL - 0.006, z + 1.3)], 0.5)
        for x, h in ((10.6, 1.8), (13.2, 1.1), (13.35, 2.4), (15.4, 1.5)):
            p.drip(x, 6.55, WALL, h, "stone_drip")
        p.cyl((11.6, WALL - 0.12, 4.4), (11.6, WALL, 4.4), 0.2, "stone", 14, cap="stone"); p.mark(circle(11.6, 4.4, 0.13, 14), WALL - 0.12, "navy")
    boards(S, "garden boards", 12, 16, 7, wall=WALL)
    with S.part("garden fence") as p:
        fence(p, 9.5, 16.2, 5.0, 6.8, 0.9, 1.7)
    with S.part("garden trunk") as p:
        p.tube(bend([(10.6, 6.4, 6.0), (10.9, 6.2, 8.0), (10.0, 5.9, 9.8), (11.4, 5.6, 11.6)], 1.2), 0.24, "trunk", 10, r2=0.10)
        for q in ([(10.4, 6.0, 9.0), (12.0, 5.6, 9.9), (13.8, 5.4, 10.2)], [(10.2, 5.9, 9.6), (8.8, 5.6, 10.6)], [(10.9, 5.7, 10.8), (12.4, 5.4, 11.8)]):
            p.tube(q, 0.09, "trunk", 8, r2=0.03)
    with S.part("garden leaves", line=0.6) as p:
        maple(p, ((10.2, 5.6, 11.6, 4.0, 1.5), (13.6, 5.2, 10.7, 3.2, 1.1), (12.4, 5.5, 12.2, 3.2, 1.2), (8.7, 5.3, 10.8, 2.0, 0.9)), S.rng)
    with S.part("garden bushes", line=0.7) as p:
        leaves(p, ((15.2, 6.0, 7.3, 2.2, 1.5), (12.9, 6.4, 7.2, 1.8, 1.3), (9.6, 6.6, 7.1, 1.4, 1.1)), S.rng, "bush", 26)


def washing_machine(p, x, z, k=1.0, y=5.7, warm=False):
    """A machine with a round door. k: how wide it is."""
    p.box(x, x + k, y, y + 0.9, z, z + 1.12 * k, "unit"); p.mark(rect(x + 0.05, x + k - 0.05, z + 0.93 * k, z + 1.07 * k), y, "lab_frame")
    p.mark(circle(x + k * 0.78, z + 1.0 * k, 0.045 * k, 10), y, "neon_c", 0.012); p.mark(circle(x + k * 0.9, z + 1.0 * k, 0.03 * k, 10), y, "neon_a", 0.012)
    c = (x + k / 2, z + 0.46 * k)
    p.cyl((c[0], y - 0.07, c[1]), (c[0], y, c[1]), 0.36 * k, "frame", 26)
    p.mark(circle(*c, 0.285 * k, 24), y - 0.07, "warm_glare" if warm else "lab_win", 0.01)


def laundrette():
    """Open all night: five drums that go round behind glass."""
    house("laundry", 16.3, 24.7, 2.0, 11.6, "lab_wall", ((17.3, 23.4, 4.4, 7.35),), band=8.6)
    inside("laundry inside", 17.3, 23.4, 4.02, 7.35, 7.4, ("lab_win_light", "lab_frame", "lab_floor", "lab_frame"))
    with S.part("machines", sun=0, line=0.85) as p:
        for i in range(5):
            washing_machine(p, 17.5 + 1.18 * i, 4.03, 1.1); washing_machine(p, 17.5 + 1.18 * i, 5.36, 1.1, warm=i in (1, 2, 4))
        p.box(17.3, 23.4, 5.0, 5.3, 7.05, 7.2, "frame", bottom="lamp", front="lamp")
        p.box(18.6, 21.8, 5.0, 5.35, 4.36, 4.46, "wood_top"); p.box(18.8, 18.9, 5.05, 5.3, 4.03, 4.36, "frame"); p.box(21.5, 21.6, 5.05, 5.3, 4.03, 4.36, "frame")
    for i, mats in enumerate((("banner", "cloth"), ("cloth_c", "banner"), ("cloth_b", "cloth"), ("cloth", "banner"), ("cloth_c", "cloth_b"))):       # the washing goes round
        x, z = 17.5 + 1.18 * i + 0.55, 4.03 + 0.46 * 1.1
        with S.part(f"drum {i + 1}", turn=(x, 5.6, z, (210, 0, 160, 260, 120)[i])) as p:
            for a0, m in ((200, mats[0]), (330, mats[1]), (80, mats[0])):
                q = [(x + 0.26 * k * math.cos(math.radians(a0 + g)), z + 0.26 * k * math.sin(math.radians(a0 + g))) for g, k in ((0, 1), (30, 1), (60, 1), (90, 0.98), (74, 0.5), (40, 0.62), (14, 0.42))]
                p.mark(q, 5.6, m, 0.02)
    canopy(S, "laundry canopy", 19, 23, 8, "cloth_b", "cloth", wall=WALL)
    neon(S, "laundry sign", "ランドリー", 16.85, 2.7, 11.3, 0.74, "neon_a", arm=None)
    with S.part("laundry outside") as p:
        for x in (17.3, 19.33, 21.36, 23.4):                               # the frame of the glass
            p.box(x - 0.05, x + 0.05, WALL - 0.05, WALL + 0.1, 4.4, 7.35, "frame")
        p.box(17.2, 23.5, WALL - 0.12, WALL + 0.1, 7.3, 7.5, "frame"); p.box(17.1, 23.6, WALL - 0.22, WALL, 4.2, 4.4, "coping", front="stone")
        p.mark(rect(17.1, 23.6, 7.62, 8.35), WALL, "cloth_b")
        for i in range(9):                                                 # bubbles
            p.mark(circle(18.3 + 0.62 * i, 7.98 + 0.14 * math.sin(i * 2.3), 0.09 + 0.07 * ((i * 5) % 3), 16), WALL, "cloth", 0.012)
        for x in (16.5, 17.2):
            p.box(x - 0.03, x + 0.03, 3.0, WALL, 10.6, 10.68, "frame"); p.box(x - 0.03, x + 0.03, 3.0, WALL, 7.3, 7.38, "frame")
        windows(p, S, (18.2, 21.4), (9.3,), 1.7, 1.5, WALL, 0.6, 0.0, bars=(2, 1)); ac(p, 20.1, WALL, 9.2, 1.0, 0.7)
        p.box(16.1, 24.9, WALL - 0.16, WALL + 0.4, 11.6, 11.85, "coping", front="stone")
        p.tube(bend([(24.4, 4.4, 4.0), (24.4, 4.4, 10.6), (23.4, 4.4, 10.6), (23.4, 4.4, 11.6)], 0.3), 0.08, "pipe", 8)
        crate(p, 23.55, 3.6, 4, 0.8, 0.6, 0.7, "cloth_b"); crate(p, 23.6, 3.65, 4.6, 0.7, 0.5, 0.6)
    with S.part("laundry roof") as p:
        p.box(16.3, 24.7, WALL + 0.3, 9.3, 11.5, 11.62, "roof")
        tank(p, 21.6, 7.2, 11.6, 1.1, 1.7, 1.1); p.box(18.0, 18.06, 6.5, 6.56, 11.6, 14.6, "frame")
        for z, w in ((14.4, 1.3), (14.0, 1.0), (13.6, 0.7)):
            p.box(18.03 - w / 2, 18.03 + w / 2, 6.5, 6.54, z, z + 0.04, "frame")
        laundry(p, 17.0, 20.4, 5.6, 13.4, S.rng, 0.25, 0.4)
        for x in (17.0, 20.4):
            p.box(x - 0.05, x + 0.05, 5.55, 5.65, 11.6, 13.5, "deck")


def wooden_house():
    """Narrow and tall, beside the second stairs."""
    house("wooden house", 24.7, 31.4, 3.2, 12.9, "wood", ((28.4, 30.2, 7.0, 9.4),), band=10.2)
    inside("wooden house inside", 28.4, 30.2, 7.0, 9.4, 6.6)
    boards(S, "roof boards", 26, 31, 11, wall=WALL)
    with S.part("wooden front") as p:
        for i in range(1, 22):                                             # planks
            x = 24.7 + 0.305 * i
            if not 28.3 < x < 30.3:
                p.wire([(x, WALL - 0.006, max(4, tread(min(x, 30)))), (x, WALL - 0.006, 10.2)], 0.3)
        window(p, 25.6, 7.3, 1.9, 1.7, WALL, "pane_lit", "wood", (4, 3), "wood_top"); window(p, 25.6, 10.9 + 0.35, 1.6, 1.2, WALL, "pane", "wood", (3, 2), "wood_top"); window(p, 28.7, 10.9 + 0.35, 1.6, 1.2, WALL, "pane_lit", "wood", (3, 2), "wood_top")
        for x in (28.28, 30.2):
            p.box(x, x + 0.14, WALL - 0.08, WALL, 7, 9.5, "wood_dark", skip="k")
        p.box(28.2, 30.4, WALL - 0.7, WALL, 9.45, 9.6, "tile_edge", bottom="wood_dark")
        for i in range(3):                                                 # a short curtain in the door
            a = 28.44 + 0.58 * i
            p.extrude([(a, 9.36), (a + 0.55, 9.36), (a + 0.54, 8.62 + 0.04 * (i % 2)), (a + 0.02, 8.6)], "xz", WALL - 0.02, WALL + 0.02, "navy_edge")
        stroke(p, [(29.02, 9.1), (29.55, 9.1)], 0.08, WALL - 0.02, "cloth"); stroke(p, [(29.28, 9.26), (29.28, 8.76)], 0.08, WALL - 0.02, "cloth")
        for x, h in ((27.6, 1.0), (30.75, 0.9)):
            plant(p, x, 4.0, tread(x), S.rng, h)
    tiles("wooden roof", 24.9, 31.3, 13.0, rise=2.2)
    with S.part("lantern at the door", sun=0) as p:
        lantern(p, 27.9, 4.1, 9.5, 0.3, "lantern_b", 0.15); p.box(27.85, 27.95, 4.1, WALL, 9.45, 9.55, "wood_dark")


def square():
    """The ginkgo, a bench, a telephone, and the way up to the shrine through its red gates."""
    with S.part("wall of the square") as p:
        p.box(31.4, 33.1, WALL, 5.6, 6, 10.2, "stone"); p.box(37.5, 41.2, WALL, 5.6, 3.4, 10.2, "stone")
        p.box(31.3, 33.2, WALL - 0.12, 5.7, 10.2, 10.45, "coping", front="stone"); p.box(37.4, 41.3, WALL - 0.12, 5.7, 10.2, 10.45, "coping", front="stone")
        for x0, x1 in ((31.4, 33.1), (37.5, 41.2)):
            for z in (8.1, 9.2):
                p.wire([(x0, WALL - 0.006, z), (x1, WALL - 0.006, z)], 0.45)
        p.drip(38.6, 10.2, WALL, 1.6, "stone_drip"); p.drip(40.4, 10.2, WALL, 1.0, "stone_drip"); p.drip(32.2, 10.2, WALL, 1.3, "stone_drip")
        poster(p, 38.0, 7.7, 0.8, 1.2, WALL, S.rng); poster(p, 38.95, 7.85, 0.7, 1.0, WALL, S.rng)
        p.box(32.9, 33.1, 5.6, 17, 4, 12.5, "stone"); p.box(37.5, 37.7, 5.6, 17, 4, 12.5, "stone")
    with S.part("shrine steps") as p:                                      # they climb away from the viewer
        for i in range(16):
            y, z = WALL + 0.1 + 0.72 * i, 7 + 0.42 * i
            p.box(33.1, 37.5, y, y + 0.9, z - 0.6, z + 0.42, "stone", front="stone", skip="k")
            p.wire([(33.1, y - 0.006, z + 0.34), (37.5, y - 0.006, z + 0.34)], 0.4)
        p.box(33.1, 37.5, 16.2, 17, 7, 13.9, "stone")
    with S.part("red gates") as p:
        for i in range(5):
            y, z, k = 5.3 + 2.5 * i, 7.4 + 1.46 * i, 1.0
            for x in (33.75, 36.85):
                p.cyl((x, y, z - 0.6), (x, y, z + 3.1), 0.17, "banner", 14); p.cyl((x, y, z - 0.6), (x, y, z + 0.1), 0.23, "navy", 14)
            p.box(33.2, 37.4, y - 0.13, y + 0.13, z + 2.25, z + 2.5, "banner")
            p.extrude([(32.75, z + 3.05), (37.85, z + 3.05), (38.1, z + 3.5), (37.0, z + 3.38), (33.6, z + 3.38), (32.5, z + 3.5)], "xz", y - 0.2, y + 0.2, "banner", side="banner", sides=["banner", "banner", "navy", "navy", "navy", "banner"])
            p.box(35.12, 35.48, y - 0.16, y + 0.16, z + 2.5, z + 3.05, "navy_edge")
    with S.part("shrine lamps", sun=0) as p:
        for i in range(5):
            y, z = 5.1 + 2.5 * i, 7.4 + 1.46 * i
            for x in (34.15, 36.45):
                lantern(p, x, y, z + 2.25, 0.2, "lantern" if i % 2 else "lantern_b", 0.08, 10)
    with S.part("shrine") as p:                                            # at the end of the way
        p.box(33.6, 37.0, 18.5, 22, 13.6, 17.2, "wood_dark", front="wood"); p.box(34.6, 36.0, 18.4, 18.5, 13.8, 16.2, "pane_lit")
        p.extrude([(32.4, 17.0), (38.2, 17.0), (37.2, 17.7), (35.9, 19.2), (34.7, 19.2), (33.4, 17.7)], "xz", 17.6, 22.6, "tile", side="tile_edge")
    with S.part("stone lantern") as p:
        for x in (32.55, 38.0):
            y, z = 3.75, 7
            p.box(x - 0.34, x + 0.34, y - 0.34, y + 0.34, z, z + 0.22, "stone"); p.lathe(x, y, [(0.16, z + 0.22), (0.13, z + 0.5), (0.13, z + 0.95), (0.2, z + 1.08)], "stone", 14)
            p.box(x - 0.30, x + 0.30, y - 0.30, y + 0.30, z + 1.08, z + 1.2, "coping", front="stone"); p.box(x - 0.2, x + 0.2, y - 0.2, y + 0.2, z + 1.2, z + 1.58, "stone")
            p.mark(rounded(x - 0.11, x + 0.11, z + 1.26, z + 1.52, 0.05, 3), y - 0.2, "lamp")
            p.lathe(x, y, [(0.46, z + 1.58), (0.42, z + 1.66), (0.12, z + 1.92), (0.08, z + 2.06), (0.01, z + 2.12)], "stone", 6)
    with S.part("ginkgo trunk") as p:
        p.tube(bend([(31.6, 3.4, 6.8), (31.8, 3.3, 9.6), (31.3, 3.2, 12.4), (31.9, 3.2, 15.4)], 1.4), 0.30, "trunk", 12, r2=0.10)
        for q in ([(31.7, 3.3, 10.6), (33.2, 3.1, 12.0), (34.6, 3.0, 12.7)], [(31.5, 3.2, 11.8), (30.0, 3.1, 13.0), (28.8, 3.0, 13.4)], [(31.4, 3.2, 13.0), (32.7, 3.1, 14.6)], [(31.5, 3.2, 13.6), (30.4, 3.1, 15.0)]):
            p.tube(q, 0.11, "trunk", 8, r2=0.03)
        p.box(30.75, 32.65, 2.6, 4.2, 7, 7.34, "stone"); p.box(30.66, 32.74, 2.5, 4.3, 7.34, 7.46, "coping", front="stone")
    with S.part("ginkgo leaves", line=0.55) as p:
        gold = ("cloth_c", "cloth_c", "vend_a", "vend_a")
        maple(p, ((31.6, 3.1, 14.2, 4.6, 2.2), (34.2, 2.9, 13.1, 3.0, 1.4), (29.0, 2.9, 13.7, 3.0, 1.4), (31.9, 3.0, 16.0, 3.2, 1.6), (33.3, 2.9, 14.9, 2.6, 1.3), (30.0, 2.9, 15.2, 2.6, 1.3)), S.rng, mats=gold, star=GINKGO)
        for _ in range(46):                                                # they lie all over the square
            u, v, t, r = S.rng.uniform(27.5, 38.5), S.rng.uniform(-1.1, 4.0), S.rng.uniform(0, 6), S.rng.uniform(0.09, 0.15)
            z = tread(u) + 0.01
            p.poly([(u + r * m * math.cos(t + g), v + 0.6 * r * m * math.sin(t + g), z) for g, m in ((0, 1.0), (0.8, 0.9), (1.6, 0.7), (2.8, 0.3), (3.9, 0.5), (4.9, 0.8))], S.rng.choice(("vend_a", "cloth_c")))
    with S.part("telephone box") as p:
        x, y, z = 39.05, 3.2, 7
        p.box(x, x + 1.25, y, y + 1.2, z, z + 0.12, "frame"); p.box(x, x + 1.25, y, y + 1.2, z + 2.55, z + 2.95, "stripe"); p.box(x - 0.06, x + 1.31, y - 0.06, y + 1.26, z + 2.95, z + 3.05, "frame")
        for u in (x, x + 1.17):
            for v in (y, y + 1.12):
                p.box(u, u + 0.08, v, v + 0.08, z + 0.12, z + 2.55, "stripe")
        p.box(x + 0.62, x + 0.68, y, y + 0.05, z + 0.12, z + 2.55, "stripe"); p.box(x, x + 1.25, y + 1.14, y + 1.2, z + 0.12, z + 2.55, "lab_win", front="vend_glow")
        p.box(x + 0.35, x + 0.85, y + 0.8, y + 1.1, z + 1.1, z + 1.75, "vend_b"); p.mark(rect(x + 0.44, x + 0.62, z + 1.4, z + 1.64), y + 0.8, "crt_glow"); p.box(x + 0.2, x + 1.05, y + 0.75, y + 1.1, z + 1.0, z + 1.08, "frame")
        p.mark(rect(x + 0.14, x + 1.11, z + 2.63, z + 2.86), y, "vend_glow")
    with S.part("bench") as p:
        p.box(35.9, 37.7, 3.1, 3.75, 7.42, 7.54, "wood_top"); p.box(36.05, 36.2, 3.15, 3.7, 7, 7.42, "stone"); p.box(37.4, 37.55, 3.15, 3.7, 7, 7.42, "stone")


def canal():
    """The gorge under the red bridge: water between the houses, all the way to the towers."""
    with S.part("canal", floor=1) as p:
        p.box(43.9, 50.1, -1.0, 44, 1.6, 2.0, "fall", top="water")
    with S.part("weir") as p:
        p.extrude([(44.0, 1.98), (50.0, 1.98), (50.0, LOW), (44.0, LOW)], "xz", -1.18, -1.0, "fall", side="fall")
        p.box(43.6, 44.1, -1.45, 3.4, LOW, 2.35, "stone"); p.box(49.9, 50.4, -1.45, 3.4, LOW, 2.35, "stone")
    r = random.Random(4)
    with S.part("canal walls") as p:
        p.box(43.6, 44.0, 2.9, 44, 0, 4.9, "stone"); p.box(50.0, 50.4, 2.9, 44, 0, 6.2, "stone")
        p.box(43.4, 44.1, 2.9, 44, 4.9, 5.1, "coping", right="stone"); p.box(49.9, 50.6, 2.9, 44, 6.2, 6.4, "coping", left="stone")
        for z in (2.9, 3.9):
            p.wire([(44.006, 3, z), (44.006, 40, z)], 0.45); p.wire([(49.994, 3, z + 0.3), (49.994, 40, z + 0.3)], 0.45)
    with S.part("canal houses") as p:                                      # left, then right; both with windows over the water
        for x0, x1, y0, y1, z, m in ((37.6, 43.5, 7.2, 13.0, 13.6, "brick"), (38.6, 43.5, 14.0, 22.0, 16.4, "plaster"), (50.6, 56.0, 7.6, 13.4, 14.8, "plaster"), (50.6, 57.0, 14.4, 23.0, 18.6, "brick")):
            p.box(x0, x1, y0, y1, 3, z, m); p.box(x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, z, z + 0.25, "stone")
            side = x1 if x0 < 45 else x0
            for y in [y0 + 0.9 + 1.9 * i for i in range(int((y1 - y0 - 1.2) / 1.9))]:
                for w in [z - 2.4 - 2.6 * j for j in range(int((z - 6.5) / 2.6))]:
                    q = "pane_lit" if r.random() < 0.42 else "pane"
                    p.box(side - (0.0 if x0 < 45 else 0.05), side + (0.05 if x0 < 45 else 0.0), y, y + 1.1, w, w + 1.5, "frame", right=q, left=q, skip="k")
            for u in [x0 + 0.8 + 2.0 * i for i in range(int((x1 - x0 - 1.0) / 2.0))]:
                for w in [z - 2.4 - 2.6 * j for j in range(2)]:
                    window(p, u, w, 1.1, 1.5, y0, "pane_lit" if r.random() < 0.4 else "pane", bars=(2, 1), sill="stone")
    with S.part("canal houses further off", fog=0.16, line=0.85) as p:
        for x0, x1, y0, y1, z, m in ((33, 43.3, 25, 33, 19.0, "wall"), (50.8, 60, 25.5, 34, 21.0, "plaster"), (36, 43.6, 36, 44, 24.0, "brick"), (50.6, 62, 36, 45, 17.0, "wall")):
            p.box(x0, x1, y0, y1, 3, z, m); p.box(x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, z, z + 0.3, "stone")
            side = x1 if x0 < 45 else x0
            for y in (y0 + 1.2, y0 + 4.4):
                for w in (z - 3.2, z - 6.4, z - 9.6):
                    q = "pane_lit" if r.random() < 0.5 else "pane"
                    p.box(side - 0.05, side + 0.05, y, y + 1.6, w, w + 1.8, "frame", right=q, left=q, skip="k")
            for u in [x0 + 1.0 + 2.6 * i for i in range(int((x1 - x0 - 1.2) / 2.6))]:
                for w in (z - 3.2, z - 6.4):
                    window(p, u, w, 1.4, 1.8, y0, "pane_lit" if r.random() < 0.4 else "pane", bars=(2, 1), sill=None)
    with S.part("second bridge") as p:
        p.box(43.6, 50.4, 14.6, 16.2, 6.2, 6.5, "banner", top="wood_top")
        for z in (6.8, 7.3):
            p.box(43.6, 50.4, 14.6, 14.7, z, z + 0.09, "banner", skip="lr")
        for i in range(7):
            x = 43.9 + 1.03 * i
            p.box(x - 0.07, x + 0.07, 14.55, 14.72, 6.4, 7.5, "banner")
    with S.part("lanterns over the canal", sun=0, line=0.9) as p:
        for a, b, d, n in (((43.5, 4.6, 11.6), (50.6, 4.6, 12.2), 1.3, 7), ((43.5, 9.6, 10.6), (50.6, 9.6, 10.9), 1.0, 6), ((43.5, 19.0, 10.8), (50.6, 19.0, 10.8), 1.0, 5)):
            sag(p, a, b, d, 0.9, 20)
            for i in range(n):
                t = (i + 0.7) / (n + 0.4)
                lantern(p, a[0] + (b[0] - a[0]) * t, a[1], a[2] + (b[2] - a[2]) * t - 4 * d * t * (1 - t), 0.25, "lantern_b" if i % 3 == 1 else "lantern", 0.10, 10)
    with S.part("washing over the canal", line=0.8) as p:
        laundry(p, 43.5, 50.6, 12.0, 12.8, S.rng, 0.4, 0.6)
    neon(S, "canal sign", "ホテル", 42.7, 6.6, 12.6, 0.8, "neon_b", arm=None)
    neon(S, "noodle sign", "ラーメン", 51.5, 7.0, 13.6, 0.8, "neon_c", arm=None)
    gantry(S, "canal walkway", 42, 56, 9, 5, (), back=1.5)
    with S.part("walkway legs") as p:
        for x in (42.5, 51.4, 55.5):
            z = tread(x)
            p.box(x - 0.12, x + 0.12, 1.08, 1.32, z, 8.62, "deck"); p.box(x - 0.26, x + 0.26, 0.95, 1.45, z, z + 0.1, "deck")


def bath_house():
    """Hot water behind a long wall, a red door, and a chimney everybody can see."""
    with S.part("bath wall") as p:
        q = [(50.6, 3.4), (68.6, 3.4), (68.6, 12.4), (61.0, 12.4), (61.0, 11.2), (56.0, 11.2), (56.0, 9.0), (50.6, 9.0)]
        p.extrude(q, "xz", WALL, WALL + 0.4, "plaster", side="plaster")
        for a, b, z in ((50.5, 56.1, 9.0), (55.9, 61.1, 11.2)):            # small roofs on the wall
            p.extrude([(WALL - 0.4, z), (WALL - 0.4, z + 0.12), (WALL + 0.2, z + 0.5), (WALL + 0.8, z + 0.12), (WALL + 0.8, z)], "yz", a, b, "tile", side="tile", sides=["tile_edge", "tile", "tile", "tile_edge", "wood_dark"])
            for i in range(1, round((b - a) / 0.55)):
                x = a + (b - a) * i / round((b - a) / 0.55)
                p.wire([(x, WALL - 0.41, z), (x, WALL - 0.41, z + 0.13), (x, WALL + 0.2, z + 0.51)], 0.4)
        x0, x1 = 50.6, 61.0                                                # dark boards along the foot, following the stairs
        p.mark([(x0, at(x0) - 0.3), (x1, at(x1) - 0.3), (x1, at(x1) + 1.15), (x0, at(x0) + 1.15)], WALL, "wood_dark")
        for i in range(1, 26):
            x = x0 + (x1 - x0) * i / 26
            p.wire([(x, WALL - 0.012, at(x) - 0.2), (x, WALL - 0.012, at(x) + 1.15)], 0.35)
        for x, z, h in ((52.6, 9.0, 1.4), (55.0, 9.0, 0.8), (57.7, 11.2, 1.6), (57.85, 11.2, 0.7), (60.1, 11.2, 1.1)):
            p.drip(x, z, WALL, h, "plaster_drip")
        p.mark(p.blot(54.0, 8.0, 0.7, 0.6, 18), WALL, "plaster_flake"); p.crack(59.2, 10.4, WALL, 0.9)
        for x, z in ((53.6, 7.9), (58.4, 10.0)):                           # round windows
            p.mark(circle(x, z, 0.5, 26), WALL, "pane_lit"); p.wire([(a, WALL - 0.02, b) for a, b in circle(x, z, 0.5, 26) + circle(x, z, 0.5, 26)[:1]], 1.0)
            for k in (-0.2, 0.2):
                p.wire([(x + k, WALL - 0.02, z - 0.45), (x + k, WALL - 0.02, z + 0.45)], 0.7)
            p.wire([(x - 0.5, WALL - 0.02, z), (x + 0.5, WALL - 0.02, z)], 0.7)
    with S.part("trees behind the bath wall", line=0.6) as p:
        leaves(p, ((52.4, 5.6, 9.9, 2.6, 1.6), (54.9, 5.9, 9.7, 1.8, 1.3), (57.6, 5.6, 12.2, 2.6, 1.7), (59.9, 5.9, 12.0, 2.0, 1.4)), S.rng, "bush", 28)
    house("bath house", 61.0, 69.4, 9.0, 16.6, "plaster", (), 12.0)
    with S.part("bath house door") as p:
        for i in range(4):                                                 # sliding doors of paper and glass, light behind them
            a = 62.22 + 1.05 * i
            y = WALL - (0.05 if i in (1, 2) else 0.0)
            p.box(a, a + 1.05, y - 0.05, WALL, 11.0, 13.9, "wood_dark", skip="kb"); p.mark(rect(a + 0.09, a + 0.96, 12.0, 13.8), y - 0.05, "pane_lit"); p.mark(rect(a + 0.09, a + 0.96, 11.72, 11.92), y - 0.05, "pane_lit")
            for u in (0.38, 0.67):
                p.box(a + u - 0.02, a + u + 0.02, y - 0.07, y - 0.05, 12.0, 13.8, "wood_dark", skip="ktb")
            for v in (12.45, 12.9, 13.35):
                p.box(a + 0.09, a + 0.96, y - 0.07, y - 0.05, v - 0.02, v + 0.02, "wood_dark", skip="klr")
            p.mark(rect(a + 0.09, a + 0.96, 11.1, 11.64), y - 0.05, "wood")
        p.box(62.0, 66.7, WALL - 0.55, WALL, 11.0, 11.1, "stone", top="coping")
        for x in (62.0, 66.4):
            p.box(x, x + 0.22, WALL - 0.2, WALL + 0.1, 11, 14.1, "wood_dark", skip="k")
        p.box(61.9, 66.7, WALL - 0.24, WALL + 0.1, 13.9, 14.15, "wood_dark", skip="k")
        w = 4.2 / 3
        for i in range(3):                                                 # the long curtain with its sign
            a = 62.22 + w * i
            p.extrude([(a + 0.02, 13.88), (a + w - 0.02, 13.88), (a + w - 0.03, 12.35 + 0.06 * (i % 2)), (a + w / 2, 12.30), (a + 0.03, 12.38)], "xz", WALL - 0.36, WALL - 0.32, ("navy_edge", "banner", "navy_edge")[i])
        p.box(62.0, 66.62, WALL - 0.38, WALL - 0.30, 13.86, 13.94, "wood")
        for i in (0, 2):
            p.mark(circle(62.22 + w * (i + 0.5), 13.1, 0.26, 22), WALL - 0.36, "cloth")
        shutter(p, 67.0, 69.0, 11.0, 13.4, WALL); window(p, 62.6, 14.9, 1.5, 1.1, WALL, "pane_lit", "wood", (3, 1), "wood_top"); window(p, 65.2, 14.9, 1.5, 1.1, WALL, "pane", "wood", (3, 1), "wood_top")
        plant(p, 61.55, 4.0, 11, S.rng, 1.1); plant(p, 66.9, 4.0, 11, S.rng, 1.0)
    with S.part("bath house sign", reads=1) as p:
        word(p, "ゆ", 64.3, 13.62, 1.05, WALL - 0.36, "cloth", 0.12)
    boards(S, "bath porch", 61, 66, 15, wall=WALL)
    with S.part("bath lanterns", sun=0) as p:
        for x in (61.4, 65.6):
            lantern(p, x, 0.2, 14.62, 0.33, "lantern", 0.14)
    tiles("bath house roof", 61.0, 69.4, 16.7, 3.3, 12.6, 3.0)
    with S.part("chimney") as p:                                           # tall enough for the whole street
        p.lathe(70.6, 11.5, [(0.95, 6), (0.78, 24.0), (0.92, 24.0), (0.92, 24.5)], "brick", 24)
        for z in (10.6, 13.8, 17.0, 20.2):
            p.lathe(70.6, 11.5, [(0.96 - 0.0095 * (z - 6) + 0.03, z), (0.96 - 0.0095 * (z - 6) + 0.03, z + 0.16)], "frame", 24, caps=False)
    with S.part("chimney sign", reads=1) as p:
        word(p, "ゆ", 70.55, 22.9, 1.0, 10.55, "cloth", 0.14)
    with S.part("lanterns up the stairs", sun=0, line=0.9) as p:
        a, b, d = (50.8, 3.9, 9.6), (61.6, 3.9, 14.2), 0.75
        sag(p, a, b, d, 0.9, 24)
        for i in range(8):
            t = (i + 0.6) / 8.2
            lantern(p, a[0] + (b[0] - a[0]) * t, 3.9, a[2] + (b[2] - a[2]) * t - 4 * d * t * (1 - t), 0.24, "lantern" if i % 2 else "lantern_b", 0.10, 12)


def top():
    """The last stairs, and the view."""
    low = lambda x0, x1, h: [(x0, at(x0) - 0.5), (x1, at(x1) - 0.5), (x1, at(x1) + h), (x0, at(x0) + h)]
    with S.part("parapet") as p:                                           # it climbs with the stairs
        for x0, x1 in ((69.6, 72.0), (72.0, 78.0), (78.0, 95.0)):
            p.extrude(low(x0, x1, 0.95), "xz", 3.75, 4.2, "stone", side="stone"); p.extrude([(x0, at(x0) + 0.95), (x1, at(x1) + 0.95), (x1, at(x1) + 1.13), (x0, at(x0) + 1.13)], "xz", 3.65, 4.3, "coping", front="stone", side="coping")
        for x in (72.0, 78.0, 83.4):
            z = at(x)
            p.box(x - 0.34, x + 0.34, 3.6, 4.35, z - 0.4, z + 1.5, "stone"); p.box(x - 0.42, x + 0.42, 3.52, 4.43, z + 1.5, z + 1.7, "coping", front="stone")
        p.drip(74.6, at(74.6) + 0.95, 3.75, 0.8, "stone_drip"); p.drip(80.6, 15.95, 3.75, 0.7, "stone_drip")
    gantry(S, "look-out", 69, 74, 18, 11, (), back=1.5)
    with S.part("look-out legs") as p:
        for x in (69.6, 73.4):
            z = tread(x)
            p.box(x - 0.12, x + 0.12, 1.08, 1.32, z, 17.62, "deck"); p.box(x - 0.26, x + 0.26, 0.95, 1.45, z, z + 0.1, "deck")
        for z in (13.4, 15.4):
            p.box(69.6, 73.4, 1.14, 1.26, z, z + 0.1, "deck")
        p.tube([(69.6, 1.2, 13.5), (73.4, 1.2, 15.4)], 0.035, "deck", 6); p.tube([(69.6, 1.2, 15.4), (73.4, 1.2, 13.5)], 0.035, "deck", 6)
    with S.part("fire bell") as p:                                         # it hangs in the look-out
        p.lathe(71.5, 0.95, [(0.36, 16.35), (0.30, 16.5), (0.26, 16.95), (0.12, 17.15), (0.04, 17.2)], "ring_side", 18); p.box(71.47, 71.53, 0.92, 0.98, 17.2, 17.62, "frame")
    with S.part("telescope") as p:
        x, y, z = 80.2, 3.0, 15
        p.lathe(x, y, [(0.28, z), (0.28, z + 0.08), (0.09, z + 0.14), (0.09, z + 1.1)], "vend_b", 14); p.box(x - 0.22, x + 0.22, y - 0.2, y + 0.2, z + 1.1, z + 1.42, "vend_b")
        p.cyl((x - 0.28, y - 0.36, z + 1.48), (x + 0.24, y + 0.55, z + 1.66), 0.17, "vend_b", 16, cap="frame"); p.mark(rect(x - 0.07, x + 0.07, z + 1.16, z + 1.3), y - 0.2, "vend_a")
    with S.part("bench on top") as p:
        p.box(81.2, 83.0, 2.9, 3.5, 15.44, 15.56, "wood_top"); p.box(81.35, 81.5, 2.95, 3.45, 15, 15.44, "stone"); p.box(82.7, 82.85, 2.95, 3.45, 15, 15.44, "stone")
    with S.part("lamp post") as p:
        x, y = 78.9, 3.4
        p.lathe(x, y, [(0.20, 15), (0.20, 15.2), (0.09, 15.3), (0.07, 18.9)], "frame", 12); p.tube(bend([(x, y, 18.8), (x, y, 19.5), (x + 0.9, y, 19.5)], 0.4), 0.05, "frame", 8)
        p.lathe(x + 0.9, y, [(0.30, 19.16), (0.12, 19.42), (0.05, 19.5)], "frame", 14)
    with S.part("lamp light", sun=0) as p:
        p.lathe(79.8, 3.4, [(0.10, 18.94), (0.2, 19.02), (0.22, 19.16)], "lamp", 14)
    with S.part("old pine") as p:
        p.tube(bend([(76.4, 5.4, 11.5), (76.0, 5.4, 15.4), (77.4, 5.2, 18.0), (76.8, 5.1, 20.6)], 1.4), 0.30, "trunk", 12, r2=0.10)
        for q in ([(76.6, 5.3, 16.8), (74.8, 5.1, 17.9), (73.4, 5.0, 18.2)], [(77.3, 5.2, 18.0), (79.2, 5.0, 19.0), (80.6, 4.9, 19.2)], [(77.0, 5.1, 19.4), (75.6, 5.0, 20.4)]):
            p.tube(q, 0.12, "trunk", 8, r2=0.035)
    with S.part("needles", line=0.6) as p:
        leaves(p, ((73.7, 4.7, 18.7, 3.4, 0.9), (80.4, 4.6, 19.7, 3.6, 0.95), (75.7, 4.7, 20.8, 3.2, 0.95), (77.6, 4.6, 21.5, 3.4, 1.0), (77.2, 4.9, 19.5, 2.4, 0.8)), S.rng, "bush", 40)


# ------------------------------------------------------------ behind the street
TRACK = lambda x: 5.4 + 0.215 * x                                          # the cable railway climbs faster than the street


def railway():
    with S.part("railway", fog=0.04) as p:
        a, b = -30, 118
        q = lambda u, v: [(a, TRACK(a) + u), (b, TRACK(b) + u), (b, TRACK(b) + v), (a, TRACK(a) + v)]
        p.extrude(q(-1.0, 0.0), "xz", 12.4, 15.2, "stone", side="stone", sides=["navy", "stone", "coping", "stone"]); p.extrude(q(-0.28, 0.16), "xz", 12.2, 12.5, "stone", side="coping")
        for y in (13.2, 14.3):
            p.extrude(q(0.0, 0.18), "xz", y, y + 0.1, "frame")
        for i in range(round((b - a) / 3.4)):                              # posts of its railing, and the cable between the rails
            x = a + 3.4 * i
            p.box(x - 0.05, x + 0.05, 12.25, 12.35, TRACK(x), TRACK(x) + 1.0, "rail", skip="kb")
        p.tube([(a, 12.3, TRACK(a) + 1.0), (b, 12.3, TRACK(b) + 1.0)], 0.05, "rail", 6); p.tube([(a, 12.3, TRACK(a) + 0.55), (b, 12.3, TRACK(b) + 0.55)], 0.035, "rail", 6)
    with S.part("railway piers", fog=0.04) as p:
        for x in range(-26, 118, 9):
            z = TRACK(x) - 1.0
            p.box(x - 0.7, x + 0.7, 12.8, 14.8, z - 30, z - 1.4, "stone")
            p.extrude([(x - 0.7, z - 1.9), (x + 0.7, z - 1.9), (x + 1.9, z - 0.1 + 0.215 * 1.9), (x - 1.9, z - 0.1 - 0.215 * 1.9)], "xz", 12.7, 14.9, "stone")
            p.drip(x - 0.35, z - 1.4, 12.8, 2.0, "stone_drip", 0.05); p.drip(x + 0.4, z - 1.4, 12.8, 1.2, "stone_drip", 0.05)


def car():
    """It climbs to the top, waits, and comes down again."""
    x0, dx = 9.0, 58.0
    with S.part("cable car", fog=0.02, ride=(dx, 0.215 * dx, 34.0)) as p:
        y0, y1, k = 12.55, 14.95, 0.215
        body = []
        for i in range(3):                                                 # three rooms, one above the other like a stair
            a = x0 + 2.9 * i
            z = TRACK(a) + 0.42 + 0.30
            p.box(a, a + 2.8, y0, y1, z, z + 0.95, "banner"); p.box(a, a + 2.8, y0, y1, z + 0.95, z + 2.05, "train", front="window"); p.box(a, a + 2.8, y0, y1, z + 2.05, z + 2.45, "train")
            p.box(a - 0.05, a + 2.85, y0 - 0.08, y1 + 0.08, z + 2.45, z + 2.6, "train_roof")
            for u in (a, a + 0.86, a + 1.76, a + 2.68):
                p.box(u, u + 0.12, y0 - 0.02, y0, z + 0.95, z + 2.05, "train")
            p.box(a, a + 2.8, y0 - 0.02, y0, z + 0.90, z + 1.02, "cloth", skip="k"); p.box(a, a + 2.8, y0 - 0.02, y0, z + 0.28, z + 0.40, "cloth", skip="k")
            for u, h in ((a + 0.55, 0.62), (a + 2.1, 0.7)) if i != 1 else ((a + 1.25, 0.66),):           # passengers
                p.mark(circle(u, z + 0.95 + h, 0.15, 14), y0, "sign_ink", 0.012); p.mark([(u - 0.24, z + 0.95), (u + 0.24, z + 0.95), (u + 0.2, z + 0.8 + h), (u - 0.2, z + 0.8 + h)], y0, "sign_ink", 0.012)
            body.append((a, z))
        a, b = x0 - 0.1, x0 + 8.7                                          # its frame lies along the track
        p.extrude([(a, TRACK(a) + 0.34), (b, TRACK(b) + 0.34), (b, TRACK(b) + 0.34 + 0.55), (a, TRACK(a) + 0.34 + 0.55)], "xz", y0 + 0.1, y1 - 0.1, "frame")
        for u in (x0 + 0.9, x0 + 2.0, x0 + 6.6, x0 + 7.7):
            p.cyl((u, y0 + 0.2, TRACK(u) + 0.40), (u, y0 + 0.5, TRACK(u) + 0.40), 0.24, "frame", 16)


def town():
    """The hill with its houses. It is high on the left and falls away on the right, so the view opens on top."""
    r = random.Random(8)
    ridge = lambda x: 21 - 0.0016 * (x - 24) ** 2 - (max(0, x - 58) * 0.42)
    with S.part("houses on the hill", fog=0.10, line=0.8) as p:
        x = -34
        while x < 74:
            w = r.uniform(6.0, 8.6)
            z = min(TRACK(x + w / 2) + r.uniform(1.6, 3.4), ridge(x + w / 2) + 3)
            far_house(p, r, x, 18 + r.uniform(0, 1.5), z, w, 5, 6.5, 24, r.choice(("plaster", "plaster", "wall", "brick")))
            x += w + r.uniform(0.6, 1.8)
    with S.part("green between the houses", fog=0.12, line=0.55, cast=0) as p:
        slope(p, r, [(-60, 15), (-30, 14), (-10, 12), (10, 12), (24, 14), (40, 17), (56, 18.5), (70, 17.5), (82, 13.0), (96, 8), (120, 1), (150, -8)], 27, "hill_tree", 1.3)
    with S.part("houses higher up", fog=0.24, line=0.7, cast=0) as p:
        for row, (deep, up) in enumerate(((31, 0.0), (38, 3.4))):
            x = -50 + 5 * row
            while x < 78 - 4 * row:
                w = r.uniform(6.5, 9.5)
                far_house(p, r, x, deep + r.uniform(0, 2), ridge(x + w / 2) - 2.0 + up + r.uniform(-0.8, 0.8), w, 5, 7, 24, r.choice(("plaster", "wall", "plaster")))
                x += w + r.uniform(0.4, 3.0)
    with S.part("top of the hill", line=0.45, cast=0, sun=0) as p:
        slope(p, r, [(-90, 27), (-50, 25), (-20, 25.5), (0, 24.5), (18, 26.5), (34, 27.5), (48, 26.0), (60, 22.5), (72, 16.5), (84, 10.0), (100, 3), (126, -5), (160, -14)], 47, "hill_a", 2.0)
        slope(p, r, [(40, 14), (60, 13), (76, 11), (90, 8.5), (104, 9.5), (122, 6.5), (146, 8.0), (176, 4), (210, 2)], 78, "hill_b", 3.0)
    with S.part("houses in the valley", fog=0.42, line=0.5, cast=0) as p:
        for i in range(26):
            x = 70 + 4.6 * i + r.uniform(-1.5, 1.5)
            far_house(p, r, x, 54 + r.uniform(0, 8), 3.0 - 0.10 * (x - 70) + r.uniform(-2.5, 3.2), r.uniform(7, 11), 5, 7, 24, r.choice(("plaster", "wall", "brick")))
    mist(S, r, 58, 230, ((70, 1.5, 7.0, "mist_c"),))


def wires():
    with S.part("poles") as p:                                             # wooden poles, their wires climb along
        for x, y in ((16.05, 3.95), (41.6, 4.1), (68.95, 4.05)):
            z = tread(x)
            p.box(x - 0.11, x + 0.11, y - 0.11, y + 0.11, z, z + 9.0, "wood_dark")
            for h, w in ((8.5, 1.0), (7.9, 0.8)):
                p.box(x - w, x + w, y - 0.06, y + 0.06, z + h, z + h + 0.12, "wood_dark")
                for u in (-w + 0.12, w - 0.12):
                    p.lathe(x + u, y, [(0.07, z + h + 0.12), (0.07, z + h + 0.28), (0.03, z + h + 0.34)], "coping", 8)
            p.cyl((x + 0.3, y - 0.1, z + 6.6), (x + 0.3, y - 0.1, z + 7.4), 0.24, "unit", 14)
    with S.part("wires", line=0.9) as p:
        ends = [(-7, 3.95, 8.2), (16.05, 3.95, tread(16.05) + 8.8), (41.6, 4.1, tread(41.6) + 8.8), (68.95, 4.05, tread(68.95) + 8.8), (92, 4.05, 24.4)]
        for a, b in zip(ends, ends[1:]):
            for u, h in ((-0.88, 0.0), (0.88, 0.0), (0.68, -0.6)):
                sag(p, (a[0] + u, a[1], a[2] + h), (b[0] + u, b[1], b[2] + h), 1.0, 0.9, 24)
        for a, b, d in (((9.2, 4.3, 5.6), (16.0, 3.95, 11.0), 0.5), ((24.7, 4.4, 10.4), (31.4, 4.3, 12.4), 0.4)):
            sag(p, a, b, d, 0.8, 14)


street(); bridge(); hill(); shop(); garden(); laundrette(); wooden_house(); square(); canal(); bath_house(); top(); railway(); car(); town(); wires()

if __name__ == "__main__":
    S.save()
