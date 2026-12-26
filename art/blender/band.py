"""The practice room of a band, in a cellar. They have just left: the amplifiers still glow, and one spot still stands on the drums.
A small room behind a door without a sign: 28 wide, the door on the left, nothing to do but look, hop on two boxes and find something.

Its grid is game/rooms/band_01.json (plan_small.py draws it). x and height are the cells of the room, height 0 is its floor.
One picture: dark red foam on all walls, black stacks of loudspeakers left and right, and between them the drums in a cone of light. What she
finds stands before them, in the foot of that cone, or two things before the two stacks. Everything outside of it lies in the dark, and only
small things glow there. The end of the cellar, from x 21.7 on, is bare: there stands the capsule (art/blender/capsule.py).
"""
import math
import os
import sys

from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import neon, sag, smooth
from place_kit import Place, circle, rect, rounded

S = Place("band", seed=47, palette="station")
S.wide(28)
S.dry(-14, 42, 12.0, -9, 40)
F, BACK, TOP, END = -1.5, 6.5, 6.0, 25.0                                   # the front of the floor, the back wall, the ceiling, the closed end
POD = (15.0, 20.45)
KIT, STAGE, EDGE = 17.5, 0.55, 2.95                                        # the middle of the drums, the podium they stand on, and its front
SPOT = (17.65, 4.75, 5.22)                                                 # the lamp under the ceiling
POOL = (17.55, 2.60, 4.05, 3.65)                                           # what it lays on the floor: its middle, half as wide, half as deep
WOOD = 5.05                                                                # so high up the foam goes
PIPE = 3.2                                                                 # so far back the thick pipe runs under the ceiling
R = S.rng


# ================================================================== small helpers
def clip(q, axis, lim, side):
    """What of a convex outline lies on one side of a line. side: 1 keeps what is above lim, -1 what is below."""
    out = []
    for a, b in zip(q, q[1:] + q[:1]):
        u, v = side * (a[axis] - lim), side * (b[axis] - lim)
        if u >= 0:
            out.append(a)
        if u * v < 0:
            t = u / (u - v)
            out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(len(a))))
    return out


def lay(p, loops, z, mat):
    """A flat shape on a floor. loops: one outline of x and y, or [outline, hole]."""
    if not isinstance(loops[0][0], (tuple, list)):
        loops = [loops]
    flat = [q for L in loops for q in L]
    i = p.pts([(x, y, z) for x, y in flat])
    for t in tessellate_polygon([[Vector((x, y, 0)) for x, y in L] for L in loops]):
        a, b, c = (flat[k] for k in t)
        up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
        p.face([i[k] for k in (t if up else t[::-1])], mat)


def shadow(p, x0, x1, y0, y1, z=0.0, r=0.25):
    """Where a thing stands on the floor."""
    lay(p, rounded(x0, x1, y0, y1, r, 4), z + 0.026, "hall_shade")


def tip(p, x, y, z, lean=0.0, side=0.0, turn=0.0):
    """From now on everything is built round the point 0, and stands at x, y, z: leaning towards the viewer, to the side, and turned."""
    p.move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Rotation(math.radians(side), 4, "Y") @ Matrix.Rotation(math.radians(lean), 4, "X")


def back_to(p):
    p.move = Matrix.Identity(4)


def ring(p, x, z, r, w, y0, y1, mat, n=40):
    p.extrude([circle(x, z, r + w / 2, n), circle(x, z, r - w / 2, n)], "xz", y0, y1, mat)


# ================================================================== the room itself
def shell():
    """The cellar is cut open towards us: a dark edge of concrete all round, and earth behind it."""
    t = 0.62
    with S.part("floor", sun=0, floor=1) as p:
        p.ground([(-10, 0), (END, 0)], F, BACK + 0.3, t, top="theatre_board", side="under", lip="wood_lip")
        for y in (-0.42, 0.52, 1.52, 2.6, 3.8, 5.1):                       # boards
            p.wire([(-10, y, 0.004), (END, y, 0.004)], 0.42)
    with S.part("shell", sun=0) as p:
        p.extrude([(-10, TOP), (END, TOP), (END, 0), (END + t, 0), (END + t, TOP + t), (-10, TOP + t)], "xz", F, BACK + 0.3, "under")
        p.box(END, END + t, F, BACK, -t, 0, "under", skip="ltkb")
    with S.part("earth", sun=0) as p:
        p.box(-10, 38, F + 0.05, 4, -9, -t, "lab_deep"); p.box(-10, 38, F + 0.05, 4, TOP + t, 17, "lab_deep"); p.box(END + t, 38, F + 0.05, 4, -t, TOP + t, "lab_deep", skip="tbl")
        y = F + 0.04
        for x, z, n in ((-3.4, -1.7, 4), (4.6, -2.3, 5), (13.2, -1.6, 3), (21.4, -2.2, 5), (28.2, -0.9, 4), (1.8, 8.3, 4), (10.4, 7.5, 3), (18.6, 8.6, 5), (27.4, 6.6, 4)):
            for i in range(n):                                             # stones, always a few together
                a, b, r = x + i * 0.62 + R.uniform(-0.1, 0.1), z + R.uniform(-0.28, 0.28), R.choice((0.12, 0.18, 0.30, 0.36))
                k = R.uniform(0.55, 0.75)
                q = smooth([(a + r * math.cos(math.tau * j / 7) * R.uniform(0.82, 1.12), b + r * k * math.sin(math.tau * j / 7) * R.uniform(0.85, 1.1)) for j in range(7)], 4, closed=True)
                p.wire([(u, y, v) for u, v in q + q[:1]], 0.5)
        for z, r in ((7.05, 0.17),):                                       # and a drain on its way to the street
            for a, b in ((-10, 5.6), (5.6, 16.1), (16.1, 38)):
                p.wire([(a, y, z + r), (b, y, z + r)], 0.6); p.wire([(a, y, z - r), (b, y, z - r)], 0.6); p.wire([(b - 0.3, y, z - r - 0.06), (b - 0.3, y, z + r + 0.06), (b, y, z + r + 0.06), (b, y, z - r - 0.06), (b - 0.3, y, z - r - 0.06)], 0.6)
    with S.part("joists", sun=0, line=0.8) as p:
        for i in range(17):
            x = -8.6 + 2.1 * i
            if x < END - 0.4:
                p.box(x - 0.15, x + 0.15, F + 0.5, BACK, TOP - 0.28, TOP, "crt_dark", skip="t")


def pyramids(p, at, a0, a1, z0, z1, k, deep, mat):
    """Foam against the echo, even rows of small pyramids. at(a, z, d): the point d before the wall."""
    n, m = round((a1 - a0) / k), round((z1 - z0) / k)
    u, v = (a1 - a0) / n, (z1 - z0) / m
    for j in range(m):
        for i in range(n):
            a, z = a0 + i * u, z0 + j * v
            q = p.pts([at(a, z, 0), at(a + u, z, 0), at(a + u, z + v, 0), at(a, z + v, 0), at(a + u / 2, z + v / 2, deep)])
            for s in ((0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)):
                p.face([q[c] for c in s], mat)


def walls():
    with S.part("wall", sun=0) as p:
        p.box(-10, END, BACK, BACK + 0.3, 0, WOOD, "small2_foam", skip="ktblr")
        p.box(-10, END, BACK - 0.10, BACK, 0, 0.90, "theatre_seat", skip="kblr"); p.box(-10, END, BACK - 0.16, BACK, 0.90, 1.0, "crt_dark", skip="klr")
        p.box(END - 0.10, END, F + 0.12, BACK - 0.10, 0, 0.90, "theatre_seat", skip="kbr"); p.box(END - 0.16, END, F + 0.08, BACK - 0.16, 0.90, 1.0, "crt_dark", skip="kr")
        p.box(-10, END, BACK - 0.30, BACK, WOOD, TOP, "neon_box", skip="ktlr"); p.box(END - 0.30, END, F + 0.08, BACK - 0.30, WOOD, TOP, "neon_box", skip="ktr")
        p.box(END - 0.30, END, F + 0.08, F + 0.20, 1.0, WOOD, "crt_dark", skip="ktbr")
    with S.part("foam", sun=0, line=0) as p:
        pyramids(p, lambda a, z, d: (a, BACK - 0.02 - d, z), -9.62, END, 1.0, WOOD, 0.675, 0.24, "small2_foam")
        pyramids(p, lambda a, z, d: (END - 0.02 - d, -a, z), -BACK, 1.3, 1.0, WOOD, 0.675, 0.24, "small2_foam")
    with S.part("shade on the walls", sun=0, line=0) as p:
        e = END - 0.29
        p.poly([(e, BACK - 0.29, 1.0), (e, F + 0.09, 1.0), (e, F + 0.09, WOOD), (e, BACK - 0.29, WOOD)], "hall_shade")
        p.mark([(-10, 0), (7.7, 0), (4.9, WOOD), (-10, WOOD)], BACK - 0.42, "small2_dark", 0.0)


def pipes():
    with S.part("pipes", sun=0, line=0.9) as p:
        for y, z, r in ((PIPE, 5.50, 0.15), (PIPE + 1.3, 5.62, 0.09)):
            p.tube([(-10, y, z), (END - 0.3, y, z)], r, "navy", 14)
            for x in (-2.0, 5.2, 12.4, 20.6) if r > 0.1 else (1.6, 8.8, 16.0, 23.2):
                p.cyl((x - 0.07, y, z), (x + 0.07, y, z), r + 0.05, "crt_dark", 14); p.box(x - 0.03, x + 0.03, y - 0.02, y + 0.02, z + r, TOP, "crt_dark")


# ================================================================== the light
def light():
    x, y, a, b = POOL
    q = [(min(x + a * math.cos(math.tau * i / 60), END - 0.12), y + b * math.sin(math.tau * i / 60)) for i in range(60)]
    behind = clip(q, 1, EDGE, 1)
    with S.part("light on the floor", sun=0, floor=1) as p:
        lay(p, clip(q, 1, EDGE, -1), 0.022, "small2_pool"); lay(p, clip(behind, 0, POD[0], -1), 0.022, "small2_pool"); lay(p, clip(behind, 0, POD[1], 1), 0.022, "small2_pool")
        lay(p, clip(clip(behind, 0, POD[0], 1), 0, POD[1], -1), STAGE + 0.016, "small2_pool")
        p.mark(rect(POD[0], POD[1], 0.0, STAGE), EDGE, "small2_pool", 0.02)
        lay(p, [rect(-10, END - 0.02, F + 0.13, BACK - 0.12), q[::-1]], 0.018, "small2_dark")       # round it the floor lies in the dark
    with S.part("light in the air", sun=0) as p:
        w = a * math.sqrt(1 - ((SPOT[1] - y) / b) ** 2)
        p.mark([(x - w, 0.0), (x + w, 0.0), (SPOT[0] + 0.46, SPOT[2] - 0.20), (SPOT[0] - 0.46, SPOT[2] - 0.20)], SPOT[1], "small2_pool")
    with S.part("spot", sun=0) as p:
        u, v, w = SPOT
        p.box(u - 0.05, u + 0.05, v - 0.04, v + 0.04, w + 0.25, TOP, "crt_dark")
        p.lathe(u, v, [(0.60, w - 0.24), (0.60, w - 0.10), (0.46, w), (0.42, w + 0.40), (0.24, w + 0.52)], "crt_dark", 24)
        p.lathe(u, v, [(0.50, w - 0.30), (0.50, w - 0.23)], "lamp", 24)


# ================================================================== the drums
def cymbal(p, x, y, z, r, lean=30, side=0, foot=0.0, mat="theatre_gold"):
    p.cyl((x, y, foot), (x, y, z - 0.05 - 0.15 * math.tan(math.radians(lean))), 0.030, "hall_cream", 6)     # it ends a little below, else its end shows through the metal
    tip(p, x, y, z, lean, side)
    p.lathe(0, 0, [(r, 0.0), (r * 0.30, 0.055 * r + 0.02), (r * 0.17, 0.055 * r + 0.07), (0.02, 0.055 * r + 0.09)], mat, 30)
    for k in (0.55, 0.80):
        h = 0.012 + (1 - k) / 0.7 * (0.055 * r + 0.02)
        p.wire([(r * k * math.cos(math.tau * i / 30), r * k * math.sin(math.tau * i / 30), h) for i in range(31)], 0.4)
    p.lathe(0, 0, [(0.05, 0.055 * r + 0.08), (0.05, 0.055 * r + 0.17)], "frame", 8)
    back_to(p)


def drum(p, x, y, z, r, h, lean=0, side=0, mat="hall_teal", legs=None):
    """A drum with its hoops. z: its foot. legs: down to this height."""
    tip(p, x, y, z, lean, side)
    p.lathe(0, 0, [(r, 0.0), (r, h)], mat, 28)
    for k in (-0.012, h - 0.058):
        p.lathe(0, 0, [(r + 0.035, k), (r + 0.035, k + 0.07)], "hall_cream", 28)
    for i in range(5):                                                     # the screws that hold them
        a = math.radians(-90 + (i - 2) * 34)
        u, v = (r + 0.02) * math.cos(a), (r + 0.02) * math.sin(a)
        p.box(u - 0.025, u + 0.025, v - 0.03, v + 0.02, 0.07, h - 0.07, "hall_cream", skip="ktb")
    back_to(p)
    if legs is not None:
        for s in (-1, 1):
            p.cyl((x + s * (r + 0.03), y - 0.12, legs), (x + s * (r + 0.03), y - 0.12, z + h * 0.6), 0.028, "hall_cream", 6)


def stand(p, x, y, foot, top, r=0.32):
    """Three feet and a tube."""
    p.cyl((x, y, foot + 0.2), (x, y, top), 0.028, "hall_cream", 6)
    for a in (200, 340, 90):
        p.cyl((x, y, foot + 0.32), (x + r * math.cos(math.radians(a)), y + r * math.sin(math.radians(a)), foot), 0.022, "hall_cream", 5)


def drums():
    x, y, z = KIT, 4.05, STAGE
    with S.part("podium", sun=0) as p:
        p.box(*POD, EDGE, BACK - 0.12, 0, STAGE, "theatre_seat", top="theatre_velvet")
        p.box(POD[0] - 0.06, POD[1] + 0.06, EDGE - 0.05, EDGE + 0.05, STAGE - 0.09, STAGE + 0.004, "theatre_gold", skip="k")
    with S.part("drums", sun=0, line=0.9) as p:
        r, m = 1.12, z + 1.20                                              # the big one lies on its side and looks at us with a dark, calm face
        p.cyl((x, y - 0.62, m), (x, y + 0.6, m), r, "hall_teal", 44, cap="crt_dark")
        ring(p, x, m, r + 0.01, 0.15, y - 0.72, y - 0.56, "hall_cream", 44)
        p.wire([(x + 0.88 * math.cos(math.tau * i / 40), y - 0.63, m + 0.88 * math.sin(math.tau * i / 40)) for i in range(41)], 0.45)
        for s in (-1, 1):                                                  # its spurs
            p.cyl((x + s * 1.02, y - 0.35, m - 0.35), (x + s * 1.42, y - 0.75, z), 0.032, "hall_cream", 6)
        p.cyl((x, y + 0.05, m + r), (x, y + 0.05, m + r + 0.45), 0.05, "hall_cream", 8)
        for s in (-1, 1):
            drum(p, x + s * 0.58, y - 0.05, m + r + 0.14, 0.47, 0.60, -14, s * 6)
        drum(p, x + 1.72, y - 0.25, z + 0.38, 0.56, 0.92, legs=z)
        drum(p, x - 1.75, y - 0.45, z + 1.25, 0.50, 0.30, -6); stand(p, x - 1.75, y - 0.45, z, z + 1.27)
        for k in (-1, 1):                                                  # two sticks, left on the small drum
            p.cyl((x - 2.18 + 0.12 * k, y - 0.75, z + 1.60), (x - 1.34 + 0.22 * k, y - 0.42, z + 1.62), 0.022, "hall_cream", 6)
    with S.part("cymbals", sun=0, line=0.9) as p:
        cymbal(p, x - 2.45, y - 0.30, z + 1.92, 0.50, 14, 0, z); cymbal(p, x - 2.45, y - 0.30, z + 2.02, 0.50, 14, 0, z + 1.9)
        cymbal(p, x - 1.66, y + 0.55, z + 3.38, 0.86, 34, -12, z)
        cymbal(p, x + 1.60, y + 0.92, z + 3.14, 0.96, 32, 13, z)
        cymbal(p, x + 0.10, y + 0.95, z + 3.88, 0.60, 36, 4, z)
    with S.part("drums, shadow", sun=0, line=0) as p:
        shadow(p, x - 1.15, x + 1.15, y - 0.85, y + 0.6, z); shadow(p, x + 1.05, x + 2.45, y - 0.9, y + 0.4, z); shadow(p, x - 2.75, x - 1.1, y - 0.75, y + 0.15, z)


# ================================================================== amplifiers
def grille(p, x0, x1, z0, z1, y, cones=(1, 1), edge="theatre_gold", cloth="hall_dark"):
    """The front of a loudspeaker: cloth in a thin gold edge, and the round shapes behind it."""
    p.mark(rounded(x0, x1, z0, z1, 0.07, 3), y, edge, 0.008); p.mark(rounded(x0 + 0.035, x1 - 0.035, z0 + 0.035, z1 - 0.035, 0.05, 3), y, cloth, 0.016)
    n, m = cones
    w, h = (x1 - x0) / n, (z1 - z0) / m
    r = min(w, h) * 0.41
    for i in range(n):
        for j in range(m):
            c, d = x0 + (i + 0.5) * w, z0 + (j + 0.5) * h
            p.mark(circle(c, d, r, 28), y, "lab_deep", 0.024); p.mark(circle(c, d, r * 0.34, 18), y, cloth, 0.032)


def cabinet(p, x0, x1, y0, y1, z0, z1, cones=(1, 1), mat="crt_dark", **how):
    p.box(x0, x1, y0, y1, z0, z1, mat, skip="b")
    b = 0.10
    grille(p, x0 + b, x1 - b, z0 + b, z1 - b, y0, cones, **how)
    for x in (x0, x1):                                                     # corners of brass
        for z in (z0, z1):
            u, v = (1 if x == x0 else -1) * 0.11, (1 if z == z0 else -1) * 0.11
            p.mark([(x, z), (x + u, z), (x, z + v)], y0, "theatre_gold", 0.01)


def valves(p, a, b, z0, z1, y, n):
    """A slot in the front of an amplifier. The valves behind it are still hot."""
    p.mark(rounded(a, b, z0, z1, 0.05, 3), y, "vend_low", 0.010)
    h = z1 - z0
    for i in range(n):
        c = a + (b - a) * (i + 0.5) / n
        p.mark(rounded(c - h * 0.46, c + h * 0.46, z0, z1, h * 0.30, 4), y, "small2_hot", 0.016)
        p.mark(rounded(c - h * 0.20, c + h * 0.20, z0, z1 - h * 0.16, h * 0.19, 4), y, "neon_c", 0.022)


def panel(p, a, b, z0, z1, y, knobs):
    """Knobs in a row, and one red lamp."""
    m, r = (z0 + z1) / 2, (z1 - z0) * 0.31
    p.mark(rect(a, b, z0, z1), y, "theatre_gold", 0.01)
    for i in range(knobs):
        p.mark(circle(a + 0.17 + (b - a - 0.60) * i / max(1, knobs - 1), m, r, 10), y, "crt_dark", 0.02)
    p.mark(circle(b - 0.16, m, r * 1.15, 12), y, "store_tail", 0.02)


def head(p, x0, x1, y0, y1, z0, z1, knobs=6):
    """The amplifier itself."""
    p.box(x0, x1, y0, y1, z0, z1, "crt_dark", skip="b")
    m = z0 + (z1 - z0) * 0.42
    panel(p, x0 + 0.10, x1 - 0.10, z0 + 0.08, m, y0, knobs); valves(p, x0 + 0.10, x1 - 0.10, m + 0.05, z1 - 0.07, y0, 4)


def stacks():
    """What stands beside the drums."""
    with S.part("stack on the left", sun=0, line=0.9) as p:
        y0, y1 = 2.7, 4.0
        cabinet(p, 11.20, 13.00, y0, y1, 0, 1.80, (2, 2)); cabinet(p, 11.20, 13.00, y0 + 0.04, y1, 1.80, 3.55, (2, 2)); head(p, 11.25, 12.95, y0 + 0.1, y1, 3.55, 4.25)
        cabinet(p, 13.10, 14.80, y0 - 0.05, y1, 0, 2.45, (1, 1)); cabinet(p, 13.15, 14.75, y0 + 0.05, y1, 2.45, 3.40, (2, 1)); head(p, 13.20, 14.70, y0 + 0.1, y1, 3.40, 4.00, 5)
    with S.part("stack on the right", sun=0, line=0.9) as p:
        y0, y1 = 3.3, 4.5
        cabinet(p, 20.55, 22.15, y0, y1, 0, 1.75, (2, 2)); cabinet(p, 20.55, 22.15, y0 + 0.04, y1, 1.75, 3.45, (2, 2)); head(p, 20.61, 22.09, y0 + 0.08, y1, 3.45, 4.10, 5)
        cabinet(p, 20.80, 21.90, y0 + 0.10, y1, 4.10, 4.90, (2, 1))
    with S.part("stacks, shadow", sun=0, line=0) as p:
        shadow(p, 11.0, 15.0, 2.4, 4.0); shadow(p, 20.40, 22.35, 3.0, 4.5)


def crate(p, x0, x1, y0, y1, h, top, side, lip, left=0.0, b=0.07):
    """A box she can stand on, with a pale edge in front. left: its left side begins at this height, for a lower one stands against it there.
    (What lies in front of the line she runs on is drawn as if it were a little further back, so a hidden side would shine through.)"""
    low = p.pts([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
    out = p.pts([(x0, y0, h - b), (x1, y0, h - b), (x1, y1, h - b), (x0, y1, h - b)])
    top_ = p.pts([(x0 + b, y0 + b, h), (x1 - b, y0 + b, h), (x1 - b, y1 - b, h), (x0 + b, y1 - b, h)])
    l = p.pts([(x0, y0, left), (x0, y1, left)]) if left else (low[0], low[3])
    p.face((low[0], low[1], out[1], out[0]), side); p.face((low[1], low[2], out[2], out[1]), side); p.face((low[2], low[3], out[3], out[2]), side); p.face((l[1], l[0], out[0], out[3]), side)
    for i in range(4):
        j = (i + 1) % 4
        p.face((out[i], out[j], top_[j], top_[i]), lip if i == 0 else top)
    p.face(top_, top)


def boxes():
    """Two of them stand forward, one low and one high: good to hop on. They are exactly as big as in the grid."""
    y1 = 1.25
    with S.part("low box", sun=0, floor=1) as p:
        crate(p, 8, 10, F, y1, 1.0, "navy", "crt_dark", "hall_cream")
        grille(p, 8.14, 9.86, 0.13, 0.82, F, (2, 1))
    with S.part("high box", sun=0, floor=1) as p:
        crate(p, 10, 12, F, y1, 2.0, "navy", "crt_dark", "hall_cream", left=1.0)
        p.wire([(10, F - 0.01, 1.36), (12, F - 0.01, 1.36)], 1.0)
        grille(p, 10.14, 11.86, 0.13, 1.26, F, (2, 1))
        panel(p, 10.14, 11.86, 1.42, 1.58, F, 6); valves(p, 10.14, 11.86, 1.63, 1.88, F, 5)


# ================================================================== what else they left
def guitar(p, x, y, body, horn, mat, dark, lean=-9, side=0, high=2.75, strings=4):
    """On its stand, leaning back. body: the outline, x and height."""
    tip(p, x, y, 0.10, lean, side)
    q = smooth(body, 5, closed=True)
    p.extrude(q, "xz", -0.09, 0.09, mat)
    p.mark(smooth(horn, 5, closed=True), -0.09, dark, 0.006)
    top = max(b for _, b in body)
    p.extrude([(-0.065, top - 0.45), (0.065, top - 0.45), (0.05, high - 0.42), (-0.05, high - 0.42)], "xz", -0.14, -0.05, "theatre_board")
    p.extrude([(-0.06, high - 0.42), (0.06, high - 0.42), (0.17, high - 0.02), (0.02, high + 0.05), (-0.13, high - 0.12)], "xz", -0.13, -0.05, dark)
    for i in range(strings):
        u = (i - (strings - 1) / 2) * 0.028
        p.wire([(u, -0.15, 0.42), (u * 0.8, -0.15, high - 0.40)], 0.35)
    p.mark(rect(-0.13, 0.13, 0.36, 0.45), -0.09, "hall_cream", 0.03); p.mark(rect(-0.12, 0.12, 0.62, 0.70), -0.09, "crt_dark", 0.03)
    back_to(p)
    for s in (-1, 1):                                                      # the stand
        p.cyl((x + s * 0.05, y + 0.10, 0.62), (x + s * 0.34, y + 0.02, 0.0), 0.026, "frame", 6); p.cyl((x + s * 0.20, y - 0.16, 0.16), (x + s * 0.20, y + 0.08, 0.22), 0.026, "frame", 6)
    p.cyl((x, y + 0.10, 0.62), (x, y + 0.50, 0.0), 0.026, "frame", 6)


def left_behind():
    with S.part("guitars", sun=0, line=0.9) as p:
        leaf = [(0.0, 0.0), (0.42, 0.06), (0.56, 0.36), (0.36, 0.62), (0.44, 0.92), (0.30, 1.20), (0.10, 0.98), (-0.10, 0.96), (-0.34, 1.06), (-0.40, 0.80), (-0.32, 0.60), (-0.54, 0.34), (-0.40, 0.06)]
        wing = [(0.05, 0.02), (0.50, -0.06), (0.60, 0.20), (0.34, 0.46), (0.36, 0.72), (0.18, 0.92), (-0.12, 0.92), (-0.46, 1.22), (-0.50, 0.84), (-0.36, 0.52), (-0.60, 0.16), (-0.34, 0.0)]
        guitar(p, 21.00, 2.40, leaf, [(0.05, 0.12), (0.38, 0.16), (0.40, 0.40), (0.20, 0.62), (0.12, 0.40)], "hall_gold", "vend_low")
        guitar(p, 12.45, 1.90, wing, [(0.02, 0.10), (0.40, 0.06), (0.40, 0.26), (0.18, 0.50), (0.10, 0.30)], "hall_cream", "hall_red", side=2)
        shadow(p, 11.9, 13.0, 1.60, 2.45); shadow(p, 20.45, 21.55, 2.10, 2.95)
    with S.part("microphone", sun=0, line=0.9) as p:
        x, y = 15.70, 2.30
        p.lathe(x, y, [(0.34, 0.0), (0.34, 0.05), (0.05, 0.10)], "frame", 24); p.cyl((x, y, 0.08), (x, y, 2.35), 0.032, "hall_cream", 8)
        p.cyl((x, y, 1.40), (x, y, 1.62), 0.052, "frame", 8); p.cyl((x, y, 2.32), (x + 0.10, y - 0.05, 2.46), 0.03, "frame", 8)
        p.cyl((x - 0.12, y, 2.36), (x + 0.26, y - 0.10, 2.58), 0.055, "crt_dark", 10, r2=0.075); p.cyl((x + 0.24, y - 0.095, 2.57), (x + 0.42, y - 0.14, 2.675), 0.115, "hall_post", 14, r2=0.095)
        shadow(p, x - 0.42, x + 0.42, y - 0.30, y + 0.42)


def cables():
    ways = (((11.9, 0.95), (12.2, 1.35), (12.6, 1.05), (12.8, 1.45), (12.5, 1.95)), ((14.0, 2.6), (14.3, 1.75), (14.8, 1.95), (15.2, 1.65), (15.65, 2.2)), ((15.8, 2.2), (17.0, 1.70), (18.3, 2.05), (19.5, 1.70), (20.6, 2.10), (21.3, 3.25)))
    with S.part("cables", sun=0) as p:
        for w in ways:
            p.wire([(a, b, 0.03) for a, b in smooth(w, 8)], 1.5)


def sofa(p, x0, x1, y0, mat="theatre_hill"):
    """Old and soft: two seats, round arms."""
    y1 = y0 + 1.55
    p.box(x0 + 0.1, x1 - 0.1, y0 + 0.12, y1, 0.12, 0.52, mat)
    for x in (x0 + 0.25, x1 - 0.25):
        p.box(x - 0.06, x + 0.06, y0 + 0.2, y0 + 0.32, 0, 0.14, "wood_dark")
    n, a, b = 2, x0 + 0.42, x1 - 0.42
    for i in range(n):
        c, d = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        p.extrude(rounded(c + 0.02, d - 0.02, 0.52, 0.86, 0.12, 4), "xz", y0, y0 + 1.0, mat)
        p.extrude(rounded(c + 0.02, d - 0.02, 0.74, 1.62, 0.20, 5), "xz", y0 + 0.92, y1, mat)
        for u, v in ((0.33, 1.18), (0.67, 1.18)):
            p.wire([(c + (d - c) * u + 0.034 * math.cos(math.tau * k / 10), y0 + 0.915, v + 0.034 * math.sin(math.tau * k / 10)) for k in range(11)], 0.7)
    for x in (x0, x1 - 0.44):
        p.extrude([(x, 0.12), (x + 0.44, 0.12), (x + 0.44, 0.95)] + circle(x + 0.22, 0.98, 0.25, 12, 0, 180) + [(x, 0.95)], "xz", y0 - 0.06, y1, mat)


def corner():
    """Where they sit and argue: the sofa, a case for a table, and their posters."""
    with S.part("sofa", sun=0, line=0.9) as p:
        sofa(p, 4.3, 7.7, 3.4)
        p.extrude([(6.35, 0.90), (7.00, 0.86), (7.12, 1.40), (6.46, 1.48)], "xz", 4.15, 4.32, "hall_gold")
        shadow(p, 4.1, 7.95, 3.05, 4.9)
    with S.part("table", sun=0, line=0.9) as p:
        p.box(5.0, 6.5, 1.9, 2.7, 0, 0.55, "vend_low", skip="b"); p.box(4.96, 6.54, 1.86, 2.74, 0.50, 0.58, "theatre_gold", skip="b")
        for x, m in ((5.35, "hall_cream"), (5.62, "hall_red"), (6.2, "hall_cream")):
            p.lathe(x, 2.25, [(0.075, 0.58), (0.095, 0.80)], m, 12)
        shadow(p, 4.8, 6.75, 1.7, 2.8)
    with S.part("posters", sun=0, line=0.75) as p:
        y = BACK - 0.34
        bill(p, 3.95, 2.35, 1.35, 1.95, y, "hall_gold", cat, -3); bill(p, 5.45, 2.70, 1.25, 1.75, y - 0.02, "theatre_haze", whale, 2); bill(p, 6.85, 2.30, 1.30, 1.85, y, "hall_cream", bolt, -1.5)


def bill(p, x, z, w, h, y, paper, picture, tilt):
    """A poster made by hand, a little crooked. picture draws in a square from 0 to 1 across and 0 to h / w up."""
    c, s = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    at = lambda q: [(x + w / 2 + (u - 0.5) * w * c - (v * w - h / 2) * s, z + h / 2 + (u - 0.5) * w * s + (v * w - h / 2) * c) for u, v in q]
    p.mark(at(rect(0, 1, 0, h / w)), y, paper, 0.02)
    picture(lambda q, mat, k=1: p.mark(at(q), y, mat, 0.02 + 0.007 * k), h / w)


def cat(put, h):
    """It listens."""
    put(circle(0.5, 0.60, 0.30, 24), "hall_dark")
    put([(0.24, 0.72), (0.40, 0.86), (0.22, 1.06)], "hall_dark"); put([(0.60, 0.86), (0.76, 0.72), (0.78, 1.06)], "hall_dark")
    for s in (-1, 1):
        put(circle(0.5 + s * 0.13, 0.62, 0.062, 14), "hall_gold", 2)
        put(rounded(0.5 + s * 0.33 - 0.07, 0.5 + s * 0.33 + 0.07, 0.48, 0.74, 0.05, 3), "hall_red", 2)
    put(rect(0.18, 0.82, 0.14, 0.20), "hall_dark"); put(rect(0.30, 0.70, 0.05, 0.10), "hall_dark")


def whale(put, h):
    put([(0.10, 0.52), (0.16, 0.34), (0.38, 0.26), (0.66, 0.32), (0.80, 0.50), (0.90, 0.72), (0.76, 0.66), (0.66, 0.74), (0.68, 0.58), (0.52, 0.62), (0.28, 0.66)], "theatre_sea_c")
    put(circle(0.26, 0.50, 0.025, 8), "hall_cream", 2); put(circle(0.62, 1.10, 0.12, 20), "hall_cream")
    for i in range(3):
        put(rect(0.12 + 0.06 * i, 0.88 - 0.06 * i, 0.16 - 0.05 * i, 0.185 - 0.05 * i), "theatre_sea_c")


def bolt(put, h):
    put([(0.58, 1.26), (0.24, 0.70), (0.46, 0.70), (0.34, 0.30), (0.80, 0.88), (0.56, 0.88), (0.76, 1.26)], "hall_red")
    put(rect(0.14, 0.86, 0.12, 0.18), "hall_dark"); put(rect(0.14, 0.60, 0.03, 0.08), "hall_dark")


def bulbs():
    """A string of small warm bulbs, hung on the pipe, from the door to the lamp over the drums."""
    xs, h, n, y, z = (3.7, 7.55, 11.4, 15.25), 0.42, 4, PIPE - 0.17, 5.36
    at = [(a + (b - a) * t, z - 4 * h * t * (1 - t)) for a, b in zip(xs, xs[1:]) for t in ((i + 0.5) / n for i in range(n))]
    with S.part("string of bulbs", sun=0, line=0.8) as p:
        for a, b in zip(xs, xs[1:]):
            sag(p, (a, y, z), (b, y, z), h, 0.9, 16)
        for u, v in at:
            p.box(u - 0.035, u + 0.035, y - 0.02, y + 0.02, v - 0.09, v, "crt_dark"); p.mark(circle(u, v - 0.18, 0.105, 16), y, "lamp")


def sign():
    x, top = 9.45, 4.62
    neon(S, "neon sign", "バンド", x, BACK - 0.62, top, 0.80, "neon_b", deep=0.26)
    with S.part("neon light", sun=0, line=0) as p:
        p.mark(rounded(x - 1.45, x + 1.45, top - 3.5, WOOD - 0.02, 1.1, 8), BACK - 0.31, "small2_red", 0.02)


shell(); walls(); pipes(); light(); drums(); stacks(); boxes(); left_behind(); cables(); corner(); bulbs(); sign()

if __name__ == "__main__":
    S.save()
