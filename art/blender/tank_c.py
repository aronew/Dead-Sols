"""A storey of the tank house: a study full of books, and a bedroom with an open wardrobe. REBUILD=1 art/place.sh tank_c"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, rect, rounded
from tank_kit import BACK, F, glow_floor, shadow, stand, storey, wet_edge

S = Place("tank_c", seed=13, palette="station")
WALL = BACK - 0.06
BOOKS = ("hall_cream", "hall_teal", "hall_cab", "navy_edge", "hall_cream", "ring", "theatre_board")


def books(p, x0, x1, y, z, h, lean=False):
    """A row of books: a few of one colour side by side, then the next few."""
    r = S.rng
    x, last = x0, None
    while x < x1 - 0.06:
        mat = r.choice([m for m in BOOKS if m != last]); last = mat
        n, w, k = r.randint(2, 5), r.uniform(0.10, 0.19), h * r.uniform(0.72, 0.98)
        for _ in range(n):
            if x + w > x1:
                return
            p.box(x, x + w - 0.008, y, y + 0.3, z, z + k * r.uniform(0.97, 1.0), mat, skip="kb")
            x += w
        if r.random() < 0.45:
            x += r.uniform(0.05, 0.30)


def shelf():
    """A shelf up to the ceiling, books from end to end."""
    x0, x1, y0, y1 = 2.3, 6.55, 4.45, WALL
    with S.part("books on the wall", sun=0) as p:
        p.mark(rect(x0, x1, 0.0, 4.62), y1, "wood_dark", 0.004)
        for x in (x0, 3.72, 5.12, x1 - 0.1):
            p.box(x, x + 0.1, y0, y1, 0, 4.62, "theatre_board", skip="kb")
        p.box(x0 - 0.06, x1 + 0.06, y0 - 0.06, y1, 4.62, 4.76, "theatre_board", skip="k")
        for z in (0.10, 1.00, 1.90, 2.80, 3.70):
            p.box(x0 + 0.1, x1 - 0.1, y0 + 0.02, y1, z - 0.07, z, "theatre_board", skip="k")
            for a, b in ((x0 + 0.12, 3.70), (3.84, 5.10), (5.24, x1 - 0.12)):
                books(p, a, b, y0 + 0.06, z, 0.78)


def chair():
    """An armchair and a reading lamp. Somebody has just got up."""
    with S.part("shadows under the furniture, left", sun=0, floor=1, line=0) as p:
        shadow(p, 3.2, 5.9, 2.1, 3.9)
    with S.part("armchair", sun=0) as p:
        x0, x1, y0, y1 = 3.45, 5.10, 2.4, 3.6
        p.extrude(rounded(x0, x1, 0.45, 2.25, 0.32, 5, "cd"), "xz", y1 - 0.25, y1, "hall_teal")
        p.box(x0 + 0.2, x1 - 0.2, y0, y1 - 0.2, 0.22, 0.86, "hall_teal")
        for a, b in ((x0 - 0.05, x0 + 0.33), (x1 - 0.33, x1 + 0.05)):
            p.extrude(rounded(a, b, 0.22, 1.24, 0.15, 4, "cd"), "xz", y0 - 0.06, y1 - 0.1, "hall_teal")
        for x in (x0 + 0.05, x1 - 0.17):
            p.box(x, x + 0.12, y0, y0 + 0.12, 0, 0.22, "wood_dark")
        p.extrude([(3.88, 0.90), (4.12, 1.02), (4.42, 1.02), (4.66, 0.90), (4.66, 0.94), (4.42, 1.06), (4.28, 1.04), (4.12, 1.06), (3.88, 0.94)], "xz", 2.62, 3.0, "hall_cream")       # an open book
    with S.part("reading lamp", sun=0) as p:
        x, y = 5.72, 3.3
        p.lathe(x, y, [(0.30, 0.0), (0.30, 0.06), (0.04, 0.10)], "frame", 16); p.tube([(x, y, 0.08), (x, y, 2.30)], 0.035, "frame", 8)
        p.lathe(x, y, [(0.56, 2.26), (0.30, 2.94)], "lantern_b", 20, caps=False)
    with S.part("reading lamp, light", sun=0, line=0) as p:
        y = 4.38
        p.mark([(5.72 - 0.5, 2.9), (5.72 + 0.5, 2.9), (6.55, 4.62), (3.35, 4.62)], y, "tank_glow", 0.0)
        p.mark([(3.2, 0.0), (6.55, 0.0), (6.45, 0.9), (5.72 + 0.62, 2.3), (5.72 - 0.62, 2.3), (3.9, 0.9)], y, "tank_glow", 0.0)
    with S.part("reading lamp, light on the floor", sun=0, line=0, floor=1) as p:
        glow_floor(p, 4.7, 1.8, 0, 2.4, 2.1)


def crates():
    """Crates on their sides make a shelf at the hole."""
    y = F + 0.05
    with S.part("shelf of crates", sun=0) as p:
        p.box(6.04, 7.96, 0.45, 0.62, 0.0, 1.85, "wood_dark", skip="tb")
        for x, z in ((6.04, 1.68), (6.96, 1.68), (7.86, 1.85)):           # nothing may stand right under the top: it would show through
            p.box(x, x + 0.10, y, 0.46, 0.0, z, "theatre_board", skip="kbt")
        p.box(6.04, 7.96, y, 0.46, 1.68, 1.85, "theatre_board", skip="kltr")
        for z in (0.0, 0.88):
            for a, b in ((6.14, 6.96), (7.06, 7.86)):
                p.box(a, b, y + 0.01, 0.46, z, z + 0.10, "theatre_board", skip="klr")
        for a, b, z in ((6.16, 6.94, 0.10), (7.08, 7.60, 0.10), (6.16, 6.70, 0.98), (7.08, 7.84, 0.98)):
            books(p, a, b, y + 0.16, z, 0.70)
    stand(S, "theatre_board", "theatre_board")


def garment(p, kind, x, y, z, w, h, mat):
    """Something on a hanger. x: its middle, z: the rail."""
    q = {"coat": [(0.0, -0.06), (0.22, -0.10), (0.46, -0.20), (0.56, -0.70), (0.42, -0.72), (0.38, -0.40), (0.46, -1.0), (-0.46, -1.0), (-0.38, -0.40), (-0.42, -0.72), (-0.56, -0.70), (-0.46, -0.20), (-0.22, -0.10)],
         "dress": [(0.0, -0.10), (0.20, -0.07), (0.28, -0.18), (0.20, -0.42), (0.56, -0.98), (0.30, -1.0), (0.10, -0.97), (-0.12, -1.0), (-0.34, -0.97), (-0.56, -0.98), (-0.20, -0.42), (-0.28, -0.18), (-0.20, -0.07)]}[kind]
    p.extrude([(x + a * w, z + b * h) for a, b in q], "xz", y - 0.03, y + 0.03, mat)
    p.wire([(x, y - 0.04, z - 0.10 * h), (x + 0.03 * w, y - 0.04, z - 0.96 * h)], 0.45)
    p.wire([(x, y, z - 0.09 * h), (x, y, z + 0.05)], 0.7)


def wardrobe():
    """It stands open, everything still hangs in it. It is low: a capsule can stand before it at x 17 (art/blender/capsule.py), and over that
    only wall is to be seen."""
    x0, x1, y0, y1, z1 = 15.75, 18.55, 3.95, WALL, 3.02
    with S.part("wardrobe", sun=0) as p:
        p.mark(rect(x0 + 0.1, x1 - 0.1, 0.16, z1 - 0.1), y1, "hall_dark", 0.004)
        p.box(x0, x0 + 0.1, y0, y1, 0.0, z1, "hall_cream", skip="kb"); p.box(x1 - 0.1, x1, y0, y1, 0.0, z1, "hall_cream", skip="kb")
        p.box(x0 + 0.1, x1 - 0.1, y0, y1, 0.0, 0.2, "hall_cream", skip="kblr"); p.box(x0 - 0.08, x1 + 0.08, y0 - 0.08, y1, z1, z1 + 0.14, "hall_cream", skip="k")
        for hinge, way in ((x0, -1), (x1, 1)):                             # its doors
            tip = (hinge + way * 0.62, y0 - 1.05)
            q = [(hinge, y0), tip, (tip[0] - way * 0.09, tip[1] - 0.04), (hinge - way * 0.09, y0 - 0.03)]
            p.extrude(q, "xy", 0.12, z1, "hall_cream")
        p.tube([(x0 + 0.1, 4.45, 2.70), (x1 - 0.1, 4.45, 2.70)], 0.035, "hall_gold", 6)
        for i, (k, m, h) in enumerate((("coat", "navy_edge", 1.95), ("dress", "hall_cream", 2.10), ("coat", "store_seat", 2.05), ("dress", "hall_teal", 1.85), ("coat", "unit", 2.0))):
            garment(p, k, 16.20 + 0.475 * i, 4.45 - 0.04 * (i % 2), 2.70, 0.62, h, m)


def bed():
    x0, x1, y0, y1 = 14.95, 18.05, 1.55, 2.95
    with S.part("shadows under the furniture, right", sun=0, floor=1, line=0) as p:
        shadow(p, x0 - 0.2, x1 + 0.3, y0 - 0.25, y1 + 0.2)
    with S.part("bed", sun=0) as p:
        p.box(x1, x1 + 0.14, y0 - 0.05, y1 + 0.05, 0.0, 1.55, "theatre_board"); p.box(x0 - 0.12, x0, y0 - 0.05, y1 + 0.05, 0.0, 0.92, "theatre_board")
        p.box(x0, x1, y0, y1, 0.24, 0.44, "theatre_board"); p.box(x0, x1, y0 + 0.02, y1, 0.44, 0.74, "hall_cream")
        p.extrude(rounded(x1 - 0.72, x1 - 0.06, 0.74, 1.04, 0.13, 4), "xz", y0 + 0.2, y1 - 0.2, "hall_cream")
        quilt = [(x0 + 0.02, 0.40), (x0 + 0.02, 0.84), (x0 + 0.5, 0.90), (x0 + 1.1, 0.86), (x0 + 1.55, 0.98), (x0 + 1.95, 0.84), (x0 + 2.05, 0.74), (x0 + 1.95, 0.52), (x0 + 1.6, 0.36), (x0 + 1.2, 0.46), (x0 + 0.7, 0.32)]
        p.extrude(quilt, "xz", y0 - 0.04, y1 + 0.02, "hall_teal")


storey(S, "tank_study", "tank_rose", ("theatre_board", "plaster"), ("boards", "boards"), broken=1, spots=((1, 1.8), (-1, 3.4)), day=(None, (13.4, 1.8)))
shelf(); chair(); crates(); wardrobe(); bed()
wet_edge(S, 1); wet_edge(S, -1)

if __name__ == "__main__":
    S.save()
