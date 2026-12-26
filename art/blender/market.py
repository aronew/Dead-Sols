"""The market: a street under the railway. Open shops, neon, a food cart, and a steel ceiling that keeps the rain out.
REBUILD=1 art/place.sh market

Its grid is game/rooms/market_01.json. x and height are the cells of the room, height 0 is the floor of the door on the left.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import ac, canopy, crate, door, gantry, lantern, laundry, neon, plant, poster, sag, shutter, stroke, window, windows, word
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("market", seed=59, palette="station")
S.wide(64)
S.mirror(-4, 68, -1, 14, deep=4.6)
S.doors(0, 64, 3)
S.dry(-2, 66, 11, -1.45, 12, leaks=26, edge=((-4, -1.78, 10.3), (68, -1.78, 10.3)))
S.says["drops"] = 0                                                       # no rain falls on this floor
WALL, TOP, ROOF = 4.6, 11.0, 7.4                                           # the shop fronts, the ceiling, how high the shops are
DOOR = (2.25, 61.75)                                                       # here the thick walls at both ends begin
FLIGHTS = (S.floor(-9, 18, 6), S.floor(42, 73, 6))                         # the street with the stairs in it: up to the stage, up to the next door
BLOCKS = ((-9, 28.0), (35.6, 73))                                          # houses, with the alley between them


def street():
    with S.part("street", floor=1) as p:
        p.slab([(-9, 1.7), (18.2, 1.7), (18.2, 5.0), (-9, 5.0)], 0, 0.82, top="asphalt"); p.ground(FLIGHTS[0], -1.5, 1.7, low=-0.82, top="asphalt", step="floor")
        p.slab([(26.8, -1.5), (42.0, -1.5), (42.0, 5.0), (26.8, 5.0)], 0, 0.82, top="asphalt"); p.ground(FLIGHTS[1], -1.5, 5.0)
        p.box(27.4, 36.2, 5.0, 44, -0.4, 0.0, "edge", top="asphalt", skip="f")
        for x0, x1 in ((-8, 13.4), (27.4, 41.4)):
            p.chips(x0, x1, -RIM, -1.5, "edge")
        for x in range(-6, 41, 5):                                         # a worn line along the kerb
            if not 11 < x < 27:
                p.poly([(x, 3.30, 0.005), (x + 2.6, 3.30, 0.005), (x + 2.6, 3.46, 0.005), (x, 3.46, 0.005)], "street_line")
        for x, y in ((14.6, 1.7), (40.4, 1.9)):
            for r in (0.62, 0.5):
                p.wire([(x + r * math.cos(math.tau * i / 28), y + 0.9 * r * math.sin(math.tau * i / 28), 0.006) for i in range(29)], 0.6)
        for q in ([(3.0, 0.2), (4.1, 0.9), (4.4, 1.9)], [(33.0, -0.6), (32.0, 0.5), (32.4, 1.3)]):
            p.wire([(a, b, 0.006) for a, b in q], 0.45)
        # the loading stage in front of the arcade, a short flight up to it
        p.slab([(18, -1.5), (27, -1.5), (27, 5.0), (18, 5.0)], 2, 0.5)
        p.stripes(18.3, 21.4, 1.54, 1.88, -1.5, "hazard", 6, 0.4); p.stripes(48.25, 50.0, 2.42, 2.9, -1.5, "hazard", 3, 0.5)
        p.chips(22, 26.6, 2 - RIM, -1.5, "edge"); p.chips(51, 72, 3 - RIM, -1.5, "edge")
        for x in (21, 24):
            p.wire([(x, -1.42, 2.004), (x, 4.9, 2.004)], 0.35)
        for x in range(51, 72, 4):
            p.wire([(x + 0.5, -1.42, 3.004), (x + 0.5, 4.9, 3.004)], 0.35)
        p.wire([(48.2, 0.95, 3.004), (72, 0.95, 3.004)], 0.45); p.wire([(18.2, 0.95, 2.004), (26.9, 0.95, 2.004)], 0.45)
    with S.part("below") as p:
        p.box(-9, 73, -1.05, 4, -14, -0.82, "under")
        p.box(18.1, 26.9, -1.3, 4.6, -0.9, 1.5, "wall"); p.below(FLIGHTS[1], -1.3, 4.6, -0.9, "wall")
        for x in range(-8, 72, 6):
            p.box(x, x + 1.05, -1.3, -1.05, -14, -0.82, "under")
        for _ in range(20):
            p.drip(S.rng.uniform(-6, 70), -0.82, -1.05, S.rng.uniform(0.4, 1.6), "under_drip")
        for x, h in ((19.4, 0.7), (23.6, 1.0), (26.0, 0.6)):
            p.drip(x, 1.5, -1.3, h, "wall_drip")
        for x, h in ((50.8, 1.2), (55.2, 0.8), (55.35, 1.6)):
            p.drip(x, 2.4, -1.3, h, "wall_drip")
        fish(p, 56.4, 0.9, 4.6, -1.3, "stripe"); fish(p, 60.9, 0.1, 2.2, -1.3, "stripe")      # somebody has painted two carp
        for q in ([(53.6, 0.3), (52.9, 0.75), (52.6, 0.35)], [(53.9, 1.5), (53.1, 1.75), (52.5, 1.5)]):
            stroke(p, q, 0.07, -1.3, "stripe")
        for i in range(4):
            stroke(p, [(55.4 + 0.62 * i, 0.60), (55.62 + 0.62 * i, 0.92), (55.4 + 0.62 * i, 1.22)], 0.06, -1.3, "wall_flake")
        p.mark(p.blot(55.9, 1.35, 0.5, 0.35, 16), -1.3, "wall", 0.02); p.mark(p.blot(57.3, 0.6, 0.4, 0.3, 16), -1.3, "wall", 0.02)
        poster(p, 49.4, 0.5, 0.8, 1.15, -1.3, S.rng); poster(p, 50.35, 0.42, 0.75, 1.1, -1.3, S.rng)
        p.box(24.2, 25.8, -1.36, -1.3, 0.35, 1.15, "vent")
        for i in range(1, 5):
            p.wire([(24.2, -1.37, 0.35 + 0.16 * i), (25.8, -1.37, 0.35 + 0.16 * i)], 0.5)


def viaduct():
    """The railway overhead: columns, steel beams, lamps."""
    with S.part("ceiling") as p:
        p.box(-9, 73, -1.5, 12, TOP, TOP + 0.4, "fascia", bottom="ceil")
        p.box(-9, 73, -1.62, -1.2, TOP - 0.62, TOP + 5.0, "fascia", bottom="ceil")      # the edge beam
        for z0, z1, y1 in ((TOP - 0.72, TOP - 0.58, -1.1), (TOP + 1.2, TOP + 1.36, -1.62)):      # its flanges: from wall to wall, with a clean end at each. Further out they would shine through the thick wall
            p.box(DOOR[0], DOOR[1], -1.68, y1, z0, z1, "frame")
        for x in range(-8, 73, 3):
            p.box(x, x + 0.14, -1.70, -1.62, TOP - 0.58, TOP + 1.2, "frame")
        p.bolts([(x + 0.35 + 0.6 * i, TOP - 0.28) for x in range(-8, 71, 3) for i in range(4)], -1.62, 0.05, 0.4)
        for y in (1.6, 5.4, 9.2):
            p.box(-9, 73, y, y + 0.42, TOP - 0.75, TOP, "fascia", bottom="ceil")
        for x in range(-8, 73, 4):
            p.box(x, x + 0.36, -1.2, 12, TOP - 0.45, TOP, "fascia", bottom="ceil")
    with S.part("columns") as p:
        for i, x in enumerate((3.6, 12.7, 36.4, 51.6)):
            z = 3 if x > 48 else 0
            p.box(x - 0.75, x + 0.75, 2.0, 3.6, z, 8.6, "stone")
            p.extrude([(x - 0.75, 8.2), (x + 0.75, 8.2), (x + 2.3, TOP - 0.75), (x - 2.3, TOP - 0.75)], "xz", 1.9, 3.7, "stone")
            p.box(x - 0.86, x + 0.86, 1.9, 3.7, z, z + 0.34, "stone")
            p.mark(rect(x - 0.75, x + 0.75, z + 1.5, z + 1.9), 2.0, "stripe"); p.mark(p.blot(x + 0.3, z + 1.62, 0.5, 0.3, 14), 2.0, "stone", 0.008)
            p.drip(x - 0.45, 8.2, 2.0, 1.6, "stone_drip"); p.drip(x + 0.38, 8.2, 2.0, 0.9, "stone_drip")
            p.crack(x + 0.2, z + 5.0, 2.0, 0.8)
            poster(p, x - 0.42, z + 2.25, 0.78, 1.15, 2.0, S.rng)
            p.tube(bend([(x + 0.95, 2.6, z), (x + 0.95, 2.6, 8.0), (x + 2.3, 2.6, TOP - 1.1), (x + 5.3, 2.6, TOP - 1.1), (x + 5.3, 2.6, TOP)], 0.4), 0.10, "pipe", 8)      # up into the ceiling
    with S.part("pipes under the ceiling") as p:
        for y, z, r, m in ((0.4, TOP - 0.98, 0.17, "pipe"), (0.9, TOP - 0.94, 0.12, "stripe"), (6.6, TOP - 1.1, 0.24, "pipe")):
            ends = DOOR if y < 1.3 else (-9, 73)
            p.tube([(ends[0], y, z), (ends[1], y, z)], r, m, 10)
            for x in [q for q in range(-6, 73, 7) if ends[0] + 1 < q < ends[1] - 1] + ([DOOR[0], DOOR[1] - 0.2] if y < 1.3 else []):      # and a collar where one goes into the thick wall
                p.cyl((x, y, z), (x + 0.2, y, z), r + 0.07, "flange", 10)
    with S.part("lamps", sun=0) as p:
        for x in (7.0, 14.5, 25.5, 31.8, 41.0, 47.2, 57.0):
            p.box(x - 0.04, x + 0.04, 1.2, 1.28, TOP - 1.7, TOP - 0.4, "frame")
            p.box(x - 0.9, x + 0.9, 1.08, 1.4, TOP - 1.86, TOP - 1.7, "frame", bottom="lamp"); p.box(x - 0.8, x + 0.8, 1.12, 1.36, TOP - 1.94, TOP - 1.86, "lamp")


def front(name, x0, x1, holes, mat, foot=0.0, top=ROOF):
    """A shop front with openings in it."""
    with S.part(name) as p:
        loops = [[(x0, foot), (x1, foot), (x1, top), (x0, top)]] + [rect(a, b, max(c, foot + 0.0001), d) for a, b, c, d in holes]
        p.extrude(loops, "xz", WALL, WALL + 0.4, mat, side=mat)
        p.box(x0 - 0.05, x1 + 0.05, WALL - 0.16, WALL + 0.4, top, top + 0.24, "stone")
        p.box(x0, x1, WALL - 0.07, WALL, foot + 3.35, foot + 3.55, "stone", skip="k")
        for _ in range(3):
            p.drip(S.rng.uniform(x0 + 0.4, x1 - 0.4), top, WALL, S.rng.uniform(0.6, 1.7), mat + "_drip")


def room(name, x0, x1, z0, z1, back=7.6, mats=("warm", "warm_dark", "warm_floor", "warm_deep")):
    """The inside of a shop, always lit."""
    with S.part(name, sun=0, line=0.8) as p:
        p.box(x0 - 0.3, x1 + 0.3, back, back + 0.2, z0, z1 + 0.3, mats[0]); p.box(x0 - 0.3, x0, WALL + 0.4, back, z0, z1 + 0.3, mats[1]); p.box(x1, x1 + 0.3, WALL + 0.4, back, z0, z1 + 0.3, mats[1])
        p.box(x0 - 0.3, x1 + 0.3, WALL, back, z0 - 0.02, z0 + 0.012, mats[2]); p.box(x0 - 0.3, x1 + 0.3, WALL + 0.4, back, z1, z1 + 0.2, mats[3])


def head(p, x, y, z, k=1.0, mat="bone"):
    """The head of a machine on a shelf."""
    p.lathe(x, y, [(0.09 * k, z), (0.10 * k, z + 0.06 * k), (0.17 * k, z + 0.10 * k), (0.21 * k, z + 0.24 * k), (0.18 * k, z + 0.38 * k), (0.08 * k, z + 0.45 * k), (0.01, z + 0.46 * k)], mat, 18)
    for s in (-1, 1):
        p.mark(circle(x + 0.075 * k * s, z + 0.23 * k, 0.045 * k, 12), y - 0.215 * k, "frame")


def limb(p, x, y, z, k=1.0, bent=0.16, mat="bone"):
    """An arm of a machine on a hook."""
    p.cyl((x, y, z + 0.22 * k), (x, y, z), 0.02, "frame", 5); p.cyl((x, y - 0.08 * k, z - 0.05 * k), (x, y + 0.08 * k, z - 0.05 * k), 0.11 * k, mat, 14)
    q = (x + bent * k, z - 0.68 * k)
    p.cyl((x, y, z - 0.12 * k), (q[0], y, q[1]), 0.065 * k, mat, 10); p.cyl((q[0], y - 0.08 * k, q[1]), (q[0], y + 0.08 * k, q[1]), 0.085 * k, "frame", 12)
    e = (q[0] - bent * 0.5 * k, q[1] - 0.6 * k)
    p.cyl((q[0], y, q[1] - 0.06 * k), (e[0], y, e[1]), 0.055 * k, mat, 10)
    for i in (-1, 0, 1):
        p.cyl((e[0], y, e[1]), (e[0] + 0.05 * i * k, y, e[1] - 0.2 * k), 0.017 * k, mat, 6)


def repair_shop():
    x0, x1 = 5.0, 12.2
    front("repair shop front", -9, 12.8, ((x0, x1, 0, 2.95),), "brick")
    room("repair shop", x0, x1, 0, 2.95)
    with S.part("repair shop things", sun=0, line=0.8) as p:
        for z in (1.45, 2.15):
            p.box(x0 + 0.3, x1 - 0.3, 7.2, 7.6, z, z + 0.07, "warm_dark")
            x = x0 + 0.55
            while x < x1 - 0.7:
                w, h = S.rng.uniform(0.18, 0.42), S.rng.uniform(0.18, 0.42)
                p.box(x, x + w, 7.22, 7.5, z + 0.07, z + 0.07 + h, S.rng.choice(("vend_a", "vend_b", "stripe", "warm_dark", "warm_glare", "unit")), skip="kb")
                x += w + S.rng.uniform(0.08, 0.34)
        for x, k in ((6.2, 1.0), (7.0, 0.9), (10.9, 1.05)):
            limb(p, x, 5.6, 2.75, k, 0.16 if x < 10 else -0.16)
        p.box(8.0, 9.7, 5.55, 6.4, 0.86, 0.96, "wood_top"); p.box(8.1, 8.25, 5.6, 6.3, 0, 0.86, "wood"); p.box(9.45, 9.6, 5.6, 6.3, 0, 0.86, "wood")   # the bench, somebody half finished
        p.extrude([(8.45, 0.96), (9.1, 0.96), (9.2, 1.55), (9.06, 1.72), (8.5, 1.72), (8.36, 1.55)], "xz", 5.75, 6.15, "bone"); p.cyl((8.78, 5.95, 1.72), (8.78, 5.95, 1.86), 0.07, "frame", 10)
        head(p, 8.78, 5.95, 1.84, 0.95); p.mark(rounded(8.62, 8.94, 1.2, 1.48, 0.06, 3), 5.75, "stripe")
        head(p, 10.0, 6.0, 0.0, 1.1); head(p, 5.6, 5.9, 0.0, 1.0)
    canopy(S, "repair shop awning", 6, 12, 3, "cloth_b", "cloth", wall=WALL)
    with S.part("repair shop outside") as p:
        shutter(p, -1.6, 1.8, 0, 2.7, WALL); poster(p, 2.5, 1.1, 0.9, 1.3, WALL, S.rng)
        crate(p, 3.9, 3.9, 0, 0.8, 0.62, 0.7, "cloth_b")
        windows(p, S, (-1.2, 1.6, 4.4, 7.2, 10.0), (4.3,), 1.7, 1.7, WALL, 0.5, 0.0)
        for x in (3.5, 9.1):
            ac(p, x, WALL, 3.75)
    with S.part("gear sign") as p:                                        # a glowing cog
        c, y = (2.2, 5.3), 3.45
        q = [(c[0] + (0.86 if i % 4 in (1, 2) else 0.66) * math.cos(math.tau * i / 40), c[1] + (0.86 if i % 4 in (1, 2) else 0.66) * math.sin(math.tau * i / 40)) for i in range(40)]
        p.cyl((c[0], y, c[1]), (c[0], y + 0.25, c[1]), 1.05, "neon_box", 32); p.box(c[0] - 0.06, c[0] + 0.06, y + 0.1, WALL, c[1] - 0.06, c[1] + 0.06, "frame")
        n = circle(*c, 0.34, 40)
        for i in range(40):
            j = (i + 1) % 40
            p.mark([q[i], q[j], (c[0] + (q[j][0] - c[0]) * 0.86, c[1] + (q[j][1] - c[1]) * 0.86), (c[0] + (q[i][0] - c[0]) * 0.86, c[1] + (q[i][1] - c[1]) * 0.86)], y, "neon_c")
            p.mark([n[i], n[j], (c[0] + (n[j][0] - c[0]) * 0.72, c[1] + (n[j][1] - c[1]) * 0.72), (c[0] + (n[i][0] - c[0]) * 0.72, c[1] + (n[i][1] - c[1]) * 0.72)], y, "neon_c")


def fish(p, x, z, k, y, mat, way=1):
    q = [(-0.5, 0), (-0.3, 0.16), (0.05, 0.2), (0.3, 0.1), (0.52, 0.24), (0.46, 0), (0.52, -0.2), (0.3, -0.08), (0.05, -0.17), (-0.3, -0.13)]
    p.mark([(x + way * a * k, z + b * k) for a, b in q], y, mat, 0.012)
    p.mark(circle(x - way * 0.33 * k, z + 0.03 * k, 0.035 * k, 8), y, "sign_ink", 0.02)


def fish_shop():
    front("fish shop front", 12.8, 18.4, ((13.4, 17.8, 0.0, 2.75),), "wall")
    room("fish shop", 13.4, 17.8, 0, 2.75, 6.6, ("lab_win_dark", "lab_frame", "lab_floor", "lab_frame"))
    with S.part("fish tanks", sun=0, line=0.85) as p:
        for r, z in enumerate((0.25, 1.42)):
            for c in range(3):
                x = 13.6 + 1.38 * c
                p.box(x, x + 1.28, 4.75, 5.7, z, z + 1.02, "lab_win", top="crt"); p.box(x - 0.03, x + 1.31, 4.70, 5.75, z - 0.10, z, "frame"); p.box(x - 0.03, x + 1.31, 4.70, 5.75, z + 1.02, z + 1.1, "frame")
                p.mark(rect(x + 0.05, x + 1.23, z + 0.03, z + 0.16), 4.75, "bush_dark" if (r + c) % 2 else "pot", 0.008)
                for _ in range(3):
                    fish(p, x + S.rng.uniform(0.34, 0.92), z + S.rng.uniform(0.34, 0.84), S.rng.uniform(0.24, 0.42), 4.75, S.rng.choice(("neon_c", "banner", "bone", "neon_c")), S.rng.choice((-1, 1)))
                p.mark([(x + 0.12, z + 0.95), (x + 0.3, z + 0.95), (x + 0.16, z + 0.5), (x + 0.06, z + 0.5)], 4.75, "lab_win_light", 0.03)
    with S.part("fish shop outside") as p:
        for x, z, m in ((13.3, 0, "cloth_b"), (14.3, 0, "unit"), (16.9, 0, "cloth_b")):
            p.box(x, x + 0.86, 3.6, 4.3, z, z + 0.42, m, top="lab_win")
            for i in range(2):
                fish(p, x + 0.26 + 0.34 * i, z + 0.2, 0.3, 3.6, "bone", 1)
        window(p, 13.6, 4.4, 1.6, 1.6, WALL, "pane", bars=(2, 1), blind=0.5); window(p, 16.0, 4.4, 1.6, 1.6, WALL, "pane_lit", bars=(2, 1))
        for i in range(5):                                                 # a short curtain in the door
            a = 13.42 + 0.876 * i
            p.extrude([(a, 2.75), (a + 0.84, 2.75), (a + 0.82, 2.28 + 0.05 * (i % 2)), (a + 0.03, 2.3)], "xz", WALL - 0.02, WALL + 0.02, "cloth_b")
            fish(p, a + 0.42, 2.52, 0.4, WALL - 0.02, "cloth", 1)
    neon(S, "fish sign", "サカナ", 15.4, 0.95, 5.75, 0.62, "neon_a")
    with S.part("fish sign rods") as p:
        for x in (15.1, 15.7):
            p.box(x - 0.03, x + 0.03, 1.08, 1.14, 5.75, 5.95, "frame")


def arcade_hall():
    """Up on the loading stage: machines that blink all night."""
    x0, x1 = 19.4, 25.8
    front("arcade front", 18.4, 28.0, ((x0, x1, 2.0, 4.75),), "navy", 2.0)
    room("arcade", x0, x1, 2, 4.75, 7.8, ("warm_deep", "warm_dark", "warm_floor", "warm_dark"))
    with S.part("machines", sun=0, line=0.85) as p:
        for i in range(5):
            x, y, m = 19.75 + 1.22 * i, 5.5, ("stripe", "cloth_b", "vend_a", "stripe", "cloth_b")[i]
            p.extrude([(y + 0.1, 2), (y + 0.1, 2.82), (y - 0.16, 2.9), (y - 0.16, 3.0), (y + 0.14, 3.06), (y + 0.24, 3.75), (y + 0.02, 3.86), (y + 0.02, 4.12), (y + 0.9, 4.12), (y + 0.9, 2)], "yz", x, x + 0.92, "neon_box", side=m)
            p.mark(rect(x + 0.1, x + 0.82, 3.90, 4.08), y + 0.02, "vend_glow", 0.01)
            p.mark(rounded(x + 0.13, x + 0.79, 3.12, 3.68, 0.07, 3), y + 0.13, ("crt_glow", "neon_c", "crt_glow", "neon_b", "crt_glow")[i], 0.03)
            for k in range(3):
                p.mark(rect(x + 0.22 + 0.17 * k, x + 0.31 + 0.17 * k, 3.2 + 0.1 * ((i + k) % 3), 3.32 + 0.1 * ((i + k) % 3)), y + 0.13, "crt_dark", 0.045)
            for k in range(3):
                p.cyl((x + 0.24 + 0.22 * k, y - 0.06, 3.0), (x + 0.24 + 0.22 * k, y - 0.06, 3.07), 0.045, ("neon_b", "neon_c", "neon_a")[k], 8)
        for i in (0, 2, 3):                                                # stools
            x = 20.2 + 1.22 * i
            p.cyl((x, 4.95, 2), (x, 4.95, 2.5), 0.05, "frame", 8); p.cyl((x, 4.95, 2.5), (x, 4.95, 2.6), 0.23, "vend", 16)
    with S.part("lights over the arcade", sun=0) as p:
        p.box(x0 - 0.3, x1 + 0.3, WALL - 0.42, WALL, 4.85, 5.65, "neon_box")
        for z in (4.93, 5.57):
            for i in range(17):
                p.cyl((x0 - 0.08 + 0.41 * i, WALL - 0.47, z), (x0 - 0.08 + 0.41 * i, WALL - 0.42, z), 0.065, "neon_c" if i % 2 else "lamp", 8)
        for i in range(3):                                                 # little invaders
            u, z, k = 20.6 + 2.0 * i, 5.0, 0.075
            for r, row in enumerate(("0100010", "0111110", "1101011", "1111111", "0100010")):
                for c, b in enumerate(row):
                    if b == "1":
                        p.mark(rect(u + c * k, u + (c + 1) * k, z + (4 - r) * k + 0.03, z + (5 - r) * k + 0.03), WALL - 0.42, ("neon_a", "neon_b", "neon_a")[i])
    neon(S, "game sign", "ゲーム", 26.9, 1.9, 8.9, 1.0, "neon_b")
    with S.part("game sign rods") as p:
        for x in (26.5, 27.3):
            p.box(x - 0.04, x + 0.04, 2.0, 2.08, 8.9, TOP - 0.4, "frame")
    with S.part("arcade outside") as p:
        window(p, 19.4, 5.95, 2.2, 1.1, WALL, "pane_dim", bars=(3, 1), sill="stone"); window(p, 23.0, 5.95, 2.2, 1.1, WALL, "pane", bars=(3, 1), sill="stone")
        crate(p, 18.3, 3.2, 2, 0.85, 0.66); crate(p, 18.35, 3.25, 2.66, 0.7, 0.5, 0.6, "cloth_c")
        p.lathe(26.7, 3.7, [(0.30, 2), (0.36, 2.5), (0.36, 2.95)], "unit", 16)


def alley():
    """A side street that runs off towards the towers."""
    r = random.Random(3)
    with S.part("alley houses") as p:
        p.box(12, 28.0, 8.2, 12.5, 0, ROOF, "brick"); p.box(35.6, 60, 8.2, 12.5, 0, ROOF, "plaster")
        p.box(27.6, 28.0, WALL + 0.4, 8.2, 0, ROOF, "brick"); p.box(35.6, 36.0, WALL + 0.4, 8.2, 0, ROOF, "plaster")
        for y in (6.4, 9.2):                                               # their side walls, with windows
            for x, s in ((28.0, 1), (35.6, -1)):
                for z in (1.0, 4.4):
                    p.box(x - (0.0 if s > 0 else 0.03), x + (0.03 if s > 0 else 0.0), y, y + 1.3, z, z + 1.6, "frame", right="pane_lit" if (z > 2) == (s > 0) else "pane", left="pane_lit" if z > 2 else "pane")
        p.box(27.8, 28.2, WALL + 0.4, 12.6, ROOF, ROOF + 0.24, "stone"); p.box(35.4, 35.8, WALL + 0.4, 12.6, ROOF, ROOF + 0.24, "stone")
    with S.part("alley houses further off", fog=0.14, line=0.85) as p:
        p.box(14, 27.4, 15, 25, 0, 13.4, "plaster"); p.box(36.6, 52, 15, 24, 0, 11.2, "wall"); p.box(13.8, 27.6, 14.8, 25.2, 13.4, 13.8, "stone"); p.box(36.4, 52, 14.8, 24.2, 11.2, 11.6, "stone")
        for x in (15.4, 18.0, 20.6, 23.2, 25.2):
            for z in (6.4, 9.2):
                window(p, x, z, 1.4, 1.6, 15, "pane_lit" if r.random() < 0.4 else "pane", bars=(2, 1), sill=None)
        for x in (38.0, 40.6, 43.2, 45.8, 48.4):
            for z in (5.6, 8.4):
                window(p, x, z, 1.4, 1.6, 15, "pane_lit" if r.random() < 0.4 else "pane", bars=(2, 1), sill=None)
    with S.part("alley end", fog=0.28, line=0.8) as p:
        p.box(24, 31.2, 34, 42, -2, 16.5, "brick"); p.box(23.8, 31.4, 33.8, 42.2, 16.5, 17, "stone"); p.box(37.0, 47, 36, 44, -2, 12, "plaster"); p.box(36.8, 47.2, 35.8, 44.2, 12, 12.5, "stone")
        for x, y, zs in ((25.2, 34, (3.4, 7.0, 10.6)), (28.2, 34, (3.4, 7.0, 10.6)), (38.4, 36, (3.0, 6.6)), (41.8, 36, (3.0, 6.6))):
            for z in zs:
                window(p, x, z, 1.8, 2.0, y, "pane_lit" if r.random() < 0.5 else "pane_dim", bars=(2, 1), sill=None)
    neon(S, "bar sign", "バー", 28.9, 7.0, 6.6, 0.75, "neon_c", arm=28.0)
    neon(S, "hostel sign", "ホテル", 34.6, 9.6, 7.8, 0.8, "neon_a", arm=35.6)
    neon(S, "coffee sign", "コーヒー", 28.9, 11.4, 9.0, 0.8, "neon_b", arm=28.0)
    with S.part("lanterns over the alley", sun=0, line=0.9) as p:
        for a, b, d, n in (((27.6, 3.0, 8.4), (36.0, 3.0, 8.0), 1.5, 8), ((28.0, 8.6, 7.2), (35.6, 8.6, 7.0), 1.1, 6), ((27.8, 13.5, 7.6), (36.2, 13.5, 7.4), 1.2, 6)):
            sag(p, a, b, d, 0.9, 20)
            for i in range(n):
                t = (i + 0.7) / (n + 0.4)
                lantern(p, a[0] + (b[0] - a[0]) * t, a[1], a[2] + (b[2] - a[2]) * t - 4 * d * t * (1 - t), 0.27, "lantern_b" if i % 3 == 1 else "lantern", 0.10)
    with S.part("washing in the alley", line=0.8) as p:
        laundry(p, 28.0, 35.6, 10.6, 9.4, S.rng, 0.5, 0.6)
    with S.part("alley things") as p:
        for x, h in ((28.6, 1.1), (34.7, 1.2), (35.0, 0.8)):
            plant(p, x, 6.2 if h > 1 else 5.6, 0, S.rng, h)
        crate(p, 34.0, 8.2, 0); crate(p, 28.3, 9.4, 0)


def cart():
    """A noodle cart in the middle of the street. Its roof is a good place to jump from."""
    canopy(S, "cart roof", 28, 32, 3, "banner", "cloth", front=-0.74, back=2.0)
    with S.part("cart", sun=0) as p:
        for x in (28.25, 31.6):
            p.box(x, x + 0.14, 0.75, 0.89, 0.5, 2.9, "wood"); p.box(x, x + 0.14, 1.75, 1.89, 0.5, 2.9, "wood")
        p.box(28.2, 31.8, 0.85, 1.85, 0.42, 1.12, "wood"); p.box(28.05, 31.95, 0.62, 1.98, 1.12, 1.22, "wood_top")
        for i in range(1, 6):
            p.wire([(28.2 + 0.6 * i, 0.845, 0.42), (28.2 + 0.6 * i, 0.845, 1.12)], 0.4)
        for x in (28.9, 31.1):                                             # wheels
            p.cyl((x, 0.72, 0.42), (x, 0.84, 0.42), 0.42, "wood_dark", 24); p.cyl((x, 0.68, 0.42), (x, 0.72, 0.42), 0.09, "wood_top", 12)
            p.wire([(x + 0.33 * math.cos(math.tau * i / 24), 0.71, 0.42 + 0.33 * math.sin(math.tau * i / 24)) for i in range(25)], 0.6)
            for i in range(4):
                c, s_ = 0.33 * math.cos(math.pi * i / 4), 0.33 * math.sin(math.pi * i / 4)
                p.wire([(x - c, 0.71, 0.42 - s_), (x + c, 0.71, 0.42 + s_)], 0.6)
        p.lathe(29.3, 1.35, [(0.30, 1.22), (0.33, 1.55), (0.33, 1.62), (0.28, 1.62)], "unit", 20); p.lathe(30.1, 1.4, [(0.26, 1.22), (0.28, 1.46), (0.24, 1.46)], "unit_dark", 18)
        for i in range(4):
            x = 30.75 + 0.27 * i
            p.lathe(x, 1.1, [(0.06, 1.22), (0.12, 1.36)], "cloth", 12); p.lathe(x, 1.1, [(0.06, 1.37), (0.12, 1.5)], "cloth", 12)
        for i in range(4):
            a = 28.4 + 0.82 * i
            p.extrude([(a, 2.62), (a + 0.78, 2.62), (a + 0.76, 2.02 + 0.05 * (i % 2)), (a + 0.4, 1.98), (a + 0.02, 2.03)], "xz", 0.66, 0.70, "banner")
            p.mark(circle(a + 0.39, 2.32, 0.17, 18), 0.66, "banner_mark")
        p.box(28.2, 31.8, 0.64, 0.72, 2.62, 2.72, "wood")
    with S.part("cart lantern", sun=0) as p:
        lantern(p, 28.12, 0.2, 2.75, 0.30, "lantern", 0.1); lantern(p, 31.9, 0.2, 2.75, 0.30, "lantern", 0.1)
    with S.part("stools") as p:
        for x in (29.2, 30.0, 30.8):
            p.cyl((x, 0.42, 0), (x, 0.42, 0.56), 0.05, "frame", 8); p.cyl((x, 0.42, 0.56), (x, 0.42, 0.66), 0.22, "vend", 16); p.cyl((x, 0.42, 0), (x, 0.42, 0.05), 0.16, "frame", 14)


def tv_shop():
    x0, x1 = 37.8, 43.6
    front("tv shop front", 35.6, 48.6, ((x0, x1, 0.55, 2.9),), "plaster")
    room("tv shop", x0, x1, 0.55, 2.9, 6.4, ("lab_deep", "lab_frame", "lab_frame", "lab_frame"))
    with S.part("televisions", sun=0, line=0.85) as p:
        z, row = 0.57, 0
        while z < 2.6:
            x, h = x0 + 0.08, (0.78, 0.70, 0.62)[row]
            while x < x1 - 0.55:
                w = S.rng.uniform(0.75, 1.15)
                w = min(w, x1 - 0.06 - x)
                y = 5.0 + S.rng.uniform(0.0, 0.25)
                p.box(x, x + w, y, 6.2, z, z + h, S.rng.choice(("crt", "unit", "navy_edge", "crt")))
                e = rounded(x + 0.08, x + w - (0.24 if w > 0.85 else 0.08), z + 0.09, z + h - 0.09, 0.08, 3)
                on = S.rng.random()
                p.mark(e, y, "crt_glow" if on < 0.62 else "neon_c" if on < 0.74 else "crt_dark")
                if on < 0.3:                                               # a face, a wave, or a test card
                    c = (x + 0.42 * w, z + 0.52 * h)
                    p.mark(circle(c[0], c[1] + 0.03, 0.12, 14), y, "crt_dark", 0.016); p.mark([(c[0] - 0.17, z + 0.12), (c[0] + 0.17, z + 0.12), (c[0] + 0.1, c[1] - 0.06), (c[0] - 0.1, c[1] - 0.06)], y, "crt_dark", 0.016)
                elif on < 0.62:
                    stroke(p, [(x + 0.14 + i * (w - 0.42) / 6, z + h * (0.5 + 0.2 * math.sin(i * 1.9 + x))) for i in range(7)], 0.035, y, "crt_dark")
                if w > 0.85:
                    for i in range(3):
                        p.mark(circle(x + w - 0.12, z + h - 0.16 - 0.13 * i, 0.035, 8), y, "stripe" if i == 0 else "sign_ink")
                x += w + 0.05
            z, row = z + h + 0.03, row + 1
    canopy(S, "tv shop awning", 37, 43, 3, "navy_edge", "cloth", wall=WALL)
    with S.part("tv shop outside") as p:
        p.box(x0 - 0.12, x1 + 0.12, WALL - 0.3, WALL, 0.38, 0.55, "stone"); door(p, 36.2, 0, WALL, 1.05, 2.45, "wood")
        windows(p, S, (38.3, 41.0), (4.4,), 1.7, 1.6, WALL, 0.6, 0.6); ac(p, 44.4, WALL, 4.6)
        p.mark(p.blot(37.0, 5.3, 0.6, 1.0, 18), WALL, "plaster_flake"); p.crack(43.6, 6.6, WALL, 0.8)
        p.tube([(39.4, 5.2, ROOF + 0.2), (39.4, 5.2, 9.6)], 0.05, "deck", 6)
        for z in (8.4, 8.9, 9.4):
            p.box(38.7, 40.1, 5.17, 5.23, z, z + 0.06, "deck")
    with S.part("vending machines", sun=0) as p:                          # three in a row
        for i, (body, glow) in enumerate((("vend", "vend_glow"), ("cloth_b", "vend_glow"), ("vend_a", "vend_glow"))):
            x, y, h = 43.9 + 1.5 * i, 3.75, 2.5                             # each on its own block, up the stairs
            z = min(3.0, 0.25 * math.ceil((x + 1.35 - 42) * 2)) + 0.05
            p.box(x - 0.08, x + 1.30, y - 0.1, WALL, z - 1.2, z, "stone")
            p.box(x, x + 1.22, y, WALL, z + 0.08, z + h, body); p.box(x + 0.05, x + 1.17, y + 0.05, WALL, z, z + 0.08, "frame")
            p.mark(rect(x + 0.1, x + 1.12, z + 1.15, z + 2.38), y, glow)
            for r in range(3):
                for k in range(6):
                    q, b = x + 0.18 + 0.155 * k, z + 1.94 - 0.36 * r
                    p.mark(rounded(q, q + 0.10, b, b + 0.27, 0.03, 2, "cd"), y, ("stripe", "vend_a", "vend_b", "sign_ink")[(k * (i + 2) + r) % 4], 0.009)
            p.mark(rect(x + 0.1, x + 0.72, z + 0.3, z + 0.62), y, "vend_low")


def end():
    with S.part("last house") as p:
        p.box(48.6, 73, WALL, 9, 3, ROOF + 2.0, "brick"); p.box(48.5, 73, WALL - 0.16, 9.1, ROOF + 2.0, ROOF + 2.24, "stone"); p.box(48.6, 73, WALL - 0.1, WALL, 3, 3.5, "stone", skip="k")
        for x, h in ((49.4, 1.4), (55.1, 1.0), (58.6, 1.7), (58.75, 0.8)):
            p.drip(x, ROOF + 2.0, WALL, h, "brick_drip")
        shutter(p, 53.6, 57.2, 3, 5.9, WALL); door(p, 58.8, 3, WALL, 1.15, 2.5, "deck")
        windows(p, S, (50.0, 53.8, 57.0), (7.0,), 1.8, 1.6, WALL, 0.4, 0.0); poster(p, 52.7, 4.0, 0.7, 1.1, WALL, S.rng)
        p.mark(p.blot(60.8, 6.3, 0.8, 0.8, 18), WALL, "brick_flake")
    with S.part("fan") as p:
        x, z, y = 50.0, 5.1, WALL
        p.box(x - 0.95, x + 0.95, y - 0.3, y, z - 0.95, z + 0.95, "unit"); q = circle(x, z, 0.78, 30)
        p.mark(q, y - 0.3, "unit_dark"); p.wire([(a, y - 0.32, b) for a, b in q + q[:1]], 0.8)
    with S.part("fan blades", turn=(50.0, WALL - 0.33, 5.1, 150.0)) as p:
        for i in range(4):
            a = math.tau * i / 4
            at = lambda r, w: (50.0 + r * math.cos(a) - w * math.sin(a), 5.1 + r * math.sin(a) + w * math.cos(a))
            p.extrude([at(0.08, -0.05), at(0.68, -0.22), at(0.72, 0.12), at(0.1, 0.08)], "xz", WALL - 0.335, WALL - 0.32, "unit")
        p.cyl((50.0, WALL - 0.36, 5.1), (50.0, WALL - 0.31, 5.1), 0.13, "unit", 12)
    with S.part("last things") as p:
        crate(p, 54.2, 3.3, 3); crate(p, 55.2, 3.4, 3, 0.8, 0.6); crate(p, 54.6, 3.35, 3.7, 0.85, 0.6, mat="cloth_c"); plant(p, 58.2, 3.7, 3, S.rng, 1.1)
        p.railing(48.6, 51.0, 4.2, 3, "rail", 1.2, 1.4, 0.05)
    with S.part("handrails") as p:
        p.rail(FLIGHTS[1], 42.3, 48.0, 3.3, "rail"); p.rail(FLIGHTS[0], 14.2, 17.9, 1.5, "rail")


def ways_up():
    gantry(S, "walkway", 9, 24, 6, 0, (), back=1.5); gantry(S, "second walkway", 36, 46, 7, 0, (), back=1.5)
    gantry(S, "small rack", 32.5, 35.5, 5, 0, (), rail=False); gantry(S, "last rack", 46, 49, 5, 0, (), rail=False)
    with S.part("rods") as p:                                              # everything hangs from the ceiling
        for xs, z in (((9.4, 14.0, 18.8, 23.6), 6), ((36.4, 41.0, 45.6), 7), ((32.8, 35.2), 5), ((46.3, 48.7), 5)):
            for x in xs:
                p.box(x - 0.05, x + 0.05, 1.12, 1.22, z - 0.3, TOP - 0.4, "deck"); p.box(x - 0.13, x + 0.13, 1.06, 1.28, z + 0.0, z + 0.12, "deck")


def signs():
    with S.part("street flags") as p:                                     # tall cloths beside the shops
        for x, y, z, m in ((17.1, 3.3, 0, "banner"), (43.25, 3.2, 0.5, "cloth_b"), (18.8, 2.9, 2, "cloth_c")):
            p.box(x - 0.035, x + 0.035, y, y + 0.07, z, z + 3.3, "frame"); p.box(x - 0.035, x + 0.72, y, y + 0.06, z + 3.2, z + 3.26, "frame")
            p.extrude([(x + 0.04, z + 3.18), (x + 0.68, z + 3.18), (x + 0.66, z + 1.9), (x + 0.7, z + 0.9), (x + 0.06, z + 0.86), (x + 0.02, z + 2.0)], "xz", y + 0.02, y + 0.05, m)
            for i in range(3):
                p.mark(circle(x + 0.36, z + 2.8 - 0.62 * i, 0.19, 16), y + 0.02, "banner_mark" if m != "cloth_c" else "banner")
    with S.part("cables", line=0.9) as p:
        for a, b, d in (((3.6, 3.7, 8.4), (12.7, 3.7, 8.6), 0.8), ((12.7, 3.7, 8.2), (28.0, 4.4, 7.4), 0.9), ((36.4, 3.7, 8.4), (51.6, 3.7, 8.8), 1.2), ((35.6, 4.6, 7.2), (27.9, 4.6, 7.6), 0.9)):
            sag(p, a, b, d, 1.0, 18)


street(); viaduct(); repair_shop(); fish_shop(); arcade_hall(); alley(); cart(); tv_shop(); end(); ways_up(); signs()

if __name__ == "__main__":
    S.save()
