"""A storey of the tank house: a room with straw mats, a paper screen that glows and an old television, and a children's room with a kite.
REBUILD=1 art/place.sh tank_b"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import smooth
from place_kit import Place, circle, rect, rounded
from tank_kit import BACK, F, HIGH, glow_air, glow_floor, glow_wall, shadow, stand, storey, wet_edge

S = Place("tank_b", seed=12, palette="station")
WALL = BACK - 0.06


def chest():
    """An old chest of drawers with iron corners."""
    y = F + 0.07
    with S.part("chest", sun=0) as p:
        p.box(6.04, 7.96, y, 0.62, 0.0, 1.85, "theatre_board", skip="tb")
        p.box(6.04, 7.96, y - 0.02, y, 0.0, 0.16, "frame", skip="ktb")
        rows = [(0.24, 0.72, 1), (0.78, 1.26, 1), (1.32, 1.76, 2)]
        for z0, z1, n in rows:
            w = 1.80 / n
            for i in range(n):
                a, b = 6.10 + w * i + 0.02, 6.10 + w * (i + 1) - 0.02
                p.box(a, b, y - 0.05, y, z0, z1, "theatre_board", skip="k")
                for u in ((a + b) / 2,) if n == 2 else (a + 0.45, b - 0.45):
                    p.box(u - 0.13, u + 0.13, y - 0.09, y - 0.05, (z0 + z1) / 2 - 0.05, (z0 + z1) / 2 + 0.03, "frame", skip="k")
        for x in (6.04, 7.80):
            for z in (0.16, 1.69):
                p.mark(rect(x, x + 0.16, z, z + 0.16), y - 0.05, "frame", 0.008)
    stand(S, "theatre_board", "wood_dark")


def screen():
    """A sliding screen of paper with light behind it, and the shadow of a branch on it."""
    x0, x1, z1 = 2.42, 6.42, 3.62
    with S.part("paper screen", sun=0) as p:
        for a, b, y in ((x0, 4.46, WALL - 0.14), (4.38, x1, WALL - 0.06)):
            p.box(a, b, y, y + 0.06, 0.06, z1, "theatre_board", front="lantern_b", skip="kb")
            for u in (a, b - 0.09):
                p.box(u, u + 0.09, y - 0.03, y, 0.06, z1, "wood_dark", skip="k")
            for z in (0.06, z1 - 0.09):
                p.box(a, b, y - 0.03, y, z, z + 0.09, "wood_dark", skip="k")
            for i in range(1, 4):
                u = a + (b - a) * i / 4
                p.box(u - 0.018, u + 0.018, y - 0.02, y, 0.15, z1 - 0.09, "wood_dark", skip="ktb")
            for i in range(1, 6):
                z = 0.06 + (z1 - 0.06) * i / 6
                p.box(a + 0.09, b - 0.09, y - 0.02, y, z - 0.018, z + 0.018, "wood_dark", skip="klr")
        p.box(-2.6, 6.62, WALL - 0.20, WALL, z1, z1 + 0.17, "wood_dark", skip="kl")
        p.box(x1 + 0.02, x1 + 0.20, WALL - 0.20, WALL, 0, z1, "wood_dark", skip="kb")
    with S.part("shadow on the paper", sun=0, line=0) as p:
        y = WALL - 0.17
        twig = smooth([(6.40, 2.10), (5.75, 2.52), (5.15, 2.66), (4.40, 3.10), (3.70, 3.18)], 4)
        p.mark([(x, z + 0.035) for x, z in twig] + [(x, z - 0.035) for x, z in twig[::-1]], y, "hall_shade")
        for x, z, a, k in ((5.72, 2.52, 120, 0.50), (5.36, 2.62, -60, 0.46), (4.98, 2.72, 105, 0.56), (4.62, 2.96, -75, 0.50), (4.20, 3.12, -100, 0.42), (3.86, 3.17, 160, 0.40), (5.98, 2.38, -70, 0.42)):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.mark([(x, z), (x + k * (0.5 * c - 0.22 * s), z + k * (0.5 * s + 0.22 * c)), (x + k * c, z + k * s), (x + k * (0.5 * c + 0.22 * s), z + k * (0.5 * s - 0.22 * c))], y, "hall_shade")


def evening():
    """A low table with tea for one, a lamp of paper, and the television that nobody has switched off."""
    with S.part("shadows under the furniture, left", sun=0, floor=1, line=0) as p:
        shadow(p, 3.45, 5.75, 1.35, 2.55); shadow(p, 3.3, 5.1, 3.3, 4.6)
    with S.part("low table", sun=0) as p:
        p.box(3.60, 5.60, 1.5, 2.4, 0.46, 0.58, "theatre_board", skip="b")
        for x in (3.70, 5.36):
            p.box(x, x + 0.14, 1.6, 1.74, 0, 0.46, "wood_dark"); p.box(x, x + 0.14, 2.16, 2.3, 0, 0.46, "wood_dark")
        p.lathe(5.05, 1.95, [(0.17, 0.58), (0.24, 0.70), (0.20, 0.86), (0.07, 0.93)], "hall_teal", 14); p.tube([(5.23, 1.9, 0.70), (5.40, 1.9, 0.86)], 0.035, "hall_teal", 6)
        p.lathe(4.50, 1.80, [(0.07, 0.58), (0.10, 0.74)], "hall_cream", 12)
    with S.part("television", sun=0) as p:
        x0, x1, y0, y1, z = 3.52, 4.92, 3.55, 4.35, 0.62
        p.box(x0 - 0.08, x1 + 0.08, y0 + 0.05, y1, 0.34, z, "wood_dark")
        for x in (x0, x1 - 0.12):
            p.box(x, x + 0.12, y0 + 0.1, y0 + 0.22, 0, 0.34, "wood_dark")
        p.box(x0, x1, y0, y1, z, z + 1.06, "theatre_board", front="hall_dark")
        p.mark(rounded(x0 + 0.08, x1 - 0.32, z + 0.13, z + 0.95, 0.14, 5), y0, "crt_glow", 0.01)
        hill = smooth([(x0 + 0.10, z + 0.34), (x0 + 0.34, z + 0.52), (x0 + 0.58, z + 0.40), (x0 + 0.80, z + 0.56), (x1 - 0.34, z + 0.44)], 4)
        p.mark(hill + [(x1 - 0.34, z + 0.24), (x1 - 0.44, z + 0.14), (x0 + 0.20, z + 0.14), (x0 + 0.10, z + 0.24)], y0, "hall_teal", 0.018)
        for i in range(3):
            p.box(x1 - 0.23, x1 - 0.09, y0 - 0.03, y0, z + 0.72 - 0.17 * i, z + 0.80 - 0.17 * i, "hall_cream", skip="k")
        for a in (-0.42, 0.36):
            p.tube([((x0 + x1) / 2, y0 + 0.4, z + 1.06), ((x0 + x1) / 2 + a, y0 + 0.4, z + 1.72)], 0.018, "frame", 5)
    with S.part("paper lamp", sun=0) as p:
        x, y, z = 4.75, 2.9, 3.86
        p.box(x - 0.52, x + 0.52, y - 0.4, y + 0.4, z, z + 0.44, "lantern_b", bottom="lamp")
        for k in (z - 0.03, z + 0.41):
            p.box(x - 0.56, x + 0.56, y - 0.44, y + 0.44, k, k + 0.06, "wood_dark")
        for u in (-0.18, 0.18):
            p.box(x + u - 0.015, x + u + 0.015, y - 0.42, y - 0.4, z, z + 0.44, "wood_dark", skip="k")
        p.box(x - 0.022, x + 0.022, y - 0.022, y + 0.022, z + 0.44, HIGH, "cable", skip="kt")
    with S.part("paper lamp, light", sun=0, line=0) as p:
        glow_air(p, 4.75, 2.9, 3.84, 0, 1.0, 4.6)
        glow_wall(p, 5.2, WALL, 3.80, 4.86, 1.55, 3.0, 6.6)
    with S.part("paper lamp, light on the floor", sun=0, line=0, floor=1) as p:
        glow_floor(p, 4.4, 1.7, 0, 2.6, 2.0)


def sky_room():
    """A wall painted as a sky, a kite that flies in it, and a bunk bed with a light left on in the lower bed."""
    with S.part("painted clouds", sun=0, line=0) as p:
        for humps, x0, x1, z in (((((15.1, 0.42, 0.30), (15.55, 0.62, 0.42), (16.05, 0.40, 0.30)), 14.8, 16.4, 1.55)), ((((17.3, 0.40, 0.30), (17.8, 0.66, 0.44), (18.4, 0.52, 0.36), (18.9, 0.34, 0.26)), 17.0, 19.4, 3.72))):
            q = [(a, z + h, r) for a, h, r in humps]
            top = []
            for i in range(41):
                x = x0 + (x1 - x0) * i / 40
                top.append((x, max([z] + [c + math.sqrt(max(0.0, r * r - (x - a) ** 2)) for a, c, r in q if abs(x - a) < r])))
            p.mark([(x0, z)] + top + [(x1, z)], WALL, "tank_day", 0.012)
    with S.part("kite", sun=0) as p:
        x, z, y, k = 15.80, 4.12, 4.35, 0.84                                # high up: a capsule can stand before the bed at x 17 (art/blender/capsule.py)
        t = math.radians(-24)
        P = lambda *q: [(x + k * (a * math.cos(t) - b * math.sin(t)), z + k * (a * math.sin(t) + b * math.cos(t))) for a, b in q]
        p.mark(P((0, 0.86), (-0.58, 0.18), (0, -0.92)), y, "store_seat", 0.0); p.mark(P((0, 0.86), (0, -0.92), (0.58, 0.18)), y, "hall_cream", 0.0)
        q = P((-0.58, 0.18), (0.58, 0.18))
        p.wire([(q[0][0], y - 0.01, q[0][1]), (q[1][0], y - 0.01, q[1][1])], 0.6)
        a = P((0, -0.92))[0]
        tail = smooth([a, (a[0] - 0.20, a[1] - 0.36), (a[0] - 0.02, a[1] - 0.72), (a[0] - 0.26, a[1] - 1.10), (a[0] - 0.08, a[1] - 1.50)], 6)
        p.wire([(u, y, v) for u, v in tail], 0.8)
        for i, m in ((6, "hall_gold"), (12, "store_seat"), (18, "hall_cream")):
            u, v = tail[i]
            p.mark([(u, v), (u - 0.17, v + 0.10), (u - 0.17, v - 0.10)], y, m, 0.01); p.mark([(u, v), (u + 0.17, v - 0.10), (u + 0.17, v + 0.10)], y, m, 0.01)
    x0, x1, y0, y1 = 16.35, 19.35, 2.7, 4.3
    with S.part("shadows under the furniture, right", sun=0, floor=1, line=0) as p:
        shadow(p, x0 - 0.2, x1 + 0.2, y0 - 0.3, y1 + 0.3)
    with S.part("bunk bed, light in it", sun=0, line=0.8) as p:
        p.box(x0 + 0.1, x1, y1 - 0.1, y1, 0.9, 2.05, "warm", skip="kb"); p.poly([(x0 + 0.1, y1 - 0.1, 0.96), (x0 + 0.1, y0 + 0.1, 0.96), (x1, y0 + 0.1, 0.96), (x1, y1 - 0.1, 0.96)], "warm_floor")
    with S.part("bunk bed", sun=0) as p:
        for x in (x0, x1 - 0.14):
            for y in (y0, y1):
                p.box(x, x + 0.14, y, y + 0.14, 0, 3.05, "hall_cream")
        for z in (0.50, 2.05):
            p.box(x0, x1, y0 + 0.02, y1 + 0.1, z, z + 0.24, "hall_cream", bottom="wood_dark")
            p.box(x0 + 0.14, x1 - 0.14, y0 + 0.05, y1, z + 0.24, z + 0.50, ("hall_teal", "hall_cab")[z > 1])
        p.box(x0 + 0.14, x1 - 0.14, y0, y0 + 0.08, 2.72, 2.84, "hall_cream")
        for x in (x0 + 1.0, x0 + 1.9):
            p.box(x, x + 0.08, y0, y0 + 0.08, 2.29, 2.72, "hall_cream")
    with S.part("somebody waits in the lower bed", sun=0) as p:           # a bear
        x, z, y = x0 + 0.62, 1.00, y0 + 0.55
        for a, b, r in ((0.0, 0.20, 0.22), (-0.17, 0.74, 0.085), (0.17, 0.74, 0.085), (0.0, 0.56, 0.20), (-0.22, 0.06, 0.10), (0.22, 0.06, 0.10)):
            p.extrude(circle(x + a, z + b, r, 18), "xz", y - 0.02, y + 0.08, "theatre_board", back=False)
            y -= 0.012
    with S.part("bunk bed, curtain", sun=0) as p:
        fold = [(x0 + 1.55 + 0.11 * i, y0 - 0.17 + (0.07 if i % 2 else -0.07)) for i in range(13)]
        p.extrude(fold + [(a, b + 0.02) for a, b in fold[::-1]], "xy", 0.62, 2.10, "tank_kids")


storey(S, "tank_mats", "tank_kids", ("ferry_tatami", "wood_top"), ("mats", "boards"), broken=-1, spots=((1, 3.4), (-1, 1.8)), day=(None, (13.7, 1.7)))
chest(); screen(); evening(); sky_room()
wet_edge(S, 1); wet_edge(S, -1)

if __name__ == "__main__":
    S.save()
