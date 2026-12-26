"""The platform of the parking tower: a steel tray for one car. The game moves it. Its plate lies at z = 0, where she stands on it. See park.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import RIM, Place

S = Place("park_lift", seed=46, palette="station")
S.wide(22)
S.mirror(4, 18, 0, 8, deep=T.BACK)                                         # it stands in the rain, so it is wet
T.drops_only(S)
A, B, Y0, Y1 = T.L + 0.05, T.R - 0.05, T.F, 2.9                            # its plate
H = 0.44                                                                   # how thick it is

with S.part("plate", sun=0, floor=1) as p:
    p.slab([(A, Y0), (B, Y0), (B, Y1), (A, Y1)], 0, H, top="deck", side="hall_cab", lip="lip", rim="edge", foot="deck_low")
T.rim_again(S, "ends of the rim", (A, A + 0.9, "l"), (B - 0.9, B, "r"))
with S.part("tracks for the wheels", sun=0, floor=1, line=0.6) as p:
    for y in (-0.80, 1.05):
        p.poly([(A + 0.2, y, 0.008), (B - 0.2, y, 0.008), (B - 0.2, y + 0.55, 0.008), (A + 0.2, y + 0.55, 0.008)], "deck_low")
    p.poly([(A + 0.05, 2.10, 0.008), (B - 0.05, 2.10, 0.008), (B - 0.05, 2.40, 0.008), (A + 0.05, 2.40, 0.008)], "stripe")
with S.part("stripes", sun=0) as p:
    T.stripes(p, A + 0.02, B - 0.02, -H + 0.02, -RIM - 0.02, Y0, 9, 0.9)
with S.part("ribs", sun=0) as p:                                           # not where the pale rim lies before them, or they shine through it
    p.box(A + 0.12, B - 0.12, Y0 + 0.06, Y0 + 0.26, -0.64, -H, T.STEEL, skip="t")
    for i in range(6):
        x = A + 0.85 + i * (B - A - 1.7) / 5
        p.box(x - 0.10, x + 0.10, Y0 + 0.12, -0.35, -0.86, -0.64, T.STEEL, skip="t"); p.box(x - 0.10, x + 0.10, 0.6, Y1 - 0.12, -0.86, -H, T.STEEL, skip="t")
with S.part("shoes at the rails, and where the cables hold it", sun=0) as p:
    for s in (0, 1):
        a, b = T.sx(s, T.L + 0.02, T.L + 0.18)
        p.box(a, b, -1.42, -0.88, -0.86, -H - 0.04, T.STEEL)
        c = T.mx(s, T.L + 0.56)
        p.box(c - 0.13, c + 0.13, 2.09, 2.31, 0.01, 0.42, T.STEEL, skip="b")
with S.part("lamps at the corners", sun=0) as p:
    for s in (0, 1):
        a, b = T.sx(s, T.L + 0.30, T.L + 0.66)
        p.box(a, b, Y0 + 0.02, Y0 + 0.14, -0.60, -0.48, "lamp")
        c = T.mx(s, T.L + 0.22)
        p.box(c - 0.10, c + 0.10, Y1 - 0.24, Y1 - 0.06, 0.01, 0.16, "lamp", skip="b")
with S.part("light under it", sun=0, cast=0) as p:
    for s in (0, 1):
        a = lambda q: [(T.mx(s, u), v) for u, v in q]
        p.mark(a([(T.L + 0.30, -0.60), (T.L + 0.66, -0.60), (T.L + 1.9, -3.2), (T.L + 0.05, -3.2)]), -0.7, "hall_cone", 0.0)

if __name__ == "__main__":
    S.save()
