"""The inside of the moving train: the end of the coach she boarded, a bar, a smithy, the engine, and the door she gets off by.

It is one room, 87 cells long, cut open towards the viewer like the coach on the platform (carriage.py), of the same wood, brass and red line. Every coach
has a light of its own, and all three are round the one who works there: a moon over a counter, a fire under a hood, a small sun in a glass.
What goes by outside are places of their own (train_city.py), so the game can let them glide. Below there is water: the train rides over the canal on a narrow
bridge, and all its lights lie in it.
"""
import math
import os
import random
import sys

from mathutils import Matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import runner, smooth, stroke
from place_kit import RIM, Place, arc, circle, rect, rounded
from train_parts import BACK, DOOR, HIGH, LOW, door_panes, leaf, pane, wide_of

S = Place("train", seed=77, palette="station")
R = random.Random(5)

FRONT = -1.5
CEIL, ROOF, SILL, RAIL, WATER = 4.6, 5.0, -0.5, -1.2, -2.0
LINE = (0.42, 1.18)
TOP = [(FRONT + 0.3, ROOF), (0.15, ROOF), (0.55, ROOF + 0.045), (1.0, ROOF + 0.07), (1.5, ROOF + 0.06), (2.0, ROOF + 0.01), (2.45, ROOF - 0.08), (BACK + 0.2, ROOF - 0.20)]
WOOD, BRASS, RED = "theatre_board", "theatre_gold", "hall_red"

SEATS = (0.0, 10.0)                                        # where the coaches begin and end. Between them are the bellows
BAR = (11.4, 33.4)
FORGE = (34.8, 56.8)
ENGINE = (58.2, 82.3)
HOOD, ROOF_END = 82.3, 82.05                                                # here the nose begins to fall

S.dry(-3, HOOD + 1.6, 4.7, -8, 2.7)
S.pool(-90, 180, WATER, 62)


# ================================================================== what all coaches share
def cove(t):
    a = math.pi / 2 * t
    return 1.55 + 1.05 * math.cos(a), 3.62 + (CEIL - 3.62) * math.sin(a)


def pane_of(a, b):
    return rounded(a, b, LOW, HIGH, 0.30, 5)


def end_shape():
    """The end of a coach, seen along the train: a wall behind her with a way through before it."""
    return [(0.98, 0), (BACK + 0.2, 0)] + TOP[::-1] + [(FRONT + 0.3, 4.12), (0.68, 4.12)] + arc((0.68, 4.12), (0.98, 4.12), (0.98, 3.82), 4)[1:]


def coach(name, x0, x1, wall, dado, rail, floor, cover, holes=(), doors=(), left=True, right=True, frames=WOOD, wood_side="train_frame", ribs=(), low=1.42, bare=(), end=None, gate=None):
    """Floor, roof, far wall and ceiling from x0 to x1. holes: outlines of the windows. doors: from, to, leaves. gate: from, to, colour of an
    opening. Its two halves are places of their own (train_door.py), so that the game can slide them behind the wall."""
    with S.part(f"{name}: floor", floor=1, sun=0) as p:
        p.slab([(x0, FRONT), *(end or [(x1, FRONT), (x1, BACK)]), (x0, BACK)], 0, -SILL, top=floor, side="train", lip="lip", rim="train_frame")
        p.mark(rect(x0, end[0][0] - 0.1 if end else x1, -0.47, -0.31), FRONT, RED)
        for i in range(1, round((x1 - x0) / 4.7)):
            x = x0 + (x1 - x0) * i / round((x1 - x0) / 4.7)
            p.wire([(x, FRONT - 0.01, -RIM), (x, FRONT - 0.01, SILL)], 0.5)
    x1, past = (ROOF_END, x1) if end else (x1, x1)
    with S.part(f"{name}: roof") as p:
        q = [(x0, 4.12), (x0 + 0.2, 4.12)] + arc((x0 + 0.2, 4.12), (x0 + 0.2, CEIL), (x0 + 0.75, CEIL), 6)[1:] if left else [(x0, CEIL)]
        q += (arc((x1 - 0.75, CEIL), (x1 - 0.2, CEIL), (x1 - 0.2, 4.12), 6) + [(x1, 4.12)]) if right else [(x1, CEIL)]
        q += arc((x1, ROOF - 0.3), (x1, ROOF), (x1 - 0.3, ROOF), 5) if right else [(x1, ROOF)]
        q += arc((x0 + 0.3, ROOF), (x0, ROOF), (x0, ROOF - 0.3), 5) if left else [(x0, ROOF)]
        p.extrude(q, "xz", FRONT, FRONT + 0.3, "train", side="train_frame")
        p.mark(rect(x0, x1, 4.70, 4.78), FRONT, RED)
        p.box(x0 + 0.28, x1 - (0.28 if right else 0), FRONT - 0.07, FRONT, ROOF - 0.10, ROOF + 0.02, "lip", skip="k")
        p.extrude(TOP + [(BACK + 0.2, CEIL + 0.1), (FRONT + 0.3, CEIL + 0.1)], "yz", x0 + 0.2, x1 - 0.2, "train_top")
    x1 = past
    with S.part(f"{name}: far wall", sun=0, line=0.8) as p:
        a, b = gate[:2] if gate else (0, 0)
        wall_ = [(x0 + 0.1, 0), (a, 0), (a, 3.52), (b, 3.52), (b, 0), (x1 - 0.1, 0), (x1 - 0.1, 3.66), (x0 + 0.1, 3.66)] if gate else rect(x0 + 0.1, x1 - 0.1, 0, 3.66)
        p.extrude([wall_] + list(holes) + [q for a, b, n in doors for q in door_panes(a, b, n)], "xz", BACK, BACK + 0.16, wall, side="train_frame")
        spots = [x0 + 0.1] + sorted([q for a, b, *_ in [*doors, *([gate] if gate else [])] for q in (a - 0.1, b + 0.1)] + list(bare)) + [x1 - 0.1]
        for a, b in zip(spots[::2], spots[1::2]):
            if b - a > 0.05:
                p.box(a, b, BACK - 0.04, BACK, 0, low, dado, skip="kb")
                p.box(a, b, BACK - 0.08, BACK, low, low + 0.08, rail, skip="k")
        for q in holes:
            a, b = wide_of(q)
            if b - a < 2:
                continue
            p.extrude([rounded(a - 0.10, b + 0.10, LOW - 0.08, HIGH + 0.09, 0.37, 5), q], "xz", BACK - 0.06, BACK, frames, side=frames)
            p.box(a, b, BACK + 0.05, BACK + 0.12, 2.84, 2.91, "train_frame", skip="lr")
            for x in (a + 0.5, b - 0.5):
                p.box(x - 0.09, x + 0.09, BACK + 0.02, BACK + 0.05, 2.90, 2.97, rail, skip="k")
    with S.part(f"{name}: ceiling", sun=0, line=0.7) as p:
        x1 = HOOD - 0.02 if end else x1
        q = [cove(i / 7) for i in range(8)]
        p.extrude(q + [(BACK + 0.16, CEIL), (BACK + 0.16, 3.62)], "yz", x0 + 0.1, x1 - 0.1, cover, smooth=True)
        p.box(x0 + 0.1, x1 - 0.1, FRONT + 0.3, 1.56, CEIL, CEIL + 0.08, cover, skip="t")
        p.box(x0 + 0.1, x1 - 0.1, BACK - 0.05, BACK, 3.57, 3.64, rail, skip="k")
        for x in ribs:
            p.wire([(x, a - 0.008, b - 0.008) for a, b in q] + [(x, FRONT + 0.3, CEIL - 0.008)], 0.6)
    x1 = past
    far = end_shape()
    for on, x, w in ((left, x0, 1), (right, x1, -1)):
        if on:
            with S.part(f"{name}: end {x:.0f}") as p:
                a, b = sorted((x, x + 0.02 * w)); p.extrude(far, "yz", a, b, "train", side="train_frame")
            with S.part(f"{name}: end {x:.0f} inside", sun=0) as p:
                a, b = sorted((x + 0.02 * w, x + 0.2 * w)); p.extrude(far, "yz", a, b, wall, side=frames)
                a, b = sorted((x + 0.24 * w, x + 0.32 * w)); p.box(a, b, 1.04, 2.32, 0.05, 3.9, frames)      # the leaf of its door has slid aside
    for q in holes:                                        # the glass, and the rain on it
        glass(q)
    for a, b, n in doors:
        with S.part(f"door {a:.0f}", sun=0, line=0.8) as p:
            for i, q in enumerate(door_panes(a, b, n)):
                leaf(p, a + (b - a) / n * i, a + (b - a) / n * (i + 1), q, BACK - 0.05, frames, rail, i > 0)
            lintel(p, a, b, frames, rail)
        for q in door_panes(a, b, n):
            glass(q)
    if gate:
        a, b, m = gate
        with S.part(f"gate {a:.0f}", sun=0, line=0.8) as p:
            lintel(p, a, b, m, rail)
            for u, v in ((a - 0.10, a), (b, b + 0.10)):
                p.box(u, v, BACK - 0.06, BACK, 0, 3.52, m, skip="kbt")
        with S.part(f"threshold {a:.0f}", floor=1, sun=0, line=0.5) as p:
            p.box(a, b, BACK - 0.05, BACK + 0.34, -0.2, 0.0, "ferry_steel", skip="bk")


def lintel(p, a, b, mat, rail):
    p.box(a - 0.12, b + 0.12, 2.12, BACK, 3.52, 3.98, mat, bottom=mat)
    p.box(a - 0.12, b + 0.12, 2.08, 2.12, 3.52, 3.58, rail, skip="k")


def glass(q):
    with S.part("glass", sun=0, line=0, cast=0) as p:
        pane(p, q, R)


def under(name, x0, x1, bogies, boxes=()):
    with S.part(f"{name}: dark under the floor", cast=0) as p:
        p.box(x0 + 0.5, x1 - 0.5, 0.2, 2.3, -1.14, SILL + 0.02, "under", skip="t")
    with S.part(f"{name}: bogies") as p:
        for c in bogies:
            for x in (c - 1.2, c + 1.2):
                p.cyl((x, -0.78, RAIL + 0.44), (x, -0.92, RAIL + 0.44), 0.44, "far_rail", 22, cap="train_frame")
                for r in (0.34, 0.12):
                    q = circle(x, RAIL + 0.44, r, 16); p.wire([(a, -0.93, b) for a, b in q + q[:1]], 0.5)
                p.box(x - 0.2, x + 0.2, -1.12, -0.9, RAIL + 0.28, RAIL + 0.62, "train_low")
            p.extrude([(c - 1.75, -0.72), (c - 1.5, -0.86), (c - 0.62, -0.86), (c - 0.42, -0.98), (c + 0.42, -0.98), (c + 0.62, -0.86), (c + 1.5, -0.86), (c + 1.75, -0.72), (c + 1.75, -0.56), (c - 1.75, -0.56)], "xz", -1.10, -0.94, "train_low")
            for x in (c - 0.22, c + 0.22):
                p.cyl((x, -1.16, -0.92), (x, -1.16, -0.54), 0.09, "train_frame", 8)
    with S.part(f"{name}: boxes under the floor") as p:
        for a, b, z, m in boxes:
            p.box(a, b, -1.24, -0.12, z, SILL + 0.02, m, skip="tk")
            p.wire([(a + 0.12, -1.25, z + 0.1), (b - 0.12, -1.25, z + 0.1), (b - 0.12, -1.25, SILL - 0.06), (a + 0.12, -1.25, SILL - 0.06), (a + 0.12, -1.25, z + 0.1)], 0.45)


def gangway(x0, x1):
    """The bellows between two coaches, the plates she walks over, and the coupling below."""
    with S.part(f"plates {x0:.0f}", floor=1, sun=0, line=0.7) as p:
        p.slab([(x0, FRONT), (x1, FRONT), (x1, 1.3), (x0, 1.3)], 0, 0.2, top="ferry_steel", side="train_frame", lip="lip", rim="train_frame")
    with S.part(f"marks on the plates {x0:.0f}", floor=1, sun=0, line=0.5) as p:
        m = (x0 + x1) / 2
        p.wire([(m, FRONT + RIM, 0.006), (m, 1.2, 0.006)], 1.0)
        p.poly([(x0, LINE[0], 0.006), (x1, LINE[0], 0.006), (x1, LINE[1], 0.006), (x0, LINE[1], 0.006)], RED)
        for i in range(7):
            for k in range(6):
                x, y = x0 + 0.12 + 0.2 * i, FRONT + 0.35 + 0.24 * k
                p.wire([(x - 0.04, y - 0.03, 0.005), (x + 0.04, y + 0.03, 0.005)], 0.35)
    with S.part(f"bellows {x0:.0f}", sun=0, line=0.75) as p:
        n = 9; step = (x1 - x0 - 0.04) / n
        for i in range(n):
            a, k = x0 + 0.02 + step * i, 0.09 if i % 2 else 0.0
            q = [(0.98, 0.02), (1.30 + k, 0.02), (1.30 + k, 4.12 + k), (1.08 + k, 4.34 + k), (-1.2, 4.34 + k), (-1.2, 4.08), (0.68, 4.08)] + arc((0.68, 4.08), (0.98, 4.08), (0.98, 3.78), 4)[1:]
            p.extrude(q, "yz", a, a + step * 0.72, "fascia" if i % 2 else "frame")
        p.box(x0, x1, 1.22, 1.28, 0.02, 4.1, "frame")
    with S.part(f"coupling {x0:.0f}") as p:
        p.box(x0 - 0.6, x1 + 0.6, -0.25, 0.25, -0.95, -0.72, "train_low")
        for a, b in ((x0 - 0.1, 1), (x1 + 0.1, -1)):
            p.cyl((a, -0.95, -0.72), (a + 0.42 * b, -0.95, -0.72), 0.09, "train_frame", 8); p.cyl((a + 0.42 * b, -0.95, -0.72), (a + 0.50 * b, -0.95, -0.72), 0.2, "train_frame", 14)
        for y, d in ((-1.05, 0.34), (-0.6, 0.26)):
            p.tube([(x0 + (x1 - x0) * i / 8, y, -0.36 - d * 4 * (i / 8) * (1 - i / 8)) for i in range(9)], 0.04, "cable", 5)


def red_line():
    """From the platform through the whole train, and at its end into the door."""
    a, b = DOOR; m = (a + b) / 2; w = (LINE[1] - LINE[0]) / 2
    with S.part("red line", floor=1, sun=0, line=0.5) as p:
        for x0, x1 in (SEATS, BAR, FORGE):
            p.poly([(x0 + (0.14 if x0 == 0 else 0), LINE[0], 0.006), (x1, LINE[0], 0.006), (x1, LINE[1], 0.006), (x0 + (0.14 if x0 == 0 else 0), LINE[1], 0.006)], RED)
        n = 6                                              # a bend, and in at the door
        inner = [(m - w - 0.35 + 0.35 * math.sin(math.pi / 2 * i / n), LINE[1] + 0.35 - 0.35 * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
        outer = [(m - w - 0.35 + (0.35 + 2 * w) * math.sin(math.pi / 2 * i / n), LINE[1] + 0.35 - (0.35 + 2 * w) * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
        p.poly([(ENGINE[0], LINE[0], 0.006), *[(x, y, 0.006) for x, y in outer], (m + w, BACK + 0.34, 0.006), (m - w, BACK + 0.34, 0.006), *[(x, y, 0.006) for x, y in inner[::-1]], (ENGINE[0], LINE[1], 0.006)], RED)


def lamps(x0, x1, mat="vend_glow", rail=BRASS):
    with S.part(f"lamps {x0:.0f}", sun=0, line=0.6) as p:
        for y in (-0.72, 1.30):
            p.box(x0, x1, y - 0.13, y + 0.13, CEIL - 0.05, CEIL, rail, skip="t")
            p.box(x0 + 0.04, x1 - 0.04, y - 0.085, y + 0.085, CEIL - 0.09, CEIL - 0.05, mat, skip="t")


def oval(p, x, y, a, b, mat, z=0.010, n=30):
    p.poly([(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n), z) for i in range(n)], mat)


# ================================================================== the end of the coach she boarded
def seats():
    x0, x1 = SEATS
    holes = [pane_of(2.95, 5.75), pane_of(6.15, 8.95)]
    coach("seats", -2.4, x1, "rail_wall", WOOD, BRASS, WOOD, "rail_glow", holes, [(0.62, 2.12, 1)], left=False, ribs=(2.5, 9.4))
    lamps(0.13, x1 - 0.78)
    with S.part("wall with the shut door", sun=0, line=0.8) as p:      # the rest of the coach lies behind it
        p.box(0.0, 0.12, FRONT + 0.16, BACK + 0.1, 0, CEIL, "rail_wall")
        p.move = Matrix.Translation((0.12, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, "Z")      # u runs from the viewer to the far wall
        p.mark(rect(-1.34, 2.6, 0, 1.42), 0, WOOD); p.mark(rect(-1.34, 2.6, 1.42, 1.50), 0, BRASS)
        p.mark(rect(-0.62, 0.62, 0.03, 3.56), 0, WOOD, 0.012)
        p.mark(rounded(-0.34, 0.34, 1.62, 3.10, 0.14, 4), 0, "pane_lit", 0.02)
        for a, b, c, d in ((-0.62, 0.62, 0.03, 3.56), (-0.38, 0.38, 0.26, 1.2)):
            p.wire([(a, -0.025, c), (a, -0.025, d), (b, -0.025, d), (b, -0.025, c)], 0.7)
        p.mark(rect(0.40, 0.47, 1.0, 1.5), 0, BRASS, 0.03)
    a, b = 2.65, 9.25
    back = lambda z: 2.34 + 0.16 * (z - 0.74) / 0.70
    with S.part("bench", sun=0, line=0.8) as p:
        p.box(a, b, 1.95, BACK - 0.04, 0.02, 0.46, WOOD, skip="tk")
        for i in range(1, 5):
            p.wire([(a + 0.2, 1.94, 0.06 + 0.08 * i), (b - 0.2, 1.94, 0.06 + 0.08 * i)], 0.4)
        p.extrude([(1.66, 0.46), (BACK - 0.05, 0.46), (BACK - 0.05, 0.74), (1.74, 0.76), (1.62, 0.68)], "yz", a, b, "store_seat")
        p.extrude([(back(0.74), 0.74), (BACK - 0.04, 0.74), (BACK - 0.04, 1.44), (back(1.44), 1.44)], "yz", a, b, "store_seat")
        for i in range(10):
            u, v = a + (b - a) * i / 10, a + (b - a) * (i + 1) / 10
            if i:
                p.wire([(u, 1.61, 0.48), (u, 1.61, 0.68), (u, 1.735, 0.765), (u, back(0.76) - 0.01, 0.752), (u, back(1.44) - 0.01, 1.44)], 0.55)
            p.poly([(u + 0.10, back(1.12) - 0.012, 1.12), (v - 0.10, back(1.12) - 0.012, 1.12), (v - 0.10, back(1.45) - 0.012, 1.45), (u + 0.10, back(1.45) - 0.012, 1.45)], "ferry_cream")
    with S.part("rack", sun=0, line=0.6) as p:
        p.tube([(a, 1.95, 3.74), (b, 1.95, 3.74)], 0.035, BRASS, 6)
        for i in range(3):
            x = a + 0.05 + (b - a - 0.1) * i / 2
            p.tube([(x, 1.95, 3.74), (x, 2.56, 3.48)], 0.028, BRASS, 5)
        m = round((b - a) / 0.30)
        for i in range(m):
            u, v = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
            p.wire([(u, 1.95, 3.73), (v, 2.54, 3.49)], 0.35); p.wire([(v, 1.95, 3.73), (u, 2.54, 3.49)], 0.35)
    y, z = 1.22, 3.98
    with S.part("rail of the straps", sun=0, line=0.45) as p:
        p.tube([(a - 0.1, y, z), (b + 0.1, y, z)], 0.032, BRASS, 6)
        for x in (a + 0.1, (a + b) / 2, b - 0.1):
            p.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, z, CEIL, BRASS, skip="tb")
    for k in (0, 1):                                       # every other one swings a little later
        with S.part(f"straps {k}", line=0.45, swing=(z, 0.055, 2.9, 0.5 * k)) as p:
            for i in range(k, 14, 2):
                x = a + 0.28 + (b - a - 0.56) * i / 13
                p.mark(rect(x - 0.026, x + 0.026, 3.42, z), y, "ferry_cream")
                q = circle(x, 3.31, 0.125, 12); h = circle(x, 3.31, 0.070, 12)
                p.extrude([q, h], "xz", y - 0.03, y - 0.01, "ferry_cream", side="ferry_cream", back=False)
    with S.part("screens and poles", sun=0, line=0.8) as p:
        for x in (2.5, 9.4):
            p.extrude(rounded(1.46, BACK - 0.04, 0.05, 1.52, 0.30, 5, "d"), "yz", x - 0.045, x + 0.045, WOOD)
            p.cyl((x, 1.40, 0), (x, 1.40, CEIL), 0.042, BRASS, 8)
    with S.part("luggage", sun=0, line=0.75) as p:
        z = 3.70
        p.extrude(rounded(3.35, 4.45, z, z + 0.58, 0.10, 3), "xz", 2.02, 2.42, "hall_teal")
        for x in (3.62, 4.12):
            p.box(x, x + 0.07, 2.00, 2.02, z, z + 0.58, WOOD, skip="k")
        p.box(3.74, 4.06, 2.0, 2.04, z + 0.58, z + 0.66, WOOD)
    cat(7.72)
    y0, z0 = cove(0.17); y1, z1 = cove(0.56)
    lean, h = math.atan2(y0 - y1, z1 - z0), math.hypot(y0 - y1, z1 - z0)
    with S.part("posters", sun=0, line=0.6) as p:
        def sheet(x, w, a):
            p.move = Matrix.Translation((x, y0 - 0.02, z0)) @ Matrix.Rotation(lean, 4, "X")
            p.mark(rect(0, w, 0, h), 0, a)
            return w
        w = sheet(5.05, 0.92, "ferry_cream"); p.mark(circle(w * 0.5, h * 0.60, 0.15, 16), 0, RED, 0.012); p.mark(rect(0.1, w - 0.1, h * 0.14, h * 0.24), 0, "hall_teal", 0.012)
        w = sheet(6.35, 1.35, "hall_teal"); p.mark([(0.12, h * 0.2), (0.62, h * 0.86), (0.82, h * 0.6), (0.95, h * 0.72), (1.25, h * 0.2)], 0, "ferry_cream", 0.012)
        w = sheet(8.05, 0.80, RED); p.mark(circle(0.4, h * 0.42, 0.17, 14, 180, 360), 0, "ferry_cream", 0.012); p.mark(rect(0.22, 0.58, h * 0.42, h * 0.52), 0, "ferry_cream", 0.012)
        p.move = Matrix.Identity(4)
    with S.part("light in the seats", sun=0, line=0, cast=0) as p:
        p.poly([(a, 1.62, 0.010), (b, 1.62, 0.010), (b, BACK, 0.010), (a, BACK, 0.010)], "hall_shade")
        p.poly([(0.4, -0.95, 0.009), (x1 - 0.1, -0.95, 0.009), (x1 - 0.1, 0.45, 0.009), (0.4, 0.45, 0.009)], "store_beam")
    cooling(3.4)
    under("seats", -2.4, x1, (6.6,), ((1.2, 3.6, -0.98, "train_low"),))


def cat(x):
    """It slept there on the platform, and it does so still."""
    with S.part("cat", sun=0, line=0.7) as p:
        y, z = 1.80, 0.765
        q = [(0.03, 0.0), (0.0, 0.08), (0.045, 0.19), (0.14, 0.265), (0.27, 0.285), (0.38, 0.255), (0.425, 0.235), (0.452, 0.315), (0.505, 0.248), (0.555, 0.246), (0.603, 0.302), (0.625, 0.20), (0.638, 0.12), (0.60, 0.035), (0.52, 0.0)]
        p.extrude([(x + a, z + b) for a, b in q], "xz", y, y + 0.22, "navy")
        for w, q in ((0.6, ((0.05, 0.045), (0.18, 0.062), (0.32, 0.055), (0.44, 0.030))), (0.5, ((0.10, 0.07), (0.115, 0.13), (0.17, 0.165), (0.225, 0.14))), (0.5, ((0.415, 0.20), (0.425, 0.12), (0.47, 0.05)))):
            p.wire([(x + a, y - 0.008, z + b) for a, b in q], w)
        p.mark([(x + a, z + b) for a, b in ((0.548, 0.125), (0.566, 0.112), (0.590, 0.118), (0.590, 0.126), (0.566, 0.121), (0.548, 0.134))], y, "ferry_cream")


def board(name, x, draw, mat, start, z=3.46, w=0.44, h=0.56, y=0.95):
    """A small lit board that hangs from the ceiling where a coach begins, with a picture of what is done there. It sways a little."""
    with S.part("chains of the " + name, line=0.6, swing=(CEIL, 0.045, 3.3, start)) as p:
        for u in (-w + 0.10, w - 0.10):
            p.box(x + u - 0.014, x + u + 0.014, y - 0.014, y + 0.014, z + h, CEIL, BRASS, skip="tb")
    with S.part(name, line=0.8, swing=(CEIL, 0.045, 3.3, start), reads=0) as p:
        p.extrude(rounded(x - w, x + w, z, z + h, 0.10, 4), "xz", y - 0.06, y + 0.06, mat, side=BRASS)
        p.mark(rounded(x - w + 0.05, x + w - 0.05, z + 0.05, z + h - 0.05, 0.07, 4), y - 0.06, "ride_sign")
        draw(p, x, z + h / 2, y - 0.06)


def sign_glass(p, x, z, y):
    ink = lambda pts, m="clock_ink", l=0.012: p.mark([(x + 0.92 * u, z + 0.92 * v) for u, v in pts], y, m, l)
    ink([(-0.20, 0.19), (0.20, 0.19), (0.025, -0.01), (0.025, -0.15), (0.11, -0.17), (0.11, -0.20), (-0.11, -0.20), (-0.11, -0.17), (-0.025, -0.15), (-0.025, -0.01)])
    ink([(-0.120, 0.140), (0.120, 0.140), (0.0, 0.015)], "ride_bar_blue", 0.018)


def sign_hammer(p, x, z, y):
    ink = lambda pts: p.mark([(x + u, z - 0.20 + v) for u, v in pts], y, "clock_ink", 0.012)
    ink([(-0.12, 0.02), (0.14, 0.02), (0.06, 0.075), (0.07, 0.115), (0.21, 0.145), (0.21, 0.205), (-0.14, 0.205), (-0.29, 0.155), (-0.09, 0.115), (-0.06, 0.075)])
    c, s = math.cos(math.radians(24)), math.sin(math.radians(24))
    turn = lambda pts: [(0.02 + u * c - v * s, 0.305 + u * s + v * c) for u, v in pts]
    ink(turn([(-0.13, -0.05), (0.0, -0.05), (0.0, 0.05), (-0.13, 0.05)])); ink(turn([(0.0, -0.017), (0.22, -0.017), (0.22, 0.017), (0.0, 0.017)]))


def sign_wheel(p, x, z, y):
    """A cog with a small sun in it."""
    q = []
    for i in range(8):
        a = math.tau * i / 8
        for d, r in ((-0.26, 0.150), (-0.17, 0.205), (0.17, 0.205), (0.26, 0.150)):
            q.append((x + r * math.cos(a + d), z + r * math.sin(a + d)))
    p.mark(q, y, "clock_ink", 0.012)
    p.mark(circle(x, z, 0.095, 18), y, "ride_eng_gold", 0.018)


def cooling(x):
    with S.part(f"cooling box {x:.0f}") as p:
        p.extrude(rounded(x, x + 4.2, 5.10, 5.92, 0.16, 4, "cd"), "xz", 0.6, 2.0, "train_top", side="train_roof")
        p.box(x - 0.1, x + 4.3, 0.55, 2.05, 5.0, 5.16, "train_low")
        for k in range(2):
            a = x + 0.35 + 1.9 * k
            p.box(a, a + 1.6, 0.57, 0.6, 5.30, 5.74, "train_low", skip="k")
            for i in range(1, 6):
                p.wire([(a + 0.06, 0.56, 5.30 + 0.44 * i / 6), (a + 1.54, 0.56, 5.30 + 0.44 * i / 6)], 0.5)


# ================================================================== Nagi: a moon over a counter
MOON = (22.36, 2.28, 1.62)                                 # its middle, how high, how large. The counter hides its foot
COUNTER = (17.0, 28.6)
GLASSES = (21.05, 21.60, 22.15)                            # where three glasses may stand on it, at the depth 1.46, their foot at 1.18


def bottle(p, x, z, y, h, w, mat, kind=0):
    """A bottle from the side, on a shelf."""
    if kind == 0:                                          # slim
        q = [(-w, 0), (w, 0), (w, 0.62 * h), (0.36 * w, 0.76 * h), (0.36 * w, h), (-0.36 * w, h), (-0.36 * w, 0.76 * h), (-w, 0.62 * h)]
    elif kind == 1:                                        # round
        q = [(-0.8 * w, 0), (0.8 * w, 0), (1.25 * w, 0.22 * h), (1.15 * w, 0.42 * h), (0.34 * w, 0.62 * h), (0.34 * w, h), (-0.34 * w, h), (-0.34 * w, 0.62 * h), (-1.15 * w, 0.42 * h), (-1.25 * w, 0.22 * h)]
    else:                                                  # square
        q = [(-1.1 * w, 0), (1.1 * w, 0), (1.1 * w, 0.66 * h), (0.4 * w, 0.74 * h), (0.4 * w, h), (-0.4 * w, h), (-0.4 * w, 0.74 * h), (-1.1 * w, 0.66 * h)]
    p.mark([(x + a, z + b) for a, b in q], y, mat)
    p.mark(rect(x - 0.7 * w, x + 0.7 * w, z + 0.20 * h, z + 0.42 * h), y, "ride_bar_b4", 0.012)


def booth(m):
    """Two seats at a table under a window, with a small lamp."""
    with S.part(f"seats {m:.0f}", sun=0, line=0.8) as p:
        for s in (-1, 1):
            at = lambda *q: [(m + s * a, b) for a, b in q]
            back = at((1.55, 0.0), (1.55, 1.36)) + at(*arc((1.55, 1.36), (1.50, 1.52), (1.36, 1.50), 4)[1:]) + at((1.22, 0.62), (0.72, 0.56), (0.64, 0.50), (0.64, 0.34), (1.18, 0.30), (1.18, 0.0))
            p.extrude(back, "xz", 1.55, 2.54, "ride_bar_velvet", side="ride_bar_velvet")
            p.box(*sorted((m + s * 0.70, m + s * 1.55)), 1.56, 2.5, 0, 0.30, "ride_bar_dado", skip="b")
            p.wire([(m + s * a, 1.545, b) for a, b in ((1.42, 1.44), (1.28, 0.66), (0.74, 0.60))], 0.5)
    with S.part(f"table {m:.0f}", sun=0, line=0.8) as p:
        p.box(m - 0.62, m + 0.62, 1.50, 2.55, 0.80, 0.88, "ride_bar_top", bottom="ride_bar_front")
        p.box(m - 0.62, m + 0.62, 1.48, 1.50, 0.79, 0.86, BRASS, skip="k")
        p.cyl((m, 2.0, 0), (m, 2.0, 0.80), 0.05, BRASS, 8); p.cyl((m, 2.0, 0), (m, 2.0, 0.05), 0.24, BRASS, 14)
    with S.part(f"lamp on the table {m:.0f}", sun=0, line=0.8) as p:
        p.lathe(m, 2.0, [(0.13, 0.88), (0.12, 0.92), (0.03, 0.95), (0.03, 1.16)], BRASS, 12)
        p.lathe(m, 2.0, [(0.27, 1.16), (0.15, 1.46)], "ride_bar_moon", 14)
        p.mark([(m + 0.33, 0.88), (m + 0.45, 0.88), (m + 0.47, 1.08), (m + 0.31, 1.08)], 1.75, "ride_bar_b1")
    with S.part(f"glow of the lamp {m:.0f}", sun=0, line=0, cast=0) as p:
        oval(p, m, 2.0, 0.5, 0.3, "ride_pool", 0.886)


def bar():
    x0, x1 = BAR
    holes = [pane_of(12.9, 15.7), pane_of(29.4, 32.2)]
    coach("bar", x0, x1, "ride_bar_wall", "ride_bar_dado", BRASS, "ride_bar_floor", "ride_bar_cove", holes, frames="ride_bar_front", ribs=(16.55, 29.0), bare=(17.3, 28.3))
    a, b = COUNTER
    mx, mz, mr = MOON
    # the wall behind the counter: a frame of dark wood, lit shelves, and the moon between them
    gap = 0.34
    side = lambda s, z: mx + s * math.sqrt(max((mr + gap) ** 2 - (z - mz) ** 2, 0))
    lo, hi = 1.16, 3.44
    with S.part("shelves", sun=0, line=0.8) as p:
        for s, e in ((-1, 17.35), (1, 28.25)):
            zs = [lo + (hi - lo) * i / 16 for i in range(17)]
            curve = [(side(s, z), z) for z in zs]
            p.extrude([(e - s * 0.10 * -1, lo - 0.1), *curve, (e + s * 0.10, hi)] if False else [(e, lo), *curve, (e, hi)], "xz", BACK - 0.10, BACK - 0.06, "ride_bar_shine", side=BRASS)
            for z in (1.22, 1.98, 2.74, hi):
                x = side(s, min(z, hi)) - s * -0.0
                u, v = sorted((e, x)); p.box(u, v, BACK - 0.36, BACK - 0.06, z - 0.05, z, "ride_bar_front", skip="k")
            u, v = sorted((e, e + s * 0.12)); p.box(u, v, BACK - 0.38, BACK - 0.04, 1.10, hi + 0.05, "ride_bar_front", skip="k")
    with S.part("moon", sun=0, line=0.9) as p:
        p.extrude([circle(mx, mz, mr + 0.16, 64), circle(mx, mz, mr, 64)], "xz", BACK - 0.44, BACK - 0.10, "ride_bar_front", side=BRASS)
        p.extrude(circle(mx, mz, mr, 64), "xz", BACK - 0.36, BACK - 0.12, "ride_bar_moon", side="ride_bar_moon")
    with S.part("edge of the moon", sun=0, line=0.5) as p:
        p.extrude([circle(mx, mz, mr - 0.02, 64), circle(mx, mz, mr - 0.13, 64)], "xz", BACK - 0.375, BACK - 0.36, "ride_bar_ring", side="ride_bar_ring")
    with S.part("light of the moon", sun=0, line=0, cast=0) as p:
        oval(p, mx, 0.15, 2.7, 0.95, "ride_moonlight", 0.011)
    kinds = [("ride_bar_b1", 0.50, 0.075, 0), ("ride_bar_b2", 0.44, 0.085, 2), ("ride_bar_b5", 0.52, 0.075, 0), ("ride_bar_b3", 0.40, 0.09, 1), ("ride_bar_b1", 0.42, 0.085, 2), ("ride_bar_b4", 0.50, 0.07, 0), ("ride_bar_b2", 0.52, 0.075, 0), ("ride_bar_b5", 0.38, 0.10, 1)]
    with S.part("bottles", sun=0, line=0.6) as p:
        n = 0
        for s, e in ((-1, 17.35), (1, 28.25)):
            for z in (1.22, 1.98, 2.74):
                end = min(side(s, z) * -s, side(s, z + 0.5) * -s) * -s
                u, v = sorted((e, end - s * -0.0))
                x = u + 0.24
                while x < v - 0.16:
                    if R.random() < 0.86:
                        m, h, w, k = kinds[n % len(kinds)]; bottle(p, x, z, BACK - 0.24, h * R.uniform(0.92, 1.06), w, m, k)
                    n += 1; x += R.choice((0.27, 0.30, 0.34))
    # the counter
    y0, y1 = 1.18, 1.86
    plan = lambda k: rounded(a - k, b + k, y0 - k, y1, 0.42 + k, 7, "ab")
    with S.part("counter", sun=0, line=0.85) as p:
        p.extrude(plan(0), "xy", 0.0, 1.03, "ride_bar_front", side="ride_bar_front", smooth=False)
        p.extrude(plan(0.09), "xy", 1.08, 1.16, "ride_bar_top", side="ride_bar_top")
        p.extrude(plan(-0.05), "xy", 0.0, 0.12, "ride_bar_dado", side="ride_bar_dado")
        m = 22
        for i in range(1, m):
            x = a + 0.42 + (b - a - 0.84) * i / m
            p.wire([(x, y0 - 0.006, 0.16), (x, y0 - 0.006, 0.98)], 0.45)
        p.mark(rect(a + 0.42, b - 0.42, 0.0, 0.13), y0, "ride_bar_dado", 0.01)
    with S.part("line of blue light", sun=0, line=0.4) as p:
        p.extrude(plan(0.05), "xy", 0.985, 1.085, "ride_bar_blue", side="ride_bar_blue")
    with S.part("foot rail", sun=0, line=0.7) as p:
        p.tube([(a + 0.25, y0 - 0.20, 0.24), (b - 0.25, y0 - 0.20, 0.24)], 0.035, BRASS, 8)
        for i in range(6):
            x = a + 0.5 + (b - a - 1.0) * i / 5; p.box(x - 0.025, x + 0.025, y0 - 0.22, y0 + 0.02, 0.2, 0.27, BRASS)
    with S.part("stools", sun=0, line=0.8) as p:
        for x in (17.9, 19.2, 26.1, 27.4):
            y = 0.62
            p.lathe(x, y, [(0.25, 0.0), (0.22, 0.05), (0.045, 0.09), (0.045, 0.68)], BRASS, 14)
            p.lathe(x, y, [(0.26, 0.68), (0.30, 0.72), (0.30, 0.82), (0.25, 0.86)], "ride_bar_velvet", 16)
            q = circle(x, 0.30, 0.17, 12, 180, 360)
    with S.part("on the counter", sun=0, line=0.75) as p:
        z, y = 1.16, 1.45
        x = 26.75                                          # a coffee machine of brass, with an eagle's calm
        p.box(x - 0.42, x + 0.42, y - 0.2, y + 0.2, z, z + 0.10, BRASS); p.box(x - 0.38, x + 0.38, y - 0.02, y + 0.2, z + 0.10, z + 0.46, "ride_bar_velvet")
        p.extrude(rounded(x - 0.46, x + 0.46, z + 0.44, z + 0.80, 0.16, 5, "cd"), "xz", y - 0.2, y + 0.2, BRASS)
        p.mark(rounded(x - 0.32, x + 0.32, z + 0.52, z + 0.66, 0.06, 4), y - 0.2, "ride_bar_velvet")
        for q in (x - 0.18, x + 0.18):
            p.box(q - 0.05, q + 0.05, y - 0.26, y - 0.1, z + 0.34, z + 0.42, BRASS); p.tube([(q, y - 0.26, z + 0.38), (q, y - 0.42, z + 0.34)], 0.025, "ride_bar_dado", 6)
            p.lathe(q, y - 0.12, [(0.05, z + 0.10), (0.07, z + 0.20)], "ride_bar_b4", 10)
        for i in range(4):                                 # cups on its top
            p.lathe(x - 0.27 + 0.18 * i, y, [(0.05, z + 0.80), (0.075, z + 0.90)], "ride_bar_b4", 10)
        x = 18.15                                          # a bucket with a bottle on ice
        p.lathe(x, y, [(0.15, z), (0.21, z + 0.32), (0.22, z + 0.34)], "ferry_steel", 14)
        p.cyl((x + 0.02, y, z + 0.25), (x + 0.16, y, z + 0.66), 0.055, "ride_bar_b2", 8); p.cyl((x + 0.16, y, z + 0.66), (x + 0.20, y, z + 0.78), 0.03, BRASS, 8)
        x = 18.85                                          # a bowl of lemons
        p.lathe(x, y, [(0.08, z), (0.20, z + 0.12), (0.21, z + 0.14)], "ride_bar_b1", 14)
        for q, w in ((-0.10, 0.17), (0.04, 0.19), (0.12, 0.16), (-0.02, 0.26)):
            p.lathe(x + q, y - 0.04, [(0.03, z + w - 0.07), (0.075, z + w - 0.02), (0.075, z + w + 0.02), (0.03, z + w + 0.07)], "ride_forge_cloth", 10)
    for k, x in enumerate((18.5, 27.2)):
        with S.part(f"pendant lamp {k}", line=0.8, swing=(CEIL, 0.040, 3.1, 0.9 * k)) as p:
            p.tube([(x, 1.3, 3.72), (x, 1.3, CEIL)], 0.02, BRASS, 5)
            p.lathe(x, 1.3, [(0.05, 3.72), (0.13, 3.66), (0.20, 3.55)], BRASS, 14)
            p.lathe(x, 1.3, [(0.08, 3.28), (0.19, 3.36), (0.22, 3.47), (0.19, 3.57)], "ride_bar_moon", 14)
    board("sign of the bar", 12.45, sign_glass, "ride_bar_front", 0.3)
    with S.part("cloth for three glasses", sun=0, line=0.6) as p:      # the game puts them there, each with its colour (GLASSES)
        u, v = GLASSES[0] - 0.30, GLASSES[2] + 0.30
        p.box(u, v, 1.24, 1.68, 1.16, 1.18, "ride_bar_velvet", skip="b")
        for x in GLASSES:
            q = [(x + 0.13 * math.cos(t), 1.46 + 0.13 * math.sin(t), 1.184) for t in (math.tau * i / 16 for i in range(16))]; p.poly(q, BRASS)
    with S.part("light on the floor of the bar", sun=0, line=0, cast=0) as p:
        for x in (18.5, 27.2):
            oval(p, x, 0.0, 1.5, 0.75, "ride_pool")
        p.poly([(a - 0.1, y0 + 0.05, 0.012), (b + 0.1, y0 + 0.05, 0.012), (b + 0.1, 0.92, 0.012), (a - 0.1, 0.92, 0.012)][::-1], "ride_shade")
        for m in (14.3, 30.8):
            p.poly([(m - 1.6, 1.30, 0.010), (m + 1.6, 1.30, 0.010), (m + 1.6, BACK, 0.010), (m - 1.6, BACK, 0.010)], "ride_shade")
    with S.part("lights in the ceiling", sun=0, line=0.6) as p:
        for x in (14.6, 16.5, 18.4, 20.3, 22.2, 24.1, 26.0, 27.9, 29.8, 31.7):
            p.cyl((x, -0.55, CEIL), (x, -0.55, CEIL - 0.04), 0.17, BRASS, 16); p.cyl((x, -0.55, CEIL - 0.04), (x, -0.55, CEIL - 0.05), 0.12, "vend_glow", 16)
    booth(14.3); booth(30.8)
    S.figure("steam of the coffee", "train_wisp", 26.62, 1.40, 2.10, 0.80, {"mid": "ride_steam_b"})
    with S.part("skylight of the bar") as p:               # one sees from outside where the light is on
        a, b = 17.6, 27.4
        p.box(a - 0.12, b + 0.12, 0.3, 2.0, 5.0, 5.18, "train_low")
        p.extrude([(a, 5.18), (b, 5.18), (b, 5.72), (b - 0.28, 5.98), (a + 0.28, 5.98), (a, 5.72)], "xz", 0.45, 1.9, "train_frame", side="train_roof")
        p.box(a - 0.10, b + 0.10, 0.36, 1.98, 5.72, 5.80, "train_low")
    with S.part("panes of the skylight", sun=0, line=0.7, cast=0) as p:
        n = 12
        for i in range(n):
            u, v = a + 0.12 + (b - a - 0.24) * i / n, a + 0.12 + (b - a - 0.24) * (i + 1) / n
            p.mark(rounded(u + 0.06, v - 0.06, 5.26, 5.66, 0.14, 4, "cd"), 0.45, "ride_bar_moon")
    with S.part("cowls on the roof") as p:
        for x in (14.0, 30.8):
            p.cyl((x, 0.9, 5.0), (x, 0.9, 5.34), 0.13, "train_low", 12)
            p.extrude(rounded(x - 0.36, x + 0.36, 5.34, 5.56, 0.10, 4, "cd"), "xz", 0.6, 1.2, "train_top", side="train_roof")
    under("bar", x0, x1, (x0 + 3.1, x1 - 3.1), ((17.6, 20.0, -0.98, "train_low"), (20.3, 21.6, -0.88, "train_frame"), (23.2, 26.4, -1.0, "train_low")))


# ================================================================== Kuri: a fire under a hood
HEARTH = (39.7, 43.1)
ANVIL = (46.3, 0.62, 0.74)                                 # the middle of its face, how deep in the picture, how high. A weapon up to 2.6 long lies there


def sword(p, x, z, y, long, grip="ride_forge_cloth", sheath="ride_forge_iron"):
    """A sword in its sheath, lying: hilt on the right, a little curve in it."""
    n = 10
    up = lambda t: 0.10 * long * 0.35 * (1 - (2 * t - 1) ** 2)
    pts = [(x + long * 0.74 * i / n, z + up(i / n * 0.74)) for i in range(n + 1)]
    p.mark([(a, b - 0.035) for a, b in pts] + [(a, b + 0.035) for a, b in pts[::-1]], y, sheath)
    a, b = pts[-1]
    p.mark(rect(a - 0.012, a + 0.03, b - 0.085, b + 0.085), y, BRASS, 0.012)
    e = (x + long, z + up(1.0) + 0.005)
    p.mark([(a + 0.03, b - 0.032), (e[0], e[1] - 0.034), (e[0], e[1] + 0.034), (a + 0.03, b + 0.036)], y, grip, 0.010)
    for i in range(1, 6):
        q = a + 0.03 + (e[0] - a - 0.03) * i / 6
        p.wire([(q - 0.02, y - 0.02, b - 0.03), (q + 0.02, y - 0.02, b + 0.03)], 0.4)


def forge():
    x0, x1 = FORGE
    slots = [rounded(u, u + 1.35, 2.98, 3.40, 0.12, 4) for u in (45.15, 46.85, 48.55)]
    coach("forge", x0, x1, "ride_forge_wall", "ride_forge_dado", "ride_forge_rib", "ride_forge_floor", "ride_forge_ceil", slots, [(35.7, 38.3, 1)], frames="ride_forge_wood", ribs=(38.75, 44.15, 50.75), low=0.50)
    with S.part("ribs of the van", sun=0, line=0.8) as p:
        for x in (38.75, 44.15, 50.75, 56.2):
            p.box(x - 0.10, x + 0.10, BACK - 0.14, BACK, 0, 3.62, "ride_forge_rib", skip="kb")
            for z in (0.3, 0.7, 1.1, 1.9, 2.3, 2.7, 3.1):
                p.wire([(x + 0.0 + 0.03 * math.cos(q), BACK - 0.15, z + 0.03 * math.sin(q)) for q in (0, 1.57, 3.14, 4.71, 6.28)], 0.4)
        for q in slots:
            a, b = wide_of(q)
            p.extrude([rounded(a - 0.09, b + 0.09, 2.89, 3.49, 0.18, 4), q], "xz", BACK - 0.05, BACK, "ride_forge_rib", side="ride_forge_rib")
    a, b = HEARTH; m = (a + b) / 2
    with S.part("hearth", sun=0, line=0.85) as p:
        p.box(a, b, 1.05, 2.52, 0, 0.92, "ride_forge_brick", skip="b")
        for k in range(1, 5):                              # courses of brick
            p.wire([(a, 1.042, 0.92 * k / 5), (b, 1.042, 0.92 * k / 5)], 0.4)
        for k in range(5):
            for i in range(7):
                x = a + 0.22 + 0.5 * i + (0.25 if k % 2 else 0)
                if x < b - 0.05:
                    p.wire([(x, 1.042, 0.92 * k / 5), (x, 1.042, 0.92 * (k + 1) / 5)], 0.35)
        p.box(a - 0.10, b + 0.10, 0.95, 2.55, 0.92, 1.04, "ride_forge_iron")
        p.box(a, b, 2.44, 2.54, 1.04, 2.2, "ride_forge_soot", skip="kb")
        for x in (a + 0.02, b - 0.14):
            p.box(x, x + 0.12, 1.02, 1.14, 1.04, 2.10, "ride_forge_iron")
        # the hood, and its pipe through the roof
        q0 = [(a - 0.14, 0.92), (b + 0.14, 0.92), (b + 0.14, 2.56), (a - 0.14, 2.56)]
        q1 = [(m - 0.46, 1.44), (m + 0.46, 1.44), (m + 0.46, 2.36), (m - 0.46, 2.36)]
        z0, z1 = 2.30, 3.52
        for i in range(4):
            j = (i + 1) % 4
            p.poly([(*q0[i], z0), (*q0[j], z0), (*q1[j], z1), (*q1[i], z1)], "ride_forge_iron")
        p.box(a - 0.16, b + 0.16, 0.90, 2.57, 2.08, 2.30, "ride_forge_iron", bottom="ride_forge_hot")
        p.cyl((m, 1.9, 3.50), (m, 1.9, CEIL), 0.36, "ride_forge_iron", 18)
        p.cyl((m, 1.9, 3.50), (m, 1.9, 3.60), 0.42, "ride_forge_rib", 18); p.cyl((m, 1.9, 4.28), (m, 1.9, 4.36), 0.42, "ride_forge_rib", 18)
    y = 1.55
    with S.part("coals", sun=0, line=0.6, cast=0) as p:
        heap = [(a + 0.22, 1.04)] + [(a + 0.22 + (b - a - 0.44) * i / 14, 1.10 + 0.22 * math.sin(math.pi * i / 14) + (0.05 if i % 2 else 0)) for i in range(15)] + [(b - 0.22, 1.04)]
        p.mark(heap, y, "ride_forge_ember")
        for x, z, r in ((m - 1.1, 1.13, 0.10), (m - 0.7, 1.20, 0.12), (m - 0.2, 1.22, 0.13), (m + 0.32, 1.22, 0.12), (m + 0.78, 1.18, 0.13), (m + 1.12, 1.12, 0.09)):
            p.mark(p.blot(x, z, 2 * r, 1.4 * r, 8, 0.25), y, "ride_forge_soot", 0.02)
        for x, z, r in ((m - 0.45, 1.13, 0.10), (m + 0.06, 1.12, 0.11), (m + 0.56, 1.13, 0.09)):
            p.mark(p.blot(x, z, 2 * r, 1.4 * r, 8, 0.25), y, "ride_forge_core", 0.022)
    S.figure("fire", "train_fire", m, y + 0.12, 1.14, 1.2, {"deep": "ride_forge_fire", "mid": "ride_bar_ring", "light": "ride_forge_core"})
    with S.part("light of the fire", sun=0, line=0, cast=0) as p:
        oval(p, m, 0.0, 2.5, 1.05, "ride_fire", 0.011); oval(p, m, 0.0, 3.9, 1.30, "ride_firefar", 0.012)
        for r, w in ((2.55, "ride_firewall"), (4.05, "ride_firewide")):      # and on the wall, in two steps
            q = [(m + r * math.cos(t), 1.45 + 0.92 * r * math.sin(t)) for t in (math.tau * i / 72 for i in range(72))]
            p.mark([(max(u, 38.72), min(max(v, 0.02), 3.55)) for u, v in q], BACK - 0.16, w)
    with S.part("blower", sun=0, line=0.8) as p:           # it feeds the fire with air
        p.cyl((39.0, 1.62, 0.42), (39.0, 1.36, 0.42), 0.36, "ride_forge_iron", 20, cap="ride_forge_rib"); p.cyl((39.0, 1.35, 0.42), (39.0, 1.30, 0.42), 0.12, BRASS, 12)
        p.box(39.0, a + 0.05, 1.38, 1.60, 0.10, 0.30, "ride_forge_iron")
    # the anvil: long and low, for one who kneels. Nothing lies on it: that is where the game lays the weapon (ANVIL)
    x, y, top = ANVIL
    with S.part("anvil", sun=0, line=1.0) as p:
        p.box(x - 0.66, x + 0.60, y - 0.34, y + 0.36, 0, 0.25, "ride_forge_wood", skip="b")
        for q in (-0.36, -0.04, 0.30):
            p.wire([(x + q, y - 0.348, 0.03), (x + q, y - 0.348, 0.23)], 0.4)
        p.box(x - 0.68, x + 0.62, y - 0.36, y + 0.38, 0.14, 0.20, BRASS)
        body = smooth([(x - 0.44, 0.25), (x + 0.42, 0.25), (x + 0.36, 0.33), (x + 0.20, 0.39), (x + 0.20, 0.45), (x + 0.40, 0.505), (x + 0.80, 0.525)], 3)[:-1] + [(x + 0.80, top - 0.075), (x - 0.72, top - 0.075)]
        horn = smooth([(x - 0.72, top - 0.075), (x - 1.10, top - 0.085), (x - 1.36, top - 0.05), (x - 1.12, 0.565), (x - 0.72, 0.50), (x - 0.28, 0.45), (x - 0.24, 0.39), (x - 0.38, 0.33), (x - 0.44, 0.25)], 4)
        p.extrude(body + horn[1:-1], "xz", y - 0.20, y + 0.20, "ride_forge_iron", side="ride_forge_rib")
        p.box(x - 0.74, x + 0.82, y - 0.23, y + 0.23, top - 0.085, top, "ride_forge_steel")
        p.mark(rect(x + 0.52, x + 0.62, top - 0.06, top - 0.02), y - 0.23, "ride_forge_soot")
    with S.part("glow on the anvil", sun=0, line=0, cast=0) as p:      # the fire shines on the side of it that is turned to it
        p.mark([(x - 1.33, top - 0.055), (x - 1.10, top - 0.09), (x - 0.72, top - 0.09), (x - 0.72, top - 0.13), (x - 1.08, top - 0.135)], y - 0.20, "ride_forge_hot", 0.008)
    with S.part("mat", floor=1, sun=0, line=0.6) as p:
        p.poly([(47.1, -0.62, 0.012), (49.75, -0.62, 0.012), (49.75, 1.0, 0.012), (47.1, 1.0, 0.012)], "ride_forge_mat")
        for y in (-0.52, 0.90):
            p.wire([(47.1, y, 0.016), (49.75, y, 0.016)], 0.6)
        for i in range(1, 12):
            x = 47.1 + 2.65 * i / 12; p.wire([(x, -0.52, 0.016), (x, 0.90, 0.016)], 0.25)
    # behind him nothing but the wall. On his other side lies his tools
    with S.part("board of tools", sun=0, line=0.8) as p:
        p.box(51.2, 55.8, BACK - 0.10, BACK, 1.86, 3.36, "ride_forge_wood", skip="k")
        p.wire([(51.2, BACK - 0.108, 2.36), (55.8, BACK - 0.108, 2.36)], 0.4); p.wire([(51.2, BACK - 0.108, 2.86), (55.8, BACK - 0.108, 2.86)], 0.4)
        for z in (2.08, 2.54, 3.0):
            for x in (51.75, 53.2):
                p.box(x - 0.035, x + 0.035, BACK - 0.34, BACK - 0.08, z - 0.09, z - 0.03, BRASS)
        p.tube([(53.95, BACK - 0.30, 3.16), (55.65, BACK - 0.30, 3.16)], 0.03, "ride_forge_steel", 6)
    with S.part("swords on the wall", sun=0, line=0.7) as p:
        sword(p, 51.42, 2.06, BACK - 0.30, 2.15); sword(p, 51.42, 2.52, BACK - 0.30, 2.15, "ride_forge_cloth", "ride_forge_brick"); sword(p, 51.42, 2.98, BACK - 0.30, 2.15)
    with S.part("tools on hooks", sun=0, line=0.7) as p:
        y = BACK - 0.34
        def hang(x):
            p.wire([(x, y - 0.02, 3.18), (x + 0.03, y - 0.02, 3.13), (x, y - 0.02, 3.08)], 0.8)
        for x, k in ((54.12, 1.0), (54.50, 0.86)):         # hammers, head down
            hang(x); p.mark(rect(x - 0.035, x + 0.035, 3.08 - 0.72 * k, 3.10), y, "ride_forge_mat"); p.mark([(x + u * k, 3.08 + v * k) for u, v in ((-0.17, -0.88), (0.10, -0.88), (0.19, -0.80), (0.19, -0.74), (0.10, -0.68), (-0.17, -0.68))], y, "ride_forge_iron", 0.012)
        for x, k in ((54.92, 1.0), (55.32, 0.88)):         # tongs
            hang(x)
            for s in (-1, 1):
                stroke(p, [(x + s * 0.03, 3.08), (x + s * 0.07, 3.08 - 0.45 * k), (x, 3.08 - 0.62 * k), (x - s * 0.09, 3.08 - 0.76 * k), (x - s * 0.02, 3.08 - 0.92 * k)], 0.045, y, "ride_forge_iron")
    with S.part("workbench", sun=0, line=0.85) as p:
        p.box(51.1, 55.9, 1.55, 2.52, 0.92, 1.04, "ride_forge_wood", bottom="ride_forge_iron")
        for x in (51.2, 55.62):
            p.box(x, x + 0.18, 1.62, 1.80, 0, 0.92, "ride_forge_iron", skip="b")
        p.box(53.7, 55.62, 1.60, 2.5, 0.18, 0.92, "ride_forge_iron", skip="b")
        for k in range(3):
            p.wire([(53.76, 1.592, 0.24 + 0.22 * k), (55.56, 1.592, 0.24 + 0.22 * k), (55.56, 1.592, 0.42 + 0.22 * k), (53.76, 1.592, 0.42 + 0.22 * k), (53.76, 1.592, 0.24 + 0.22 * k)], 0.5)
            p.box(54.46, 54.86, 1.56, 1.6, 0.31 + 0.22 * k, 0.345 + 0.22 * k, BRASS)
        x = 51.85                                          # a vice
        p.extrude([(x - 0.20, 1.04), (x + 0.12, 1.04), (x + 0.10, 1.10), (x + 0.04, 1.16), (x + 0.30, 1.18), (x + 0.30, 1.26), (x + 0.02, 1.27), (x + 0.02, 1.42), (x - 0.12, 1.42), (x - 0.18, 1.28), (x - 0.30, 1.26), (x - 0.30, 1.16), (x - 0.10, 1.12)], "xz", 1.62, 1.86, "ride_forge_iron", side="ride_forge_iron")
        p.extrude([(x + 0.07, 1.27), (x + 0.24, 1.27), (x + 0.19, 1.42), (x + 0.07, 1.42)], "xz", 1.62, 1.86, "ride_forge_iron", side="ride_forge_iron")
        p.cyl((x + 0.30, 1.74, 1.22), (x + 0.44, 1.74, 1.22), 0.035, "ride_forge_steel", 8); p.cyl((x + 0.42, 1.74, 1.08), (x + 0.42, 1.74, 1.36), 0.022, "ride_forge_steel", 6)
        for i, x in enumerate((52.75, 53.05, 52.90)):      # rolls of yellow cloth for the handles
            z = 1.04 + (0.24 if i == 2 else 0)
            p.cyl((x, 1.70, z + 0.12), (x, 1.95, z + 0.12), 0.13, "ride_forge_cloth", 14); p.mark(circle(x, z + 0.12, 0.045, 8), 1.70, "ride_forge_wood")
        for i, (u, v) in enumerate(((54.35, 55.75), (54.45, 55.70), (54.40, 55.55))):      # bars of steel that wait
            p.box(u, v, 1.66 + 0.1 * i, 1.90, 1.04 + 0.075 * i, 1.115 + 0.075 * i, "ride_forge_steel")
    with S.part("trough", sun=0, line=0.8) as p:           # water, to cool the blade
        x, y = 50.05, 1.95
        p.lathe(x, y, [(0.36, 0.0), (0.42, 0.62)], "ride_forge_wood", 18, caps=False)
        for z, r in ((0.12, 0.385), (0.50, 0.42)):
            p.lathe(x, y, [(r, z), (r + 0.004, z + 0.06)], "ride_forge_iron", 18, caps=False)
        p.poly([(x + 0.40 * math.cos(math.tau * i / 18), y + 0.40 * math.sin(math.tau * i / 18), 0.55) for i in range(18)], "ride_eng_dado")
    with S.part("under the bench", sun=0, line=0.75) as p:
        p.box(51.6, 52.6, 1.9, 2.45, 0, 0.42, "ride_forge_floor", skip="b"); p.box(51.75, 52.45, 1.95, 2.4, 0.42, 0.74, "ride_forge_brick", skip="b")
        p.wire([(51.6, 1.892, 0.21), (52.6, 1.892, 0.21)], 0.4)
    with S.part("lamp over the anvil", line=0.85, swing=(CEIL, 0.040, 3.2, 1.7)) as p:
        x, y = 47.2, 1.3
        p.tube([(x, y, 3.92), (x, y, CEIL)], 0.018, "ride_forge_iron", 5)
        p.lathe(x, y, [(0.40, 3.66), (0.16, 3.84), (0.07, 3.94)], "ride_forge_iron", 18)
        p.lathe(x, y, [(0.10, 3.58), (0.16, 3.62), (0.16, 3.67)], "vend_glow", 12)
    board("sign of the forge", 36.05, sign_hammer, "ride_forge_iron", 1.1)
    with S.part("light over the anvil", sun=0, line=0, cast=0) as p:
        oval(p, 47.1, 0.25, 2.5, 1.0, "ride_pool")
        p.poly([(39.6, 1.0, 0.013), (43.2, 1.0, 0.013), (43.2, 1.3, 0.013), (39.6, 1.3, 0.013)], "ride_shade")
        p.poly([(51.0, 1.45, 0.013), (56.0, 1.45, 0.013), (56.0, BACK, 0.013), (51.0, BACK, 0.013)], "ride_shade")
    with S.part("luggage of the van", sun=0, line=0.8) as p:
        p.box(35.2, 36.5, 1.7, 2.45, 0, 0.62, "ride_forge_floor", skip="b"); p.box(35.35, 36.25, 1.75, 2.4, 0.62, 1.06, "hall_teal", skip="b")
        p.wire([(35.2, 1.692, 0.31), (36.5, 1.692, 0.31)], 0.4)
        for x in (35.55, 35.98):
            p.box(x, x + 0.06, 1.73, 1.75, 0.62, 1.06, WOOD, skip="k")
    with S.part("chimney") as p:
        p.cyl((m, 1.4, 5.0), (m, 1.4, 5.86), 0.30, "train_low", 18); p.cyl((m, 1.4, 5.78), (m, 1.4, 5.90), 0.37, "train_frame", 18); p.cyl((m, 1.4, 5.0), (m, 1.4, 5.12), 0.44, "train_frame", 18)
        p.box(47.2, 52.6, 0.6, 2.0, 5.0, 5.16, "train_low"); p.extrude(rounded(47.4, 52.4, 5.12, 5.46, 0.14, 4, "cd"), "xz", 0.7, 1.9, "train_top", side="train_roof")
    S.figure("smoke of the forge", "train_smoke", m, 1.4, 5.86, 2.2, {"deep": "ride_smoke", "mid": "ride_smoke_b"})
    under("forge", x0, x1, (x0 + 3.1, x1 - 3.1), ((41.0, 43.4, -0.98, "train_low"), (44.4, 47.6, -1.0, "train_low"), (47.9, 49.0, -0.86, "train_frame")))


# ================================================================== Momo: a small sun in a glass
SUN = (65.4, 1.75)


MOUTH = (70.45, 1.36, 0.46)                                # its middle, how high, how wide it is open. Its front stands at the depth 1.0


def mouth():
    """Where the engine is fed: a round mouth that is always open, and one looks into the light in it. What she throws in flies to MOUTH."""
    x, z, r = MOUTH; a, b, y = x - 1.02, x + 1.02, 1.12
    with S.part("head of the boiler", sun=0, line=0.95) as p:
        p.extrude(rounded(a, b, 0.0, 2.30, 0.62, 9, "cd"), "xz", y, 2.55, "ride_eng_body", side="ride_eng_body")
        p.box(a - 0.10, b + 0.10, y - 0.10, 2.57, 0, 0.16, "ride_eng_iron", skip="b")
        q = [(u, v) for u, v in rounded(a + 0.09, b - 0.09, 0.26, 2.21, 0.54, 9, "cd")]
        p.wire([(u, y - 0.012, v) for u, v in q + q[:1]], 0.5)
        for t in range(12):                                # bolts round the ring
            c = math.tau * (t + 0.5) / 12; u, v = x + (r + 0.27) * math.cos(c), z + (r + 0.27) * math.sin(c)
            p.wire([(u + 0.028 * math.cos(w), y - 0.02, v + 0.028 * math.sin(w)) for w in (0, 1.57, 3.14, 4.71, 6.28)], 0.5)
    with S.part("light in the mouth", sun=0, line=0) as p:
        p.mark(circle(x, z, r + 0.02, 40), y - 0.02, "ride_eng_deep"); p.mark(circle(x + 0.03, z - 0.02, r * 0.86, 40), y - 0.02, "ride_eng_amber", 0.010)
    S.figure("the light boils", "train_sun", x + 0.04, y - 0.045, z - 0.03 - r * 0.70, r * 1.40, {"mid": "ride_eng_gold", "light": "ride_eng_core"})
    with S.part("lips of the mouth", sun=0, line=0.95) as p:
        p.extrude([circle(x, z, r + 0.17, 40), circle(x, z, r, 40)], "xz", y - 0.13, y, BRASS, side=BRASS)
        q = circle(x, z, r + 0.085, 40); p.wire([(u, y - 0.135, v) for u, v in q + q[:1]], 0.45)
    with S.part("lid of the mouth", sun=0, line=0.9) as p:      # swung open to the left, for good
        for h in (z - 0.26, z + 0.20):
            p.box(x - r - 0.30, x - r - 0.10, y - 0.16, y - 0.05, h, h + 0.08, "ride_eng_iron")
        p.cyl((x - r - 0.27, y - 0.13, z - 0.30), (x - r - 0.27, y - 0.13, z + 0.32), 0.04, "ride_eng_iron", 10)
        q = [(x - r - 0.29 - 0.15 * math.sin(math.pi * i / 14) - 0.0, z + (r + 0.12) * math.cos(math.pi * i / 14)) for i in range(15)]
        p.extrude(q + [(x - r - 0.27, z - r - 0.12), (x - r - 0.27, z + r + 0.12)][:0], "xz", y - 0.62, y - 0.14, "ride_eng_iron", side="ride_eng_iron")
    with S.part("two gauges over the mouth", sun=0, line=0.8) as p:
        for u, t in ((-0.30, 55), (0.30, 125)):
            p.cyl((x + u, y, 2.04), (x + u, y - 0.07, 2.04), 0.145, BRASS, 20); p.mark(circle(x + u, 2.04, 0.108, 20), y - 0.07, "ferry_cream", 0.004)
            p.wire([(x + u, y - 0.085, 2.04), (x + u + 0.085 * math.cos(math.radians(t)), y - 0.085, 2.04 + 0.085 * math.sin(math.radians(t)))], 0.9)
    with S.part("light before the mouth", sun=0, line=0, cast=0) as p:
        oval(p, x + 0.1, 0.35, 1.5, 0.72, "ride_sunlight", 0.012)


def engine():
    x0, x1 = ENGINE
    coach("engine", x0, x1 + 0.1, "ride_eng_wall", "ride_eng_dado", BRASS, "ride_eng_floor", "ride_eng_ceil", [], [], right=False, frames="ride_bar_front", ribs=(62.0, 72.0, 75.9), low=0.56, gate=(*DOOR, "ride_door"), end=[(83.95, FRONT), (84.30, 0.0), (84.0, BACK)])
    sx, sy = SUN
    with S.part("plates of the floor", floor=1, sun=0, line=0.4) as p:
        for i in range(1, 12):
            x = x0 + 2.0 * i; p.wire([(x, FRONT + RIM, 0.004), (x, 0.40, 0.004)], 0.8)
    a, b = 60.4, 69.5
    with S.part("engine", sun=0, line=0.9) as p:
        p.extrude(rounded(a, b, 0.0, 1.22, 0.16, 4, "cd"), "xz", 1.12, 2.55, "ride_eng_body", side="ride_eng_body")
        p.box(a - 0.10, b + 0.10, 1.02, 2.57, 0, 0.16, "ride_eng_iron", skip="b")
        p.box(a + 0.02, b - 0.02, 1.08, 1.12, 1.00, 1.07, BRASS, skip="k")
        p.box(67.35, 67.85, 1.09, 2.56, 0.16, 1.235, "ride_eng_pink", skip="bk")
        for x in (63.45, 64.75, 66.05):                     # flaps to look inside, shut
            p.mark(rounded(x - 0.52, x + 0.52, 0.28, 0.90, 0.10, 4), 1.12, "ride_eng_body", 0.012)
            q = rounded(x - 0.52, x + 0.52, 0.28, 0.90, 0.10, 4); p.wire([(u, 1.10, v) for u, v in q + q[:1]], 0.7)
            p.box(x - 0.13, x + 0.13, 1.04, 1.11, 0.56, 0.62, BRASS)
        for x in (a + 0.2, b - 0.2, 67.2, 68.0):
            for z in (0.30, 0.86):
                p.wire([(x + 0.035 * math.cos(q), 1.105, z + 0.035 * math.sin(q)) for q in (0, 1.57, 3.14, 4.71, 6.28)], 0.5)
    # the glass with the sun in it
    with S.part("glass of the sun", sun=0, line=0.9) as p:
        p.lathe(sx, sy, [(1.02, 1.18), (1.06, 1.26), (1.06, 1.42), (0.90, 1.52)], "ride_eng_iron", 28)
        p.lathe(sx, sy, [(1.075, 1.28), (1.075, 1.36)], BRASS, 28, caps=False)
        p.lathe(sx, sy, [(0.84, 1.50), (0.84, 3.62)], "ride_eng_amber", 28)
        p.lathe(sx, sy, [(0.90, 3.60), (1.06, 3.70), (1.06, 3.86), (0.70, 4.02), (0.46, 4.12), (0.46, CEIL)], "ride_eng_iron", 28)
        p.lathe(sx, sy, [(1.075, 3.74), (1.075, 3.82)], BRASS, 28, caps=False)
    S.figure("the sun boils", "train_sun", sx, sy - 0.868, 2.56 - 0.62, 1.24, {"mid": "ride_eng_gold", "light": "ride_eng_core"})
    with S.part("the sun", sun=0, line=0) as p:
        y, z = sy - 0.86, 2.56
        disc = lambda r: [(min(max(u, sx - 0.60), sx + 0.60), v) for u, v in circle(sx, z, r, 48)]
        p.mark(disc(0.90), y, "ride_eng_glow", 0.002)
    with S.part("ribs of the glass", sun=0, line=0.8) as p:
        for x in (sx - 0.80, sx + 0.80):
            p.box(x - 0.05, x + 0.05, sy - 0.62, sy - 0.40, 1.45, 3.70, BRASS)
    with S.part("shine of the glass", sun=0, line=0, cast=0) as p:
        for u, w in ((-0.62, 0.10), (-0.46, 0.04), (0.58, 0.05)):
            p.mark(rect(sx + u, sx + u + w, 1.62, 3.52), sy - 0.90, "ride_glare")
        for r, m in ((2.35, "ride_sunlight"), (3.3, "ride_sunfar")):
            q = [(sx + r * math.cos(t), 2.56 + r * math.sin(t)) for t in (math.tau * i / 64 for i in range(64))]
            q = [(u, min(max(v, 0.02), 3.56)) for u, v in q]
            p.mark(q, BACK - 0.10, m)
        oval(p, sx, -0.15, 3.0, 1.15, "ride_sunlight", 0.011); oval(p, sx, -0.15, 5.0, 1.32, "ride_sunfar", 0.010)
    with S.part("flywheel", sun=0, line=0.85, turn=(61.95, 0.86, 1.06, 70)) as p:
        cx, cz = 61.95, 1.06
        q, h = circle(cx, cz, 1.0, 40), circle(cx, cz, 0.80, 40)
        p.extrude([q, h], "xz", 0.78, 0.95, "ride_eng_iron", side="ride_eng_iron")
        for i in range(6):
            t = math.tau * i / 6; c, s = math.cos(t), math.sin(t)
            p.mark([(cx + 0.14 * c - 0.06 * s, cz + 0.14 * s + 0.06 * c), (cx + 0.84 * c - 0.04 * s, cz + 0.84 * s + 0.04 * c), (cx + 0.84 * c + 0.04 * s, cz + 0.84 * s - 0.04 * c), (cx + 0.14 * c + 0.06 * s, cz + 0.14 * s - 0.06 * c)], 0.84, "ride_eng_iron")
        p.cyl((cx, 0.90, cz), (cx, 0.70, cz), 0.19, BRASS, 16)
    with S.part("shaft of the wheel", sun=0, line=0.8) as p:
        p.cyl((61.95, 0.95, 1.06), (61.95, 1.2, 1.06), 0.10, "ride_eng_iron", 10)
    with S.part("pipes", sun=0, line=0.85) as p:
        from place_kit import bend
        y = 1.95
        for path, r, m in (([(sx - 1.0, y, 3.78), (59.6, y, 3.78), (59.6, y, 0.1)], 0.15, "ride_eng_body"), ([(sx + 1.0, y, 3.78), (68.5, y, 3.78), (68.5, y, 1.2)], 0.15, "ride_eng_body"),
                           ([(75.72, 2.40, 3.14), (67.6, 2.40, 3.14), (67.6, 2.40, 1.2)], 0.07, BRASS)):
            p.tube(bend(path, 0.45) if len(path) > 2 else path, r, m, 14)
        for x, z in ((62.6, 3.78), (67.45, 3.78)):
            p.cyl((x - 0.06, y, z), (x + 0.06, y, z), 0.21, BRASS, 16)
        for x, z in ((59.6, 2.2), (68.5, 2.2)):
            p.cyl((x, y, z - 0.06), (x, y, z + 0.06), 0.21, BRASS, 16)
        # high along the wall two pipes go on to the front
        p.tube([(68.6, 2.42, 3.40), (75.72, 2.42, 3.40)], 0.09, "ride_eng_body", 10)
        for z, k in ((3.40, 0.15), (3.14, 0.13)):          # the box they end in
            p.cyl((75.62, 2.41, z), (75.70, 2.41, z), k, BRASS, 14)
        p.box(75.72, 76.10, 2.18, BACK, 3.0, 3.56, "ride_eng_iron", skip="k")
    mouth()
    with S.part("handwheels", sun=0, line=0.7) as p:
        for x, z in ((68.5, 2.75),):
            p.cyl((x, y - 0.12, z), (x, y - 0.40, z), 0.03, "ride_eng_iron", 6)
            q, h = circle(x, z, 0.20, 18), circle(x, z, 0.14, 18); p.extrude([q, h], "xz", y - 0.44, y - 0.38, "ride_eng_pink", side="ride_eng_pink")
            p.box(x - 0.16, x + 0.16, y - 0.43, y - 0.39, z - 0.02, z + 0.02, "ride_eng_pink"); p.box(x - 0.02, x + 0.02, y - 0.43, y - 0.39, z - 0.16, z + 0.16, "ride_eng_pink")
    # her own corner, right of her: a chest of tools, a jacket on a hook, a kettle
    with S.part("chest of tools", sun=0, line=0.85) as p:
        u, v = 74.75, 76.15
        p.box(u, v, 1.55, 2.5, 0.10, 1.16, "ride_eng_body", skip="b"); p.box(u - 0.04, v + 0.04, 1.51, 2.54, 1.16, 1.24, "ride_eng_iron")
        for x in (u + 0.14, v - 0.14):
            p.cyl((x, 1.62, 0.07), (x, 1.72, 0.07), 0.08, "ride_eng_iron", 10)
        for k in range(4):
            z = 0.17 + 0.245 * k; p.wire([(u + 0.06, 1.542, z), (v - 0.06, 1.542, z), (v - 0.06, 1.542, z + 0.20), (u + 0.06, 1.542, z + 0.20), (u + 0.06, 1.542, z)], 0.5)
            p.box(u + 0.40, v - 0.40, 1.50, 1.55, z + 0.11, z + 0.145, "ferry_steel")
        x = 75.75                                          # a kettle that is always hot
        p.lathe(x, 1.9, [(0.20, 1.24), (0.24, 1.32), (0.22, 1.48), (0.10, 1.58), (0.03, 1.62)], BRASS, 16); p.tube([(x - 0.20, 1.9, 1.36), (x - 0.34, 1.9, 1.46), (x - 0.38, 1.9, 1.54)], 0.035, BRASS, 6)
        p.tube([(x - 0.17, 1.9, 1.54), (x - 0.12, 1.9, 1.74), (x + 0.12, 1.9, 1.74), (x + 0.17, 1.9, 1.54)], 0.02, "ride_eng_iron", 5)
        S.figure("steam of the kettle", "train_wisp", 75.36, 1.88, 1.60, 0.62, {"mid": "ride_steam_b"})
        x = 75.05; p.lathe(x, 1.8, [(0.08, 1.24), (0.09, 1.44)], "ferry_cream", 12); p.box(x + 0.08, x + 0.14, 1.78, 1.82, 1.29, 1.39, "ferry_cream")
    # the door
    m = (DOOR[0] + DOOR[1]) / 2
    with S.part("sign over the door", sun=0, line=0.7) as p:
        p.box(m - 0.98, m + 0.98, 1.84, 2.10, 3.60, 4.26, "ride_eng_iron")
        p.mark(rounded(m - 0.90, m + 0.90, 3.67, 4.19, 0.06, 3), 1.84, "ride_signink")
        p.mark(rect(m + 0.16, m + 0.56, 3.71, 4.15), 1.83, "ride_sign"); runner(p, m - 0.40, 3.71, 0.44, 1.82, "ride_sign")
    with S.part("light at the door", sun=0, line=0, cast=0) as p:
        p.poly([(DOOR[0] - 0.15, BACK - 0.06, 0.012), (DOOR[1] + 0.15, BACK - 0.06, 0.012), (DOOR[1] + 0.9, -1.36, 0.012), (DOOR[0] - 0.9, -1.36, 0.012)][::-1], "ride_pool")
    with S.part("lamps by the door", sun=0, line=0.7) as p:
        for x in (DOOR[0] - 0.30, DOOR[1] + 0.30):
            p.box(x - 0.09, x + 0.09, BACK - 0.10, BACK, 2.28, 3.02, BRASS, skip="k"); p.mark(rounded(x - 0.055, x + 0.055, 2.34, 2.96, 0.05, 4), BACK - 0.10, "vend_glow")
    with S.part("sill of the door", floor=1, sun=0, line=0.5) as p:
        p.poly([(DOOR[0], 2.18, 0.014), (DOOR[1], 2.18, 0.014), (DOOR[1], BACK - 0.05, 0.014), (DOOR[0], BACK - 0.05, 0.014)], "ferry_steel")
        for k in range(1, 4):
            p.wire([(DOOR[0], 2.18 + 0.1 * k, 0.018), (DOOR[1], 2.18 + 0.1 * k, 0.018)], 0.5)
    lamps(x0 + 0.78, ROOF_END - 0.3)
    board("sign of the engine", 59.55, sign_wheel, "ride_eng_iron", 2.2)
    # on the roof
    with S.part("roof of the engine") as p:
        p.extrude([(59.6, 5.0), (76.4, 5.0), (75.6, 5.62), (60.4, 5.62)], "xz", 0.55, 2.1, "train_top", side="train_roof")
        for k in range(5):
            u = 61.0 + 2.9 * k
            if abs(u + 1.0 - sx) < 1.0:
                continue
            p.box(u, u + 2.2, 0.52, 0.56, 5.14, 5.48, "train_low", skip="k")
            for i in range(1, 5):
                p.wire([(u + 0.06, 0.51, 5.14 + 0.34 * i / 5), (u + 2.14, 0.51, 5.14 + 0.34 * i / 5)], 0.5)
        for x in (sx - 0.42, sx + 0.42):
            p.cyl((x, 1.3, 5.6), (x, 1.3, 6.12), 0.22, "train_low", 16); p.cyl((x, 1.3, 6.04), (x, 1.3, 6.16), 0.28, "train_frame", 16)
    S.figure("steam of the engine", "train_steam", sx - 0.42, 1.3, 6.12, 1.8, {"deep": "ride_steam", "mid": "ride_steam_b"})
    pantograph(78.6)
    under("engine", x0, x1, (x0 + 3.3, x1 - 3.6), ((65.4, 68.6, -1.0, "train_low"), (69.0, 72.4, -1.02, "train_low"), (72.8, 74.6, -0.88, "train_frame")))


def pantograph(x):
    with S.part("pantograph", line=0.8) as p:
        p.box(x - 0.9, x + 0.9, 0.22, 1.32, 5.0, 5.20, "train_low")
        for y in (0.34, 1.16):
            p.tube([(x + 0.55, y, 5.18), (x - 0.75, y, 6.55), (x + 0.45, y, 7.92)], 0.04, "deck", 6)
        p.tube([(x - 0.75, 0.29, 6.55), (x - 0.75, 1.21, 6.55)], 0.04, "deck", 6)
        for a in (x + 0.35, x + 0.62):
            p.tube([(a, -0.15, 7.84), (a, 0.08, 7.96), (a, 1.42, 7.96), (a, 1.65, 7.84)], 0.03, "deck", 6)


# ================================================================== the nose, cut open too
NX = HOOD - 24.2
NOSE = [(a + NX, b) for a, b in [(25.7, SILL)] + arc((25.7, SILL), (26.62, SILL), (26.72, 0.7), 7)[1:] + arc((26.72, 0.7), (26.80, 1.35), (26.25, 2.55), 6)[1:] + arc((26.25, 2.55), (25.12, ROOF), (23.95, ROOF), 10)[1:]]


def inset(pts, d):
    out = []
    for i, (x, z) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]; k = math.hypot(dx, dz)
        out.append((x - dz / k * d, z + dx / k * d))       # NOSE runs upwards: inside lies on its left
    return out


def nose():
    outer, inner = NOSE, inset(NOSE, 0.16)
    lo = next(i for i, q in enumerate(outer) if q[1] > 1.75); hi = next(i for i, q in enumerate(outer) if q[1] > 3.6)
    ring = lambda i, j: outer[i:j + 1] + inner[i:j + 1][::-1]
    n = len(outer) - 1
    with S.part("arch of the cab", sun=0, line=0.85) as p:      # the wall of the coach ends in it
        q = [cove(i / 7) for i in range(8)]
        p.extrude([(BACK - 0.14, 0.0), (BACK + 0.10, 0.0), (BACK + 0.10, 3.62), *q[1:], (1.0, CEIL), (1.0, CEIL - 0.13), *[(a - 0.14 * math.cos(math.pi / 2 * i / 7), b - 0.13 * math.sin(math.pi / 2 * i / 7)) for i, (a, b) in list(enumerate(q))[::-1]]], "yz", HOOD - 0.16, HOOD + 0.16, "ride_eng_dado", side="ride_eng_dado")
    with S.part("shell of the nose, inside", sun=0, line=0.8) as p:
        for i, j, m in ((0, lo, "ride_eng_dado"), (hi, n, "ride_eng_ceil")):
            p.extrude(ring(i, j), "xz", FRONT + 0.3, BACK + 0.1, m, side=m)
        q = [(HOOD - 0.05, 0.0)] + [w for w in inner if w[1] > 0.02] + [(HOOD - 0.05, inner[-1][1])]
        glass_ = [(HOOD + 0.55, LOW), (inner[lo][0] - 0.30, LOW), (inner[hi][0] - 0.42, HIGH), (HOOD + 0.55, HIGH)]
        p.extrude([q, glass_], "xz", BACK, BACK + 0.12, "ride_eng_wall", side="train_frame")
    with S.part("shell of the nose") as p:
        for i, j in ((0, lo), (hi, n)):
            p.extrude(ring(i, j), "xz", FRONT, FRONT + 0.3, "train", side="train_frame")
        p.extrude(ring(lo, hi), "xz", FRONT + 0.04, FRONT + 0.12, "pane", side="train_frame")
    with S.part("driver", sun=0, line=0.85) as p:          # her seat, and the desk with three levers
        x = 80.95
        p.box(x - 0.05, x + 0.05, 1.0, 1.1, 0, 0.5, "ride_eng_iron"); p.box(x - 0.34, x + 0.30, 0.72, 1.42, 0.5, 0.62, "ride_bar_front")
        p.extrude(rounded(x - 0.42, x - 0.26, 0.55, 1.34, 0.07, 3, "cd"), "xz", 0.74, 1.40, "ride_bar_front")
        q = [(82.35, 0), (83.9, 0), (83.9, 1.18), (82.75, 1.02), (82.35, 0.84)]
        p.extrude(q, "xz", 0.45, 2.55, "ride_eng_body", side="ride_eng_body")
        p.box(82.35, 83.9, 0.42, 0.45, 0.66, 0.72, BRASS, skip="k")
        for k, x in enumerate((82.75, 83.05, 83.35)):
            z = 0.98 + 0.09 * k; p.cyl((x, 0.75, z), (x - 0.12, 0.75, z + 0.36), 0.025, "ferry_steel", 6); p.lathe(x - 0.12, 0.75, [(0.03, z + 0.33), (0.065, z + 0.38), (0.065, z + 0.42), (0.03, z + 0.47)], "ride_eng_pink" if k == 1 else "ride_eng_iron", 10)
    with S.part("head lamp", sun=0) as p:
        p.extrude(rounded(26.22 + NX, 26.64 + NX, 1.30, 1.53, 0.1, 4), "xz", FRONT - 0.04, FRONT + 0.05, "lamp", side="train_frame")
    with S.part("beam of the lamp", sun=0, line=0, cast=0) as p:
        x = 26.66 + NX
        p.mark([(x, 1.36), (x + 14, -0.9), (x + 14, 4.0), (x, 1.48)], -0.4, "ride_beam")


# ================================================================== under it: a narrow bridge, and the water with all the lights in it
def bridge():
    """One long beam with two rails. The piers and the masts glide past (train_city.py)."""
    with S.part("bridge", cast=0) as p:
        p.box(-90, 180, -1.30, 1.45, -1.70, -1.36, "deck_low", front="deck", skip="lr"); p.box(-90, 180, -1.36, -1.26, -1.36, -1.28, "deck", skip="lr")
        for y in (-0.75, 0.75):
            p.box(-90, 180, y - 0.06, y + 0.06, -1.36, RAIL, "far_rail", top="train_roof", skip="lr")


def in_the_water():
    """Light falls out of the coaches on the water: long broken strokes, in the colour of whoever lives there. Only the mirror sees them."""
    r = random.Random(4)
    with S.part("light on the water", sun=0, line=0, cast=0, only="water") as p:
        for x0, x1, m, n in ((2.9, 8.9, "ride_w_cream", 10), (12.8, 15.8, "ride_w_cream", 5), (18.4, 27.3, "ride_w_amber", 14), (29.3, 32.3, "ride_w_cream", 5), (39.4, 43.4, "ride_w_ember", 8), (45.4, 49.0, "ride_w_cream", 4),
                             (63.0, 67.8, "ride_w_gold", 9), (69.6, 71.4, "ride_w_ember", 4), (73.0, 75.6, "ride_w_mint", 4), (76.8, 79.6, "ride_w_cream", 6)):
            for i in range(n):
                t = (i + 0.5) / n
                x = x0 + (x1 - x0) * t + r.uniform(-0.12, 0.12)
                w = r.choice((0.05, 0.10, 0.16, 0.24)) * (1.15 - abs(t - 0.5))
                h = (0.95 + 0.85 * math.sin(math.pi * t)) * r.uniform(0.75, 1.15)
                p.mark([(x - w, WATER), (x + w, WATER), (x + w * 0.8, WATER + h * 0.7), (x + w * 0.15, WATER + h), (x - w * 0.5, WATER + h * 0.8)], FRONT - 0.02, m)


def sunshine():
    with S.part("sun on the floor", sun=0, line=0, cast=0) as p:
        for a, b in ((2.95, 5.75), (6.15, 8.95), (12.9, 15.7), (29.4, 32.2)):
            m = (a + b) / 2                                # the bar over the pane throws its shadow too
            for u, v in ((a + 0.1, m - 0.06), (m + 0.06, b - 0.1)):
                p.poly([(u - 0.2, 1.15, 0.014), (u - 1.1, -0.95, 0.014), (v - 1.1, -0.95, 0.014), (v - 0.2, 1.15, 0.014)], "ride_day")


sunshine(); seats(); gangway(SEATS[1], BAR[0]); bar(); gangway(BAR[1], FORGE[0]); forge(); gangway(FORGE[1], ENGINE[0]); engine(); nose(); red_line(); bridge(); in_the_water()

if __name__ == "__main__":
    S.save()
