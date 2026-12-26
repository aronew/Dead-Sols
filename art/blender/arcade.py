"""A games arcade after midnight. It is closed, the shutter is down, but somebody forgot to switch a few things off.
A small room behind a door without a sign: 28 wide, the door on the left, nothing to do but look, hop on the machines that stand about and
find something.

Its grid is game/rooms/arcade_01.json (plan_small.py draws it). x and height are the cells of the room, height 0 is its floor.
One picture: a dark hall with a chequered floor and a row of sleeping machines, and at its end a glass box full of round animals, lit from
inside like an aquarium. What she finds stands before it, on the floor it lights. The two long tubes under the ceiling lead there.
"""
import math
import os
import sys

from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import smooth
from place_kit import Place, circle, rect, rounded

S = Place("arcade", seed=61, palette="station")
S.wide(28)
S.dry(-14, 42, 12.0, -9, 40)
F, BACK, TOP, END = -1.5, 6.5, 6.5, 25.0                                   # the front of the floor, the back wall, the ceiling, the closed end
ROW = 4.45                                                                 # so far back the machines stand
BOX = (18.4, 23.0, 3.2, 5.8)                                               # the glass box with the animals: left, right, front, back
PANE = (3.00, 5.28)                                                        # its glass, from and to
MID = (BOX[0] + BOX[1]) / 2
TUBES = ((0.55, "neon_a"), (3.45, "neon_b"))                               # the light under the ceiling: how far back, and which
HEAD = 3.62                                                                # from the thick wall to here the ceiling is closed, then the beams begin
LONG = ((HEAD + 0.3, 7.8), (8.4, 14.0), (14.6, 20.2), (20.8, 24.6))
HOUSE = "seam_brick"                                                       # the house round the hall: dark bricks, but bricks also by day
R = S.rng


# ================================================================== small helpers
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


def shadow(p, x0, x1, y0, y1, z=0.0, r=0.22):
    """Where a thing stands on the floor."""
    lay(p, rounded(x0, x1, y0, y1, r, 4), z + 0.030, "hall_shade")


def crate(p, x0, x1, y0, y1, h, top, side, lip, left=0.0, ends=None, b=0.07):
    """A box she can stand on, with a pale edge in front. left: its left side begins at this height, for a lower one stands against it there.
    (What lies in front of the line she runs on is drawn as if it were a little further back, so a hidden side would shine through.)"""
    ends = ends or side
    low = p.pts([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)])
    out = p.pts([(x0, y0, h - b), (x1, y0, h - b), (x1, y1, h - b), (x0, y1, h - b)])
    lid = p.pts([(x0 + b, y0 + b, h), (x1 - b, y0 + b, h), (x1 - b, y1 - b, h), (x0 + b, y1 - b, h)])
    l = p.pts([(x0, y0, left), (x0, y1, left)]) if left else (low[0], low[3])
    p.face((low[0], low[1], out[1], out[0]), side); p.face((low[1], low[2], out[2], out[1]), ends); p.face((low[2], low[3], out[3], out[2]), side); p.face((l[1], l[0], out[0], out[3]), ends)
    for i in range(4):
        j = (i + 1) % 4
        p.face((out[i], out[j], lid[j], lid[i]), lip if i == 0 else top)
    p.face(lid, top)


def oval(x, z, r, k=1.0, n=26):
    return [(x + r * math.cos(math.tau * i / n), z + r * k * math.sin(math.tau * i / n)) for i in range(n)]


def beyond(c, r, a, b):
    """What of a circle round c lies outside an oval round 0 that is a wide and b high: an ear. Its lower edge runs along the oval."""
    q = [(c[0] + r * math.cos(math.tau * i / 60), c[1] + r * math.sin(math.tau * i / 60)) for i in range(60)]
    out = [(u / a) ** 2 + (v / b) ** 2 > 1 for u, v in q]
    i = next(i for i in range(60) if out[i] and not out[i - 1])
    ear = [q[(i + j) % 60] for j in range(0, sum(out), 3)] + [q[(i + sum(out) - 1) % 60]]
    g0, g1 = (math.atan2(v / b, u / a) for u, v in (ear[-1], ear[0]))
    return ear + [(a * math.cos(g0 + (g1 - g0) * k / 5), b * math.sin(g0 + (g1 - g0) * k / 5)) for k in range(6)]


def star(x, z, r, k=0.45, n=5, turn=90):
    return [(x + (r if i % 2 == 0 else r * k) * math.cos(math.radians(turn + 180 * i / n)), z + (r if i % 2 == 0 else r * k) * math.sin(math.radians(turn + 180 * i / n))) for i in range(2 * n)]


# ================================================================== the hall itself
def shell():
    """The hall is cut open towards us: a dark edge of concrete all round, and the dark house behind it."""
    t = 0.62
    with S.part("floor", sun=0, floor=1) as p:
        p.ground([(-10, 0), (END, 0)], F, BACK + 0.3, t, top="hall_dark", side="under", lip="hall_cream")
    with S.part("chequers", sun=0, floor=1, line=0) as p:
        k = 1.25
        for i in range(28):
            for j in range(7):
                if (i + j) % 2:
                    x, y = -10 + i * k, F + 0.12 + j * k
                    lay(p, rect(x, min(x + k, END), y, min(y + k, BACK)), 0.006, "neon_box")
    with S.part("shell", sun=0) as p:
        p.extrude([(-10, TOP), (END, TOP), (END, 0), (END + t, 0), (END + t, TOP + t), (-10, TOP + t)], "xz", F, BACK + 0.3, "under")
        p.box(END, END + t, F, BACK, -t, 0, "under", skip="ltkb")
    with S.part("house", sun=0) as p:
        p.box(-10, 38, F + 0.05, 4, -9, -t, HOUSE); p.box(-10, 38, F + 0.05, 4, TOP + t, 17, HOUSE); p.box(END + t, 38, F + 0.05, 4, -t, TOP + t, HOUSE, skip="tbl")
        y = F + 0.04
        for x, z, n in ((-4.2, 8.1, 5), (6.4, 8.6, 4), (17.6, 7.9, 6), (28.4, 7.6, 5), (-2.6, -2.2, 4), (9.2, -1.7, 6), (20.4, -2.4, 5), (29.0, -1.4, 4)):
            for i in range(n):                                             # bricks, always a few together
                a, b = x + (i % 3) * 0.62 + (i // 3 % 2) * 0.31, z - (i // 3) * 0.27
                p.wire([(a, y, b), (a + 0.58, y, b), (a + 0.58, y, b + 0.23), (a, y, b + 0.23), (a, y, b)], 0.5)
    with S.part("where it meets the thick wall", sun=0) as p:              # the house runs into the side of that wall (it reaches to x 2.25, its lower part further back to 3.4), and no edge of either is there: so the line is drawn by itself
        x, u, y = 2.256, 3.406, F - 0.006
        p.wire([(x, y + 0.05, -9), (x, y + 0.05, -t), (x, y, -t), (x, y, -0.13)], 0.68); p.wire([(x, y + 0.05, 17), (x, y + 0.05, TOP + t)], 0.68)
        p.wire([(x, y, TOP + t), (x, y, TOP), (x, y + 0.12, TOP), (x, y + 0.12, 6.034), (x, 1.294, 6.034), (u, 1.294, 6.034), (u, 3.6, 6.034)], 0.68)
    with S.part("wall", sun=0) as p:
        p.box(-10, END, BACK, BACK + 0.3, 0, TOP, "small2_wall", skip="ktblr")
        p.wire([(-10, BACK - 0.01, 0.42), (END, BACK - 0.01, 0.42)], 0.7)
    with S.part("wall, painted", sun=0, line=0) as p:                      # a big quiet picture: a sun going down behind steps
        y, u, v, r = BACK - 0.01, 8.4, 3.2, 2.5
        for a, b in ((0.10, 0.36), (0.46, 0.66), (0.76, 1.0)):
            side = lambda s, k: (u + k * r * math.sqrt(max(0.0, 1 - s * s)), v + r * s)
            p.mark([side(a + (b - a) * i / 8, 1) for i in range(9)] + [side(b - (b - a) * i / 8, -1) for i in range(9)], y, "theatre_seat", 0.0)
        for i, h in enumerate((3.9, 4.4, 4.9, 4.4, 5.4, 5.9)):
            p.mark(rect(12.6 + 0.9 * i, 13.5 + 0.9 * i, 0.43, h), y, "neon_box", 0.0)


def ceiling():
    """Dark beams in a grid. They hang down as far as she can jump. And two long tubes of light under them."""
    with S.part("beams", sun=0, line=0.8) as p:
        p.box(-10, HEAD, F + 0.12, BACK, 6.04, TOP, "crt_dark", skip="tl")      # over the door: one flat end for the ceiling, or its beams stop before the thick wall one after the other
        for i in range(9):
            x = 5.6 + 2.8 * i
            if x < END - 0.3:
                p.box(x - 0.12, x + 0.12, F + 0.25, BACK, 6.08, TOP, "crt_dark", skip="t")
        for y in (F + 0.12, 2.2, 5.0):
            p.box(HEAD, END, y, y + 0.16, 6.04, TOP, "crt_dark", skip="tlr")
    with S.part("tubes", sun=0, line=0.7) as p:
        for y, m in TUBES:
            p.box(HEAD, END, y - 0.05, y + 0.05, 5.99, 6.09, "crt_dark", skip="tlr")      # the rail they hang from, under all the beams
            for a, b in LONG:
                p.cyl((a + 0.12, y, 5.92), (b - 0.12, y, 5.92), 0.055, m, 8)
                for x, s in ((a, 1), (b, -1)):
                    p.box(min(x - 0.02, x + s * 0.12), max(x - 0.02, x + s * 0.12), y - 0.08, y + 0.08, 5.83, 6.06, "crt_dark")


# ================================================================== the glass box
def plush(p, x, y, z, r, kind, mat, look=0.0):
    """A round animal of cloth. kind says which one. look: to which side it turns its face.
    Its ears lie a good way behind its head: an ink line shows through everything that is less than 0.17 before it."""
    n = [0]

    def put(q, m):
        n[0] += 1
        p.mark(q, y, m, 0.010 * n[0])
    ear = lambda q: p.mark(q, y + 0.20, mat, 0.0)
    dark, k = "clock_ink", 0.93
    if kind == "bear":
        for s in (-1, 1):
            ear(oval(x + s * r * 0.70, z + r * 0.70, r * 0.34, 1, 16))
    elif kind == "rabbit":
        for s in (-1, 1):
            ear([(x + s * r * a, z + r * b) for a, b in ((0.10, 0.6), (0.14, 1.45), (0.26, 1.80), (0.42, 1.84), (0.54, 1.66), (0.56, 1.3), (0.52, 0.6))][::s])
            p.mark([(x + s * r * a, z + r * b) for a, b in ((0.24, 0.6), (0.26, 1.42), (0.34, 1.62), (0.43, 1.42), (0.42, 0.6))][::s], y + 0.19, "neon_b", 0.0)
    elif kind == "fox":
        for s in (-1, 1):
            ear([(x + s * r * a, z + r * b) for a, b in ((0.16, 0.70), (0.84, 1.30), (0.96, 0.25))][::s])
    elif kind == "frog":
        for s in (-1, 1):
            ear(oval(x + s * r * 0.48, z + r * 0.80, r * 0.34, 1, 16))
    elif kind == "chick":
        for a, b, g in ((-0.10, 1.10, 115), (0.12, 1.12, 70)):             # two feathers
            c, s = math.cos(math.radians(g)), math.sin(math.radians(g))
            ear([(x + r * (a + 0.30 * math.cos(q) * c - 0.11 * math.sin(q) * s), z + r * (b + 0.30 * math.cos(q) * s + 0.11 * math.sin(q) * c)) for q in (math.tau * i / 12 for i in range(12))])
    put(oval(x, z, r, k), mat)
    u = x + look * r * 0.22
    if kind == "penguin":
        put([(u + r * a, z + r * b) for a, b in smooth([(0, 0.34), (0.40, 0.56), (0.70, 0.22), (0.62, -0.34), (0.30, -0.80), (-0.30, -0.80), (-0.62, -0.34), (-0.70, 0.22), (-0.40, 0.56)], 3, closed=True)], "vend_glow")
    if kind in ("bear", "fox"):
        put(oval(u, z - r * 0.26, r * 0.40, 0.72, 18), "vend_glow")
    if kind == "frog":
        for s in (-1, 1):
            v = x + s * r * 0.48
            put(oval(v, z + r * 0.82, r * 0.22, 1, 14), "vend_glow"); put(oval(v + look * r * 0.08, z + r * 0.82, r * 0.13, 1, 12), dark)
        p.wire([(u + r * a, y - 0.010 * n[0] - 0.01, z + r * b) for a, b in ((-0.50, 0.02), (-0.26, -0.16), (0, -0.21), (0.26, -0.16), (0.50, 0.02))], 1.1)
    else:
        for s in (-1, 1):
            put(oval(u + s * r * 0.36, z + r * 0.12, r * 0.105, 1.25, 12), dark)
        if kind in ("chick", "penguin"):
            put([(u + r * a, z + r * b) for a, b in ((-0.20, -0.06), (0, -0.30), (0.20, -0.06), (0, 0.06))], "cistern_orange")
        else:
            put(oval(u, z - r * 0.13, r * 0.11, 0.8, 10), dark)
        if kind == "rabbit":
            for s in (-1, 1):
                put(oval(u + s * r * 0.60, z - r * 0.16, r * 0.15, 0.7, 12), "neon_b")
    # its lower side lies in the shade
    a = [(x + r * 1.0 * math.cos(math.radians(g)), z + r * k * math.sin(math.radians(g))) for g in range(188, 353, 11)]
    b = [(x + r * 1.05 * math.cos(math.radians(g)) - r * 0.05, z + r * 0.30 + r * k * 1.02 * math.sin(math.radians(g))) for g in range(337, 202, -11)]
    p.mark(a + b, y, "hall_shade", 0.010 * n[0] + 0.012)


def glass_box():
    x0, x1, y0, y1 = BOX
    a, b = PANE
    red = "palmhouse_red"
    with S.part("animals, light", sun=0, line=0) as p:                     # the back of the box and its right side, lit from above in bands
        y = y1 - 0.06
        p.mark(rect(x0 + 0.1, x1 - 0.1, a, b), y, "aquarium_mid", 0.0); p.mark(rect(x0 + 0.1, x1 - 0.1, 3.75, b), y, "aquarium_bed", 0.01)
        for c in (x0 + 0.95, MID, x1 - 0.95):
            p.mark([(c - 0.36, b), (c + 0.36, b), (c + 0.83, 3.75), (c - 0.83, 3.75)], y, "aquarium_top", 0.02)
        p.mark(rect(x0 + 0.1, x1 - 0.1, b - 0.34, b), y, "store_deep", 0.03)
        x = x1 - 0.08
        for u, v, m in ((a, 3.75, "aquarium_far"), (3.75, b - 0.34, "aquarium_mid"), (b - 0.34, b, "aquarium_top")):
            p.poly([(x, y1, u), (x, y0 + 0.1, u), (x, y0 + 0.1, v), (x, y1, v)], m)
        p.poly([(x0, y0, a + 0.01), (x1, y0, a + 0.01), (x1, y1, a + 0.01), (x0, y1, a + 0.01)], "aquarium_deep")
    with S.part("animals", sun=0, line=0.75) as p:
        wool = {"bear": "warm", "rabbit": "aquarium_spot", "fox": "lantern", "frog": "aquarium_belly", "chick": "lamp", "penguin": "aquarium_fish"}
        heap = ((19.18, 5.42, 1.52, 0.40, "chick", 0.4), (19.86, 5.40, 1.28, 0.40, "fox", 0.3), (22.38, 5.42, 1.62, 0.42, "bear", -0.4),
                (18.98, 5.02, 1.10, 0.46, "bear", 0.3), (20.12, 5.06, 0.94, 0.42, "penguin", 0), (21.22, 5.06, 0.78, 0.42, "fox", 0.4), (22.30, 5.00, 1.12, 0.46, "frog", -0.4),
                (19.48, 4.62, 0.76, 0.44, "rabbit", 0.4), (20.62, 4.64, 0.60, 0.43, "chick", 0), (21.72, 4.62, 0.76, 0.44, "rabbit", -0.3), (22.52, 4.58, 0.60, 0.42, "penguin", -0.3),
                (18.88, 4.14, 0.58, 0.46, "frog", 0.4), (19.98, 4.12, 0.44, 0.44, "fox", 0.2), (21.12, 4.10, 0.42, 0.44, "bear", -0.2), (22.10, 4.06, 0.50, 0.44, "chick", -0.4),
                (19.32, 3.72, 0.34, 0.44, "chick", 0.3), (20.42, 3.68, 0.30, 0.45, "rabbit", 0.1), (21.52, 3.66, 0.32, 0.45, "frog", -0.2), (22.48, 3.60, 0.34, 0.43, "fox", -0.4), (18.86, 3.46, 0.28, 0.40, "penguin", 0.4))
        for q in heap:
            plush(p, q[0], q[1], a + q[2], q[3], q[4], wool[q[4]], q[5])
    with S.part("claw", sun=0, line=0.85, ride=(-0.9, 0.0, 9.0)) as p:     # it glides slowly from one side to the other
        x, y, z = 21.15, 4.36, 4.76
        p.box(x - 0.30, x + 0.30, y - 0.16, y + 0.16, 5.08, 5.20, "hall_post"); p.cyl((x, y, z), (x, y, 5.08), 0.03, "hall_dark", 6)
        p.lathe(x, y, [(0.08, z + 0.08), (0.17, z), (0.17, z - 0.14), (0.10, z - 0.20)], "hall_post", 16)
        for s in (-1, 1):
            p.tube([(x + s * u, y, z + v) for u, v in ((0.12, -0.12), (0.34, -0.22), (0.42, -0.42), (0.33, -0.60), (0.13, -0.70))], 0.050, "hall_cream", 8, r2=0.028)
        p.tube([(x, y - u, z + v) for u, v in ((0.10, -0.12), (0.24, -0.26), (0.26, -0.46), (0.16, -0.66))], 0.050, "hall_cream", 8, r2=0.028)
    with S.part("glass box", sun=0, line=1.0) as p:
        p.box(x0 + 0.10, x1 - 0.10, y0 + 0.14, y1, 0, 0.18, "crt_dark", skip="bt")
        p.box(x0, x1, y0, y1, 0.18, a - 0.14, "theatre_sea_c", skip="t")
        p.box(x0 - 0.08, x1 + 0.08, y0 - 0.12, y1, a - 0.14, a, red)
        for x in (x0, x1 - 0.13):
            p.box(x, x + 0.13, y0, y0 + 0.13, a, b, red, skip="tb"); p.box(x, x + 0.13, y1 - 0.13, y1, a, b, "vend_low", skip="tb")
        p.box(x0 - 0.08, x1 + 0.08, y0 - 0.12, y1, b, 5.92, red)
        p.box(x0 + 0.2, x1 - 0.2, 4.31, 4.41, 5.18, 5.27, "hall_dark", skip="t")
        # the front below is calm and dark. Low in the middle is the slot where the prize comes out: what she finds stands right before it
        p.mark(rounded(MID - 1.30, MID + 1.30, 0.40, 1.10, 0.12, 4), y0, "hall_gold", 0.010); p.mark(rounded(MID - 1.24, MID + 1.24, 0.46, 1.04, 0.08, 4), y0, "lab_deep", 0.018)
        p.wire([(MID - 1.24, y0 - 0.02, 0.90), (MID + 1.24, y0 - 0.02, 0.90)], 0.8)
        for s, x in ((-1, x0 + 0.38), (1, x1 - 0.38)):                     # where one plays: a stick, a button, a slot for coins
            p.box(x - 0.30, x + 0.30, y0 - 0.36, y0, 1.16, 1.32, red); p.cyl((x - 0.10, y0 - 0.18, 1.32), (x - 0.10, y0 - 0.18, 1.52), 0.022, "hall_post", 6)
            p.mark(circle(x - 0.10, 1.62, 0.10, 14), y0 - 0.18, "clock", 0.03); p.lathe(x + 0.14, y0 - 0.18, [(0.075, 1.32), (0.075, 1.36)], "neon_a", 12)
            p.mark(rounded(x - 0.17, x + 0.17, 0.62, 1.02, 0.05, 3), y0, "hall_gold", 0.01); p.mark(rect(x - 0.02, x + 0.02, 0.74, 0.92), y0, "crt_dark", 0.02)
        # the head: small round lamps, and a bear that says what is inside
        y = y0 - 0.12
        p.mark(rounded(x0 + 0.10, x1 - 0.10, b + 0.09, 5.84, 0.10, 4), y, "lantern", 0.01)
        for i in range(16):
            x = x0 + 0.32 + (x1 - x0 - 0.64) * i / 15
            if abs(x - MID) > 0.72:
                p.mark(circle(x, 5.60, 0.075, 12), y, "lamp", 0.02)
        p.cyl((MID, y - 0.24, 5.55), (MID, y, 5.55), 0.52, "hall_gold", 36, cap="clock")
        y -= 0.24
        for s in (-1, 1):
            p.mark([(MID + s * u, 5.53 + v) for u, v in beyond((0.24, 0.26), 0.125, 0.34, 0.316)][::s], y, "warm", 0.01)
        p.mark(oval(MID, 5.53, 0.34, 0.93), y, "warm", 0.02); p.mark(oval(MID, 5.44, 0.14, 0.72, 16), y, "vend_glow", 0.03)
        for s in (-1, 1):
            p.mark(circle(MID + s * 0.13, 5.59, 0.036, 10), y, "clock_ink", 0.04)
        p.mark(circle(MID, 5.49, 0.038, 10), y, "clock_ink", 0.04)
    with S.part("pinstripe", sun=0, line=0) as p:
        for d, m in ((0.0, "theatre_hill"), (0.045, "theatre_sea_c")):
            p.mark(rounded(MID - 1.50 + d, MID + 1.50 - d, 0.32 + d, 2.50 - d, 0.22 - d, 5), y0, m, 0.002 + d * 0.05)
        for i in range(3):                                                 # this way
            c = MID + 0.42 * (i - 1)
            p.mark([(c - 0.12, 1.33), (c, 1.21), (c + 0.12, 1.33), (c + 0.12, 1.39), (c, 1.27), (c - 0.12, 1.39)], y0, "theatre_hill", 0.008)
    with S.part("glass", sun=0, line=0) as p:                              # streaks on the pane
        for c, w in ((x0 + 1.10, 0.32), (x0 + 1.62, 0.12), (x1 - 1.0, 0.22)):
            p.mark([(c - w - 0.62, a), (c + w - 0.62, a), (c + w + 0.62, b), (c - w + 0.62, b)], y0 + 0.02, "aquarium_ray", 0.0)


def light():
    x0, x1, y0, y1 = BOX
    pool = [(x0 + 0.05, y0 + 0.1), (x0 - 1.9, F + 0.13), (x1 + 1.55, F + 0.13), (x1 - 0.05, y0 + 0.1)]
    with S.part("light on the floor", sun=0, floor=1, line=0) as p:
        lay(p, pool, 0.022, "small2_aqua")
    with S.part("light on the wall", sun=0, line=0) as p:                  # the glass box lights the end of the wall, with a slanting edge
        p.mark([(17.0, 0.0), (END, 0.0), (END, TOP), (13.6, TOP)], BACK - 0.02, "small2_aqua", 0.0)
    with S.part("light of the tubes", sun=0, line=0) as p:
        for (y, _), m in zip(TUBES, ("small2_aqua", "small2_red")):
            for a, b in LONG:
                p.mark(rounded(a + 0.12, b - 0.12, 5.92 - 0.17, 5.92 + 0.17, 0.16, 5), y + 0.10, m, 0.0)
    with S.part("dark", sun=0, floor=1, line=0) as p:                      # where that light does not come, the floor lies in the dark
        lay(p, [rect(-10, END - 0.02, F + 0.13, BACK - 0.08), pool[::-1]], 0.018, "small2_dark")


# ================================================================== the machines
def sunset(put, w, h):
    """A road into the evening. All pictures are drawn in a square from 0 to w across and 0 to h up."""
    put(rect(0, w, 0, h), "lantern"); put(rect(0, w, h * 0.62, h), "aquarium_gold"); put(rect(0, w, h * 0.84, h), "lamp")
    put(circle(w * 0.5, h * 0.42, w * 0.24, 24, 0, 180), "theatre_moon"); put(rect(w * 0.27, w * 0.73, h * 0.50, h * 0.535), "lantern")
    put([(0, 0), (w, 0), (w, h * 0.36), (w * 0.78, h * 0.42), (0, h * 0.42)], "vend_low")
    put([(w * 0.12, 0), (w * 0.88, 0), (w * 0.53, h * 0.42), (w * 0.47, h * 0.42)], "aquarium_weed")
    for a, b in ((0.02, 0.12), (0.20, 0.27), (0.32, 0.36)):
        put([(w * (0.5 - 0.035 * (1 - 2 * a)), h * a), (w * (0.5 + 0.035 * (1 - 2 * a)), h * a), (w * (0.5 + 0.035 * (1 - 2 * b)), h * b), (w * (0.5 - 0.035 * (1 - 2 * b)), h * b)], "lamp")


def ball(put, w, h):
    """A paddle on either side, and a ball."""
    put(rect(0, w, 0, h), "aquarium_weed")
    for i in range(6):
        put(rect(w * 0.49, w * 0.51, h * (0.06 + i * 0.16), h * (0.14 + i * 0.16)), "aquarium_far")
    put(rect(w * 0.08, w * 0.125, h * 0.30, h * 0.60), "neon_a"); put(rect(w * 0.875, w * 0.92, h * 0.48, h * 0.78), "neon_a"); put(rect(w * 0.64, w * 0.71, h * 0.55, h * 0.63), "neon_a")


def rocket(put, w, h):
    """A small rocket on its way."""
    put(rect(0, w, 0, h), "aquarium_deep"); put([(w * u, h * v) for u, v in ((0, 0), (1, 0), (1, 0.10), (0.8, 0.17), (0.5, 0.20), (0.2, 0.17), (0, 0.10))], "aquarium_mid")
    put([(w * 0.42, h * 0.40), (w * 0.50, h * 0.22), (w * 0.58, h * 0.40)], "cistern_orange")
    put([(w * 0.33, h * 0.36), (w * 0.42, h * 0.40), (w * 0.42, h * 0.56)], "lantern"); put([(w * 0.67, h * 0.36), (w * 0.58, h * 0.56), (w * 0.58, h * 0.40)], "lantern")
    put([(w * u, h * v) for u, v in ((0.41, 0.38), (0.59, 0.38), (0.60, 0.62), (0.56, 0.76), (0.50, 0.86), (0.44, 0.76), (0.40, 0.62))], "clock"); put(circle(w * 0.5, h * 0.62, w * 0.055, 12), "aquarium_far")
    for u, v in ((0.16, 0.74), (0.82, 0.84), (0.80, 0.42), (0.20, 0.36)):
        put(rect(w * u - 0.02, w * u + 0.02, h * v - 0.02, h * v + 0.02), "lamp")


def machine(name, x, w, h, side, second, mark, picture=None, head="lamp", stripe=None, y=ROW):
    """One upright machine: coloured sides, a head with a picture, a screen, a sloping desk with a stick. picture: its screen is still on."""
    x0, x1, on = x - w / 2, x + w / 2, picture is not None
    k = h - 3.0
    wing = [(y + a, z) for a, z in ((0.10, 0.0), (0.10, 0.92), (-0.22, 1.06), (-0.22, 1.22), (0.20, 1.46), (0.32, 2.38 + k), (0.0, 2.46 + k), (0.0, 2.94 + k), (0.10, 3.0 + k), (1.35, 3.0 + k), (1.35, 0.0))]
    with S.part(name, sun=0, line=0.9) as p:
        for a, b in ((x0, x0 + 0.07), (x1 - 0.07, x1)):
            p.extrude(wing, "yz", a, b, side)
        for u, s in ((x0 - 0.006, -1), (x1 + 0.006, 1)):                   # a wide stripe down their sides
            q = [(u, y + 0.10, 0.62), (u, y + 1.35, 1.72), (u, y + 1.35, 2.42), (u, y + 0.10, 1.0)]
            p.poly(q if s > 0 else q[::-1], stripe or second)
        a, b = x0 + 0.07, x1 - 0.07
        p.box(a, b, y + 0.18, y + 1.3, 0, 1.0, "small2_wall", skip="klrtb")
        p.box(a, b, y - 0.16, y, 1.06, 1.20, "small2_wall", skip="klrt"); p.poly([(a, y - 0.16, 1.20), (b, y - 0.16, 1.20), (b, y + 0.26, 1.42), (a, y + 0.26, 1.42)], second)
        p.poly([(a, y - 0.16, 1.06), (a, y + 0.18, 1.0), (b, y + 0.18, 1.0), (b, y - 0.16, 1.06)], "crt_dark")
        p.mark(rect(a, b, 1.40, 2.46 + k), y + 0.34, "small2_wall", 0.0)
        p.poly([(a, y + 0.06, 2.46 + k), (a, y + 0.34, 2.46 + k), (b, y + 0.34, 2.46 + k), (b, y + 0.06, 2.46 + k)], "neon_c" if on else "neon_box")
        p.mark(rect(a, b, 2.46 + k, 2.94 + k), y + 0.06, head if on else second, 0.0)
        p.poly([(a, y + 0.06, 2.94 + k), (b, y + 0.06, 2.94 + k), (b, y + 1.3, 3.0 + k), (a, y + 1.3, 3.0 + k)], "crt_dark")
        mark(lambda q, m, n=1: p.mark([(x + u, 2.70 + k + v) for u, v in q], y + 0.06, m, 0.012 * n), on)
        # the stick, three buttons, and the little door for the coins
        c = x0 + w * 0.32
        p.cyl((c, y + 0.05, 1.31), (c, y + 0.03, 1.45), 0.018, "hall_post", 6); p.mark(circle(c, 1.53, 0.075, 12), y + 0.03, "hall_cream" if on and side != "hall_cream" else "store_seat" if on else "hall_post", 0.03)
        for i in range(3):
            u, v = x0 + w * (0.54 + 0.14 * i), y + 0.04 + 0.05 * (i % 2)
            t = 1.20 + (v - y + 0.16) * 0.22 / 0.42
            p.lathe(u, v, [(0.045, t), (0.045, t + 0.035)], ("lantern", "lamp", "lantern")[i] if on else "crt_dark", 8)
        p.mark(rounded(x - 0.24, x + 0.24, 0.22, 0.78, 0.04, 2), y + 0.18, "neon_box", 0.01)
        for s in (-1, 1):
            p.mark(rect(x + s * 0.11 - 0.05, x + s * 0.11 + 0.05, 0.50, 0.66), y + 0.18, "store_tail" if on else "vend_low", 0.02)
        s0, s1, z0, z1 = x0 + 0.17, x1 - 0.17, 1.54, 2.36 + k
        if not on:
            p.mark(rounded(s0, s1, z0, z1, 0.07, 3), y + 0.34, "lab_deep", 0.012); m = (s0 + s1) / 2 + 0.12
            p.mark([(m - 0.02, z0 + 0.04), (m + 0.16, z0 + 0.04), (m + 0.34, z1 - 0.04), (m + 0.16, z1 - 0.04)], y + 0.34, "aquarium_ray", 0.02)
    if on:
        with S.part(name + ", its screen", sun=0, line=0) as p:
            n = [0]

            def put(q, m):
                n[0] += 1
                p.mark([(s0 + u, z0 + v) for u, v in q], y + 0.34, m, 0.012 + 0.004 * n[0])
            picture(put, s1 - s0, z1 - z0)
        with S.part(name + ", its edge", sun=0, line=0.9) as p:
            p.wire([(u, y + 0.31, v) for u, v in rect(s0, s1, z0, z1) + [(s0, z0)]], 1.2)


def heads():
    """The pictures over the screens. They stand round 0, half a unit wide to either side."""
    def stars(put, on):
        for u, r in ((-0.36, 0.09), (0, 0.15), (0.36, 0.09)):
            put(star(u, 0, r), "lantern" if on else "hall_post")

    def waves(put, on):
        for i in range(3):
            put(circle(-0.34 + 0.34 * i, -0.10, 0.17, 12, 0, 180), "aquarium_mid" if on else "crt_dark")

    def moon(put, on):
        put([(-0.03 + 0.17 * math.cos(math.radians(g)), 0.17 * math.sin(math.radians(g))) for g in range(50, 311, 20)] + [(0.045 + 0.145 * math.cos(math.radians(g)), 0.145 * math.sin(math.radians(g))) for g in range(290, 69, -20)], "hall_post")
        put(rect(-0.42, -0.26, -0.02, 0.02), "hall_post"); put(rect(0.26, 0.42, -0.02, 0.02), "hall_post")

    def hills(put, on):
        put([(-0.44, -0.14), (-0.20, 0.14), (-0.053, -0.032), (0.16, 0.18), (0.44, -0.14)], "lantern" if on else "crt_dark")

    def arrow(put, on):
        for i in range(3):
            put([(-0.36 + 0.26 * i, -0.13), (-0.22 + 0.26 * i, 0.0), (-0.36 + 0.26 * i, 0.13), (-0.26 + 0.26 * i, 0.13), (-0.12 + 0.26 * i, 0.0), (-0.26 + 0.26 * i, -0.13)], "crt_dark")

    def dots(put, on):
        for i in range(4):
            put(circle(-0.36 + 0.24 * i, 0.0, 0.075, 12), "aquarium_far" if on else "hall_cream")
    return stars, waves, moon, hills, arrow, dots


def row():
    stars, waves, moon, hills, arrow, dots = heads()
    teal, rust, brass, sea = "small2_teal", "small2_rust", "small2_brass", "theatre_sea_c"
    machine("machine 1", 4.60, 1.30, 3.00, teal, brass, arrow)
    machine("machine 2", 6.25, 1.62, 3.25, "store_seat", "hall_cream", hills, sunset, stripe=rust)
    machine("machine 3", 7.95, 1.30, 3.00, sea, teal, moon)
    machine("machine 4", 9.55, 1.30, 3.00, brass, rust, stars)
    machine("machine 5", 11.25, 1.62, 3.25, "hall_teal", "hall_cream", dots, ball, "store_deep", teal)
    machine("machine 6", 12.95, 1.30, 3.00, rust, brass, waves)
    machine("machine 7", 14.55, 1.30, 3.00, teal, sea, arrow)
    machine("machine 8", 16.25, 1.62, 3.25, "hall_cream", "store_seat", stars, rocket, "clock", "store_seat")
    with S.part("machines, shadow", sun=0, line=0) as p:
        shadow(p, 3.8, 17.2, ROW - 0.35, ROW + 1.4)
    with S.part("light of the screens", sun=0, floor=1, line=0) as p:
        for x, m in ((6.25, "small2_pool"), (6.25, "small2_red"), (11.25, "small2_aqua"), (16.25, "small2_aqua")):
            lay(p, [(x - 0.65, ROW + 0.05), (x - 1.25, 1.7), (x + 1.25, 1.7), (x + 0.65, ROW + 0.05)], 0.024 if m != "small2_red" else 0.027, m)


def stool(p, x, y, mat="small2_rust"):
    p.lathe(x, y, [(0.30, 0.0), (0.30, 0.05), (0.05, 0.10)], "hall_dark", 20); p.cyl((x, y, 0.08), (x, y, 0.92), 0.045, "hall_post", 8)
    p.lathe(x, y, [(0.27, 0.90), (0.33, 0.94), (0.33, 1.04), (0.28, 1.09)], mat, 22)


def standing_about():
    """What is good to hop on: one machine lies on its side, two small ones stand forward. They are exactly as big as in the grid."""
    y1 = 1.15
    with S.part("lying machine", sun=0, floor=1) as p:
        crate(p, 8, 11, F, y1, 1.0, "navy", "crt_dark", "hall_cream")
        p.mark(rect(8.05, 8.52, 0.06, 0.88), F, "small2_brass", 0.01); p.mark(star(8.285, 0.47, 0.17, turn=0), F, "crt_dark", 0.02)
        p.mark(rounded(8.68, 9.62, 0.12, 0.84, 0.07, 3), F, "lab_deep", 0.012)
        for q in ([(8.98, 0.84), (9.10, 0.58), (9.02, 0.42), (9.20, 0.12)], [(9.10, 0.58), (9.34, 0.50), (9.62, 0.60)], [(9.02, 0.42), (8.82, 0.34), (8.68, 0.38)]):       # it has a crack
            p.wire([(u, F - 0.02, v) for u, v in q], 0.7)
        p.mark(rect(9.76, 10.12, 0.06, 0.88), F, "small2_teal", 0.012)
        p.mark(circle(9.94, 0.30, 0.075, 12), F, "store_seat", 0.03)
        for i in range(3):
            p.mark(circle(9.94, 0.52 + 0.13 * i, 0.04, 8), F, "hall_cream", 0.02)
        p.mark(rounded(10.34, 10.84, 0.26, 0.70, 0.04, 2), F, "hall_dark", 0.012)
        for s in (-1, 1):
            p.mark(rect(10.44, 10.60, 0.48 + s * 0.10 - 0.045, 0.48 + s * 0.10 + 0.045), F, "vend_low", 0.02)
    with S.part("small machines", sun=0, floor=1) as p:
        crate(p, 11, 13, F, y1, 2.0, "navy", "crt_dark", "hall_cream", left=1.0, ends="small2_rust")
        p.wire([(12, F - 0.01, 0), (12, F - 0.01, 1.93)], 1.0)
        p.poly([(13.004, F, 0.35), (13.004, y1, 1.10), (13.004, y1, 1.62), (13.004, F, 0.78)], "small2_brass")
        for x, m, a in ((11, "small2_rust", "hall_cream"), (12, "small2_teal", "hall_cream")):
            p.mark(rect(x + 0.06, x + 0.94, 1.58, 1.86), F, m, 0.01)
            p.mark(star(x + 0.5, 1.71, 0.11), F, a, 0.02) if x == 11 else [p.mark(circle(x + 0.26 + 0.24 * i, 1.72, 0.07, 12), F, a, 0.02) for i in range(3)]
            p.mark(rounded(x + 0.12, x + 0.88, 0.94, 1.48, 0.06, 3), F, "lab_deep", 0.012)
            p.mark(rect(x + 0.06, x + 0.94, 0.66, 0.84), F, m, 0.012); p.mark(circle(x + 0.26, 0.76, 0.065, 12), F, "hall_cream", 0.03)
            for i in range(3):
                p.mark(circle(x + 0.52 + 0.14 * i, 0.75, 0.04, 8), F, "crt_dark", 0.02)
            p.mark(rounded(x + 0.28, x + 0.72, 0.14, 0.50, 0.04, 2), F, "hall_dark", 0.012)
            for s in (-1, 1):
                p.mark(rect(x + 0.5 + s * 0.10 - 0.04, x + 0.5 + s * 0.10 + 0.04, 0.28, 0.42), F, "vend_low", 0.02)
    with S.part("stools", sun=0, line=0.9) as p:
        stool(p, 16.35, 3.15); stool(p, 14.45, 2.55)
        plush(p, 14.45, 2.52, 1.40, 0.33, "bear", "hall_gold", 0.3)        # somebody won this one, and left it here
        shadow(p, 16.0, 16.8, 2.95, 3.45); shadow(p, 14.1, 14.9, 2.35, 2.85)


def change():
    """The machine that turns a note into coins."""
    x0, x1, y0, y1 = 23.62, 24.72, 3.7, 4.7
    with S.part("change machine", sun=0, line=0.9) as p:
        p.box(x0, x1, y0, y1, 0, 2.55, "small2_brass", skip="bk"); p.mark(rounded(x0 + 0.12, x1 - 0.12, 1.62, 2.40, 0.06, 3), y0, "clock", 0.01)
        for i, n in enumerate((2, 4, 3)):
            for j in range(n):
                c = x0 + 0.32 + 0.23 * i
                p.mark(rounded(c - 0.09, c + 0.09, 1.72 + 0.10 * j, 1.80 + 0.10 * j, 0.03, 2), y0, "warm_deep", 0.02)
        p.mark(rounded(x0 + 0.20, x1 - 0.20, 1.34, 1.46, 0.03, 2), y0, "crt_dark", 0.01); p.mark(rounded(x0 + 0.24, x1 - 0.24, 0.62, 0.98, 0.06, 3), y0, "crt_dark", 0.01)
        shadow(p, x0 - 0.12, x1 + 0.1, y0 - 0.22, y1)


def shutter():
    """The way in from the street is shut. A line of light comes in under it."""
    h, x = 5.0, END - 0.04
    n = 16
    slats = []                                                             # each is bent once: where it begins, where its fold is, where it ends
    for i in range(n):
        a, b = 0.20 + (h - 0.20) * i / n, 0.20 + (h - 0.20) * (i + 1) / n
        slats.append((a, a + (b - a) * 0.72, b))
    with S.part("shutter", sun=0, line=0) as p:
        for a, m, b in slats:
            p.poly([(x, BACK, a), (x, F + 0.16, a), (x - 0.06, F + 0.16, m), (x - 0.06, BACK, m)], "crt_dark"); p.poly([(x - 0.06, BACK, m), (x - 0.06, F + 0.16, m), (x, F + 0.16, b), (x, BACK, b)], "hall_dark")
    with S.part("shutter, its rail and its box", sun=0, line=0.7) as p:
        for a, m, b in slats:                                              # the lines alone, so that no end of a slat shows through the rail
            p.wire([(x - 0.004, F + 0.30, a), (x - 0.004, BACK - 0.02, a)], 0.7); p.wire([(x - 0.064, F + 0.30, m), (x - 0.064, BACK - 0.02, m)], 0.7)
        p.wire([(x - 0.004 - (0.06 if k else 0), BACK - 0.02, q[k]) for q in slats for k in (0, 1)] + [(x - 0.004, BACK - 0.02, h)], 0.7)
        p.box(END - 0.55, END, F + 0.10, BACK, h, h + 0.70, "crt_dark", skip="kr"); p.box(END - 0.16, END, F + 0.08, F + 0.20, 0, h, "crt_dark", skip="ktbr")
        p.box(END - 0.10, END, F + 0.2, BACK, 0.11, 0.22, "crt_dark", skip="kr")
    with S.part("light under the shutter", sun=0, line=0) as p:
        p.poly([(x, BACK, 0.0), (x, F + 0.16, 0.0), (x, F + 0.16, 0.11), (x, BACK, 0.11)], "lamp")
    with S.part("light under the shutter, on the floor", sun=0, line=0, floor=1) as p:
        lay(p, [(END - 0.03, F + 0.14), (END - 0.03, BACK), (END - 0.42, BACK), (END - 0.62, F + 0.14)], 0.026, "small2_pool")


shell(); ceiling(); light(); glass_box(); row(); standing_about(); change(); shutter()

if __name__ == "__main__":
    S.save()
