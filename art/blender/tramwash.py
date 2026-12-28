"""The hall where the trams are washed. One stands in it, half covered in foam, between the two big brushes. The machine that sweeps the floor lives here.
A small room behind a door without a sign: 28 wide, the door on the left. A Sweep Runner guards it.

Its grid is game/rooms/tramwash_01.json. x and height are the cells of the room, height 0 is its floor.
One picture: the front of the tram between two blue brushes, and the wet floor before it. To the right a wall three cells deep, with a roller shutter round its corner
that has stopped one cell above the floor. The way on lies under it, and behind it stands the capsule (art/blender/capsule.py). Right over the way hangs
the round sign: a piece of its own (slide_off.py, slide_on.py), "signs" in the room file says where. Over the hall stand more trams in the dark, and
under it runs the canal that takes the water.
"""
import math
import os
import random
import sys

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import number, smooth
from place_kit import Place, bend, circle, rect, rounded

F, BACK, TOP, END = -1.5, 5.0, 6.0, 25.0                                   # the front of the floor, the back wall, the ceiling, the closed end
T = 0.62                                                                   # how thick the edge is where the hall is cut open
A, B, LOW = 17.0, 20.0, 1.32                                               # the wall with the shutter: from, to, and how high the way under it is
SIDE = 4.30                                                                # so far back the shutter reaches
MID, NOSE = 10.0, 2.75                                                     # the tram: its middle and its front
WIDE, FOOT, ROOF = 1.36, 0.34, 4.20                                        # half as wide as it is, its lower edge, its roof
BAY = (7.95, 12.05, 4.72)                                                  # the gate in the back wall it has come through
DADO = 2.52                                                                # so high up the wall is tiled
PANES = (4.62, 5.46)                                                       # the windows under the ceiling
LAMPS = ((4.75, 1.25), (10.0, 1.05), (14.35, 1.25))
HOOD = (3.30, 3.76)                                                        # the box the shutter rolls up into: from and to this height
OVER = -0.95                                                               # over that box the wall stands back so far: there hangs the round sign, and its piece is made for this depth
FAN = (22.95, 4.28, 0.66)                                                  # the fan in the back wall behind the shutter: day comes in through it
DROP = -0.36                                                               # so far back the water falls from the hall into the canal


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


def shadow(p, x0, x1, y0, y1, z=0.0, r=0.25):
    """Where a thing stands on the floor."""
    lay(p, rounded(x0, x1, y0, y1, r, 4), z + 0.026, "hall_shade")


def oval(x, y, a, b, n=40):
    return [(x + a * math.cos(math.tau * i / n), y + b * math.sin(math.tau * i / n)) for i in range(n)]


def side(p, x, y0, y1, z0, z1, mat, lift=0.0):
    """A patch on a wall that faces left."""
    p.poly([(x - lift, y1, z0), (x - lift, y0, z0), (x - lift, y0, z1), (x - lift, y1, z1)], mat)


def suds(r, path, big, small=0.6, step=0.8):
    """The outline of foam along a closed path: one bow beside the other, no two alike."""
    n = len(path)
    out = []
    for i in range(n):
        (a, b), (c, d) = path[i], path[(i + 1) % n]
        long = math.hypot(c - a, d - b)
        m = max(1, round(long / (big * step * 1.6)))
        cuts = [0.0] + sorted((k + r.uniform(-0.22, 0.22)) / m for k in range(1, m)) + [1.0]
        for u, v in zip(cuts, cuts[1:]):
            x0, z0, x1, z1 = a + (c - a) * u, b + (d - b) * u, a + (c - a) * v, b + (d - b) * v
            w = math.hypot(x1 - x0, z1 - z0)
            if w < 1e-6:
                continue
            h = w * r.uniform(small, 1.0) * 0.62
            tx, tz = (x1 - x0) / w, (z1 - z0) / w
            nx, nz = tz, -tx                                               # outwards, when the path runs the usual way round
            for k in range(6):
                t = math.pi * k / 6
                s = 0.5 - 0.5 * math.cos(t)
                out.append((x0 + tx * w * s + nx * h * math.sin(t), z0 + tz * w * s + nz * h * math.sin(t)))
    return out


# ================================================================== the hall itself
def tuft(x, z, r, n=6):
    """A bit of foam: n bows round a middle, the lower ones larger."""
    out = []
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        c, s = math.cos(g), math.sin(g)
        k = r * (0.62 - 0.10 * s)
        out += [(x + 0.62 * r * c + k * math.cos(g + math.radians(q)), z + 0.62 * r * s + k * math.sin(g + math.radians(q))) for q in (-52, -26, 0, 26, 52)]
    return out


def shell():
    """The hall is cut open towards us: a dark edge of concrete all round, and what lies above and below it."""
    with S.part("floor", sun=0, floor=1) as p:
        p.ground([(-10, 0), (END, 0)], F, BACK + 0.3, T, top="asphalt", side="under", lip="lip")
    with S.part("joints", sun=0, floor=1, line=0.9) as p:                  # big slabs, falling towards the grate
        for x in (3.9, 7.4, 12.6, 16.1):
            p.wire([(x, F + 0.13, 0.004), (x, 1.30, 0.004)], 0.42); p.wire([(x, 1.78, 0.004), (x, BACK, 0.004)], 0.42)
        p.wire([(-10, 3.4, 0.004), (MID - 0.9, 3.4, 0.004)], 0.42); p.wire([(MID + 0.9, 3.4, 0.004), (A, 3.4, 0.004)], 0.42)
    with S.part("grate", sun=0, floor=1, line=0.8) as p:                   # here the water goes
        lay(p, rect(3.2, 20.6, 1.30, 1.78), 0.008, "hall_post"); lay(p, rect(3.26, 20.54, 1.36, 1.72), 0.012, "lab_deep")
        for i in range(86):
            x = 3.36 + 0.2 * i
            lay(p, rect(x, x + 0.07, 1.36, 1.72), 0.016, "hall_post")
    with S.part("rails", sun=0, floor=1, line=0.8) as p:                   # they come out of the yard and end here
        for s in (-1, 1):
            x = MID + s * 0.72
            for a, b in ((F + 0.14, 1.29), (1.79, 14.0)):
                lay(p, rect(x - 0.13, x + 0.13, a, b), 0.009, "lab_deep"); lay(p, rect(x - 0.055, x + 0.055, a, b), 0.014, "hall_cream")
    with S.part("shell", sun=0) as p:
        p.extrude([(-10, TOP), (END, TOP), (END, 0), (END + T, 0), (END + T, TOP + T), (-10, TOP + T)], "xz", F, BACK + 0.3, "under")
        p.box(END, END + T, F, BACK, -T, 0, "under", skip="ltkb")
    with S.part("house", sun=0) as p:
        p.box(END + T, 38, F + 0.05, 4, -T, TOP + T, "lab_deep", skip="tbl")


def waiting(p, x, y, paint, lit=False):
    """The front of a tram that stands in the dark over the hall and waits. One sees it from below: its wheels are hidden."""
    z, w = TOP + T, WIDE
    p.extrude(rounded(x - w, x + w, z + 1.98, z + ROOF, 0.42, 6, "cd"), "xz", y, y + 9.0, "wash_cream", smooth=True)
    p.box(x - w - 0.02, x + w + 0.02, y - 0.03, y + 9.0, z + FOOT, z + 1.98, paint, skip="kt"); p.box(x - w - 0.05, x + w + 0.05, y - 0.07, y + 9.0, z + 1.94, z + 2.05, "hall_gold", skip="k")
    p.mark(rounded(x - 1.17, x + 1.17, z + 2.19, z + 3.49, 0.20, 5), y, "frame", 0.006); p.mark(rounded(x - 1.10, x + 1.10, z + 2.26, z + 3.42, 0.16, 5), y, "warm" if lit else "crt_dark", 0.014)
    if lit:                                                                # somebody has left the light on
        p.mark(rounded(x - 0.24, x + 0.24, z + 2.26, z + 3.02, 0.06, 3, "cd"), y, "warm_deep", 0.024)
        for s in (-1, 1):
            p.mark(rect(x + s * 0.60 - 0.022, x + s * 0.60 + 0.022, z + 2.26, z + 3.42), y, "warm_dark", 0.024)
    else:
        p.mark([(x - 0.80, z + 2.26), (x - 0.42, z + 2.26), (x + 0.12, z + 3.42), (x - 0.26, z + 3.42)], y, "wash_wall", 0.020)
    p.wire([(x + 0.30, y - 0.05, z + 2.22), (x - 0.42, y - 0.05, z + 2.96)], 1.0)
    for s in (-1, 1):
        p.extrude(circle(x + s * 0.88, z + 1.36, 0.25, 22), "xz", y - 0.13, y, "wash_cream", smooth=True); p.mark(circle(x + s * 0.88, z + 1.36, 0.185, 20), y - 0.13, "cap_steel", 0.008)
    p.box(x - 0.46, x + 0.46, y - 0.05, y, z + 1.18, z + 1.62, paint, skip="k")
    p.box(x - w - 0.03, x + w + 0.03, y - 0.16, y + 0.10, z + FOOT - 0.04, z + FOOT + 0.22, "hall_dark")


def depot():
    """Over the hall more trams stand on their tracks, side by side, in a shed with tall windows. No lamp burns there but one."""
    z, back = TOP + T, 15.0
    tracks = [MID + 3.9 * i for i in range(-5, 7)]
    with S.part("shed over the hall", sun=0, line=0.7) as p:
        p.extrude([rect(-14, 42, z - 0.4, 24)] + [rect(x - 1.25, x + 1.25, z + 3.2, z + 9.5) for x in tracks], "xz", back, back + 0.4, "wash_shed", back=False)
        for x in tracks:                                                   # their bars
            for u in (-0.42, 0.42):
                p.box(x + u - 0.04, x + u + 0.04, back + 0.05, back + 0.15, z + 3.2, z + 9.5, "crt_dark", skip="tbk")
            for h in (4.7, 6.2, 7.7):
                p.box(x - 1.25, x + 1.25, back + 0.05, back + 0.15, z + h, z + h + 0.09, "crt_dark", skip="lrk")
        p.box(25.1, 42, -0.60, back, z - 0.05, 24, "wash_shed", skip="kbt")      # here the shed ends, over the closed end of the hall
    with S.part("trams over the hall", sun=0, line=0.8) as p:
        for i, (x, y, m) in enumerate(((-9.5, 0.9, "wash_tram"), (-5.6, 0.9, "wash_brush"), (-1.7, 4.8, "hall_red"), (2.2, 0.9, "wash_tram"), (6.1, 0.9, "hall_red"), (13.9, 0.9, "wash_brush"), (17.8, 5.2, "hall_red"), (21.7, 0.9, "wash_tram"))):
            waiting(p, x, y, m, lit=i == 5)
        waiting(p, MID, 9.0, "wash_tram")                                  # this place is empty: its tram is down here, being washed
    with S.part("posts over the hall", sun=0, line=0.8) as p:
        for x in tracks:
            p.box(x + 1.95 - 0.13, x + 1.95 + 0.13, -0.95, -0.65, z - 0.05, 17, "cap_steel", skip="tb"); p.box(x + 1.95 - 0.22, x + 1.95 + 0.22, -1.04, -0.56, z - 0.05, z + 0.85, "hall_dark", skip="tb")
    with S.part("dark over the hall", sun=0, cast=0, line=0) as p:
        for i, h in enumerate((z, z)):
            p.mark(rect(-14, 42, h - 0.02, 17), F + 0.40 - 0.06 * i, "wash_veil", 0.0)


def canal():
    """Under the hall the water runs away through a low vaulted canal. A few lamps burn over it."""
    y0, y1, back, top, foot, sea = F + 0.05, F + 0.75, 0.55, -0.98, -2.62, -2.34
    step, wide = 4.6, 3.86
    bays = [MID - 2.3 + step * i for i in range(-4, 7)]                    # the left foot of every arch, one of them under the tram
    arch = lambda a: [(a, foot), (a + wide, foot), (a + wide, -1.42)] + [(a + wide / 2 + wide / 2 * math.cos(math.radians(g)), -1.42 + (top + 1.42) * math.sin(math.radians(g))) for g in range(12, 180, 12)] + [(a, -1.42)]
    with S.part("canal", sun=0) as p:
        p.extrude([rect(-14, 42, -9, -T)] + [arch(a) for a in bays], "xz", y0, y1, "lab_deep", side="under", back=False)
        p.box(-14, 42, back, back + 0.2, -3.2, -0.8, "wash_low", skip="kbtlr"); p.box(-14, 42, back - 0.10, back, sea - 0.4, sea + 0.13, "under", skip="kblr")
        for x in (2.45, 25.42):                                            # a wall across it at both ends of the place: nothing beside it shows
            p.box(x, x + 0.5, y1, back, -3.2, -0.9, "wash_low", skip="fktb")
    with S.part("canal, water", sun=0, floor=1, line=0) as p:
        lay(p, rect(-14, 42, F + 0.06, back), sea, "wash_low_b")
        for i in range(120):                                               # it is never quite still
            x, y, w = R.uniform(-12, 40), R.uniform(-0.75, back - 0.15), R.uniform(0.2, 1.1)
            lay(p, rect(x, x + w, y, y + 0.018), sea + 0.004, "hall_teal" if i % 3 else "wash_low_c")
    with S.part("canal, joints", sun=0, line=0.5) as p:
        for i in range(64):
            x, z = -12 + 0.8 * i + R.uniform(-0.2, 0.2), sea + 0.30 + 0.17 * R.randrange(5)
            p.wire([(x, back - 0.006, z), (x + R.choice((0.34, 0.68)), back - 0.006, z)], 0.4)
    with S.part("canal, pipes", sun=0, line=0.8) as p:
        p.cyl((-14, back - 0.24, -1.66), (42, back - 0.24, -1.66), 0.085, "navy", 12); p.cyl((-14, back - 0.20, -1.90), (42, back - 0.20, -1.90), 0.045, "hall_teal", 10)
        for a in bays:
            p.box(a + 0.62, a + 0.72, back - 0.36, back, -2.0, -1.5, "hall_dark", skip="kb")
        p.cyl((MID, DROP, -T), (MID, DROP, -1.72), 0.17, "navy", 16); p.cyl((MID, DROP, -1.76), (MID, DROP, -1.66), 0.22, "navy", 16, cap="lab_deep")      # here it comes down from the grate
    with S.part("canal, lamps", sun=0, line=0.8) as p:
        for a in bays[::2]:
            x = a + wide * 0.72
            p.box(x - 0.10, x + 0.10, back - 0.12, back, -1.62, -1.54, "hall_dark", skip="k"); p.box(x - 0.075, x + 0.075, back - 0.11, back - 0.01, -1.76, -1.62, "lamp", skip="kt")
    with S.part("canal, light", sun=0, cast=0, line=0) as p:
        for a in bays[::2]:
            x = a + wide * 0.72
            for r in (0.55, 1.0):
                p.mark([(x + 1.35 * r * u, -1.70 + 0.62 * r * v) for u, v in circle(0, 0, 1, 36)], back - 0.13, "wash_low_glow", 0.0)
            for i in range(5):
                w = 0.36 - 0.05 * i
                lay(p, rect(x - w, x + w, back - 0.26 - 0.16 * i, back - 0.21 - 0.16 * i), sea + 0.008, "warm")
    for i, (dx, t, s) in enumerate(((0.0, 1.1, 0.0), (0.05, 1.7, 0.4), (-0.06, 1.4, 0.8), (0.02, 2.1, 0.2))):      # the last of the water, drop by drop
        with S.part(f"canal, drop {i}", sun=0, cast=0, line=0, goes=(0, sea + 1.76, 0.30, t, s)) as p:
            p.mark([(MID + dx - 0.022, -1.84), (MID + dx, -1.89), (MID + dx + 0.022, -1.84), (MID + dx, -1.70)], DROP, "wash_foam", 0.0)


def walls():
    x0, x1, high = BAY
    with S.part("wall", sun=0) as p:
        holes = [rect(a, b, *PANES) for a, b in GLASS]
        out = [(-10, 0), (x0, 0), (x0, high), (x1, high), (x1, 0), (A, 0), (A, TOP), (-10, TOP)]
        p.extrude([out] + holes, "xz", BACK, BACK + 0.3, "wash_wall", back=False)
        for a, b in ((-10, x0), (x1, A)):
            p.box(a, b, BACK - 0.08, BACK, 0, DADO, "wash_tile", skip="kb")
            p.box(a, b, BACK - 0.12, BACK, DADO, DADO + 0.13, "wash_tile_b", skip="k")
            p.box(a, b, BACK - 0.13, BACK, 0, 0.30, "crt_dark", skip="kb")
    with S.part("tiles", sun=0, line=0.7) as p:                            # a few joints, where the light falls on them
        y = BACK - 0.085
        for x, z, w, h in ((3.9, 0.9, 4, 3), (5.8, 1.9, 3, 2), (13.2, 1.62, 3, 3), (15.5, 0.66, 4, 2)):
            for i in range(w):
                for j in range(h):
                    if (i * 7 + j * 5 + w) % 4:
                        a, b = x + 0.30 * i, z + 0.30 * j
                        p.wire([(a, y, b), (a + 0.30, y, b), (a + 0.30, y, b + 0.30)], 0.42)
    with S.part("windows", sun=0, line=0.85) as p:
        for a, b in GLASS:
            z0, z1 = PANES
            for u, v, w, h in ((a, b, z0 - 0.06, z0 + 0.05), (a, b, z1 - 0.05, z1 + 0.06), (a - 0.06, a + 0.05, z0, z1), (b - 0.05, b + 0.06, z0, z1)):
                p.box(u, v, BACK - 0.06, BACK + 0.12, w, h, "frame")
            n = round((b - a) / 0.62)
            for i in range(1, n):
                x = a + (b - a) * i / n
                p.box(x - 0.028, x + 0.028, BACK + 0.02, BACK + 0.10, z0, z1, "frame", skip="tb")
            p.box(a, b, BACK + 0.03, BACK + 0.09, (z0 + z1) / 2 + 0.10, (z0 + z1) / 2 + 0.15, "frame", skip="lr")
    with S.part("gate of the tram", sun=0) as p:
        for a, b in ((x0 - 0.22, x0), (x1, x1 + 0.22)):
            p.box(a, b, BACK - 0.16, BACK + 0.34, 0, high + 0.22, "hall_dark", skip="b")
        p.box(x0, x1, BACK - 0.16, BACK + 0.34, high, high + 0.22, "hall_dark")
        p.box(x0 - 0.1, x1 + 0.1, BACK - 0.42, BACK - 0.02, high + 0.22, high + 0.78, "crt_dark")      # its own shutter, rolled up


def yard():
    """Outside it rains. What one sees of it past the tram and through the windows."""
    with S.part("yard", sun=0, fog=0.25) as p:
        p.box(-10, 32, BACK + 0.3, 30, -0.3, 0, "far_a", skip="bk")
        p.box(-10, 32, 17, 17.4, 0, 2.3, "far_b", skip="kb")
    with S.part("yard, far", sun=0, fog=0.55, line=0.7) as p:
        for a, b, h, m in ((-9, -3.5, 9, "tower_b"), (-2.6, 1.0, 7.4, "tower_a"), (2.2, 6.6, 9.4, "tower_b"), (7.6, 9.2, 6.2, "tower_a"), (13.0, 16.8, 8.2, "tower_a"), (17.6, 21.5, 9.6, "tower_b"), (22.6, 28.0, 7.7, "tower_a")):
            p.box(a, b, 22, 25, 0, h, m, skip="kb")
            for i in range(int((b - a) / 0.8)):
                for j in range(int((h - 5.2) / 0.9)):
                    if (i * 3 + j * 5) % 4 == 0:
                        x, z = a + 0.35 + 0.8 * i, 5.3 + 0.9 * j
                        p.mark(rect(x, x + 0.34, z, z + 0.42), 22, "tower_win")


def ceiling():
    with S.part("beams", sun=0, line=0.8) as p:
        for i in range(9):
            x = 3.6 + 2.6 * i
            if x < END - 0.4 and not A - 0.3 < x < B + 0.3:
                p.box(x - 0.13, x + 0.13, F + 0.45, BACK, TOP - 0.30, TOP, "crt_dark", skip="t")
        for a, b in ((-10, A), (B, END)):
            p.box(a, b, F + 0.12, F + 0.42, TOP - 0.22, TOP, "crt_dark", skip="tlr")
    with S.part("lamps", sun=0, line=0.9) as p:
        for x, y in LAMPS:
            p.cyl((x, y, 5.18), (x, y, TOP), 0.028, "crt_dark", 6)
            p.lathe(x, y, [(0.46, 4.80), (0.46, 4.86), (0.33, 5.00), (0.13, 5.08), (0.11, 5.22), (0.06, 5.26)], "hall_dark", 24)
            p.lathe(x, y, [(0.37, 4.775), (0.40, 4.81)], "lamp", 24)


def light():
    with S.part("light on the floor", sun=0, floor=1) as p:
        for x, y in LAMPS:
            lay(p, oval(x, y, 1.75, 1.45), 0.020, "wash_pool")
        lay(p, [(BAY[0], BACK), (BAY[1], BACK), (BAY[1] + 0.7, 3.0), (BAY[0] - 0.7, 3.0)], 0.018, "wash_day")
        q = [oval(x, y, 1.95, 1.62)[::-1] for x, y in LAMPS]
        lay(p, [rect(-10, A - 0.02, F + 0.13, 3.0)] + q, 0.017, "hall_shade")
    with S.part("light in the air", sun=0) as p:
        for x, y in LAMPS:
            p.mark([(x - 1.62, 0.0), (x + 1.62, 0.0), (x + 0.40, 4.77), (x - 0.40, 4.77)], y, "wash_lamp", 0.0)
    with S.part("shade on the wall", sun=0, line=0) as p:                  # where no lamp reaches: up under the ceiling, and over to the shutter
        y = BACK - 0.14
        p.mark([(-10, 0), (3.0, 0), (4.2, 5.6), (-10, 5.6)], y, "hall_shade", 0.0)
        p.mark([(14.6, 0.0), (A, 0.0), (A, PANES[0] - 0.08), (13.4, PANES[0] - 0.08)], y, "hall_shade", 0.0)


# ================================================================== the wall three cells deep, and the way under its shutter
def shutter_wall():
    x, w = A + 0.14, 0.15
    with S.part("deep wall", sun=0, tuck=1) as p:
        p.box(x, B, F, BACK, LOW, HOOD[1], "under", skip="tkfr"); p.box(x, B, OVER, BACK, HOOD[1] - 0.04, TOP, "wash_wall", skip="tkbr")
        p.box(A - 0.03, x, SIDE + 0.24, BACK, 0, DADO, "wash_tile", skip="rkb"); p.box(A - 0.03, x, OVER, BACK, HOOD[1] - 0.04, TOP, "wash_wall", skip="rktb"); p.box(A - 0.03, x, SIDE + 0.24, BACK, DADO, HOOD[1], "wash_wall", skip="rktb")
        p.poly([(B, F, LOW), (B, BACK, LOW), (B, BACK, DADO), (B, F, DADO)], "wash_tile")      # its other side: one piece from the tiles to the ceiling, without a seam where the hood is
        p.extrude([(F, DADO), (BACK, DADO), (BACK, TOP), (OVER, TOP), (OVER, HOOD[1]), (F, HOOD[1])], "yz", B - 0.02, B, "wash_wall", back=False, sides=[""] * 6)
    with S.part("under the deep wall", sun=0, line=0.8) as p:              # a plain wall far back, pale enough for her dark hair
        p.box(A - 0.03, B - 0.1, SIDE + 0.22, SIDE + 0.30, 0, LOW + 0.3, "low_wall", skip="klrtb"); p.box(A - 0.03, B - 0.1, SIDE + 0.17, SIDE + 0.22, 0, 0.2, "hall_dark", skip="klrb")
        p.box(B - 0.20, B, SIDE, BACK - 0.08, 0, LOW, "hall_dark", skip="ktb")      # and a post where it ends, as on the other side
    with S.part("light under the deep wall", sun=0, cast=0, line=0) as p:   # day comes from the other side
        p.mark([(B - 0.20, 0.2), (B - 0.20, LOW + 0.1), (B - 0.85, LOW + 0.1), (B - 1.5, 0.2)], SIDE + 0.20, "low_day", 0.0)
    with S.part("shutter", sun=0, line=0.9, tuck=1) as p:                  # it runs round the corner, and has stopped one cell above the floor
        p.box(A, x, F, SIDE, LOW + 0.24, HOOD[0], "shutter", skip="rkt"); p.mark(rect(x, B, LOW + 0.24, HOOD[0]), F, "shutter", 0.004)
        z = LOW + 0.24 + 0.27
        while z < HOOD[0] - 0.1:
            p.wire([(A - 0.004, SIDE, z), (A - 0.004, F - 0.010, z), (B - w, F - 0.010, z)], 0.5); z += 0.27
        p.box(B - w, B, F - 0.05, F, LOW, HOOD[0], "hall_dark", skip="kt"); p.box(A - 0.06, x, SIDE, SIDE + 0.26, 0, HOOD[0], "hall_dark", skip="rbt")      # the rails it runs in
        for u in (17.75, 19.0):                                            # the handles one pulls it down by
            p.box(u, u + 0.36, F - 0.09, F - 0.02, LOW + 0.32, LOW + 0.40, "unit", skip="k")
    with S.part("foot of the shutter", sun=0, line=0.9, tuck=1) as p:      # striped: mind your head
        p.box(A - 0.05, B - w, F - 0.05, F + 0.1, LOW, LOW + 0.24, "hall_gold", skip="k"); p.box(A - 0.05, x, F + 0.1, SIDE, LOW, LOW + 0.24, "hall_gold", skip="rkf")
        n, k = 7, (B - w - A + 0.05) / 7
        for i in range(n):
            u = A - 0.05 + i * k
            p.mark([(u + k * 0.10, LOW), (u + k * 0.58, LOW), (u + k * 0.86, LOW + 0.24), (u + k * 0.38, LOW + 0.24)], F - 0.05, "ink")
        n, k = 9, (SIDE - F) / 9
        for i in range(n):
            y = F + i * k
            p.poly([(A - 0.058, y + k * 0.62, LOW), (A - 0.058, y + k * 0.12, LOW), (A - 0.058, y + k * 0.40, LOW + 0.24), (A - 0.058, y + k * 0.90, LOW + 0.24)], "ink")
    with S.part("hood of the shutter", sun=0, tuck=1) as p:                # what it is rolled up in
        p.extrude([(A - 0.36, F - 0.34), (B + 0.12, F - 0.34), (B + 0.12, OVER + 0.02), (x, OVER + 0.02), (x, SIDE + 0.24), (A - 0.36, SIDE + 0.24)], "xy", *HOOD, "hall_dark")
        for u in (18.0, 19.05):
            p.wire([(u, F - 0.346, HOOD[0]), (u, F - 0.346, HOOD[1])], 0.45)
        p.bolts([(u, (HOOD[0] + HOOD[1]) / 2) for u in (16.95, 17.75, 18.25, 18.8, 19.3, 19.9)], F - 0.34, 0.045, 0.45)
    with S.part("shade on the deep wall", sun=0, line=0) as p:              # the lamps of the hall stand to the left
        p.mark([(x, 5.35), (B, 4.75), (B, TOP), (x, TOP)], OVER, "hall_shade", 0.008); p.mark(rect(x, B - w, HOOD[0] - 0.42, HOOD[0]), F, "hall_shade", 0.014)
        p.poly([(A - 0.008, SIDE, HOOD[0] - 0.42), (A - 0.008, F, HOOD[0] - 0.42), (A - 0.008, F, HOOD[0]), (A - 0.008, SIDE, HOOD[0])], "hall_shade")
    with S.part("joints under the shutter", sun=0, floor=1, line=0.9) as p:      # the same floor goes on under it
        p.wire([(18.6, F + 0.13, 0.004), (18.6, 1.30, 0.004)], 0.42); p.wire([(18.6, 1.78, 0.004), (18.6, SIDE + 0.2, 0.004)], 0.42); p.wire([(A, 3.4, 0.004), (B, 3.4, 0.004)], 0.42)
    with S.part("shade under the shutter", sun=0, floor=1, line=0) as p:    # and the light of the other side falls in
        lay(p, [(A - 0.10, F + 0.13), (B - 0.55, F + 0.13), (B - 1.35, SIDE + 0.17), (A - 0.10, SIDE + 0.17)], 0.020, "low_shade")
        lay(p, [(B - 0.50, F + 0.13), (B + 0.30, F + 0.13), (B - 0.50, SIDE + 0.17), (B - 1.30, SIDE + 0.17)], 0.021, "low_day")


def cell():
    """Behind it: a bare corner of the hall, and in it the capsule."""
    with S.part("cell", sun=0) as p:
        p.extrude([rect(B, END, 0, TOP), circle(FAN[0], FAN[1], FAN[2], 40)], "xz", BACK, BACK + 0.3, "wash_wall", back=False, sides=[""] * 4 + ["crt_dark"] * 40)
        p.box(B, END, BACK - 0.08, BACK, 0, DADO, "wash_tile", skip="kblr"); p.box(B, END, BACK - 0.12, BACK, DADO, DADO + 0.13, "wash_tile_b", skip="klr")
        p.box(END - 0.08, END, F + 0.06, BACK - 0.08, 0, DADO, "wash_tile", skip="kbr"); p.box(END - 0.12, END, F + 0.03, BACK - 0.12, DADO, DADO + 0.13, "wash_tile_b", skip="kr")
        p.box(END - 0.02, END, F + 0.06, BACK, DADO + 0.13, TOP, "wash_wall", skip="ktbr")
    with S.part("cell, shade", sun=0, line=0) as p:
        p.mark(rect(B, END, 0, TOP - 0.3), BACK - 0.14, "hall_shade", 0.0)
    with S.part("pipes in the cell", sun=0, line=0.9) as p:
        for x, r in ((21.05, 0.10), (21.38, 0.07)):
            p.cyl((x, BACK - 0.25, 0), (x, BACK - 0.25, TOP), r, "hall_teal", 12)
            for z in (1.5, 4.0):
                p.cyl((x, BACK - 0.25, z - 0.06), (x, BACK - 0.25, z + 0.06), r + 0.045, "hall_dark", 12)


def fan():
    """High in the back wall behind the shutter a fan goes round, and day falls in between its blades: she sees the light under the edge."""
    x, z, r = FAN
    with S.part("fan, frame", sun=0) as p:
        p.extrude([circle(x, z, r + 0.13, 40), circle(x, z, r - 0.02, 40)], "xz", BACK - 0.20, BACK + 0.02, "cap_steel", back=False)
        for a in (0, 90, 180, 270):
            c, s = math.cos(math.radians(a + 45)), math.sin(math.radians(a + 45))
            p.tube([(x + 0.10 * c, BACK - 0.14, z + 0.10 * s), (x + (r + 0.05) * c, BACK - 0.14, z + (r + 0.05) * s)], 0.022, "hall_dark", 6)
        p.extrude(circle(x, z, 0.13, 20), "xz", BACK - 0.20, BACK - 0.08, "hall_dark", smooth=True)
    with S.part("fan, blades", sun=0, cast=0, line=0.8, turn=(x, BACK + 0.10, z, 46.0)) as p:
        for k in range(5):
            t = [math.tau * k / 5 + q for q in (-0.10, 0.02, 0.20, 0.44, 0.52, 0.34, 0.16)]
            d = (0.10, 0.36, 0.58, 0.60, 0.44, 0.26, 0.10)
            p.extrude([(x + a * math.cos(b), z + a * math.sin(b)) for a, b in zip(d, t)], "xz", BACK + 0.08, BACK + 0.12, "hall_dark", back=False)
    with S.part("fan, light", sun=0, cast=0, line=0) as p:                 # it falls to the left, towards the edge
        p.mark([(x - r * 0.75, z - r * 0.66), (x + r * 0.75, z + r * 0.66), (x - 0.75, 0.0), (x - 2.75, 0.0)], BACK - 0.24, "low_day", 0.0)
    with S.part("fan, light on the floor", sun=0, cast=0, floor=1, line=0) as p:
        lay(p, oval(x - 1.95, 3.55, 1.25, 0.95), 0.019, "low_day")


# ================================================================== the tram
def tram():
    x, y, w = MID, NOSE, WIDE
    body = rounded(x - w, x + w, FOOT, ROOF, 0.42, 7, "cd")
    with S.part("tram", sun=0) as p:
        p.extrude(rounded(x - w, x + w, 1.98, ROOF, 0.42, 7, "cd"), "xz", y, 13.5, "wash_cream", smooth=True)
        p.extrude([(x - w - 0.02, FOOT), (x + w + 0.02, FOOT), (x + w + 0.02, 1.98), (x - w - 0.02, 1.98)], "xz", y - 0.03, 13.5, "wash_tram")
        p.box(x - w - 0.05, x + w + 0.05, y - 0.07, 13.5, 1.94, 2.05, "hall_gold", skip="k")
        p.box(x - w + 0.12, x + w - 0.12, y + 0.10, 13.0, 0.10, FOOT, "crt_dark", skip="kb")
        p.box(x - w - 0.03, x + w + 0.03, y - 0.16, y + 0.10, FOOT - 0.04, FOOT + 0.22, "hall_dark")      # bumper
        p.box(x - 0.16, x + 0.16, y - 0.34, y - 0.10, FOOT - 0.02, FOOT + 0.20, "crt_dark")
        p.box(x - 0.75, x + 0.75, y + 0.5, y + 3.0, ROOF, ROOF + 0.16, "hall_dark", skip="b")
    with S.part("tram, front", sun=0, line=0.9) as p:
        u = rounded(x - 1.10, x + 1.10, 2.26, 3.42, 0.16, 5)
        p.mark(rounded(x - 1.17, x + 1.17, 2.19, 3.49, 0.20, 5), y, "frame", 0.006)
        p.mark(u, y, "warm", 0.014)
        for a, b, m in ((3.18, 3.42, "warm_floor"), ):                     # the lit inside: its ceiling, poles, and seats far back
            p.mark(rounded(x - 1.10, x + 1.10, a, b, 0.16, 5, "cd"), y, m, 0.020)
        for s in (-1, 1):
            p.mark(rect(x + s * 0.60 - 0.022, x + s * 0.60 + 0.022, 2.26, 3.20), y, "warm_dark", 0.024)
            p.mark(rounded(x + s * 0.60 - 0.20 - 0.10 * s, x + s * 0.60 + 0.20 - 0.10 * s, 2.26, 2.62, 0.08, 3, "cd"), y, "warm_shade", 0.028)
        p.mark(rounded(x - 0.24, x + 0.24, 2.26, 3.02, 0.06, 3, "cd"), y, "warm_deep", 0.024)                   # the door at the far end
        p.mark(rect(x - 0.15, x + 0.15, 2.60, 2.94), y, "warm_floor", 0.030)
        p.mark([(x - 0.95, 2.26), (x - 0.60, 2.26), (x - 0.10, 3.42), (x - 0.45, 3.42)], y, "warm_glare", 0.034)
        p.wire([(x + 0.30, y - 0.05, 2.22), (x - 0.42, y - 0.05, 2.96)], 1.3)                             # the wiper
        p.mark(rounded(x - 0.66, x + 0.66, 3.62, 3.98, 0.08, 4), y, "frame", 0.006); p.mark(rounded(x - 0.61, x + 0.61, 3.67, 3.93, 0.05, 4), y, "vend_glow", 0.014)
        for s in (-1, 1):
            p.extrude(circle(x + s * 0.88, 1.36, 0.25, 26), "xz", y - 0.13, y, "wash_cream", smooth=True)
            p.mark(circle(x + s * 0.88, 1.36, 0.185, 24), y - 0.13, "vend_glow", 0.008)
        p.box(x - 0.46, x + 0.46, y - 0.05, y, 1.18, 1.62, "wash_tram"); p.mark(circle(x, 1.40, 0.13, 20), y - 0.05, "hall_gold", 0.008)
    with S.part("tram, number", sun=0, cast=0, line=0.9, reads=1) as p:
        number(p, x - 0.045, 3.71, y - 0.02, 0.19, "ink", 0.035)
    with S.part("tram, shadow", sun=0, floor=1, line=0) as p:
        shadow(p, x - w - 0.25, x + w + 0.25, y - 0.5, 8.0)
    with S.part("tram, sides", sun=0, line=0.8) as p:                      # what little one sees of them
        for s in (-1, 1):
            u = x + s * (w + 0.004)
            for i in range(5):
                a = y + 0.55 + 1.55 * i
                q = [(u, a, 2.35), (u, a + 1.2, 2.35), (u, a + 1.2, 3.45), (u, a, 3.45)]
                p.poly(q if s > 0 else q[::-1], "warm")


def foam():
    """It has begun on the left side: that half of the front is white, and it slides down."""
    x, y, w = MID, NOSE, WIDE
    with S.part("foam on the tram", sun=0, line=0.9) as p:
        p.mark(suds(R, [(x - w - 0.08, 0.95), (x - w + 0.22, 0.86), (x - w + 0.46, 1.55), (x - w + 0.34, 2.30), (x - 0.94, 3.05), (x - 0.84, 3.56), (x - 0.72, 4.02), (x + 0.10, 4.12), (x + 0.62, 4.16), (x + 0.60, 4.38), (x - 0.9, 4.40), (x - w - 0.10, 4.02)], 0.19), y - 0.42, "wash_foam", 0.0)
        for a, b, r in ((x - 0.52, 3.16, 0.12), (x - 0.72, 2.18, 0.15), (x - 0.98, 0.72, 0.10), (x + 0.98, 3.94, 0.12), (x - 0.30, 1.80, 0.07)):
            p.mark(circle(a, b, r, 16), y - 0.42, "wash_foam", 0.0)
        for a, b, r in ((x - w + 0.10, 3.62, 0.17), (x - w + 0.12, 2.72, 0.13), (x - 0.98, 4.02, 0.13), (x - w + 0.12, 1.66, 0.12)):      # bubbles: a bow in each
            p.wire([(a + r * math.cos(math.radians(g)), y - 0.43, b + r * math.sin(math.radians(g))) for g in range(200, 341, 14)], 0.55)
    for i, (a, b, r, t, rest, start) in enumerate(((9.24, 3.30, 0.15, 6.5, 1.8, 0.0), (9.30, 2.40, 0.11, 5.0, 3.2, 2.6))):      # and now and then some of it goes, down into the heap
        with S.part(f"foam that slides {i}", sun=0, cast=0, line=0.9, goes=(8.98 - a, 0.06 - b, t, rest, start)) as p:
            p.mark(tuft(a, b, r), y - 0.36, "wash_foam", 0.0)
    with S.part("foam on the floor", sun=0, line=0.9) as p:                # it lies in heaps round the feet of the brushes
        for a, b, h, q in ((6.95, 8.62, 0.34, 1.84), (8.40, 9.45, 0.22, 1.78), (11.35, 12.95, 0.30, 1.86), (12.85, 13.55, 0.15, 1.82)):
            c, n = (a + b) / 2, 7
            top = [(b - (b - a) * i / n, h * math.sin(math.pi * (0.10 + 0.80 * i / n)) * R.uniform(0.75, 1.1)) for i in range(n + 1)]
            line = suds(R, [(a, 0.0), (b, 0.0)] + top, 0.15)
            p.mark([(u, max(v, 0.012)) for u, v in line], q, "wash_foam", 0.0)
            p.wire([(c + 0.13 * math.cos(math.radians(g)), q - 0.01, h * 0.5 + 0.10 * math.sin(math.radians(g))) for g in range(200, 341, 14)], 0.5)
    with S.part("foam, flakes", sun=0, floor=1, line=0.9) as p:
        for a, b, r in ((6.45, 1.98, 0.13), (9.95, 2.05, 0.12), (13.95, 1.95, 0.10), (6.1, 2.4, 0.09), (10.75, 2.1, 0.08)):
            lay(p, oval(a, b, r * 1.3, r, 14), 0.030, "wash_foam")


# ================================================================== the two brushes and the frame they hang in
def brush(p, x, y, z0, z1, r, n=13):
    """An upright roll of bristles: one skirt hangs over the next, every fourth one is pale. Their ends are uneven, as bristles are."""
    h, m = (z1 - z0) / n, 44
    for i in range(n):
        low, high = z0 + i * h - 0.05 * h, z0 + (i + 1) * h + 0.10 * h
        mat = "wash_roll_b" if i % 4 == 2 else "wash_roll"
        turn = R.uniform(0, 0.14)
        a, b = [], []
        for k in range(m):
            t = math.tau * k / m + turn
            q = r * (1.04 if k % 2 else 0.95) + R.uniform(-0.02, 0.025)
            a.append((x + q * math.cos(t), y + q * math.sin(t), low + (0.0 if k % 2 else 0.16 * h) + R.uniform(-0.03, 0.03)))
            b.append((x + r * 0.80 * math.cos(t), y + r * 0.80 * math.sin(t), high))
        a, b = p.pts(a), p.pts(b)
        for k in range(m):
            l = (k + 1) % m
            p.face((a[k], a[l], b[l], b[k]), mat, True)
        p.face(b, mat); p.face(a[::-1], "crt_dark")
        for k in range(m):                                                 # and a few strokes that run down them
            t = math.tau * k / m + turn
            if math.sin(t) < -0.12 and R.random() < 0.42:
                u, v = 0.18, R.uniform(0.45, 0.8)
                at = lambda w: (x + (r * (1 - 0.2 * w) + 0.012) * math.cos(t), y + (r * (1 - 0.2 * w) + 0.012) * math.sin(t), low + (high - low) * w)
                p.wire([at(u), at(v)], 0.42)


def frame():
    y = 2.55
    with S.part("frame of the brushes", sun=0) as p:
        for s in (-1, 1):
            x = MID + s * 3.02
            p.box(x - 0.14, x + 0.14, y - 0.14, y + 0.14, 0.12, 4.86, "cap_steel", skip="tb"); p.box(x - 0.30, x + 0.30, y - 0.30, y + 0.30, 0, 0.12, "hall_dark", skip="b")
            u = MID + s * 2.12                                             # the motor over the roll, and its axle
            p.box(u - 0.30, u + 0.30, y - 0.26, y + 0.26, 4.46, 4.86, "hall_dark"); p.cyl((u, y, 0.12), (u, y, 4.5), 0.07, "hall_cream", 10)
            p.lathe(u, y, [(0.34, 0.0), (0.34, 0.09), (0.12, 0.16)], "hall_dark", 20)
        p.box(MID - 3.30, MID + 3.30, y - 0.17, y + 0.17, 4.86, 5.24, "cap_steel")
        for s in (-1, 1):                                                  # spray pipes, with nozzles that look at the tram
            x = MID + s * 2.80
            p.cyl((x, y - 0.24, 0.55), (x, y - 0.24, 4.86), 0.045, "hall_cream", 8)
    for s in (-1, 1):                                                      # they turn: art/ink/wash_brush.py draws them, in rows of the palette that no sun washes out
        S.figure(f"brush {s}", "wash_brush", MID + s * 2.12, y - 0.62, 0.30, 4.10, {"light": "wash_roll_b", "mid": "wash_roll", "line": "wash_ink"})
    with S.part("brushes, rolls", sun=0, line=0) as p:                     # for the wet floor, which shows no drawing. Flat and close behind it, so that nobody sees it beside it
        for s in (-1, 1):
            p.mark(rect(MID + s * 2.12 - 0.38, MID + s * 2.12 + 0.38, 0.36, 4.30), y - 0.58, "wash_brush", 0.0)
    with S.part("brushes, shadow", sun=0, floor=1, line=0) as p:
        for s in (-1, 1):
            shadow(p, MID + s * 2.12 - 0.75, MID + s * 2.12 + 0.75, y - 0.62, y + 0.5)
            shadow(p, MID + s * 3.02 - 0.42, MID + s * 3.02 + 0.42, y - 0.42, y + 0.4)


# ================================================================== what else is here
def left_corner():
    """Where the people work: a hose on its reel, rubber coats, a bucket and a broom."""
    y = BACK - 0.14
    with S.part("hose", sun=0, line=0.9) as p:
        x, z = 6.35, 2.55
        p.extrude(circle(x, z, 0.52, 34), "xz", y - 0.34, y - 0.26, "hall_dark", smooth=True)
        for r in (0.44, 0.35, 0.26):
            p.extrude([circle(x, z, r, 34), circle(x, z, r - 0.085, 34)], "xz", y - 0.42, y - 0.34, "hall_teal")
        p.extrude(circle(x, z, 0.12, 20), "xz", y - 0.46, y, "hall_cream", smooth=True)
        p.tube(bend([(x + 0.40, y - 0.38, z), (x + 0.42, y - 0.38, 0.95), (x + 0.12, y - 0.40, 0.62), (x + 0.02, y - 0.40, 1.20)], 0.2), 0.045, "hall_teal", 8)
        p.cyl((x + 0.02, y - 0.40, 1.16), (x + 0.02, y - 0.40, 1.52), 0.06, "hall_gold", 10, r2=0.035)
    with S.part("coats", sun=0, line=0.9) as p:
        p.box(3.72, 5.34, y - 0.10, y, 2.86, 2.98, "hall_cream", skip="k")
        for x, m, k in ((4.06, "hall_gold", 0.0), (4.86, "hall_gold", 0.10)):
            p.cyl((x, y - 0.22, 2.84), (x, y, 2.84), 0.04, "hall_dark", 8)
            q = smooth([(x - 0.08, 2.78), (x - 0.30, 2.56), (x - 0.36, 1.90), (x - 0.38, 1.10 - k), (x, 1.02 - k), (x + 0.37, 1.10 - k), (x + 0.35, 1.90), (x + 0.30, 2.56), (x + 0.08, 2.78)], 4, closed=True)
            p.extrude(q, "xz", y - 0.24, y - 0.10, m)
            p.wire([(x, y - 0.25, 2.60), (x + 0.01, y - 0.25, 1.06 - k)], 0.6); p.wire([(x - 0.20, y - 0.25, 2.30), (x - 0.24, y - 0.25, 1.35)], 0.45); p.wire([(x + 0.20, y - 0.25, 2.10), (x + 0.25, y - 0.25, 1.25)], 0.45)
    with S.part("bucket and broom", sun=0, line=0.9) as p:
        x, q = 5.62, 3.70
        p.lathe(x, q, [(0.24, 0.0), (0.33, 0.52), (0.35, 0.56)], "hall_teal", 22)
        p.lathe(x, q, [(0.30, 0.50), (0.27, 0.60), (0.12, 0.70)], "wash_foam", 14)
        p.cyl((5.18, BACK - 0.55, 0.30), (5.52, BACK - 0.20, 2.34), 0.032, "wood_top", 8)
        p.box(4.86, 5.46, BACK - 0.68, BACK - 0.44, 0.20, 0.32, "wood"); p.box(4.88, 5.44, BACK - 0.66, BACK - 0.46, 0.0, 0.20, "wash_brush_b", skip="tb")
    with S.part("corner, shadow", sun=0, floor=1, line=0) as p:
        shadow(p, 5.2, 6.05, 3.35, 4.1); shadow(p, 4.75, 5.55, 4.15, 4.6)


def dock():
    """Beside the shutter: the place where the machine stands at night. A flat plate with two hollows for his wheels, and the post that feeds him."""
    x, y = 14.95, BACK - 0.14
    with S.part("dock", sun=0, line=0.9) as p:
        p.box(x - 1.15, x + 1.15, y - 1.10, y, 0, 0.12, "hall_dark", skip="kb")
        for s in (-1, 1):
            u = x + s * 0.66
            p.extrude([(u - 0.40, 0.12), (u + 0.40, 0.12), (u + 0.40, 0.44)] + [(u + 0.30 * math.cos(math.radians(g)), 0.52 + 0.30 * math.sin(math.radians(g))) for g in range(-15, -166, -15)] + [(u - 0.40, 0.44)], "xz", y - 0.60, y - 0.36, "cap_steel")
        p.box(x - 0.17, x + 0.17, y - 0.26, y, 0.12, 1.02, "cap_steel", skip="kb"); p.mark(rounded(x - 0.10, x + 0.10, 0.66, 0.90, 0.04, 3), y - 0.26, "hall_teal", 0.008)
        p.tube(sag_(x + 0.17, 0.80, x + 1.32, 0.62, 0.34, y - 0.10), 0.032, "crt_dark", 8)
    with S.part("dock, shadow", sun=0, floor=1, line=0) as p:
        shadow(p, x - 1.3, x + 1.3, y - 1.35, y)


def spare():
    """A new roll of bristles waits in the corner, and a fire extinguisher hangs beside the dock."""
    with S.part("spare brush", sun=0, line=0.85) as p:
        brush(p, 2.95, 4.15, 0.10, 2.46, 0.40, 8); p.cyl((2.95, 4.15, 0.0), (2.95, 4.15, 2.72), 0.06, "hall_cream", 10); p.lathe(2.95, 4.15, [(0.34, 0.0), (0.34, 0.10)], "hall_dark", 20)
    with S.part("fire extinguisher", sun=0, line=0.85) as p:
        x, y = 13.62, BACK - 0.30
        p.lathe(x, y, [(0.13, 1.30), (0.15, 1.36), (0.15, 1.86), (0.11, 1.98), (0.05, 2.02)], "hall_red", 20); p.cyl((x, y, 2.0), (x, y, 2.12), 0.045, "hall_dark", 10); p.box(x - 0.12, x + 0.05, y - 0.03, y + 0.03, 2.10, 2.15, "hall_dark")
        p.tube(bend([(x + 0.04, y, 2.08), (x + 0.24, y, 2.04), (x + 0.22, y - 0.02, 1.55)], 0.1), 0.022, "crt_dark", 6); p.mark(rect(x - 0.09, x + 0.09, 1.52, 1.72), y - 0.15, "wash_foam", 0.004)
    with S.part("spare brush, shadow", sun=0, floor=1, line=0) as p:
        shadow(p, 2.4, 3.55, 3.7, 4.6)


def life():
    """Bubbles rise out of the foam, water drips from the frame, and the air is full of warm steam."""
    S.mist(2.9, 0.0, 1.5, "wash_foam", 0.30, 4.6, 15.4, seed=4, cut=0.40)
    for x, y in LAMPS:
        S.shine(x, y - 0.5, 4.70, 1.5, "vend_glow", 0.34, flat=0.75)
    for s in (-1, 1):                                                      # its head lamps burn
        S.shine(MID + s * 0.88, NOSE - 0.2, 1.36, 0.85, "vend_glow", 0.42)
    for i, (x, z, r, dx, up, t, rest, start) in enumerate(((8.62, 2.7, 0.10, -0.35, 2.3, 6.0, 2.5, 0.0), (9.55, 0.5, 0.07, 0.30, 2.9, 7.0, 1.6, 2.4), (8.9, 0.4, 0.12, 0.25, 2.1, 6.5, 3.0, 4.2), (11.0, 0.4, 0.08, -0.22, 3.1, 7.5, 2.2, 5.5), (12.7, 0.35, 0.06, 0.40, 2.4, 6.2, 3.4, 1.2))):
        S.figure(f"bubble {i}", "wash_bubble", x, NOSE - 0.95, z - r, 2 * r, {"line": "ink", "light": "wash_day", "mid": "wash_foam"}, goes=(dx, up, t, rest, start), soft=1)
    for i, (x, t, rest, start) in enumerate(((7.28, 0.78, 2.1, 0.0), (8.75, 0.74, 3.3, 1.3), (11.4, 0.74, 2.7, 0.6), (12.72, 0.78, 1.9, 2.0))):
        with S.part(f"drop {i}", sun=0, cast=0, line=0, goes=(0, -4.6, t, rest, start)) as p:
            p.mark([(x - 0.022, 4.78), (x, 4.73), (x + 0.022, 4.78), (x, 4.95)], 2.30, "wash_foam", 0.0)


def sag_(x0, z0, x1, z1, drop, y, n=12):
    """A cable that hangs between two points."""
    return [(x0 + (x1 - x0) * i / n, y, z0 + (z1 - z0) * i / n - drop * math.sin(math.pi * i / n)) for i in range(n + 1)]


def pipes():
    with S.part("pipes", sun=0, line=0.9) as p:
        for q, z, r, m in ((3.75, 5.56, 0.13, "hall_teal"), (4.10, 5.60, 0.08, "hall_cream")):
            p.tube([(-10, q, z), (A - 0.54, q, z)], r, m, 12)
            for x in (3.0, 8.4, 13.8):
                p.cyl((x - 0.06, q, z), (x + 0.06, q, z), r + 0.045, "hall_dark", 12)


GLASS = ((3.55, 7.05), (13.0, 16.45))


def hall():
    shell(); depot(); canal(); yard(); walls(); ceiling(); shutter_wall(); cell(); fan(); tram(); foam(); frame(); left_corner(); dock(); spare(); pipes(); light(); life()


# Lamps light the hall at every hour. So its walls and things have rows of their own that follow the day only a little.
INDOORS = dict(under="wash_under", lab_deep="wash_deep", crt_dark="wash_black", hall_dark="wash_iron", hall_cream="wash_steel", hall_teal="wash_pipe", hall_gold="wash_gold", hall_red="wash_red",
               hall_post="wash_grate", cap_steel="wash_frame", frame="wash_sash", shutter="wash_slats", navy="wash_drain", asphalt="wash_floor")

if __name__ == "__main__":
    S = Place("tramwash", seed=61, palette="station")
    S.material = lambda key, own=S.material: own(INDOORS.get(key, key))
    R = S.rng
    S.wide(28)
    S.dry(-14, 42, 12.0, -9, 5.4)
    S.mirror(-4, 28, 0, 7, deep=2.4, px=40, low=1.5)
    S.says["drops"] = 0
    S.says["soaked"] = 0.85                                                # they wash here at every hour, so the floor is never dry
    hall()
    S.save()
