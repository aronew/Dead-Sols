"""The parking tower, its foot: the drive-in on the left, the platform in its pit, and the first cars on the right. See park.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import Place, circle, rect, rounded
from road_parts import way_sign

S = Place("park_foot", seed=40, palette="station")
S.wide(22)
F, L, R, BACK = T.F, T.L, T.R, T.BACK
OUT, PIT, END = 7.0, -0.90, L - T.RAIL - 0.03                              # so far it goes on beyond the tower, so deep the platform rests, and where the floor meets the rail
WALL = 5.2                                                                 # behind the drive-in
END2, NOOK = R + T.RAIL + 0.03, (15.4, 0.25)                               # where the rack begins, and how far the pit goes on behind the rail: to which x, to which depth
T.rails(S, PIT); T.cables(S, PIT); T.back_wall(S, 0.0)

# ------------------------------------------------------------------ the ground
with S.part("floor of the drive-in", sun=0, floor=1) as p:
    p.slab(T.floor_plan(0, -OUT, BACK), 0, 0.82, top="hall_floor", side="edge", rim="edge")
T.rim_again(S, "rim at the pier", T.PIER)
with S.part("paint on the floor", sun=0, floor=1) as p:
    line = lambda y, w, m: p.poly([(-OUT, y, 0.006), (L - 0.14, y, 0.006), (L - 0.14, y + w, 0.006), (-OUT, y + w, 0.006)], m)
    line(-0.62, 0.13, "hall_line"); line(2.75, 0.13, "hall_line"); line(2.10, 0.30, "stripe")
    p.face(p.pts([(5.1 + a, 0.85 + b, 0.007) for a, b in ((-1.5, -0.16), (0.3, -0.16), (0.3, -0.50), (1.5, 0.0), (0.3, 0.50), (0.3, 0.16), (-1.5, 0.16))]), "hall_red")
with S.part("red line", sun=0) as p:
    p.mark(rect(-OUT, END, -0.57, -0.40), F, "stripe", 0.01)
with S.part("under the tower", sun=0) as p:
    p.box(-OUT, L - 0.05, F + 0.20, BACK, -8, -0.80, "under", skip="tkb"); p.box(L - 0.05, R + 0.05, F + 0.20, 3.3, -8, PIT, "under", skip="kb")
    p.box(L, R, 3.3, BACK, -8, -0.01, "under", skip="kb", top="deck_low")
    p.box(R + 0.05, R + 0.10, NOOK[1], BACK, -8, -0.10, "under", skip="fkrtb")
    p.mark([(R + 0.05, -8), (22 + OUT, -8), (22 + OUT, -0.10), (END2, -0.10), (END2, PIT), (R + 0.05, PIT)], F + 0.20, "under", 0.0)
    T.hush(p, lambda a, b: a[1] < -1.2 and min(a[0], b[0]) > R + 0.04 and max(a[0], b[0]) < END2 + 0.01 and min(a[2], b[2]) > PIT - 0.01)
    for x in (-3.4, 3.2, 16.6, 23.0):
        p.box(x, x + 1.05, F + 0.05, F + 0.20, -8, -0.84 if x < L else -0.30, "under", skip="kb" if x > L else "tkb")
    for x in (9.4, 12.6):
        p.box(x - 0.22, x + 0.22, 0.2, 0.8, PIT, PIT + 0.2, "hall_cab", skip="b")                   # what the platform settles on

with S.part("behind the rail", sun=0, line=0) as p:                        # no lines, they would shine through it. The pit is wider here, for its wall would be drawn over the front of the platform (see rim_again)
    p.mark(rect(R + 0.05, END2, PIT, -0.10), F + 0.20, "under", 0.0)
    p.box(NOOK[0], NOOK[0] + 0.1, F + 0.20, NOOK[1], PIT, -0.02, "under", skip="fkrtb"); p.box(R + 0.05, NOOK[0], F + 0.20, NOOK[1], PIT - 0.1, PIT, "under", skip="fklrb")
    p.mark(rect(R, NOOK[0], PIT, -0.02), NOOK[1], "under", 0.0)

# ------------------------------------------------------------------ the first cars
with S.part("under the first rack", sun=0) as p:
    p.box(R + T.RAIL - 0.02, 22 + OUT, -1.20, BACK, -0.30, -0.02, T.STEEL, skip="kbl"); p.box(R, R + T.RAIL - 0.02, NOOK[1], BACK, -0.30, -0.02, T.STEEL, skip="kbr")
for z, q in ((0, dict(body="saloon", paint="park_olive", way=-1)), (3, dict(body="estate", paint="park_teal", way=1))):
    T.tray(S, 1, z)
    with S.part(f"car {z}", sun=0) as p:
        T.car(p, 1, z, **q)
T.second_row(S, 1, ("kei", 1, 4.6), ("saloon", -1, 5.6))

# ------------------------------------------------------------------ the drive-in: a calm wall, one lamp
with S.part("wall behind the drive-in", sun=0) as p:
    p.box(-OUT, L - 0.36, WALL, WALL + 0.3, 0, T.HIGH, "hall_post", skip="ktb"); p.box(-OUT, L - 0.36, WALL - 0.08, WALL, 0, 0.36, "hall_dark", skip="kb")
T.both_ways(S, "light on the wall", lambda p, at: p.mark([(at(a), b) for a, b in T.cut([(2.3, 0.36), (4.7, 0.36), (4.7 + T.SUN * 4.64, 5), (2.3 + T.SUN * 4.64, 5)], -OUT, L - 0.36, 0.36, 5)], WALL, "park_day", 0.02))
with S.part("lamp over the drive-in", sun=0) as p:
    p.box(4.1, 6.5, 1.75, 2.09, 4.30, 4.46, "frame"); p.box(4.17, 6.43, 1.80, 2.04, 4.19, 4.30, "lamp")
    for x in (4.5, 6.1):
        p.box(x - 0.025, x + 0.025, 1.89, 1.94, 4.46, T.HIGH, "frame", skip="tb")
with S.part("its light", sun=0, cast=0) as p:
    p.mark([(5.3 + 1.95 * i / 12, 3.7 - 3.34 * (i / 12) ** 2) for i in range(12, -13, -1)], WALL, "hall_pool", 0.03)
    p.mark([(3.0, 0.0), (7.6, 0.0), (6.43, 4.19), (4.17, 4.19)], 1.9, "hall_cone", 0.0)
with S.part("its light on the floor", sun=0, floor=1) as p:
    p.poly([(5.2 + 2.4 * math.cos(math.tau * i / 28), 1.5 + 2.3 * math.sin(math.tau * i / 28), 0.012) for i in range(28)], "hall_pool")

# ------------------------------------------------------------------ the way up: the brightest thing here. Two arms hold it out of the wall
with S.part("glow round the sign", sun=0, cast=0) as p:
    p.mark(rounded(8.72, 13.28, 2.32, 4.62, 0.40, 5), 3.52, "hall_pool", 0.0)
    p.mark([(9.2, 2.72), (12.8, 2.72), (13.5, 0.0), (8.5, 0.0)], 3.25, "hall_cone", 0.0)
with S.part("sign", sun=0) as p:
    way_sign(p, 11.0, 2.74, 3.45, "up", 1.7)
    for x in (9.8, 12.2):
        p.box(x - 0.06, x + 0.06, 3.45, BACK, 3.90, 4.02, T.STEEL, skip="fk")

# ------------------------------------------------------------------ what one needs to drive in
with S.part("barrier", sun=0) as p:                                        # it stands open
    x, y = 4.45, 3.4
    p.box(x - 0.20, x + 0.20, y, y + 0.45, 0, 1.12, "vend_a"); p.box(x - 0.26, x + 0.26, y - 0.06, y + 0.51, 1.12, 1.22, "frame")
    c, s = math.cos(math.radians(101)), math.sin(math.radians(101))
    for i in range(6):
        q = [(x + u * c - v * s, 0.98 + u * s + v * c) for u, v in ((i * 0.5, -0.075), (i * 0.5 + 0.5, -0.075), (i * 0.5 + 0.5, 0.075), (i * 0.5, 0.075))]
        p.extrude(q, "xz", y - 0.14, y - 0.04, "stripe" if i % 2 else "cloth")
    p.cyl((x, y - 0.16, 0.98), (x, y, 0.98), 0.14, "frame", 14)
with S.part("control box", sun=0) as p:
    x, y = 6.75, 2.95
    p.box(x - 0.06, x + 0.06, y, y + 0.12, 0, 0.95, "frame"); p.box(x - 0.20, x + 0.20, y - 0.06, y + 0.2, 0, 0.05, "frame")
    p.box(x - 0.25, x + 0.25, y - 0.10, y + 0.18, 0.95, 1.62, "hall_cab"); p.mark(rounded(x - 0.17, x + 0.17, 1.28, 1.52, 0.03, 2), y - 0.10, "crt_glow", 0.012)
    for i, m in enumerate(("lamp", "cloth", "hall_red")):
        p.mark(circle(x - 0.13 + 0.13 * i, 1.12, 0.045, 10), y - 0.10, m, 0.012)
with S.part("cones", sun=0) as p:
    for x, y in ((5.35, 3.35), (5.90, 3.75)):
        p.box(x - 0.26, x + 0.26, y - 0.26, y + 0.26, 0, 0.06, "vend"); p.lathe(x, y, [(0.20, 0.06), (0.135, 0.36), (0.09, 0.54), (0.045, 0.76)], "vend", 16, sides=["vend", "cloth", "vend"])

if __name__ == "__main__":
    S.save()
