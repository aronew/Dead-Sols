"""The bottom of the tank house: the hall of the ground floor, with the letter boxes and two bicycles. Here the water tank lies, as it came down
through all the floors. The way out is on the right. REBUILD=1 art/place.sh tank_foot"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
from parts import smooth
from place_kit import Place, bend, rect
from tank_kit import (BACK, BAND, F, HIGH, HOOPS, LIT, R, RIM, STEEL, STEP, WELL, around, cables, cut, decal, drop, glow_air, glow_floor, glow_wall, level, lid, on_the_well, patches, pendant, risers, rivets, room_wall, shadow,
                      side, skin, slanted, staircase, tear)

S = Place("tank_foot", seed=15, palette="station")
S.wide(22)
tear(S.name)
S.mirror(3, 21, -1, 5, WELL)
S.says["still"] = [[-1, 7.4, -9, 6], [14.6, 23, -9, 6]]
WALL = BACK - 0.06
X0, X1, YC, ZC = 2.0, 11.0, 0.80, 0.95                                    # the wreck: from where to where, and its middle line


# ================================================================== ground
def ground():
    with S.part("floor", floor=1, sun=0) as p:
        p.slab([(-0.6, F), (22.6, F), (22.6, BACK), (15.6, BACK), (15.6, WELL), (6.4, WELL), (6.4, BACK), (-0.6, BACK)], 0, 0.17, top="navy_flake", side="navy", lip=RIM, rim="navy")
        for y in (-0.40, 0.75, 2.0, 3.4, 4.9):
            p.wire([(-0.6, y, 0.004), (22.6, y, 0.004)], 0.4)
        for i in range(19):
            x = 0.2 + 1.2 * i
            p.wire([(x, F + 0.13, 0.004), (x, BACK, 0.004)], 0.4)
    with S.part("foundation", sun=0, line=0.8) as p:
        p.mark(rect(-0.6, 22.6, -1.0, -0.17), F, "navy", 0.0)
        p.mark(rect(-0.6, 22.6, -8.0, -1.0), F, "hall_dark", 0.0)
        for z in (-2.6, -4.2, -5.8):
            p.wire([(-0.6, F - 0.008, z), (22.6, F - 0.008, z)], 0.35)
        for k, z in enumerate((-1.0, -2.6, -4.2, -5.8)):
            for x in range(1 + 2 * (k % 2), 23, 4):
                p.wire([(x, F - 0.008, z), (x, F - 0.008, z - 1.6)], 0.35)
    with S.part("under the ceiling, at the thick wall", sun=0, line=0) as p:      # the wall ends a hand below it, and there the sky looked in
        p.poly([(2.262, F - 0.04, 4.885), (2.262, 3.4, 4.885), (2.262, 3.4, 5.0), (2.262, F - 0.04, 5.0)], "hall_dark")
    with S.part("cracks where it came down", sun=0) as p:
        for q in ([(4.6, -0.17), (4.9, -0.42), (4.7, -0.60), (5.1, -0.98)], [(8.4, -0.17), (8.1, -0.36), (8.5, -0.55), (8.3, -0.80)], [(9.7, -0.17), (10.1, -0.40), (9.9, -0.62)]):
            p.wire([(x, F - 0.008, z) for x, z in q], 0.6)
    with S.part("red line", sun=0, floor=1, line=0) as p:
        p.poly([(11.35, -1.12, 0.012), (22.6, -1.12, 0.012), (22.6, -0.66, 0.012), (11.6, -0.66, 0.012)], "hall_red")


# ================================================================== the wreck
def spot(u, a, r=R):
    """A point of the wreck: u along it, a from its crest over the front. On top it is pressed flat, there one can stand."""
    return X0 + u, YC - r * math.sin(a), min(ZC + r * math.cos(a), 3.0)


FLAT = math.acos((3.0 - ZC) / R)                                          # so far from its crest it is pressed flat
DOWN = 2.03                                                               # here it meets the floor
front = lambda q: [(u, math.acos((z - ZC) / R)) for u, z in q]                # a shape on its front, given as it is seen: u along it, z its height
# where it has burst, from the left end over the top and back, and the sheet that has bent outwards there: (left foot, tip, right foot)
BURST = [(6.95, 1.92), (7.16, 2.02), (7.34, 2.28), (7.74, 2.20), (8.06, 2.40), (8.34, 2.14), (8.68, 2.08), (8.48, 1.86), (8.34, 1.58), (8.02, 1.56), (7.66, 1.52), (7.40, 1.70), (7.22, 1.74)]
SHEET = [((7.16, 2.02), (6.98, 2.34), (7.34, 2.28)), ((7.34, 2.28), (7.52, 2.62), (7.74, 2.20)), ((8.06, 2.40), (8.44, 2.60), (8.34, 2.14)), ((8.48, 1.86), (8.66, 1.44), (8.34, 1.58))]
CREASE = smooth([(2.40, 1.04), (2.72, 0.80), (3.22, 0.68), (3.74, 0.77), (4.10, 1.02)], 5)                # the upper edge of a dent
DENT = CREASE + smooth([(4.10, 1.02), (3.72, 0.93), (3.22, 0.87), (2.76, 0.95), (2.40, 1.04)], 5)[1:-1]


BORE, HEAD = R - 0.13, 2.86                                                # its inside: a little smaller all round, and flat on top as well
WET = 0.40                                                                 # so high the water still stands in it
bore = lambda u, a: (X0 + u, YC - BORE * math.sin(a), min(ZC + BORE * math.cos(a), HEAD))
OUT, IN = math.acos(-ZC / (R + 0.035)), math.acos(-ZC / BORE)              # here its outside and its inside meet the floor
# what is left of the plate that closed this end: torn off low, and in the dip the water runs over it. (y, height)
TORN = [[(2.60, 0.62), (2.18, 0.74), (1.96, 0.56), (1.50, 0.66), (1.20, 0.50), (0.88, 0.60), (0.63, 0.40)], [(-0.36, 0.40), (-0.54, 0.54), (-0.80, 0.46), (-1.00, 0.66)]]


def facing(p, pts, faces, way, mat):
    """Faces that share their corners, so that no line is drawn where they meet. way: where they look, whatever the order of their corners."""
    q, i = [Vector(v) for v in pts], p.pts(pts)
    for f in faces:
        a = q[f[0]]
        n = sum(((q[b] - a).cross(q[c] - a) for b, c in zip(f[1:], f[2:])), Vector((0, 0, 0)))
        if n.length > 1e-9:
            p.face([i[k] for k in (f if n.dot(Vector(way)) > 0 else f[::-1])], mat)
    return i


def upright(p, pts, x, mat):
    """A face across the wreck that looks out of its open end, of any outline. pts: (y, height)"""
    facing(p, [(x, *q) for q in pts], [list(t) for t in tessellate_polygon([[Vector((*q, 0)) for q in pts]])], (1, 0, 0), mat)


def inside():
    """Seen through its open end: it is dark in there, only the first bit gets light, and water still stands in it."""
    n = 40
    turn = [IN - 2 * IN * i / n for i in range(n + 1)]                     # from the floor in front over the top to the floor at the back
    till = lambda a: 8.74 - 0.30 * max(0.0, -a - 0.4)                      # so far the light reaches in: further down than up, a hard edge
    # All of it is floor=2: it stands behind her, or what of it lies before her line would cover what of it lies behind.
    with S.part("wreck, inside", sun=0, line=0, floor=2) as p:
        for a, b in zip(turn, turn[1:]):
            _, y, z = bore(0, (a + b) / 2)
            for q, m in (([bore(5.0, b), bore(till(b), b), bore(till(a), a), bore(5.0, a)], "neon_box"), ([bore(till(b), b), bore(9.0, b), bore(9.0, a), bore(till(a), a)], BAND)):
                facing(p, q, ([0, 1, 2], [0, 2, 3]), (0, YC - y, ZC - z), m)      # the edge of the light runs askew, so the four corners do not lie in one plane
        facing(p, [bore(5.0, a) for a in turn], [list(range(n + 1))], (1, 0, 0), "neon_box")
    w = math.sqrt(BORE * BORE - (ZC - WET) ** 2)
    with S.part("water in the wreck", sun=0, line=0, floor=2) as p:
        level(p, rect(X0 + 5.0, X1 + 0.02, YC - w, YC + w), WET, "navy")
    with S.part("water in the wreck, its shine", sun=0, line=0, floor=2) as p:
        for x0, x1, y, h in ((X1 - 1.55, X1 - 0.10, 1.90, 0.11), (X1 - 2.20, X1 - 0.70, 1.12, 0.09), (X1 - 0.95, X1, 0.62, 0.10)):
            level(p, [(x0, y), ((x0 + x1) / 2, y - h / 2), (x1, y), ((x0 + x1) / 2, y + h / 2)], WET + 0.006, "fall_shade")
        level(p, [(X1 - 0.75, 0.10), (X1 + 0.02, -0.36), (X1 + 0.02, 0.63)], WET + 0.007, "fall_shade")      # here it begins to run
    with S.part("wreck, the edge of its open end", sun=0, floor=2) as p:   # the cut through its steel, all the way round: a pale rim between two clean lines
        t = [1 - 2 * i / n for i in range(n + 1)]
        v = facing(p, [spot(9.0, k * OUT, R + 0.035) for k in t] + [bore(9.0, k * IN) for k in t], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)], (1, 0, 0), STEEL)
        for i in range(n):                                                 # in front the band has its line there already
            if t[i + 1] * OUT > FLAT + 0.09:
                p.wires.append((v[i], v[i + 1], 0.001))
    with S.part("wreck, the torn plate", sun=0, floor=2, line=0) as p:      # in two pieces, the water comes out between them
        foot = [(YC - BORE * math.sin(a), max(0.0, ZC + BORE * math.cos(a))) for a in (IN, IN - 0.10, IN - 0.20, IN - 0.28)]
        back = [(2 * YC - y, z) for y, z in foot]
        x, (far, near) = X1 - 0.01, TORN
        upright(p, foot + near[::-1] + [(-0.28, 0.36), (-0.40, 0.20), (-0.54, 0.0)], x, BAND)
        upright(p, back + far + [(0.55, 0.36), (0.62, 0.20), (0.77, 0.0)], x, BAND)
    with S.part("wreck, the edge of the torn plate", sun=0, floor=2) as p:  # drawn by hand, only where one sees it: under the water it would shine through
        for q in (near, far):
            p.wire([(x + 0.004, y, z) for y, z in q], 1.0)
        p.wire([(X0 + 5.0, YC + w - 0.01, WET), (X1 - 0.6, YC + w - 0.01, WET)], 0.6)
    with S.part("spill", sun=0, floor=2, line=0) as p:                     # a thin sheet of water over its edge
        upright(p, [(-0.36, 0.40), (0.63, 0.41), (0.70, 0.22), (0.86, 0.0), (-0.62, 0.0), (-0.44, 0.20)], X1 + 0.02, "fall")
        for a, b, c, d in ((-0.12, -0.05, -0.28, -0.16), (0.34, 0.40, 0.44, 0.54)):
            upright(p, [(a, 0.40), (b, 0.40), (d, 0.0), (c, 0.0)], X1 + 0.03, "fall_shade")
    with S.part("spill on the floor", sun=0, floor=1, line=0) as p:
        level(p, smooth([(X1, -0.70), (X1 + 0.34, -0.62), (X1 + 0.52, 0.02), (X1 + 0.40, 0.78), (X1, 0.94)], 4), 0.016, "fall")


def wreck():
    with S.part("shadow of the wreck", sun=0, floor=1, line=0) as p:
        level(p, [(1.0, F + 0.14), (11.0, F + 0.14), (11.7, -0.5), (11.9, 1.4), (11.4, 3.4), (1.0, 3.9)], 0.009, "hall_shade")
    inside()
    with S.part("wreck", sun=0) as p:
        skin(p, spot, [1.5 * i for i in range(7)], FLAT, DOWN, STEEL, 30)
        p.wire([spot(0.206, FLAT + (DOWN - FLAT) * i / 30, R + 0.003) for i in range(31)], 1.0)      # here it lies against the thick wall
    with S.part("wreck, its crest", sun=0, floor=1) as p:                  # one can stand on it
        y0, y1 = YC - R * math.sin(FLAT), YC + R * math.sin(FLAT)
        p.wire([(X0 + 0.206, y0, 3.003), (X0 + 0.206, 0, 3.003), (X0 + 0.256, 0, 3.003), (X0 + 0.256, y1, 3.003)], 1.0)
        p.poly([(X0, y0, 3.0), (X1, y0, 3.0), (X1, y1, 3.0), (X0, y1, 3.0)], STEEL)
    with S.part("wreck, bands", sun=0) as p:
        for u in HOOPS[1:-1]:
            skin(p, spot, [u - 0.13, u + 0.13], FLAT + 0.09, DOWN, BAND, 30, R + 0.035)
        skin(p, spot, [8.74, 9.0], FLAT + 0.09, DOWN, BAND, 30, R + 0.035)
    with S.part("wreck, the light along its crest", sun=0, line=0.8) as p:      # half as wide as the rim of a floor: it is a thing that lies about
        decal(p, spot, [(0.0, FLAT - 0.004), (9.0, FLAT - 0.004), (9.0, FLAT + 0.034), (0.0, FLAT + 0.034)], RIM, 0.045)
    with S.part("wreck, the painted drop", sun=0, line=0) as p:
        decal(p, spot, drop(5.62, 1.02, 1.62), "navy", 0.03)
    with S.part("wreck, seams", sun=0) as p:
        rows = (1.62, 0.74, 1.62, 0.52)
        for u0, u1, a in zip(HOOPS, HOOPS[1:], rows):
            around(p, spot, [(u0 + 0.13, a), (u1 - 0.13 if u1 < 9 else 8.74, a)], 0.55)
    with S.part("wreck, rivets", sun=0, line=0) as p:
        dots = [(u + s * 0.24, a) for u in HOOPS[1:] for s in (-1, 1) if u + s * 0.24 < 9 for a in [FLAT + 0.18 + 0.155 * j for j in range(10)]]
        dots += [(u0 + 0.40 + 0.29 * j, a + 0.055) for u0, a in zip(HOOPS, rows) for j in range(6)]
        rivets(p, spot, dots, BAND)
    with S.part("wreck, its shady side", sun=0, line=0) as p:
        decal(p, spot, [(0.0, 1.30), (1.6, 1.24), (2.3, 1.36), (4.4, 1.30), (4.6, 1.22), (6.6, 1.27), (9.0, 1.22), (9.0, DOWN), (0.0, DOWN)], "hall_shade", 0.060)
        decal(p, spot, DENT, "hall_shade", 0.060)
    with S.part("wreck, a dent", sun=0) as p:
        around(p, spot, CREASE, 0.8, 0.066)
    for i, way in enumerate((1, -1)):                                     # the light out of the hole lies on it, from the same side both ways round
        with S.part(f"daylight on the wreck, {i + 1}", sun=0, line=0, when=i + 1) as p:
            q = [(5.75, FLAT + 0.08), (7.90, FLAT + 0.08), (6.70, 1.22), (4.55, 1.22)] if way > 0 else [(4.60, FLAT + 0.08), (6.75, FLAT + 0.08), (7.90, 1.22), (5.75, 1.25)]
            decal(p, spot, q, "tank_day", 0.068)
    with S.part("wreck, where it has burst", sun=0, line=0) as p:
        decal(p, spot, front(BURST), "neon_box", 0.080)
    with S.part("wreck, where it has burst, its edge", sun=0) as p:        # but not where the water runs over it
        around(p, spot, front([(7.47, 1.65)] + BURST[11:] + BURST[:9] + [(8.25, 1.574)]), 1.0, 0.085)
    with S.part("wreck, the sheet bent outwards", sun=0) as p:
        for q in SHEET:
            decal(p, spot, front(q), STEEL, 0.092)
            around(p, spot, front(q + q[:1]), 0.9, 0.098)
    with S.part("wreck, the sheet bent outwards, its shade", sun=0, line=0) as p:   # over the burst it looks down
        for a, b, c in SHEET[:3]:
            decal(p, spot, front([a, b, ((b[0] + 2 * c[0]) / 3, (b[1] + 2 * c[1]) / 3), c]), "hall_shade", 0.095)


def rubble():
    """What came down with the tank lies on it, up to the floor above: a stump of wall, a piece of floor that leans on it, and loose bricks. Nobody gets in there."""
    r, y0, y1 = random.Random(5), F + 0.12, 1.5
    stump = [(1.4, 3.0), (5.10, 3.0), (5.10, 3.25), (5.35, 3.25), (5.35, 3.75), (5.10, 3.75), (5.10, 4.0), (4.85, 4.0), (4.85, 4.5), (5.10, 4.5), (5.10, 4.75), (4.60, 4.75), (4.60, 4.99), (1.4, 4.99)]
    with S.part("rubble, a stump of wall", sun=0) as p:
        p.extrude(stump, "xz", y0 + 0.45, y1, "brick", side="brick_flake", back=False)
        for k in range(1, 8):                                              # its courses, and in some of them the bricks
            z = 3.0 + 0.25 * k
            b = min(x for (x, z0), (_, z1) in zip(stump[1:-2], stump[2:-1]) if min(z0, z1) - 0.01 <= z <= max(z0, z1) + 0.01)
            p.wire([(1.4, y0 + 0.442, z), (b - 0.03, y0 + 0.442, z)], 0.35)
            for i in range(8):
                x = 1.75 + 0.5 * i + 0.25 * (k % 2)
                if x < b - 0.15 and r.random() < 0.62:
                    p.wire([(x, y0 + 0.442, z - 0.25), (x, y0 + 0.442, z)], 0.35)
        p.extrude([(1.4, 3.0), (3.55, 3.0), (3.35, 3.7), (3.62, 4.25), (3.30, 4.99), (1.4, 4.99)], "xz", y0 + 0.40, y0 + 0.45, "plaster", side="bone", back=False)      # plaster still sticks to it
    with S.part("rubble, a piece of floor", sun=0) as p:                    # it stands on its broken end and leans against the wall and the floor above
        q = [(5.62, 3.02), (6.02, 3.02), (7.42, 4.62), (7.36, 4.99), (6.98, 4.99), (6.62, 4.72), (6.40, 4.36)]
        p.extrude(q, "xz", y0, 1.1, "navy", side="stone_flake", back=False)
        p.extrude([(6.02, 3.02), (6.30, 3.02), (7.62, 4.52), (7.42, 4.62)], "xz", y0 + 0.02, 1.08, "stone_flake", back=False)
    bricks = [(5.55, 3.0, 4, -0.02), (6.55, 3.0, -8, -0.10), (7.12, 3.0, 12, 0.02), (6.84, 3.25, 5, -0.04), (7.62, 3.0, -28, -0.06), (6.02, 3.62, 40, 0.10)]
    with S.part("rubble, loose bricks", sun=0) as p:
        for x, z, turn, back in bricks:
            c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
            foot = min(a * s + b * c for a in (-0.25, 0.25) for b in (0, 0.24))
            p.extrude([(x + a * c - b * s, z + a * s + b * c - foot) for a, b in ((-0.25, 0), (0.25, 0), (0.25, 0.24), (-0.25, 0.24))], "xz", y0 - 0.02 + back, y0 + 0.34 + back, "brick", side="brick_flake", back=False)
    with S.part("rubble, a bar", sun=0) as p:
        p.tube(bend([(7.20, y0 + 0.5, 4.50), (7.62, y0 + 0.5, 4.42), (7.86, y0 + 0.5, 4.12)], 0.12, 4), 0.036, "seat_out", 6)


def torrent():
    """What is still in it runs out where it has burst, over the lower edge and down on the floor."""
    left = smooth([(7.56, 1.78), (7.50, 1.48), (7.45, ZC), (7.37, 0.42), (7.18, 0.02)], 6)
    right = smooth([(8.16, 1.78), (8.23, 1.48), (8.29, ZC), (8.38, 0.42), (8.60, 0.02)], 6)
    top = smooth([(7.56, 1.78), (7.72, 1.89), (8.00, 1.88), (8.16, 1.78)], 4)
    shapes = [(top + right[1:] + left[:0:-1], "fall", 0.11)]
    for k, w in ((0.22, 0.035), (0.58, 0.05), (0.80, 0.03)):
        m = [(l[0] + (r[0] - l[0]) * k, l[1]) for l, r in zip(left, right)]
        shapes.append(([(u + w / 2, z) for u, z in m] + [(u - w / 2, z) for u, z in m[::-1]], "fall_shade", 0.12))
    with S.part("water out of the wreck", sun=0, line=0) as p:
        for q, mat, lift in shapes:                                        # round the tank down to its middle, and from there straight down
            decal(p, spot, front(cut(q, -99, 99, ZC, 99)), mat, lift)
            p.mark([(X0 + u, z) for u, z in cut(q, -99, 99, 0, ZC)], YC - R - lift, mat, 0.0)
    with S.part("puddle", sun=0, floor=1, line=0.6) as p:
        out = smooth([(9.0, F + 0.14), (9.2, -1.20), (10.9, -1.05), (X1 + 0.02, -0.8), (X1 + 0.02, 1.0), (11.3, 1.8), (12.3, 2.7), (14.0, 3.0), (15.3, 2.4), (16.0, 1.4), (15.4, 0.35), (16.2, -0.45), (15.6, -1.12), (15.0, F + 0.14)], 5)
        level(p, out, 0.006, "floor")


# ================================================================== its red roof
def cone():
    """The red lid of the tank. It has come down behind the wreck and sits askew, with a deep fold in its front."""
    turn = Matrix.Translation((12.85, 4.60, 0.82)) @ Matrix.Rotation(math.radians(12), 4, "Y") @ Matrix.Rotation(math.radians(9), 4, "X")
    with S.part("shadow of the red roof", sun=0, floor=1, line=0) as p:
        level(p, [(12.8 + 2.5 * math.cos(math.tau * i / 24), 4.4 + 2.1 * math.sin(math.tau * i / 24)) for i in range(24)], 0.010, "hall_shade")
    with S.part("red roof", sun=0) as p:
        lid(p, lambda *q: tuple(turn @ Vector(q)), 12, 9)


# ================================================================== the hall
def hall():
    """Dark tiles up to the shoulder, plaster above. On the left everything stands behind the wreck."""
    staircase(S, "plaster", "plaster", foot=0.0); risers(S, 0)
    for way in (1, -1):
        room_wall(S, way, "plaster", "navy_edge", 3.10, "hall_cream", flaps=((4.45, 0.8),))
    lit, x0 = LIT
    patches(S, "shade on the wall of the staircase", lambda way: [c for k in range(-2, 3) for c in on_the_well(slanted(x0 + k * STEP + lit, STEP - lit, 0.0, HIGH))], WELL, "hall_shade", 0.02)
    patches(S, "daylight on the wall of the staircase", lambda way: [c for k in range(-2, 3) for c in on_the_well(slanted(x0 + k * STEP, lit, 0.0, HIGH))], WELL)
    cables(S, ((1, 3.5, 1.7, 1.30), (-1, 3.7, 2.2, 1.45)))


def letters():
    """The letter boxes of the whole house, with the lamp over them. Some are still full."""
    x0, z0, w, h = 15.05, 1.78, 0.56, 0.46
    with S.part("letter boxes", sun=0) as p:
        y = WALL - 0.32
        p.box(x0 - 0.08, x0 + 6 * w + 0.08, y, WALL, z0 - 0.08, z0 + 4 * h + 0.08, "hall_cab", skip="k")
        for r in range(4):
            for c in range(6):
                a, b = x0 + w * c, z0 + h * r
                if (r, c) in ((2, 1), (0, 4)):                             # open
                    p.mark(rect(a + 0.04, a + w - 0.04, b + 0.04, b + h - 0.04), y, "hall_dark", 0.006)
                    p.extrude([(a + 0.04, y), (a - 0.10, y - 0.40), (a - 0.07, y - 0.41), (a + 0.07, y)], "xy", b + 0.04, b + h - 0.04, "hall_cab")
                    continue
                p.box(a + 0.035, a + w - 0.035, y - 0.03, y, b + 0.035, b + h - 0.035, "hall_cab", skip="k")
                p.mark(rect(a + 0.13, a + w - 0.13, b + 0.28, b + 0.34), y - 0.03, "hall_dark", 0.006)
        for a, b, m in ((x0 + 3 * w + 0.16, z0 + h * 3 + 0.28, "hall_cream"), (x0 + 5 * w + 0.15, z0 + h + 0.28, "hall_cream"), (x0 + 0.17, z0 + 0.28, "hall_cream")):
            p.mark([(a, b), (a + 0.24, b + 0.02), (a + 0.27, b + 0.30), (a + 0.03, b + 0.28)], y - 0.05, m)
    with S.part("lamp of the hall", sun=0) as p:
        pendant(p, 16.75, 3.4, 4.28, 0.5, "hall_teal")
    with S.part("lamp of the hall, light on the wall", sun=0, line=0) as p:
        glow_wall(p, 16.75, WALL, 0, 4.72, 2.35, 15.0, 20.5)
    with S.part("lamp of the hall, light on the floor", sun=0, line=0, floor=1) as p:
        glow_floor(p, 17.0, 2.2, 0, 2.6, 1.9)
    with S.part("lamp of the hall, light in the air", sun=0, line=0) as p:
        glow_air(p, 16.75, 3.9, 4.26, 0, 0.9, 4.2)


def bicycle(p, x, y, mat, way=1, k=1.0):
    """x: the middle between its wheels. way: 1 when it points to the right."""
    q = lambda a, b, c=0.0: (x + a * k * way, y + c, b * k)
    r, n = 0.40, 26
    for a in (-0.62, 0.62):
        ring = [q(a + (r - 0.03) * math.cos(math.tau * i / n), r + (r - 0.03) * math.sin(math.tau * i / n)) for i in range(n + 1)]
        p.tube(ring, 0.040 * k, "frame", 6, caps=False)
        for i in range(7):
            t = math.pi * i / 7 + 0.2
            p.wire([q(a + (r - 0.06) * math.cos(t), r + (r - 0.06) * math.sin(t)), q(a - (r - 0.06) * math.cos(t), r - (r - 0.06) * math.sin(t))], 0.3)
        p.cyl(q(a, r, -0.06), q(a, r, 0.06), 0.05 * k, "unit", 8)
    crank, seat, head, neck, hub, fork = (-0.10, 0.40), (-0.28, 0.98), (0.38, 0.98), (0.43, 0.82), (-0.62, r), (0.62, r)
    for a, b, w in ((crank, seat, 0.042), (crank, neck, 0.046), ((-0.25, 0.90), head, 0.042), (hub, crank, 0.032), (hub, (-0.25, 0.90), 0.030), ((0.34, 1.08), fork, 0.038)):
        p.tube([q(*a), q(*b)], w * k, mat, 7)
    p.tube(bend([q(0.33, 1.10), q(0.30, 1.22), q(0.50, 1.26), q(0.62, 1.16)], 0.06, 4), 0.026 * k, "unit", 6)
    p.extrude([q(-0.46, 1.00)[::2], q(-0.12, 0.99)[::2], q(-0.10, 1.05)[::2], q(-0.46, 1.09)[::2]], "xz", y - 0.07, y + 0.07, "frame")
    p.cyl(q(-0.10, 0.40, -0.09), q(-0.10, 0.40, -0.05), 0.12 * k, "unit", 12)
    p.tube([q(-0.10, 0.40, -0.1), q(0.03, 0.24, -0.1)], 0.02 * k, "frame", 5)
    for a in (-0.62, 0.62):                                               # mudguards
        g = [q(a + (r + 0.045) * math.cos(math.radians(t)), r + (r + 0.045) * math.sin(math.radians(t))) for t in range(20, 175, 12)]
        p.tube(g, 0.022 * k, mat, 5)


def bicycles():
    with S.part("shadows of the bicycles", sun=0, floor=1, line=0) as p:
        shadow(p, 15.1, 18.9, 3.7, 4.7)
    with S.part("bicycle at the back", sun=0, line=0.8) as p:
        bicycle(p, 16.20, 4.45, "hall_cream", 1, 1.08)
    with S.part("bicycle in front", sun=0, line=0.8) as p:
        bicycle(p, 17.55, 4.05, "hall_teal", -1, 1.08)


def light():
    """From the street a hard strip of light comes in over the floor, and out of the hole daylight falls on the puddle."""
    with S.part("light from the street", sun=0, line=0, floor=1) as p:
        level(p, [(16.9, F + 0.13), (22.6, F + 0.13), (22.6, 2.6), (19.4, 2.6)], 0.014, "tank_day"); level(p, [(16.9, F + 0.13), (22.6, F + 0.13), (22.6, 2.6), (19.4, 2.6)], 0.016, "hall_pool")
    for i, way in enumerate((1, -1)):
        with S.part(f"daylight on the floor, {i + 1}", sun=0, line=0, floor=1, when=i + 1) as p:
            level(p, side(way, [(9.6, 3.0), (13.2, 3.0), (12.0, F + 0.13), (7.9, F + 0.13)]), 0.013, "tank_day")


ground(); hall(); letters(); bicycles(); cone(); wreck(); rubble(); torrent(); light()

if __name__ == "__main__":
    S.save()
