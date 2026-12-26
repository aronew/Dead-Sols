"""The store for festival floats, its foot: the gate hall on the left, the platform in its pit, and the carp on the right. See fest.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place, circle, rect, rounded
from road_parts import way_sign

S = Place("fest_foot", seed=60, palette="station")
S.wide(22)
F, L, R, BACK = T.F, T.L, T.R, T.BACK
OUT, PIT, END = 7.0, -0.90, L - T.RAIL - 0.03                              # so far it goes on beyond the tower, so deep the platform rests, and where the floor meets the post
WALL = 5.2                                                                 # behind the gate hall
END2, NOOK = R + T.RAIL + 0.03, (15.4, 0.25)                               # where the shelf begins, and how far the pit goes on behind the post: to which x, to which depth
T.posts(S, PIT); T.ropes(S, PIT); T.back_wall(S, 0.0)

# ------------------------------------------------------------------ the ground
with S.part("floor of the gate hall", sun=0, floor=1) as p:
    p.slab(T.floor_plan(0, -OUT, BACK), 0, 0.82, top="hall_floor", side="edge", rim="edge")
T.rim_again(S, "rim at the pier", T.PIER)
with S.part("slabs of stone", sun=0, floor=1, cast=0, line=0.8) as p:
    for y in (0.35, 2.2):
        p.wire([(-OUT, y, 0.006), (L - 0.14, y, 0.006)], 0.42)
    for i in range(8):
        x = -5.6 + i * 1.86
        p.wire([(x, F + 0.12, 0.006), (x, 0.35, 0.006)], 0.42); p.wire([(x + 0.93, 0.35, 0.006), (x + 0.93, 2.2, 0.006)], 0.42); p.wire([(x, 2.2, 0.006), (x, WALL, 0.006)], 0.42)
with S.part("under the tower", sun=0) as p:
    p.box(-OUT, L - 0.05, F + 0.20, BACK, -8, -0.80, "under", skip="tkb"); p.box(L - 0.05, R + 0.05, F + 0.20, 3.3, -8, PIT, "under", skip="kb")
    p.box(L, R, 3.3, BACK, -8, -0.01, "under", skip="kb", top="hall_floor")
    p.box(R + 0.05, R + 0.10, NOOK[1], BACK, -8, -0.10, "under", skip="fkrtb")
    p.mark([(R + 0.05, -8), (22 + OUT, -8), (22 + OUT, -0.10), (END2, -0.10), (END2, PIT), (R + 0.05, PIT)], F + 0.20, "under", 0.0)
    T.hush(p, lambda a, b: a[1] < -1.2 and min(a[0], b[0]) > R + 0.04 and max(a[0], b[0]) < END2 + 0.01 and min(a[2], b[2]) > PIT - 0.01)
    for x in (-3.4, 3.2, 16.6, 23.0):
        p.box(x, x + 1.05, F + 0.05, F + 0.20, -8, -0.84 if x < L else -0.36, "under", skip="kb" if x > L else "tkb")
    for x in (9.4, 12.6):
        p.box(x - 0.22, x + 0.22, 0.2, 0.8, PIT, PIT + 0.2, T.BEAM, skip="b")                       # what the platform settles on
with S.part("behind the post", sun=0, line=0) as p:                        # no lines, they would shine through it. The pit is wider here, for its wall would be drawn over the front of the platform (see park.rim_again)
    p.mark(rect(R + 0.05, END2, PIT, -0.10), F + 0.20, "under", 0.0)
    p.box(NOOK[0], NOOK[0] + 0.1, F + 0.20, NOOK[1], PIT, -0.02, "under", skip="fkrtb"); p.box(R + 0.05, NOOK[0], F + 0.20, NOOK[1], PIT - 0.1, PIT, "under", skip="fklrb")
    p.mark(rect(R, NOOK[0], PIT, -0.02), NOOK[1], "under", 0.0)

# ------------------------------------------------------------------ the first float
with S.part("beam under the first float", sun=0) as p:
    a = R + T.RAIL - 0.02
    p.box(a, 22 + OUT, -1.24, BACK, -0.36, -0.02, T.BEAM, skip="kbl", top=T.BOARD); p.box(R, a, NOOK[1], BACK, -0.36, -0.02, T.BEAM, skip="kbr", top=T.BOARD)
    for i in range(7):
        x = 15.0 + i * 0.86
        p.wire([(x, -1.248, -0.19), (x, -1.248, -0.02)], 0.5)
    p.wire([(a, -1.248, -0.19), (22 + OUT, -1.248, -0.19)], 0.7)
T.straps(S, 1, (-0.52, 0.10)); T.straps(S, 0, (0.02, 0.50))
T.bay(S, 1, light=True, beam=False); T.carp(S, 1, -1)

# ------------------------------------------------------------------ the gate hall: a calm wall, one lamp, the curtain of the gate
with S.part("wall behind the gate hall", sun=0) as p:
    e = L - 0.36
    p.box(-OUT, e, WALL, WALL + 0.3, 0, T.HIGH, "plaster", skip="ktb"); p.box(-OUT, e, WALL - 0.07, WALL, 0, 1.10, T.BOARD, skip="kb"); p.box(-OUT, e, WALL - 0.10, WALL, 1.10, 1.24, T.BEAM, skip="k")
    p.box(-OUT, e, WALL - 0.13, WALL, 4.42, 4.70, T.BEAM, skip="k")
    for x in (-4.0, -0.4, 3.25, 7.5):
        p.box(x - 0.14, x + 0.14, WALL - 0.14, WALL, 0, T.HIGH, T.BEAM, skip="tbk")
    for i in range(1, 9):
        x = 3.25 + i * 0.47
        p.wire([(x, WALL - 0.08, 0.02), (x, WALL - 0.08, 1.08)], 0.4)
T.paper_lamp(S, "lamp in the gate hall", 5.95, 2.3, T.HIGH, 0.48, 1.65, WALL, k=1.2, ends=(-OUT, L - 0.40))                       # low enough to be seen under the curtain
with S.part("curtain of the gate", sun=0) as p:                            # high over her head
    y, z0, z1 = -1.12, 3.42, 4.52
    p.box(0.0, L - T.RAIL + 0.02, -1.30, -0.98, z1, z1 + 0.30, T.BEAM, skip="k"); p.cyl((0.0, y, z1 - 0.10), (L - T.RAIL, y, z1 - 0.10), 0.045, "wood_top", 10)
    a, w = 2.42, 1.035
    for i in range(5):
        u = a + i * w
        q = [(u + 0.02, z1 - 0.06), (u + w - 0.02, z1 - 0.06), (u + w - 0.03 + 0.02 * (i % 2), z0 + 0.03 * ((i * 2) % 3)), (u + w * 0.5, z0 - 0.03), (u + 0.03, z0 + 0.03 * ((i + 1) % 2))]
        p.extrude(q, "xz", y - 0.02, y + 0.02, "fest_indigo")
        x, z = u + w / 2, (z0 + z1) / 2 - 0.02                             # on every cloth a wave
        for r, m in ((0.30, "cloth"), (0.225, "fest_indigo"), (0.15, "cloth"), (0.075, "fest_indigo")):
            p.mark([(x + r * c, z - 0.12 + r * s) for c, s in circle(0, 0, 1, 18, 0, 180)], y - 0.02, m, 0.012 + 0.006 * round((0.30 - r) / 0.075))

# ------------------------------------------------------------------ the way up: the brightest thing here. Two arms hold it out of the wall
with S.part("glow round the sign", sun=0, cast=0) as p:
    p.mark(rounded(8.72, 13.28, 2.32, 4.62, 0.40, 5), 3.52, "hall_pool", 0.0)
    p.mark([(9.2, 2.72), (12.8, 2.72), (13.5, 0.0), (8.5, 0.0)], 3.25, "hall_cone", 0.0)
with S.part("sign", sun=0) as p:
    way_sign(p, 11.0, 2.74, 3.45, "up", 1.7)
    for x in (9.8, 12.2):
        p.box(x - 0.06, x + 0.06, 3.45, BACK, 3.90, 4.02, T.BEAM, skip="fk")

# ------------------------------------------------------------------ a hand cart, with paper for the makers upstairs
with S.part("hand cart", sun=0) as p:
    x, y0, y1, r = 4.55, 2.75, 3.75, 0.56
    p.box(x - 1.25, x + 1.05, y0 + 0.10, y1, 0.70, 0.80, "wood"); p.box(x - 1.25, x + 1.05, y0 + 0.08, y0 + 0.14, 0.80, 1.08, "wood")
    p.box(x - 1.25, x - 1.18, y0 + 0.08, y1, 0.80, 1.08, "wood"); p.box(x + 0.98, x + 1.05, y0 + 0.08, y1, 0.80, 1.08, "wood")
    for u in (0.60, 0.98):
        T.bar(p, [(x + 1.0, 0.70 + 0.06), (x + 2.10, 0.98)], 0.07, y0 + 0.16 + (u - 0.60), y0 + 0.22 + (u - 0.60), T.BEAM)
    T.bar(p, [(x + 0.92, 0.0), (x + 0.92, 0.72)], 0.07, y0 + 0.16, y0 + 0.23, T.BEAM)
    p.extrude([circle(x - 0.25, r, r, 30), circle(x - 0.25, r, r - 0.10, 30)], "xz", y0 - 0.04, y0 + 0.05, T.RED)
    for i in range(6):
        a = math.pi * i / 6 + 0.2
        T.bar(p, [(x - 0.25 - (r - 0.08) * math.cos(a), r - (r - 0.08) * math.sin(a)), (x - 0.25 + (r - 0.08) * math.cos(a), r + (r - 0.08) * math.sin(a))], 0.05, y0 - 0.01, y0 + 0.02, T.RED)
    p.cyl((x - 0.25, y0 - 0.10, r), (x - 0.25, y0 + 0.02, r), 0.10, "hall_cab", 14)
with S.part("rolls of paper on it", sun=0) as p:
    for u, v, m in ((-0.92, 1.02, "cloth"), (-0.50, 1.02, "banner"), (-0.08, 1.02, "cloth"), (0.34, 1.02, "fest_indigo"), (0.72, 1.02, "cloth"), (-0.71, 1.38, "cloth"), (-0.29, 1.38, "cloth_c"), (0.13, 1.38, "cloth"), (-0.50, 1.74, "bush"), (-0.08, 1.74, "cloth")):
        p.cyl((x + u, y0 + 0.18, v), (x + u, y1 - 0.05, v), 0.205, m, 18, cap=m); p.mark(circle(x + u, v, 0.07, 12), y0 + 0.18, "wood_top", 0.01)

if __name__ == "__main__":
    S.save()
