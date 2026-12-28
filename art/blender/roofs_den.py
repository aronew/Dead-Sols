"""The lantern workshop under the first roof of the roofs, and the low way into it: a corner shop front whose roller shutters stand one cell open.

den(S) builds all of it into the roofs: the house, the shutters, the room, and the wall with its two windows that hides the room. That wall is a cover
(cover=1): the game takes it away while she is inside. In the room that is turned round there is no way in: the shutters are down to the floor, and
nothing says that there is anything behind them.

In the grid of game/rooms/roofs_01.json the hole is row 21, columns 10 to 12, the room is rows 18 to 21, columns 3 to 9. The round sign over the
shutters is a piece of its own (slide_off.py, slide_on.py): "signs" in the room file says where it hangs.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import crate, lantern, window
from place_kit import circle, rect

LOW, CEIL = -6, -2.0                                                      # the floor of the arcade, and the ceiling of the room
GAP = LOW + 1.24                                                          # the lower edge of the shutters
X0, X1, X2 = 2.64, 9.98, 12.6                                              # the room from X0 to X1, the hole on to X2, the corner of the house (no wall left of column 10: there she kneels up again)
J = X1 + 0.10                                                             # here the floor of the workshop meets the floor of the arcade, which lies on to it in roofs.py
FR, IN, BACK = -0.95, -0.65, 3.4                                          # the front of the house, the inner side of that wall, the back wall of the room
END = 2.0                                                                  # so far to the left the cover reaches: there the wall between two rooms stands before it
BOX = -3.32                                                               # the lower edge of the boxes the shutters roll up into
BAY = 2.45                                                                # how deep the hole is, seen from the front
GLOW = 6.75                                                               # over this spot hangs the paper fish that lights the room
SEAM = (-2.12, -1.86)                                                     # the band of stone round the house at the height of the ceiling


# ================================================================== the house, always there
def corner(S):
    """The house over the hole, and its two shutters: half shut, or, in the room that is turned round, down to the floor."""
    with S.part("first house: foot", tuck=1) as p:
        p.extrude([(-9, LOW - 14), (X2, LOW - 14), (X2, LOW - 0.72), (J, LOW - 0.72), (J, LOW - 0.28), (-9, LOW - 0.28)], "xz", FR, 5.4, "plaster", sides=["plaster", "plaster", "", "plaster", "", "plaster"])
        p.box(-9, 12.75, -1.1, 5.5, -9.4, -9.1, "stone")
        p.box(J, X2, -1.32, FR, LOW - 1.5, LOW - 0.72, "stone", skip="t")    # what carries the doorstep
        for x, h in ((10.6, 0.7), (11.9, 1.1)):
            p.drip(x, LOW - 1.5, FR, h, "plaster_drip")
    with S.part("first house: joint of the doorstep", cast=0, line=0, tuck=1) as p:
        p.box(J - 0.01, J + 0.11, FR + 0.02, 5.4, LOW - 0.9, LOW - 0.30, "plaster", skip="t")
    with S.part("first house") as p:
        p.extrude([(-9, CEIL), (X1, CEIL), (X1, BOX), (X2, BOX), (X2, -0.72), (-9, -0.72)], "xz", FR, IN, "plaster", sides=["plaster", "plaster", "plaster", "", "plaster", "plaster"])
        p.extrude([(FR, BOX), (BAY, BOX), (BAY, LOW), (5.4, LOW), (5.4, -0.72), (FR, -0.72)], "yz", X2 - 0.3, X2, "plaster", back=False, sides=["plaster"] * 5 + [""])
        p.box(-9, 12.75, -1.1, 5.5, *SEAM, "stone")
        p.box(-9, END, FR, IN, LOW - 0.28, CEIL + 0.06, "plaster", skip="tbr"); p.box(-9, END, -1.1, FR, LOW - 0.36, LOW + 0.10, "stone", skip="kr")
        for x, h in ((3.4, 0.7), (6.9, 0.8), (7.05, 0.4), (9.2, 0.6)):
            p.drip(x, -0.9, FR, h, "plaster_drip")
    with S.part("shutter posts", when=1) as p:
        p.box(X1, X1 + 0.34, -1.12, IN, GAP, SEAM[0], "stone")                 # it ends with them: under it the floor goes on behind the wall
    with S.part("shutter posts, down to the floor", when=2) as p:
        p.box(X1, X1 + 0.34, -1.12, IN, LOW, SEAM[0], "stone", skip="b")
    with S.part("shutter boxes") as p:
        p.extrude([(X1 + 0.34, -1.24), (X2 + 0.27, -1.24), (X2 + 0.27, BAY - 0.05), (X2, BAY - 0.05), (X2, FR), (X1 + 0.34, FR)], "xy", BOX - 0.06, BOX + 0.42, "deck")
        for x in (11.17, 12.02):
            p.wire([(x, -1.246, BOX - 0.06), (x, -1.246, BOX + 0.42)], 0.4)
        p.bolts([(x, BOX + 0.18) for x in (10.5, 11.0, 11.34, 11.85, 12.19, 12.7)], -1.24, 0.04, 0.4)
    shutters(S, "shutters", GAP, 7, when=1)
    shutters(S, "shutters, down", LOW, 10, when=2)
    house_shade(S)


def shutters(S, called, foot, n, when):
    """Both of them, round the corner, down to the height foot. n: how many slats."""
    y, x = FR + 0.12, X2 - 0.12
    with S.part(called, when=when) as p:
        p.box(X1 + 0.34, x, y, y + 0.06, foot + 0.14, BOX, "shutter", skip="t"); p.box(x - 0.06, x, y + 0.06, BAY - 0.05, foot + 0.14, BOX, "shutter", skip="t")
        for i in range(1, n):
            z = foot + 0.14 + (BOX - foot - 0.14) * i / n
            p.wire([(X1 + 0.34, y - 0.008, z), (x + 0.008, y - 0.008, z), (x + 0.008, BAY - 0.05, z)], 0.42)
        p.box(X1 + 0.34, x + 0.05, y - 0.05, y + 0.1, foot, foot + 0.14, "frame"); p.box(x - 0.1, x + 0.05, y + 0.1, BAY - 0.05, foot, foot + 0.14, "frame")
        for a in (10.72, 11.78):                                           # the handles one pulls it down by
            p.box(a, a + 0.3, y - 0.12, y - 0.05, foot + 0.03, foot + 0.10, "unit", skip="k")
        p.box(X2 - 0.2, X2 + 0.02, FR - 0.02, FR + 0.2, foot, BOX, "deck", skip="t")      # the rail in the corner ends where the shutters end
        if when == 2:                                                     # locked for a long time: a bar across, and what has been put down before it
            p.box(X1 + 0.40, x - 0.1, y - 0.14, y - 0.05, foot + 1.02, foot + 1.12, "frame", skip="k"); p.box(11.25, 11.55, y - 0.22, y - 0.12, foot + 0.86, foot + 1.16, "deck", skip="k")
    with S.part(called + ", paint", cast=0, line=0, when=when) as p:
        name(p, 11.40, -4.02 if when == 1 else -4.10, y - 0.004)
        for a, w, k in ((11.02, 0.17, 1.0), (11.36, 0.17, 1.0), (11.70, 0.15, 0.62), (12.05, 0.08, 1.0)):      # what is left of the stripes on the lower edge
            z = foot + 0.14 * (1 - k)
            p.mark([(a + 0.10 * (1 - k), z), (a + w, z), (a + w + 0.10 * k, foot + 0.14), (a + 0.10, foot + 0.14)], y - 0.05, "hazard", 0.004)


def name(p, x, z, y):
    """What the shutter says about the shop, long faded: a paper lantern."""
    w, h = 0.40, 0.46
    p.mark([(x + w * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), z + h * math.sin(a)) for a in (math.tau * i / 40 for i in range(40))], y, "unit", 0.004)
    for t in (-0.62, -0.21, 0.21, 0.62):
        k = w * math.sqrt(1 - t * t) ** 0.7 * 0.97
        p.mark(rect(x - k, x + k, z + h * t - 0.018, z + h * t + 0.018), y, "shutter", 0.007)
    for s in (-1, 1):
        p.mark(rect(x - 0.15, x + 0.15, z + s * (h + 0.045) - 0.045, z + s * (h + 0.045) + 0.045), y, "unit_dark", 0.004)


def house_shade(S):
    """What stands across the lane throws its shadow on the house: the side with the windows is quiet, and the corner with the low way stands in the light."""
    with S.part("shade of the house across", draw=0) as p:
        p.extrude([(-9, 1.0), (9.3, 1.0), (4.4, -7.3), (-9, -7.3)], "xz", -2.65, -2.55, "stone")


# ================================================================== what hides the room
def front(S):
    """The wall before the room, with its two windows. In the lit one hang lanterns: that is all one can know about it from outside."""
    with S.part("first house: wall", tuck=1, cover=1) as p:
        p.box(END, J, FR, IN, LOW - 0.28, CEIL + 0.06, "plaster", skip="tbl")
        p.box(END, J + 0.03, -1.1, FR, LOW - 0.36, LOW + 0.10, "stone", skip="kl")
        window(p, 3.4, -4.4, 1.5, 1.8, FR, "pane_lit", "wood", sill="stone"); window(p, 6.9, -4.4, 1.5, 1.8, FR, "pane_dim", "wood", blind=0.45, sill="stone")
        for x, z, r in ((3.78, -3.28, 0.21), (4.50, -3.42, 0.25)):
            p.mark([(x + r * math.copysign(abs(math.cos(a)) ** 0.7, math.cos(a)), z + 1.18 * r * math.sin(a)) for a in (math.tau * i / 28 for i in range(28))], FR, "warm_deep", 0.010)
            p.mark(rect(x - 0.012, x + 0.012, z + 1.18 * r, -2.60), FR, "warm_deep", 0.010)
        p.mark(p.blot(5.15, -4.9, 0.8, 0.6, 20), FR, "plaster_flake"); p.crack(8.9, -3.0, FR, 0.8)
        for x, h in ((5.3, 0.9), (6.4, 0.5), (9.0, 1.2)):
            p.drip(x, SEAM[0], FR, h, "plaster_drip")


# ================================================================== the way under the shutters
def hole(S):
    """The floor of the arcade goes on under them. One sees that it does: day falls in from the right, the light of the workshop from the left, and
    between them stands a plain wall, pale enough for her dark hair."""
    with S.part("under the shutters", sun=0, line=0.8, when=1) as p:
        p.box(X1 + 0.1, X2 - 0.3, BAY, BAY + 0.2, LOW, GAP + 0.6, "low_wall", skip="lrbt")
        p.box(X1 + 0.1, X2 - 0.3, BAY - 0.05, BAY, LOW, LOW + 0.2, "hall_dark", skip="lrb")
        p.box(X1 + 0.34, X2 - 0.18, FR + 0.2, BAY, GAP + 0.10, GAP + 0.4, "low_dark", skip="lr")
    with S.part("joints under the shutters", sun=0, floor=1, when=1) as p:
        p.wire([(X1, 0.95, LOW + 0.004), (13, 0.95, LOW + 0.004)], 0.45); p.wire([(11.4, -1.42, LOW + 0.004), (11.4, BAY, LOW + 0.004)], 0.35)
    with S.part("light under the shutters", sun=0, cast=0, floor=1, line=0, when=1) as p:
        for k, (q, m) in enumerate((([(J + 0.12, FR + 0.1), (X2 - 0.15, FR + 0.1), (X2 - 0.75, BAY), (J + 0.12, BAY)], "low_shade"),
                                    ([(J + 0.12, FR + 0.1), (11.25, FR + 0.1), (10.85, BAY), (J + 0.12, BAY)], "low_glow"),
                                    ([(X2 - 0.10, FR + 0.1), (X2 + 0.45, FR + 0.1), (X2 - 0.15, BAY), (X2 - 0.70, BAY)], "low_day"))):
            p.poly([(x, y, LOW + 0.010 + 0.004 * k) for x, y in q], m)
    with S.part("light on the wall under the shutters", sun=0, cast=0, line=0, when=1) as p:
        p.mark([(J, LOW + 0.2), (11.05, LOW + 0.2), (10.65, GAP + 0.1), (J, GAP + 0.1)], BAY, "low_glow", 0.01)


# ================================================================== the workshop
def paper(p, x, y, z, r, mat, n=16, ribs=5, h=2.3):
    """A lantern that stands on something, or its bare ribs (mat None)."""
    prof = [(r * (0.52 + 0.48 * math.sin(math.pi * i / 6)), z + 0.08 + h * r * i / 6) for i in range(7)]
    ring = lambda q, a0, a1: [(x + q[0] * 1.01 * math.cos(math.radians(a)), y - q[0] * 1.01 * math.sin(math.radians(a)), q[1]) for a in range(a0, a1 + 1, 20)]
    p.lathe(x, y, [(r * 0.45, z), (r * 0.45, z + 0.08)], "frame", 12)
    if mat:
        p.lathe(x, y, prof, mat, n)
        for q in prof[1:1 + ribs]:
            p.wire(ring(q, 10, 170), 0.4)
    else:
        for q in prof:
            p.wire(ring(q, 0, 360), 0.55)
        for a in range(0, 360, 45):
            p.wire([(x + q[0] * math.cos(math.radians(a)), y - q[0] * math.sin(math.radians(a)), q[1]) for q in prof], 0.55)
    p.lathe(x, y, [(r * 0.42, prof[-1][1]), (r * 0.42, prof[-1][1] + 0.08)], "frame", 12)


FISH = ((0.00, 0.30, 0.02), (0.05, 0.52, 0.02), (0.13, 0.76, 0.0), (0.24, 0.94, -0.01), (0.36, 1.0, -0.02), (0.49, 0.95, -0.01), (0.62, 0.80, 0.02), (0.75, 0.59, 0.06), (0.87, 0.38, 0.11), (1.0, 0.24, 0.17))      # along a paper fish: how thick it is there, and how far its back bends up


def fish(p, x, y, z, long, r):
    """A carp of paper on hoops, with light in it. It swims to the right. x, z: its middle. r: half as high as it is."""
    at = lambda t: x + long * (0.40 - 0.80 * t)
    n, rings = 20, []
    for t, k, up in FISH:
        rings.append(p.pts([(at(t), y - 0.72 * r * k * math.cos(a), z + up * long * 0.45 + r * k * math.sin(a)) for a in (math.tau * (j + 0.5) / n for j in range(n))]))
    for i, (A, B) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            a = math.degrees(math.tau * (j + 1) / n) % 360
            red = (i in (1, 2) and 35 < a < 145) or (i in (3, 4, 5) and (12 if i == 4 else 38) < a < 165) or (i in (7, 8) and a < 175)      # the cap on its head and the patches on its back
            p.face((A[j], B[j], B[(j + 1) % n], A[(j + 1) % n]), "lantern" if red else "lantern_b", True)
    p.face(rings[0], "warm_dark"); p.face(rings[-1][::-1], "lantern_b")
    for t, k, up in FISH[1:-1]:                                            # the hoops
        p.wire([(at(t), y - 0.73 * r * k * math.sin(math.radians(a)), z + up * long * 0.45 + 1.01 * r * k * math.cos(math.radians(a))) for a in range(8, 173, 12)], 0.42)
    k, top = 0.45 * long, z + r                                            # fins, thin paper on sticks
    for q, m, d in (([(at(0.26), top - 0.05 * r), (at(0.36), top + 0.42 * r), (at(0.50), top + 0.34 * r), (at(0.66), top - 0.02 * r), (at(0.50), top - 0.20 * r)], "lantern", 0.0),
                    ([(at(1.0), z + 0.17 * k + 0.20 * r), (at(1.10), z + 0.17 * k + 0.95 * r), (at(1.26), z + 0.17 * k + 1.30 * r), (at(1.16), z + 0.17 * k + 0.30 * r), (at(1.24), z + 0.17 * k - 0.55 * r), (at(1.08), z + 0.17 * k - 0.45 * r), (at(1.0), z + 0.17 * k - 0.18 * r)], "lantern", 0.0),
                    ([(at(0.24), z - 0.55 * r), (at(0.30), z - 1.22 * r), (at(0.42), z - 1.42 * r), (at(0.40), z - 0.62 * r)], "lantern_b", -0.55 * r),
                    ([(at(0.66), z - 0.55 * r), (at(0.72), z - 0.98 * r), (at(0.82), z - 0.98 * r), (at(0.78), z - 0.36 * r)], "lantern", -0.12 * r)):
        p.extrude(q, "xz", y + d - 0.015, y + d + 0.015, m)
    for a, b in ((0.12, 0.62), (0.0, 0.05), (-0.10, -0.30)):               # the sticks in its tail
        p.wire([(at(1.02), y - 0.02, z + 0.17 * k + a * r), (at(1.17), y - 0.02, z + 0.17 * k + b * r * 1.3)], 0.45)
    for a in (0.36, 0.46):
        p.wire([(at(a), y - 0.02, top - 0.04 * r), (at(a + 0.03), y - 0.02, top + 0.30 * r)], 0.4)
    e = (at(0.115), z + 0.20 * r)                                          # its eye, and the edge of its gill
    p.mark(circle(*e, 0.17 * r, 20), y - 0.60 * r, "cloth", 0.0); p.mark(circle(*e, 0.09 * r, 16), y - 0.60 * r, "ink", 0.01)
    p.wire([(at(0.20 + 0.035 * math.cos(math.radians(a))), y - 0.70 * r, z + 0.52 * r * math.sin(math.radians(a))) for a in range(-70, 71, 14)], 0.7)
    for s in (-0.10, 0.02):                                                # and its beard
        p.wire([(at(0.0), y - 0.2 * r, z + s * r), (at(-0.045), y - 0.22 * r, z + (s - 0.10) * r), (at(-0.05), y - 0.22 * r, z + (s - 0.32) * r)], 0.6)


def drawing(p, x, z, w, h, y, what, lean=0.0):
    """A sheet pinned to the wall: what is to become of the paper."""
    at = lambda a, b: (x + a * w - lean * b * h, z + b * h + lean * a * w)
    p.mark([at(-0.5, -0.5), at(0.5, -0.5), at(0.5, 0.5), at(-0.5, 0.5)], y, "den_paper", 0.004)
    if what == "fish":
        p.mark([at(a, b) for a, b in ((0.38, 0.04), (0.24, 0.20), (0.02, 0.24), (-0.18, 0.10), (-0.38, 0.28), (-0.32, 0.02), (-0.40, -0.18), (-0.18, -0.06), (0.04, -0.16), (0.26, -0.12))], y, "lantern", 0.010)
        p.mark(circle(*at(0.24, 0.07), 0.018, 10), y, "ink", 0.014)
    elif what == "lantern":
        p.wire([(q[0], y - 0.012, q[1]) for q in (at(0.30 * math.cos(math.tau * i / 20), 0.02 + 0.32 * math.sin(math.tau * i / 20)) for i in range(21))], 0.5)
        for b in (-0.16, 0.02, 0.20):
            p.wire([(at(-0.27, b)[0], y - 0.012, at(-0.27, b)[1]), (at(0.27, b)[0], y - 0.012, at(0.27, b)[1])], 0.4)
    else:                                                                  # two strokes of a broad brush, the ones on the banner outside
        for b in (-0.18, 0.12):
            q = [(-0.34, b - 0.10), (0.0, b - 0.06), (0.22, b + 0.06), (0.34, b + 0.24)]
            p.mark([at(*u) for u in q] + [at(a, c + 0.10 * (1 - k / 3)) for k, (a, c) in list(enumerate(q))[::-1]], y, "stripe", 0.010)
    p.mark(circle(*at(0.0, 0.44), 0.022, 8), y, "frame", 0.016)


def room(S):
    """The workshop: here the lanterns of the whole arcade are made. The largest of them, a paper carp, hangs over what she finds and lights it."""
    with S.part("workshop floor", sun=0, floor=1, when=1) as p:
        p.slab([(X0 - 0.3, FR), (J + 0.10, FR), (J + 0.10, BACK), (X0 - 0.3, BACK)], LOW, 0.3, top="small1_floor", side="edge", rim="edge")
        for y in (0.0, 0.9, 1.8, 2.7):
            p.wire([(X0, y, LOW + 0.005), (X1, y, LOW + 0.005)], 0.35)
        for i, y in enumerate((-0.45, 0.45, 1.35, 2.25, 3.05)):
            for x in ((4.1, 7.4) if i % 2 else (2.9, 5.8, 8.6)):
                p.wire([(x, y - 0.45, LOW + 0.005), (x, min(y + 0.45, BACK), LOW + 0.005)], 0.35)
    with S.part("workshop", sun=0, line=0.85, tuck=1, when=1) as p:
        p.box(X0 - 0.2, X1 + 0.3, BACK, BACK + 0.2, LOW, CEIL, "small1_wall"); p.box(X0 - 0.4, X1 + 0.3, IN, BACK, CEIL, CEIL + 0.1, "small1_wood")
        p.extrude([(IN, GAP), (BAY, GAP), (BAY, LOW), (BACK, LOW), (BACK, CEIL), (IN, CEIL)], "yz", X1, X1 + 0.3, "warm_dark", back=True)
        p.box(X0, X1, BACK - 0.05, BACK, LOW, LOW + 0.55, "small1_wood", skip="klrb")
    with S.part("workshop, end wall", sun=0, line=0.85, when=1) as p:      # (not tucked in: else the wall between two rooms shows through it)
        p.box(END - 0.3, X0, FR + 0.02, BACK, LOW - 0.02, CEIL, "small1_wood")
    with S.part("workshop timber", sun=0, when=1) as p:
        for x in (X0, 5.72, X1 - 0.24):
            p.box(x, x + 0.24, BACK - 0.2, BACK, LOW, CEIL, "small1_wood", skip="kb")
        p.box(X0, X1, BACK - 0.16, BACK, -2.36, -2.1, "small1_wood", skip="k")
        for y in (0.9, 2.3):                                               # rods the lanterns hang from to dry
            p.box(X0, X1, y, y + 0.12, -2.24, -2.12, "small1_wood")
    shelves(S); bench(S)
    with S.part("drawings on the wall", sun=0, cast=0, line=0.7, when=1) as p:
        drawing(p, 8.32, -3.42, 0.86, 0.62, BACK, "fish", 0.04); drawing(p, 8.98, -3.86, 0.46, 0.60, BACK, "lantern", -0.05); drawing(p, 8.20, -4.12, 0.44, 0.52, BACK, "strokes", -0.03)
    with S.part("the great lantern", sun=0, when=1) as p:                  # it waits for its paint
        paper(p, 8.78, 2.62, LOW, 0.60, "den_paper", 24, h=2.15)
    with S.part("folded lanterns", sun=0, line=0.85, when=1) as p:
        for i in range(5):
            p.lathe(7.62, 3.0, [(0.27, LOW + 0.10 * i), (0.30, LOW + 0.10 * i + 0.05), (0.27, LOW + 0.10 * i + 0.095)], ("den_paper", "lantern_b", "den_paper", "lantern", "den_paper")[i], 18)
    with S.part("workshop lanterns", sun=0, when=1) as p:                  # a sky of them, none like the next
        for x, y, q, c, m in ((3.12, 2.36, 0.24, 0.10, "lantern_b"), (3.62, 2.36, 0.30, 0.02, "den_paper"), (4.36, 2.36, 0.22, 0.16, "lantern"), (4.98, 2.36, 0.28, 0.04, "lantern_b"), (8.02, 2.36, 0.23, 0.05, "lantern"), (8.66, 2.36, 0.27, 0.0, "lantern_b"), (9.18, 2.36, 0.19, 0.10, "den_paper"),
                              (3.30, 0.96, 0.25, 0.10, "lantern"), (4.72, 0.96, 0.21, 0.02, "lantern_b"), (9.02, 0.96, 0.24, 0.12, "lantern_b")):
            lantern(p, x, y, -2.24, q, m, c)
    with S.part("the paper fish", sun=0, ride=(0.0, 0.055, 2.6), when=1) as p:      # it hangs from two cords, and the air moves it a little
        fish(p, GLOW, 0.96, -2.86, 2.70, 0.39)
        for x in (GLOW - 0.42, GLOW + 0.46):
            p.wire([(x, 0.96, -2.50), (x, 0.96, -2.10)], 0.7)
    with S.part("workshop shade", sun=0, cast=0, line=0, when=1) as p:     # where its light does not reach
        p.mark([(X0, CEIL), (GLOW - 1.5, CEIL), (X0 + 0.3, LOW + 0.6), (X0, LOW + 0.6)], BACK - 0.012, "hall_shade", 0.0)
        p.mark([(GLOW + 1.3, CEIL), (X1, CEIL), (X1, LOW + 1.9)], BACK - 0.012, "hall_shade", 0.0)
    with S.part("workshop light", sun=0, cast=0, floor=1, line=0, when=1) as p:
        for k, m in ((1.0, "small1_pool"), (1.32, "small1_glow")):
            p.poly([(GLOW + 1.95 * k * a, 0.85 + 0.98 * k * b, LOW + 0.008 + 0.002 * (k > 1)) for a, b in circle(0, 0, 1, 48)], m)
        for x, y, r, m in ((5.62, 2.05, 0.10, "stripe"), (5.86, 1.72, 0.06, "stripe"), (5.40, 1.50, 0.05, "cloth_b"), (3.0, 1.30, 0.08, "cloth_b")):      # paint that ran off the bench
            p.poly([(x + 1.3 * r * a, y + r * b, LOW + 0.014) for a, b in circle(0, 0, 1, 14)], m)
    with S.part("workshop light in the air", sun=0, cast=0, line=0, when=1) as p:
        p.mark([(GLOW - 2.1, LOW), (GLOW + 2.1, LOW), (GLOW + 0.85, -3.25), (GLOW - 0.95, -3.25)], 1.35, "small1_shaft", 0.0)
        p.mark([(GLOW + 1.75 * a, -2.95 + 0.92 * b) for a, b in circle(0, 0, 1, 48)], 1.38, "small1_halo", 0.0)


def shelves(S):
    """All along the left half of the wall: finished lanterns above, then paint and paper."""
    a, b = 2.90, 5.66
    with S.part("workshop shelves", sun=0, line=0.85, when=1) as p:
        for z in (-4.34, -3.50):
            p.box(a, b, 2.92, BACK, z, z + 0.08, "den_wood", top="den_wood_top")
            for x in (a + 0.12, (a + b) / 2, b - 0.20):
                p.extrude([(BACK, z), (BACK, z - 0.30), (2.96, z)], "yz", x, x + 0.08, "den_wood_dark")
        x = a + 0.10
        for w, m in ((0.19, "lantern_b"), (0.19, "lantern"), (0.24, "den_paper"), (0.19, "lantern_b"), (0.19, "lantern_b"), (0.24, "lantern"), (0.19, "den_paper")):
            paper(p, x + w, 3.16, -3.42, w, m, 12, h=1.62); x += 2 * w + 0.035
        x = a + 0.12                                                       # jars of paint, folded lanterns, rolls of paper
        for w, h, m in ((0.2, 0.32, "vend_b"), (0.2, 0.26, "den_straw"), (0.2, 0.34, "cloth_b"), (0.18, 0.24, "stripe"), (0.2, 0.30, "vend_a")):
            p.lathe(x + w / 2, 3.12, [(w / 2, -4.26), (w / 2, -4.26 + h), (w * 0.36, -4.26 + h + 0.04)], m, 12); x += w + 0.07
        for k, c in ((0.0, ("lantern_b", "den_paper", "lantern_b", "den_paper")), (0.62, ("lantern", "den_paper"))):
            for i, m in enumerate(c):
                p.lathe(4.32 + k, 3.14, [(0.25, -4.26 + 0.09 * i), (0.27, -4.26 + 0.09 * i + 0.045), (0.25, -4.26 + 0.09 * i + 0.085)], m, 16)
        for u, v in ((5.28, -4.16), (5.50, -4.16), (5.39, -3.97)):
            p.cyl((u, 2.96, v), (u, BACK, v), 0.10, "den_paper", 14, cap="warm_deep")
    with S.part("sticks in the corner", sun=0, line=0.85, when=1) as p:      # bamboo to bend hoops from
        for x, d, h in ((2.80, 0.10, 2.9), (2.90, 0.22, 2.6), (3.00, 0.16, 3.1), (2.74, 0.28, 2.4)):
            p.tube([(x + d, 1.5, LOW), (x - 0.02, 3.2, LOW + h)], 0.028, "den_straw", 6)


def bench(S):
    a, b = 3.10, 5.40
    with S.part("workbench", sun=0, when=1) as p:
        p.box(a, b, 1.75, 2.65, LOW + 0.86, LOW + 0.96, "den_wood", top="den_wood_top")
        for x in (a + 0.10, b - 0.22):
            p.box(x, x + 0.12, 1.82, 1.94, LOW, LOW + 0.86, "den_wood"); p.box(x, x + 0.12, 2.46, 2.58, LOW, LOW + 0.86, "den_wood_dark")
        p.box(a + 0.15, b - 0.15, 1.9, 2.5, LOW + 0.22, LOW + 0.28, "den_wood_dark", top="den_wood")
        crate(p, a + 0.30, 1.95, LOW + 0.28, 0.6, 0.36, 0.5, "den_straw")
        for q in (1.22, 1.46, 1.70):
            p.cyl((a + q, 1.92, LOW + 0.38), (a + q, 2.48, LOW + 0.38), 0.10, "den_paper", 14, cap="warm_deep")
        x = a + 0.24                                                       # brushes in a pot, and jars of red
        p.lathe(x, 2.1, [(0.10, LOW + 0.96), (0.12, LOW + 1.2)], "den_pot", 12)
        for u, v in ((-0.12, 0.34), (0.02, 0.40), (0.12, 0.30)):
            p.tube([(x, 2.1, LOW + 1.1), (x + u, 2.1, LOW + 1.2 + v)], 0.02, "den_wood_dark", 6)
        p.lathe(x + 0.36, 2.0, [(0.11, LOW + 0.96), (0.11, LOW + 1.08)], "stripe", 12); p.lathe(b - 0.32, 2.0, [(0.09, LOW + 0.96), (0.09, LOW + 1.12)], "cloth_b", 12)
    with S.part("one that is not done yet", sun=0, cast=0, when=1) as p:
        paper(p, 4.22, 2.15, LOW + 0.96, 0.34, None)
    with S.part("stool", sun=0, line=0.9, when=1) as p:
        x, y = 5.86, 2.30
        p.lathe(x, y, [(0.25, LOW + 0.58), (0.25, LOW + 0.68)], "den_wood", 18)
        for u, v in ((-0.16, -0.12), (0.16, -0.12), (0.0, 0.18)):
            p.tube([(x + u, y + v, LOW), (x + 0.6 * u, y + 0.6 * v, LOW + 0.60)], 0.035, "den_wood_dark", 6)


def den(S):
    corner(S); hole(S); room(S); front(S)
    S.dry(-9, 10.9, -0.72, -1.25, 5.4)                       # the rain blows in a little under the shutter
