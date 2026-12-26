"""A storey of the tank house: a kitchen where supper still stands under the lamp, and a tiled bathroom. REBUILD=1 art/place.sh tank_a"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, bend, circle, rounded
from tank_kit import BACK, F, HIGH, PAPER, at, glow_air, glow_floor, glow_wall, pendant, shadow, stand, storey, wet_edge

S = Place("tank_a", seed=11, palette="station")


def cooker():
    """The counter at the hole: a cupboard and a cooker, its oven still warm. Before it one cell of floor is left: whoever comes up from the tank gets hold of that."""
    y, a = F + 0.07, 5.0
    with S.part("counter", sun=0) as p:
        p.box(a + 0.04, a + 1.96, y, 0.62, 0.0, 1.85, "ring", skip="tb")
        p.box(a + 0.04, a + 1.96, y - 0.01, y, 0.0, 0.18, "hall_dark", skip="ktb")
        p.box(a + 0.98, a + 1.94, y - 0.05, y, 0.22, 1.80, "hall_cream", skip="k")
        p.mark(rounded(a + 1.12, a + 1.80, 0.52, 1.18, 0.08, 4), y - 0.05, "frame"); p.mark(rounded(a + 1.19, a + 1.73, 0.59, 1.11, 0.06, 4), y - 0.05, "pane_lit", 0.012)
        p.box(a + 1.14, a + 1.78, y - 0.13, y - 0.05, 1.27, 1.33, "frame", skip="k")
        for x in (1.16, 1.36, 1.56):
            p.box(a + x, a + x + 0.11, y - 0.09, y - 0.05, 1.52, 1.63, "frame", skip="k")
        for x in (0.10, 0.54):
            p.box(a + x, a + x + 0.40, y - 0.03, y, 0.26, 1.74, "ring", skip="k")
        for x in (0.42, 0.57):
            p.box(a + x, a + x + 0.045, y - 0.07, y - 0.03, 0.92, 1.16, "frame", skip="k")
    stand(S, "unit", "hall_cream", a)


def supper():
    """A table for two, and the lamp over it."""
    x, y = 4.02, 3.1
    with S.part("shadows under the furniture, left", sun=0, floor=1, line=0) as p:
        shadow(p, 2.5, 5.4, 2.3, 4.1)
    with S.part("table", sun=0) as p:
        for u in (x - 0.88, x + 0.78):
            p.box(u, u + 0.10, y - 0.5, y - 0.4, 0, 1.12, "theatre_board"); p.box(u, u + 0.10, y + 0.4, y + 0.5, 0, 1.12, "theatre_board")
        p.box(x - 1.05, x + 1.05, y - 0.6, y + 0.6, 1.12, 1.22, "hall_cream")
        p.mark([(x - 1.06, 1.20), (x + 1.06, 1.20), (x + 1.06, 0.66), (x + 0.70, 0.80), (x + 0.30, 0.64), (x - 0.10, 0.78), (x - 0.52, 0.62), (x - 1.06, 0.80)], y - 0.60, "hall_cream", 0.02)
        for u in (x - 0.62, x + 0.62):                                     # two bowls and a pot
            p.lathe(u, y - 0.2, [(0.10, 1.22), (0.23, 1.38), (0.25, 1.41)], "hall_teal", 14)
        p.lathe(x, y + 0.1, [(0.28, 1.22), (0.32, 1.32), (0.32, 1.60), (0.26, 1.68), (0.06, 1.74)], "navy_edge", 16)
        u = x - 1.62                                                      # a chair
        p.box(u - 0.32, u + 0.32, y - 0.32, y + 0.32, 0.64, 0.74, "theatre_board")
        for q in (u - 0.32, u + 0.23):
            for v in (y - 0.32, y + 0.23):
                p.box(q, q + 0.09, v, v + 0.09, 0, 0.64, "theatre_board")
        for v in (y - 0.32, y + 0.23):
            p.box(u - 0.32, u - 0.23, v, v + 0.09, 0.74, 1.86, "theatre_board")
        for z in (1.22, 1.62):
            p.box(u - 0.31, u - 0.24, y - 0.32, y + 0.32, z, z + 0.2, "theatre_board")
    with S.part("lamp over the table", sun=0) as p:
        pendant(p, x, y, 3.02, 0.72, "hall_leaf")
    with S.part("lamp over the table, light on the wall", sun=0, line=0) as p:
        glow_wall(p, x + 0.1, BACK - 0.06, 0, 3.75, 2.5, 0.5, 6.6)
    with S.part("lamp over the table, light on the floor", sun=0, line=0, floor=1) as p:
        glow_floor(p, x, 2.0, 0, 2.3, 2.1)
    with S.part("lamp over the table, light in the air", sun=0, line=0) as p:
        glow_air(p, x, y, 3.0, 0, 1.2, 4.2)


def pans():
    """Three pans in a row over the counter."""
    with S.part("pans on the wall", sun=0) as p:
        y = BACK - 0.06
        p.box(4.55, 6.6, y - 0.08, y - 0.03, 4.30, 4.38, "frame", skip="k")
        for x, r in ((4.85, 0.27), (5.52, 0.33), (6.26, 0.25)):
            p.box(x - 0.035, x + 0.035, y - 0.14, y - 0.08, 3.78, 4.42, "frame", skip="k")
            p.extrude(circle(x, 3.80 - r, r, 22), "xz", y - 0.18, y - 0.02, "hall_teal", back=False)


def tiles():
    """The joints of the wall tiles, up to the strip."""
    with S.part("tiles on the wall", sun=0) as p:
        y = BACK - 0.066
        for k in range(1, 5):
            z = 0.58 * k
            p.wire([(22 - at(PAPER, z) + 0.04, y, z), (19.6, y, z)], 0.35)
        for i in range(8):
            x = 15.0 + 0.58 * i
            z0 = next((z / 20 for z in range(0, 57) if 22 - at(PAPER, z / 20) < x - 0.05 and all(22 - at(PAPER, q / 20) < x - 0.05 for q in range(z, 57))), 2.8)
            p.wire([(x, y, z0), (x, y, 2.84)], 0.35)


def bath():
    """A tub on feet, a curtain, and the tap that still runs. A capsule can stand before it at x 17 (art/blender/capsule.py): so the curtain is
    pushed aside, and only tiles are behind the middle."""
    y0, y1, x0, x1 = 2.5, 3.8, 15.35, 18.35
    with S.part("shadows under the furniture, right", sun=0, floor=1, line=0) as p:
        shadow(p, 15.2, 18.6, 2.2, 4.0)
    with S.part("tub", sun=0) as p:
        body = [(x0 + 0.60, 0.30), (x1 - 0.60, 0.30), (x1 - 0.24, 0.52), (x1 - 0.06, 0.90), (x1, 1.26), (x0, 1.26), (x0 + 0.06, 0.90), (x0 + 0.24, 0.52)]
        p.extrude(body, "xz", y0, y1, "hall_cream", back=False)
        p.extrude([rounded(x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.1, 0.5, 6), rounded(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.08, 0.42, 6)], "xy", 1.24, 1.37, "hall_cream")
        p.poly([(a, b, 1.27) for a, b in rounded(x0 + 0.06, x1 - 0.06, y0 + 0.06, y1 - 0.08, 0.42, 6)], "theatre_haze")
        for x in (x0 + 0.6, x1 - 0.65):
            p.lathe(x, y0 + 0.25, [(0.05, 0), (0.13, 0.08), (0.08, 0.32)], "hall_gold", 10)
        x = x0 + 0.75
        p.tube(bend([(x - 0.4, y1 + 0.35, 1.0), (x - 0.4, y1 + 0.35, 2.15), (x, y1 - 0.3, 2.15), (x, y1 - 0.3, 1.92)], 0.14), 0.06, "hall_gold", 8)
    with S.part("water from the tap", sun=0, line=0) as p:
        p.box(x - 0.04, x + 0.04, y1 - 0.34, y1 - 0.27, 1.28, 1.94, "fall", skip="tb")
    with S.part("curtain", sun=0) as p:
        c = y0 - 0.42
        p.tube([(15.55, c, 4.40), (19.6, c, 4.40)], 0.045, "frame", 8); p.tube([(15.62, c, 4.40), (15.62, c, HIGH)], 0.03, "frame", 6)
        fold = [(17.85 + 0.115 * i, c + (0.10 if i % 2 else -0.10)) for i in range(10)]
        p.extrude(fold + [(a, b + 0.03) for a, b in fold[::-1]], "xy", 0.86, 4.34, "lab_wall")


storey(S, "tank_kitchen", "tank_bath", ("lab_floor", "lab_wall"), ("tiles", "tiles"), dado=(None, "tank_bath"), high=(1.6, 2.9), trim=(None, "hall_cream"), day=(None, (13.6, 2.0)))
cooker(); supper(); pans(); tiles(); bath()
wet_edge(S, 1); wet_edge(S, -1)

if __name__ == "__main__":
    S.save()
