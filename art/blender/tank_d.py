"""A storey of the tank house: a room full of green plants, and a workshop with tools and a radio. REBUILD=1 art/place.sh tank_d"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import smooth
from place_kit import Place, rect, rounded
from tank_kit import BACK, F, HIGH, glow_air, glow_floor, glow_wall, pendant, shadow, stand, storey, wet_edge

S = Place("tank_d", seed=14, palette="station")
WALL = BACK - 0.06
LEAF, DEEP, PALE = "palmhouse_leaf", "palmhouse_leaf_deep", "palmhouse_leaf_light"


def leaf(p, x, z, y, a, long, wide, droop, mats=(LEAF, DEEP), n=9):
    """A big calm leaf with a rib. a: where it sets out, droop: how much it hangs."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rib = lambda t: (x + long * t * c, z + long * t * s - droop * long * t * t)
    flip = 1 if c >= 0 else -1
    for way, mat in ((1, mats[0]), (-1, mats[1])):
        out = []
        for i in range(1, n):
            t = i / n
            u, v = c, s - 2 * droop * t
            m = math.hypot(u, v)
            k = wide * math.sin(math.pi * min(1.0, 0.05 + 0.95 * t)) ** 0.6 * way * flip
            e = rib(t)
            out.append((e[0] - v / m * k, e[1] + u / m * k))
        p.mark([rib(0)] + out + [rib(1 - i / n) for i in range(n)], y, mat, 0.0)
    p.wire([(rib(i / n)[0], y - 0.012, rib(i / n)[1]) for i in range(n + 1)], 0.6)


def pot(p, x, y, r, h, mat):
    p.lathe(x, y, [(r * 0.72, 0.0), (r * 0.94, h * 0.78), (r * 1.06, h * 0.78), (r * 1.06, h)], mat, 16)


def jungle():
    r = S.rng
    with S.part("shadows under the furniture, left", sun=0, floor=1, line=0) as p:
        shadow(p, 3.4, 5.4, 2.7, 4.0)
    with S.part("pots", sun=0) as p:
        pot(p, 4.40, 3.4, 0.50, 0.84, "hall_cream"); pot(p, 6.55, 4.1, 0.50, 0.95, "hall_cab")
        x, y, z = 6.05, 2.9, 3.86                                          # a basket on a cord
        p.lathe(x, y, [(0.12, z - 0.34), (0.34, z - 0.16), (0.42, z)], "theatre_board", 14)
        for u in (-0.4, 0.4):
            p.wire([(x + u, y, z), (x, y, z + 0.7)], 0.9)
        p.wire([(x, y, z + 0.7), (x, y, HIGH)], 1.2)
    with S.part("leaves", sun=0, line=0.8) as p:
        for i, (a, long, m) in enumerate(((160, 1.25, (DEEP, DEEP)), (20, 1.45, (DEEP, DEEP)), (138, 1.9, (LEAF, DEEP)), (40, 2.0, (LEAF, DEEP)), (112, 2.5, (DEEP, DEEP)), (62, 2.6, (PALE, LEAF)), (88, 2.6, (LEAF, DEEP)))):
            leaf(p, 4.40, 0.84, 3.35 - 0.05 * i, a, long, 0.36, 0.26 if 60 < a < 120 else 0.42, m)
        for i, (a, long, m) in enumerate(((150, 1.7, (DEEP, DEEP)), (34, 1.5, (DEEP, DEEP)), (118, 2.2, (LEAF, DEEP)), (64, 2.1, (PALE, LEAF)), (92, 2.5, (DEEP, DEEP)))):       # behind the washing machine
            leaf(p, 6.50, 0.95, 4.30 - 0.05 * i, a, long, 0.40, 0.30, m)
        x, y, z = 6.05, 2.55, 3.83
        for i in range(8):
            a = 200 + 20 * i if i % 2 else 340 - 20 * i
            leaf(p, x + 0.30 * math.cos(math.radians(a)), z, y - 0.03 * i, a, r.uniform(0.8, 1.15), 0.13, 0.70, ((LEAF, DEEP), (DEEP, DEEP), (PALE, LEAF))[i % 3], 7)
    with S.part("climber on the wall", sun=0, line=0.7) as p:              # along the torn edge, and down over it
        for way in (smooth([(2.6, 4.75), (4.0, 4.45), (5.4, 4.62), (6.7, 4.40), (7.20, 3.80), (7.42, 3.0), (7.30, 2.2)], 6),):
            p.wire([(u, WALL - 0.24, v) for u, v in way], 1.0)
            for i, (u, v) in enumerate(way[1:-1]):
                a = (60 if i % 2 else -110) + r.uniform(-20, 20)
                leaf(p, u, v, WALL - 0.25 - 0.004 * i, a, r.uniform(0.32, 0.46), 0.13, 0.2, (LEAF, DEEP) if i % 3 else (PALE, LEAF), 5)
    with S.part("lamp among the leaves", sun=0) as p:
        pendant(p, 4.10, 2.7, 3.78, 0.55, "hall_cream")
    with S.part("lamp among the leaves, light on the wall", sun=0, line=0) as p:
        glow_wall(p, 4.60, WALL, 0, 4.50, 2.6, 0.5, 6.55)
    with S.part("lamp among the leaves, light on the floor", sun=0, line=0, floor=1) as p:
        glow_floor(p, 4.3, 1.9, 0, 2.4, 2.1)
    with S.part("lamp among the leaves, light in the air", sun=0, line=0) as p:
        glow_air(p, 4.10, 3.5, 3.76, 0, 1.0, 4.2)


def laundry():
    """A cupboard, and beside it a washing machine."""
    y = F + 0.07
    with S.part("cupboard and washing machine", sun=0) as p:
        p.box(6.04, 6.97, y + 0.04, 0.62, 0.0, 1.85, "theatre_board", skip="tbr"); p.box(6.98, 7.96, y, 0.62, 0.0, 1.85, "hall_cream", skip="tb")
        p.box(6.12, 6.88, y - 0.01, y + 0.04, 0.20, 1.18, "theatre_board", skip="k"); p.box(6.12, 6.88, y - 0.01, y + 0.04, 1.26, 1.76, "theatre_board", skip="k")
        p.box(6.40, 6.60, y - 0.05, y - 0.01, 1.48, 1.54, "frame", skip="k"); p.box(6.74, 6.79, y - 0.05, y - 0.01, 0.66, 0.88, "frame", skip="k")
        p.box(6.98, 7.96, y - 0.01, y, 0.0, 0.14, "hall_dark", skip="k")
        p.wire([(6.98, y - 0.008, 1.46), (7.96, y - 0.008, 1.46)], 0.6)
        p.box(7.08, 7.42, y - 0.03, y, 1.55, 1.72, "hall_teal", skip="k")
        for x in (7.56, 7.72):
            p.box(x, x + 0.10, y - 0.05, y, 1.58, 1.69, "frame", skip="k")
        p.extrude([rounded(7.13, 7.81, 0.42, 1.24, 0.24, 6), rounded(7.22, 7.72, 0.51, 1.15, 0.17, 6)], "xz", y - 0.07, y, "unit", back=False)
        p.mark(rounded(7.22, 7.72, 0.51, 1.15, 0.17, 6), y, "hall_dark"); p.mark([(7.30, 0.60), (7.44, 0.56), (7.64, 1.04), (7.50, 1.08)], y, "tank_day", 0.012)
    stand(S, "hall_cream", "hall_cream")


def bench():
    """Tools on the wall, each in its place, a bench with a vice, and a radio that still glows."""
    with S.part("shadows under the furniture, right", sun=0, floor=1, line=0) as p:
        shadow(p, 14.9, 19.3, 2.4, 4.2)
    with S.part("board with tools", sun=0) as p:
        y = WALL
        p.box(15.55, 18.95, y - 0.08, y, 2.05, 4.25, "hall_cream", skip="k")
        y -= 0.10
        p.extrude([(15.80, 3.20), (16.95, 3.62), (17.02, 3.86), (16.70, 3.98), (15.78, 3.30)], "xz", y - 0.03, y + 0.02, "unit", back=False)                       # a saw
        p.extrude([(16.72, 3.44), (17.18, 3.60), (17.26, 3.90), (17.02, 4.08), (16.80, 3.98), (16.92, 3.80), (16.80, 3.62)], "xz", y - 0.05, y + 0.02, "theatre_board", back=False)
        p.box(17.62, 17.72, y - 0.05, y, 2.72, 3.86, "theatre_board", skip="k"); p.extrude([(17.38, 3.78), (17.86, 3.78), (17.98, 3.90), (17.86, 4.02), (17.38, 4.02)], "xz", y - 0.09, y, "frame", back=False)      # a hammer
        for i, (x, h) in enumerate(((18.22, 1.02), (18.46, 0.86), (18.68, 0.70))):                                                                              # three spanners
            p.box(x - 0.035, x + 0.035, y - 0.03, y, 3.92 - h, 3.92, "hall_teal", skip="k")
            for z, s in ((3.92, 1), (3.92 - h, -1)):
                p.extrude([(x - 0.10, z), (x + 0.10, z), (x + 0.12, z + 0.14 * s), (x + 0.04, z + 0.14 * s), (x + 0.03, z + 0.06 * s), (x - 0.03, z + 0.06 * s), (x - 0.04, z + 0.14 * s), (x - 0.12, z + 0.14 * s)], "xz", y - 0.03, y, "hall_teal", back=False)
        for a, b in ((15.92, 16.10), (16.26, 16.40), (16.56, 16.68)):                                                                                           # chisels
            p.box(a, b, y - 0.05, y, 2.72, 2.98, "hall_gold", skip="k"); p.box(a + 0.03, b - 0.03, y - 0.03, y, 2.26, 2.72, "unit", skip="k")
    with S.part("bench", sun=0) as p:
        p.box(15.05, 19.6, 2.6, 3.9, 1.26, 1.46, "theatre_board")
        for x in (15.25, 18.5):
            p.box(x, x + 0.22, 2.7, 2.92, 0, 1.26, "theatre_board"); p.box(x, x + 0.22, 3.6, 3.82, 0, 1.26, "theatre_board")
        p.box(15.47, 18.5, 2.76, 2.88, 0.34, 0.50, "theatre_board")
        vice = [(15.50, 1.46), (16.16, 1.46), (16.10, 1.56), (15.98, 1.62), (15.98, 1.74), (16.02, 1.74), (16.02, 2.02), (15.84, 2.02), (15.84, 1.84), (15.76, 1.84), (15.76, 2.02), (15.56, 2.02), (15.56, 1.66), (15.64, 1.56)]
        p.extrude(vice, "xz", 2.66, 2.96, "navy_edge"); p.cyl((16.02, 2.81, 1.80), (16.42, 2.81, 1.80), 0.055, "unit", 8); p.cyl((16.40, 2.81, 1.56), (16.40, 2.81, 2.04), 0.035, "unit", 8)
        x0, x1, z = 16.95, 18.30, 1.46                                     # the radio
        p.extrude(rounded(x0, x1, z, z + 0.86, 0.12, 4), "xz", 2.9, 3.4, "store_seat")
        p.mark(rounded(x0 + 0.08, x0 + 0.72, z + 0.10, z + 0.76, 0.06, 3), 2.9, "hall_dark", 0.01)
        for i in range(5):
            p.wire([(x0 + 0.12, 2.88, z + 0.20 + 0.115 * i), (x0 + 0.68, 2.88, z + 0.20 + 0.115 * i)], 0.5)
        p.mark(rect(x0 + 0.80, x1 - 0.09, z + 0.44, z + 0.74), 2.9, "pane_lit", 0.01); p.wire([(x0 + 0.98, 2.88, z + 0.46), (x0 + 0.98, 2.88, z + 0.72)], 0.9)
        for a in (0.82, 1.0, 1.18):
            p.box(x0 + a, x0 + a + 0.09, 2.85, 2.9, z + 0.16, z + 0.28, "hall_cream", skip="k")
        p.tube([(x1 - 0.12, 3.2, z + 0.86), (x1 + 0.34, 3.2, z + 1.72)], 0.018, "unit", 5)
    with S.part("lamp over the bench, it is out", sun=0) as p:
        pendant(p, 16.5, 3.2, 4.30, 0.42, "hall_teal", lit=False)


storey(S, "tank_green", "tank_shop", ("tile_flake", "plaster_flake"), ("tiles", "boards"), broken=0, spots=((1, 2.6), (-1, 2.2)), day=(None, (13.9, 1.6)))
jungle(); laundry(); bench()
wet_edge(S, 1); wet_edge(S, -1)

if __name__ == "__main__":
    S.save()
