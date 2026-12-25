"""What one finds at the end of a side way: a long dark case with brass corners, shut. case_open is the same one open. REBUILD=1 art/place.sh case"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place

W, Y0, Y1, SEAM, TOP = 1.24, 0.34, 1.14, 0.50, 0.80      # half its width, its front and its back, where the lid begins, its height
HULL, BRASS, LINING = "lab_frame", "store_brass", "theatre_velvet"


def lid(p, turn=0.0):
    """The lid, opened by so many degrees round the hinge at its back."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    at = lambda y, z: (Y1 + 0.02 + y * c + z * s, SEAM + 0.02 - y * s + z * c)
    deep, high = -(Y1 - Y0 + 0.06), TOP - SEAM - 0.02
    shape = [(deep, 0), (deep, high - 0.10), (deep + 0.10, high), (-0.10, high), (0, high - 0.10), (0, 0)]
    p.extrude([at(*q) for q in shape], "yz", -W - 0.03, W + 0.03, HULL)
    for x in (-W - 0.035, W - 0.185):                                     # brass on its corners
        grown = [(deep - 0.012, -0.004), (deep - 0.012, high - 0.09), (deep + 0.10, high + 0.012), (deep + 0.30, high + 0.012), (deep + 0.30, -0.004)]
        p.extrude([at(*q) for q in grown], "yz", x, x + 0.22, BRASS)
    if turn:
        rim, end = 0.09, 0.24
        a, b = at(deep + rim, -0.004), at(-rim, -0.004)
        p.poly([(-W + end, a[0], a[1]), (-W + end, b[0], b[1]), (W - end, b[0], b[1]), (W - end, a[0], a[1])], LINING)
        a, b = at(deep + rim, -0.012), at(-rim, -0.012)
        n = 8
        for i in range(n):                                                # quilted cloth
            x0, x1 = (-W + end + (2 * W - 2 * end) * q / n for q in (i, i + 1))
            p.wire([(x0, a[0], a[1]), (x1, b[0], b[1])], 0.32)
            p.wire([(x1, a[0], a[1]), (x0, b[0], b[1])], 0.32)
        for x in (-0.62, 0.62):                                           # the straps that held the weapon
            q = [at(deep + rim + 0.06, -0.02), at(-rim - 0.06, -0.02)]
            p.poly([(x - 0.06, *q[0]), (x - 0.06, *q[1]), (x + 0.06, *q[1]), (x + 0.06, *q[0])], BRASS)


def body(p, is_open):
    for x in (-0.95, 0.75):
        p.box(x, x + 0.20, Y0 + 0.04, Y1 - 0.04, 0.0, 0.06, "cable")
    p.box(-W, W, Y0, Y1, 0.05, SEAM, HULL, skip="t" if is_open else "")
    if is_open:
        r = 0.07
        p.box(-W, W, Y0, Y0 + r, SEAM - 0.02, SEAM, HULL); p.box(-W, W, Y1 - r, Y1, SEAM - 0.02, SEAM, HULL)
        p.box(-W, -W + r, Y0, Y1, SEAM - 0.02, SEAM, HULL); p.box(W - r, W, Y0, Y1, SEAM - 0.02, SEAM, HULL)
        p.poly([(-W + r, 0.70, 0.34), (W - r, 0.70, 0.34), (W - r, Y1 - r, 0.34), (-W + r, Y1 - r, 0.34)], LINING)
        p.poly([(-W + r, Y1 - r, 0.34), (W - r, Y1 - r, 0.34), (W - r, Y1 - r, SEAM - 0.02), (-W + r, Y1 - r, SEAM - 0.02)], LINING)
    for x in (-W - 0.012, W - 0.188):                                     # brass on its corners
        p.box(x, x + 0.20, Y0 - 0.012, Y0 + 0.20, 0.045, 0.24, BRASS)
    for x in (-0.94, -0.72):                                              # two red strokes, so it is known again
        p.mark([(x - 0.075, 0.06), (x + 0.045, 0.06), (x + 0.175, SEAM - 0.02), (x + 0.055, SEAM - 0.02)], Y0, "stripe")
    p.tube([(-0.26, Y0, 0.36), (-0.24, Y0 - 0.10, 0.31), (0.24, Y0 - 0.10, 0.31), (0.26, Y0, 0.36)], 0.032, "cable", 8)
    for x in (-0.52, 0.52):
        z = 0.24 if is_open else 0.40
        p.box(x - 0.075, x + 0.075, Y0 - 0.05, Y0, z, z + 0.24, BRASS)
        p.box(x - 0.045, x + 0.045, Y0 - 0.075, Y0 - 0.05, z + 0.05, z + 0.15, HULL)


def case(name, turn=0.0):
    S = Place(name, seed=21, palette="station")
    with S.part("body", sun=0, cast=0) as p:
        body(p, turn > 0)
    with S.part("lid", sun=0, cast=0) as p:
        lid(p, turn)
    with S.part("under it", sun=0, cast=0, line=0) as p:                  # its shadow on the floor
        p.poly([(1.42 * math.cos(a), 0.72 + 0.62 * math.sin(a), 0.012) for a in (math.radians(10 * i) for i in range(36))], "hall_shade")
    S.save()


if __name__ == "__main__":
    case("case")
