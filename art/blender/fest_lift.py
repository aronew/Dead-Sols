"""The platform of the store for festival floats: a wooden deck on ropes, with a low red rail behind. The game moves it. Its deck lies at
z = 0, where she stands on it. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import RIM, Place, circle, rect

S = Place("fest_lift", seed=66, palette="station")
S.wide(22)
S.mirror(4, 18, 0, 8, deep=T.BACK)                                         # it stands in the rain, so it is wet
T.drops_only(S)
A, B, Y0, Y1 = T.L + 0.05, T.R - 0.05, T.F, 2.9                            # its deck
H = 0.44                                                                   # how thick it is
GOLD = "hall_cab"

with S.part("deck", sun=0, floor=1) as p:
    p.slab([(A, Y0), (B, Y0), (B, Y1), (A, Y1)], 0, H, top="wood", side=T.RED, lip="lip", rim="edge", foot=T.BOARD)
T.rim_again(S, "ends of the rim", (A, A + 0.9, "l"), (B - 0.9, B, "r"))
T.planks(S, "boards of the deck", A + RIM, B - RIM, Y0 + RIM, Y1 - RIM)
with S.part("gold on the front", sun=0) as p:
    for a, b in ((A + 0.02, A + 0.62), (B - 0.62, B - 0.02)):              # fittings at its ends
        p.mark(rect(a, b, -H + 0.02, -RIM - 0.02), Y0, GOLD, 0.012)
        for x in (a + 0.14, b - 0.14):
            p.mark(circle(x, -0.28, 0.04, 8), Y0, "ink", 0.024)
    x = (A + B) / 2                                                        # three waves in the middle
    for i in (-1, 0, 1):
        for r, m in ((0.26, "cloth"), (0.19, T.RED), (0.12, "cloth")):
            p.mark([(x + i * 0.52 + r * a, -H + 0.03 + r * b) for a, b in circle(0, 0, 1, 14, 0, 180)], Y0, m, 0.012 + 0.006 * round((0.26 - r) / 0.07))
with S.part("beams", sun=0) as p:                                          # not where the pale rim lies before them, or they shine through it
    p.box(A + 0.12, B - 0.12, Y0 + 0.06, Y0 + 0.30, -0.66, -H, T.BEAM, skip="t")
    for i in range(6):
        x = A + 0.85 + i * (B - A - 1.7) / 5
        p.box(x - 0.13, x + 0.13, Y0 + 0.12, -0.35, -0.86, -0.66, T.BEAM, skip="t"); p.box(x - 0.13, x + 0.13, 0.6, Y1 - 0.12, -0.86, -H, T.BEAM, skip="t")
with S.part("shoes at the posts", sun=0) as p:
    for s in (0, 1):
        a, b = T.sx(s, T.L + 0.02, T.L + 0.18)
        p.box(a, b, -1.42, -0.88, -0.86, -H - 0.04, T.IRON)
with S.part("where the ropes hold it", sun=0) as p:
    for s in (0, 1):
        x = T.mx(s, T.L + 0.56)
        p.box(x - 0.17, x + 0.17, T.ROPE - 0.14, T.ROPE + 0.14, 0.01, 0.09, T.IRON, skip="b")
        p.lathe(x, T.ROPE, [(0.13, 0.09), (0.12, 0.30), (0.065, 0.66)], "cloth_c", 16)                                 # their ends, bound with twine
        for z, r in ((0.16, 0.130), (0.24, 0.126), (0.32, 0.118), (0.40, 0.106)):
            p.wire([(x - r * a, T.ROPE - r * b - 0.006, z) for a, b in ((-1, 0.05), (-0.6, 0.8), (0, 1), (0.6, 0.8), (1, 0.05))], 0.5)
with S.part("rail", sun=0) as p:                                           # low, behind her
    y, xs = Y1 - 0.22, [A + 1.15 + i * (B - A - 2.3) / 3 for i in range(4)]
    p.box(xs[0] - 0.30, xs[-1] + 0.30, y - 0.05, y + 0.05, 0.60, 0.72, T.RED); p.box(xs[0], xs[-1], y - 0.03, y + 0.03, 0.30, 0.38, T.RED)
    for x in xs:
        p.box(x - 0.07, x + 0.07, y - 0.07, y + 0.07, 0.01, 0.82, T.RED, skip="b"); p.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, 0.82, 0.90, GOLD)
        p.lathe(x, y, [(0.05, 0.90), (0.085, 0.96), (0.05, 1.04), (0.01, 1.09)], GOLD, 12)
for s in (0, 1):                                                           # two small lanterns at the ends of the rail
    x, y = T.mx(s, T.L + 1.20), Y1 - 0.22
    e = 1 if s == 0 else -1
    with S.part(f"lantern {s}", sun=0) as p:
        T.ball(p, x - 0.30 * e, 0.36, 0.20, "fest_paper", y - 0.02, 0.18, high=0.23, n=18, hoops=2)
        for z in (0.12, 0.58):
            p.lathe(x - 0.30 * e, y - 0.02, [(0.10, z - 0.02), (0.10, z + 0.03)], "frame", 12)
    with S.part(f"its light {s}", sun=0, floor=1, cast=0) as p:
        p.poly([(x - 0.30 * e + 0.85 * u, 2.0 + 0.62 * v, 0.012) for u, v in circle(0, 0, 1, 26)], "fest_warm")
with S.part("light under it", sun=0, cast=0) as p:
    for s in (0, 1):
        a = lambda q: [(T.mx(s, u), v) for u, v in q]
        p.mark(a([(T.L + 0.30, -0.70), (T.L + 0.66, -0.70), (T.L + 1.9, -3.2), (T.L + 0.05, -3.2)]), -0.7, "hall_cone", 0.0)
with S.part("lamps under it", sun=0) as p:
    for s in (0, 1):
        a, b = T.sx(s, T.L + 0.30, T.L + 0.66)
        p.box(a, b, Y0 + 0.02, Y0 + 0.14, -0.72, -0.60, "lamp")
with S.part("what shines on the wet boards", sun=0, line=0, cast=0) as p:  # seen only in the mirror of the wet deck: the floats left and right. It has no front
    for x0, x1, m in ((8.15, 9.25, "fest_red"), (9.35, 9.85, "fest_gold"), (12.15, 13.0, "fest_gold"), (13.1, 13.85, "fest_paper")):
        p.poly([(x1, 6.40, 0.45), (x0, 6.40, 0.45), (x0, 6.40, 2.3), (x1, 6.40, 2.3)], m)

if __name__ == "__main__":
    S.save()
