"""The white towers: a clean hazy day high above the city. A white deck, a dark glass lobby under a great round roof, two leaning towers joined by a
glass tube, and between them a globe of amber light. REBUILD=1 art/place.sh towers

Its grid is game/rooms/towers_01.json (plan.py draws it, plan.md says why). x and height are the cells of the room, height 0 is the first deck.
What belongs to the opening picture is traced: T(x, y, depth) turns a point of that picture (1672 x 941) into the place it has at a depth of our
own choice. Every edge has a depth of its own, so all of it is a true body, and still each thing stands where the picture has it.
"""
import json
import math
import os
import sys

from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import RIM, Place, bend, circle, rect, rounded
from parts import letters, runner, smooth, stroke

S = Place("towers", seed=90, palette="towers")
S.wide(90)
S.mirror(-4, 94, -3, 34, deep=5.0)
S.doors(0, 90, -1)
R = S.rng
C = "towers_"
F = -1.5                                                                   # the front of all floors
EYE = Vector((11.55, -16.0, 3.38))                                         # the eye of the first picture
GAL, BACK, TIP, HALL, LIP, SHOP, APRON, OUT = 13, 21, 20, 22, 19, 7, -2, -1   # the heights of the floors, see plan.md


# ================================================================== tools
def T(x, y, d):
    """A point of the opening picture, in its own pixels, at the depth d."""
    k = (16 + d) / 16
    return (11.55 + (x / 1672 - 0.5) * 23.1 * k, d, 3.38 + (0.5 - y / 941 * 0.76 / 0.87) * 13 * k)


def level(x, y, z):
    """Where the ray through a point of the picture meets the height z."""
    k = (z - 3.38) / ((0.5 - y / 941 * 0.76 / 0.87) * 13)
    return (11.55 + (x / 1672 - 0.5) * 23.1 * k, 16 * k - 16, z)


ROOF = 37.4                                                                # how high the two far towers are


def crown(d, over=0.0):
    """How high a face of a far tower goes at the depth d: seen from the back of the bridge all of them end on one line."""
    return over + (24.4 + (ROOF - 24.4) * (16 + d) / 52 if d < 36 else ROOF)


def Y(z, d):
    """Where in the reference picture the height z is at the depth d."""
    return (0.5 - (z - 3.38) * 16 / (16 + d) / 13) * 941 * 0.87 / 0.76


def lean(E, y):
    """How far to the right a traced edge [(x, y), ...] is at the height y of the picture."""
    if y <= E[0][1]:
        a, b = E[0], E[1]
    elif y >= E[-1][1]:
        a, b = E[-2], E[-1]
    else:
        a, b = next((a, b) for a, b in zip(E, E[1:]) if a[1] <= y <= b[1])
    return a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1])


class Skin:
    """Faces that share their corners, so that only true edges get a line. Every face is turned towards the eye."""

    over = 0.0                                                             # so much higher than the other faces of a far tower this one ends

    def __init__(self, p, eye=EYE):
        self.p, self.pool, self.eye = p, {}, eye

    def at(self, q):
        key = tuple(round(v, 4) for v in q)
        if key not in self.pool:
            self.pool[key] = self.p.pts([q])[0]
        return self.pool[key]

    def face(self, ps, mat, eye=None, soft=False):
        v = [Vector(q) for q in ps]
        n = Vector((0, 0, 0))
        for a, b in zip(v, v[1:] + v[:1]):
            n += a.cross(b)
        i = [self.at(q) for q in ps]
        i = [a for k, a in enumerate(i) if a != i[k - 1]]
        if len(i) > 2:
            self.p.face(i if n.dot(Vector(eye or self.eye) - v[0]) > 0 else i[::-1], mat, soft)

    def strip(self, A, B, da, db, y0, y1, mat, eye=None, cuts=()):
        """The face between two traced edges, A at the depth da and B at the depth db, from the height y0 of the picture down to y1.
        y0 above -200: up to the roof of the far towers, which lies level at the height ROOF."""
        ya, yb = (Y(crown(da, self.over), da), Y(crown(db, self.over), db)) if y0 < -200 else (y0, y0)
        ys = sorted({y for _, y in A + B if max(ya, yb) + 3 < y < y1 - 3} | {y for y in cuts if max(ya, yb) + 3 < y < y1 - 3})
        for (ua, va), (ub, vb) in zip(zip([ya] + ys, ys + [y1]), zip([yb] + ys, ys + [y1])):
            a, b, c, d = T(lean(A, ua), ua, da), T(lean(B, ub), ub, db), T(lean(B, vb), vb, db), T(lean(A, va), va, da)
            if abs(da - db) < 1e-6:
                self.face([a, b, c, d], mat, eye)
            else:
                self.face([a, b, c], mat, eye); self.face([a, c, d], mat, eye)


def seed(p, mat):
    """Lines without a face take the ink of the first face of their part: this one is too small to be seen."""
    p.face(p.pts([(0, 60, -30), (0.01, 60, -30), (0, 60, -29.99)]), mat)


def lines(name, mat, sets, **how):
    """Ink that lies on something. sets: (points, weight)."""
    with S.part(name, cast=0, **how) as p:
        seed(p, mat)
        for pts, w in sets:
            p.wire(pts, w)


def flat(p, ps, mat):
    """A level patch seen from above."""
    a = sum(ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1] for i in range(len(ps)))
    p.poly(ps if a > 0 else ps[::-1], mat)


def roof(p, ps, mat):
    """A level patch seen from below."""
    a = sum(ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1] for i in range(len(ps)))
    p.poly(ps if a < 0 else ps[::-1], mat)


def oval(x, y, r, ry=None, n=96, a0=0.0, a1=360.0):
    q = circle(0, 0, 1, n, a0, a1)
    return [(x + r * a, y + (ry or r) * b) for a, b in q]


def inside(q, hull):
    """What of a convex shape lies inside another one."""
    for (ax, ay), (bx, by) in zip(hull, hull[1:] + hull[:1]):
        side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = side(a), side(b)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def band(p, x, y, r, w, z, mat, n=160, a0=0.0, a1=360.0, up=False):
    """A flat ring at the height z, seen from below, or with up from above."""
    A, B = circle(x, y, r + w / 2, n, a0, a1), circle(x, y, r - w / 2, n, a0, a1)
    m = len(A)
    for i in range(m if a1 - a0 >= 360 else m - 1):
        j = (i + 1) % m
        (flat if up else roof)(p, [(*A[i], z), (*A[j], z), (*B[j], z), (*B[i], z)], mat)


def on_round(px, cx, cy, r):
    """The angle at which the ray through the column px of the picture first meets an upright cylinder."""
    s = (px / 1672 - 0.5) * 23.1 / 16                                      # x = 11.55 + s * (y + 16)
    A, B, D = s * s + 1, 2 * (s * (11.55 - cx) - (16 + cy)), (11.55 - cx) ** 2 + (16 + cy) ** 2 - r * r
    q = B * B - 4 * A * D
    u = (-B - math.sqrt(max(q, 0))) / (2 * A)
    return math.degrees(math.atan2(u - 16 - cy, 11.55 + s * u - cx))


def lamp(p, x, y, z, w=0.40, h=0.165):
    """The amber lamp of the way: a low brass box with light in its front and on its lid."""
    p.box(x - w / 2, x + w / 2, y, y + 0.06, z, z + h, C + "brass")
    p.box(x - w / 2 + 0.02, x + w / 2 - 0.02, y - 0.006, y, z + 0.02, z + h - 0.02, C + "amber", skip="k")
    p.box(x - w / 2 + 0.05, x + w / 2 - 0.05, y - 0.012, y, z + 0.05, z + h - 0.045, C + "flame_c", skip="k")


# ================================================================== the deck of the opening
A0, A1, B0, B1 = 17.58, 18.30, 18.80, 20.10                                # the small joint: its left edge in front and at the back, its right edge
DECK = 3.4                                                                 # how deep the first deck is
STEP = lambda y: -0.28 + T(0, y, -1.35)[2]                                 # heights below the deck, taken from the picture


PX, PY = -2.35, -1.62                                                      # the middle of the round pool


ROW = 0.75                                                                  # behind this joint the slabs are polished: there the deck is open, and one sees a wall that hangs under
                                                                           # it and shows what stands at its back edge, upside down. So it never leans, wherever the eye is


def polished(name, x0, x1, y, mat, lamps, bands, z=0.0, low=1.3):
    """The hanging wall behind a row of polished slabs. bands: (from, to, how deep, material); lamps: their places."""
    with S.part(name, sun=0, cast=0, line=0) as p:
        p.poly([(x0, y, z - low), (x1, y, z - low), (x1, y, z - 0.002), (x0, y, z - 0.002)], mat)
    def patch(p, a, b, k, deep, m):
        p.poly([(a, k, z - min(low, deep)), (b, k, z - min(low, deep)), (b, k, z - 0.004), (a, k, z - 0.004)], C + m)
    with S.part(name + ", what it shows", sun=0, cast=0, line=0) as p:
        for i, (a, b, deep, m) in enumerate(bands):
            patch(p, a, b, y - 0.004 - i / 1e4, deep, m)
        for x in lamps:
            for i, (w, deep) in enumerate(((0.20, 0.15), (0.20, 0.20), (0.195, 0.27), (0.19, 0.35), (0.18, 0.45))):
                patch(p, x - w, x + w, y - 0.012 - i / 1e3, deep, "glow")


def decks():
    how = dict(rim=C + "deck", foot=C + "grey")
    b = RIM
    xr = lambda y: A0 + (A1 - A0) * (y - F) / (DECK - F)                    # its right edge
    u = lambda x, y: x + (A1 - A0) / (DECK - F) * (y - F) * min(1, max(0, (x - 9) / 9))        # the slabs lean a little with the joint
    behind = [(xr(ROW) - b, ROW), (A1 - b, DECK - b), (-34, DECK - b), (-34, DECK - 0.18), (u(16.35, DECK), DECK - 0.18), (u(16.35, ROW), ROW)]
    with S.part("deck, top", floor=1, when=2, line=0.32) as p:
        flat(p, [(*v, 0.0) for v in [(A0 + 0.02 - b, F + b)] + behind + [(-34, ROW), (-34, F + b)]], C + "deck")
    with S.part("deck", floor=1, when=2) as p:
        sk = Skin(p, (12, -30, 20)); m = A0 + 0.02 - b
        sk.face([(-34, F, -b), (A0, F, -b), (m, F + b, 0), (-34, F + b, 0)], C + "edge"); sk.face([(A0, F, -b), (A1, DECK, -b), (A1 - b, DECK - b, 0), (m, F + b, 0)], C + "deck", eye=(60, -20, 9))
        sk.face([(-34, F, -0.5), (A0, F, -0.5), (A0, F, -b), (-34, F, -b)], C + "front"); sk.face([(A0, F, -0.5), (A1, DECK, -0.5), (A1, DECK, -b), (A0, F, -b)], C + "front", eye=(60, -20, 9))
        roof(p, [(-34, F, -0.5), (A0, F, -0.5), (A1, DECK, -0.5), (-34, DECK, -0.5)], C + "grey")
    t0, t1 = (math.asin((y - PY) / 2.61) for y in (F + b, F))
    e = lambda t: (PX + 6.84 * math.cos(t), PY + 2.61 * math.sin(t))
    q = [e(t0 + (math.pi - 2 * t0) * i / 80) for i in range(81)]
    with S.part("deck round the pool, top", floor=1, when=1, line=0.32) as p:    # the same slab, cut out where the pool lies in it
        t = math.asin((ROW - PY) / 2.61); right, left = [[v for v in q if v[1] < ROW and (v[0] > PX) == way] for way in (True, False)]
        flat(p, [(*v, 0.0) for v in [(A0 + 0.02 - b, F + b)] + behind + [e(t)] + right[::-1]], C + "deck")
        flat(p, [(*v, 0.0) for v in [(-34, F + b)] + left[::-1] + [e(math.pi - t), (-34, ROW)]], C + "deck")
    with S.part("deck round the pool", floor=1, when=1) as p:
        sk = Skin(p, (12, -30, 20)); x0, x1, m = e(t1)[0], e(t0)[0], A0 + 0.02 - b
        sk.face([(x0, F, -b), (A0, F, -b), (m, F + b, 0), (x1, F + b, 0)], C + "edge"); sk.face([(A0, F, -b), (A1, DECK, -b), (A1 - b, DECK - b, 0), (m, F + b, 0)], C + "deck", eye=(60, -20, 9))
        sk.face([(x0 - 0.03, F, -0.5), (A0, F, -0.5), (A0, F, -b), (x0 - 0.03, F, -b)], C + "front"); sk.face([(A0, F, -0.5), (A1, DECK, -0.5), (A1, DECK, -b), (A0, F, -b)], C + "front", eye=(60, -20, 9))
        roof(p, [(x0, F, -0.5), (A0, F, -0.5), (A1, DECK, -0.5), (x0, DECK, -0.5)], C + "grey")
    polished("polished row", -34, 17.9, DECK - 0.11, C + "deck", (8.98, 15.70),
             ((-34, 1.78, 1.3, "deck_m"), (-8.6, 1.70, 0.30, "deck_n"), (-7.3, -5.6, 1.3, "deck_m"), (-2.12, -0.08, 1.3, "deck_w"), (-1.12, -1.06, 0.6, "deck_m"), (4.9, 6.5, 1.3, "deck_l"), (12.9, 13.6, 1.3, "deck_l")))
    c, k = B0 + 0.0, (B1 - B0) / (3.6 - F)
    xl = lambda y: B0 + k * (y - F)                                         # the left edge of the second deck
    w = lambda x, y: x + k * (y - F) * max(0, 1 - (x - 19) / 16)
    with S.part("deck b, top", floor=1, line=0.32) as p:
        r, h = ROW, 3.6
        flat(p, [(*v, 0.0) for v in [(B0 + b * 0.9, F + b), (38, F + b), (38, h - b), (B1 + b, h - b), (xl(r) + b, r), (w(20.4, r), r), (w(20.4, h), h - 0.18), (w(27.3, h), h - 0.18), (w(27.3, r), r), (xl(r) + b + 0.001, r - 0.001)]], C + "deck_b")
    with S.part("deck b", floor=1) as p:
        sk = Skin(p, (12, -30, 20)); h = 3.6
        sk.face([(B0, F, -b), (38, F, -b), (38, F + b, 0), (B0 + b * 0.9, F + b, 0)], C + "edge"); sk.face([(B0, F, -b), (B0 + b * 0.9, F + b, 0), (B1 + b, h - b, 0), (B1, h, -b)], C + "navy", eye=(0, -20, 9))
        sk.face([(B0, F, -0.95), (38, F, -0.95), (38, F, -b), (B0, F, -b)], C + "navy"); sk.face([(B0, F, -0.95), (B0, F, -b), (B1, h, -b), (B1, h, -0.95)], C + "navy", eye=(0, -20, 9))
        roof(p, [(B0, F, -0.95), (38, F, -0.95), (38, h, -0.95), (B1, h, -0.95)], C + "navy")
    polished("polished row b", 20.6, 29.5, 3.6 - 0.11, C + "deck_b", (22.45, 27.2), ((22.0, 27.95, 0.27, "deck_bm"), (23.9, 25.5, 1.3, "deck_bl")))
    with S.part("front of the deck", floor=1, cast=0, line=0) as p:          # the worn edge is narrow: under it the front begins at once
        p.box(PX + 6.84, A0 - 0.01, F - 0.004, F, -0.13, -0.066, C + "front", skip="k"); p.box(B0 + 0.01, 38, F - 0.004, F, -0.13, -0.066, C + "navy", skip="k")
    with S.part("front of the deck, left end", floor=1, when=2, cast=0, line=0) as p:
        p.box(-34, PX + 6.84, F - 0.004, F, -0.13, -0.066, C + "front", skip="k")
    with S.part("joint", floor=1, sun=0) as p:
        p.box(A0 - 0.4, B1 + 0.2, F + 0.12, 3.5, -14, -1, C + "teal", top=C + "steel_c", skip="b")
    q = [([(x, F + 0.12, 0.004), (u(x, DECK), DECK - 0.1, 0.004)], 0.62) for x in (7.75, 14.04, 16.35)]
    q += [([(x, F - 0.008, -0.01), (x, F - 0.008, -0.49)], 0.62) for x in (5.35, 7.75, 10.3, 11.73, 14.04, 15.55, 16.35)]
    lines("joints", C + "front", q, floor=1)
    lines("joints of the first slabs", C + "front", [([(x, F + 0.12, 0.004), (x, DECK - 0.1, 0.004)], 0.62) for x in (-10.4, -4.2, 1.7)], floor=1, when=2)
    q = [([(x, F + 0.12, 0.004), (w(x, 3.5), 3.5, 0.004)], 0.55) for x in (20.4, 23.85, 27.3, 31.8, 36.3)] + [([(x, F - 0.008, -0.01), (x, F - 0.008, -0.94)], 0.5) for x in (23.6, 28.4, 33.2)]
    q += [([(27.3, ROW, 0.004), (38, ROW, 0.004)], 0.26)]
    lines("joints b", C + "navy", q, floor=1)
    with S.part("marks on the deck", cast=0, line=0.6) as p:                # small things in its front: lights, vents, bolts
        for x in (T(457, 0, F)[0], T(1157, 0, F)[0]):
            p.box(x - 0.09, x + 0.09, F - 0.012, F, -0.46, -0.30, C + "cyan", skip="k")
        for x in (T(683, 0, F)[0], T(1272, 0, F)[0]):
            for d in (-0.09, 0.03):
                p.box(x + d, x + d + 0.07, F - 0.01, F, -0.22, -0.11, C + "slot", skip="k")
        for x in (T(541, 0, F)[0], T(860, 0, F)[0], T(1046, 0, F)[0]):
            p.box(x - 0.05, x + 0.03, F - 0.01, F, -0.41, -0.36, "lip", skip="k")
        p.box(20.45, 21.40, F - 0.014, F, -0.45, -0.36, C + "cyan", skip="k")
        for x in (25.6, 30.9):
            p.box(x, x + 0.5, F - 0.014, F, -0.45, -0.38, C + "cyan", skip="k")
    with S.part("lights in the deck", cast=0, line=0.5, floor=1) as p:      # flat amber ones in the corners of the slabs at the joint
        for x, y, e in ((A0 - 0.62, F + 0.24, 0.34), (A1 - 0.85, DECK - 0.62, 0.36), (B0 + 0.40, F + 0.26, 0.38), (B1 + 0.1, 2.95, 0.36)):
            flat(p, [(x, y, 0.012), (x + e, y, 0.012), (x + e + 0.04, y + 0.2, 0.012), (x + 0.04, y + 0.2, 0.012)], C + "amber")
    with S.part("back of the joint", sun=0) as p:                            # behind the gap its body stands almost as high as the decks
        p.box(A0 - 0.3, B1 + 0.4, 1.0, 3.0, -1.2, -0.30, C + "teal", top=C + "steel_c", skip="b")
        p.box(A0 - 0.3, B1 + 0.4, 0.97, 1.0, -0.46, -0.43, C + "slot", skip="k")
    with S.part("rail of the joint", sun=0) as p:
        p.box(A0 - 0.2, B1 + 0.2, 3.36, 3.52, -0.36, -0.20, C + "navy", top=C + "steel_c")
    with S.part("lights of the joint", cast=0, line=0) as p:
        y = F + 0.11
        for a, z0, z1 in ((17.98, -3.3, -1.12), (18.22, -2.05, -1.12), (18.22, -3.9, -2.2)):
            p.mark(rect(a, a + 0.14, z0, z1), y, C + "cyan")
        for a, b, z in ((18.12, 18.19, -0.60), (18.42, 18.52, -0.52), (18.57, 18.67, -0.52)):
            p.mark(rect(a, b, -0.97, z), 0.96, C + "cyan")
        for z0, z1 in ((-1.45, -1.12), (-3.2, -2.1)):
            p.mark(rect(17.68, 17.76, z0, z1), y, C + "cyan")
    with S.part("step at the back", cast=1) as p:
        p.box(22.05, 27.9, 3.65, 3.95, 0, 0.24, C + "grey", top=C + "deck")
        p.box(22.03, 27.92, 3.63, 3.98, 0.24, 0.27, C + "edge", skip="b")
    with S.part("lamps", cast=0) as p:
        for x, y, z in ((8.98, 3.42, -0.02), (15.70, 3.42, -0.02), (22.45, 3.44, 0.0), (27.2, 3.44, 0.0)):
            lamp(p, x, y, z)


PIERS = [(-25.0, 1.5), (-13.0, 1.5), (-1.0, 1.5), (9.9, 1.7), (17.0, 1.05)]      # what the first deck stands on: middle, width. Between them one looks down
UNDER = -1.54                                                              # the underside of the beam


def works():
    """What carries the deck: a dark beam with boxes hanging in it, on few piers. Between them one looks down into the haze."""
    y = -1.32
    hi, z1, z2, lo = STEP(885), STEP(903), STEP(918), UNDER
    x0, x1 = T(640, 0, y)[0], T(872, 0, y)[0]
    with S.part("works") as p:
        p.box(3.4, A0 - 0.08, -1.42, 1.4, hi, -0.50, C + "grey", skip="tb" + "l")                    # the grey line under the slabs
        for a, b, top in ((-34, 0.6, hi), (0.6, 4.35, z1), (4.35, 5.25, hi - 0.02), (5.25, 7.65, z1), (7.65, 8.3, hi), (11.45, 11.95, hi), (11.95, 14.85, z1), (14.85, 15.7, hi - 0.02), (15.7, 16.75, z1), (16.75, A0 - 0.08, hi)):
            p.box(a, b, y, 0.6 if a > 0 else -0.95, lo, top, C + "works", skip="bk", top=C + "slot")
        p.extrude([(8.3, lo), (11.45, lo), (11.45, hi), (x1, hi), (x1 - 0.32, z2), (x0 + 0.32, z2), (x0, hi), (8.3, hi)], "xz", y, 0.6, C + "works", back=False)
        for a, b in ((4.38, 5.22), (14.88, 15.67)):                                                     # the hanging blocks
            p.box(a, b, y - 0.16, y, STEP(931), hi, C + "works")
        p.box(-34, A0 - 0.08, y - 0.07, y, lo, lo + 0.13, C + "grey", skip="k")                        # the lower flange
    with S.part("piers") as p:
        for x, w in PIERS:
            h = w / 2
            p.extrude([(x - h, -14), (x + h, -14), (x + h, lo - 0.50), (x + h + 0.55, lo), (x - h - 0.55, lo), (x - h, lo - 0.50)], "xz", y + 0.16, 1.4, C + "works", back=False)
            p.box(x - h * 0.42, x + h * 0.42, y + 0.10, y + 0.16, -14, lo - 0.34, C + "grey", skip="kt")
    for way, top in ((1, -0.66), (2, -0.50)):                                # under the pool it is lower, else it hides the pool's floor
        with S.part("works, left end", when=way) as p:
            p.box(-34, 3.4, -1.42, 1.4, hi, top, C + "grey", skip="tb" + "r")
    with S.part("behind the slots", cast=0) as p:
        p.box(-34, A0 - 0.1, -0.55, -0.5, -1.4, -0.74, C + "slot", skip="kbt")   # low: it stands before the hero and would hide the floor of the pool, which is drawn behind her
        for i in range(15):
            a = x0 + 0.1 + (x1 - x0 - 0.2) * i / 14
            p.box(a - 0.03, a + 0.05, -0.75, -0.55, z2, hi, C + "navy", skip="kbt")
        for a in (1.5, 3.1, 6.1, 7.0, 12.6, 13.9, 16.3):
            p.box(a, a + 0.12, -0.75, -0.55, z1, hi, C + "navy", skip="kbt")
    q = [([(x, y - 0.006, lo + 0.13), (x, y - 0.006, z1 - 0.02)], 0.6) for x in (0.6, 2.4, 7.65, 8.3, 11.45, 14.2, 16.75, 12.9)]
    q += [([(x, -1.43, -0.5), (x, -1.43, hi)], 0.5) for x in (3.3, 12.2, 9.7)]
    lines("seams of the works", C + "works", q)
    with S.part("works, lights", line=0, cast=0) as p:
        for u, z, m in ((5.9, -1.26, "cyan"), (13.4, -1.26, "cyan_b")):
            p.box(u, u + 0.42, y - 0.012, y, z - 0.035, z, C + m, skip="k")
        for u in (0.95, 7.9):
            p.box(u, u + 0.13, y - 0.02, y, -1.30, -1.24, C + "amber", skip="k")
    lo = -1.94
    with S.part("works b") as p:                                            # under the second deck: a thinner beam and a leaning foot
        p.extrude([(B0 + 0.16, -1.2), (20.55, -1.2), (20.55, 3.2), (B1 + 0.05, 3.2)], "xy", -14, -0.95, C + "slot")
        p.box(20.55, 38, -1.34, 0.6, lo, -0.95, C + "works", skip="bk", top=C + "slot"); p.box(20.55, 38, -1.41, -1.34, lo, lo + 0.13, C + "grey", skip="k")
        p.extrude([(21.7, -14), (23.9, -14), (23.9, -4.4), (25.7, lo), (22.9, lo), (21.7, -4.4)], "xz", -1.22, 1.2, C + "works", back=False)
        for x, w in ((33.0, 1.8),):
            h = w / 2
            p.extrude([(x - h, -14), (x + h, -14), (x + h, lo - 0.50), (x + h + 0.55, lo), (x - h - 0.55, lo), (x - h, lo - 0.50)], "xz", -1.18, 1.4, C + "works", back=False)
            p.box(x - h * 0.42, x + h * 0.42, -1.24, -1.18, -14, lo - 0.34, C + "grey", skip="kt")
        p.box(19.35, 19.85, -1.3, -1.2, -14, -1.35, C + "works", skip="bk")
    lines("seams of the works b", C + "works", [([(x, -1.346, lo + 0.13), (x, -1.346, -1.0)], 0.55) for x in (22.9, 25.7, 29.6, 31.4, 36.0)])


def depths():
    """What one sees between the piers: far down, in pale haze, terraces with small roofs, a road, birds. Seen from the deck only."""
    N = C + "low"
    r = R.__class__(5)
    def roofs(name, y, z, x0, x1, dz, wide, deep, mats, small):
        with S.part(name, sun=0, cast=0, line=0.4) as p:
            x = x0
            while x < x1:
                w = r.uniform(*wide); t = z + r.uniform(-dz, dz); d = r.uniform(*deep)
                m = r.choice(mats)
                p.box(x, x + w, y, y + d, t - 1.0, t, N + m, top=N + "_top", skip="bk")
                p.box(x + 0.8, x + w - 0.8, y + 0.9, y + d, -60, t - 1.0, N + "_c", skip="bk")
                if r.random() < 0.6:                                        # the terrace below sticks out
                    q = w * r.uniform(0.35, 0.6); a = x + r.uniform(0, w - q)
                    p.box(a, a + q, y - 2.2, y, t - 4.4, t - 3.5, N + m, top=N + "_top", skip="bk")
                for _ in range(small):
                    q = r.uniform(0.9, 2.6); a = r.uniform(x + 0.4, x + w - q - 0.4); h = r.uniform(0.35, 0.9); e = r.uniform(0.8, d - 1.8)
                    p.box(a, a + q, y + e, y + e + 0.9, t, t + h, N + r.choice(("", "_b", "_w")), top=N + "_top", skip="bk")
                x += w + r.choice((1.5, 3.0, 6.0, 9.0))
    roofs("depths, far roofs", 74, -29.5, -60, 118, 1.0, (9, 20), (3.4, 5), ("_w", ""), 2)
    roofs("depths, near roofs", 50, -22.4, -40, 96, 0.8, (8, 17), (3, 4.4), ("", "_b"), 3)
    with S.part("foot of the glass house", sun=0, cast=0, line=0.5) as p:   # it hangs on one round shaft
        p.cyl((-4.2, 9.5, -30), (-4.2, 9.5, -3.4), 1.9, C + "near_d", n=20)
    with S.part("depths, haze", sun=0, cast=0, line=0) as p:                 # its upper edges lie behind the beam
        for i, z in enumerate((-7.0, -8.5, -10.0)):
            p.poly([(-46, 29.0 - 0.3 * i, -40), (62, 29.0 - 0.3 * i, -40), (62, 29.0 - 0.3 * i, z), (-46, 29.0 - 0.3 * i, z)], C + "mist")
    for i, (z, y, way, m, w) in enumerate(((-25.44, 62.4, 1, "low_l", 0.7), (-25.44, 63.2, -1, "low_l", 0.7))):    # small lights drive on the road without an end
        with S.part(f"depths, traffic {i}", sun=0, cast=0, line=0, goes=[9 * way, 0, 5.4 + i, 0, 0]) as p:
            for x in range(-54, 108, 9):
                for u in (0, 1.6, 5.2)[i:]:
                    p.box(x + u, x + u + w, y, y + 0.1, z, z + 0.26, C + m, skip="k")
    for i, (x, y, z, dx, secs, start) in enumerate(((3, 26, -12.6, 34, 46, 6), (22, 30, -14.2, -30, 52, 20))):      # birds far below
        with S.part(f"depths, birds {i}", sun=0, cast=0, line=0, goes=[dx, 0, secs, 6, start]) as p:
            for u, v, k in ((0, 0, 1), (1.3, 0.5, 0.9), (2.3, -0.3, 1), (3.4, 0.7, 0.8), (4.6, 0.1, 0.9)):
                a, h = x - dx * start / secs + u, z + v
                p.mark([(a - 0.42 * k, h + 0.20 * k), (a - 0.12 * k, h + 0.03 * k), (a, h - 0.05 * k), (a + 0.12 * k, h + 0.03 * k), (a + 0.42 * k, h + 0.20 * k), (a + 0.14 * k, h + 0.10 * k), (a, h + 0.05 * k), (a - 0.14 * k, h + 0.10 * k)], y, C + "house_w")
    with S.part("depths, road", sun=0, cast=0, line=0.4) as p:
        p.box(-60, 118, 62, 63.6, -26.1, -25.5, N + "_b", top=N + "_top", skip="bk")
        for x in range(-56, 118, 16):
            p.box(x, x + 1.1, 62.3, 63.3, -60, -26.1, N, skip="bk")


def pool():
    """The round pool: behind the front of the deck it lies level with it under thick glass, before it its rim sticks out."""
    cx, cy, a, b = PX, PY, 6.84, 2.61
    ux, uy, ua, ub = PX + 1.38, PY + 0.09, 5.08, 1.88
    n = 120
    on = lambda i, ex, ey, ea, eb: (ex + ea * math.cos(math.tau * i / n), ey + eb * math.sin(math.tau * i / n))
    O, I = [on(i, cx, cy, a, b) for i in range(n)], [on(i, ux, uy, ua, ub) for i in range(n)]
    with S.part("pool", floor=1, when=1) as p:
        k = p.pts([(*q, 0.014) for q in O]); m = p.pts([(*q, 0.014) for q in I]); g = p.pts([(cx + (x - cx) * 0.989, cy + (y - cy) * 0.978, 0.014) for x, y in O])
        for i in range(n):
            j = (i + 1) % n
            p.face((g[i], g[j], m[j], m[i]), C + "deck"); p.face((k[i], k[j], g[j], g[i]), C + "edge")   # its outer edge catches the light
        flat(p, [(*q, 0.006) for q in I], C + "pool")
        roof(p, [(x, y, -0.48) for x, y in O], C + "slot")
    with S.part("rim of the pool", when=1) as p:                             # no floor: so it stands before the front of the deck
        k = p.pts([(*q, 0.012) for q in O]); low = p.pts([(x, y, -0.48) for x, y in O])
        for i in range(n):
            if O[i][1] < F + 0.3:
                p.face((low[i], low[(i + 1) % n], k[(i + 1) % n], k[i]), C + "rim", True)
    with S.part("light on the water", floor=1, when=1, cast=0, line=0, sun=0) as p:
        z = 0.016
        G = lambda x, y: level(x, y + 18, z)
        J = [q[:2] for q in I]
        def lay(x0, x1, y0, y1, mat, lift):                                  # an upright band as the water shows it, cut at the edge of the pool
            q = inside([G(x0, y1)[:2], G(x1, y1)[:2], G(x1, y0)[:2], G(x0, y0)[:2]], J)
            if len(q) > 2:
                flat(p, [(*v, z + lift) for v in q], C + mat)
        for x0, x1, mat in ((-60, -30, "pool_b"), (34, 58, "pool_b"), (66, 84, "pool_c"), (96, 118, "pool_b"), (164, 186, "pool_b"), (190, 202, "pool_c"), (210, 226, "pool_b"), (229, 236, "pool_c")):
            lay(x0, x1, 780, 862, mat, 0.0)
        for i in range(n // 2):                                              # the far wall of the basin
            s, t = I[i], I[i + 1]
            d = lambda v, i: (v[0], v[1] - 0.30 * math.sin(math.tau * i / n) ** 0.6 if 0 < i < n / 2 else v[1])
            flat(p, [(*s, z + 0.001), (*t, z + 0.001), (*d(t, i + 1), z + 0.001), (*d(s, i), z + 0.001)], C + "rim_b")
        for x0, x1, mat, y0, y1, step in ((129, 158, "stroke_b", 811, 848, 1.9), (134, 152, "stroke_b", 811, 848, 2.4), (21, 30, "stroke", 806, 858, 2.4), (23, 28, "stroke", 806, 858, 3.0), (68, 71, "stroke", 806, 846, 4.0)):
            y = y0
            while y < y1:
                e, g = R.uniform(-2.5, 2.5) * (x1 - x0) / 24, R.uniform(-2.5, 3.5) * (x1 - x0) / 24
                lay(x0 + e, x1 + e * 0.4 + g, y, y + step * 0.80, mat, 0.004); y += step * R.choice((1.0, 1.0, 1.0, 1.5))
    with S.part("joints of the pool", floor=1, when=1, cast=0) as p:
        seed(p, C + "front")
        for deg in (-68, -48, -30, -112, 24, 52, 90):
            t = math.radians(deg)
            o = (cx + a * math.cos(t), cy + b * math.sin(t)); i = (ux + ua * math.cos(t), uy + ub * math.sin(t))
            p.wire([(*i, 0.03), (*o, 0.02)] + ([(o[0], o[1] - 0.006, -0.47)] if deg < 0 else []), 0.6)


# ================================================================== the round roof, and the glass house under it
CZ, CT = 10.63, 12.0                                                       # its underside, its top
# three curves on its underside, traced: its rim, the line of light, the edge of the dark middle. They run from left in front round to the back
RIM_ = [
    (-33.687, 0.761), (-32.228, 0.195), (-30.983, -0.192), (-29.895, -0.449), (-28.921, -0.604), (-28.021, -0.68), (-27.159, -0.689), (-26.298, -0.633),
    (-25.379, -0.506), (-24.273, -0.271), (-21.931, 0.397), (-19.864, 0.959), (-18.488, 1.23), (-17.176, 1.395), (-15.776, 1.473), (-14.153, 1.456),
    (-12.07, 1.303), (-8.492, 0.85), (-4.924, 0.401), (-3.203, 0.289), (-2.045, 0.295), (-1.189, 0.364), (-0.522, 0.471), (0.025, 0.604), (0.496, 0.759),
    (0.915, 0.936), (1.299, 1.136), (1.658, 1.361), (2.003, 1.616), (2.341, 1.913), (2.683, 2.262), (3.04, 2.688), (3.433, 3.236), (3.889, 3.981), (4.442,
    5.048), (5.137, 6.635), (5.907, 8.71), (6.468, 10.543), (6.789, 11.91), (6.969, 13.029), (7.053, 14), (7.062, 14.864), (7.012, 15.641), (6.911,
    16.345), (6.766, 16.997), (6.571, 17.637), (6.307, 18.313), (5.938, 19.084), (5.407, 20.015), (4.592, 21.242), (3.097, 23.219), (-0.127, 27.253),
    (-3.729, 31.927), (-6.928, 36.023), (-9.478, 39.086), (-11.758, 41.605), (-13.892, 43.754), (-15.937, 45.615), (-17.917, 47.234), (-19.848, 48.642),
    (-21.734, 49.858), (-23.579, 50.9), (-25.383, 51.781), (-27.148, 52.512), (-28.875, 53.103), (-30.563, 53.564), (-32.216, 53.903), (-33.834, 54.126),
    (-35.421, 54.24), (-36.98, 54.249), (-38.514, 54.156), (-40.026, 53.963)]
LINE_ = [
    (-33.752, 6.452), (-31.945, 6.923), (-30.417, 7.234), (-29.085, 7.427), (-27.877, 7.529), (-26.736, 7.556), (-25.599, 7.513), (-24.385, 7.395),
    (-22.928, 7.166), (-20.402, 6.632), (-17.217, 5.947), (-15.289, 5.631), (-13.627, 5.45), (-12.097, 5.369), (-10.659, 5.374), (-9.302, 5.458), (-8.026,
    5.613), (-6.838, 5.829), (-5.742, 6.098), (-4.742, 6.41), (-3.839, 6.755), (-3.031, 7.125), (-2.313, 7.511), (-1.676, 7.91), (-1.106, 8.321), (-0.594,
    8.745), (-0.133, 9.183), (0.283, 9.633), (0.656, 10.096), (0.989, 10.574), (1.285, 11.064), (1.545, 11.569), (1.77, 12.091), (1.961, 12.63), (2.119,
    13.192), (2.241, 13.781), (2.328, 14.401), (2.376, 15.062), (2.381, 15.772), (2.337, 16.545), (2.234, 17.388), (2.063, 18.304), (1.813, 19.295),
    (1.476, 20.357), (1.042, 21.484), (0.505, 22.665), (-0.136, 23.884), (-0.882, 25.124), (-1.729, 26.368), (-2.678, 27.607), (-3.733, 28.839), (-4.915,
    30.075), (-6.277, 31.357), (-7.916, 32.752), (-9.965, 34.34), (-12.584, 36.212), (-15.794, 38.358), (-19.181, 40.498), (-22.232, 42.306), (-24.805,
    43.71), (-26.966, 44.771), (-28.811, 45.569), (-30.415, 46.164), (-31.836, 46.603), (-33.114, 46.918), (-34.281, 47.132), (-35.361, 47.263), (-36.374,
    47.322), (-37.333, 47.317), (-38.253, 47.254), (-39.143, 47.136), (-40.014, 46.964)]
DARK_ = [
    (-33.774, 8.633), (-32.187, 8.995), (-30.814, 9.234), (-29.584, 9.38), (-28.438, 9.451), (-27.316, 9.458), (-26.146, 9.4), (-24.795, 9.258), (-22.779,
    8.944), (-19.451, 8.369), (-17.527, 8.116), (-15.909, 7.984), (-14.429, 7.941), (-13.038, 7.973), (-11.721, 8.075), (-10.478, 8.239), (-9.314, 8.459),
    (-8.235, 8.726), (-7.248, 9.032), (-6.354, 9.366), (-5.554, 9.721), (-4.842, 10.089), (-4.214, 10.463), (-3.659, 10.843), (-3.165, 11.229), (-2.723,
    11.621), (-2.326, 12.019), (-1.971, 12.425), (-1.651, 12.84), (-1.366, 13.265), (-1.111, 13.701), (-0.887, 14.15), (-0.69, 14.612), (-0.523, 15.089),
    (-0.384, 15.584), (-0.274, 16.099), (-0.194, 16.637), (-0.145, 17.203), (-0.132, 17.802), (-0.157, 18.441), (-0.226, 19.13), (-0.347, 19.879), (-0.53,
    20.695), (-0.783, 21.58), (-1.115, 22.532), (-1.536, 23.547), (-2.049, 24.614), (-2.655, 25.718), (-3.353, 26.839), (-4.136, 27.96), (-4.996, 29.062),
    (-5.928, 30.134), (-6.93, 31.173), (-8.015, 32.186), (-9.213, 33.195), (-10.566, 34.223), (-12.124, 35.294), (-13.949, 36.43), (-16.095, 37.645),
    (-18.57, 38.925), (-21.283, 40.213), (-24.048, 41.414), (-26.672, 42.449), (-29.044, 43.282), (-31.133, 43.92), (-32.951, 44.385), (-34.531, 44.708),
    (-35.909, 44.915), (-37.12, 45.03), (-38.191, 45.071), (-39.148, 45.053), (-40.011, 44.985)]


def canopy():
    O, D = finer(RIM_, 3), lambda x, y: level(x, y, CZ)[:2]
    shut = lambda L: L + [(-60, L[-1][1]), (-60, L[0][1])]
    n = len(O)
    with S.part("round roof") as p:
        ring = [aside(O, d) for d in (0.09, 0, 0, 0.06)]
        k = [p.pts([(*q, z) for q in ring[i]]) for i, z in enumerate((CZ, CZ + 0.05, CT - 0.05, CT))]
        i0, i1 = nearest(O, D(380, 54)), nearest(O, D(640, 200))
        for i in range(n - 1):
            mat = C + ("white_c" if i < i0 else "white" if i < i1 else "white_b")
            p.face((k[0][i], k[0][i + 1], k[1][i + 1], k[1][i]), C + "soffit", True)
            p.face((k[1][i], k[1][i + 1], k[2][i + 1], k[2][i]), mat, True)
            p.face((k[2][i], k[2][i + 1], k[3][i + 1], k[3][i]), C + "white_b", True)
        flat(p, [(*q, CT) for q in shut(ring[3])], C + "white"); roof(p, [(*q, CZ) for q in shut(ring[0])], C + "soffit")
    far_, at = [0.0], []
    for a, b in zip(O, O[1:]):
        far_.append(far_[-1] + math.dist(a, b))
    traced_ = [nearest(O, D(x, y)) for x, y in ((391.6, 59), (472.5, 95), (558, 142), (660, 236))]
    at = [far_[i] for i in traced_]
    at += [at[0] - 3.6 * i for i in range(1, 9)] + [at[-1] + 4.2 * i for i in range(1, 9)]
    w = []
    for s_ in at:
        i = min(range(n), key=lambda j: abs(far_[j] - s_)); x, y = aside(O, -0.012)[i]
        w.append(([(x, y, CZ + 0.05), (x, y, CT - 0.02)], 0.8))
    lines("joints of the round roof", C + "white", w)
    # its underside: darker plates on the left, joints like rays, the line of light, and the dark middle
    L, M = finer(LINE_, 3), finer(DARK_, 3)
    e = nearest(L, D(459, 204))
    z = CZ - 0.01
    edge = aside(O, 0.12)
    with S.part("underside", cast=0, line=0) as p:
        cut = [D(391.6, 58), D(249, 140), D(224, 187)]
        q = edge[:nearest(edge, cut[0]) + 1] + cut[1:] + [(-9, 11.4), (-40, 11.4)]
        roof(p, [(*v, z) for v in q], C + "soffit_b")
        a = [D(346, 81), D(300, 66), D(240, 43), D(190, 22), D(137, -2), D(60, -34)]
        q = edge[:nearest(edge, D(391.6, 58)) + 1] + a
        roof(p, [(*v, z - 0.004) for v in q + [(-9, -0.5)]] if False else [(*v, z - 0.004) for v in q], C + "soffit_e")
        roof(p, [(*v, z - 0.004) for v in [D(256, 50), D(214, 93), D(0, 93), D(-160, 93), D(-160, -60), D(60, -34), D(137, -2), D(190, 22)]], C + "soffit_c")
        ribbon(p, L[:e + 1], 0.86, z - 0.010, C + "soffit_d", 9); ribbon(p, L[:e + 1], 0.60, z - 0.016, C + "cyan", 9)
        roof(p, [(*v, z - 0.022) for v in shut(M)], C + "ring")
        roof(p, [(*v, z - 0.026) for v in [(-34, 5.2), (-6.8, 9.9), (-4.13, 11.0), (-2.24, 12.3), (-1.5, 13.3), (-1.7, 15.4), (-1.95, 17), (-4, 22), (-34, 30)]], C + "ring_b")
        for (x0, y0), (x1, y1), t in (((431, 334.7), (566, 293.4), 2.0), ((37, 225), (114, 225), 1.7), ((135, 202.5), (285, 202.5), 2.0)):
            g = (y1 - y0) / (x1 - x0)
            q = [D(x0, y0), D(x0 + 5, y0 - t + g * 5), D(x1 - 5, y1 - t - g * 5), D(x1, y1), D(x1 - 5, y1 + t - g * 5), D(x0 + 5, y0 + t + g * 5)]
            roof(p, [(*v, z - 0.032) for v in q], C + "flame")
    z = CZ - 0.036
    rays = [((391.6, 60), (249, 140)), ((260, 157), (224, 187)), ((474.7, 101.5), (352, 163)), ((404.7, 191), (354, 215)), ((573, 156), (447, 193)), ((652, 212), (450.6, 261)), ((656, 254), (516, 297.5))]
    q = [([(*D(*a), z), (*D(*b), z)], 0.62) for a, b in rays]
    q += [([(*v, z) for v in a[::-1]] , 0.85), ([(*D(346, 81), z), (*D(391.6, 59), z)], 0.85), ([(*D(243, 0), z), (*D(243, 44), z)], 0.5)]
    q += [([(*v, z) for v in L[e - 2:]], 0.62), ([(*v, z) for v in M], 1.1), ([(*v, z) for v in aside(M, 1.9)], 0.35), ([(*v, z) for v in aside(M, 2.3)], 0.35)]
    q += [([(*D(-60, 93), z), (*D(214, 93), z), (*D(256, 52), z)], 0.5)]
    lines("lines of the underside", C + "soffit", q)
    with S.part("dark tower on the roof") as p:                              # it goes on up to the lamp
        p.box(1.0, 5.3, 8.2, 9.0, CT, 13, C + "in", skip="b", line=0) if False else p.box(1.0, 5.3, 8.2, 9.0, CT, 13, C + "in", skip="b")
        p.box(5.3, 5.72, 7.9, 8.3, CT, 13, C + "white", skip="b", right=C + "in")
        for x in (2.55, 3.1, 3.55, 4.1, 4.7):
            p.box(x, x + 0.16, 8.06, 8.2, CT, 13, C + "in_c", skip="kb")


PORCH = [(-6.9, 13.5), (-6.2, 10.5), (-5.4, 8.0), (-4.35, 6.0), (-3.4, 4.75), (-2.5, 3.95), (-1.9, 3.62), (-1.4, 3.5), (1.30, 3.5), (1.60, 3.6), (1.78, 3.85), (1.72, 4.5), (1.6, 5.0), (1.33, 6.26), (1.06, 7.5), (-0.05, 11.5), (-0.94, 14.8), (-3, 15.6)]
UPPER = [(-34, 5.0), (-6.8, 9.7), (-4.13, 10.8), (-2.24, 12.1), (-1.4, 13.2), (-1.42, 14.0), (-1.6, 15.4), (-1.82, 17.0), (-4, 18.0)]


def lobby():
    """The glass house: a porch with the lift in it, and behind and above it a second house of glass that goes up into the roof."""
    zr = 6.28                                                              # the black ring on the porch
    P = lambda x, y, d: T(x / 1.14833, y * 0.99743, d)                      # the picture as it lies over ours, 1920 wide
    def panel(p, x0, x1, y0, y1, d, mat, thick=0.03):
        a, b = P(x0, y1, d), P(x1, y0, d); p.box(a[0], b[0], d - thick, d, a[2], b[2], C + mat, skip="k")
    # ---- above: windows at its back, posts, two amber lamps under the ceiling
    with S.part("upper house, inside", sun=0, cast=0, line=0) as p:
        sk = Skin(p, (-9, 5, 7)); q = [(-30, 19), (-20, 20.6), (-14, 21.4), (-9, 21.6), (-5.5, 20.8), (-3.2, 19.2), (-2.0, 17.2)]
        for (ax, ay), (bx, by) in zip(q, q[1:]):
            for lo, hi, mat in ((5.5, 8.4, "in"), (8.4, 10.36, "night"), (10.36, CZ, "black")):
                sk.face([(ax, ay, lo), (bx, by, lo), (bx, by, hi), (ax, ay, hi)], C + mat)
    with S.part("upper house, posts at the back", sun=0, cast=0, line=0) as p:
        for x, w in ((19, 4), (110, 26), (196, 7), (252, 6), (-40, 7)):
            panel(p, x - w / 2, x + w / 2, 284, 352, 18.0, "in")
        panel(p, -60, 342, 326, 329, 17.9, "in"); panel(p, 82, 120, 279, 352, 16.0, "black"); panel(p, 55, 125, 273, 276, 15.9, "in_c", 0.02)
    with S.part("upper house, lamps", sun=0, cast=0, line=0) as p:
        a, b = P(373, 288, 12.6), P(395, 278, 12.6)
        p.poly([(a[0], a[1], a[2]), (b[0], b[1], b[2] - 0.12), (b[0], b[1], b[2] + 0.1), (a[0], a[1], a[2] + 0.14)], C + "cyan_b")
    with S.part("upper house, posts", sun=0, cast=0, line=0.5) as p:
        for a, b, mat in ((-62, -56, "in"), (69, 74, "in"), (303, 311, "in"), (342, 371, "black"), (394, 404, "in"), (417, 420.3, "black")):
            post(p, UPPER, a, b, 5.5, CZ - 0.04, C + mat)
    with S.part("upper house, panes", sun=0, cast=0, line=0) as p:
        for x0, x1, z0, z1, mat in ((372, 394, 5.5, 8.3, "dusk"), (404, 417, 5.5, 8.6, "dusk"), (372, 394, 8.3, 9.4, "glare"), (404, 417, 5.5, 10.0, "dusk"), (312, 341, 5.5, 9.0, "glare")):
            sheet(p, UPPER, x0, x1, z0, z1, C + mat)
        for x0, x1 in ((175, 177), (227.5, 229.5), (144, 145)):
            sheet(p, UPPER, x0, x1, 5.5, CZ - 0.04, C + "in_c")
        for x0, x1 in ((177, 227), (126, 144), (20, 48)):
            sheet(p, UPPER, x0, x1, 5.5, CZ - 0.3, C + "glare")
    # ---- below: the porch
    with S.part("porch, inside", sun=0, cast=0, line=0) as p:
        flat(p, [(*v, 0.012) for v in PORCH[::-1]], C + "in_b"); roof(p, [(*v, zr - 0.05) for v in PORCH[::-1]], C + "in")
        sk = Skin(p); sk.face([(-16, 10, -4), (-0.55, 10, -4), (-0.55, 10, zr), (-16, 10, zr)], C + "in")
        side = [(0.75, 4.6), (0.40, 6.2), (0.10, 7.6), (-0.95, 11.6), (-1.6, 14.4), (-0.96, 14.78)]
        for u, v in zip(side, side[1:]):
            sk.face([(*u, -1.7), (*v, -1.7), (*v, zr), (*u, zr)], C + "in_b", eye=(30, 0, 4)); sk.face([(*u, -1.7), (*v, -1.7), (*v, zr), (*u, zr)], C + "in", eye=(-30, 0, 4))
        for u, v in zip(PORCH, PORCH[1:]):                                   # it stands on a dark foot that goes down behind the deck
            sk.face([(*u, -1.7), (*v, -1.7), (*v, 0.0), (*u, 0.0)], C + "in")
    y = 4.5
    with S.part("porch, core with the lift", sun=0, cast=0, line=0.5) as p:
        p.box(P(56, 0, y)[0], P(279, 0, y)[0], y, y + 2, 0, zr - 0.06, C + "in", skip="kb")
        for a, b, m in ((282, 338, "in_b"), (300, 330, "in_c")):
            panel(p, a, b, 440, 700, y - 0.01 if a < 200 else 9.9, m, 0.01)
        panel(p, 134, 208, 345, 512, y, "in_c", 0.04); panel(p, 147, 196, 345, 512, y - 0.04, "in_d", 0.03)
        for a, b in ((60, 103), (254, 274)):
            panel(p, a, b, 502, 790, y, "side", 0.10)
        d = 4.25
        p.box(P(103, 0, d)[0], P(241, 0, d)[0], d + 0.02, y, 0, P(0, 497, d)[2], C + "in", skip="kb")
        panel(p, 101, 243, 495, 511, d, "in_c", 0.05); panel(p, 151, 196, 500, 506.5, d - 0.06, "cyan", 0.01)
        panel(p, 113, 240, 511, 790, d + 0.01, "black", 0.01)
        for u, v in ((119, 176.4), (177.6, 235)):
            panel(p, u, v, 516, 790, d - 0.01, "steel", 0.02)
    with S.part("light on the lift doors", sun=0, cast=0, line=0) as p:
        a, b, top = P(119, 0, d)[0], P(235, 0, d)[0], P(0, 516, d)[2]
        for i in range(11):
            p.mark(rect(a, b, top - 0.34 - 0.085 * i, top - 0.16), d - 0.032, C + "warm_b", 0.001 * (i + 1))
        for i in range(5):
            p.mark(rect(a, b, 0.0, 0.56 - 0.09 * i), d - 0.032, C + "warm_b", 0.001 * (i + 1))
        for x0, x1 in ((60, 103), (254, 274)):
            for i in range(7):
                p.mark(rect(P(x0, 0, y - .1)[0], P(x1, 0, y - .1)[0], 3.75 - 0.24 * i, P(0, 502, y - .1)[2]), y - 0.11, C + "warm_b", 0.001 * (i + 1))
        p.mark(rect(P(134, 0, y)[0], P(208, 0, y)[0], P(0, 495, y)[2], P(0, 430, y)[2]), y - 0.08, C + "warm", 0.004)
        p.mark(rect(P(80, 0, y)[0], P(270, 0, y)[0], P(0, 470, y)[2], P(0, 425, y)[2]), y - 0.08, C + "warm", 0.006)
    with S.part("porch, lamps", sun=0, cast=0, line=0) as p:
        a, b = P(97, 424, 3.95), P(271, 424, 3.95); z = a[2]
        for r in (1.0,):
            q = [(a[0] + (b[0] - a[0]) * (0.5 + 0.5 * c), z + 0.075 * s) for c, s in ((math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), math.sin(t)) for t in (math.tau * i / 40 for i in range(40)))]
            p.mark(q, 3.95, C + "flame_b")
        panel(p, 76, 274, 397, 401, 4.1, "flame"); panel(p, 113, 230, 413.5, 415, 4.2, "steel_b", 0.02); panel(p, 152, 166, 412.5, 416.5, 4.17, "flame", 0.02)
        for x in (28, 323):
            panel(p, x - 2.2, x + 2.2, 437, 495, 4.9, "cyan")
        for x0, x1, v in ((22, 49, 600), (32, 62, 683.5)):
            panel(p, x0, x1, v - (2 if v > 640 else 0.8), v + (2 if v > 640 else 0.8), 4.2, "cyan")
        for x, a, b in ((28, 740, 768), (308, 742, 766)):
            panel(p, x - 1.5, x + 1.5, a, b, 4.8, "cyan_b")
        for x0, y0, x1, y1 in ((28, 436, 38, 425), (323, 436, 314, 425)):
            p.tube([P(x0, y0, 4.9), P(x1, y1, 4.9)], 0.028, C + "flame", 6)
    with S.part("lift buttons", sun=0, cast=0) as p:
        panel(p, 262.5, 286, 599, 648, 3.9, "black", 0.10)
        for y0, y1 in ((617, 608), (628, 637)):
            t = [P(268.5, y0, 3.8), P(279.5, y0, 3.8), P(274, y1, 3.8)]
            p.mark([(v[0], v[2]) for v in t], 3.79, C + "cyan", 0.01)
    with S.part("porch, frame", sun=0, cast=0, line=0.6) as p:              # black posts and rings that stand before all that
        rail = smooth(PORCH[1:-1], 4)
        k = Skin(p)
        for z, h, r, mat, L in ((-0.02, 0.05, 0.09, "in_c", [q for q in rail if q[1] < 4.6]), (0.03, 0.07, 0.04, "black", [q for q in rail if q[1] < 4.6]), (zr - 0.10, 0.10, 0.06, "black", rail)):
            Q, W = aside(L, -r), aside(L, 0.05)
            for i in range(len(L) - 1):
                k.face([(*Q[i], z), (*Q[i + 1], z), (*Q[i + 1], z + h), (*Q[i], z + h)], C + mat, eye=(11.55, -16, 5), soft=True)
                if z < 3:
                    k.face([(*Q[i], z + h), (*Q[i + 1], z + h), (*W[i + 1], z + h), (*W[i], z + h)], C + "in_c", soft=True)
                else:
                    k.face([(*Q[i], z), (*Q[i + 1], z), (*W[i + 1], z), (*W[i], z)], C + "black", soft=True)
        for a, b, mat in ((24, 26, "in_c"), (71.5, 75.5, "black"), (245, 252, "black"), (306.5, 310, "in_c"), (342, 371, "black"), (394, 404, "black"), (417, 420.3, "black")):
            post(p, PORCH, a, b, 0.02 if a < 320 else -4, zr - 0.02, C + mat)
    with S.part("porch, panes", sun=0, cast=0, line=0) as p:                # what its panes mirror: broad bands, only a breath
        for x0, x1, mat, z0, z1 in ((372, 394, "dusk", 0.02, 6.1), (372, 394, "dusk", 0.02, 3.0), (404, 417, "dusk", 0.02, 6.1), (404, 417, "dusk", 0.6, 6.1), (30, 52, "glare", 0.2, 6.1), (256, 300, "glare", 0.2, 6.1), (311, 341, "glare", 0.2, 6.1), (311, 341, "glare", 0.2, 3.6)):
            sheet(p, PORCH, x0, x1, z0, z1, C + mat)


# ================================================================== the two far towers
DT = 36.0
LE = [[(617, -344), (541, 0), (367, 790)], [(629, -350), (580, 0), (540, 300), (490, 790)], [(641, -355), (617, 0), (597, 290), (570, 790)], [(653, -362), (655, 0), (655, 41), (625, 262), (585, 790)],
      [(673, -372), (717, 0), (733, 105), (787, 386), (880, 790)], [(683, -378), (738, 0), (780, 160), (827, 386), (915, 790)], [(688, -380), (743, 0), (763, 60), (850, 386), (940, 790)], [(694, -384), (777, 0), (808, 92), (888, 386), (975, 790)]]
RE = [[(1487, -293), (1401, 0), (1372, 82), (1288, 386), (1180, 790)], [(1492, -294), (1406, 0), (1377, 82), (1307, 386), (1210, 790)], [(1522, -300), (1477, 0), (1420, 262), (1390, 416), (1328, 790)], [(1532, -302), (1491, 0), (1440, 230), (1404, 416), (1347, 790)],
      [(1577, -308), (1562, 0), (1533, 145), (1474, 415), (1386, 790)], [(1622, -314), (1643, 0), (1636, 105), (1599, 510), (1572, 790)], [(1634, -316), (1656, 0), (1661, 420), (1666, 790)]]


def between(A, B, y0, y1, n=2):
    """Points of the line between two edges."""
    return (lean(A, y0), y0), (lean(B, y1), y1)


def glass_band(name, A, B, d, y0, y1, bars, s0=0.0, flat_at=538, seed_=1, step=34, posts=(0.26, 0.5, 0.74), ups=()):
    """A strip of dark glass between two traced edges. bars: floors with light in them, (height in the picture, thickness, from, to, tone).
    s0: how steeply its floors rise to the right at the top of the picture; at flat_at they are level. ups: upright lights (place, from, to)."""
    r = R.__class__(seed_)
    def at(u, y, lift=0.0):
        a, b = lean(A, y), lean(B, y)
        return T(a + (b - a) * u, y - s0 * max(-0.15, 1 - y / flat_at) * (u - 0.5) * (b - a), d - lift)
    rise = lambda u, y: max(0, s0 * max(-0.15, 1 - y / flat_at) * (u - 0.5) * (lean(B, y) - lean(A, y)))
    with S.part(name, cast=0, sun=0, line=0.55) as p:
        y0 = Y(ROOF + 0.35, d) if y0 < -200 else y0
        k = Skin(p); k.over = 0.35; cut = [y0] + [y for y in (300, 560) if y0 < y < y1] + [y1]
        for i, (a, b) in enumerate(zip(cut, cut[1:])):
            k.strip(A, B, d, d, a, b, C + ("far_glass_a", "far_glass", "far_glass_c")[i])
    q = []
    with S.part(name + ", floors", cast=0, sun=0, line=0) as p:
        def quad(u0, u1, a, b, mat, lift):
            p.poly([at(u0, b, lift), at(u1, b, lift), at(u1, a, lift), at(u0, a, lift)], C + mat)
        U = (0.0,) + posts + (1.0,)
        y = y0 + 6
        while y < y1 - step:
            for u0, u1 in zip(U, U[1:]):
                if r.random() < 0.30:
                    quad(u0, u1, y + 2.5, min(y1, y + step), "far_glass_b" if 0 < y < 560 else "far_glass_d", 0.02)
            if y + step < y1 - 2 and y - 2 > y0 + rise(1, y):               # a floor that would stick out of the roof is left out
                quad(0, 1, y - 1.1, y + 1.1, "far_glass_e", 0.03)
            y += step * r.choice((0.8, 1.0, 1.0, 1.25))
        for y, h, u0, u1, tone in bars:
            u = u0
            while u < u1 - 0.02:                                             # a floor of light, cut by its thin posts
                w = min(u1 - u, r.choice((0.16, 0.22, 0.30, 0.36)))
                hh = h * r.choice((1, 1, 1, 0.75))
                quad(u, u + w - 0.018, y - hh / 2, y + hh / 2, tone if r.random() < 0.86 else "cyan_b", 0.05); u += w
            if h > 5:
                quad(max(0, u0 - 0.03), min(1, u1 + 0.03), y + h * 0.5 + 1.5, y + h * 0.5 + 3.0, "far_glass_e", 0.04)
        for u, a, b, w in ups:
            y = a
            while y < b:
                h = min(b - y, r.choice((8, 16, 30, 46))); quad(u, u + w, y, y + h, "cyan" if h > 10 else "cyan_b", 0.05); y += h + r.choice((3, 4, 9))
    m = int((y1 - y0) / 60) + 2
    for u in posts:
        a = y0 + 2 + 1.15 * rise(u, y0) if y0 < -100 else y0
        q.append(([at(u, a + (y1 - a) * k / m, 0.06) for k in range(m + 1)], 0.42))
    lines(name + ", posts", C + "far_glass", q, sun=0)


def traced(q, d):
    return [T(x, y, d) for x, y in q]


FOOT = 1160                                                                # how far down the towers go, in the pixels of the picture: one sees their feet between the piers of the deck


def left_tower():
    e, d = LE, DT
    top = -330
    with S.part("left tower", sun=0, cast=0, line=0.62) as p:
        k = Skin(p)
        k.strip(e[0], e[1], d + 11, d + 2.2, top, 590, C + "far_shade")
        k.strip(e[1], e[1], d + 2.2, d + 3.0, top, FOOT, C + "far_deep")
        k.strip(e[2], e[3], d + 2.6, d, top - 6, FOOT, C + "far_shade")
        cap = [(655, 41), (742, 72)]                                          # over this line its front is paler
        k.strip(e[3], e[4], d, d, top - 12, 41, C + "far_face")
        k.face([T(655, 41, d), T(lean(e[4], 41), 41, d), T(lean(e[4], 107), 107, d), T(lean(e[3], 75), 75, d)], C + "far_face")
        k.face([T(lean(e[3], 75), 75, d), T(lean(e[4], 107), 107, d), T(lean(e[4], 262), 262, d), T(625, 262, d)], C + "far_panel")
        k.strip(e[3], e[4], d, d, 262, FOOT, C + "far_panel")
        k.strip(e[4], e[4], d, d + 1.1, top - 16, FOOT, C + "far_pale")
        fin = [(x - 5.5, y) for x, y in e[4]]                                # a pale fin runs along the glass
        k.strip(fin, e[4], d - 0.35, d - 0.35, top - 16, FOOT, C + "far_white")
        k.strip(e[5], e[6], d + 1.1, d, top - 20, FOOT, C + "far_shade")
        k.strip(e[6], e[7], d, d + 5.5, top - 22, FOOT, C + "far_pale")
        back_ = [(x - 9, y) for x, y in e[7]]
        k.strip([(x + 14, y) for x, y in e[0]], e[0], d + 24, d + 11, top, 590, C + "far_shade", eye=(-90, 0, 5))
    glass_band("left tower, glass", e[4], e[5], d + 1.1, top - 14, FOOT, [
        (-270, 8, 0.1, 0.9, "cyan"), (-225, 5, 0.3, 0.9, "cyan_b"), (-160, 9, 0.05, 0.7, "cyan"), (-128, 5, 0.1, 0.95, "cyan"), (-60, 8, 0.2, 0.95, "cyan"), (13, 3, 0.1, 0.5, "cyan_b"), (31, 3, 0.35, 0.7, "cyan"), (58, 7, 0.12, 0.93, "cyan"), (94, 8, 0.2, 0.9, "cyan"),
        (125, 9, 0.18, 0.97, "cyan"), (210, 5, 0.03, 0.6, "cyan"), (220, 5, 0.2, 0.93, "cyan"), (231, 7, 0.28, 0.95, "cyan"), (296, 3, 0.05, 0.8, "cyan_b"), (305, 7, 0.05, 0.9, "cyan"), (324, 4, 0.1, 0.7, "cyan"),
        (527, 20, 0.2, 0.9, "cyan_b"), (533, 5, 0.2, 0.9, "cyan"), (553, 6, 0.35, 0.95, "cyan"), (570, 6, 0.35, 0.95, "cyan")], s0=-0.62, flat_at=400, seed_=7, ups=((0.45, 416, 476, 0.075), (0.70, 60, 200, 0.03)))
    glass_band("left tower, second glass", e[1], e[2], d + 3.0, top, FOOT, [(474, 5, 0.1, 0.75, "cyan"), (482, 4, 0.1, 0.55, "cyan_b"), (561, 5, 0.05, 0.6, "cyan")], s0=-0.2, flat_at=400, seed_=4, step=52, posts=(0.2, 0.45, 0.62, 0.85),
               ups=((0.24, -240, -40, 0.03), (0.66, -120, 104, 0.045), (0.24, 270, 330, 0.03), (0.66, 268, 480, 0.055)))
    with S.part("left tower, small glass", cast=0, sun=0, line=0.5) as p:
        k = Skin(p); k.over = -1.3; k.strip([(x + 9, y) for x, y in e[6]], [(x + 21, y) for x, y in e[6]], d + 0.75, d + 1.9, top, 62, C + "far_glass")
        k = Skin(p); g = lambda x, y, u: T(lean(e[6], y) + (lean(e[7], y) - lean(e[6], y)) * u, y + 0 * x, d - .06 + 5.5 * u)
        k.face([g(0, 50, .27), g(0, 74, .985), g(0, 91, .985), g(0, 62, .27)], C + "far_glass")
    s = lambda y0, y1: ([T(lean(e[6], y0), y0, d - 0.02), T(lean(e[7], y1), y1, d + 5.45)], 0.5)
    q = [s(59, 92), s(-190, -176), s(180, 196), s(325, 336), s(372, 380), s(500, 504), s(640, 642)]
    q += [([T(lean(e[6], y) + (lean(e[7], y) - lean(e[6], y)) * 0.62, y, d + 3.3) for y in (92, 200, 330)], 0.4)]
    q += [([T(lean(e[3], 41), 41, d - 0.02), T(lean(e[4], 72), 72, d - 0.02)], 0.6), ([T(700, 0, d - .02), T(705, 60, d - .02)], 0.4), ([T(716, 180, d - .02), T(712, 385, d - .02)], 0.25), ([T(589, 602, d - .02), T(700, 607, d - .02)], 0.3), ([T(700, 560, d - .02), T(822, 570, d - .02)], 0.3)]
    q += [([T(lean(e[3], y), y, d - 0.02), T(lean(e[4], y + 20), y + 20, d - 0.02)], 0.4) for y in (-250, -130)]
    lines("left tower, joints", C + "far_panel", q, sun=0)
    with S.part("left tower, haze", cast=0, sun=0, line=0) as p:              # towards its foot the face gets paler
        for y in range(430, 680, 25):
            Skin(p).strip(e[3], e[4], d - 0.02 - y / 1e5, d - 0.02 - y / 1e5, y, 790, C + "mist_b")
    # the drawing of light on its face: five lines that rise in an arc
    d0 = d - 0.06
    start = [(749.7, 220.7), (752.3, 233.3), (756.7, 250), (760, 268.3), (765, 285), (770, 312), (777, 340)]
    mid = [(650, 385), (666, 385), (682.7, 385), (700, 385), (716, 385), (732, 385), (749, 385)]
    low = [624, 637.3, 652.7, 666.7, 682, 696.7, 711.7]
    foot = [(627.7, 548.3), (646.7, 552.3), (665.7, 558.3), (683.3, 565), (702.3, 571.7), (721.7, 576.7), (742.7, 586.7)]
    start[5:] = [(737, 391), (753, 391)]
    curves = []
    for a, m, l, b in zip(start, mid, low, foot):
        h = a[1] + 0.38 * (385 - a[1])
        curves.append(smooth([a, (l, 466.7), b] if a[1] > 360 else [a, (a[0] + (m[0] - a[0]) * 0.38 - 0.07 * (385 - a[1]), h), m, (l, 466.7), b], 8))
    drawing("left tower, arcs", curves, d0, 2.6, fill=(curves[0], curves[4]))
    with S.part("left tower, foot of the arcs", cast=0, sun=0, line=0) as p:
        for a, b in zip(foot, foot[1:]):
            q = [T(a[0], a[1] - 2, d0), T(a[0], a[1] + 2, d0), T(b[0], b[1] + 2, d0), T(b[0], b[1] - 2, d0)]
            Skin(p).face(q, C + "cyan")


def drawing(name, curves, d, w, fill=None):
    """Lines of light on a wall, w pixels of the picture wide, and a breath of light between them."""
    with S.part(name, cast=0, sun=0, line=0) as p:
        if fill:
            k = Skin(p); A, B = fill
            m = min(len(A), len(B))
            for i in range(m - 1):
                k.face([T(*A[i], d + 0.02), T(*B[i], d + 0.02), T(*B[i + 1], d + 0.02), T(*A[i + 1], d + 0.02)], C + "field")
        for c in curves:
            k = Skin(p); L, Q = [], []
            for i, (x, y) in enumerate(c):
                a, b = c[max(0, i - 1)], c[min(len(c) - 1, i + 1)]
                l = math.dist(a, b) or 1
                nx, ny = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2
                L.append((x + nx, y + ny)); Q.append((x - nx, y - ny))
            for i in range(len(c) - 1):
                k.face([T(*L[i], d), T(*L[i + 1], d), T(*Q[i + 1], d), T(*Q[i], d)], C + "cyan", soft=True)


def flank(A, B, eye):
    """A side of a far tower between two leaning edges. A, B: the place of the front and of the back edge at the height z. Gives f(t, z, lift): t from 0 (front) to 1 (back)."""
    a, b = Vector(A(0)), Vector(B(0)); n = Vector((b.y - a.y, a.x - b.x, 0)).normalized()
    if n.dot(Vector(eye) - a) < 0: n = -n
    f = lambda t, z, k=.05: tuple(Vector(A(z)).lerp(Vector(B(z)), t) + n * k)
    f.bends = sorted(A.bends + B.bends); return f


def edge_at(E, d, off=0.0):
    """The place of a traced edge at the depth d, for any height z."""
    q = lambda z: T(lean(E, Y(z, d)) + off, Y(z, d), d); q.bends = [T(0, y, d)[2] for _, y in E]
    return q


def dress(name, f, eye, base, z0, z1, strip, joints, fan=None, inset=None, notches=(), seed_=3, tones=("far_glass", "far_glass_c")):
    """Gives a plain side what the front of the towers has. strip: (from, to) of its band of glass, it runs from the roof down to the foot. joints: (t, t, z) level ones and (z, z, t) upright ones.
    fan: (t of the foot, z, t of the head, z, how many, how wide). inset: four corners (t, z) of a darker field. notches: (t, z, wide, high)."""
    r = R.__class__(seed_); H = lambda t: z1 - .25
    quad = lambda k, t0, t1, a, b, m, l: k.face([f(t0, a, l), f(t1, a, l), f(t1, b, l), f(t0, b, l)], C + m)
    def steps(a, b, h=9.0):                                                  # heights from a to b: every bend of the edges and not more than h apart
        q = sorted([a] + [v for v in f.bends if a + .3 < v < b - .3] + [b]); return [u + (v - u) * i / m for u, v in zip(q, q[1:]) for m in [max(1, math.ceil((v - u) / h))] for i in range(m)] + [b]
    with S.part(name, sun=0, cast=0, line=.62) as p:
        k = Skin(p, eye); v = steps(-32.0, z1, 20.0)
        for a, b in zip(v, v[1:]): k.face([f(0, a, 0), f(1, a, 0), f(1, b, 0), f(0, b, 0)], C + base, soft=True)
    if inset:
        with S.part(name + ", field", sun=0, cast=0, line=.45) as p:
            k = Skin(p, eye); m, tone = inset[:4], inset[4]; k.face([f(t, z, .03) for t, z in m], C + tone)
    if strip:
        u0, u1 = strip
        with S.part(name + ", glass", sun=0, cast=0, line=.5) as p:
            k = Skin(p, eye)
            for a, b in zip(steps(z0, H(0)), steps(z0, H(0))[1:]):
                quad(k, u0, u1, a, b, tones[0], .05)
        with S.part(name + ", floors", sun=0, cast=0, line=0) as p:
            k = Skin(p, eye); z = z0 + 1.0; w = u1 - u0
            while z < H(0) - 1.6:
                h = r.choice((1.1, 1.4, 1.4, 1.8))
                if r.random() < .35: quad(k, u0 + w * .04, u1 - w * .04, z + .1, z + h - .05, tones[1], .07)
                quad(k, u0, u1, z - .05, z + .05, "far_glass_e", .09)
                if r.random() < .34:
                    a = u0 + w * r.uniform(.05, .35); b = u1 - w * r.uniform(.05, .3); quad(k, a, b, z + .30, z + .62, r.choice(("cyan", "cyan", "cyan_b")), .11)
                    if r.random() < .5: quad(k, a, a + (b - a) * .55, z + .82, z + 1.0, "cyan", .11)
                z += h
        lines(name + ", posts of the glass", C + "far_glass", [([f(u0 + (u1 - u0) * q, z, .12) for z in steps(z0, H(0))], .4) for q in (.33, .67)], sun=0)
    if fan:
        t0, a0, t1, a1, n, wide = fan
        with S.part(name + ", lines of light", sun=0, cast=0, line=0) as p:
            k = Skin(p, eye); L = math.dist(f(0, 0), f(1, 0))
            for i in range(n):
                u = i / (n - 1); a = (t0 + (t1 - t0) * .30 * u, a0 + 1.2 * u); b = (t1 - (t1 - t0) * .10 * u, a1 - (a1 - a0) * .36 * u)
                m = (a[0] + (b[0] - a[0]) * (.34 + .16 * u), a[1] + (b[1] - a[1]) * (.66 - .10 * (1 - u))); q = smooth([a, m, b], 9)
                for (ta, za), (tb, zb) in zip(q, q[1:]):
                    l = math.hypot((tb - ta) * L, zb - za) / (wide / 2); nt, nz = -(zb - za) / l / L, (tb - ta) * L / l
                    k.face([f(ta + nt, za + nz, .13), f(ta - nt, za - nz, .13), f(tb - nt, zb - nz, .13), f(tb + nt, zb + nz, .13)], C + "cyan", soft=True)
    if notches:
        with S.part(name + ", notches", sun=0, cast=0, line=.4) as p:
            k = Skin(p, eye)
            for t, z, w, h, m in notches: quad(k, t, t + w, z, z + h, m, .06)
    q = [([f(a, z, .10), f(b, z, .10)], .5) for a, b, z in joints if z > 0 or a <= 1 and b <= 1] if joints else []
    lines(name + ", joints", C + "far_pale", q, sun=0)


def upright(name, f, sets):
    lines(name, C + "far_pale", [([f(t, a, .10), f(t, b, .10)], .4) for t, a, b in sets], sun=0)


def tower_sides():
    """The sides of the two far towers one sees from the flight hall on."""
    lo, hi = -7.0, ROOF; east = (80, 0, 12); e = RE; d = DT
    f = flank(edge_at(e[0], d + 2.6), edge_at(e[0], d + 22, 10), east)
    with S.part("right tower, back side", sun=0, cast=0, line=.62) as p:      # behind the others, one sees it only past them
        k = Skin(p, east); k.face([f(0, -32, 0), f(1, -32, 0), f(1, hi, 0), f(0, hi, 0)], C + "far_shade")
    f = flank(edge_at(e[2], 30.0), edge_at(e[3], d + 1.1), east)               # the return behind its front: from the deck a thin strip, from the ramp on a broad side
    f_ = f; f = lambda t, z, k=.05: f_(t, z - 3.0 * (1 - t) * max(0, (z - 14) / (hi - 14)), k); f.bends = f_.bends      # its top falls towards us, else it stands over the front like a needle
    dress("right tower, return", f, east, "far_shade", lo, hi, (.13, .27), [(0, .13, 30.5), (.27, 1, 31.0), (.27, .62, 25.5), (.62, 1, 22.5), (0, .13, 20.0), (.27, 1, 14.0), (0, .13, 9.0), (.27, 1, 5.0)],
          (.31, 12.5, .97, 30.0, 8, .13), ((.27, 27.5), (1.0, 33.0), (1.0, 13.0), (.27, 8.0), "far_deep"), ((.33, 34.6, .24, .5, "far_glass_a"), (.33, 33.7, .15, .35, "far_glass_a")), 5)
    upright("right tower, return, upright joints", f, ((.62, 14.0, 25.5), (.45, 31.0, 36.8), (.50, -5.0, 5.0), (.74, 5.0, 14.0)))
    side = [(x + 24, y + 3) for x, y in e[6]]
    f = flank(edge_at(e[6], d + 1.6), edge_at(side, d + 6.4), (200, -30, 5))
    dress("right tower, side", f, (200, -30, 5), "far_shade", lo, hi, (.58, .80), [(0, .58, 30.0), (.80, 1, 25.0), (0, .58, 21.0), (.80, 1, 14.0), (0, .58, 8.0), (.80, 1, 4.0), (0, .58, 0.0)],
          (.03, 7.0, .56, 25.0, 6, .13), ((.0, 22.0), (.58, 28.5), (.58, 4.0), (.0, 1.0), "far_deep"), ((.12, 32.2, .28, .45, "far_glass_a"), (.12, 31.4, .18, .35, "far_glass_a")), 9)
    e = LE; back_ = [(x - 9, y) for x, y in e[7]]
    f = flank(edge_at(e[7], d + 5.5), edge_at(back_, d + 22), east)
    dress("left tower, back side", f, east, "far_face", lo, hi, (.30, .46), [(0, .30, 29.0), (.46, 1, 25.0), (0, .30, 17.0), (.46, 1, 14.5), (0, .30, 6.0), (.46, 1, 3.0)],
          (.52, 6.0, .97, 24.0, 8, .15), ((.46, 27.0), (1.0, 31.0), (1.0, 12.0), (.46, 4.0), "far_panel"), ((.08, 32.0, .12, .5, "far_shade"), (.62, 33.2, .20, .5, "far_shade")), 13)
    upright("left tower, back side, upright joints", f, ((.72, 14.5, 25.0), (.15, 6.0, 17.0), (.80, -5.0, 3.0)))


def near_leg():
    """The nearest foot of the left tower. Its ridge is nearest, its front runs back to the left, behind the round roof."""
    d = 30.0
    E1, E2 = [(491, 353), (513, 564), (537, 800)], [(516, 357), (561, 568), (612, 790)]
    a, b = Vector(T(*E1[0], d)), Vector(T(*E1[2], d)); n = (b - a).cross(Vector((-1, 1.33, 0)))
    def on(x, y, lift=0.0):                                                  # a point of the picture on that front
        v = Vector(T(x, y, 0)) - EYE; t = (a - EYE).dot(n) / v.dot(n); q = EYE + v * (t - lift * 0.02)
        return tuple(q)
    with S.part("near leg", sun=0, cast=0, line=0.8) as p:
        k = Skin(p)
        k.face([on(330, 353), a, T(*E1[1], d), b, T(lean(E1, FOOT), FOOT, d), on(250, FOOT), on(300, 800)], C + "leg")
        k.strip(E1, E2, d, d + 0.7, 353, FOOT, C + "leg_lit")
        k.strip(E2, E2, d + 0.7, d + 14, 353, FOOT, C + "leg_side", eye=(80, 0, 5)); k.strip([(514, 296), (516, 354)], [(514, 296), (516, 354)], d + 1.6, d + 14, 296, 354, C + "leg_side", eye=(80, 0, 5))
        k.face([on(330, 296, -.3), on(490, 296, -.3), on(490, 351, -.3), on(330, 351, -.3)], C + "leg"); k.face([on(490, 296, -.3), T(514, 296, d + 1.6), T(515.5, 354, d + 1.6), on(490, 351, -.3)], C + "leg_lit")
    q = [([(362, 457), (502, 457)], 0.95), ([(362, 564), (513, 564)], 0.95), ([(434, 353), (434, 457)], 0.8), ([(455.5, 457), (455.5, 564)], 0.8), ([(427, 566), (427, 790)], 0.3), ([(480, 566), (480, 790)], 0.3), ([(462, 320), (462, 350)], 0.7)]
    q = [([on(x, y, 0.1) for x, y in v], w) for v, w in q]
    q += [([T(502, 457, d - 0.03), T(537, 465, d + 0.66)], 0.95), ([T(513, 564, d - 0.03), T(561, 568, d + 0.66)], 0.95), ([T(518, 459, d + .42), T(524, 562, d + .22)], 0.4), ([T(534, 566, d + .4), T(585, 790, d + .6)], 0.55)]
    lines("near leg, joints", C + "leg", q, sun=0)


def right_tower():
    e, d = RE, DT
    top, near = -285, 30.0                                                  # the right edge of its front comes forward that far: the tube runs into this face and ends in it
    def D(x, y):
        t = (x - lean(e[1], y)) / (lean(e[2], y) - lean(e[1], y))
        return 1 / ((1 - t) / (16 + d) + t / (16 + near)) - 16 if 0 <= t <= 1.001 else d
    groove = [[(1420, 164), (1367, 386), (1332, 493), (1262, 790)], [(1432, 160), (1384, 386), (1361, 493), (1299, 790)]]
    thin = [[(1334, 271), (1309, 386)], [(1342, 268), (1317, 386)]]
    with S.part("right tower", sun=0, cast=0, line=0.62) as p:
        k = Skin(p)
        k.strip(e[0], e[1], d + 2.6, d, top, FOOT, C + "far_white")
        k.strip(e[1], e[2], d, near, top - 4, 160, C + "far_turned", cuts=range(-160, 160, 40))
        k.strip(e[1], e[2], d, near, 160, FOOT, C + "far_turned", cuts=range(200, FOOT, 40))
        k.strip(e[4], e[4], d + 1.1, d, top - 10, FOOT, C + "far_pale")
        L, Q = e[4], e[5]
        k.strip(L, [(x + 4, y) for x, y in L], d - 0.35, d - 0.35, top - 14, FOOT, C + "far_white")
        k.strip(L, Q, d, d, top - 14, 105, C + "far_face")
        k.face([T(lean(L, 105), 105, d), T(1636, 105, d), T(1533, 145, d)], C + "far_face")
        k.face([T(1533, 145, d), T(1636, 105, d), T(1599, 510, d), T(1444.6, 536.4, d)], C + "far_blue")
        k.face([T(1444.6, 536.4, d), T(1599, 510, d), T(1572 - (FOOT - 790) * 27 / 280, FOOT, d), T(1386 - (FOOT - 790) * 58.6 / 253.6, FOOT, d)], C + "far_face")
        k.strip(e[5], e[6], d, d + 1.6, top - 16, FOOT, C + "far_white")
    with S.part("right tower, grooves", sun=0, cast=0, line=0.4) as p:
        k = Skin(p)
        def dark(q):
            k.face([T(x, y, D(x, y) - 0.10) for x, y in q], C + "far_shade", soft=True)
        for a, b in zip((160, 386, 493), (386, 493, FOOT)):
            dark([(lean(groove[0], a), a), (lean(groove[1], a), a), (lean(groove[1], b), b), (lean(groove[0], b), b)])
        dark([(1334, 271), (1342, 268), (1317, 386), (1309, 386)])
        dark([(1381, 74), (1399, 60), (1400, 64), (1381, 82)]); dark([(1421, 47), (1461, 26), (1461, 30), (1423, 51)])
    glass_band("right tower, glass", e[3], e[4], d + 1.1, top - 10, FOOT, [
        (-250, 8, 0.05, 0.9, "cyan"), (-205, 5, 0.1, 0.6, "cyan"), (-150, 9, 0.2, 1, "cyan"), (-122, 4, 0.1, 0.9, "cyan_b"), (-70, 8, 0.05, 0.95, "cyan"), (-25, 5, 0.3, 0.98, "cyan"), (20, 9, 0.04, 0.98, "cyan"), (66, 4, 0.1, 0.9, "cyan_b"), (72, 2.5, 0.1, 0.8, "cyan"),
        (118, 9, 0.08, 0.95, "cyan"), (148, 10, 0.04, 1, "cyan"), (192, 5, 0.1, 0.95, "cyan"), (210, 4.5, 0.02, 0.92, "cyan"), (253, 8, 0.03, 0.98, "cyan"), (316, 5, 0.3, 0.55, "cyan_b"), (326, 9, 0.03, 0.3, "cyan"), (326, 9, 0.70, 0.98, "cyan"),
        (512, 3, 0.2, 0.75, "cyan_b"), (531, 11, 0.05, 0.92, "cyan"), (557, 5, 0.08, 0.92, "cyan"), (603, 6, 0.05, 0.25, "cyan"), (602, 8, 0.42, 0.93, "cyan"), (697, 10, 0.02, 0.86, "cyan")], s0=0.42, flat_at=538, seed_=21, ups=((0.44, 338, 478, 0.075), (0.72, 612, 652, 0.06)))
    j = lambda q, w=0.5: ([T(x, y, D(x, y) - (0.12 if D(x, y) < d else 0.03)) for x, y in q], w)
    q = [j([(1380, 73), (1470, 21)], 0.6), j([(1310, 287), (1334, 271), (1396, 243), (1412, 238)], 0.6), j([(1421, 51), (1396, 160), (1368, 257)], 0.6), j([(1448, 40), (1430, 160)], 0.4)]
    q += [j([(1310, 688 / 1.0)][0:1] + [(1330, 690)], 0.0)]
    q += [j([(1275, 508), (1338, 500)], 0.4), j([(1265, 563), (1316, 556)], 0.6), j([(1309, 557), (1286, 648)], 0.6), j([(1219, 654), (1292, 649)], 0.6), j([(1330, 515), (1378, 506)], 0.6), j([(1291, 650), (1258, 780)], 0.35), j([(1400, 330), (1380, 326)], 0.3)]
    q += [j([(1546, 88), (1641, 46)], 0.6), j([(1604, 0), (1598, 118)], 0.45), j([(1565, 80), (1560, 119)], 0.3), j([(1473, 530), (1452, 655)], 0.5), j([(1525, 522), (1515, 606)], 0.5), j([(1555, 517), (1546, 600)], 0.6), j([(1417, 655), (1461, 652)], 0.6), j([(1444, 656), (1438, 780)], 0.45)]
    for y0 in (-240, -150):
        q += [j([(lean(e[1], y0), y0), (lean(e[2], y0 - 40), y0 - 40)], 0.5), j([(lean(e[4], y0), y0), (lean(e[5], y0 - 36), y0 - 36)], 0.5)]
    w = lambda y0, y1: ([T(lean(e[5], y0), y0, d - 0.03), T(lean(e[6], y1), y1, d + 1.57)], 0.6)
    q += [w(248, 256), w(385, 390), w(-120, -112), w(100, 96), w(640, 644)]
    q += [([T(1643, 252, d + 0.9), T(1641, 180, d + .9)], 0.3), ([T(1634, 388, d + 0.75), T(1636, 560, d + 0.75)], 0.45)]
    lines("right tower, joints", C + "far_face", [v for v in q if v[1]], sun=0)
    g = lambda y0, t: T(lean(e[6], y0) + 24 * t, y0 + 3 * t, d + 1.6 + 4.8 * t)
    lines("right tower, joints of its side", C + "far_pale", [([tuple(Vector(g(y0, t)) + Vector((.05, 0, 0))) for t in (0, 1)], .5) for y0 in (-60, 130, 330, 540)], sun=0)
    up = [(1473, 413.3), (1492.5, 372.5), (1512.5, 327.5), (1530, 285), (1547.5, 248.8), (1570, 222.5), (1592.5, 207.5), (1619.3, 197)]
    lo = [(1473, 413.3), (1490, 396.3), (1515, 367.5), (1535, 342.5), (1552.5, 320), (1570, 306.3), (1590, 298.8), (1610, 297.5)]
    U = [(1462, 462), (1492.5, 438.8), (1517.5, 413.8), (1542.5, 382.5), (1562.5, 357.5), (1585, 332.5), (1608.3, 318.8)]
    L_ = [(1452.5, 502.5), (1480, 491.3), (1505, 476.3), (1530, 458.8), (1555, 440), (1580, 421.3), (1599.5, 408.3)]
    for name, A, B, n in (("upper wave", up, lo, 17), ("lower wave", U, L_, 11)):
        a, b = smooth(A, 6), smooth(B, 6)
        sheaf(f"right tower, {name}", a, b, n, d - 0.06)


def sheaf(name, a, b, n, d):
    """A bundle of lines of light between two curves: each fills the same share of the way between them, so where they meet they run into one."""
    with S.part(name, cast=0, sun=0, line=0) as p:
        k = Skin(p)
        for i in range(len(a) - 1):
            k.face([T(*a[i], d + 0.02), T(*b[i], d + 0.02), T(*b[i + 1], d + 0.02), T(*a[i + 1], d + 0.02)], C + "field")
        for j in range(n):
            t = j / (n - 1)
            k = Skin(p)
            mix = lambda i, s: (a[i][0] + (b[i][0] - a[i][0]) * s, a[i][1] + (b[i][1] - a[i][1]) * s)
            for i in range(len(a) - 1):
                h = []
                for q in (i, i + 1):
                    wide = math.dist(a[q], b[q]) or 1e-3
                    h.append((0.85 + 0.75 * (1 - i / len(a))) / wide)
                f = lambda q, s: mix(q, min(1.02, max(-0.02, t + s)))
                k.face([T(*f(i, -h[0]), d), T(*f(i + 1, -h[1]), d), T(*f(i + 1, h[1]), d), T(*f(i, h[0]), d)], C + "cyan", soft=True)


# ================================================================== the glass tube between them
def tube():
    y0, y1 = 31.0, 34.0
    Z = lambda y, d=y0: T(0, y, d)[2]
    zt, zf, zh, zl = Z(387.5), Z(443), Z(450), Z(465)
    xa, xb = T(512, 0, y0)[0], T(1373, 0, y0)[0]                              # its right end lies in the face of the tower
    xf, xt = T(533, 0, y0)[0], T(523, 0, y0)[0]                              # the near leg leans: what has ink begins where the leg ends, below and above
    # its section: the front is upright below and bends over to the top. (depth, height)
    U = zt - zf
    sec = [(y0, zf), (y0 - 0.05, zf + U * 0.32), (y0, zf + U * 0.60), (y0 + 0.20, zf + U * 0.82), (y0 + 0.62, zf + U * 0.95), (y0 + 1.3, zt)]
    back = [(y0 + 1.3, zt), (y1 - 0.62, zf + U * 0.95), (y1 - 0.2, zf + U * 0.82), (y1, zf + U * 0.55), (y1, zf)]
    with S.part("tube, floor", sun=0, cast=0, line=0) as p:                  # the tube has no ink: haze can hide it, see joint()
        p.extrude([(y0 - 0.08, zf), (y1 + 0.08, zf), (y1 + 0.08, zh), (y1 - 0.3, zl), (y0 + 0.35, zl), (y0 - 0.02, zl + 0.10), (y0 - 0.12, zh)], "yz", xf, xb, C + "tube")
        p.box(xf, xb, y0 - 0.14, y0 - 0.12, zh - 0.02, zf - 0.02, C + "tube_c", skip="k"); p.box(xf, xb, y0 + .2, y0 + .24, zl - .05, zl + .01, C + "tube_c", skip="k")
        p.box(xt, xb, y0 + 1.15, y1 - 1.0, zt - 0.02, zt + 0.07, C + "tube_b")
        for x, way in ((T(609.5, 0, y0)[0], 1), (T(891, 0, y0)[0], 1), (T(1338, 0, y0)[0], -1)):
            z = zl - 0.86
            p.box(x - 0.15, x + 0.15, y0 + 0.4, y0 + 0.9, z, zl, C + "tube_c")
            p.extrude([(x, z + 0.02), (x + way * 1.15, zl), (x + way * 0.72, zl), (x, z + 0.40)], "xz", y0 + 0.45, y0 + 0.85, C + "tube_c")
    with S.part("tube, hoops behind", sun=0, cast=0, line=0) as p:
        for x in (549, 603, 708.6, 845.7, 966, 1119, 1239, 1351.5):
            p.tube([(T(x, 0, y0)[0], y, z) for y, z in back], 0.07, C + "tube_e", 5)
        for x in (663.7, 781.5, 899, 1043, 1176.6, 1289):
            p.tube([(T(x, 0, y0)[0], y, z) for y, z in back], 0.035, C + "tube_e", 5)
    with S.part("tube, panes behind", sun=0, cast=0, line=0) as p:
        for (ya, za), (yb, zb) in zip(back, back[1:]):
            p.poly([(xa, ya, za), (xb + 0.3, ya, za), (xb + 0.3, yb, zb), (xa, yb, zb)][::-1], C + ("pane_d" if za > zf + U * 0.8 else "pane"))
        for x, w in ((560, 40), (742, 30), (905, 26), (1090, 44), (1205, 28), (1330, 30)):      # soft upright lights of what stands behind
            p.mark(rect(T(x, 0, y1)[0], T(x + w, 0, y1)[0], zf, zf + U * 0.8), y1 - 0.02, C + "glare_b")
    with S.part("tube, rail and light", sun=0, cast=0, line=0) as p:
        p.box(xa, xb, y0 + 0.9, y0 + 0.94, Z(425.8, y0 + .9), Z(424.6, y0 + .9), C + "tube_b", skip="k")
        for x in range(520, 1370, 37):                                       # posts of the rail
            a = T(x, 0, y0 + 0.9)[0]
            p.box(a, a + 0.035, y0 + 0.9, y0 + 0.93, zf, Z(424.6, y0 + .9), C + "tube_b", skip="k")
        p.box(xf, xb, y0 - 0.16, y0 - 0.14, zf - 0.02, zf + 0.06, C + "cyan", skip="k")
    with S.part("tube, thin hoops", sun=0, cast=0, line=0) as p:
        for x in (663.7, 781.5, 899, 1043, 1176.6, 1289):
            X = T(x, 0, y0)[0]
            p.tube([(X, y0 - 0.17, zl + 0.2), (X, y0 - 0.17, zf)] + [(X, y - 0.06, z) for y, z in sec], 0.026, C + "tube_b", 5)
    with S.part("tube, panes in front", sun=0, cast=0, line=0) as p:         # what they mirror: one clean streak of light along the whole of it, and a breath of the sky over it
        for h0, h1, mat, a in ((389.6, 397, "pane_c", 526), (398.0, 402.2, "pane_b", 527)):
            p.mark(rect(T(a, 0, y0)[0], T(1368, 0, y0)[0], Z(h1), Z(h0)), y0 - 0.1, C + mat, 0.02)
    with S.part("tube, hoops", sun=0, cast=0, line=0) as p:
        for x in (549, 603, 708.6, 845.7, 966, 1119, 1239, 1351.5):
            X = T(x, 0, y0)[0]
            p.tube([(X, y0 - 0.02, zl + 0.05), (X, y0 - 0.2, zh), (X, y0 - 0.17, zf)] + [(X, y - 0.1, z) for y, z in sec], 0.082, C + "tube_d", 6)


def hoop(p, x, bow, sec, y0, y1, zt, zf, r, mat, back=True):
    """One rib of the tube. It leans: its head stands farther to the left than its foot."""
    X = lambda t: T(x - bow * t, 0, y0)[0]
    q = [(X((z - zf) / (zt - zf) if (z - zf) / (zt - zf) > 0.5 else 0.12 * (z - zf) / (zt - zf)) if False else X(max(0, ((z - zf) / (zt - zf) - 0.35) / 0.65) ** 1.6), y - r, z) for y, z in sec]
    p.tube([(q[0][0], q[0][1], zf - 0.75), (q[0][0], q[0][1] - 0.04, zf - 0.2)] + q, r, mat, 6)
    if back:
        h = [(q[-1][0] - 0.1, y0 + 1.2, zt), (q[-1][0] - 0.55, y0 + 2.3, zt - 0.35), (q[-1][0] - 0.75, y1 - 0.1, zt - 1.2), (q[-1][0] - 0.75, y1, zf)]
        p.tube(h, r * 0.7, C + "tube", 6)


def person(p, x, y, z, h, mat, way=1, walks=True):
    """Somebody far away: one dark shape."""
    q = [(-.17, 0), (-.10, 0), (0.005, .44), (.10, 0), (.17, 0), (.085, .38), (.09, .54), (.135, .50), (.12, .74), (.085, .82), (.045, .835), (.055, .87), (.06, .95), (.02, 1.0), (-.035, .985), (-.05, .92), (-.03, .86), (-.03, .835), (-.09, .81), (-.13, .66), (-.115, .45), (-.075, .46), (-.075, .30)]
    p.mark([(x + way * a * h * 1.25, z + b * h) for a, b in q], y, mat)


def people():
    y0 = 31.9
    z = T(0, 443.5, 31)[2] + 0.02
    with S.part("people in the tube", sun=0, cast=0, line=0) as p:
        for x, y in ((684, y0), (1030, y0 + 1), (1141, y0 + 1), (1297, y0)):
            person(p, T(x, 0, y)[0], y, z, 0.95 if y == y0 else 0.78, C + "people", 1 if x != 1297 else -1)
    for i, (x, dx, secs, start) in enumerate(((920, 12.0, 26, 3), (1176, -9.5, 22, 4))):
        with S.part(f"somebody walks {i}", sun=0, line=0, goes=[dx, 0, secs, 3, start]) as p:
            person(p, T(x, 0, y0)[0] - dx * start / secs, y0, z, 0.98, C + "people", 1 if dx > 0 else -1)


# ================================================================== houses at the foot of the towers
def block(p, x0, x1, y0, y1, d, deep, mat, top=None, side=None):
    """A box whose front is traced: from the height y0 of the picture to y1."""
    a, b = T(x0, y1, d), T(x1, y0, d)
    p.box(a[0], b[0], d, d + deep, a[2], b[2], mat, top=top or mat, left=side or mat, right=side or mat, skip="bk")


def terraces():
    N = C + "house"
    d = 35.0
    with S.part("terraces on the left", sun=0, cast=0, line=0.5) as p:
        block(p, 540, 794, 656, 688, d + 0.35, 0.5, N + "_b", N + "_top")
        block(p, 540, 852, 683, 701.5, d - 0.1, 0.5, N + "_c", N + "_top")
        block(p, 540, 846, 701.5, 800, d + 0.3, 0.5, N)
        for x0, x1, y0 in ((617, 650, 723), (692, 730, 712), (756, 792, 712), (800, 846, 712)):
            block(p, x0, x1, y0, 800, d + 0.26, 0.05, N + "_b")
        for x0, x1, y0 in ((614, 639, 639), (696, 748, 643), (706, 780, 654)):
            block(p, x0, x1, y0, 659, d + 0.5, 0.4, N + "_b", N + "_c")
        for x, w, y0, y1 in ((646, 8, 611, 657), (660, 12, 609, 657), (748, 4, 624, 654), (757, 5, 624, 654), (769, 5, 632, 654)):
            block(p, x - w / 2, x + w / 2, y0, y1, d + 0.55, 0.3, N + "_d")
        block(p, 846, 978, 698.5, 711, d + 0.6, 0.3, N + "_c", N + "_top"); block(p, 868, 1000, 717, 733, d + 0.2, 0.5, N + "_c", N + "_top")
        block(p, 878, 990, 733, 800, d + 0.5, 0.4, N); block(p, 886, 912, 740, 800, d + 0.46, 0.05, N + "_b"); block(p, 950, 975, 735, 800, d + 0.46, 0.05, N + "_c")
        block(p, 838, 880, 732, 740, d + 0.8, 0.3, N + "_c")
    with S.part("terraces on the left, small", sun=0, cast=0, line=0.35) as p:
        for x0, x1, y0, y1 in ((593, 646, 680, 685), (800, 838, 678, 682), (898, 911, 681, 698.5), (917, 943.5, 681, 698.5), (900, 906, 706, 717), (914, 934, 707, 717), (945, 957, 709, 717)):
            block(p, x0, x1, y0, y1, d + 0.15, 0.15, N + "_w")
    with S.part("terraces on the left, lights", sun=0, cast=0, line=0) as p:
        for x0, x1, y0, y1 in ((709, 714, 704, 708), (735, 743, 711, 715.5), (755, 778, 705.5, 707.5), (791, 800, 711, 715.5), (814, 822, 705, 708), (839, 847, 711.5, 714.5)):
            block(p, x0, x1, y0, y1, d - 0.12, 0.05, C + "flame")
        block(p, 773, 786, 718, 800, d + 0.1, 0.05, C + "cyan"); block(p, 594, 602, 706.5, 709.5, d - 0.12, 0.05, C + "cyan"); block(p, 606, 615, 706.5, 709.5, d - 0.12, 0.05, C + "cyan")
    with S.part("terraces on the left, edges", sun=0, cast=0, line=0) as p:
        for x0, x1, y, k in ((540, 794, 656, 0.32), (540, 852, 683, -0.13), (846, 978, 698.5, 0.57), (838, 1000, 717, 0.17), (614, 639, 639, 0.47), (696, 748, 643, 0.47)):
            block(p, x0, x1, y, y + 1.3, d + k, 0.02, N + "_top")
        for x0, x1, y, h, k in ((540, 846, 701.5, 6, 0.24), (846, 978, 711, 4, 0.44), (880, 990, 733, 5, 0.44), (540, 794, 679, 4, 0.33)):
            block(p, x0, x1, y, y + h, d + k, 0.01, N + "_d")
        for x0, x1 in ((619, 624), (695, 700), (724, 727), (759, 763), (803, 807)):
            block(p, x0, x1, 716, 800, d + 0.24, 0.01, N)
        for x0, x1 in ((700, 722), (765, 768), (808, 838)):
            block(p, x0, x1, 731, 732.5, d + 0.23, 0.01, N + "_d")
        for y in (738, 752, 764):
            p.mark(rect(T(500, 0, d - 0.3)[0], T(1010, 0, d - 0.3)[0], T(0, 800, d)[2], T(0, y, d - 0.3)[2]), d - 0.3, C + "mist")
    lines("terraces, thin", N, [([T(x, 611, d + .5), T(x, y, d + .5)], 0.8) for x, y in ((645.5, 600), (657, 595))] + [([T(540, 694, d - .12), T(852, 694, d - .12)], 0.3)] + [([T(x, 702, d + .28), T(x, 790, d + .28)], 0.4) for x in (668, 686, 736, 745)] + [([T(x, 684, d - .12), T(x, 701, d - .12)], 0.4) for x in (683, 726)], sun=0)
    # the terrace house on the right, nearer to us
    d = 30.0
    N = C + "near"
    with S.part("terrace house", sun=0, cast=0, line=0.7) as p:
        block(p, 1461, 1980, 644, 665, d - 0.6, 0.5, N + "_b", N + "_top", N + "_b")
        block(p, 1488, 1980, 616, 646, d - 0.1, 0.5, N + "_c", N + "_top")
        block(p, 1553, 1980, 581, 618, d + 0.5, 0.4, N + "_d", N + "_top", N + "_b")
        block(p, 1605, 1980, 566.6, 581, d + 1.0, 0.5, N + "_c", N + "_top")
        block(p, 1479, 1980, 665, 900, d + 0.4, 0.5, N, side=N + "_b")
        for x0, x1, y0, m in ((1503, 1517, 671, "_c"), (1517, 1581, 684, "_b"), (1615, 1660, 671, "_b"), (1672, 1760, 684, "_b")):
            block(p, x0, x1, y0, 900, d + 0.36, 0.05, N + m)
        for x0, x1 in ((1537, 1541), (1551, 1557), (1530, 1532)):
            block(p, x0, x1, 684, 900, d + 0.32, 0.05, N + "_d")
        block(p, 1518, 1581, 672, 681, d + 0.3, 0.1, N + "_d")
        for x0, x1, y0, y1, m in ((1605, 1640, 560, 567, "_c"), (1572, 1601, 573, 581, "_c"), (1506.5, 1548, 610, 618, "_c"), (1650, 1700, 554, 567, "_d")):
            block(p, x0, x1, y0, y1, d + 1.1, 0.3, N + m, N + "_top")
    with S.part("terrace house, small", sun=0, cast=0, line=0.4) as p:
        N = C + "house"
        block(p, 1595, 1657, 584, 588, d + 0.42, 0.05, N + "_w")
        for x0, x1, y0, y1 in ((1521, 1553, 598, 616), (1560, 1566, 598, 615), (1571, 1590, 569, 573)):
            block(p, x0, x1, y0, y1, d + 0.44, 0.05, N + "_w")
    with S.part("terrace house, lights", sun=0, cast=0, line=0) as p:
        block(p, 1581, 1592, 645.8, 900, d - 0.62, 0.02, C + "cyan"); block(p, 1597, 1606.5, 645.8, 900, d - 0.62, 0.02, C + "cyan")
        block(p, 1572, 1575, 612, 616, d + 0.4, 0.05, C + "flame")


# ================================================================== the globe, its ring, the aircraft
GX, GY, GZ, GR = 23.0, 50.0, 21.62, 7.66


def globe():
    S.hologram("globe", "globe", GX, GY, GZ - GR, 2 * GR, "amber", spin=0, seen_from=11.55, rings=False)
    S.hologram("globe ring", "globe_ring", GX, GY, GZ - GR, 2 * GR, "amber")          # no seen_from: it would close to a line sooner


def sky():
    x, z = T(1232, 0, GY)[0], T(0, 293.5, GY)[2]
    dx, secs, start = 60.0, 75, 32.0
    u, go = x - dx * (start + 2.5) / secs, [dx, 0, secs, 20, start]
    S.figure("aircraft", "aircraft", u, GY, z - 0.31, 0.62, dict(deep=C + "plane_b", mid=C + "plane", light=C + "plane", line=C + "plane_c"), goes=go)    # its trail is in it


def high_clouds():
    """Thin streaks high in the sky over the ramp and the airfield. They stand behind the right far tower: from the first deck nobody sees them."""
    with S.part("high clouds", sun=0, cast=0, line=0) as p:
        for i, (x, z, long, high, up, m) in enumerate(((58, 13.6, 15, .34, .05, "cloud"), (63, 14.5, 9, .20, .05, "cloud_b"), (66.5, 19.6, 17, .42, .06, "cloud"), (62, 20.6, 10, .22, .06, "cloud_b"), (73, 18.7, 8, .16, .06, "cloud_b"),
                                                       (62, 34.0, 20, .50, .05, "cloud"), (68, 35.4, 12, .26, .05, "cloud_b"), (57, 32.9, 8, .18, .05, "cloud_b"), (76, 44.0, 18, .46, .06, "cloud"), (70, 45.3, 10, .22, .06, "cloud_b"))):
            n = 12; q = []
            for side in (1, -1):
                for j in (range(n + 1) if side > 0 else range(n - 1, 0, -1)):
                    t = j / n; h = high * math.sin(math.pi * t ** .7) * (1 if side > 0 else .55) * (1 + .22 * math.sin(7 * t + i)); q.append((x + long * (t - .5), z + up * long * (t - .5) + side * h * .5 + .10 * math.sin(5 * t + 2 * i)))
            p.mark(q, 47 + .2 * i, C + m)


# ================================================================== the white bridge: floors, cut faces, rails
def top(p, a, b, yb, z, mat, dl=0.0, dr=0.0, hole=None):
    """The top of a floor from x a to b, its ends dl and dr farther to the right at the back. hole=(from, to): there its back row is polished, see polished()."""
    xl, xr = (lambda y: a + dl * (y - F) / (yb - F)), (lambda y: b + dr * (y - F) / (yb - F))
    y0, y1, y2, y3 = F + RIM, ROW, yb - 0.18, yb - RIM
    if not hole:
        flat(p, [(xl(y0), y0, z), (xr(y0), y0, z), (xr(y3), y3, z), (xl(y3), y3, z)], mat); return
    u, v = hole
    flat(p, [(xl(y0), y0, z), (xr(y0), y0, z), (xr(y1), y1, z), (xl(y1), y1, z)], mat); flat(p, [(xl(y2), y2, z), (xr(y2), y2, z), (xr(y3), y3, z), (xl(y3), y3, z)], mat)
    flat(p, [(xl(y1), y1, z), (u, y1, z), (u, y2, z), (xl(y2), y2, z)], mat); flat(p, [(v, y1, z), (xr(y1), y1, z), (xr(y2), y2, z), (v, y2, z)], mat)


def cut_face(name, x, yb, dx, z, low, way, zb=None, lb=None, line=.34):
    """One end of a floor at a gap of the bridge: the thickness of the deck. Pale stone, one thin line of light goes round from its front. It leans like the towers.
    way: 1 it faces right (into the sun), -1 left. zb, lb: its upper and lower edge at the back, where they differ from those in front. The lower one stays level up to y 1."""
    zb, lb = z if zb is None else zb, low if lb is None else lb; t1 = (1.0 - F) / (yb - F)
    up = lambda t: z + (zb - z) * t
    dn = lambda t: low + (lb - low) * max(0.0, (t - t1) / (1 - t1))
    at = lambda t, h, k=0.0: (x + dx * t + way * k, F + (yb - F) * t, h)
    with S.part(name, sun=0, cast=0, line=0.8) as p:
        sk = Skin(p, (x + way * 60, -6, z)); sk.face([at(0, low), at(t1, low), at(1, dn(1)), at(1, up(1)), at(0, z)], C + ("white_b" if way > 0 else "shade_w"))
    with S.part(name + ", light", sun=0, cast=0, line=0) as p:
        sk = Skin(p, (x + way * 60, -6, z)); g = lambda t, h: at(t, dn(t) + (up(t) - dn(t)) * h, .015); k = .10 / (z - low); h = line / (z - low)
        sk.face([g(0, h), g(1, h), g(1, h + k), g(0, h + k)], C + "cyan")


def end_edge(name, x, yb, dx, z, side, h=.42, zb=None):
    """Where a deck ends: a thin bright edge, on the floor along the cut and down its front. side: 1 the deck ends on its right, -1 on its left."""
    w = -side * .17; zb = z if zb is None else zb; at = lambda t, u, k: (x + dx * t + u, F + (yb - F) * t, z + (zb - z) * t + k)
    with S.part(name, floor=1, sun=0, cast=0, line=0) as p:
        flat(p, [at(.022, 0, .012), at(.985, 0, .012), at(.985, w, .012), at(.022, w, .012)], C + "amber")
        a, b = sorted((x, x + w)); p.poly([(a, F - .008, z - h), (b, F - .008, z - h), (b, F - .008, z + .004), (a, F - .008, z + .004)], C + "amber")


def leaf_up(name, x, y0, y1, z, long, way):
    """The leaf of a drawbridge that stands up at the end of a deck, behind her: a girder in stripes, two rails, a strut that holds it. way: 1 the deck lies to its right, -1 to its left."""
    a = math.radians(9); u, n = Vector((way * math.sin(a), 0, math.cos(a))), Vector((way * math.cos(a), 0, -math.sin(a))); o = Vector((x, 0, z))
    q = lambda t, k, y: tuple(o + u * t + n * k + Vector((0, y, 0)))
    def beam(p, t0, t1, k0, k1, ya, yb, mat, side=None):
        p.extrude([q(t0, k0, 0)[::2], q(t1, k0, 0)[::2], q(t1, k1, 0)[::2], q(t0, k1, 0)[::2]], "xz", ya, yb, C + mat, side=C + (side or mat))
    with S.part(name, sun=0, cast=0, line=.7) as p:
        beam(p, .1, long, 0, .20, y0, y1, "white", "shade_w")
        beam(p, .1, long, .20, .27, y0 + .06, y1 - .06, "steel_c")           # what one walks on when it is down
        for y in (y0 + .06, y1 - .11):
            beam(p, .35, long - .1, 1.12, 1.19, y, y + .06, "rib"); beam(p, .35, long - .1, .70, .75, y, y + .05, "rib")
            for t in [.35 + (long - .52) * i / 4 for i in range(5)]:
                beam(p, t, t + .07, .27, 1.12, y, y + .06, "rib")
    with S.part(name + ", stripes", sun=0, cast=0, line=0) as p:
        m = 9
        for i in range(0, m, 2):
            t0, t1 = .1 + (long - .1) * i / m, .1 + (long - .1) * (i + 1) / m; p.mark([q(t0, .01, 0)[::2], q(t1, .01, 0)[::2], q(t1, .19, 0)[::2], q(t0, .19, 0)[::2]], y0, C + "sock", .008)
    with S.part(name + ", hinge", sun=0, cast=0, line=.6) as p:
        p.cyl((x + way * .12, y0 - .10, z + .16), (x + way * .12, y1 + .1, z + .16), .20, C + "steel_c", 12); p.box(min(x, x + way * .9), max(x, x + way * .9), y0 + .1, y1 - .1, z, z + .14, C + "steel_c")
        e = Vector((x + way * 1.55, (y0 + y1) / 2, z + .1)); m = Vector(q(long * .46, .2, (y0 + y1) / 2)); p.cyl(tuple(e), tuple(e.lerp(m, .55)), .09, C + "steel_c", 8); p.cyl(tuple(e.lerp(m, .5)), tuple(m), .05, C + "steel_p", 8)
        p.box(min(x + way * 1.35, x + way * 1.8), max(x + way * 1.35, x + way * 1.8), y0 + .25, y1 - .25, z, z + .16, C + "steel_c")
    with S.part(name + ", lamp", sun=0, cast=0, line=.4) as p:
        v = q(long, .1, 0); p.box(v[0] - .12, v[0] + .12, y0 + .1, y0 + .34, v[2] - .02, v[2] + .20, C + "amber")


def glows(name, spots, z):
    """The small amber lamps of the way, on the back edge of a floor."""
    with S.part(name, cast=0) as p:
        for x, y in spots:
            lamp(p, x, y, z)


RIBS = [(9.0, 16.0), (13.0, 16.0), (25.6, 34.0), (29.6, 34.0), (33.5, 34.0)]


def gallery():
    """The glass gallery in the belly of the bridge: two arms, open towards us, a gap between them."""
    z, low, yb = GAL, GAL - 1, 4.0
    for name, a, b, dl, dr, hole, lamps, bands in (("gallery, left arm", 8.0, 16.0, 0, 1.2, (10.0, 15.3), (10.7, 14.4), ((8.0, 9.4, .9, "deck_w"), (12.0, 13.1, .9, "deck_l"))),
                                                   ("gallery, right arm", 21.0, 34.0, 1.2, 0, (23.9, 32.2), (24.6, 28.2, 31.6), ((25.2, 26.6, .9, "deck_l"), (30.4, 31.2, .9, "deck_l")))):
        with S.part(name + ", top", floor=1, cast=0, line=0.32) as p:
            top(p, a, b, yb, z, C + "deck", dl, dr, hole)
        with S.part(name, floor=1, cast=0) as p:
            sk = Skin(p, (20, -40, 16)); r = RIM
            sk.face([(a, F, z - r), (b, F, z - r), (b, F + r, z), (a, F + r, z)], C + "edge")
            sk.face([(a, F, z - .42), (b, F, z - .42), (b, F, z - r), (a, F, z - r)], C + "front")
            sk.face([(a, F + .1, low), (b, F + .1, low), (b, F + .1, z - .42), (a, F + .1, z - .42)], C + "works")
            roof(p, [(a, F, z - .42), (b, F, z - .42), (b, F + .1, z - .42), (a, F + .1, z - .42)], C + "works")
            roof(p, [(a, F + .1, low), (b, F + .1, low), (b + dr, yb, low), (a + dl, yb, low)], C + "belly")
        polished(name + ", polished row", a + dl + .02, b + dr - .04, yb - 0.11, C + "deck", lamps, bands, z, .95)
        glows(name + ", lamps", [(x, yb + .02) for x in lamps], z)
        q = [([(x, F + .12, z + .004), (x, yb - .1, z + .004)], .62) for x in ((11.2, 14.0) if a < 10 else (25.0, 29.0, 33.0))] + [([(x, F - .008, z - .13), (x, F - .008, z - .41)], .5) for x in ((11.2, 14.0) if a < 10 else (25.0, 29.0, 33.0))]
        lines(name + ", joints", C + "front", q, floor=1)
    cut_face("gallery, cut on the left", 16.0, yb, 1.2, z, low, 1)
    cut_face("gallery, cut on the right", 21.0, yb, 1.2, z, low, -1)
    # what stands on it: a rib every four cells that bends over into the hull, a rail, glass
    y = yb + .12
    bow = [(y, z), (y, z + 3.4), (y - .06, z + 4.2), (y - .30, z + 5.0), (y - .85, z + 5.75), (y - 1.6, z + 6.3)]
    with S.part("gallery, glass", sun=0, cast=0, line=0) as p:
        for a, b in ((8.0, 16.9), (22.4, 34.0)):
            for (y0, z0), (y1, z1) in zip(bow, bow[1:]):
                p.poly([(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], C + "glass_g")
        for x, w in ((10.0, 1.3), (11.8, .4), (25.6, 1.6), (27.5, .4), (30.2, 1.0)):     # what the glass mirrors: broad slanted bands
            p.poly([(x, y - .02, z), (x + w, y - .02, z), (x + w + 1.5, y - .02, z + 3.4), (x + 1.5, y - .02, z + 3.4)], C + "glass_l")
    with S.part("gallery, ribs", cast=0, line=0.6) as p:
        for x, _ in RIBS:
            p.tube([(x, y - .02, z)] + [(x, a - .1, b) for a, b in bow[1:]], .125, C + "rib", 8)
            p.box(x - .22, x + .22, y - .22, y + .1, z, z + .1, C + "rib", skip="b")
    with S.part("gallery, rail", cast=0, line=0.4) as p:
        for a, b in ((8.0, 16.6), (23.4, 34.0)):
            p.box(a, b, y - .16, y - .08, z + 1.12, z + 1.20, C + "rib"); p.box(a, b, y - .05, y + .05, z, z + .10, C + "rib", skip="b")


def joint():
    """The gap in the bridge: it runs through both floors, clear sky from edge to edge. The gangway of each floor stands up at one side, always at the side she comes from."""
    leaf_up("gap of the gallery, leaf", 22.02, 2.85, 3.85, GAL, 4.3, 1)
    leaf_up("gap of the back, leaf", 21.0, 4.1, 5.2, BACK, 4.3, -1)
    # behind this gap the glass tube over the city lies as high as her floor and would look like a way across: there it sinks into haze
    with S.part("gap of the gallery, haze", sun=0, cast=0, line=0) as p:
        for i, (a, b) in enumerate(((11.94, 13.26), (11.86, 13.16), (11.79, 13.08), (11.73, 13.02))):
            p.poly([(x_, 4.4 - .03 * i, z_) for x_, z_ in ((16.6, a), (22.6, a), (22.6, 12.98), (21.9, b), (17.5, b), (16.6, 12.98))], C + "gap_mist")
    end_edge("gap of the gallery, left edge", 16.0, 4.0, 1.2, GAL, 1); end_edge("gap of the gallery, right edge", 21.0, 4.0, 1.2, GAL, -1)
    end_edge("gap of the back, left edge", 20.0, 5.6, 1.2, BACK, 1, .62); end_edge("gap of the back, right edge", 25.0, 5.6, 1.2, TIP, -1, .62, TIP + .4)


def hull():
    """The white bridge itself. Its front runs through many pictures: a lit upper edge, joints, one thin line of light near its foot, else calm."""
    yb, foot = 5.6, 19.0
    arms = (("hull, left arm", [(8.0, BACK), (20.0, BACK)], 0.0, 1.2, (12.8, 19.2), (11.2, 17.2)), ("hull, right arm", [(25.0, TIP), (28.0, BACK), (35.0, BACK), (38.0, HALL)], 1.2, 0.0, (26.7, 29.7, 32.7), (28.0, 34.0)))
    for name, L, dl, dr, lamps, joints in arms:
        a, b = L[0][0], L[-1][0]; n = len(L)
        off = [dl if i == 0 else dr if i == n - 1 else 0.0 for i in range(n)]
        at = lambda x: next((z0 + (z1 - z0) * (x - x0) / (x1 - x0) for (x0, z0), (x1, z1) in zip(L, L[1:]) if x0 <= x <= x1), L[-1][1])
        r = RIM
        with S.part(name + ", back", floor=1, cast=0, line=0.5) as p:
            k = Skin(p, (20, -30, 60))
            for i in range(n - 1):
                (x0, z0), (x1, z1) = L[i], L[i + 1]; f = r / (yb - F)
                k.face([(x0 + off[i] * f, F + r, at(x0 + off[i] * f)), (x1 + off[i + 1] * f, F + r, at(x1 + off[i + 1] * f)), (x1 + off[i + 1], yb, at(x1 + off[i + 1])), (x0 + off[i], yb, at(x0 + off[i]))], C + "deck")
        with S.part(name, floor=1, cast=0) as p:
            k = Skin(p, (20, -60, 21))
            for (x0, z0), (x1, z1) in zip(L, L[1:]):
                k.face([(x0, F, z0 - r), (x1, F, z1 - r), (x1, F + r, z1), (x0, F + r, z0)], C + "edge")
            k.face([(x, F, z - r) for x, z in L] + [(b, F, foot + .30), (a, F, foot + .30)], C + "white")
            k.face([(a, F, foot + .30), (b, F, foot + .30), (b, F + .16, foot), (a, F + .16, foot)], C + "hull_low")
            roof(p, [(a, F + .16, foot), (b, F + .16, foot), (b, 1.0, foot), (a, 1.0, foot)], C + "belly")
            Skin(p, (20, -10, -20)).face([(a, 1.0, foot), (b, 1.0, foot), (b + dr, yb, 20.3), (a + dl, yb, min(20.3, at(a + dl) - .12))], C + "belly")
        with S.part(name + ", lights", sun=0, cast=0, line=0) as p:
            p.poly([(x, F - .006, z - r - h) for h, s in ((.20, 1), (0, -1)) for x, z in L[::s]], C + "white_b")
            p.box(a + .02, b - .02, F - .012, F, foot + .34, foot + .44, C + "cyan", skip="k")
            for x in joints:
                z = at(x) - .72 if a > 20 else 20.28
                p.box(x - .62, x - .28, F - .01, F, z, z + .10, C + "slot", skip="k"); p.box(x + .18, x + .36, F - .01, F, z - .05, z + .13, C + "cyan", skip="k")
        q = [([(x, F - .012, at(x) - .02), (x, F - .012, foot + .02)], .75) for x in joints]
        q += [([(x, F + .12, at(x) + .004), (x, yb - .05, at(x) + .004)], .6) for x in joints + ((31.0,) if a > 20 else (14.2,))]
        lines(name + ", joints", C + "white", q)
        for x in lamps:
            glows(name + f", lamp {x}", [(x, yb - .35)], at(x + .2) if at(x) != BACK else BACK)
    cut_face("hull, cut on the left", 20.0, yb, 1.2, BACK, foot + .02, 1, BACK, 20.3)
    cut_face("hull, cut on the right", 25.0, yb, 1.2, TIP, foot + .02, -1, TIP + .4, 20.28)


# ================================================================== the lamp that throws the globe over the city
def lamp_house():
    z = GAL
    with S.part("lamp, wall") as p:                                            # white, with a large sign on it
        p.box(-34, 4, F, 5, 12, 48, C + "wall_l", skip="br")
    lines("lamp, wall, joints", C + "wall_l", [([(-34, F - .01, h), (4, F - .01, h)], .5) for h in (17.55, 22.1, 26.65, 31.2, 35.7)] + [([(1.55, F - .01, 12), (1.55, F - .01, 48)], .5)])
    with S.part("lamp, wall in the light", sun=0, cast=0, tuck=1) as p:
        sk = Skin(p, (40, 0, 20))
        for z0, z1, m in ((12, 13, "belly"), (13, 28.6, "amber_w"), (28.6, 48, "white")):
            sk.face([(4, F, z0), (4, 5, z0), (4, 5, z1), (4, F, z1)], C + m)
    with S.part("lamp, floor", floor=1, cast=0) as p:
        sk = Skin(p, (12, -40, 20)); low = z - 1
        sk.face([(4, F + .02, low), (8, F + .02, low), (8, F + .02, z - .28), (4, F + .02, z - .28)], C + "works")
        roof(p, [(2, F, low), (8, F, low), (8, 4, low), (2, 4, low)], C + "belly")
        flat(p, [(4, F + .02, z - .30), (8, F + .02, z - .30), (8, 5, z - .30), (4, 5, z - .30)], C + "amber_w")
    with S.part("lamp, lens", floor=1, sun=0, cast=0, line=0.5) as p:           # the light itself, under the glass of the lift
        for r, m in ((1.62, "brass"), (1.45, "flame_b"), (.95, "flame_w")):
            flat(p, [(*q, z - .285 + (1.7 - r) * .02) for q in oval(6.0, 1.35, r, r * .92, 40)], C + m)
    with S.part("lamp, shaft", sun=0, cast=0) as p:                            # the dark back of the light: over its cap the beam goes out
        p.box(2.6, 7.9, 5.02, 7.5, 12, 27.2, C + "shaft", skip="kb", right=C + "shaft_b")
    with S.part("lamp, shaft, ribs", sun=0, cast=0, line=0) as p:
        for x in (4.9, 5.75, 6.6, 7.3):
            p.box(x, x + .09, 4.96, 5.02, 13, 27.2, C + "shaft_c", skip="kbt")
        for h in (17.55, 22.1):
            p.box(4.0, 7.9, 4.95, 5.02, h, h + .07, C + "shaft_b", skip="kb")
    with S.part("lamp, cap", cast=0) as p:
        p.extrude([(4.75, 27.2), (4.75, 27.32), (5.5, 27.95), (7.7, 27.95), (7.7, 27.2)], "yz", 4.0, 8.25, C + "white", front=C + "white_b")
    with S.part("lamp, three lamps under the mirror", sun=0, cast=0, line=.6) as p:
        for x in (4.85, 6.1, 7.35):
            p.lathe(x, 5.35, [(.30, 27.3), (.30, 27.75), (.46, 28.05), (.46, 28.35)], C + "brass", 14); p.lathe(x, 5.35, [(.50, 28.30), (.50, 28.42)], C + "flame_w", 14)
    with S.part("lamp, tower behind", sun=0, cast=0) as p:                     # the shaft of the glass house goes on up behind it
        p.box(1.0, 6.0, 8.4, 11.0, 12, 46, C + "night", skip="kb", right=C + "in")
    with S.part("lamp, tower behind, ribs", sun=0, cast=0, line=0) as p:
        for x in (4.3, 4.9, 5.5):
            p.box(x, x + .07, 8.34, 8.4, 27, 46, C + "in_c", skip="kbt")
    # the mirror: a white dish that leans, on two struts
    M = [(3.9, .5, 27.75), (7.9, .5, 28.75), (8.4, 4.4, 32.0), (4.4, 4.4, 31.0)]
    with S.part("lamp, struts", cast=0, line=0.7) as p:
        for a, b in (((4.6, 5.1, 27.7), (4.7, 4.3, 30.9)), ((8.0, 5.1, 27.7), (8.35, 4.35, 31.8))):
            p.cyl(a, b, .085, C + "rib", 8)
    with S.part("lamp, mirror", sun=0, cast=0, line=1) as p:
        n = (Vector(M[1]) - Vector(M[0])).cross(Vector(M[3]) - Vector(M[0])).normalized() * -.10
        sk = Skin(p, (12, -30, 20)); sk.face(M, C + "dish")
        b = [tuple(Vector(q) - n) for q in M]
        for i in range(4):
            j = (i + 1) % 4; sk.face([M[i], M[j], b[j], b[i]], C + "dish_b")
        sk.face(b, C + "dish_b", eye=(6, 40, 60))
    with S.part("lamp, frame of the mirror", sun=0, cast=0, line=0.5) as p:
        for i in range(4):
            p.cyl(M[i], M[(i + 1) % 4], .075, C + "dish_b", 6)
    with S.part("lamp, light on the mirror", sun=0, cast=0, line=0) as p:
        m = lambda u, v: tuple(Vector(M[0]).lerp(Vector(M[1]), u).lerp(Vector(M[3]).lerp(Vector(M[2]), u), v) + Vector((0, -.03, -.01)))
        Skin(p, (12, -30, 20)).face([m(.5 + .34 * math.cos(a), .5 + .36 * math.sin(a)) for a in [math.tau * i / 28 for i in range(28)]], C + "flame_w")
    # the column of light. All of it stands behind her
    with S.part("lamp, column of light", sun=0, cast=0, line=0) as p:
        for i, (x0, x1, top_, m) in enumerate(((4.02, 8.0, 27.9, "col_c"), (4.02, 7.5, 28.0, "col_b"), (4.02, 7.0, 28.1, "col_b"), (4.02, 6.4, 28.1, "col_c"), (4.02, 5.8, 28.1, "col_c"))):
            p.poly([(x0, 4.6 - i * .02, z), (x1, 4.6 - i * .02, z), (x1, 4.6 - i * .02, top_ + 1.2), (x0, 4.6 - i * .02, top_ + 1.2)], C + m)
        for i, w in enumerate((1.75, 1.35)):
            p.poly([(6 - w, 2.9 - i * .02, z), (6 + w, 2.9 - i * .02, z), (6 + w, 2.9 - i * .02, 29.4), (6 - w, 2.9 - i * .02, 29.0)], C + "col_c")
    for i in range(5):                                                         # rings of light that glide up in it, without an end
        with S.part(f"lamp, ring of light {i}", sun=0, cast=0, line=0, goes=[0, 2.9, 5.2, 0, 0]) as p:
            q = [(*v, z + .35 + 2.9 * i) for v in oval(6.0, 1.6, 1.8, 1.15, 44)]
            p.tube(q + q[:2], .022, C + "ring_l", 3, False)
    # the light goes on to the globe over the city
    with S.part("lamp, beam", sun=0, cast=0, line=0) as p:
        A = lambda t, s, w: (6 + (GX - 6) * t, 4.5 + 45.5 * t, 30.4 + (GZ - 30.4) * t + s * w * (1.35 + 4.4 * t))
        for w, k in ((1.0, 0), (.72, .05)):
            u0, u1 = (.5 - w / 2), (.5 + w / 2); e = lambda u: tuple(Vector((7.9, .5, 28.75)).lerp(Vector((8.4, 4.4, 32.0)), u))
            q = [(e(u0), e(u1))] + [(A(t, -1, w), A(t, 1, w)) for t in [.115 + .0386 * j for j in range(13)]]
            for i in range(13):
                (a, b), (c, d) = q[i], q[i + 1]; o = Vector((0, k, 0))
                for t in ((a, c, d), (a, d, b)):
                    Skin(p, (12, -60, 24)).face([tuple(Vector(v) + o) for v in t], C + f"beam_{i}")
    # what it is the picture of: a child's paper lantern on a thread
    x, y, h, r = 6.0, 2.2, 24.0, .78
    with S.part("lantern, breath of light", sun=0, cast=0, line=0) as p:
        for i, k in enumerate((1.9, 1.45)):
            p.mark(circle(x, h, r * k, 40), y + .75 - i * .02, C + "col_c")
    with S.part("lantern, thread", sun=0, cast=0, line=0) as p:
        p.box(x - .016, x + .016, y - .016, y + .016, h + r, 29.55, C + "steel_b", skip="tb")
    S.figure("lantern", "globe", x, y, h - r, 2 * r, dict(deep=C + "paper_d", mid=C + "paper", light=C + "paper_l", line=C + "paper_w"))
    pts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source", "holo", "globe_ring.json")))["points"]
    m = [tuple(sum(q[i] for q in pts[j:j + 6]) / 6 for i in range(3)) for j in range(0, len(pts), 18)]   # the middle of the big one's ring
    with S.part("lantern, ring", sun=0, cast=0, line=0) as p:
        q = [(x + a * 2 * r, y + b * 2 * r, h - r + c * 2 * r) for a, b, c in m]; p.tube(q + q[:2], .034, C + "card", 5, False)
    # the lift: a plate of light. A white frame, small arrows in its front, two posts with a rail at its back
    with S.part("lift 2, plate", lift=1, sun=0, cast=0) as p:
        p.box(4.06, 7.94, F, 4.3, z - .24, z, C + "amber_f", front=C + "white_b", left=C + "white", right=C + "white", bottom=C + "flame_b")
    with S.part("lift 2, glass in the plate", lift=1, sun=0, cast=0, line=0.4) as p:
        flat(p, [(*q, z + .006) for q in oval(6.0, 1.35, 1.5, 1.38, 40)], C + "flame_b")
        flat(p, [(*q, z + .010) for q in oval(6.0, 1.35, 1.1, 1.0, 40)], C + "flame_w")
    lift_arrows("lift 2", 1, (5.1, 6.0, 6.9), z, .22, 1)
    with S.part("lift 2, rail", lift=1, cast=0, line=0.5) as p:
        for x in (4.3, 7.7):
            p.box(x - .05, x + .05, 4.1, 4.2, z, z + 1.15, C + "white_b", skip="b")
        p.box(4.25, 7.75, 4.1, 4.18, z + 1.1, z + 1.2, C + "white_b")


def lift_arrows(name, n, xs, z, w, way):
    """Three small arrows in the front of a lift's plate. way: 1 up in the room as it is built and down in the turned one, -1 the other way round."""
    for when, up in ((1, way), (2, -way)):
        with S.part(f"{name}, arrows {when}", lift=n, when=when, sun=0, cast=0, line=0) as p:
            for x in xs:
                q = [(-w, -.21), (0, -.08), (w, -.21), (w, -.15), (0, -.02), (-w, -.15)]
                p.mark([(x + a, z + (b if up > 0 else -.23 - b)) for a, b in q], F - .004, C + "steel_c", .01)


def up_arrow(p, x, z, k, y, mat, way="up"):
    """A broad arrow, k high (or long). x, z: its middle."""
    q = [(-.17, -.5), (.17, -.5), (.17, 0), (.42, 0), (0, .5), (-.42, 0), (-.17, 0)]
    turn = dict(up=lambda a, b: (a, b), down=lambda a, b: (-a, -b), left=lambda a, b: (-b, a), right=lambda a, b: (b, -a))[way]
    p.mark([(x + k * turn(a, b)[0], z + k * turn(a, b)[1]) for a, b in q], y, mat)


def folk(name, x, y, z, k, parts, **how):
    """Somebody who stands and looks: flat shapes behind each other, each with its ink. parts: (material, outline in shares of the height k), the nearest last."""
    with S.part(name, sun=0, cast=0, line=0.55, **how) as p:
        for i, (m, q) in enumerate(parts):
            p.mark([(x + k * a, z + k * b) for a, b in q], y - i * .012, m)


def round_(x, z, rx, rz=None, n=14, a0=0, a1=360):
    return [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + (rz or rx) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + (a1 - a0 < 360))]


def rounded_(q, n=2):
    """A closed outline with its corners taken off."""
    for _ in range(n):
        q = [v for a, b in zip(q, q[1:] + q[:1]) for v in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))]
    return q


SKINS = ("skin", "skin_b", "skin_c")


def human(name, x, y, z, k, pose="stand", coat="coat", legs="trousers", hair="hair", skin="skin", way=1, bag=None, foot=0.0, long=False, **how):
    """Somebody drawn flat, k high. pose: stand (from the front), walk (from the side, with a case on wheels), sit, back (from behind), wave.
    way: 1 looks to the right, -1 to the left. bag: the row of what they carry. long: a coat to the knees. foot: only what is above this share of the height."""
    r = rounded_; c, d = coat, coat + "_d"; P = []
    add = lambda m, q, n=2: P.append((C + m, [(way * a, max(b, foot)) for a, b in (r(q, n) if n else q)]))
    head = lambda u, v: (add(skin, [(u - .045, v - .055), (u - .052, v + .01), (u - .035, v + .05), (u + .035, v + .05), (u + .052, v + .01), (u + .045, v - .055), (u, v - .075)]))
    if pose in ("stand", "wave", "back"):
        if not foot:
            add(legs, [(-.095, .50), (.004, .50), (.0, .28), (-.018, .03), (-.082, .03), (-.10, .28)], 1); add(legs, [(-.004, .50), (.095, .50), (.10, .28), (.086, .03), (.022, .03), (.0, .28)], 1)
            add("shoe", [(-.105, 0), (-.095, .05), (-.02, .05), (-.012, 0)], 1); add("shoe", [(.012, 0), (.02, .05), (.10, .05), (.115, 0)], 1)
        for q in (-1, 1):                                                    # the arms first: the coat lies over them
            if pose == "wave" and q > 0:
                add(c, [(.07, .82), (.12, .84), (.215, .99), (.20, 1.03), (.165, 1.02), (.06, .75)], 1); add(skin, [(.165, 1.03), (.20, 1.02), (.225, 1.07), (.20, 1.09)], 1); continue
            add(skin, [(q * .115, .45), (q * .155, .45), (q * .155, .405), (q * .125, .40)], 1)
            add(c if q < 0 else d, [(q * .085, .82), (q * .135, .78), (q * .160, .64), (q * .163, .45), (q * .112, .45), (q * .10, .66)], 1)
        hem = .27 if long else .43
        add(skin, [(-.028, .79), (-.028, .87), (.028, .87), (.028, .79)], 0)
        add(c, [(-.105, hem), (-.110, .56), (-.092, .65), (-.118, .75), (-.10, .815), (-.04, .845), (.04, .845), (.10, .815), (.118, .75), (.092, .65), (.110, .56), (.105, hem)], 1)
        add(d, [(.045, hem + .012), (.055, .60), (.040, .70), (.062, .80), (.098, .80), (.108, .75), (.084, .65), (.100, .56), (.095, hem + .012)], 1)
        if pose != "back":
            add("shirt", [(-.028, .842), (0, .74), (.028, .842)], 0)
        head(0, .925)
        if pose == "back":
            add(hair, [(-.056, .885), (-.062, .95), (-.03, .995), (.03, .995), (.062, .95), (.056, .885), (.03, .865), (-.03, .865)], 2)
        else:
            add(hair, [(-.058, .915), (-.064, .965), (-.035, 1.0), (.035, 1.0), (.064, .965), (.058, .915), (.040, .952), (-.015, .945), (-.045, .955)], 1)
        if bag and not foot:                                                 # a small case held in one hand
            add(bag, [(-.245, .13), (-.245, .37), (-.085, .37), (-.085, .13)], 1); add("shoe", [(-.190, .37), (-.185, .405), (-.145, .405), (-.140, .37)], 0)
    elif pose == "walk":
        add(d, [(.05, .77), (.085, .72), (.125, .60), (.165, .52), (.145, .485), (.095, .54), (.05, .64)], 1); add(skin, [(.145, .52), (.17, .535), (.185, .50), (.16, .48)], 1)
        add(legs, [(-.075, .49), (.03, .49), (.01, .30), (-.075, .11), (-.105, .055), (-.15, .085), (-.10, .20), (-.07, .33)], 1); add("shoe", [(-.155, .09), (-.105, .045), (-.085, .0), (-.125, .005), (-.175, .055)], 1)
        add(legs, [(-.045, .49), (.075, .49), (.105, .29), (.145, .05), (.095, .04), (.045, .27), (-.02, .42)], 1); add("shoe", [(.095, 0), (.095, .055), (.15, .055), (.205, .02), (.205, 0)], 1)
        hem = .30 if long else .43
        add(skin, [(-.02, .79), (-.015, .87), (.04, .87), (.035, .79)], 0)
        add(c, [(-.085, hem), (-.09, .58), (-.082, .74), (-.045, .83), (.03, .84), (.07, .78), (.078, .62), (.085, hem)], 1)
        add(d, [(-.076, hem + .012), (-.080, .58), (-.072, .73), (-.042, .80), (-.040, .60), (-.030, hem + .012)], 1)
        add(skin, [(-.02, .885), (-.035, .95), (.02, .985), (.062, .955), (.064, .925), (.078, .905), (.062, .892), (.055, .862), (.02, .855)], 1)
        add(hair, [(.066, .955), (.05, .995), (-.01, 1.008), (-.058, .975), (-.062, .90), (-.035, .862), (-.012, .875), (-.012, .925), (.02, .955)], 1)
        add(c, [(-.035, .79), (.015, .77), (-.005, .64), (-.085, .53), (-.115, .555), (-.055, .66)], 1); add(skin, [(-.09, .56), (-.115, .525), (-.145, .525), (-.12, .565)], 1)
        if bag:
            add("shoe", [(-.142, .535), (-.128, .535), (-.215, .34), (-.229, .34)], 0); add(bag, [(-.385, .035), (-.385, .355), (-.205, .355), (-.205, .035)], 1)
            add("shoe", [(-.372, 0), (-.372, .035), (-.340, .035), (-.340, 0)], 0); add("shoe", [(-.250, 0), (-.250, .035), (-.218, .035), (-.218, 0)], 0)
            for a in (-.34, -.295, -.25):
                add("case_l", [(a - .004, .08), (a - .004, .31), (a + .004, .31), (a + .004, .08)], 0)
    elif pose == "sit":
        add(legs, [(-.06, .245), (-.06, .345), (.17, .35), (.225, .32), (.225, .04), (.165, .04), (.160, .245)], 1); add("shoe", [(.16, 0), (.16, .055), (.225, .055), (.285, .02), (.285, 0)], 1)
        add(skin, [(-.045, .60), (-.04, .69), (.015, .69), (.01, .60)], 0)
        add(c, [(-.105, .245), (-.115, .42), (-.105, .56), (-.06, .645), (.015, .655), (.050, .60), (.058, .44), (.055, .26)], 1)
        add(d, [(-.096, .26), (-.105, .42), (-.095, .55), (-.055, .62), (-.052, .42), (-.040, .26)], 1)
        add(skin, [(-.045, .70), (-.058, .765), (-.005, .80), (.037, .77), (.040, .74), (.054, .72), (.038, .708), (.030, .678), (-.005, .67)], 1)
        add(hair, [(.042, .77), (.025, .81), (-.035, .823), (-.083, .79), (-.087, .715), (-.060, .677), (-.037, .69), (-.037, .74), (-.005, .77)], 1)
        add("board_l", [(.135, .40), (.175, .52), (.190, .515), (.150, .395)], 0)
        add(c, [(-.055, .60), (.0, .58), (.045, .455), (.13, .435), (.135, .395), (.02, .395), (-.045, .48)], 1); add(skin, [(.125, .435), (.165, .435), (.165, .40), (.13, .395)], 1)
    with S.part(name, sun=0, cast=0, line=0.5, **how) as p:
        for i, (m, q) in enumerate(P):
            q = [v for n, v in enumerate(q) if math.dist(v, q[n - 1]) > 1e-4]
            if len(q) > 2 and max(b for _, b in q) - min(b for _, b in q) > 1e-3:
                p.mark([(x + k * a, z + k * b) for a, b in q], y - i * .012, m)


def father_and_child():
    """The thing this place is about, small: a child on somebody's shoulders that points at the globe. Seen from behind."""
    human("father", 11.9, 3.42, GAL, 1.86, "back", "coat", "trousers", "hair")
    r = rounded_
    folk("child on the shoulders", 11.9, 3.18, GAL, 1.86, [
        (C + "trousers_b", r([(-.100, .82), (-.125, .70), (-.115, .60), (-.070, .60), (-.060, .74), (-.045, .88), (.045, .88), (.060, .74), (.070, .60), (.115, .60), (.125, .70), (.100, .82), (.075, .92), (-.075, .92)], 1)),
        (C + "shoe", r([(-.122, .555), (-.118, .605), (-.068, .605), (-.066, .555)], 1)), (C + "shoe", r([(.066, .555), (.068, .605), (.118, .605), (.122, .555)], 1)),
        (C + "skin", r([(.200, 1.175), (.240, 1.215), (.258, 1.200), (.222, 1.150)], 1)),
        (C + "yellow", r([(-.072, .87), (-.082, 1.00), (-.078, 1.09), (-.04, 1.125), (.04, 1.125), (.085, 1.095), (.200, 1.185), (.222, 1.150), (.105, 1.035), (.080, .98), (.074, .87)], 1)),
        (C + "yellow_d", r([(.030, .885), (.038, 1.0), (.030, 1.09), (.070, 1.08), (.072, .98), (.064, .885)], 1)),
        (C + "yellow", r([(-.078, 1.09), (-.112, .99), (-.095, .885), (-.055, .885), (-.068, .98), (-.048, 1.08)], 1)),
        (C + "coat", r([(-.110, .77), (-.158, .69), (-.150, .625), (-.075, .655), (-.075, .70), (-.110, .69), (-.080, .775)], 1)), (C + "coat_d", r([(.110, .77), (.158, .69), (.150, .625), (.075, .655), (.075, .70), (.110, .69), (.080, .775)], 1)),
        (C + "hair_b", r([(-.062, 1.15), (-.070, 1.215), (-.035, 1.262), (.035, 1.262), (.070, 1.215), (.062, 1.15), (.035, 1.122), (-.035, 1.122)], 2)),
        (C + "skin", r([(-.075, 1.165), (-.075, 1.195), (-.058, 1.195), (-.058, 1.165)], 1)), (C + "skin", r([(.075, 1.165), (.075, 1.195), (.058, 1.195), (.058, 1.165)], 1))])


def lamp_sign():
    """How high she is: storey 3 lies above. In the turned room the way down is storey 1."""
    y = F - .02
    with S.part("lamp, sign, arrow up", when=1, sun=0, cast=0, line=0) as p:
        up_arrow(p, 2.75, 18.4, 2.1, y, C + "sign")
    with S.part("lamp, sign, three", when=1, reads=1, sun=0, cast=0, line=0) as p:
        three(p, 2.75, 14.35, 2.35, y, C + "sign")
    with S.part("lamp, sign, arrow down", when=2, sun=0, cast=0, line=0) as p:
        up_arrow(p, 2.75, 15.4, 2.1, y, C + "sign", "down")
    with S.part("lamp, sign, one", when=2, reads=1, sun=0, cast=0, line=0) as p:
        letters(p, "1", [2.78], 17.35, 2.3, y, C + "sign", 0.20)


# ================================================================== the aircraft: one model, seven of them
def jet(p, x, y, z, long, way=1, pitch=0.0, yaw=0.0, gear=0.0, body="jet", line="jet_line", wing="jet_wing", glass="jet_glass", n=20, fine=True):
    """A slender aircraft, its nose to the right (way 1). x, y, z: the middle of its body. gear: how high it stands on its legs. pitch: nose up, in degrees.
    fine=False: without windows, doors and seams, for those far away."""
    keep = p.move
    p.move = keep @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-pitch * way), 4, "Y") @ Matrix.Rotation(math.radians(yaw + (180 if way < 0 else 0)), 4, "Z") @ Matrix.Scale(long, 4) @ Matrix.Translation((-0.5, 0, 0))
    st = [(0.0, .018, .022, .034), (.04, .028, .033, .029), (.10, .040, .045, .018), (.20, .050, .055, .007), (.32, .056, .061, .001), (.46, .058, .063, 0), (.60, .057, .062, 0), (.68, .054, .058, 0), (.74, .048, .052, -.002), (.80, .040, .043, -.006),
          (.86, .030, .032, -.011), (.91, .020, .022, -.015), (.955, .011, .012, -.018), (1.0, .002, .002, -.021)]
    if not fine:
        st = st[::3] + st[-1:]
    A = lambda d: math.radians(d)
    low = body + "_low" if body != "jet_far" else body
    def on(u, a, k=1.0):                                                     # a point of its skin: how far along, the angle round it (90 is up, 180 our side)
        for (u0, w0, h0, c0), (u1, w1, h1, c1) in zip(st, st[1:]):
            if u <= u1 + 1e-9:
                t = (u - u0) / (u1 - u0); w, h, c = w0 + (w1 - w0) * t, h0 + (h1 - h0) * t, c0 + (c1 - c0) * t
                return (u, w * k * math.cos(a), c + h * k * math.sin(a))
    ring = [p.pts([on(u, math.tau * (j + .5) / n) for j in range(n)]) for u, *_ in st]
    for a, b in zip(ring, ring[1:]):
        for j in range(n):
            p.face((a[(j + 1) % n], a[j], b[j], b[(j + 1) % n]), C + (low if math.sin(math.tau * (j + 1) / n) < -.30 else body), True)
    p.face(ring[0], C + "jet_dark")
    def patch(u0, u1, a0, a1, mat, k=1.03, s=1):                             # something painted on its skin, on our side (s=1) and on the other
        q = [on(u0, A(a0), k), on(u1, A(a0), k), on(u1, A(a1), k), on(u0, A(a1), k)]
        if s < 0: q = [(a, -b, c) for a, b, c in q]
        v = [Vector(w) for w in q]; o = Vector((0, 0, (q[0][2] + q[2][2]) / 2 * .2)); m = (v[1] - v[0]).cross(v[2] - v[1])
        p.poly(q if m.dot(v[0] - Vector((v[0].x, 0, 0)) + o) > 0 else q[::-1], C + mat)
    for s in (1, -1):                                                        # the coloured line along each side, small windows over it
        for u0, u1 in zip((.03, .10, .20, .32, .46, .60, .68), (.10, .20, .32, .46, .60, .68, .74)):
            patch(u0, u1, 178, 167 if u0 > .1 else 165, line, 1.035, s)
        if fine:
            for i in range(7):
                patch(.385 + .036 * i, .403 + .036 * i, 158, 146, "jet_glass", 1.035, s)
    us, ks, an = (.700, .735, .775, .820, .862), (1.02, 1.17, 1.25, 1.20, 1.03), (22, 50, 72, 108, 130, 158)      # the dark glass over the nose, in panes
    c = [[on(u, A(a), k if 30 < a < 150 else 1.02) for a in an] for u, k in zip(us, ks)]; g = [p.pts(q) for q in c]
    for i, (a, b) in enumerate(zip(g, g[1:])):
        for j in range(5):
            p.face((a[j + 1], a[j], b[j], b[j + 1]), C + glass, True)
    if fine:
        up = lambda q, k=.004: tuple(Vector(q) + (Vector(q) - Vector((q[0], 0, -.01))).normalized() * k)
        for i, j in ((2, 0), (2, 1), (2, 2), (2, 3), (2, 4)):               # its frame
            a, b = Vector(c[i][j]), Vector(c[i][j + 1]); e = Vector((.0055, 0, 0)); p.poly([up(a + e), up(a - e), up(b - e), up(b + e)][::-1], C + body)
        for i in range(4):
            for j in (2, 3):
                a, b = Vector(c[i][j]), Vector(c[i + 1][j]); e = Vector((0, .0022, 0)); p.poly([up(a - e), up(b - e), up(b + e), up(a + e)], C + body)
        # seams, the door
        for u in (.155, .335, .655):
            p.wire([on(u, A(a), 1.012) for a in range(96, 285, 12)], .32); p.wire([on(u, A(a), 1.012) for a in range(-100, 90, 12)], .32)
        for m in (0, 180):
            t = lambda a: A(a if m else 180 - a); p.wire([on(.600, t(a), 1.04) for a in (206, 190, 170, 150)] + [on(.632, t(a), 1.04) for a in (150, 170, 190, 206)] + [on(.600, t(206), 1.04)], .5)
        p.wire([on(u, A(214), 1.02) for u in (.06, .20, .32, .46, .60)], .30)
    def fin(q, up, t, mat):                                                 # a thin plate
        a, b = [tuple(Vector(v) + Vector(up) * t) for v in q], [tuple(Vector(v) - Vector(up) * t) for v in q]
        nn = sum((Vector(q[i]).cross(Vector(q[(i + 1) % len(q)])) for i in range(len(q))), Vector())
        if nn.dot(Vector(up)) < 0:
            a, b = a[::-1], b[::-1]
        i, j = p.pts(a), p.pts(b); p.face(i, C + mat); p.face(j[::-1], C + mat)
        for k in range(len(q)):
            m = (k + 1) % len(q); p.face((j[k], j[m], i[m], i[k]), C + mat)
    for s in (1, -1):
        w = lambda u, t, h=0.0: (u, s * (.045 + .315 * t), -.022 - .085 * t + h)      # its wings hang down: so one sees them from the side
        fin([w(.62, 0), w(.35, 0), w(.215, 1), w(.300, 1)], (0, .27 * s, 1), .005, wing)
        fin([w(.300, 1, -.012), w(.215, 1, -.012), w(.170, 1.06, .050), w(.215, 1.06, .050)], (0, 1, 0), .004, line)                       # and end in a small upright fin
        if fine:
            p.wire([w(.395, .02, .0065), w(.255, .93, .0065)], .38); p.wire([w(.300, .62, .0065), w(.262, .62, .0065)], .38); p.wire([w(.560, .12, .0065), w(.318, .88, .0065)], .30)
        # an engine on each side of the tail
        e = [(.070, .019), (.105, .029), (.175, .035), (.290, .035), (.322, .030)]; m = 14 if fine else 8; ey, ez = s * .088, .040
        rr = [p.pts([(u, ey + r * math.cos(math.tau * (j + .5) / m), ez + r * math.sin(math.tau * (j + .5) / m)) for j in range(m)]) for u, r in e]
        for i, (a, b) in enumerate(zip(rr, rr[1:])):
            for j in range(m):
                p.face((a[(j + 1) % m], a[j], b[j], b[(j + 1) % m]), C + ("jet_dark" if i == 0 else line if i == 3 else body), True)
        p.face(rr[0], C + "jet_dark"); p.face(rr[-1][::-1], C + "jet_glass")
        fin([(.275, s * .045, .035), (.14, s * .045, .035), (.16, s * .062, .040), (.26, s * .062, .040)], (0, 0, 1), .007, wing)
        fin([(.045, s * .003, .196), (-.055, s * .003, .196), (-.090, s * .125, .186), (-.040, s * .125, .186)], (0, 0, 1), .004, wing)
    fin([(.245, 0, .055), (.04, 0, .05), (-.060, 0, .200), (.045, 0, .200)], (0, 1, 0), .006, wing)
    if fine:
        for s in (1, -1):                                                    # two slanted bars on the tail
            for a in (.0, .045):
                f = lambda t, h: (.225 + a - .055 - .205 * t + (0 if h else -.026), -s * .0068, .062 + .13 * t)
                q = [f(.30, 0), f(.30, 1), f(.80, 1), f(.80, 0)]; p.poly(q if s > 0 else q[::-1], C + line)
        p.wire([(.082, -.0068, .058), (-.022, -.0068, .196)], .38); p.wire([(.082, .0068, .058), (-.022, .0068, .196)], .38)
    if gear:                                                                 # legs and wheels: they stand square to its body
        g = -gear / long
        for u, s, k in ((.815, 0, .8), (.405, -.075, 1), (.405, .075, 1)):
            r = .0235 * k; t0 = -.030 if s == 0 else -.050
            p.cyl((u, s, t0), (u, s, g + r), .0062, C + "steel_p", 8); p.cyl((u + .028, s, t0 + .004), (u + .002, s, (t0 + g) / 2), .0035, C + "steel_c", 6)
            for e in (-.0145, .0145):
                p.cyl((u, s + e - .008, g + r), (u, s + e + .008, g + r), r, C + "jet_dark", 14)
            e = -.0235; p.cyl((u, s + e - .0015, g + r), (u, s + e + .001, g + r), r * .45, C + "steel_p", 10)
            q = [(u - .035, s - .022, t0 + .002), (u + .035, s - .022, t0 + .002), (u + .026, s - .026, t0 - .030), (u - .026, s - .026, t0 - .030)]; p.poly(q[::-1], C + low); p.poly(q, C + body)
    p.move = keep


def plan_(p, q, mat, h):
    """A level patch of any outline, seen from above. h: its height, or a rule for it."""
    h = h if callable(h) else (lambda x, _=h: _)
    if sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) < 0: q = q[::-1]
    v = [(a, b, h(a)) for a, b in q]
    for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in q]]):
        a, b, c = (q[i] for i in t); up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
        if abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) > 1e-7: p.poly([v[i] for i in (t if up else t[::-1])], mat)


def jet_shadow(name, x, y, z, long, way=1, yaw=0.0, mat="field_d", wide=.8, **how):
    """What an aircraft leaves on the ground below it: its own outline, a little to the right."""
    half = [(.98, .012), (.80, .045), (.62, .060), (.310, .34), (.225, .34), (.335, .060), (.325, .125), (.08, .120), (.06, .05), (-.04, .125), (-.085, .125), (-.03, .015)]
    q = half + [(a, -b) for a, b in half[::-1]]; t = math.radians(yaw + (180 if way < 0 else 0))
    f = lambda a, b: (x + .25 + long * ((a - .5) * math.cos(t) - b * wide * math.sin(t)), y + long * ((a - .5) * math.sin(t) + b * wide * math.cos(t)))
    with S.part(name, sun=0, cast=0, line=0, **how) as p:
        plan_(p, [f(a, b) for a, b in q], C + mat, z)


JET = [(.0, .02), (.06, .06), (.30, .055), (.42, .075), (.60, .07), (.70, .06), (1.0, -.02), (.98, -.045), (.62, -.05), (.38, -.18), (.30, -.18), (.40, -.05), (.12, -.035), (.02, .0), (-.03, .17), (.03, .17), (.12, .055)]


def small_jet(p, x, z, k, y, mat, way=1):
    """The aircraft of the signs, flat, k long. x, z: its middle."""
    f = lambda q: [(x + way * k * (a - .5), z + k * b) for a, b in q]
    p.mark(f([(0, .015), (.05, .055), (.62, .06), (.74, .055), (.90, .02), (1.0, -.015), (.90, -.035), (.12, -.035)]), y, mat)
    p.mark(f([(.02, .02), (-.04, .19), (.04, .19), (.17, .05)]), y, mat, .008); p.mark(f([(.60, .0), (.42, -.0), (.26, -.19), (.35, -.19)]), y, mat, .010); p.mark(f([(.44, .05), (.36, .15), (.42, .15), (.56, .05)]), y, mat, .012)


# ================================================================== the tall hall at the foot of the tower
def somebody(name, x, y, z, k, coat, legs="trousers", foot=0.0, hair="hair", skin="skin", **how):
    """Somebody seen from the front. foot: only what is above this share of the height, for people behind a desk."""
    human(name, x, y, z, k, "stand", coat, legs, hair, skin, foot=foot, **how)


def hall():
    y1 = 9.0
    # the portal: a white beam on a leaning leg. Behind the beam a wall runs back, so that no sky shows over the hall
    with S.part("portal, beam", cast=0) as p:
        p.box(28, 30, F, 3.5, 5, 12, C + "wall_l", front=C + "white", bottom=C + "belly", skip="t")
        p.box(29.72, 30, 3.5, y1, 5, 12, C + "wall_l", bottom=C + "belly", skip="tf")
    with S.part("portal, leg", cast=0) as p:
        p.extrude([(28.02, 0), (29.10, 0), (29.86, 5), (28.10, 5)], "xz", 2.9, 3.5, C + "white", side=C + "wall_l")
    with S.part("portal, lights", sun=0, cast=0, line=0) as p:
        p.box(28.16, 29.84, F - .012, F, 5.34, 5.46, C + "cyan", skip="k"); p.box(28.02, 29.98, F - .008, F, 11.55, 11.98, C + "white_b", skip="k")
    lines("portal, joints", C + "white", [([(28, F - .012, 5.85), (30, F - .012, 5.85)], .6), ([(28, F - .012, 9.75), (30, F - .012, 9.75)], .6), ([(28.05, 2.88, 2.6), (29.49, 2.88, 2.6)], .5)])
    sign_plate("portal, sign", 28.98, 7.75, 1.56, 2.55, F, "2", "up"); sign_plate("portal, sign the other way", 28.98, 7.75, 1.56, 2.55, F, None, "left", 0, 2, -1)
    # its back wall, warm; above it the dark ceiling with one long lamp
    with S.part("hall, back wall", sun=0, cast=0) as p:
        p.box(30, 38, y1, y1 + .4, 0, 12, C + "hall", skip="kbtr", left=C + "white_c")
    with S.part("hall, light on the wall", sun=0, cast=0, line=0) as p:
        k = y1 - .02
        for a, b, c, d, m in ((31.6, 32.4, 30.4, 33.3, "hall_l"), (35.0, 35.8, 33.9, 36.8, "hall_l")):       # it fans out from the ceiling
            p.poly([(c, k, 1.9), (d, k, 1.9), (b, k, 11.4), (a, k, 11.4)], C + m)
        p.poly([(30, k - .01, 0), (38, k - .01, 0), (38, k - .01, 1.9), (30, k - .01, 1.9)], C + "hall_d")
        p.poly([(30.0, k - .02, 1.9), (32.2, k - .02, 1.9), (30.9, k - .02, 5.0), (30.0, k - .02, 5.0)], C + "sun_w")      # a patch of sun with a hard edge
        p.poly([(30.0, k - .02, 0), (33.0, k - .02, 0), (32.2, k - .02, 1.9), (30.0, k - .02, 1.9)], C + "sun_d")
    q = [([(x, y1 - .05, 1.9), (x, y1 - .05, 11.4)], .4) for x in (31.0, 33.35, 35.7)] + [([(30, y1 - .05, 1.9), (38, y1 - .05, 1.9)], .55)]
    lines("hall, joints of the wall", C + "hall", q)
    with S.part("hall, ceiling", sun=0, cast=0) as p:
        roof(p, [(30, F + .12, 11.97), (33.9, F + .12, 11.97), (33.9, 4, 11.97), (30, 4, 11.97)], C + "dark"); roof(p, [(30, 4, 11.98), (38, 4, 11.98), (38, y1, 11.98), (30, y1, 11.98)], C + "dark")
        p.box(30, 38, y1 - .12, y1, 11.4, 11.98, C + "dark", skip="ktb"); p.box(33.96, 38, 2.6, 4.02, 11.5, 11.9, C + "dark", top=C + "belly")
        flat(p, [(29.6, 4.05, 12.06), (38, 4.05, 12.06), (38, y1 + .4, 12.06), (29.6, y1 + .4, 12.06)], C + "belly")
    with S.part("hall, long lamp", sun=0, cast=0, line=0.4) as p:
        roof(p, [(30.7, 5.6, 11.95), (37.4, 5.6, 11.95), (37.4, 6.05, 11.95), (30.7, 6.05, 11.95)], C + "flame_c")
    with S.part("hall, floor", floor=1, sun=0, cast=0, line=.4) as p:
        flat(p, [(29.0, 3.62, 0), (38, 3.62, 0), (38, y1, 0), (29.6, y1, 0)], C + "hall_f")
    with S.part("hall, sun on the floor", floor=1, sun=0, cast=0, line=0) as p:
        flat(p, [(30.6, 3.66, .004), (33.6, 3.66, .004), (33.0, y1 - .03, .004), (30.2, y1 - .03, .004)], C + "hall_s")
    with S.part("portal, its shadow on the deck", floor=1, sun=0, cast=0, line=0) as p:      # one hard edge
        flat(p, [(27.0, F + RIM, .006), (30.3, F + RIM, .006), (28.5, 3.6, .006), (25.75, 3.6, .006)], C + "shade_b")
    # a long low desk, somebody behind it, one plant
    with S.part("hall, desk", sun=0, cast=0) as p:
        p.box(31.2, 35.4, 6.6, 7.4, 0, 1.12, C + "wood", top=C + "wood_l", skip="kb"); p.box(31.1, 35.5, 6.5, 7.5, 1.12, 1.22, C + "wood_l")
        p.box(31.3, 35.3, 6.58, 6.6, .50, .57, C + "cyan", skip="k")
    somebody("hall, at the desk", 33.4, 7.7, 0, 1.85, "coat_v", foot=.45)
    leaf_pot("hall, plant", 30.7, 6.0, 0, 1.0)
    # an old aircraft hangs here: the lift takes her past it
    with S.part("hall, old aircraft", sun=0, cast=0, line=.8) as p:
        jet(p, 33.5, 5.0, 8.25, 7.0, 1, 5.0, 14.0, body="old", line="old_line", wing="old_wing", glass="shaft_b")
    with S.part("hall, its wires", sun=0, cast=0, line=0) as p:
        for x, z in ((32.0, 8.35), (35.2, 8.75)):
            p.box(x - .025, x + .025, 4.98, 5.02, z, 12, C + "steel_c", skip="tb")


def leaf_pot(name, x, y, z, k=1.0):
    """A plant with a few large leaves in a white box."""
    with S.part(name, sun=0, cast=0, line=.5) as p:
        p.extrude([(x - .27 * k, z), (x + .27 * k, z), (x + .32 * k, z + .62 * k), (x - .32 * k, z + .62 * k)], "xz", y - .3, y + .3, C + "white", side=C + "wall_l")
        for i, (a, l) in enumerate(((150, .95), (118, 1.25), (95, 1.45), (68, 1.3), (32, .95), (130, .8), (52, .85))):
            u = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * l * k; n_ = Vector((-u.y, u.x)).normalized() * .12 * k; o = Vector((x, z + .6 * k))
            p.mark([tuple(o - n_ * .4), tuple(o + u * .45 - n_ - Vector((0, .02))), tuple(o + u - Vector((0, .12 * abs(u.x)))), tuple(o + u * .5 + n_), tuple(o + n_ * .4)], y - .02 - i * .02, C + ("leaf" if i % 2 else "leaf_d"))


def sign_plate(name, x, z, w, h, y, storey=None, way=None, plane=1, when=1, running=0, arrow=None):
    """A sign of the place: dark blue, thin pale frame, cyan drawing: a storey, an arrow, the aircraft, or the running figure. x, z: its middle; w, h: how large."""
    with S.part(name, sun=0, cast=0, line=.7, when=when) as p:
        p.box(x - w / 2, x + w / 2, y - .10, y, z - h / 2, z + h / 2, C + "steel_c", front=C + "white_b")
        p.mark([(x - w / 2 + .06, z - h / 2 + .06), (x + w / 2 - .06, z - h / 2 + .06), (x + w / 2 - .06, z + h / 2 - .06), (x - w / 2 + .06, z + h / 2 - .06)], y - .10, C + "sign_d", .004)
    y -= .11
    if h > 1.3 * w:                                                          # an upright one
        k = .27 * h
        if running:                                                          # somebody who runs, and under it the way
            with S.part(name + ", drawing", sun=0, cast=0, line=0, when=when) as p:
                runner(p, x - running * .30 * w, z - .02 * h, .44 * h, y, C + "cyan", running); up_arrow(p, x, z - .27 * h, .36 * h, y, C + "cyan", way or "down")
        else:                                                                # storey and arrow above, the aircraft below; without it they stand under each other
            u, v = (.21 * w, .13 * h) if plane else (0, .06 * h)
            if storey:
                with S.part(name + ", storey", reads=1, sun=0, cast=0, line=0, when=when) as p:
                    m = k if plane else .36 * h; three(p, x - u, z + v, m, y) if storey == "3" else letters(p, storey, [x - u], z + v, m, y, C + "cyan", .18)
            with S.part(name + ", drawing", sun=0, cast=0, line=0, when=when) as p:
                up_arrow(p, x + .23 * w if plane else x, z + v + k / 2 if plane else z - .22 * h, k * 1.04 if plane else .36 * h, y, C + "cyan", way)
                if plane:
                    small_jet(p, x, z - .22 * h, .66 * w, y, C + "cyan")
    else:                                                                    # a lying one: from left to right
        with S.part(name + ", drawing", sun=0, cast=0, line=0, when=when) as p:
            s = -1 if way == "left" else 1
            up_arrow(p, x + s * .29 * w, z, min(.62 * h, .3 * w) if way in ("up", "down") else .30 * w, y, C + "cyan", way)
            if running:
                runner(p, x - s * .34 * w, z - .36 * h, .74 * h, y, C + "cyan", running)
            elif plane:
                small_jet(p, x - s * .18 * w, z - .02 * h, .48 * w, y, C + "cyan", s)
        if storey:
            with S.part(name + ", storey", reads=1, sun=0, cast=0, line=0, when=when) as p:
                letters(p, storey, [x - s * .20 * w], z - .33 * h, .66 * h, y, C + "cyan", .17)


def train_sign(name, x, z, w, h, y):
    """The sign to the station: a train from the side, and an arrow. Only in the room as it is built: there the train waits behind the door on the right."""
    with S.part(name, sun=0, cast=0, line=.7, when=1) as p:
        p.box(x - w / 2, x + w / 2, y - .10, y, z - h / 2, z + h / 2, C + "steel_c", front=C + "white_b"); p.mark(rect_(x - w / 2 + .06, x + w / 2 - .06, z - h / 2 + .06, z + h / 2 - .06), y - .10, C + "sign_d", .004)
    with S.part(name + ", drawing", sun=0, cast=0, line=0, when=1) as p:
        a, b, k = x - w / 2 + .20, x + w / 2 - .95, y - .11
        p.mark([(a, z - .20), (b, z - .20), (b, z - .02), (b - .06, z + .10), (b - .30, z + .28), (a, z + .28)], k, C + "cyan")
        for i in range(3):
            p.mark(rect_(a + .10 + .33 * i, a + .33 + .33 * i, z + .02, z + .18), k - .004, C + "sign_d")
        p.mark([(b - .30, z + .02), (b - .10, z + .02), (b - .14, z + .09), (b - .30, z + .18)], k - .004, C + "sign_d")
        for u in (a + .18, a + .44, b - .50, b - .24):
            p.mark(circle(u, z - .24, .075, 12), k - .004, C + "cyan")
        p.mark(rect_(a - .06, b + .06, z - .39, z - .35), k, C + "cyan"); up_arrow(p, x + w / 2 - .48, z, .62, k, C + "cyan", "right")


def three(p, x, z, k, y, mat=None):
    """A 3 whose two bows meet cleanly. x: its middle, z: its foot."""
    mat = mat or C + "cyan"; f = lambda q: [(x + (a - .34) * k, z + b * k) for a, b in q]
    w = .185
    bow = lambda cx, cz, rx, rz, a0, a1, m=16: [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / m)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / m))) for i in range(m + 1)]
    stroke(p, f([(.20, .505)] + bow(.34, .705, .235, .20, -90, 158)), w * k, y, mat); stroke(p, f([(.20, .505)] + bow(.34, .295, .265, .21, 90, -158)), w * k, y - .003, mat)


def lift_one():
    """Out of the hall into the light. Glass and white: two posts, a plate, a lid of light over it. Everything but the plate stands behind her."""
    top_ = 17.2
    with S.part("lift 1, posts", sun=0, cast=0, line=.6) as p:
        for x in (34.05, 37.9):
            p.box(x - .07, x + .07, 2.42, 2.56, 0, top_, C + "rib")
        p.box(33.98, 37.97, 2.42, 2.56, top_, top_ + .16, C + "rib")
    with S.part("lift 1, glass", sun=0, cast=0, line=0) as p:
        p.poly([(34.1, 2.5, 0), (37.85, 2.5, 0), (37.85, 2.5, top_), (34.1, 2.5, top_)], C + "glass_g")
        for z in (1.0, 6.4, 13.6):
            p.poly([(34.9, 2.48, z), (35.7, 2.48, z), (36.9, 2.48, z + 2.6), (36.1, 2.48, z + 2.6)], C + "glass_l")
    with S.part("lift 1, foot", floor=1, sun=0, cast=0, line=.5) as p:
        flat(p, [(34, F + .1, -.0), (38, F + .1, -.0), (38, 2.5, -.0), (34, 2.5, -.0)], C + "deck_b")
    with S.part("lift 1, plate", lift=0, sun=0, cast=0) as p:
        p.box(34.05, 37.95, F, 2.4, -.26, 0, C + "white_b", front=C + "white_b", left=C + "wall_l", right=C + "white", bottom=C + "flame_c")
    lift_arrows("lift 1", 0, (35.1, 36.0, 36.9), 0, .22, 1)
    with S.part("lift 1, lid", lift=0, sun=0, cast=0, line=.7) as p:
        p.box(34.2, 37.8, .7, 2.38, 3.62, 3.80, C + "white_b", bottom=C + "flame_c", left=C + "wall_l")
        for x in (34.35, 37.6):
            p.box(x, x + .06, 2.30, 2.36, 0, 3.62, C + "rib", skip="tb")
        p.box(34.35, 37.66, 2.30, 2.36, 1.05, 1.13, C + "rib")


# ================================================================== the leaning tower: its face, and the flight hall in it
BL, BR = (lambda z: 39.4 + (z - .8) * 4.4 / 19.6), (lambda z: 44.6 + (z - .8) * 4.4 / 19.6)                       # the band of dark glass in its face


def tower():
    y = F + .1
    with S.part("tower, face", sun=0, cast=0) as p:
        p.extrude([[(39.25, -16), (52, -16), (52, 18.9), (50.1, 19.4), (50.1, 22 - RIM), (39.25, 22 - RIM)], [(BL(.8), .8), (BR(.8), .8), (BR(18.1), 18.1), (BL(18.1), 18.1)]], "xz", y, y + .55, C + "wall_l", side=C + "shade_w", back=False, sides=[""] * 6)
        p.poly([(52, y, SHOP), (52, 9.2, SHOP), (52, 9.2, 18.9), (52, y, 18.9)], C + "white_b")
    with S.part("tower, face, its edge by the lift", floor=2, sun=0, cast=0) as p:      # floor=2: she is never hidden by it
        p.poly([(37.9, y, -16), (39.25, y, -16), (39.25, y, 22 - RIM), (37.9, y, 22 - RIM)], C + "wall_l")
    with S.part("tower, left side", sun=0, cast=0, tuck=1) as p:              # floors and the plate of the lift run up to it
        sk = Skin(p, (0, 0, 10)); sk.face([(37.92, 9.2, -16), (37.92, y, -16), (37.92, y, 19), (37.92, 1.0, 19), (37.92, 5.6, 20.32), (37.92, 9.2, 20.32)], C + "shade_w")
        Skin(p, (0, 0, 10)).face([(37.92, 9.2, 20.34), (37.92, 5.6, 20.34), (37.92, 5.6, 21.98), (37.92, 9.2, 21.98)], C + "deck")
    with S.part("tower, rim", floor=1, sun=0, cast=0) as p:
        k = Skin(p, (44, -40, 24)); k.face([(38, F, 22 - RIM), (50, F, 22 - RIM), (50, F + RIM, 22), (38, F + RIM, 22)], C + "edge"); k.face([(38, F, 21.55), (50, F, 21.55), (50, F, 22 - RIM), (38, F, 22 - RIM)], C + "front")
        roof(p, [(38, F, 21.55), (50, F, 21.55), (50, y, 21.55), (38, y, 21.55)], C + "belly")
    g = y + .5
    with S.part("tower, glass", sun=0, cast=0, line=.5) as p:
        p.poly([(BL(.8) - .1, g, .7), (BR(.8) + .1, g, .7), (BR(18.1) + .1, g, 18.2), (BL(18.1) - .1, g, 18.2)], C + "glass_n")
    with S.part("tower, sky in the glass", sun=0, cast=0, line=0) as p:
        for i, (z0, z1) in enumerate(((2.9, 6.6), (9.6, 12.9))):                              # the sky in it, large and slanted
            p.poly([(BL(z0), g - .01, z0), (BL(z0) + 1.9, g - .01, z0), (BR(z1), g - .01, z1), (BR(z1) - 2.4, g - .01, z1)], C + "glass_o")
    with S.part("tower, lit storeys", sun=0, cast=0, line=.6) as p:
        for z in (1.6, 7.6, 14.4):
            a, b = (lambda h: BL(h) + .45), (lambda h: BR(h) - .35)
            p.poly([(a(z), g - .06, z), (b(z), g - .06, z), (b(z + 2.6), g - .06, z + 2.6), (a(z + 2.6), g - .06, z + 2.6)], C + "room_l")
            p.poly([(a(z + 2.15), g - .07, z + 2.15), (b(z + 2.15), g - .07, z + 2.15), (b(z + 2.6), g - .07, z + 2.6), (a(z + 2.6), g - .07, z + 2.6)], C + "flame_c")
    with S.part("tower, lights", sun=0, cast=0, line=0) as p:
        for z in (5.4, 11.8, 17.5):
            p.poly([(BL(z), g - .05, z), (BR(z), g - .05, z), (BR(z + .26), g - .05, z + .26), (BL(z + .26), g - .05, z + .26)], C + "cyan")
    with S.part("tower, people behind the glass", sun=0, cast=0, line=0) as p:
        for x, z, k, way in ((41.35, 1.6, 1.78, 1), (43.6, 1.6, 1.68, -1), (43.0, 7.6, 1.8, 1), (45.0, 14.4, 1.8, -1), (46.9, 14.4, 1.7, 1)):
            q = [(-.10, 0), (-.10, .45), (-.135, .60), (-.13, .77), (-.035, .825), (-.035, .86), (-.06, .90), (-.06, .95), (-.03, .99), (.03, .99), (.06, .95), (.06, .90), (.035, .86), (.035, .825), (.13, .77), (.135, .60), (.10, .45), (.10, 0), (.012, 0), (0, .36), (-.012, 0)]
            p.mark([(x + way * k * a, z + k * b) for a, b in q], g - .10, C + "people_n")
    with S.part("tower, storey under the hall", sun=0, cast=0, line=.6) as p:            # the glass goes round to the left there, and people wait in it
        a, b = 40.1, 48.6; p.box(a - .12, b + .12, y - .05, y + .02, 18.18, 18.36, C + "white_b"); p.mark(rect_(a, b, 18.36, 20.9), y - .02, C + "room_l"); p.box(a - .12, b + .12, y - .05, y + .02, 20.9, 21.05, C + "white_b")
    with S.part("tower, storey under the hall, light", sun=0, cast=0, line=0) as p:
        p.mark(rect_(40.1, 48.6, 20.55, 20.9), y - .03, C + "flame_c")
        for u in (41.4, 44.9):
            p.poly([(u, y - .035, 18.36), (u + .8, y - .035, 18.36), (u + 1.5, y - .035, 20.9), (u + .7, y - .035, 20.9)], C + "glass_l")
    with S.part("tower, people of the storey under the hall", sun=0, cast=0, line=0) as p:
        for x, k, way, sort in ((40.8, 1.78, 1, 0), (42.6, 1.72, 1, 1), (43.3, 1.80, -1, 0), (46.3, 1.76, -1, 1), (47.7, 1.70, 1, 0)):
            if sort:
                person(p, x, y - .04, 18.36, k, C + "people_n", way); p.mark(rect_(*sorted((x - way * .62, x - way * .28)), 18.40, 18.98), y - .04, C + "people_n")
            else:
                q = [(-.10, 0), (-.10, .45), (-.135, .60), (-.13, .77), (-.035, .825), (-.035, .86), (-.06, .90), (-.06, .95), (-.03, .99), (.03, .99), (.06, .95), (.06, .90), (.035, .86), (.035, .825), (.13, .77), (.135, .60), (.10, .45), (.10, 0), (.012, 0), (0, .36), (-.012, 0)]
                p.mark([(x + way * k * a_, 18.36 + k * b_) for a_, b_ in q], y - .04, C + "people_n")
    lines("tower, bars of the storey under the hall", C + "glass_n", [([(x, y - .06, 18.36), (x, y - .06, 20.9)], .8) for x in (42.2, 44.35, 46.5)])
    lines("tower, bars of the glass", C + "glass_n", [([(BL(z) - .02, g - .12, z), (BR(z) + .02, g - .12, z)], .55) for z in (4.2, 7.2, 10.2, 13.4, 17.2)] + [([(BL(z) + t, g - .12, z), (BL(z + 2.6) + t, g - .12, z + 2.6)], .8) for z, t in ((1.6, 2.9), (7.6, 1.75), (14.4, 3.35))])
    q = []
    for z in (-3.4, 3.4, 8.6, 13.0, 16.9):
        q += [([(38, y - .01, z), (BL(z) if z > .8 else 52, y - .01, z)], .5)] + ([([(BR(z), y - .01, z), (52, y - .01, z)], .5)] if z > .8 else [])
    q += [([(BR(8.6) + .9, y - .01, 3.4), (BR(8.6) + .9, y - .01, 8.6)], .4), ([(41.2, y - .01, 13.0), (41.2, y - .01, 18.4)], .0)]
    lines("tower, joints", C + "wall_l", [v for v in q if v[1]])
    with S.part("tower, lines of light", sun=0, cast=0, line=0) as p:
        for i in range(7):
            stroke(p, smooth([(47.3 + .10 * i, 3.9 + .42 * i), (48.6 + .06 * i, 4.75 + .50 * i), (50.0, 6.6 + .56 * i), (51.0 - .02 * i, 9.2 + .55 * i), (51.55, 12.4 + .5 * i)], 5), .075, y - .006 - i * .0004, C + "cyan")
    with S.part("tower, arrow to the gallery", when=1, sun=0, cast=0, line=0) as p:
        up_arrow(p, 40.35, 15.9, 2.5, y - .004, C + "sign", "left")
    with S.part("tower, arrow down", when=2, sun=0, cast=0, line=0) as p:
        up_arrow(p, 40.9, 15.5, 1.9, y - .004, C + "sign", "down")
    with S.part("tower, one", when=2, reads=1, sun=0, cast=0, line=0) as p:
        letters(p, "1", [39.4], 14.6, 1.8, y - .004, C + "sign", .20)
    # above the flight hall it goes on, leaning
    with S.part("tower, upper part", sun=0, cast=0) as p:
        p.extrude([(37.6, 27), (39.2, 27), (39.2, 30), (48.8, 30), (48.8, 27), (50.4, 27), (53.4, 48), (42.2, 48)], "xz", y, 8.5, C + "wall_l", side=C + "wall_l", sides=[C + "dark", C + "wall_l", C + "dark", C + "shade_w", C + "dark", C + "white_b", "", C + "shade_w"], back=False)
    lines("tower, upper joints", C + "wall_l", [([(38.6 - .02, y - .01, 31.6), (51.0, y - .01, 31.6)], .5), ([(39.6, y - .01, 36.0), (51.7, y - .01, 36.0)], .5), ([(44.0, y - .01, 31.6), (44.9, y - .01, 36.0)], .4)])


BOARD = (((.85, .50), .55, 1.25), ((.55, .75), .75, .80), ((1.10, .40), .50, 1.45), ((.45, .45, .60), .70, .95), ((.70, .80), .60, 1.10))     # the bars of the five rows: cyan, cyan, amber


def flight_hall():
    z, yb = HALL, 8.0
    with S.part("flight hall, floor", floor=1, sun=0, cast=0, line=.4) as p:
        flat(p, [(38, F + RIM, z), (50, F + RIM, z), (50, yb, z), (38, yb, z)], C + "hall_g")
    with S.part("flight hall, sun on the floor", floor=1, sun=0, cast=0, line=0) as p:                              # from the open door on the right, with a hard edge
        flat(p, [(44.2, F + RIM + .02, z + .004), (50, F + RIM + .02, z + .004), (50, yb - .03, z + .004), (40.9, yb - .03, z + .004)], C + "hall_h")
    lines("flight hall, joints of the floor", C + "hall_g", [([(x, F + .14, z + .008), (x, yb - .02, z + .008)], .5) for x in (41.0, 44.0, 47.0)], floor=1)
    with S.part("flight hall, back wall", sun=0, cast=0) as p:
        p.box(38.6, 49.4, yb, yb + .4, z, 30, C + "hall", skip="kbt", right=C + "white_b", left=C + "shade_w")
    k = yb - .02
    with S.part("flight hall, light on the wall", sun=0, cast=0, line=0) as p:
        p.poly([(38.6, k, z), (49.4, k, z), (49.4, k, z + 1.5), (38.6, k, z + 1.5)], C + "hall_d")
        g = lambda h: 40.9 + 8.5 * h / 6.6                                    # the roof's shadow: one long diagonal, over the floor and up the wall
        p.poly([(g(1.5), k - .01, z + 1.5), (49.4, k - .01, z + 1.5), (49.4, k - .01, z + 6.6)], C + "sun_w"); p.poly([(g(0), k - .01, z), (49.4, k - .01, z), (49.4, k - .01, z + 1.5), (g(1.5), k - .01, z + 1.5)], C + "sun_d")
        p.poly([(39.9, k - .012, 24.1), (47.3, k - .012, 24.1), (47.3, k - .012, 28.2), (39.9, k - .012, 28.2)], C + "hall_d")            # shadow of the board
    lines("flight hall, joints of the wall", C + "hall", [([(x, k - .02, z + 1.5), (x, k - .02, 29.9)], .4) for x in (40.8, 43.4, 46.0, 48.6)] + [([(38.6, k - .02, z + 1.5), (49.4, k - .02, z + 1.5)], .5)])
    with S.part("flight hall, ceiling", sun=0, cast=0) as p:
        roof(p, [(39.2, F + .7, 29.98), (48.8, F + .7, 29.98), (48.8, yb, 29.98), (39.2, yb, 29.98)], C + "dark"); p.box(38.6, 49.4, yb - .1, yb, 29.3, 29.98, C + "dark", skip="ktb")
    with S.part("flight hall, long lamp", sun=0, cast=0, line=.4) as p:
        for a in (.3, 2.5, 4.7):                                               # lamps in three rows
            for i in range(4):
                x = 40.05 + 2.06 * i; roof(p, [(x, a, 29.95), (x + 1.72, a, 29.95), (x + 1.72, a + .42, 29.95), (x, a + .42, 29.95)], C + "flame_c")
    with S.part("flight hall, model on two threads", sun=0, cast=0, line=.55) as p:      # the first aircraft of the place once more, small
        jet(p, 45.9, 2.0, 28.72, 2.9, 1, 7, -14, body="old", line="old_line", wing="old_wing")
        for x, h in ((45.35, 28.85), (46.55, 28.98)):
            p.box(x - .012, x + .012, 1.99, 2.01, h, 29.98, C + "steel_c", skip="tb")
    with S.part("flight hall, windows of its left side", sun=0, cast=0, line=.5) as p:   # in the thick wall over the door: a band of glass with a line of light under it
        k_ = Skin(p, (60, 0, 26))
        for i in range(4):
            a = -.4 + 2.1 * i; k_.face([(39.21, a, 28.0), (39.21, a + 1.95, 28.0), (39.21, a + 1.95, 29.25), (39.21, a, 29.25)], C + ("room_l" if i in (1, 2) else "glass_n"))
        k_ = Skin(p, (30, 0, 26))
        for i in range(4):
            a = -.4 + 2.1 * i; k_.face([(48.79, a, 28.0), (48.79, a + 1.95, 28.0), (48.79, a + 1.95, 29.25), (48.79, a, 29.25)], C + ("room_l" if i in (0, 3) else "glass_n"))
    with S.part("flight hall, light of its sides", sun=0, cast=0, line=0) as p:
        Skin(p, (60, 0, 26)).face([(39.22, F + .2, 27.55), (39.22, 8, 27.55), (39.22, 8, 27.67), (39.22, F + .2, 27.67)], C + "cyan"); Skin(p, (30, 0, 26)).face([(48.78, F + .2, 27.55), (48.78, 8, 27.55), (48.78, 8, 27.67), (48.78, F + .2, 27.67)], C + "cyan")
    lines("flight hall, joints of its sides", C + "wall_l", [([(x, a, 27.02), (x, a, 27.5)], .5) for x in (39.215, 48.785) for a in (1.65, 3.75, 5.85)], sun=0)
    # the departures board. It stands still; no digits, nothing round
    x0, x1, z0, z1, y = 40.2, 47.8, 24.5, 28.5, 7.2
    with S.part("departures, board", sun=0, cast=0) as p:
        p.box(x0, x1, y, y + .25, z0, z1, C + "white_b", left=C + "wall_l")
        for x in (x0 + 1.4, x1 - 1.4):
            p.box(x - .03, x + .03, y + .08, y + .14, z1, 30, C + "steel_c", skip="tb")
    with S.part("departures, field", sun=0, cast=0, line=.5) as p:
        p.mark(rect_(x0 + .13, x1 - .13, z0 + .13, z1 - .13), y, C + "board_d", .008)
    with S.part("departures, rows", sun=0, cast=0, line=0) as p:
        p.mark(rect_(x0 + .13, x1 - .13, z1 - .19, z1 - .13), y, C + "cyan", .02)
        for i, (words, gate, state) in enumerate(BOARD):
            h = z1 - .30 - .708 * (i + .5); p.mark(rect_(x0 + .26, x1 - .26, h - .30, h + .30), y, C + "board_m", .012)
            bar = lambda u, w, m: p.mark(rect_(u, u + w, h - .12, h + .12), y, C + m, .02)
            u = x0 + 1.75
            for w in words:
                bar(u, w, "cyan"); u += w + .16
            bar(x0 + 4.15, gate, "cyan"); bar(x0 + 5.55, state, "bar_a"); small_jet(p, x0 + .92, h, 1.0, y - .02, C + "cyan")
    # a desk with somebody, one bench
    with S.part("flight hall, desk", sun=0, cast=0) as p:
        p.box(40.0, 42.0, 5.0, 5.9, z, z + 1.1, C + "white", left=C + "wall_l", top=C + "white_b", skip="kb"); p.box(39.94, 42.06, 4.94, 5.96, z + 1.1, z + 1.2, C + "white_b", left=C + "wall_l"); p.box(40.1, 41.9, 4.98, 5.0, z + .48, z + .55, C + "cyan", skip="k")
    somebody("flight hall, at the desk", 41.0, 6.25, z, 1.92, "coat_t", foot=.40, skin="skin_b")
    with S.part("flight hall, on the desk", sun=0, cast=0, line=.5) as p:
        p.box(40.25, 40.75, 5.3, 5.36, z + 1.2, z + 1.56, C + "steel_c"); p.mark(rect_(40.31, 40.69, z + 1.26, z + 1.50), 5.3, C + "cyan"); p.box(41.6, 41.8, 5.3, 5.5, z + 1.2, z + 1.34, C + "yellow")
    with S.part("flight hall, bench", sun=0, cast=0) as p:
        p.box(44.7, 48.3, 5.5, 6.1, z + .34, z + .46, C + "wood", top=C + "wood_l"); p.box(44.7, 48.3, 6.1, 6.2, z + .55, z + .95, C + "wood", top=C + "wood_l")
        for x in (45.0, 46.4, 47.8):
            p.box(x, x + .16, 5.55, 6.05, z, z + .34, C + "steel_c", skip="b"); p.box(x + .04, x + .12, 6.1, 6.16, z + .4, z + .6, C + "steel_c")
    # those who wait for their flight
    human("flight hall, somebody reads", 45.45, 5.42, z, 1.78, "sit", "coat_s", "trousers", "hair", "skin", 1); human("flight hall, somebody sits beside", 47.35, 5.42, z, 1.74, "sit", "coat_v", "trousers_b", "hair_g", "skin_c", -1)
    human("flight hall, somebody looks at the board", 42.75, 6.9, z, 1.82, "back", "coat_g", "trousers", "hair_b", "skin", 1, bag="case_b", long=True)
    human("flight hall, somebody walks", 48.9, 6.7, z, 1.80, "walk", "coat", "trousers", "hair", "skin_b", -1, bag="case_a", long=True)
    with S.part("flight hall, luggage", sun=0, cast=0, line=.6) as p:
        p.box(46.15, 46.75, 5.05, 5.4, z + .04, z + .80, C + "case_a"); p.box(46.38, 46.52, 5.2, 5.24, z + .80, z + 1.02, C + "steel_c", skip="b"); p.box(46.85, 47.05 + .25, 4.95, 5.3, z + .02, z + .52, C + "sock", right=C + "sock_d", left=C + "sock_d")
        for h in (.26, .48):
            p.box(46.15, 46.75, 5.04, 5.05, z + h, z + h + .03, C + "case_l", skip="kb")
    with S.part("flight hall, shadows of the people", floor=1, sun=0, cast=0, line=0) as p:
        for x, y, w in ((43.45, 6.2, .5), (46.4, 5.3, 1.9), (48.95, 6.6, .55)):
            flat(p, [(*q, z + .012) for q in oval(x - .15, y, w, .22, 16)], C + "hall_s_d")


def rect_(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def signs():
    """The rest of the signs. when=1: for the room as it is built, when=2 for the turned one, where she runs from the airfield to the first deck."""
    for when, storey, plane in ((1, None, 1), (2, "1", 0)):                    # in the gallery, from the ceiling
        n = f"gallery, sign {when}"; sign_plate(n, 31.5, 17.55, 2.3, 1.0, 1.4, storey, "left", plane, when)
    with S.part("gallery, rods of the sign", sun=0, cast=0, line=0) as p:
        for x in (30.75, 32.25):
            p.box(x - .025, x + .025, 1.33, 1.38, 18.05, 19.0, C + "steel_c", skip="tb")
    sign_plate("flight hall, to the ramp", 49.62, 28.0, 1.36, .72, F + .09, None, "right", 1, 1); sign_plate("flight hall, to the bridge", 38.42, 28.0, 1.30, .72, F + .09, None, "left", 0, 2, -1)
    sign_plate("lift 3, sign", 66.0, 1.0, 1.30, 1.9, 3.5, "3", "up", 0, 2); sign_plate("lamp, sign on the roof", 9.0, 22.9, 1.30, 1.7, 3.6, "1", "down", 0, 2)
    sign_plate("lift 3, sign at its top", 61.2, LIP + 3.05, 1.24, 1.8, 3.6, "1", "down", 0, 1)
    with S.part("lift 3, post of the sign at its top", when=1, sun=0, cast=0, line=.5) as p:
        p.box(61.14, 61.26, 3.55, 3.63, LIP, LIP + 2.15, C + "rib", skip="tb")
    train_sign("exit, sign to the train", 85.0, OUT + 2.75, 2.5, 1.12, 3.8)
    with S.part("exit, posts of the sign", when=1, sun=0, cast=0, line=.5) as p:
        for x in (84.2, 85.8):
            p.box(x - .05, x + .05, 3.74, 3.82, OUT, OUT + 2.2, C + "rib", skip="tb")
    sign_plate("leap, sign", 26.9, 22.55, 1.5, 2.3, 3.2, None, "down", 0, 2, -1)
    for n, x, y, z0, z1 in (("lift 3", 66.0, 3.45, APRON, .1), ("lamp", 9.0, 3.55, BACK, 22.1), ("leap", 26.9, 3.15, 20.62, 21.45)):
        with S.part(f"{n}, post of the sign", when=2, sun=0, cast=0, line=.5) as p:
            p.box(x - .06, x + .06, y, y + .08, z0, z1, C + "rib", skip="tb")
    with S.part("leap, chevrons", floor=1, when=2, sun=0, cast=0, line=0) as p:              # down the tip, to the edge
        at = lambda x: TIP + (x - 25) / 3 if x < 28 else BACK
        for x in (27.85, 30.4, 32.95):                                          # none of them crosses the bend at x 28
            q = [(x, -.30), (x - 1.15, 1.45), (x, 3.2), (x - .75, 3.2), (x - 1.9, 1.45), (x - .75, -.30)]
            for a in ((0, 1, 4), (0, 4, 5), (1, 2, 3), (1, 3, 4)):
                Skin(p, (30, -30, 60)).face([(q[i][0], q[i][1], at(q[i][0]) + .012) for i in a], C + "yellow")
    for a, b, h, y1 in ((-34, 7.0, 10.6, 12), (8, 20, 18.95, 5.6), (25, 38, 18.95, 5.6), (28, 38, 11.9, 9), (38, 50, 29.9, 8), (52, 62, 6.5, 9)):
        S.dry(a, b, h, F, y1)


def side_pad():
    """A round pad beside the bridge with a small white aircraft on it, and a windsock."""
    x, y, z, r = 34.6, 10.5, BACK - .1, 3.7
    with S.part("side pad", sun=0, cast=0, line=.7) as p:
        a = oval(x, y, r, 3.2, 40); flat(p, [(*q, z) for q in a], C + "deck")
        for (ax, ay), (bx, by) in zip(a, a[1:] + a[:1]):
            p.face(p.pts([(ax, ay, z - .5), (bx, by, z - .5), (bx, by, z), (ax, ay, z)]), C + "white", True)
        roof(p, [(*q, z - .5) for q in a], C + "belly")
        p.extrude([(33.7, z - .5), (35.3, z - .5), (38.2, 15.4), (38.2, 13.4)], "xz", y - .4, y + .4, C + "white", side=C + "belly")
    with S.part("side pad, ring", sun=0, cast=0, line=0) as p:
        band(p, x, y, 2.95, .10, z + .01, C + "cyan", 48, up=True)
    with S.part("side pad, aircraft", sun=0, cast=0, line=.7) as p:
        jet(p, 34.7, 10.2, z + .82, 5.6, 1, 0, -10, gear=.80)
    with S.part("windsock", sun=0, cast=0, line=.6) as p:
        p.cyl((36.6, 5.2, 21.45), (36.6, 5.2, 27.7), .06, C + "rib", 8)
        for i in range(5):
            a, b = i / 5, (i + 1) / 5; f = lambda t: (36.55 - 2.8 * t, 27.05 - .05 * t, .56 - .30 * t)
            (xa, za, ra), (xb, zb, rb) = f(a), f(b); p.poly([(xb, 5.2, zb - rb), (xa, 5.2, za - ra), (xa, 5.2, za + ra), (xb, 5.2, zb + rb)], C + ("sock" if i % 2 == 0 else "white_b"))


# ================================================================== the ramp of the aircraft
SLOPE = lambda x: HALL - (x - 50) / 3 if x < 59 else LIP


def ramp():
    y1 = 7.0
    up, low = [(50, HALL), (59, LIP), (62, LIP)], [(50, HALL - 2.5), (59, LIP - 1.9), (62, LIP - 1.9)]
    with S.part("ramp, top", floor=1, cast=0, line=.4) as p:
        k = Skin(p, (56, -30, 60))
        for (a, za), (b, zb) in zip(up, up[1:]):
            k.face([(a, F + RIM, za), (b, F + RIM, zb), (b, y1, zb), (a, y1, za)], C + "deck")
    with S.part("ramp", floor=1, cast=0) as p:
        k = Skin(p, (56, -60, 20)); r = RIM
        for (a, za), (b, zb) in zip(up, up[1:]):
            k.face([(a, F, za - r), (b, F, zb - r), (b, F + r, zb), (a, F + r, za)], C + "edge")
        k.face([(x, F, z - r) for x, z in up] + [(x, F, z) for x, z in low[::-1]], C + "white")
        Skin(p, (90, -10, 18)).face([(62, F, LIP - 1.9), (62, y1, LIP - 1.9), (62, y1, LIP), (62, F, LIP - r)], C + "white_b")
        for (a, za), (b, zb) in zip(low, low[1:]):
            Skin(p, (56, 0, -20)).face([(a, F, za), (b, F, zb), (b, y1, zb), (a, y1, za)], C + "belly")
    with S.part("ramp, lit edge", sun=0, cast=0, line=0) as p:
        p.poly([(x, F - .006, z - RIM - .20) for x, z in up] + [(x, F - .006, z - RIM) for x, z in up[::-1]], C + "white_b")
    at = (50.6, 53.4, 56.2, 59.0, 61.6)
    with S.part("ramp, lamps in its front", sun=0, cast=0, line=.4) as p:
        for x in at:
            z = SLOPE(x) - .78; p.mark([(x - .27, z - .15), (x + .27, z - .15), (x + .27, z + .15), (x - .27, z + .15)], F, C + "flame_c", .01)
    for when in (1, 2):                                                       # painted on it, flat, all alike: they point the way she takes, down in this room, up in the turned one
        with S.part(f"ramp, chevrons {when}", floor=1, when=when, sun=0, cast=0, line=0) as p:
            for i in range(4):
                x = 50.9 + 2.7 * i; q = [(0, -.30), (1.15, 1.45), (0, 3.2), (.75, 3.2), (1.9, 1.45), (.75, -.30)]
                q = [(x + (a if when == 1 else 1.9 - a), b) for a, b in q]
                for a in ((0, 1, 4, 5), (1, 2, 3, 4)):
                    w = [(q[k][0], q[k][1], SLOPE(q[k][0]) + .010) for k in a]; k = Skin(p, (56, -30, 60)); k.face(w[:3], C + "yellow"); k.face([w[0], w[2], w[3]], C + "yellow")
    end_edge("ramp, its end", 62.0, 7.0, 0, LIP, 1, .5)
    lines("ramp, joints", C + "white", [([(x, F - .012, SLOPE(x) - .02), (x, F - .012, (HALL - 2.5 - (x - 50) * 2.4 / 9 if x < 59 else LIP - 1.9) + .02)], .65) for x in (52.0, 54.8, 57.6, 60.3)])
    for x in at:
        glows(f"ramp, lamp {x}", [(x, y1 - .3)], SLOPE(x + .2))
    # it hangs on the tower and on one strut
    with S.part("ramp, strut", cast=0) as p:
        p.extrude([(53, SHOP), (55, SHOP), (61.2, LIP - 1.9), (59.4, LIP - 1.9)], "xz", 1.8, 3.2, C + "shade_w", side=C + "wall_l")
    # beside it a second one for the aircraft that is ready to go
    with S.part("second ramp", sun=0, cast=0) as p:
        k = Skin(p, (56, -60, 40)); a, b = 8.4, 13.4
        for (xa, za), (xb, zb) in zip(up, up[1:]):
            k.face([(xa, a, za - .15), (xb, a, zb - .15), (xb, b, zb - .15), (xa, b, za - .15)], C + "deck_b")
        k.face([(x, a, z - .15) for x, z in up] + [(x, a, z - 1.1) for x, z in up[::-1]], C + "white")
        Skin(p, (90, 0, 18)).face([(62, a, LIP - 1.1), (62, b, LIP - 1.1), (62, b, LIP - .15), (62, a, LIP - .15)], C + "white_b")
        for (xa, za), (xb, zb) in zip(up, up[1:]):
            Skin(p, (56, 0, -20)).face([(xa, a, za - 1.1), (xb, a, zb - 1.1), (xb, b, zb - 1.1), (xa, b, za - 1.1)], C + "belly")
    with S.part("ready to go", sun=0, cast=0, line=.8) as p:
        jet(p, 56.0, 10.7, SLOPE(56.0) - .13 + 1.04 / math.cos(math.radians(18.4)), 6.4, 1, -18.4, -6, gear=1.04)
    q = [(.98, .012), (.80, .045), (.62, .060), (.310, .34), (.225, .34), (.335, .060), (.325, .125), (.08, .120), (.06, .05), (-.04, .125), (-.085, .125), (-.03, .015)]; q += [(a, -b) for a, b in q[::-1]]
    with S.part("ready to go, its shadow", sun=0, cast=0, line=0) as p:
        plan_(p, [(min(58.98, 55.75 + 6.4 * .95 * (a - .5)), 10.5 + 6.4 * .8 * b - .6 * (a - .5)) for a, b in q], C + "chevron", lambda x: SLOPE(x) - .125)
    with S.part("second ramp, its lines", sun=0, cast=0, line=0) as p:
        for a, b in ((8.62, 8.72), (13.08, 13.18)):
            for (xa, za), (xb, zb) in zip(up, up[1:]):
                Skin(p, (56, -60, 40)).face([(xa, a, za - .14), (xb, a, zb - .14), (xb, b, zb - .14), (xa, b, za - .14)], C + "white_b")


def mast():
    """Lift 3: an open mast, high above the ramp; a steel plate with an amber edge."""
    a, b, y, z0, z1 = 62.06, 64.94, 3.3, APRON, 22.3
    with S.part("mast", sun=0, cast=0, line=.7) as p:
        for x in (a, b):
            p.box(x - .10, x + .10, y - .10, y + .10, z0, z1, C + "rib", skip="b")
        h = z0 + 3.0
        while h < z1 + .1:
            p.box(a, b, y - .06, y + .06, h - .06, h + .06, C + "rib", skip="lr"); h += 3.0
        for i in range(8):
            h = z0 + 3.0 * i; s = i % 2
            p.cyl((b if s else a, y, h + .06), (a if s else b, y, h + 2.94), .045, C + "rib", 6)
    with S.part("mast, lamp", sun=0, cast=0, line=.5) as p:
        p.box(a - .25, b + .25, y - .16, y + .16, z1, z1 + .22, C + "white_b"); p.box(a + .3, b - .3, y - .17, y - .16, z1 + .05, z1 + .17, C + "flame_c", skip="k")
    with S.part("lift 3, plate", lift=2, sun=0, cast=0) as p:
        p.box(62.05, 64.95, F, 3.1, z0 - .26, z0, C + "steel_p", front=C + "sock", left=C + "sock", right=C + "sock", bottom=C + "dark")
        for x in (62.2, 64.72):
            p.box(x, x + .08, 2.95, 3.03, z0, z0 + 1.1, C + "rib", skip="b")
        p.box(62.2, 64.8, 2.95, 3.03, z0 + 1.06, z0 + 1.16, C + "rib")
    lift_arrows("lift 3", 2, (62.75, 63.5, 64.25), z0, .24, -1)
    with S.part("lift 3, foot", floor=1, sun=0, cast=0, line=.5) as p:
        flat(p, [(62.02, F + RIM + .01, z0 + .002), (65, F + RIM + .01, z0 + .002), (65, 3.6, z0 + .002), (62.02, 3.6, z0 + .002)], C + "deck_b")


def workshop():
    x0, x1, y, y1, g0, g1 = 52, 62, F + .1, 9.0, -1.35, 5.3
    with S.part("workshop, roof", floor=1, sun=0, cast=0) as p:
        k = Skin(p, (57, -40, 20)); r = RIM
        k.face([(x0, F, SHOP - r), (x1, F, SHOP - r), (x1, F + r, SHOP), (x0, F + r, SHOP)], C + "edge"); k.face([(x0, F, SHOP - .5), (x1, F, SHOP - .5), (x1, F, SHOP - r), (x0, F, SHOP - r)], C + "front")
        roof(p, [(x0, F, SHOP - .5), (x1, F, SHOP - .5), (x1, y, SHOP - .5), (x0, y, SHOP - .5)], C + "belly")
    with S.part("workshop, roof, top", floor=1, sun=0, cast=0, line=.4) as p:
        flat(p, [(x0, F + RIM, SHOP), (x1, F + RIM, SHOP), (x1, y1, SHOP), (x0, y1, SHOP)], C + "deck")
    lines("workshop, joints of the roof", C + "deck", [([(x, F + .14, SHOP + .006), (x, y1 - .05, SHOP + .006)], .5) for x in (54.5, 57.0, 59.5)], floor=1)
    with S.part("workshop, front", sun=0, cast=0) as p:
        p.extrude([[(x0, APRON - .9), (x1, APRON - .9), (x1, SHOP - .5), (x0, SHOP - .5)], [(53, g0), (61, g0), (61, g1), (53, g1)]], "xz", y, y + .5, C + "wall_l", side=C + "shade_w", back=False, sides=["", "", "", ""])
        p.poly([(x1, y, APRON), (x1, y1, APRON), (x1, y1, SHOP), (x1, y, SHOP - .5)], C + "white_b")
    b = y + 5.2
    with S.part("workshop, inside", sun=0, cast=0, line=.6) as p:
        p.poly([(52.2, b, g0), (61.8, b, g0), (61.8, b, g1 + .3), (52.2, b, g1 + .3)], C + "hall"); flat(p, [(52.2, y + .5, g0), (61.8, y + .5, g0), (61.8, b, g0), (52.2, b, g0)], C + "hall_f")
        roof(p, [(52.2, y + .5, g1 + .3), (61.8, y + .5, g1 + .3), (61.8, b, g1 + .3), (52.2, b, g1 + .3)], C + "dark")
        p.poly([(52.2, y + .5, g0), (52.2, b, g0), (52.2, b, g1 + .3), (52.2, y + .5, g1 + .3)], C + "hall_e"); p.poly([(61.8, b, g0), (61.8, y + .5, g0), (61.8, y + .5, g1 + .3), (61.8, b, g1 + .3)], C + "hall_e")
    with S.part("workshop, light", sun=0, cast=0, line=0) as p:
        p.poly([(52.2, b - .02, g0), (61.8, b - .02, g0), (61.8, b - .02, g0 + 1.5), (52.2, b - .02, g0 + 1.5)], C + "hall_d"); roof(p, [(53.6, y + 2.4, g1 + .27), (60.4, y + 2.4, g1 + .27), (60.4, y + 2.9, g1 + .27), (53.6, y + 2.9, g1 + .27)], C + "flame_c")
        for a, c in ((55.2, 1.5), (59.0, 1.5)):
            p.poly([(a - c, b - .03, g0 + 1.5), (a + c, b - .03, g0 + 1.5), (a + .5, b - .03, g1), (a - .5, b - .03, g1)], C + "hall_l")
    with S.part("workshop, aircraft", sun=0, cast=0, line=.7) as p:
        jet(p, 57.1, y + 2.6, .55, 6.6, 1, 4.0, -8)
        for x in (55.2, 58.9):                                              # on two trestles
            p.extrude([(x - .55, g0), (x - .40, g0), (x - .05, .05), (x + .05, .05), (x + .40, g0), (x + .55, g0), (x + .18, .22), (x - .18, .22)], "xz", y + 2.3, y + 2.5, C + "steel_p")
    somebody("workshop, mechanic", 54.0, y + 1.7, g0, 1.8, "sock", "trousers")
    with S.part("workshop, glass", sun=0, cast=0, line=0) as p:
        p.poly([(53, y + .2, g0), (61, y + .2, g0), (61, y + .2, g1), (53, y + .2, g1)], C + "glass_g")
        for a, w in ((53.8, 1.2), (55.3, .4), (58.4, 1.5)):
            p.poly([(a, y + .19, g0), (a + w, y + .19, g0), (a + w + 1.9, y + .19, g1), (a + 1.9, y + .19, g1)], C + "glass_l")
    with S.part("workshop, frame of the glass", sun=0, cast=0, line=.5) as p:
        for x in (55.0, 57.0, 59.0):
            p.box(x - .05, x + .05, y + .16, y + .28, g0, g1, C + "rib", skip="tb")
        p.box(53, 61, y + .16, y + .28, 3.9, 4.0, C + "rib", skip="lr")
    lines("tower, joints of its right side", C + "white_b", [([(52.01, y_, h), (52.01, 9.2, h)], .5) for y_ in (F + .1,) for h in (9.6, 13.0, 16.4)] + [([(52.01, 4.2, 9.6), (52.01, 4.2, 13.0)], .5), ([(52.01, 2.0, 13.0), (52.01, 2.0, 16.4)], .5)])
    lines("workshop, joints", C + "wall_l", [([(52, y - .01, 1.7), (53, y - .01, 1.7)], .5), ([(61, y - .01, 1.7), (62, y - .01, 1.7)], .5), ([(62.01, y, 1.7), (62.01, y1, 1.7)], .5)])


# ================================================================== the airfield
TOP = lambda x: APRON if x < 81 else OUT if x > 84 else APRON + (x - 81) / 3    # the floor of the walk along it


def painted(p, q, w, z, mat):
    """A line painted on the ground."""
    for i in range(len(q) - 1):
        (xa, ya), (xb, yb) = q[i], q[i + 1]; l = math.dist(q[i], q[i + 1]) / (w / 2); nx, ny = -(yb - ya) / l, (xb - xa) / l
        flat(p, [(xa + nx, ya + ny, z), (xa - nx, ya - ny, z), (xb - nx, yb - ny, z), (xb + nx, yb + ny, z)], C + mat)


def under_field():
    """What carries the airfield: the same dark beam as under the first deck, on few piers. In the open bays one looks down into the haze."""
    y = F + .13; hi, z1, z2, lo = -.87, -1.12, -1.25, -1.64
    def slab(p, a, b, u, v, mat, y0=y, y1=.6, **how):                       # from a to b, u to v below the floor, along with its step
        x = [a] + [c for c in (81, 84) if a < c < b] + [b]
        p.extrude([(c, TOP(c) + u) for c in x] + [(c, TOP(c) + v) for c in x[::-1]], "xz", y0, y1, C + mat, back=False, **how)
    with S.part("under the field, beam", cast=0) as p:
        slab(p, 52, 106, lo, z1, "works")
        for a, b in ((52, 53.1), (55.6, 58.4), (62.3, 63.2), (67.6, 70.4), (77.8, 78.4), (79.0, 82.2), (84.6, 85.4), (88.2, 106)):
            slab(p, a, b, z1, hi, "works")
        slab(p, 71.8, 77.8, z1, hi, "works", y + .03)
        for a, b in ((53.5, 54.6), (63.6, 64.7), (71.0, 72.1), (77.5, 78.6), (85.5, 86.7)):                 # the hanging blocks
            slab(p, a, b, -1.47, hi, "works", y - .16, y)
        slab(p, 52, 106, lo, lo + .13, "grey", y - .07, y)                                                 # the lower flange
    with S.part("under the field, piers", cast=0) as p:
        for x, w in ((57.0, 1.7), (69.0, 1.9), (79.7, 1.5), (90.6, 1.8)):
            h = w / 2; t = TOP(x) + lo
            p.extrude([(x - h, -18), (x + h, -18), (x + h, t - .5), (x + h + .55, t), (x - h - .55, t), (x - h, t - .5)], "xz", y + .16, 1.4, C + "works", back=False)
            p.box(x - h * .42, x + h * .42, y + .10, y + .16, -18, t - .34, C + "grey", skip="kt")
    with S.part("under the field, behind the slots", cast=0, sun=0) as p:
        slab(p, 52, 106, -1.5, hi, "slot", -.5, -.45)
        for a in (55.0, 59.4, 60.6, 61.8, 65.6, 66.8, 70.8, 78.7, 82.9, 83.9, 87.1, 87.7):
            slab(p, a, a + .12, z1, hi, "navy", -.75, -.55)
    with S.part("under the field, grille", cast=0, sun=0) as p:
        a = 72.6
        while a < 77.1:
            p.extrude([(a, APRON + z2 + .04), (a + .10, APRON + z2 + .04), (a + .10, APRON + hi), (a, APRON + hi)], "xz", y - .012, y + .02, C + "slot", back=False); a += .22
    q = [([(x, y - .006, TOP(x) + lo + .13), (x, y - .006, TOP(x) + z1 - .02)], .6) for x in (55.6, 58.4, 60.8, 63.2, 66.6, 70.4, 74.8, 82.2, 84.6, 88.2)]
    lines("under the field, seams", C + "works", q)
    with S.part("under the field, lights", line=0, cast=0, sun=0) as p:
        for u, m, w in ((60.0, "cyan", .5), (65.6, "cyan_b", .42), (74.6, "cyan", .5), (75.3, "cyan", .12), (87.0, "cyan_b", .42)):
            p.box(u, u + w, y - .012, y, TOP(u) - 1.42, TOP(u) - 1.38, C + m, skip="k")
        for u in (55.9, 67.9, 78.9, 82.6, 85.0):
            p.box(u, u + .13, y - .02, y, TOP(u) - 1.40, TOP(u) - 1.34, C + "amber", skip="k")
    # deeper: the next rows of piers, paler and paler; a line on which wagons go
    with S.part("under the field, second piers", cast=0, sun=0, line=.6) as p:
        for x in (50.5, 62.6, 74.7, 86.8):
            p.box(x - .95, x + .95, 11, 13, -30, -3, C + "steel_c", skip="kt", left=C + "works", right=C + "works"); p.box(x - .4, x + .4, 10.94, 11, -30, -3, C + "works", skip="kt")
    with S.part("under the field, third piers", cast=0, sun=0, line=.4) as p:
        for x in (52, 65.4, 78.8, 92.2):
            p.box(x - 1.3, x + 1.3, 30, 33, -44, -3, C + "near", skip="kt", left=C + "near_b", right=C + "near_b")
    with S.part("under the field, line of the wagons", cast=0, sun=0, line=.5) as p:
        p.box(34, 118, 19, 21, -12.75, -12.2, C + "leg", skip="k", top=C + "leg_lit")
        for x in (45, 58.8, 71.6, 84.4, 97.2):
            p.box(x - .5, x + .5, 19.5, 20.5, -40, -12.75, C + "leg", skip="kt")
    with S.part("under the field, wagons", cast=0, sun=0, line=.5, goes=[-96, 0, 34, 9, 12]) as p:
        for i in range(4):
            x = 98 + 4.1 * i; p.extrude([(x, -12.1), (x + 3.9, -12.1), (x + 3.9, -11.05), (x + (.5 if i == 0 else .0), -10.95), (x, -11.4)], "xz", 19.4, 20.6, C + ("white" if i else "sock"), side=C + "wall_l", back=False)
            p.mark(rect_(x + .3, x + 3.6, -11.62, -11.50), 19.39, C + "cyan")
    with S.part("under the field, haze", sun=0, cast=0, line=0) as p:
        for i, z in enumerate((-7.0, -8.5, -10.0)):
            p.poly([(62.4, 29.0 - .3 * i, -40), (120, 29.0 - .3 * i, -40), (120, 29.0 - .3 * i, z), (62.4, 29.0 - .3 * i, z)], C + "mist")


def boarding(name, x, y, z, h, way=1):
    """Steps on wheels that lead up to the door of an aircraft. x: the middle of the upper plate, h: how high it is. They go down on the side `way`."""
    n = 6; r = .36
    with S.part(name, sun=0, cast=0, line=.6) as p:
        q = [(-.45, h)] + [v for i in range(n) for v in ((.45 + r * i * .8, h - h * i / n), (.45 + r * i * .8, h - h * (i + 1) / n))][:-1] + [(.45 + r * n * .8, 0), (.45 + r * n * .8 - .5, 0), (-.45, h - .34)]
        p.extrude([(x + way * a, z + b) for a, b in q], "xz", y - .5, y + .5, C + "white", side=C + "shade_w")
        p.box(x - .36, x - .28, y - .4, y + .4, z + .2, z + h - .3, C + "steel_c"); p.box(x + .28, x + .36, y - .4, y + .4, z + .2, z + h - .3, C + "steel_c")
        p.box(min(x - way * .45, x + way * 1.5), max(x - way * .45, x + way * 1.5), y - .45, y + .45, z + .16, z + .34, C + "yellow", side=C + "yellow_d") if False else p.box(min(x - way * .5, x + way * 1.3), max(x - way * .5, x + way * 1.3), y - .45, y + .45, z + .16, z + .36, C + "yellow")
        for a in (-.25, 1.0):
            p.cyl((x + way * a, y - .5, z + .17), (x + way * a, y - .42, z + .17), .17, C + "jet_dark", 12)
        e = (x + way * (.45 + r * n * .8), z + .85)
        for b in (y - .5, y + .5):
            p.tube([(x - way * .45, b, z + h + .85), (x + way * .45, b, z + h + .85), (e[0], b, e[1])], .025, C + "steel_p", 5)
            for a, zz in ((-.45, h), (.45, h), (.45 + r * n * .4, h * .5), (.45 + r * n * .8, 0)):
                p.box(x + way * a - .02, x + way * a + .02, b - .02, b + .02, z + zz, z + zz + .85, C + "steel_p", skip="tb")


def cart(name, x, y, z, kind, way=1):
    """The small vehicles of an airfield. kind: fuel (a tank), power (a box with cables), loader (a plate on a cross of bars)."""
    X = lambda a, b: (min(x + way * a, x + way * b), max(x + way * a, x + way * b))
    with S.part(name, sun=0, cast=0, line=.6) as p:
        w = lambda *us: [p.cyl((x + way * u, y - .02, z + .27), (x + way * u, y + .2, z + .27), .27, C + "jet_dark", 14) and None or p.cyl((x + way * u, y - .04, z + .27), (x + way * u, y - .015, z + .27), .11, C + "steel_p", 8) for u in us]
        if kind == "fuel":
            p.box(*X(0, 3.5), y, y + 1.5, z + .30, z + .52, C + "steel_c")
            p.cyl((x + way * .1, y + .75, z + 1.10), (x + way * 2.25, y + .75, z + 1.10), .60, C + "white", 18, cap=C + "white_b")
            for u in (.45, 1.15, 1.85):
                p.cyl((x + way * u, y + .75, z + 1.10), (x + way * (u + .06), y + .75, z + 1.10), .615, C + "sock", 18)
            p.extrude([(x + way * a, z + b) for a, b in ((2.45, .30), (3.6, .30), (3.6, .85), (3.35, 1.45), (2.45, 1.45))], "xz", y + .05, y + 1.45, C + "yellow", side=C + "yellow_d")
            p.extrude([(x + way * a, z + b) for a, b in ((2.85, .86), (3.52, .86), (3.30, 1.36), (2.85, 1.36))], "xz", y + .03, y + .05, C + "jet_glass", back=False); w(.55, 1.35, 3.0)
        elif kind == "power":
            p.box(*X(0, 1.5), y, y + .9, z + .26, z + 1.0, C + "yellow", left=C + "yellow_d", right=C + "yellow_d"); p.box(*X(.15, .95), y - .015, y, z + .45, z + .85, C + "steel_c", skip="k"); w(.28, 1.22)
            for i in range(4):
                p.box(*X(.22 + .18 * i, .30 + .18 * i), y - .03, y - .015, z + .50, z + .80, C + "grey", skip="k")
        else:
            p.box(*X(0, 3.0), y, y + 1.4, z + .26, z + .50, C + "yellow", left=C + "yellow_d", right=C + "yellow_d"); w(.4, 2.6)
            for b in (y + .1, y + 1.25):
                for q in (((.3, .5), (2.7, 1.55)), ((2.7, .5), (.3, 1.55))):
                    p.cyl((x + way * q[0][0], b, z + q[0][1]), (x + way * q[1][0], b, z + q[1][1]), .05, C + "steel_p", 6)
            p.box(*X(-.1, 3.1), y - .05, y + 1.45, z + 1.55, z + 1.72, C + "steel_c", top=C + "steel_p")
            p.box(*X(.2, 1.35), y + .1, y + 1.2, z + 1.72, z + 2.45, C + "case_a"); p.box(*X(1.5, 2.6), y + .1, y + 1.2, z + 1.72, z + 2.30, C + "white")
    with S.part(name + ", shadow", sun=0, cast=0, line=0) as p:
        a, b = X(-.35, {"fuel": 3.7, "power": 1.6}.get(kind, 3.2)); flat(p, [(a - .2, y - .3, z + .012), (b, y - .3, z + .012), (b, y + 1.4, z + .012), (a - .2, y + 1.4, z + .012)], C + "field_d")


def hangar():
    """The house of the second gate: white, its roof leans, its door is open and there is light in it. It covers the terraces behind it."""
    a, b, y, y1, yi, z = 50.9, 59.2, 23.4, 32.0, 29.0, APRON
    L = [(a, z), (b, z), (b, 1.9), (57.7, 3.9), (a, 3.3)]
    with S.part("hangar", sun=0, cast=0, line=.7) as p:
        p.extrude([L, [(52.2, z + .01), (57.5, z + .01), (57.5, 1.75), (52.2, 1.75)]], "xz", y, y1, C + "wall_l", front=C + "wall_l", sides=["", C + "white_b", C + "white_b", C + "edge", C + "shade_w"], back=False)
        p.extrude([(a - .1, 3.3), (57.75, 3.9), (b + .35, 1.75), (b + .35, 2.05), (57.85, 4.2), (a - .1, 3.6)], "xz", y - .5, y1, C + "white_b", side=C + "edge")      # its roof stands out
    with S.part("hangar, inside", sun=0, cast=0, line=.5) as p:
        p.poly([(52.0, yi, z), (57.8, yi, z), (57.8, yi, 2), (52.0, yi, 2)], C + "hall"); flat(p, [(52.0, y, z + .01), (57.8, y, z + .01), (57.8, yi, z + .01), (52.0, yi, z + .01)], C + "hall_f")
        p.poly([(52.2, y, z), (52.2, yi, z), (52.2, yi, 2), (52.2, y, 2)], C + "hall_e"); p.poly([(57.5, yi, z), (57.5, y, z), (57.5, y, 2), (57.5, yi, 2)], C + "hall_d")
    with S.part("hangar, light", sun=0, cast=0, line=0) as p:
        p.mark(rect_(52.2, 57.5, z, z + 1.1), yi - .02, C + "hall_d")
        for x in (53.0, 54.5, 56.0):
            p.mark(rect_(x, x + 1.0, 1.42, 1.56), y + 2.0, C + "flame_c")
    with S.part("hangar, aircraft", sun=0, cast=0, line=.6) as p:
        jet(p, 54.9, 26.3, z + 1.0, 4.9, -1, 0, 24, gear=.92)
    with S.part("hangar, front", sun=0, cast=0, line=.5) as p:               # the leaves of its door, pushed aside; a step in its foot
        p.box(51.0, 52.2, y - .12, y, z, 1.95, C + "shade_w", skip="kb", right=C + "white_b"); p.box(57.5, 58.7, y - .12, y, z, 1.95, C + "shade_w", skip="kb", right=C + "white_b")
        p.box(52.0, 57.7, y - .2, y, 1.75, 1.95, C + "steel_c", skip="k")
    with S.part("hangar, lights", sun=0, cast=0, line=0) as p:
        p.mark(rect_(52.4, 57.3, 1.80, 1.88), y - .21, C + "cyan");
        for i in range(3):
            p.poly([(51.4 + .5 * i, y - .01, 2.2), (51.62 + .5 * i, y - .01, 2.2), (52.0 + .5 * i, y - .01, 3.0), (51.78 + .5 * i, y - .01, 3.0)], C + "sign")
    with S.part("hangar, number", reads=1, sun=0, cast=0, line=0) as p:
        letters(p, "2", 57.0, 2.16, 1.15, y - .01, C + "sign", .20)
    with S.part("hangar, windows of its side", sun=0, cast=0, line=.5) as p:
        for i in range(4):
            u = y + 1.0 + 1.75 * i; p.poly([(b + .01, u, -.35), (b + .01, u + 1.35, -.35), (b + .01, u + 1.35, .95), (b + .01, u, .95)], C + ("room_l" if i in (0, 2) else "glass_n"))
        p.poly([(b + .01, y + 2.8, z), (b + .01, y + 4.0, z), (b + .01, y + 4.0, -.55), (b + .01, y + 2.8, -.55)], C + "steel_c")
    lines("hangar, joints", C + "wall_l", [([(a, y - .01, 1.95), (52.2, y - .01, 1.95)], .4), ([(58.7, y - .01, .0), (b, y - .01, .0)], .4), ([(54.8, y - .01, 1.95), (54.8, y - .01, 3.6)], .4), ([(56.7, y - .01, 1.95), (56.7, y - .01, 3.8)], .4), ([(b + .01, y, -.55), (b + .01, y1, -.55)], .4)], sun=0)
    with S.part("hangar, on its roof", sun=0, cast=0, line=.5) as p:
        p.box(52.2, 54.0, 27.0, 28.5, 3.5, 4.25, C + "shade_w", top=C + "white_b", right=C + "white_b"); p.box(54.6, 55.3, 27.3, 28.1, 3.7, 4.15, C + "wall_l", top=C + "white_b"); p.cyl((56.2, 27.5, 3.8), (56.2, 27.5, 6.6), .05, C + "rib", 6)
    with S.part("hangar, its shadow", sun=0, cast=0, line=0) as p:
        flat(p, [(a - 2, y - 1.4, z + .012), (57.6, y - 1.4, z + .012), (b, y, z + .012), (a - 2, y, z + .012)], C + "field_d")


def far_end():
    """The far end of the runway: the terminal with its three gates, small aircraft at them, the control tower on its house."""
    W, G, z, y = C + "far_pale", C + "far_shade", APRON, 54.5
    def house(p, x0, x1, h, d=4.5):
        p.box(x0, x1, y, y + d, z, z + h, W, left=G, right=C + "far_white", top=C + "far_white", skip="kb"); p.box(x0 - .5, x1 + .5, y - 1.6, y + d, z + h, z + h + .28, C + "far_white", bottom=G, left=G)
    with S.part("far end, houses", sun=0, cast=0, line=.5) as p:
        house(p, 53.2, 69.2, 3.1); house(p, 79.2, 95.5, 3.1)
        p.box(55, 60.2, y + 1.2, y + 4, z + 3.38, z + 4.4, W, left=G, top=C + "far_white", skip="kb"); p.box(62.8, 64.4, y + 1.6, y + 3.4, z + 3.38, z + 4.0, C + "far_panel", top=C + "far_white", skip="kb"); p.box(90, 94.4, y + 1.2, y + 4, z + 3.38, z + 4.2, W, left=G, top=C + "far_white", skip="kb")
        for x0, x1 in ((53.8, 68.6), (80.0, 94.9)):
            p.box(x0, x1, y - .05, y, z + .7, z + 2.5, C + "far_glass", skip="k")
        # the control tower: a shaft with a slit of glass, the room at its top leans out, a ring of lamps
        p.extrude([(82.9, z + 3), (85.3, z + 3), (84.9, 8.2), (83.3, 8.2)], "xz", 56, 57.8, W, side=G); p.extrude([(82.7, 8.2), (85.5, 8.2), (86.5, 10.7), (81.7, 10.7)], "xz", 55, 58.6, C + "far_glass", side=C + "far_glass_a")
        p.box(81.4, 86.8, 54.7, 59, 10.7, 11.2, C + "far_white", left=G); p.box(82.4, 85.8, 55, 58.6, 7.85, 8.2, C + "far_white", left=G); p.box(83.5, 84.7, 56, 57.4, 11.2, 11.9, C + "far_panel", top=C + "far_white")
        p.cyl((84.1, 56.6, 11.9), (84.1, 56.6, 16.2), .07, C + "far_deep", 5)
    with S.part("far end, light behind the glass", sun=0, cast=0, line=0) as p:
        for a, w in ((54.4, 2.2), (57.2, 1.2), (61.0, 2.6), (65.4, 1.6), (81.2, 1.8), (86.0, 2.6), (91.4, 1.4)):
            p.box(a, a + w, y - .09, y - .05, z + 1.35, z + 2.2, C + "flame", skip="k")
        p.box(82.4, 85.8, 54.94, 55, 9.15, 9.55, C + "flame", skip="k"); p.box(83.96, 84.24, 55.94, 56, 1.8, 7.6, C + "far_glass", skip="k")
        for x0, x1 in ((52.7, 69.7), (78.7, 96.0)):
            p.box(x0, x1, y - 1.62, y - 1.6, z + 3.08, z + 3.16, C + "cyan", skip="k")
        for u in (84.1,):
            p.box(u - .16, u + .16, 56.4, 56.8, 16.2, 16.5, C + "amber", skip="k")
    lines("far end, posts of the glass", C + "far_deep", [([(x, y - .12, z + .7), (x, y - .12, z + 2.5)], .4) for x0 in (53.8, 80.0) for x in [x0 + 1.48 * i for i in range(1, 10)]], sun=0)
    for i, (x, n) in enumerate(((54.2, "1"), (59.9, "2"), (65.4, "3"))):     # the gates: a number over a bridge that comes towards us
        with S.part(f"far end, gate {i}", sun=0, cast=0, line=.5) as p:
            p.box(x, x + 1.7, y - 1.75, y - 1.62, z + 3.3, z + 5.0, C + "sign_d", skip="kb"); p.box(x + .8, x + .9, y - 1.7, y - 1.6, z + 3, z + 3.3, C + "far_deep", skip="tb")
            p.box(x + 2.3, x + 3.3, y - 5.4, y, z + .95, z + 1.95, W, left=G, right=C + "far_white", top=C + "far_white", bottom=G); p.box(x + 2.1, x + 3.5, y - 6.2, y - 5.0, z + .85, z + 2.1, W, left=G, right=C + "far_white", top=C + "far_white", bottom=G); p.box(x + 2.35, x + 3.25, y - 6.24, y - 6.2, z + 1.25, z + 1.8, C + "far_glass", skip="k")
            p.box(x + 2.65, x + 2.95, y - 5.8, y - 5.5, z, z + .85, C + "far_deep", skip="tb")
        with S.part(f"far end, number {i}", reads=1, sun=0, cast=0, line=0) as p:
            letters(p, n, [x + .85], z + 3.55, 1.2, y - 1.76, C + "cyan", .19)
    for i, (x, b, long, way, yaw) in enumerate(((66.2, 48.6, 5.4, 1, 14), (91.0, 47.0, 6.2, -1, -24))):
        with S.part(f"far end, aircraft {i}", sun=0, cast=0, line=.45) as p:
            jet(p, x, b, z + .95, long, way, 0, yaw, gear=.9, body="jet_far", line="cyan_b", wing="jet_far", glass="far_glass", n=12, fine=False)
    with S.part("far end, somebody rolls to the runway", sun=0, cast=0, line=.45, goes=[33, 0, 40, 7, 9]) as p:
        jet(p, 57, 44.0, z + .95, 6.2, 1, 0, 0, gear=.9, body="jet_far", line="cyan_b", wing="jet_far", glass="far_glass", n=12, fine=False)
    with S.part("far end, trail of the one that climbs", sun=0, cast=0, line=0, goes=[104, 34, 44, 12, 14]) as p:       # it fades behind it
        u = Vector((104, 0, 34)).normalized(); n = Vector((-u.z, 0, u.x)) * .13
        for i in range(6):
            a, b = Vector((34, 100, -2)) - u * (5.6 + 4.6 * i), Vector((34, 100, -2)) - u * (5.6 + 4.6 * (i + 1)); w0, w1 = 1 + .35 * i, 1 + .35 * (i + 1)
            p.poly([tuple(a - n * w0), tuple(a + n * w0), tuple(b + n * w1), tuple(b - n * w1)][::-1], C + f"trail_{i}")
    with S.part("far end, somebody climbs away", sun=0, cast=0, line=.4, goes=[104, 34, 44, 12, 14]) as p:
        jet(p, 34, 100, -2, 9.5, 1, 16, 0, body="jet_far", line="cyan_b", wing="jet_far", glass="far_glass", n=12, fine=False)


def airfield():
    y, yb, L = F, 4.0, [(62, APRON), (81, APRON), (84, OUT), (106, OUT)]
    with S.part("airfield, walk", floor=1, cast=0, line=.4) as p:
        k = Skin(p, (80, -30, 60))
        for (a, za), (b, zb) in zip(L, L[1:]):
            k.face([(a, y + RIM, za), (b, y + RIM, zb), (b, yb, zb), (a, yb, za)], C + "deck")
    with S.part("airfield, front", floor=1, cast=0) as p:
        k = Skin(p, (80, -60, 4)); r = RIM
        for (a, za), (b, zb) in zip(L, L[1:]):
            k.face([(a, y, za - r), (b, y, zb - r), (b, y + r, zb), (a, y + r, za)], C + "edge")
        k.face([(a, y, z - r) for a, z in L] + [(a, y, z - .62) for a, z in L[::-1]], C + "front")
        k.face([(a, y, z - .62) for a, z in L] + [(a, y, z - .84) for a, z in L[::-1]], C + "grey")
    under_field()
    q = [([(a, y + .14, z + .006), (a, yb - .04, z + .006)], .6) for a, z in ((66.5, APRON), (71.0, APRON), (75.5, APRON), (80, APRON), (87, OUT), (91.5, OUT))]
    lines("airfield, joints of the walk", C + "deck", q + [([(62.1, yb, APRON + .006), (81, yb, APRON + .006)], .5)], floor=1)
    lines("airfield, joints of its front", C + "front", [([(a, y - .006, TOP(a) - .13), (a, y - .006, TOP(a) - .83)], .55) for a in (66.5, 71.0, 75.5, 80, 87, 91.5)], floor=1)
    glows("airfield, lamps", [(74, 3.5), (77.5, 3.5), (81, 3.5)], APRON); glows("airfield, lamps of the taxiway", [(84.6, 3.5), (88, 3.5)], OUT)
    z = APRON
    with S.part("airfield, field", sun=0, cast=0, line=.6) as p:
        plan_(p, [(62.02, yb), (128, yb), (128, 60), (53, 60), (53, 30.6), (46, 20), (46, 9.2), (62.02, 9.2)], C + "field_a", z)
    with S.part("airfield, runway", sun=0, cast=0, line=0) as p:
        z = APRON + .01; flat(p, [(70.8, 5, z), (77.2, 5, z), (77.2, 60, z), (70.8, 60, z)], C + "field_b")
        flat(p, [(77.2, 18.5, z), (128, 18.5, z), (128, 23.5, z), (77.2, 23.5, z)], C + "field_c"); flat(p, [(53, 42, z), (70.8, 42, z), (70.8, 46, z), (53, 46, z)], C + "field_c")
        z += .01
        for a in (70.95, 76.85):
            flat(p, [(a, 5, z), (a + .2, 5, z), (a + .2, 60, z), (a, 60, z)], C + "field_w")
        for i in range(8):                                                   # where it begins
            a = 71.5 + .7 * i; flat(p, [(a, 6.2, z), (a + .38, 6.2, z), (a + .38, 9.0, z), (a, 9.0, z)], C + "field_w")
        b = 11.0
        while b < 58:
            flat(p, [(73.86, b, z), (74.14, b, z), (74.14, b + 2.2, z), (73.86, b + 2.2, z)], C + "field_w"); b += 4.4
        # the lines that lead to the places of the aircraft
        painted(p, smooth([(70.4, 38), (67.5, 37), (66.0, 33), (65.8, 27), (65.7, 17)], 5), .16, z, "field_y"); painted(p, [(63.2, 17), (68.2, 17)], .16, z, "field_y"); painted(p, [(55, 26), (55, 21), (58.5, 18.6), (65.7, 18.6)], .16, z, "field_y")
        painted(p, smooth([(77.6, 21), (81, 19.5), (82.6, 16), (84.4, 14.0), (94, 13.6)], 5), .16, z, "field_y"); painted(p, [(84.8, 10.2), (84.8, 16.6)], .16, z, "field_y")
        for q in ([(60.4, 28), (69.4, 28)], [(60.4, 14.6), (69.4, 14.6)], [(60.4, 14.6), (60.4, 28)]):
            painted(p, q, .10, z, "field_w")
    lines("airfield, joints of the field", C + "field_a", [([(a, yb + .1, APRON + .012), (a, 59, APRON + .012)], .3) for a in (66.0, 81.5, 88)] + [([(62.1, b, APRON + .012), (70.2, b, APRON + .012)], .3) for b in (12, 30)] + [([(77.8, b, APRON + .012), (110, b, APRON + .012)], .3) for b in (9.0, 27)], sun=0)
    with S.part("airfield, lights", sun=0, cast=0, line=0) as p:
        b = 6.0
        while b < 59:
            for a in (70.35, 77.45):
                p.box(a, a + .26, b, b + .26, APRON, APRON + .20, C + "lamp_w", skip="kb")
            b += 2.9
    with S.part("airfield, masts with lamps", sun=0, cast=0, line=.5) as p:
        for x, b in ((69.3, 26), (69.3, 44), (79.0, 28.5)):
            p.cyl((x, b, APRON), (x, b, 6.6), .11, C + "rib", 8, r2=.06); p.box(x - 1.0, x + 1.0, b - .1, b + .1, 6.55, 6.75, C + "rib"); p.box(x - .25, x + .25, b - .25, b + .25, APRON, APRON + .5, C + "steel_p")
            for u in (-.95, -.35, .25):
                p.box(x + u, x + u + .7 * .9, b - .22, b - .1, 6.75, 7.2, C + "white_b", front=C + "lamp_w")
    hangar(); far_end()
    z = APRON
    # two aircraft with their people: one by the runway, one near to us
    x, b, k = 65.9, 23.0, 7.2
    with S.part("airfield, aircraft by the runway", sun=0, cast=0, line=.65) as p:
        jet(p, x, b, z + 1.12, k, 1, 0, -6, gear=1.06)
    jet_shadow("airfield, shadow of the aircraft by the runway", x - .3, b - .3, z + .025, k, 1, -6, "field_d")
    boarding("airfield, steps", x + .116 * k + .05, b - 1.35, z, 1.02, 1)
    human("airfield, pilot", x + 3.55, b - 1.9, z, 1.72, "walk", "coat_g", "trousers", "hair", way=1); human("airfield, crew", x + 1.0, b - 1.3, z + 1.02, 1.66, "stand", "coat_t", "trousers", "hair_b", "skin_b")
    cart("airfield, fuel cart", 61.4, 19.2, z, "fuel", 1)
    with S.part("airfield, hose", sun=0, cast=0, line=0) as p:
        p.tube(smooth([(63.0, 20.7, z + .5), (63.5, 21.4, z + .06), (64.3, 21.0, z + .06), (64.9, 21.8, z + .08), (65.2, 22.0, z + .9)], 5), .05, C + "jet_dark", 5, False)
    x, b, k = 89.9, 13.6, 7.8
    with S.part("airfield, aircraft near to us", sun=0, cast=0, line=.75) as p:
        jet(p, x, b, z + 1.20, k, -1, 0, 6, gear=1.14)
    jet_shadow("airfield, shadow of the aircraft near to us", x - .3, b - .3, z + .025, k, -1, 6, "field_d")
    human("airfield, somebody waves it in", 84.3, 12.2, z, 1.8, "wave", "sock", "trousers", "hair", way=-1)
    cart("airfield, power cart", 90.2, 9.6, z, "power", 1); cart("airfield, loader", 92.6, 9.4, z, "loader", 1)
    with S.part("airfield, cables", sun=0, cast=0, line=0) as p:
        p.tube(smooth([(90.2, 10.0, z + .5), (89.5, 9.8, z + .05), (88.6, 10.6, z + .05), (88.0, 11.6, z + .05), (88.2, 12.6, z + .7)], 5), .045, C + "jet_dark", 5, False)
        p.tube(smooth([(90.2, 10.3, z + .4), (89.8, 10.6, z + .05), (89.2, 11.4, z + .05), (89.3, 12.6, z + .7)], 5), .04, C + "sock", 5, False)
    with S.part("airfield, cones", sun=0, cast=0, line=.4) as p:
        for a, c in ((61.0, 15.2), (69.0, 15.2), (69.0, 27.2), (86.2, 10.0), (94.2, 9.6)):
            p.lathe(a, c, [(.17, z + .02), (.05, z + .5)], C + "sock", 8)
    with S.part("somebody takes off", sun=0, cast=0, line=.6, goes=[62, 15, 6.5, 8, 1.5]) as p:                 # below her, while she falls
        jet(p, 43, 12.5, 2.4, 5.4, 1, 13, -8)


def tug():
    x, z, y0, y1 = 67.0, APRON, .95, 3.4
    with S.part("roof of the tug", floor=2, sun=0, cast=0) as p:
        p.box(x, x + 3, .9, 3.4, -.24, 0, C + "edge", front=C + "white_b", left=C + "wall_l", bottom=C + "belly")
    with S.part("tug", sun=0, cast=0) as p:
        p.extrude([(x + .15, z + .34), (x + 2.95, z + .34), (x + 2.95, z + .92), (x + 2.55, z + 1.04), (x + 1.75, z + 1.04), (x + 1.65, z + .92), (x + .15, z + .92)], "xz", y0 + .1, y1 - .1, C + "yellow", side=C + "yellow_d", front=C + "yellow")
        p.extrude([(x + 1.75, z + 1.04), (x + 2.52, z + 1.04), (x + 2.34, z + 1.76), (x + 1.75, z + 1.76)], "xz", y0 + .14, y1 - .14, C + "jet_glass", side=C + "steel_c")
        p.box(x + .3, x + 1.6, y0 + .3, y1 - .3, z + .92, z + 1.06, C + "steel_c")
        for a in (x + .22, x + 1.60):
            for b in (y0 + .14, y1 - .22):
                p.box(a, a + .08, b, b + .08, z + .92, z + 1.77, C + "steel_c", skip="tb")
        for a in (x + .75, x + 2.35):
            p.cyl((a, y0 + .02, z + .34), (a, y0 + .35, z + .34), .34, C + "jet_dark", 20); p.cyl((a, y0 - .01, z + .34), (a, y0 + .03, z + .34), .15, C + "steel_p", 14)
    with S.part("tug, its stripe", sun=0, cast=0, line=0) as p:
        p.mark(rect_(x + .2, x + 2.9, z + .60, z + .68), y0 + .1, C + "brass", .006)
    with S.part("shadow of the tug", floor=1, sun=0, cast=0, line=0) as p:
        flat(p, [(x + .1, y0 - .2, z + .004), (x + 3.3, y0 - .2, z + .004), (x + 3.6, y1 + .1, z + .004), (x + .3, y1 + .1, z + .004)], C + "deck_b")


# ================================================================== the next white tower: in its glass the globe once more
def next_tower():
    z0, z1, Y0, Y1 = -2.0, 54.0, 30.0, 42.0
    E0, E1 = (lambda z: 88 + 11 * (z - z0) / (z1 - z0)), (lambda z: 116 - 7 * (z - z0) / (z1 - z0))
    P = lambda s, z, k=0.0: (E0(z) - 7 * s - .86 * k, Y0 + 12 * s - .5 * k, z)                                 # on the dark glass of its left side: s from the front edge to the back one
    eye = (62, -16, 20)
    with S.part("next tower", sun=0, cast=0, line=.8) as p:
        k = Skin(p, eye); k.face([(E0(z0), Y0, z0), (E1(z0), Y0, z0), (E1(z1), Y0, z1), (E0(z1), Y0, z1)], C + "far_face"); k.face([P(0, z0), P(1, z0), P(1, z1), P(0, z1)], C + "mir")
    with S.part("next tower, edge", sun=0, cast=0, line=.5) as p:
        w = .55; Skin(p, eye).face([(E0(z0), Y0 - .03, z0), (E0(z0) + w, Y0 - .03, z0), (E0(z1) + w, Y0 - .03, z1), (E0(z1), Y0 - .03, z1)], C + "far_white")
        a, b = (lambda z: 107.2 - 3.2 * (z - z0) / 56), (lambda z: 110.6 - 4.2 * (z - z0) / 56)
        Skin(p, eye).face([(a(z0), Y0 - .03, z0), (b(z0), Y0 - .03, z0), (b(z1), Y0 - .03, z1), (a(z1), Y0 - .03, z1)], C + "far_glass")
    with S.part("next tower, lights", sun=0, cast=0, line=0) as p:
        for i, (h, t0, t1) in enumerate(((1.2, .1, .9), (3.4, .05, .95), (5.1, .3, .9), (6.9, .15, .95), (11.6, .1, .6), (17.8, .4, .7), (19.8, .3, .95), (21.4, .05, .7), (23.2, .1, .9), (28, .2, .9), (31, .1, .6), (36, .1, .9))):
            f = lambda t, z: (a(z) + (b(z) - a(z)) * t, Y0 - .05, z); p.poly([f(t0, h), f(t1, h), f(t1, h + .5), f(t0, h + .5)], C + "cyan")
        for i in range(8):                                                   # rings that spread, cut off on the right
            r = 2.6 + .82 * i; q = [(104.6 + r * .62 * math.cos(math.radians(t)), 14.2 + r * 1.15 * math.sin(math.radians(t))) for t in range(104, 257, 9)]
            for u, v in zip(q, q[1:]):
                du, dv = v[0] - u[0], v[1] - u[1]; l = math.hypot(du, dv) / .05; nx, nz = -dv / l, du / l
                p.poly([(u[0] + nx, Y0 - .04, u[1] + nz), (u[0] - nx, Y0 - .04, u[1] - nz), (v[0] - nx, Y0 - .04, v[1] - nz), (v[0] + nx, Y0 - .04, v[1] + nz)][::1], C + "cyan")
    with S.part("next tower, sky in the glass", sun=0, cast=0, line=0) as p:
        k = Skin(p, eye)
        for i, (a0, a1, b0, b1) in enumerate(((21.0, 25.0, 25.6, 29.6), (27.2, 38.0, 33.0, 43.8), (45.0, 50.0, 49.0, 54.0), (-2.0, 1.2, 5.5, 9.4))):
            k.face([P(0, a0, .02), P(0, a1, .02), P(1, b1, .02), P(1, b0, .02)], C + "mir_l")
    lines("next tower, panes", C + "mir", [([P(0, h, .05), P(1, h, .05)], .4) for h in range(2, 52, 5)] + [([P(s, z0, .05), P(s, z1, .05)], .4) for s in (.33, .67)] + [([(E0(h), Y0 - .06, h), (a(h), Y0 - .06, h)], .4) for h in (7.4, 21.0, 34.0)])
    # towers mirrored in it, broken at every row of panes, and the low city between them
    with S.part("next tower, towers in the glass", sun=0, cast=0, line=0) as p:
        k = Skin(p, eye); g = lambda q, m, l: k.face([P(max(.012, min(.988, s_)), z_, l) for s_, z_ in q], C + m)
        rows_ = [-2.0] + [float(h) for h in range(2, 52, 5)] + [54.0]
        for i, (a, b) in enumerate(zip(rows_, rows_[1:])):
            j = .022 * (1 if i % 2 else -1); b -= .10
            for foot, head, w0, w1, top_, m, strip in ((.80, .62, .17, .13, 41.5, "mir_t", 1), (.30, .20, .10, .07, 34.2, "mir_u", 0)):
                if a > top_ or a < 2 and strip == 0: continue
                c = min(b, top_); x = lambda z: foot + (head - foot) * (z - z0) / 44 + j; w = lambda z: (w0 + (w1 - w0) * (z - z0) / 44) / 2
                cut_ = 1.6 if c < b else 0
                g([(x(a) - w(a), a), (x(a) + w(a), a), (x(c) + w(c), c), (x(c) - w(c), c - cut_)], m, .025)
                if strip: g([(x(a) - w(a) * .25, a), (x(a) + w(a) * .3, a), (x(c) + w(c) * .3, c - cut_ * .4), (x(c) - w(c) * .25, c - cut_ * .6)], "mir_d", .03)
            if a < 17:
                for u, w, h in ((.02, .11, 15.2), (.13, .08, 17.0), (.40, .12, 16.0), (.53, .09, 18.2), (.90, .09, 16.4)):
                    if h > a: g([(u + j, a), (u + w + j, a), (u + w + j, min(b, h)), (u + j, min(b, h))], "mir_u", .022)
    with S.part("next tower, rooms with light", sun=0, cast=0, line=.5) as p:           # high up somebody has not gone home
        k = Skin(p, eye); rooms = ((.05, .31, 19.4), (.69, .96, 27.4), (.35, .65, 34.6), (.05, .20, 42.4))
        for a, b, h in rooms:
            k.face([P(a, h, .12), P(b, h, .12), P(b, h + 2.5, .12), P(a, h + 2.5, .12)], C + "room_f")
    with S.part("next tower, people in the rooms", sun=0, cast=0, line=0) as p:
        k = Skin(p, eye)
        for a, b, h in rooms:
            k.face([P(a, h + 2.14, .13), P(b, h + 2.14, .13), P(b, h + 2.5, .13), P(a, h + 2.5, .13)], C + "flame")
        for c, h, n, way in ((.12, 19.4, 1.8, 1), (.235, 19.4, 1.7, -1), (.78, 27.4, 1.78, 1), (.44, 34.6, 1.8, 1), (.50, 34.6, 1.65, -1), (.58, 34.6, 1.75, 1), (.125, 42.4, 1.8, 1)):
            q = [(-.10, 0), (-.10, .45), (-.135, .60), (-.13, .77), (-.035, .825), (-.035, .86), (-.06, .90), (-.06, .95), (-.03, .99), (.03, .99), (.06, .95), (.06, .90), (.035, .86), (.035, .825), (.13, .77), (.135, .60), (.10, .45), (.10, 0)]
            v = [P(c + way * n * u * 1.25 / 13.9, h + n * w, .14) for u, w in q]
            k.face([v[i] for i in (0, 1, 16, 17)], C + "people"); k.face([v[i] for i in (1, 2, 15, 16)], C + "people"); k.face([v[i] for i in (2, 3, 14, 15)], C + "people"); k.face([v[i] for i in (3, 4, 5, 12, 13, 14)], C + "people"); k.face(v[5:13], C + "people")
        for a, b, h in rooms:                                                  # and what stands with them: a desk, a plant
            u = b - .075; k.face([P(u, h, .14), P(u + .06, h, .14), P(u + .06, h + .72, .14), P(u, h + .72, .14)], C + "people")
    # its foot: a hall of glass under a white roof, with light and people. Out there stands the number of the gate
    with S.part("next tower, foot", sun=0, cast=0, line=.55) as p:
        p.box(89.6, 108.5, 27.2, 30, 2.05, 2.40, C + "white_b", bottom=C + "shade_w", left=C + "shade_w"); p.mark(rect_(90.2, 107.6, z0, 2.05), Y0 - .06, C + "glass_n")
        for x in (90.2, 95.4, 100.6, 105.8):
            p.box(x, x + .28, 27.5, 27.78, z0, 2.05, C + "white", skip="tb", left=C + "shade_w")
        p.box(92.6, 93.0, 26.6, 26.72, z0, 1.0, C + "rib", skip="tb"); p.box(91.7, 93.9, 26.5, 26.6, 1.0, 2.6 + .3, C + "sign_d", left=C + "steel_c")
    with S.part("next tower, foot, light", sun=0, cast=0, line=0) as p:
        for a, b in ((90.7, 94.0), (96.2, 98.4), (99.0, 102.6), (104.0, 107.2)):
            p.mark(rect_(a, b, z0 + .1, 1.55), Y0 - .08, C + "room_l"); p.mark(rect_(a, b, 1.25, 1.55), Y0 - .10, C + "flame_c")
        p.box(89.6, 108.5, 27.18, 27.2, 2.10, 2.18, C + "cyan", skip="k")
        for x, k_, way in ((91.4, 1.75, 1), (93.2, 1.7, -1), (97.1, 1.8, 1), (100.0, 1.72, 1), (101.4, 1.8, -1), (105.6, 1.76, 1)):
            person(p, x, Y0 - .12, z0 + .1, k_, C + "people_n", way)
    with S.part("next tower, foot, number", reads=1, sun=0, cast=0, line=0) as p:
        letters(p, "1", [92.8], 1.28, 1.35, 26.48, C + "cyan", .19)
    lines("next tower, foot, posts", C + "glass_n", [([(x, Y0 - .14, z0), (x, Y0 - .14, 2.05)], .5) for x in (91.8, 93.4, 95.0, 97.3, 99.8, 101.4, 103.2, 105.0, 106.4)], sun=0)
    a_ = lambda z: 107.2 - 3.2 * (z - z0) / 56
    lines("next tower, more joints of its front", C + "far_face", [([(x + 11 * (h0 - z0) / 56 * m, Y0 - .06, h0), (x + 11 * (h1 - z0) / 56 * m, Y0 - .06, h1)], .4) for x, h0, h1, m in ((93.6, 7.4, 21.0, .8), (97.0, 21.0, 34.0, .6), (92.0, 34.0, 47.0, .9), (99.5, -2.0, 7.4, .4))] + [([(E0(h), Y0 - .06, h), (a_(h), Y0 - .06, h)], .4) for h in (14.2, 27.6, 40.5)])
    with S.part("next tower, notches of its front", sun=0, cast=0, line=.4) as p:
        for x, h, w, q in ((94.1, 23.4, 2.0, .42), (94.1, 22.6, 1.2, .30), (91.4, 9.6, 1.4, .36), (91.4, 8.9, .8, .26)):
            p.mark(rect_(x, x + w, h, h + q), Y0, C + "far_deep", .05)
    # the globe in it: turned round, paler, cut by the panes into nine strips that do not quite meet
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source", "holo", "globe.json"))); pts = d["points"]
    R_, ZM, SM = 3.7, 10.3, .5
    def strips(q):                                                           # q: an outline in shares of the radius, right and up as the real one has it
        for n in range(9):
            lo, hi = -1.12 + n * .249 + .012, -1.12 + (n + 1) * .249 - .012; o = q
            for sign, at in ((1, lo), (-1, hi)):
                e, o = o, []
                for (xa, ya), (xb, yb) in zip(e, e[1:] + e[:1]):
                    da, db = sign * (ya - at), sign * (yb - at)
                    if da >= 0: o.append((xa, ya))
                    if (da >= 0) != (db >= 0): t = da / (da - db); o.append((xa + (xb - xa) * t, at))
                if len(o) < 3: break
            else:
                yield [(u + .045 * (1 if n % 2 else -1), v) for u, v in o]
    place = lambda q, k: [P(SM + .29 * u, ZM + R_ * v, k) for u, v in q]
    with S.part("next tower, globe in the glass", sun=0, cast=0, line=0) as p:
        rows = dict(deep="refl_d", mid="refl_m", light="refl", line="refl_l")
        for f in d["faces"]:
            v = [Vector(pts[i]) for i in f["at"]]; n = Vector()
            for i in range(len(v)):
                n += v[i].cross(v[(i + 1) % len(v)])
            if n.y >= -1e-7: continue
            for q in strips([(2 * w.x, 2 * (w.z - .5)) for w in v]):
                Skin(p, eye).face(place(q, .08), C + rows[f["tone"]])
    ring = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source", "holo", "globe_ring.json")))["points"]
    m = [tuple(sum(q[i] for q in ring[j:j + 6]) / 6 for i in range(3)) for j in range(0, len(ring), 12)]; m = [(2 * x, y, 2 * (z - .5)) for x, y, z in m]
    with S.part("next tower, ring in the glass", sun=0, cast=0, line=0) as p:
        n = []
        for i in range(len(m)):
            u, v = m[i - 1], m[(i + 1) % len(m)]; l = math.dist((u[0], u[2]), (v[0], v[2])) / .036; n.append((-(v[2] - u[2]) / l, (v[0] - u[0]) / l))
        for i in range(len(m)):
            (xa, ya, za), (xb, yb, zb), (na, ma), (nb, mb) = m[i], m[(i + 1) % len(m)], n[i], n[(i + 1) % len(m)]
            if ya > 0 and xa * xa + za * za < 1.0 and xb * xb + zb * zb < 1.0: continue
            Skin(p, eye).face(place([(xa + na, za + ma), (xa - na, za - ma), (xb - nb, zb - mb), (xb + nb, zb + mb)], .10), C + "refl_w")


def aside(L, d):
    """A curve (x, y) moved to its left by d."""
    o = []
    for i, (x, y) in enumerate(L):
        a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]
        l = math.dist(a, b) or 1
        o.append((x - (b[1] - a[1]) / l * d, y + (b[0] - a[0]) / l * d))
    return o


def nearest(L, q):
    return min(range(len(L)), key=lambda i: math.dist(L[i], q))


def ribbon(p, L, w, z, mat, tip=0, up=False):
    """A flat band along a curve. tip: over so many of its last points it runs out to nothing."""
    f = [w / 2 * min(1, (len(L) - 1 - i) / tip) if tip else w / 2 for i in range(len(L))]
    A = [aside(L, h)[i] for i, h in enumerate(f)]; B = [aside(L, -h)[i] for i, h in enumerate(f)]
    for i in range(len(L) - 1):
        q = [(*A[i], z), (*A[i + 1], z), (*B[i + 1], z), (*B[i], z)]
        (flat if up else roof)(p, q if f[i + 1] > 1e-6 else q[:2] + q[3:], mat)


def finer(L, n=4):
    return smooth(L, n)


def hit(plan, x):
    """Where the ray through the column x of the picture, 1920 wide, first meets an upright wall along a plan."""
    s = (x - 960) / 83 / 16; best = None
    for (ax, ay), (bx, by) in zip(plan, plan[1:]):
        f = lambda px, py: px - 11.55 - s * (py + 16)
        u, v = f(ax, ay), f(bx, by)
        if u * v <= 0 and u != v:
            t = u / (u - v); q = (ax + (bx - ax) * t, ay + (by - ay) * t)
            if best is None or q[1] < best[1]:
                best = q
    return best


def post(p, plan, x0, x1, z0, z1, mat, out=0.06):
    """An upright post on a glass wall that covers the columns x0 to x1 of the picture."""
    a, b = hit(plan, x0), hit(plan, x1); l = math.dist(a, b) or 1
    n = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
    if n[0] * (11.55 - a[0]) + n[1] * (-16 - a[1]) < 0:
        n = (-n[0], -n[1])
    A, B = (a[0] + n[0] * out, a[1] + n[1] * out), (b[0] + n[0] * out, b[1] + n[1] * out)
    k = Skin(p)
    for u, v in ((A, B), (a, A), (B, b)):
        k.face([(*u, z0), (*v, z0), (*v, z1), (*u, z1)], mat, eye=(11.55, -16, 5))


def sheet(p, plan, x0, x1, z0, z1, mat):
    """Glass between two columns of the picture."""
    a, b = hit(plan, x0), hit(plan, x1); k = Skin(p)
    i = [q for q in plan if min(a[1], b[1]) < q[1] < max(a[1], b[1]) and min(a[0], b[0]) - 0.5 < q[0] < max(a[0], b[0]) + 0.5]
    i = [a] + sorted(i, key=lambda q: abs(q[1] - a[1])) + [b]
    for u, v in zip(i, i[1:]):
        k.face([(*u, z0), (*v, z0), (*v, z1), (*u, z1)], mat, eye=(11.55, -16, 5))


decks(); works(); depths(); pool(); canopy(); lobby()
left_tower(); near_leg(); right_tower(); tube(); people(); terraces()
tower_sides(); globe(); sky(); high_clouds(); gallery(); joint(); hull(); lamp_house(); lamp_sign(); father_and_child(); hall(); lift_one(); tower(); flight_hall(); side_pad(); ramp(); mast(); workshop(); airfield(); tug(); next_tower(); signs()

if __name__ == "__main__":
    S.save()
