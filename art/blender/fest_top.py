"""The store for festival floats, its top: in the open. A small tiled roof on four posts shelters the winch over the shaft, paper lanterns
hang on a rope from pole to pole, and opposite the way out the last float waits under a waxed cloth. See fest.py."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from parts import sag, smooth
from place_kit import RIM, Place, circle, rect

S = Place("fest_top", seed=67, palette="station")
S.wide(22)
F, L, R, BACK, OUT, HIGH = T.F, T.L, T.R, T.BACK, 7.0, 5.0
S.mirror(-4, 26, 0, 14, deep=BACK)
S.dry(R, 22, 3.0, -8, 12); S.dry(11.4, 22, 3.0, -8, -2)                    # the deck over the last float keeps it dry, and the nearest strokes of the rain do not pass before it
T.drops_only(S, (R, 22, 2.0, 3.3))
TOP, DRUM, THICK = 5.55, 4.45, 0.50                                        # the posts, how high the middle of the winch lies, and half its thickness

T.posts(S, T.LOW, TOP); T.ropes(S, T.LOW, DRUM); T.back_wall(S, T.LOW, 0.0)
T.girder(S, 1); T.straps(S, 0, (T.LOW + 0.10, T.LOW + 0.72))
with S.part("ceiling of the storey below", sun=0) as p:
    p.box(0.0, L - T.RAIL + 0.02, -1.20, BACK, T.LOW, -0.84, T.BEAM, skip="kt")

# ------------------------------------------------------------------ the way out: a plain wooden roof
with S.part("roof floor", floor=1) as p:
    p.slab(T.floor_plan(0, -OUT, BACK), 0, 0.82, top="wood", side=T.BEAM, rim="edge")
T.rim_again(S, "rim at the pier", T.PIER, sun=1)
T.planks(S, "boards of the roof", -OUT, L - 0.18, F + RIM, BACK - 0.1, step=0.80, sun=1)
with S.part("roof behind the last float") as p:
    p.box(R + T.RAIL - 0.02, 22 + OUT, 1.3, BACK, -0.3, -0.01, T.BEAM, top="wood")
with S.part("rail at the back") as p:                                      # posts and two bars: the sky shows between them
    y = BACK - 0.15
    for z0, z1 in ((0.92, 1.06), (0.46, 0.56)):
        p.box(-OUT, 22 + OUT, y - 0.05, y + 0.05, z0, z1, T.BEAM)
    for i in range(19):
        x = -7.0 + i * 2.0
        p.box(x - 0.09, x + 0.09, y - 0.09, y + 0.09, -0.3, 1.18, T.BEAM, skip="b")
    p.box(-OUT, 22 + OUT, BACK, BACK + 0.2, -0.9, -0.02, T.BEAM, skip="b")

# ------------------------------------------------------------------ the roof over the winch: the one thing to look at up here
with S.part("frame of the roof") as p:
    for y0, y1 in ((-1.40, -1.10), (2.35, 2.60)):
        p.box(L - T.RAIL - 0.55, R + T.RAIL + 0.55, y0, y1, TOP, TOP + 0.30, T.BEAM)
    for s in (0, 1):
        a, b = T.sx(s, L - T.RAIL, L)
        p.box(a, b, -1.70, 2.90, TOP + 0.30, TOP + 0.52, T.BEAM)
        for y in (-1.38, 2.38):                                            # braces, flush with the post and the beam
            p.extrude([(T.mx(s, L + a), TOP - b) for a, b in ((0.0, 1.06), (1.06, 0.0), (0.83, 0.0), (0.0, 0.83))], "xz", y, y + 0.16, T.BEAM)
with S.part("small tiled roof") as p:
    z0, z1, y0, y1, ym, x0, x1 = TOP + 0.52, TOP + 2.15, -2.05, 3.25, 0.60, L - 1.25, R + 1.25
    prof = [(y0, z0 - 0.02), (y0, z0 + 0.20), (y0 + 1.0, z0 + 0.62), (y0 + 1.9, z0 + 1.10), (ym, z1), (2 * ym - y0 - 1.9, z0 + 1.10), (2 * ym - y0 - 1.0, z0 + 0.62), (y1, z0 + 0.20), (y1, z0 - 0.02), (ym, z1 - 0.42)]
    p.extrude(prof, "yz", x0, x1, "tile", side="wood_dark", sides=["tile_edge"] + ["tile"] * 6 + ["tile_edge", "wood_dark", "wood_dark"])
    n = 17
    for i in range(1, n):                                                  # rows of round tiles
        x = x0 + (x1 - x0) * i / n
        p.wire([(x, y - 0.012, z + 0.012) for y, z in prof[1:5]], 0.42)
        p.mark(circle(x, z0 + 0.10, 0.075, 10), y0, "tile", 0.012)
    p.box(x0 - 0.12, x1 + 0.12, ym - 0.20, ym + 0.20, z1 - 0.06, z1 + 0.30, "tile_edge")
    for s in (-1, 1):                                                      # the ends of the ridge turn up
        x = x1 if s > 0 else x0
        p.extrude([(x + s * a, z1 + b) for a, b in ((-0.10, 0.02), (0.16, 0.02), (0.42, 0.42), (0.40, 0.86), (0.16, 0.56), (-0.10, 0.36))], "xz", ym - 0.16, ym + 0.16, "tile_edge")
with S.part("winch", sun=0) as p:                                          # a thick wooden drum, the ropes wound round it at both ends
    y = T.ROPE
    for s in (0, 1):
        a, b = T.sx(s, L + 0.04, L + 0.30)
        p.box(a, b, y - 0.34, y + 0.34, DRUM - 0.95, TOP, T.BEAM, skip="t")
    p.cyl((L + 0.30, y, DRUM), (R - 0.30, y, DRUM), THICK - 0.09, T.BEAM, 26)
    for i in range(1, 6):                                                  # its staves
        a = math.radians(-60 + i * 27)
        p.wire([(L + 1.55, y - (THICK - 0.08) * math.cos(a), DRUM + (THICK - 0.08) * math.sin(a)), (R - 1.55, y - (THICK - 0.08) * math.cos(a), DRUM + (THICK - 0.08) * math.sin(a))], 0.5)
    for s in (0, 1):
        for i in range(9):
            a, b = T.sx(s, L + 0.36 + i * 0.13, L + 0.36 + (i + 1) * 0.13)
            p.cyl((a, y, DRUM), (b, y, DRUM), THICK, "cloth_c", 26)
        a, b = T.sx(s, L + 1.55, L + 1.68)
        p.cyl((a, y, DRUM), (b, y, DRUM), THICK + 0.16, T.RED, 28)
    a, b = 10.62, 11.38                                                    # the wheel with teeth that turns it
    p.cyl((a, y, DRUM), (b, y, DRUM), THICK + 0.10, T.IRON, 28)
    for i in range(16):
        t = math.tau * i / 16
        u, v = math.cos(t), math.sin(t)
        if u > -0.2:
            q = [(y - (THICK + 0.10) * u - 0.05 * v, DRUM + (THICK + 0.10) * v - 0.05 * u), (y - (THICK + 0.20) * u - 0.04 * v, DRUM + (THICK + 0.20) * v - 0.04 * u), (y - (THICK + 0.20) * u + 0.04 * v, DRUM + (THICK + 0.20) * v + 0.04 * u), (y - (THICK + 0.10) * u + 0.05 * v, DRUM + (THICK + 0.10) * v + 0.05 * u)]
            p.extrude(q, "yz", a + 0.08, b - 0.08, T.IRON)

# ------------------------------------------------------------------ paper lanterns on a rope, from pole to pole
Y = 4.6
poles = (3.55, 18.45)
with S.part("poles") as p:
    for x in poles:
        p.box(x - 0.07, x + 0.07, Y - 0.07, Y + 0.07, 0, 5.35, T.BEAM, skip="b"); p.box(x - 0.11, x + 0.11, Y - 0.11, Y + 0.11, 5.35, 5.45, "hall_cab")
ropes = [((3.55, Y - 0.08, 5.20), (L - 0.20, 2.62, 5.42), 0.50), ((18.45, Y - 0.08, 5.20), (R + 0.20, 2.62, 5.42), 0.50)]        # from a pole to the post at the back of the frame
hang = []
with S.part("rope for the lanterns") as p:
    for (xa, ya, za), (xb, yb, zb), drop in ropes:
        at = lambda t: (xa + (xb - xa) * t, ya + (yb - ya) * t, za + (zb - za) * t - drop * 4 * t * (1 - t))
        p.wire([at(i / 14) for i in range(15)], 1.2)
        hang += [at(t) for t in (0.18, 0.40, 0.62)]
for i, (x, y, z) in enumerate(hang):
    m = ("fest_paper", "fest_red", "fest_paper")[i % 3]
    with S.part(f"lantern {i}", sun=0) as p:
        T.ball(p, x, z - 0.54, 0.36, m, y, 0.36, high=0.40, n=22, hoops=2)
        for k in (0.10, 0.98):
            p.lathe(x, y, [(0.16, z - k - 0.03), (0.16, z - k + 0.04)], "frame", 14)
        p.wire([(x, y, z), (x, y, z - 0.08)], 1.0)
with S.part("their light", sun=0, cast=0) as p:
    for q in (hang[:3], hang[3:]):
        p.mark(T.oval(q[1][0] + 0.25 * (q[1][0] - 11) / 5, q[1][2] - 0.54, 1.75, 1.0, 36), Y + 0.5, "fest_halo", 0.0)
with S.part("light on the boards", sun=0, floor=1, cast=0) as p:
    p.poly([(5.8 + 2.5 * u, 3.6 + 1.7 * v, 0.014) for u, v in circle(0, 0, 1, 32)], "fest_warm")
with S.part("lamp over the shaft", sun=0) as p:                            # it hangs under the roof, behind her
    T.ball(p, 11.0, 3.06, 0.44, "fest_paper", 3.0, 0.44, high=0.47, n=24, hoops=2)
    for z in (2.58, 3.53):
        p.lathe(11.0, 3.0, [(0.19, z - 0.04), (0.19, z + 0.05)], "frame", 14)
    p.box(10.985, 11.015, 2.985, 3.015, 3.58, TOP, "frame", skip="tb")
with S.part("its light", sun=0, cast=0) as p:
    p.mark(T.oval(11.0, 3.06, 1.25, 1.25, 34), 3.6, "fest_halo", 0.0)

# ------------------------------------------------------------------ opposite: the last float, under a waxed cloth
T.cart(S, 1, 1.75, x=16.42, y=-0.76)
with S.part("tail of the last float", sun=0) as p:                         # what looks out: a fox
    tail = smooth([(17.55, 0.62), (18.02, 0.58), (18.40, 0.84), (18.55, 1.28), (18.49, 1.74), (18.29, 2.10), (17.98, 2.40), (18.00, 2.02), (17.90, 1.66), (17.76, 1.30), (17.55, 1.05)], 4, True)[:-1]
    p.extrude(tail, "xz", -0.62, -0.46, "hall_cab")
    tip = [(18.44, 1.86), (18.29, 2.10), (17.98, 2.40), (18.00, 2.02), (17.96, 1.82), (18.08, 1.92), (18.17, 1.76), (18.27, 1.93), (18.37, 1.79)]
    p.mark(tip, -0.62, "fest_cloth", 0.012)
with S.part("waxed cloth", sun=0) as p:
    left, right = [(14.34, 0.40), (14.38, 0.95), (14.52, 1.32), (14.80, 1.58), (15.06, 1.74)], [(16.50, 1.70), (16.70, 1.48), (17.00, 1.42), (17.40, 1.34), (17.72, 1.08), (17.92, 0.72), (18.00, 0.42)]
    ear = lambda x, e: [(x - e * 0.30, 1.76), (x - e * 0.17, 2.14), (x, 2.52), (x + e * 0.16, 2.14), (x + e * 0.29, 1.92)]
    over = smooth(left, 4) + ear(15.36, 1) + smooth([(15.72, 1.88), (15.86, 1.88)], 1) + ear(16.22, -1)[::-1] + smooth(right, 4)
    hem = [(18.00, 0.30), (17.76, 0.36), (17.52, 0.24), (17.22, 0.33), (16.90, 0.22), (16.56, 0.32), (16.22, 0.22), (15.88, 0.33), (15.54, 0.23), (15.18, 0.33), (14.84, 0.23), (14.56, 0.32), (14.32, 0.26)]
    y = -1.08
    p.extrude(over + hem, "xz", y, y + 0.05, "park_teal")                  # what one sees is a thin front: ears that ran into the depth would look like boxes
    low = [(u, max(3.38 - 1.18 * (3.38 - v), 0.47)) for u, v in smooth(left[1:] + [(15.40, 1.80), (15.80, 1.86), (16.20, 1.80)] + right[:-1], 3)]
    low = [(max(u, 14.72), v) for u, v in low]
    low = [q for i, q in enumerate(low) if i == 0 or q[0] > low[i - 1][0]]
    p.extrude([(14.72, 0.47)] + low + [(17.92, 0.47)], "xz", y + 0.36, 1.05, "park_teal")
    for q in ([(15.34, 1.92), (15.16, 1.26), (15.24, 0.36)], [(16.24, 1.92), (16.36, 1.16), (16.20, 0.34)], [(16.72, 1.38), (16.84, 0.9), (16.74, 0.34)], [(17.38, 1.28), (17.48, 0.8), (17.38, 0.36)]):
        r = smooth(q, 5)
        p.wire([(u, y - 0.014, v) for u, v in r], 0.6)
        p.mark([r[0]] + [(u - 0.02 - 0.16 * i / len(r), v) for i, (u, v) in enumerate(r)][1:] + r[:0:-1], y, "hall_shade", 0.008)
    for x in (15.72, 17.08):                                               # tied up with rope
        top = min(over, key=lambda q: abs(q[0] - x))[1]
        q = smooth([(x, top), (x + 0.03, 1.3), (x - 0.02, 0.28)], 5)
        p.extrude([(u - 0.04, v) for u, v in q] + [(u + 0.04, v) for u, v in q[::-1]], "xz", y - 0.05, y - 0.01, "cloth_c")
    q = smooth([(14.40, 1.00), (15.3, 0.88), (16.3, 0.92), (17.1, 0.86), (17.84, 0.98)], 5)
    p.extrude([(u, v - 0.04) for u, v in q] + [(u, v + 0.04) for u, v in q[::-1]], "xz", y - 0.09, y - 0.05, "cloth_c")
with S.part("deck over it", floor=2) as p:                                 # one can stand on it
    p.extrude([(R + T.RAIL + 0.03, -1.20), (20, -1.20), (20, 1.28), (R + T.RAIL + 0.33, 1.28)], "xy", 3 - RIM, 3, "wood_dark", front="wood", side="deck_lip")         # its end runs back out of sight of the shaft
with S.part("its end at the outer wall") as p:                             # the front of a floor sinks in there, so this bit is made twice
    p.box(18.6, 20, -1.205, 0, 3 - RIM, 3.004, "deck_lip", top="wood", skip="klrb"); p.wires += [(0, 4, T.QUIET), (4, 6, T.QUIET)]
with S.part("what carries it") as p:
    p.box(R + T.RAIL + 0.03, 20, -1.14, -0.96, 2.60, 3 - RIM, T.BEAM, skip="t"); p.box(14.6, 20, 1.10, 1.28, 0, 2.86, T.BOARD, skip="tb"); p.box(18.62, 18.88, -1.16, -0.92, 0, 2.60, T.BEAM, skip="tb")
    T.shoe(p, 1, 2.50, 2.86, -1.24, 1.0)

# ------------------------------------------------------------------ neighbours: few, pale, and the middle stays open
with S.part("house on the left", fog=0.42, line=0.55, cast=0) as p:
    p.box(-20, 1.0, 27, 36, -30, 0.6, "wall"); p.box(-20, 1.3, 26.7, 36, 0.6, 1.0, "plaster")
with S.part("block on the right", fog=0.50, line=0.5, cast=0) as p:
    p.box(25.5, 40, 38, 46, -30, 11.0, "wall"); p.box(29, 34, 39, 43, 11.0, 12.8, "wall")
    p.mark(rect(27.4, 28.2, -4, 9.6), 38, "pane"); p.mark(rect(34.4, 36.0, 6.6, 8.2), 38, "pane_dim")

if __name__ == "__main__":
    S.save()
