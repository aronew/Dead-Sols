"""The carriage at the end of the line: a railway coach, cut open towards the viewer.

It is not a room but a piece of the platform: its left end is x = 0, its floor z = 0, and it is 24 long; the nose reaches a little further.
The game puts it on the track and lets it leave to the right. One walks in from the left without a step. The rails lie at z = -1.2.
"""
import math
import os
import random
import sys

from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import letters, stroke
from place_kit import RIM, Place, arc, circle, rect, rounded

S = Place("carriage", seed=71, palette="station")
S.wide(24)

FRONT, BACK = -1.5, 2.6                                    # the cut, and the far wall
END = 22.9                                                 # here the driver's cab begins
CEIL, ROOF, SILL = 4.6, 5.0, -0.5
RAIL = -1.2
LINE = (0.42, 1.18)                                        # the red line on the floor: from here to here into the picture
R = random.Random(5)

WALL, GLOW, WOOD, SEAT, BRASS, RED = "rail_wall", "rail_glow", "theatre_board", "store_seat", "theatre_gold", "hall_red"
WINDOWS = [(2.95, 5.75), (6.15, 8.95), (13.05, 15.85), (16.25, 19.05)]
DOORS = [(0.62, 2.12, 1), (9.75, 12.25, 2), (19.85, 21.45, 1)]      # from, to, how many leaves
BENCHES = [(2.65, 9.25), (12.75, 19.35)]
POSTS = [2.5, 9.4, 12.6, 19.5]
LOW, HIGH = 1.58, 3.34                                     # the windows
# the top of the roof, across: how deep, how high. One can get up there, so it is level where she runs and only swells a little behind her
TOP = [(FRONT + 0.3, ROOF), (0.15, ROOF), (0.55, ROOF + 0.045), (1.0, ROOF + 0.07), (1.5, ROOF + 0.06), (2.0, ROOF + 0.01), (2.45, ROOF - 0.08), (BACK + 0.2, ROOF - 0.20)]
HOOD = 24.2                                                # and here the nose begins to fall

S.dry(-0.3, 24, 4.7, -8, 2.7)


def panes():
    """Every opening of the far wall: windows, and the panes of the doors."""
    out = [rounded(a, b, LOW, HIGH, 0.30, 5) for a, b in WINDOWS]
    for a, b, n in DOORS:
        w = (b - a) / n
        out += [rounded(a + w * i + 0.26, a + w * (i + 1) - 0.26, 1.30, HIGH, 0.16, 4) for i in range(n)]
    return out


def cove(t):
    """The wall bends over into the ceiling. t: 0 at the wall, 1 at the ceiling."""
    a = math.pi / 2 * t
    return 1.55 + 1.05 * math.cos(a), 3.62 + (CEIL - 3.62) * math.sin(a)


def wide_of(q):
    return min(a for a, _ in q), max(a for a, _ in q)


# ================================================================== the body
def body():
    with S.part("floor", floor=1, sun=0) as p:
        p.slab([(0, FRONT), (END, FRONT), (END, BACK), (0, BACK)], 0, -SILL, top=WOOD, side="train", lip="lip", rim="train_frame")
        p.mark(rect(0, END, -0.47, -0.31), FRONT, RED)
        for x in (4.7, 9.4, 14.1, 18.8):
            p.wire([(x, FRONT - 0.01, -RIM), (x, FRONT - 0.01, SILL)], 0.5)
    with S.part("floor at the wall of the cab", floor=1, sun=0, line=0) as p:      # the rim runs all round: here the wall stands on it
        p.poly([(END - RIM - 0.02, FRONT + RIM, 0.002), (END + 0.02, FRONT + RIM, 0.002), (END + 0.02, BACK, 0.002), (END - RIM - 0.02, BACK, 0.002)], WOOD)
    with S.part("rim of the floor", sun=0, line=0, cast=0) as p:         # a floor lets what lies just behind it shine through its rim: here the wheels, when the picture climbs with her to the roof
        p.poly([(0, FRONT - 0.002, 0.002 - RIM), (END - 0.26, FRONT - 0.002, 0.002 - RIM), (END - 0.26, FRONT + RIM - 0.002, 0.002), (RIM, FRONT + RIM - 0.002, 0.002)], "lip")       # it stops short of the post at the cab
    with S.part("lines of the floor", floor=1, sun=0, line=0.5) as p:
        p.poly([(0, LINE[0], 0.006), (END, LINE[0], 0.006), (END, LINE[1], 0.006), (0, LINE[1], 0.006)], RED)
        p.poly([(RIM, FRONT + RIM, 0.005), (RIM + 0.30, FRONT + RIM, 0.005), (RIM + 0.30, 1.0, 0.005), (RIM, 1.0, 0.005)], "ferry_steel")       # beside it the narrow gap to the platform stays open
        for x in (RIM + 0.10, RIM + 0.20):
            p.wire([(x, FRONT + RIM, 0.009), (x, 1.0, 0.009)], 0.7)
    with S.part("roof") as p:
        q = [(0, 4.12), (0.20, 4.12)] + arc((0.20, 4.12), (0.20, CEIL), (0.75, CEIL), 6)[1:] + [(END, CEIL), (END, ROOF), (0.30, ROOF)] + arc((0.30, ROOF), (0, ROOF), (0, ROOF - 0.30), 5)[1:]
        p.extrude(q, "xz", FRONT, FRONT + 0.3, "train", side="train_frame", sides=["train_frame"] * 9 + ["train_roof"] * (len(q) - 9))
        p.mark(rect(0.0, END, 4.70, 4.78), FRONT, RED)
        p.box(0.28, 24.0, FRONT - 0.07, FRONT, ROOF - 0.10, ROOF + 0.02, "lip", skip="k")
        for x in (4.7, 9.4, 14.1, 18.8):
            p.wire([(x, FRONT - 0.01, CEIL), (x, FRONT - 0.01, ROOF - 0.1)], 0.5)
        p.extrude(TOP + [(BACK + 0.2, CEIL + 0.1), (FRONT + 0.3, CEIL + 0.1)], "yz", 0.2, 0.6, "train_top")      # not a floor: it has to hide the frame of the open end
    with S.part("top of the roof", floor=1) as p:
        p.extrude(TOP + [(BACK + 0.2, CEIL + 0.1), (FRONT + 0.3, CEIL + 0.1)], "yz", 0.6, HOOD, "train_top")
    with S.part("cooling boxes") as p:
        for x in (4.0, 14.7):
            p.extrude(rounded(x, x + 4.2, 5.10, 5.92, 0.16, 4, "cd"), "xz", 0.6, 2.0, "train_top", side="train_roof")
            p.box(x - 0.1, x + 4.3, 0.55, 2.05, 5.0, 5.16, "train_low")
            for k in range(2):
                a = x + 0.35 + 1.9 * k
                p.box(a, a + 1.6, 0.57, 0.6, 5.30, 5.74, "train_low", skip="k")
                for i in range(1, 6):
                    p.wire([(a + 0.06, 0.56, 5.30 + 0.44 * i / 6), (a + 1.54, 0.56, 5.30 + 0.44 * i / 6)], 0.5)
    with S.part("pantograph", line=0.8) as p:
        x = 10.9
        p.box(x - 0.9, x + 0.9, 0.22, 1.32, 5.0, 5.20, "train_low")
        for y in (0.34, 1.16):
            p.tube([(x + 0.55, y, 5.18), (x - 0.75, y, 6.55), (x + 0.45, y, 7.92)], 0.04, "deck", 6)
        p.tube([(x - 0.75, 0.29, 6.55), (x - 0.75, 1.21, 6.55)], 0.04, "deck", 6)
        for a in (x + 0.35, x + 0.62):
            p.tube([(a, -0.15, 7.84), (a, 0.08, 7.96), (a, 1.42, 7.96), (a, 1.65, 7.84)], 0.03, "deck", 6)


def under():
    """What it stands on: two bogies, the boxes between them, and the dark behind."""
    with S.part("dark under the floor", cast=0) as p:
        p.box(1.9, 23.8, 0.2, 2.3, -1.14, SILL + 0.02, "under", skip="t")
    with S.part("bogies") as p:
        for c in (4.1, 19.7):
            for x in (c - 1.2, c + 1.2):
                p.cyl((x, -0.78, RAIL + 0.44), (x, -0.92, RAIL + 0.44), 0.44, "far_rail", 22, cap="train_frame")
                for r in (0.34, 0.12):
                    q = circle(x, RAIL + 0.44, r, 16); p.wire([(a, -0.93, b) for a, b in q + q[:1]], 0.5)
                p.box(x - 0.2, x + 0.2, -1.12, -0.9, RAIL + 0.28, RAIL + 0.62, "train_low")
            p.extrude([(c - 1.75, -0.72), (c - 1.5, -0.86), (c - 0.62, -0.86), (c - 0.42, -0.98), (c + 0.42, -0.98), (c + 0.62, -0.86), (c + 1.5, -0.86), (c + 1.75, -0.72), (c + 1.75, -0.56), (c - 1.75, -0.56)],
                      "xz", -1.10, -0.94, "train_low")
            for x in (c - 0.22, c + 0.22):
                p.cyl((x, -1.16, -0.92), (x, -1.16, -0.54), 0.09, "train_frame", 8)
    with S.part("boxes under the floor") as p:
        for a, b, z, m in ((7.0, 8.9, -0.98, "train_low"), (9.2, 10.3, -0.90, "train_frame"), (12.4, 14.9, -1.0, "train_low"), (15.2, 16.4, -0.86, "train_frame")):
            p.box(a, b, -1.24, -0.12, z, SILL + 0.02, m, skip="tk")
            p.wire([(a + 0.12, -1.25, z + 0.1), (b - 0.12, -1.25, z + 0.1), (b - 0.12, -1.25, SILL - 0.06), (a + 0.12, -1.25, SILL - 0.06), (a + 0.12, -1.25, z + 0.1)], 0.45)
        p.cyl((10.6, -0.95, -0.80), (12.1, -0.95, -0.80), 0.21, "train_frame", 12)
        for x in (10.95, 11.75):
            p.box(x - 0.04, x + 0.04, -1.19, -0.75, -1.03, SILL, "train_low", skip="tk")
        for x in (23.4,):                                   # a step under the driver's door
            p.box(x - 0.24, x + 0.24, -1.3, -1.0, -0.98, -0.92, "train_low")
            for q in (x - 0.2, x + 0.2):
                p.box(q - 0.025, q + 0.025, -1.2, -1.14, -0.95, SILL, "train_low", skip="t")


# ================================================================== inside
def shell():
    """Far wall, ceiling and the two ends."""
    holes = panes()
    with S.part("far wall", sun=0, line=0.8) as p:
        p.extrude([rect(0.2, END + 0.1, 0, 3.62)] + holes, "xz", BACK, BACK + 0.16, WALL, side="train_frame")
        spots = [0.3] + [q for a, b, _ in DOORS for q in (a - 0.1, b + 0.1)] + [END]
        for a, b in zip(spots[::2], spots[1::2]):            # wood up to the windows
            p.box(a, b, BACK - 0.04, BACK, 0, 1.42, WOOD, skip="kb")
            p.box(a, b, BACK - 0.08, BACK, 1.42, 1.50, BRASS, skip="k")
        for q in holes[:4]:
            a, b = wide_of(q)
            p.extrude([rounded(a - 0.10, b + 0.10, LOW - 0.08, HIGH + 0.09, 0.37, 5), q], "xz", BACK - 0.06, BACK, WOOD, side=WOOD)
            p.box(a, b, BACK + 0.05, BACK + 0.12, 2.84, 2.91, "train_frame", skip="lr")
            for x in (a + 0.5, b - 0.5):
                p.box(x - 0.09, x + 0.09, BACK + 0.02, BACK + 0.05, 2.90, 2.97, BRASS, skip="k")
    with S.part("doors in the far wall", sun=0, line=0.8) as p:
        rest = holes[4:]
        for a, b, n in DOORS:
            w = (b - a) / n
            for i in range(n):
                q = rest.pop(0); u, v = a + w * i, a + w * (i + 1)
                p.extrude([rect(u + 0.02, v - 0.02, 0.04, 3.52), q], "xz", BACK - 0.05, BACK, WOOD, side="train_frame")
                s, t = wide_of(q)
                p.wire([(s, BACK - 0.06, 0.26), (t, BACK - 0.06, 0.26), (t, BACK - 0.06, 1.08), (s, BACK - 0.06, 1.08), (s, BACK - 0.06, 0.26)], 0.5)
                k = v - 0.13 if i == 0 else u + 0.13
                p.box(k - 0.035, k + 0.035, BACK - 0.12, BACK - 0.05, 1.05, 1.75, BRASS, skip="k")
            p.box(a - 0.12, b + 0.12, 2.12, BACK, 3.52, 3.98, WOOD, bottom=WOOD)
            p.box(a - 0.12, b + 0.12, 2.08, 2.12, 3.52, 3.58, BRASS, skip="k")
    with S.part("ceiling", sun=0, line=0.7) as p:
        q = [cove(i / 7) for i in range(8)]
        p.extrude(q + [(BACK + 0.16, CEIL), (BACK + 0.16, 3.62)], "yz", 0.2, END + 0.1, GLOW, smooth=True)
        p.box(0.3, END + 0.1, FRONT + 0.3, 1.56, CEIL, CEIL + 0.08, GLOW, skip="t")
        p.box(0.3, END, BACK - 0.05, BACK, 3.57, 3.64, BRASS, skip="k")
        for x in POSTS:
            p.wire([(x, a - 0.008, b - 0.008) for a, b in q] + [(x, FRONT + 0.3, CEIL - 0.008)], 0.6)
    with S.part("lamps", sun=0, line=0.6) as p:              # two thin lines of light under the ceiling
        for y, z in ((-0.8, 4.47), (1.36, 4.36)):
            for a, b in ((0.8, 7.6), (7.8, 15.0), (15.2, 22.4)):
                p.box(a, b, y - 0.07, y + 0.07, z, z + 0.085, "vend_glow", skip="t")
                for x in (a, b - 0.05):
                    p.box(x, x + 0.05, y - 0.08, y + 0.08, z - 0.01, CEIL, BRASS, skip="t")
    turn = Matrix.Translation((END, 0, 0)) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
    with S.part("wall of the cab", sun=0, line=0.8) as p:
        p.box(END, END + 0.12, FRONT + 0.16, BACK + 0.1, 0, CEIL, WALL)
        p.move = turn                                       # u runs from the far wall towards the viewer
        p.mark(rect(-2.6, 1.34, 0, 1.42), 0, WOOD); p.mark(rect(-2.6, 1.34, 1.42, 1.50), 0, BRASS)
        p.mark(rect(-0.62, 0.62, 0.03, 3.56), 0, WOOD, 0.012)
        p.mark(rounded(-0.34, 0.34, 1.62, 3.10, 0.14, 4), 0, "pane", 0.02)
        for a, b, c, d in ((-0.62, 0.62, 0.03, 3.56), (-0.38, 0.38, 0.26, 1.2)):
            p.wire([(a, -0.025, c), (a, -0.025, d), (b, -0.025, d), (b, -0.025, c)], 0.7)
        p.mark(rect(0.40, 0.47, 1.0, 1.5), 0, BRASS, 0.03)
    with S.part("open end") as p:                           # behind her stands the frame of the door that has slid aside
        far = [(0.98, 0), (BACK + 0.2, 0)] + TOP[::-1] + [(FRONT + 0.3, 4.12), (0.68, 4.12)] + arc((0.68, 4.12), (0.98, 4.12), (0.98, 3.82), 4)[1:]
        p.extrude(far, "yz", 0.02, 0.2, WALL, side="train_frame")
        p.extrude(far, "yz", 0, 0.02, "train", side="train_frame")
    with S.part("leaf of the end door", sun=0) as p:
        p.box(0.24, 0.32, 1.02, 2.3, 0.05, 3.9, WOOD)
    with S.part("bellows", sun=0, line=0.8) as p:
        for a, k in ((-0.31, 0.0), (-0.22, 0.07), (-0.13, 0.0), (-0.04, 0.07)):
            q = [(0.98, 0.02), (1.24 + k, 0.02), (1.24 + k, 4.16 + k), (1.02 + k, 4.38 + k), (-1.2, 4.38 + k), (-1.2, 4.12), (0.68, 4.12)] + arc((0.68, 4.12), (0.98, 4.12), (0.98, 3.82), 4)[1:]
            p.extrude(q, "yz", a, a + 0.08, "frame")
    with S.part("tail lamps", sun=0) as p:
        for y, z in ((-1.02, 4.62), (2.2, 4.42)):
            p.cyl((0.0, y, z), (-0.10, y, z), 0.13, "frame", 14); p.cyl((-0.10, y, z), (-0.13, y, z), 0.10, "store_tail", 14)


def furniture():
    for n, (a, b) in enumerate(BENCHES):
        back = lambda z: 2.34 + 0.16 * (z - 0.74) / 0.70
        with S.part(f"bench {n}", sun=0, line=0.8) as p:
            p.box(a, b, 1.95, BACK - 0.04, 0.02, 0.46, WOOD, skip="tk")
            for i in range(1, 5):
                p.wire([(a + 0.2, 1.94, 0.06 + 0.08 * i), (b - 0.2, 1.94, 0.06 + 0.08 * i)], 0.4)
            p.extrude([(1.66, 0.46), (BACK - 0.05, 0.46), (BACK - 0.05, 0.74), (1.74, 0.76), (1.62, 0.68)], "yz", a, b, SEAT)
            p.extrude([(back(0.74), 0.74), (BACK - 0.04, 0.74), (BACK - 0.04, 1.44), (back(1.44), 1.44)], "yz", a, b, SEAT)
            m = 10
            for i in range(m):
                u, v = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                if i:
                    p.wire([(u, 1.61, 0.48), (u, 1.61, 0.68), (u, 1.735, 0.765), (u, back(0.76) - 0.01, 0.752), (u, back(1.44) - 0.01, 1.44)], 0.55)
                p.poly([(u + 0.10, back(1.12) - 0.012, 1.12), (v - 0.10, back(1.12) - 0.012, 1.12), (v - 0.10, back(1.45) - 0.012, 1.45), (u + 0.10, back(1.45) - 0.012, 1.45)], "ferry_cream")
        with S.part(f"rack {n}", sun=0, line=0.6) as p:
            p.tube([(a, 1.95, 3.74), (b, 1.95, 3.74)], 0.035, BRASS, 6)
            k = 2
            for i in range(k + 1):
                x = a + 0.05 + (b - a - 0.1) * i / k
                p.tube([(x, 1.95, 3.74), (x, 2.56, 3.48)], 0.028, BRASS, 5)
            step = 0.30
            m = round((b - a) / step)
            for i in range(m):
                u, v = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
                p.wire([(u, 1.95, 3.73), (v, 2.54, 3.49)], 0.35); p.wire([(v, 1.95, 3.73), (u, 2.54, 3.49)], 0.35)
        with S.part(f"straps {n}", sun=0, line=0.45) as p:
            y, z = 1.22, 3.98
            p.tube([(a - 0.1, y, z), (b + 0.1, y, z)], 0.032, BRASS, 6)
            for x in (a + 0.1, (a + b) / 2, b - 0.1):
                p.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, z, CEIL, BRASS, skip="tb")
            m = 14
            for i in range(m):
                x = a + 0.28 + (b - a - 0.56) * i / (m - 1)
                p.mark(rect(x - 0.026, x + 0.026, 3.42, z), y, "ferry_cream")
                q = circle(x, 3.31, 0.125, 12); h = circle(x, 3.31, 0.070, 12)
                p.mark(q + q[:1] + h[:1] + h[:0:-1], y - 0.01, "ferry_cream")
    with S.part("screens and poles", sun=0, line=0.8) as p:
        for x in POSTS:
            p.extrude(rounded(1.46, BACK - 0.04, 0.05, 1.52, 0.30, 5, "d"), "yz", x - 0.045, x + 0.045, WOOD)
            p.cyl((x, 1.40, 0), (x, 1.40, CEIL), 0.042, BRASS, 8)
        for x in (11.0,):
            p.cyl((x, 1.40, 0), (x, 1.40, CEIL), 0.042, BRASS, 8)


def things():
    """Luggage somebody left, posters, the map of the line over the middle door."""
    with S.part("luggage", sun=0, line=0.75) as p:
        z = 3.70
        p.extrude(rounded(3.35, 4.45, z, z + 0.58, 0.10, 3), "xz", 2.02, 2.42, "hall_teal")
        for x in (3.62, 4.12):
            p.box(x, x + 0.07, 2.00, 2.02, z, z + 0.58, WOOD, skip="k")
        p.box(3.74, 4.06, 2.0, 2.04, z + 0.58, z + 0.66, WOOD)
        p.extrude(rounded(17.0, 18.35, z, z + 0.50, 0.07, 3), "xz", 2.02, 2.42, WOOD)
        for x in (17.25, 18.0):
            p.box(x, x + 0.08, 2.0, 2.02, z, z + 0.50, "wood_dark", skip="k")
        q = [(16.05, z), (16.62, z), (16.74, z + 0.22), (16.52, z + 0.42), (16.40, z + 0.40), (16.46, z + 0.58), (16.32, z + 0.47), (16.18, z + 0.56), (16.26, z + 0.39), (16.08, z + 0.40), (15.93, z + 0.20)]
        p.extrude(q, "xz", 2.05, 2.4, SEAT)
        p.wire([(16.10, 2.045, z + 0.36), (16.32, 2.045, z + 0.30), (16.56, 2.045, z + 0.37)], 0.6)
    with S.part("cat", sun=0, line=0.7) as p:                # asleep on a warm seat
        x, y, z = 13.72, 1.80, 0.765
        q = [(0.03, 0.0), (0.0, 0.08), (0.045, 0.19), (0.14, 0.265), (0.27, 0.285), (0.38, 0.255), (0.425, 0.235), (0.452, 0.315), (0.505, 0.248), (0.555, 0.246), (0.603, 0.302), (0.625, 0.20), (0.638, 0.12), (0.60, 0.035), (0.52, 0.0)]
        p.extrude([(x + a, z + b) for a, b in q], "xz", y, y + 0.22, "navy")
        p.wire([(x + a, y - 0.008, z + b) for a, b in ((0.05, 0.045), (0.18, 0.062), (0.32, 0.055), (0.44, 0.030))], 0.6)      # its tail lies round it
        p.wire([(x + a, y - 0.008, z + b) for a, b in ((0.10, 0.07), (0.115, 0.13), (0.17, 0.165), (0.225, 0.14))], 0.5)
        p.wire([(x + a, y - 0.008, z + b) for a, b in ((0.415, 0.20), (0.425, 0.12), (0.47, 0.05))], 0.5)
        p.mark([(x + a, z + b) for a, b in ((0.548, 0.125), (0.566, 0.112), (0.590, 0.118), (0.590, 0.126), (0.566, 0.121), (0.548, 0.134))], y, "ferry_cream")
    y0, z0 = cove(0.17); y1, z1 = cove(0.56)
    lean = math.atan2(y0 - y1, z1 - z0)
    h = math.hypot(y0 - y1, z1 - z0)
    with S.part("posters", sun=0, line=0.6) as p:
        def sheet(x, w, a):
            p.move = Matrix.Translation((x, y0 - 0.02, z0)) @ Matrix.Rotation(lean, 4, "X")
            p.mark(rect(0, w, 0, h), 0, a)
            return w
        w = sheet(5.05, 0.92, "ferry_cream"); p.mark(circle(w * 0.5, h * 0.60, 0.15, 16), 0, RED, 0.012); p.mark(rect(0.1, w - 0.1, h * 0.14, h * 0.24), 0, "hall_teal", 0.012)
        w = sheet(6.35, 1.35, "hall_teal"); p.mark([(0.12, h * 0.2), (0.62, h * 0.86), (0.82, h * 0.6), (0.95, h * 0.72), (1.25, h * 0.2)], 0, "ferry_cream", 0.012)
        w = sheet(8.05, 0.80, RED); p.mark(circle(0.4, h * 0.42, 0.17, 14, 180, 360), 0, "ferry_cream", 0.012); p.mark(rect(0.22, 0.58, h * 0.42, h * 0.52), 0, "ferry_cream", 0.012)
        w = sheet(13.35, 1.35, "ferry_cream"); stroke(p, [(0.15, h * 0.3), (0.4, h * 0.62), (0.65, h * 0.34), (0.9, h * 0.66), (1.2, h * 0.36)], 0.07, -0.012, "hall_teal")
        w = sheet(15.0, 0.80, "hall_gold"); p.mark([(0.12, h * 0.45), (0.4, h * 0.85), (0.68, h * 0.45)], 0, RED, 0.012); p.mark(rect(0.38, 0.42, h * 0.12, h * 0.46), 0, "wood_dark", 0.012)
        w = sheet(18.55, 0.70, "hall_teal"); p.mark(circle(0.35, h * 0.5, 0.17, 14), 0, "hall_gold", 0.012)
        p.move = Matrix.Identity(4)
    with S.part("map of the line", sun=0, line=0.6) as p:
        a, b, z = 9.95, 12.05, 3.77
        p.mark(rect(a, b, 3.63, 3.93), 2.12, "ferry_cream")
        stroke(p, [(a + 0.18, z), (b - 0.22, z)], 0.045, 2.10, RED)
        for i in range(8):
            x = a + 0.18 + (b - a - 0.4) * i / 7
            p.mark(circle(x, z, 0.048 if i < 7 else 0.085, 10), 2.092, "wood_dark" if i < 7 else RED)


def light():
    """What the lamps do to the walls: hard shapes, always the same."""
    with S.part("light inside", sun=0, line=0, cast=0) as p:
        for a, b in BENCHES:
            p.poly([(a, 1.62, 0.010), (b, 1.62, 0.010), (b, BACK, 0.010), (a, BACK, 0.010)], "hall_shade")
        p.poly([(0.4, -0.95, 0.009), (END, -0.95, 0.009), (END, 0.45, 0.009), (0.4, 0.45, 0.009)], "store_beam")
        p.poly([(-0.02, FRONT + RIM, 0.014), (-0.02, 0.98, 0.014), (-3.1, 1.75, 0.014), (-2.5, FRONT + RIM, 0.014)], "hall_pool")      # falls out of the open end on the platform
        for q in panes()[:4]:                               # the glass
            a, b = wide_of(q)
            for u, w in ((0.35, 0.42), (0.95, 0.14)):
                x = a + (b - a) * 0.42 + u
                p.mark([(x - 0.95, LOW + 0.04), (x - 0.95 + w, LOW + 0.04), (x + w, 2.82), (x, 2.82)], BACK + 0.10, "palmhouse_glare")


# ================================================================== the driver's end
NOSE = [(25.7, SILL)] + arc((25.7, SILL), (26.62, SILL), (26.72, 0.7), 7)[1:] + arc((26.72, 0.7), (26.80, 1.35), (26.25, 2.55), 6)[1:] + arc((26.25, 2.55), (25.12, ROOF), (23.95, ROOF), 10)[1:]


def nose(z):
    """How far the nose reaches at this height, above the chin."""
    q = [a for a in NOSE if a[1] >= 0.2]
    for (x0, z0), (x1, z1) in zip(q, q[1:]):
        if z0 <= z <= z1:
            return x0 + (x1 - x0) * (z - z0) / (z1 - z0)
    return q[0][0] if z < q[0][1] else q[-1][0]


def soft(pts, r, n=4):
    """A closed outline with round corners."""
    out = []
    for i, b in enumerate(pts):
        ends = []
        for o in (pts[i - 1], pts[(i + 1) % len(pts)]):
            long = math.hypot(o[0] - b[0], o[1] - b[1])
            ends.append((b[0] + (o[0] - b[0]) * r / long, b[1] + (o[1] - b[1]) * r / long))
        out += arc(ends[0], b, ends[1], n)
    return out


def cab():
    side = [(END, SILL)] + NOSE + [(END, ROOF)]
    low, high = 1.92, 3.5
    glass = soft([(24.52, low), (nose(low) - 0.46, low), (nose(high) - 0.46, high), (24.52, high)], 0.12)
    door = rounded(23.35, 24.05, low, high, 0.12, 4)
    with S.part("cab") as p:
        p.extrude([side, glass, door], "xz", FRONT, FRONT + 0.14, "train", side="train_frame")
        p.extrude([(max(a, END + 0.14), min(max(b, 0.02), 4.2)) for a, b in side], "xz", 0.02, BACK, "train", side="train_roof")
        p.box(END, HOOD, FRONT + 0.14, FRONT + 0.3, CEIL, ROOF, "train_top", skip="k")
        p.mark([(END, -0.47), (25.6, -0.47)] + arc((25.6, -0.47), (26.55, -0.46), (26.68, 0.7), 7)[1:] + arc((26.69, 1.12), (25.9, -0.31), (24.3, -0.31), 10) + [(END, -0.31)], FRONT, RED)
        p.mark(rect(END, 24.5, 4.70, 4.78), FRONT, RED)
        zs = [1.92 + 1.86 * i / 8 for i in range(9)]          # the windscreen runs round to the side
        p.mark([(nose(z) - 0.03, z) for z in zs] + [(nose(z) - 0.24, z) for z in zs[::-1]], FRONT, "pane")
        q = rect(23.18, 24.22, 0.04, 4.3); p.wire([(a, FRONT - 0.01, b) for a, b in q + q[:1]], 0.8)
        p.box(24.32, 24.38, FRONT - 0.10, FRONT - 0.05, 0.9, 2.6, BRASS)
        p.box(23.95, 24.12, FRONT - 0.03, FRONT, 1.45, 1.53, "train_low", skip="k")
        p.box(END - 0.10, END + 0.02, FRONT - 0.02, FRONT + 0.2, -RIM, ROOF - 0.1, "train_frame")
        p.extrude([(24.55, SILL + 0.02), (26.0, SILL + 0.02), (25.72, -0.94), (24.85, -0.94)], "xz", FRONT + 0.12, FRONT + 0.3, "train_low")
        p.box(25.7, 26.95, -0.2, 0.2, -0.78, -0.56, "train_low")
    with S.part("hood") as p:                               # over the driver the roof comes down in one curve
        u = [q for q in NOSE if q[1] > 3.0 and q[0] > HOOD + 0.05]
        a, b = u[-1], NOSE[NOSE.index(u[-1]) + 1]
        u.append((HOOD, a[1] + (b[1] - a[1]) * (a[0] - HOOD) / (a[0] - b[0])))
        w = [(FRONT + 0.14, 0.0)] + [(y, z - ROOF) for y, z in TOP[1:]]
        for (x0, z0), (x1, z1) in zip(u, u[1:]):            # from the front of the train backwards
            for (y0, h0), (y1, h1) in zip(w, w[1:]):
                p.poly([(x1, y0, z1 + h0), (x0, y0, z0 + h0), (x0, y1, z0 + h1)], "train_roof"); p.poly([(x1, y0, z1 + h0), (x0, y1, z0 + h1), (x1, y1, z1 + h1)], "train_roof")
    with S.part("inside the cab", sun=0, line=0.7) as p:
        zs = [1.4 + 2.3 * i / 6 for i in range(7)]
        p.extrude([(23.05, 1.4)] + [(nose(z) - 0.45, z) for z in zs] + [(23.05, 3.7)], "xz", FRONT + 0.86, FRONT + 0.9, "window_shade")
        p.extrude([(25.15, 1.4), (26.1, 1.4), (26.1, 2.12), (25.45, 2.28), (25.15, 2.12)], "xz", FRONT + 0.4, FRONT + 0.8, "train_low")
        p.extrude(rounded(24.62, 24.9, 1.4, 2.7, 0.1, 3, "cd"), "xz", FRONT + 0.4, FRONT + 0.8, "train_low")
    with S.part("head lamp", sun=0) as p:
        p.extrude(rounded(26.22, 26.64, 1.30, 1.53, 0.1, 4), "xz", FRONT - 0.04, FRONT + 0.05, "lamp", side="train_frame")
    with S.part("number of the train", reads=1, line=0.5) as p:
        letters(p, "12", 24.72, 0.72, 0.52, FRONT, "lip", 0.17)


body()
under()
shell()
furniture()
things()
light()
cab()

if __name__ == "__main__":
    S.save()
