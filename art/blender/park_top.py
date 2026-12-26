"""The parking tower, its top: a roof in the open. The winch stands over the shaft, and opposite the way out the last car sleeps, half
under a sheet. See park.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from cars import CHROME, QUIET
from place_kit import RIM, Place, circle, rect

S = Place("park_top", seed=47, palette="station")
S.wide(22)
F, L, R, BACK, OUT = T.F, T.L, T.R, T.BACK, 7.0
S.mirror(-4, 26, 0, 14, deep=BACK)
S.dry(R, 22, 3.0, -8, 12)                                                  # the rack over the last car keeps it dry, and nothing drips off it before the car
S.dry(11.4, 22, 3.0, -8, -2)                                               # nor do the nearest strokes of the rain pass before it: they hang far in front, so they are seen further to the left
T.drops_only(S, (R, 22, 2.0, 3.3))
TOP, WHEEL, HUB = 5.9, 1.22, 7.98                                          # the portal, the cable wheels and how high their middle lies

T.rails(S, T.LOW, TOP); T.cables(S, T.LOW, HUB); T.back_wall(S, T.LOW, 0.0)
T.girder(S, 1)
with S.part("ceiling of the storey below", sun=0) as p:
    p.box(0.0, L - T.RAIL + 0.02, -1.20, BACK, T.LOW, -0.84, T.STEEL, skip="kt")

# ------------------------------------------------------------------ the way out: a plain roof, its red line goes to the door
with S.part("roof floor", floor=1) as p:
    p.slab(T.floor_plan(0, -OUT, BACK), 0, 0.82, top="hall_floor", side="edge", rim="edge")
T.rim_again(S, "rim at the pier", T.PIER, sun=1)
with S.part("paint on the roof", floor=1) as p:
    p.poly([(-OUT, 2.10, 0.006), (L - 0.14, 2.10, 0.006), (L - 0.14, 2.40, 0.006), (-OUT, 2.40, 0.006)], "stripe")
    q = [(-1.5, -0.16), (0.3, -0.16), (0.3, -0.50), (1.5, 0.0), (0.3, 0.50), (0.3, 0.16), (-1.5, 0.16)]
    p.face(p.pts([(5.1 - a, 0.85 + b, 0.007) for a, b in q[::-1]]), "hall_red")
with S.part("red line") as p:
    p.mark(rect(-OUT, L - T.RAIL - 0.03, -0.57, -0.40), F, "stripe", 0.01)
with S.part("roof behind the rack") as p:
    p.box(R, 22 + OUT, 1.3, BACK, -0.3, -0.01, "roof")
with S.part("parapet") as p:
    p.box(-OUT, 22 + OUT, BACK, BACK + 0.26, -0.6, 1.0, "hall_wall", skip="b"); p.box(-OUT, 22 + OUT, BACK - 0.07, BACK + 0.33, 1.0, 1.14, "hall_post")

# ------------------------------------------------------------------ the winch: the one thing to look at up here
with S.part("portal") as p:
    p.box(L - T.RAIL - 0.25, R + T.RAIL + 0.25, -1.40, -0.90, TOP, TOP + 0.42, "hall_cab"); p.box(L - T.RAIL - 0.25, R + T.RAIL + 0.25, 2.35, 2.60, TOP, TOP + 0.42, "hall_cab")
    for s in (0, 1):
        a, b = T.sx(s, L - T.RAIL, L)
        p.box(a, b, -0.90, 2.35, TOP + 0.06, TOP + 0.36, "hall_cab")
with S.part("cable wheels") as p:
    y = 2.2
    for s in (0, 1):
        x = T.mx(s, L + 0.45 + WHEEL)
        p.extrude([circle(x, HUB, WHEEL, 40), circle(x, HUB, WHEEL - 0.20, 40)], "xz", y - 0.12, y + 0.12, T.STEEL)
        for i in range(6):
            a = math.tau * i / 6 + 0.26
            T.bar(p, [(x + 0.1 * math.cos(a), HUB + 0.1 * math.sin(a)), (x + (WHEEL - 0.15) * math.cos(a), HUB + (WHEEL - 0.15) * math.sin(a))], 0.11, y - 0.05, y + 0.05, T.STEEL)
        p.cyl((x, y - 0.24, HUB), (x, y + 0.36, HUB), 0.21, "hall_cab", 16)
        p.extrude([(x - 0.46, TOP + 0.42), (x + 0.46, TOP + 0.42), (x + 0.13, HUB), (x - 0.13, HUB)], "xz", y + 0.18, y + 0.32, "hall_cab")
with S.part("lamp under the portal", sun=0, cast=0) as p:
    p.box(10.45, 11.55, 2.30, 2.62, TOP - 0.10, TOP, T.STEEL); p.box(10.52, 11.48, 2.34, 2.58, TOP - 0.22, TOP - 0.10, "lamp")
with S.part("its light", sun=0, cast=0) as p:
    p.mark([(10.52, TOP - 0.22), (9.15, 0.0), (12.85, 0.0), (11.48, TOP - 0.22)], 2.32, "hall_cone", 0.0)

# ------------------------------------------------------------------ opposite: the last car, half under a sheet
def only(p, since, a, b, c):
    """Of what was drawn into p since then only that stays where a x + b z <= c. The cut gets no line."""
    faces, wires = since
    side, cuts = [a * v[0] + b * v[2] - c for v in p.v], {}

    def at(i, j):
        k = (min(i, j), max(i, j))
        if k not in cuts:
            t = side[i] / (side[i] - side[j])
            p.v.append(tuple(u + (v - u) * t for u, v in zip(p.v[i], p.v[j]))); cuts[k] = len(p.v) - 1
        return cuts[k]
    f, m, sm, w = [], [], [], []
    for q, mat, smooth in zip(p.f[faces:], p.mat[faces:], p.smooth[faces:]):
        out = []
        for i, j in zip(q, q[1:] + q[:1]):
            if side[i] <= 0:
                out.append(i)
            if side[i] * side[j] < 0:
                out.append(at(i, j))
        if len(out) > 2:
            f.append(tuple(out)); m.append(mat); sm.append(smooth)
            w += [(i, j, QUIET) for i, j in zip(out, out[1:] + out[:1]) if i >= len(side) and j >= len(side)]
    for i, j, k in p.wires[wires:]:
        if side[i] <= 0 or side[j] <= 0:
            w.append((i if side[i] <= 0 else at(i, j), j if side[j] <= 0 else at(i, j), k))
    p.f[faces:], p.mat[faces:], p.smooth[faces:], p.wires[wires:] = f, m, sm, w


T.tray(S, 1, 0, under=True)
OFF = 0.55                                                                 # so much nearer to the shaft it stands than the cars below: the wall on the right would swallow its tail
Z = lambda z: 17.16 - OFF + (1.56 - z) * 0.44                              # the edge of the sheet: x at a height
LAST = dict(body="saloon", paint="park_cream", way=-1, shift=OFF)
with S.part("last car") as p:
    for below in (False, True):                                            # what the sheet covers is not there, for its lines would shine through
        since = len(p.f), len(p.wires)
        T.car(p, 1, 0, **LAST)
        k = -1 if below else 1
        only(p, since, k, k * 0.44, k * Z(0))
        if below:
            only(p, since, 0, 1, 0.33)
    car = p
with S.part("sheet") as p:
    over = [(17.08, 1.505), (17.40, 1.53), (17.88, 1.54), (18.02, 1.52), (18.14, 1.42), (18.27, 1.26), (18.42, 1.12), (18.60, 1.02), (18.80, 0.99), (19.08, 0.98), (19.22, 0.94), (19.30, 0.84), (19.33, 0.62), (19.41, 0.32)]
    hem = [(19.30, 0.27), (19.12, 0.28), (18.99, 0.35), (18.82, 0.29), (18.62, 0.28), (18.48, 0.36), (18.30, 0.30), (18.10, 0.30), (17.98, 0.37), (17.82, 0.31), (17.64, 0.33)]
    edge = [(17.58, 0.52), (17.48, 0.72), (17.38, 0.92), (17.27, 1.14), (17.16, 1.36)]
    over, hem, edge = ([(x - OFF, z) for x, z in q] for q in (over, hem, edge))
    y = T.CAR - 0.10
    p.extrude(over + hem + edge, "xz", y, T.CAR + 1.80, "park_teal")
    for (a, b), (c, d) in (((17.98, 1.47), (17.96, 0.37)), ((17.40, 1.48), (17.78, 0.34)), ((18.55, 1.00), (18.48, 0.37)), ((19.18, 0.92), (18.99, 0.36))):
        a, c = a - OFF, c - OFF
        p.mark([(a, b), (c - 0.10, d - 0.02), (c + 0.07, d - 0.03)], y, "hall_shade", 0.012)
        p.wire([(a, y - 0.014, b), ((a + c) / 2 + 0.03, y - 0.014, (b + d) / 2), (c, y - 0.014, d)], 0.55)
    p.wire([(18.86 - OFF, y - 0.014, 0.96), (18.80 - OFF, y - 0.014, 0.60)], 0.4)
    sheet = p
with S.part("rack over it", floor=2) as p:                                 # one can stand on it
    p.extrude([(R + T.RAIL + 0.03, -1.20), (20, -1.20), (20, 1.28), (R + T.RAIL + 0.33, 1.28)], "xy", 3 - RIM, 3, "deck_low", front="deck", side="deck_lip")      # its end runs back out of sight of the shaft
with S.part("its end at the outer wall") as p:                             # the front of a floor sinks in there, so this bit is made twice
    p.box(18.6, 20, -1.205, 0, 3 - RIM, 3.004, "deck_lip", top="deck", skip="klrb"); p.wires += [(0, 4, QUIET), (4, 6, QUIET)]
with S.part("what carries it") as p:
    p.box(R + T.RAIL + 0.03, 20, -1.14, -1.0, 2.62, 3 - RIM, T.STEEL, skip="t"); p.box(14.60, 20, 1.10, 1.28, 0, 2.86, "deck_low", skip="tb"); p.box(18.60, 18.84, -1.16, -0.92, 0, 2.62, T.STEEL, skip="tb")
    T.shoe(p, 1, 2.50, 2.86, -1.24)                                   # and at the wall it rests in a shoe, like every rack below
T.lamp(S, 1, [(car, ("park_cream", CHROME)), (sheet, ("park_teal",))])

# ------------------------------------------------------------------ neighbours: few, pale, and the middle stays open
with S.part("house on the left", fog=0.38, line=0.55, cast=0) as p:
    p.box(-20, 3.4, 27, 36, -30, 4.6, "wall"); p.box(-20, 3.7, 26.7, 36, 4.6, 5.0, "plaster"); p.box(-3.2, 0.4, 29, 33, 5.0, 7.4, "wall")
    p.mark(rect(0.2, 1.7, 0.9, 2.7), 27, "pane_dim"); p.mark(rect(-3.0, -1.5, 0.9, 2.7), 27, "pane"); p.mark(rect(0.2, 1.7, -2.9, -1.1), 27, "pane")
with S.part("block on the right", fog=0.50, line=0.5, cast=0) as p:
    p.box(23.5, 38, 38, 46, -30, 13.5, "wall"); p.box(27, 32, 39, 43, 13.5, 15.4, "wall"); p.box(38, 52, 41, 47, -30, 8.0, "wall")
    p.mark(rect(25.2, 26.0, -4, 12.2), 38, "pane"); p.mark(rect(34.4, 36.0, 8.6, 10.2), 38, "pane_dim")

if __name__ == "__main__":
    S.save()
