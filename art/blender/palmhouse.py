"""The palm house: a giant old house of iron and glass in a park pond, leaning against a hill, with one fig tree grown through the middle of it.
REBUILD=1 art/place.sh palmhouse

Its grid is game/rooms/palmhouse_01.json. x and height are the cells of the room, height 0 is the park path on the left.
The way: over the path into the jungle, over a root and down to the pond, up the rocks beside the waterfall, back over the canopy walk to the deck
round the trunk, up the great bough to its fork, up to the gallery and back under the dome, out through a broken pane onto the street on the hill.
Four tones make every picture: near-black iron and rock, one pale warm wall, big calm green, and the misty city behind the glass.
"""
import math
import os
import random
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parts import KANA, bench, crowns, letters, poster, runner, sag, smooth, stroke, window, windows
from place_kit import RIM, Place, bend, circle, rect, rounded

S = Place("palmhouse", seed=7, palette="station")
S.wide(72)
S.mirror(-4, 76, -1, 22, deep=6.0)
S.doors(0, 72, 14)
F, LANE, GLASS = -1.5, 2.4, 12.0                                           # the front of all floors, the end of the lane, the glass wall
WEST, EAST, HILL = 11.5, 58.5, 63.0                                        # the two ends of the house, and the hill it leans against
WATER = -0.8
HERON = (41.55, 3.1)                                                         # where the grey heron stands in the pond (nothing here is white but the bird that knows the secret)
S.pool(-9, 49, WATER, 40)
for a_, b_ in ((WEST, 46), (51, EAST)):                                    # between them the dome is open. Twice, for the floors far below it
    S.dry(a_, b_, 27, -8, 12); S.dry(a_, b_, 13, -8, 12)
S.dry(EAST - .4, HILL + .6, 13.0, -8, 12)                                # they lie over each other a little: between two edges a strip of floor would be wet
S.dry(HILL, 80, 13.6, -8, 12)                                              # the hill under its street, and the room in it: no rain falls before a wall that is cut open
S.says["still"] = [[HILL, 70.4, 12.5, 14.2]]                                # nor do drops from the edge of the street, or they would fall through the picture of that room
GROUND = S.floor(-9, 63, top=19)
WALK, DECK = S.floor(46, 54, top=12), S.floor(31, 41, top=12)
BOUGH = S.floor(19, 31, top=12)
LEFT, RIGHT = S.floor(22, 46, top=1), S.floor(51, 80, top=7)               # the two pieces of the gallery
SPRING, NEAR = 17.0, 3.4                                                   # where the ribs begin to bend, and how far to the front they come
BAY = (EAST - WEST) / 10
RIBS = [WEST + BAY * i for i in range(11)]
SLANT = 0.55                                                               # how far to the right the light in the hole comes from, for every cell of height
LEAF, DEEP, LIGHT, BARK, ROCK = "palmhouse_leaf", "palmhouse_leaf_deep", "palmhouse_leaf_light", "palmhouse_bark", "palmhouse_rock"
IRON, IRON_LIT, RED = "navy", "navy_edge", "palmhouse_red"
R = random.Random(5)


def finish(p, keep=S._finish):
    """The backs of round things are never seen: leave them out."""
    q = [i for i, f in enumerate(p.f) if not p.smooth[i] or facing(p, f) < 0.64]
    p.f, p.mat, p.smooth = [p.f[i] for i in q], [p.mat[i] for i in q], [p.smooth[i] for i in q]
    keep(p)


def facing(p, f):
    a, b, c, d = Vector(p.v[f[0]]), Vector(p.v[f[1]]), Vector(p.v[f[2]]), Vector(p.v[f[-1]])
    n = (c - a).cross(d - b)
    return n.y / max(n.length, 1e-9)


S._finish = finish
STILL = dict(turn=(0, 0, 0, 0))                                             # a wheel that never turns: the water leaves it out of its mirror. For what hangs high up


def at(line, x):
    return S_height(line, x)


def S_height(line, x):
    for (a, b), (c, d) in zip(line, line[1:]):
        if a <= x <= c and c > a:
            return b + (d - b) * (x - a) / (c - a)
    return line[-1][1] if x > line[-1][0] else line[0][1]


def piece(line, x0, x1):
    return [(x0, at(line, x0 + 1e-6))] + [q for q in line if x0 < q[0] < x1] + [(x1, at(line, x1 - 1e-6))]


# ================================================================== round things that grow
def loft(p, rings, mat, caps=True, soft=True):
    """A skin over rings of points. mat: a colour, or a function of ring and point."""
    idx = [p.pts(r) for r in rings]
    n = len(rings[0])
    for i, (A, B) in enumerate(zip(idx, idx[1:])):
        for j in range(n):
            p.face((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]), mat(i, j) if callable(mat) else mat, soft)
    if caps:
        p.face(idx[0][::-1], mat(0, 0) if callable(mat) else mat); p.face(idx[-1], mat(len(idx) - 2, 0) if callable(mat) else mat)


def limb(p, way, mat=BARK, n=12, lobes=0, deep=0.16, phase=0.0, twist=0.0, steps=4, caps=True):
    """A trunk, a branch or a root through the points (x, y, z, radius). lobes: so many stems have grown together in it; the ink runs down between them."""
    q = smooth(way, steps)
    path, rad = [Vector(v[:3]) for v in q], [v[3] for v in q]
    t = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
    u = t[0].orthogonal().normalized()
    if abs(t[0].y) < 0.9:
        u = (Vector((0, -1, 0)) - t[0] * t[0].dot(Vector((0, -1, 0)))).normalized()
    rings = []
    for i, c in enumerate(path):
        u = (u - t[i] * u.dot(t[i])).normalized()
        w = t[i].cross(u)
        turn, ring = phase + twist * i / len(path), []
        for j in range(n):
            a = math.tau * j / n
            k = 1 - deep + deep * min(1.0, 1.3 * abs(math.sin(lobes / 2 * a))) if lobes else 1.0
            ring.append(c + (u * math.cos(a + turn) + w * math.sin(a + turn)) * rad[i] * k)
        rings.append(ring)
    loft(p, rings, mat, caps)


def strand(p, way, a0, a1, r, t0=0.0, t1=1.0, mat=BARK, n=6, steps=3, out=0.75):
    """A thin root that has grown round a thick one. way: that of the thick one. a0, a1: where it is on it, in degrees (0 the front, 90 the top of one that lies)."""
    q = smooth(way, steps)
    path, rad = [Vector(v[:3]) for v in q], [v[3] for v in q]
    line = []
    for i in range(len(q)):
        k = i / (len(q) - 1)
        if not t0 - 1e-6 <= k <= t1 + 1e-6:
            continue
        t = (path[min(i + 1, len(q) - 1)] - path[max(i - 1, 0)]).normalized()
        u = (Vector((0, -1, 0)) - t * t.dot(Vector((0, -1, 0)))).normalized()
        w = t.cross(u) if t.x < 0 else u.cross(t)
        if abs(t.z) > abs(t.x):
            w = Vector((1, 0, 0)) - t * t.x; w.normalize()
        a = math.radians(a0 + (a1 - a0) * (k - t0) / max(t1 - t0, 1e-6) + 9 * math.sin(7 * k + a0))
        e = min(1.0, 3.2 * min(k - t0, t1 - k) / max(t1 - t0, 1e-6) + .02)  # both ends go back into it
        line.append((*(path[i] + (u * math.cos(a) + w * math.sin(a)) * (rad[i] * (.78 + .18 * e) + r * (out - .5) * e)), r * (.25 + .75 * e ** .6)))
    limb(p, line, mat, n=n, steps=1)


def hump(p, top, y0, y1, low, mat, lip, steep=0.45):
    """Something thick with a rounded back that lies across the lane. top: its outline from left to right. Where it is level enough to stand on it has a pale rim."""
    n, inner = len(top), []
    for i in range(n):
        a, b = Vector(top[max(i - 1, 0)]), Vector(top[min(i + 1, n - 1)])
        d = (b - a).normalized()
        inner.append((top[i][0] + d.y * RIM, top[i][1] - d.x * RIM))
    A = p.pts([(x, y0, z) for x, z in inner]); B = p.pts([(x, y0 + RIM, z) for x, z in top]); C = p.pts([(x, y1, z) for x, z in top])
    for i in range(n - 1):
        level = abs(top[i + 1][1] - top[i][1]) < steep * abs(top[i + 1][0] - top[i][0])
        p.face((A[i], A[i + 1], B[i + 1], B[i]), lip if level else mat, not level)
        p.face((B[i], B[i + 1], C[i + 1], C[i]), mat, True)
    p.mark([(inner[0][0], low)] + inner + [(inner[-1][0], low)], y0, mat, 0)


# ================================================================== leaves, every one a flat shape
def turned(pts, x, z, a, k=1.0):
    c, s = math.cos(math.radians(a)) * k, math.sin(math.radians(a)) * k
    return [(x + u * c - v * s, z + u * s + v * c) for u, v in pts]


def frond(p, x, z, y, a, L, w, droop, mats=(LEAF, DEEP), teeth=7, ragged=0.42):
    """A palm leaf: a bent rib with leaflets on both sides. a: where it sets out, droop: how much it hangs."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rib = lambda t: (x + L * t * c, z + L * t * s - droop * L * t * t)

    def nrm(t):
        d = Vector((c, s - 2 * droop * t)).normalized()
        return d, Vector((-d.y, d.x))
    wide = lambda t: w * max(0.0, math.sin(math.pi * min(1.0, 0.10 + 0.90 * t))) ** 0.6
    flip = 1 if c >= 0 else -1
    for side, mat in ((1, mats[0]), (-1, mats[1])):
        out = []
        for i in range(teeth):
            t0, t1 = (i + 0.35) / teeth, (i + 1.0) / teeth
            d, m = nrm(t1)
            k = wide((i + 0.6) / teeth) * R.uniform(0.88, 1.06)
            e = rib(t1)
            tip = (e[0] + m.x * side * flip * k + d.x * 0.35 * w, e[1] + m.y * side * flip * k + d.y * 0.35 * w - 0.10 * w)
            d0, m0 = nrm(t1); k0 = wide(t1) * ragged
            out.append(tip)
            if i < teeth - 1:
                out.append((e[0] + m0.x * side * flip * k0, e[1] + m0.y * side * flip * k0))
        back = [rib(1 - i / 4) for i in range(5)]
        p.mark([rib(0)] + out + back[:-1], y, mat, 0.0)
    p.wire([(*rib(i / 6), 0)[0:1] + (y - 0.012,) + (rib(i / 6)[1],) for i in range(7)], 0.6)


def paddle(p, x, z, y, a, L, w, droop, mats=(LEAF, DEEP), cuts=2, n=9):
    """A big calm leaf like that of a banana: smooth, with a few tears from the wind."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rib = lambda t: (x + L * t * c, z + L * t * s - droop * L * t * t)
    flip = 1 if c >= 0 else -1
    for side, mat in ((1, mats[0]), (-1, mats[1])):
        torn = {R.randint(2, n - 2) for _ in range(cuts)}
        out = []
        for i in range(1, n + 1):
            t = i / n
            d = Vector((c, s - 2 * droop * t)).normalized()
            k = w * (math.sin(math.pi * min(1.0, 0.04 + 0.96 * t)) ** 0.55 if t < 1 else 0)
            e = rib(t)
            q = lambda f, g=0.0: (e[0] - d.y * side * flip * k * f + d.x * g, e[1] + d.x * side * flip * k * f + d.y * g)
            if i in torn:
                out += [q(1.0, -0.05 * L), q(0.45), q(0.98, 0.03 * L)]
            elif i < n:
                out.append(q(1.0))
        back = [rib(1 - i / n) for i in range(n + 1)]
        p.mark([rib(0)] + out + back[:-1], y, mat, 0.0)
    p.wire([(rib(i / n)[0], y - 0.012, rib(i / n)[1]) for i in range(n + 1)], 0.7)


HEART = [(0, 0), (-.16, .16), (-.34, .34), (-.30, .52), (-.10, .56), (.18, .52), (.48, .38), (.76, .20), (1.0, 0)]


def heart(p, x, z, y, a, k, mats=(LEAF, DEEP), stem=None):
    """An elephant's ear on its stalk."""
    if stem:
        p.tube(bend([(stem[0], y + 0.03, stem[1]), ((stem[0] * 0.8 + x * 0.2), y + 0.03, stem[1] * 0.35 + z * 0.65), (x, y + 0.03, z)], 0.8, 3), 0.045, DEEP, 5)
    flip = 1 if math.cos(math.radians(a)) >= 0 else -1
    for side, mat in ((1, mats[0]), (-1, mats[1])):
        p.mark(turned([(u, v * side * flip) for u, v in HEART], x, z, a, k), y, mat, 0.0)
    q = turned([(0, 0), (1.0, 0)], x, z, a, k)
    p.wire([(q[0][0], y - 0.01, q[0][1]), (q[1][0], y - 0.01, q[1][1])], 0.7)
    for u, v in ((.12, .40), (.40, .32)):
        for s in (1, -1):
            q = turned([(u, 0), (u + .12, v * s)], x, z, a, k)
            p.wire([(q[0][0], y - 0.01, q[0][1]), (q[1][0], y - 0.01, q[1][1])], 0.35)


def fan(p, x, z, y, r, a, mat=LEAF, n=11, open_=230, stem=None):
    """The leaf of a fan palm."""
    if stem:
        p.tube([(stem[0], y + 0.03, stem[1]), ((stem[0] + x) / 2 + (x - stem[0]) * 0.12, y + 0.03, (stem[1] + z) / 2 + 0.1), (x, y + 0.03, z)], 0.045, DEEP, 5)
    out = [(x, z)]
    for i in range(n):
        g = a - open_ / 2 + open_ * i / (n - 1)
        k = r * (1 - 0.22 * abs(2 * i / (n - 1) - 1) ** 2) * R.uniform(0.95, 1.05)
        h = open_ / (n - 1)
        out.append((x + 0.62 * k * math.cos(math.radians(g - h / 2)), z + 0.62 * k * math.sin(math.radians(g - h / 2))))
        out.append((x + k * math.cos(math.radians(g)), z + k * math.sin(math.radians(g)) - 0.05 * r))
    g = a + open_ / 2 + open_ / (n - 1) / 2
    out.append((x + 0.5 * r * math.cos(math.radians(g)), z + 0.5 * r * math.sin(math.radians(g))))
    p.mark(out, y, mat, 0.0)
    for i in range(1, n, 2):
        q = out[2 + 2 * i]
        p.wire([(x + (q[0] - x) * 0.12, y - 0.01, z + (q[1] - z) * 0.12), (x + (q[0] - x) * 0.85, y - 0.01, z + (q[1] - z) * 0.85)], 0.35)


def clump(p, x, y, z, w, h, mat, ticks=1.0, flat=0.62):
    """One flat cloud of leaves: jagged all round, flatter below."""
    n = 2 * round(8 + 2.7 * w)
    a0, pts = R.uniform(0, 1), []
    for i in range(n):
        a = math.tau * (i + a0) / n
        lump = 1 + 0.10 * math.sin(3 * a + 7 * a0) + 0.06 * math.sin(5 * a + 3 * x)
        k = lump * (1.0 if i % 2 else 0.87 - 0.10 / w) * R.uniform(0.95, 1.05) * (flat if math.sin(a) < -0.2 else 1.0)
        pts.append((x + w / 2 * k * math.cos(a), z + h / 2 * k * math.sin(a)))
    p.mark(pts, y, mat, 0.0)
    for _ in range(round(1.0 * w * ticks)):
        u, v = x + R.uniform(-0.34, 0.34) * w, z + R.uniform(-0.18, 0.28) * h
        p.wire([(u, y - 0.01, v), (u + 0.13, y - 0.01, v + 0.11), (u + 0.26, y - 0.01, v + 0.02)], 0.45)


def palm(p, x, y, foot, top, size, lean=0.4, n=9, mats=(LEAF, DEEP), r=0.22):
    """A palm: a slender ringed stem and a crown of hanging leaves."""
    way = smooth([(x, y, foot), (x + lean * 0.15, y, foot + (top - foot) * 0.4), (x + lean, y, top)], 6)
    p.tube(way, r, "trunk", 9, r2=r * 0.72)
    k = foot + 0.5
    while k < top - 0.3:
        t = (k - foot) / (top - foot)
        c = x + lean * t ** 1.8; q = r * (1 - 0.28 * t) * 1.01
        p.wire([(c + q * math.cos(g), y + q * math.sin(g), k + 0.03 * math.sin(g)) for g in (math.pi * (1.05 + 0.9 * i / 5) for i in range(6))], 0.45)
        k += 0.62
    c = x + lean
    for i in range(n):
        a = -12 + 204 * (i + 0.5 * R.random()) / n
        back = i % 2
        frond(p, c, top, y - 0.3 + 0.45 * back, a, size * R.uniform(0.9, 1.08), size * 0.17, 0.42 + 0.16 * abs(math.cos(math.radians(a))), (mats[1], mats[1]) if back else mats)


def fern(p, x, y, z, k, n=6, mats=(LEAF, DEEP)):
    for i in range(n):
        frond(p, x, z, y - 0.02 * i, 12 + 156 * (i + 0.5) / n, k * R.uniform(0.85, 1.1), k * 0.15, 0.55, mats if i % 2 else (mats[1], mats[1]), teeth=5)


def taro(p, x, y, z, k, n=5, mats=(LEAF, DEEP)):
    for i in range(n):
        u = (i - (n - 1) / 2) / max(1, n - 1)
        a = -28 if u >= 0 else 208
        heart(p, x + u * 2.3 * k, z + k * R.uniform(0.95, 1.6) * (1 - 0.5 * abs(u)), y - 0.05 * (i % 3), a + R.uniform(-14, 14), k * R.uniform(0.75, 1.0), mats if i % 2 else (mats[1], mats[1]), (x + 0.2 * u, z))


def banana(p, x, y, z, k, n=6, mats=(LEAF, DEEP)):
    p.tube([(x, y + 0.05, z), (x + 0.1, y + 0.05, z + 1.0 * k)], 0.17 * k ** 0.5, DEEP, 7, r2=0.10)
    for i in range(n):
        a = 26 + 128 * i / (n - 1)
        paddle(p, x + 0.1, z + 0.9 * k, y - 0.04 * i, a + R.uniform(-6, 6), 2.1 * k * R.uniform(0.85, 1.1), 0.36 * k, 0.40 if 60 < a < 120 else 0.62, mats if i % 2 else (LIGHT, LEAF) if i == 2 else (mats[1], mats[1]))


# ================================================================== light
def cut(q, x0, x1, z0, z1):
    for k, lim, s in ((0, x0, 1), (0, x1, -1), (1, z0, 1), (1, z1, -1)):
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = s * (a[k] - lim), s * (b[k] - lim)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v)
                out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def beam(p, x, w, y, z0, z1, mat="hall_ray", slant=SLANT, x0=-99, x1=99, lift=0.02):
    """A slanted band of light. x: its left end at the height z0."""
    q = cut([(x, z0), (x + w, z0), (x + w + slant * (z1 - z0), z1), (x + slant * (z1 - z0), z1)], x0, x1, z0, z1)
    if len(q) > 2:
        p.mark(q, y, mat, lift)


def lit_floor(p, x, y, z, a=2.6, b=1.9, line=None, lim=(-99, 99, F, 9)):
    """A pool of light on the floor. lim: where the floor ends."""
    h = (lambda u: at(line, u)) if line else (lambda u: z)
    lo, hi = max(x - a, lim[0]), min(x + a, lim[1])
    xs = sorted({x - a * math.cos(math.pi * i / 14) for i in range(15) if lo < x - a * math.cos(math.pi * i / 14) < hi} | {lo, hi} | {q for q, _ in (line or ()) if lo < q < hi})
    e = lambda u: b * math.sqrt(max(0, 1 - ((u - x) / a) ** 2))
    for u, v in zip(xs, xs[1:]):
        q = [(k, min(max(y + s * e(k), lim[2]), lim[3]), h(k) + 0.012) for k, s in ((u, -1), (v, -1), (v, 1), (u, 1))]
        q = [c for i, c in enumerate(q) if (Vector(c) - Vector(q[i - 1])).length > 1e-4]
        if v - u > 1e-3 and len(q) > 2:
            p.poly(q, "hall_pool")


def globe(name, x, y, z, h=3.2, line=None, pool=(2.7, 1.7), arm=0, halo=True, lim=(-99, 99, F, 9), lit=0, there=0):
    """A round glass lamp on an iron post, as old parks have them. lit=1: it shines only in the normal room, in the turned one its glass is dark:
    there the way does not lead past it. there: the only room it stands in."""
    c = x + arm
    with S.part(name, when=there) as p:
        p.lathe(x, y, [(0.24, z), (0.22, z + 0.14), (0.08, z + 0.42), (0.06, z + h - 0.35)], IRON, 7)
        if arm:
            p.tube(bend([(x, y, z + h - 0.5), (x, y, z + h + 0.55), (c, y, z + h + 0.55), (c, y, z + h + 0.28)], 0.4, 4), 0.05, IRON, 7)
        else:
            p.lathe(x, y, [(0.07, z + h - 0.38), (0.19, z + h - 0.24)], IRON, 7)
        p.lathe(c, y, [(0.12, z + h + 0.25), (0.05, z + h + 0.38)], IRON, 6)
    for when, mat in ((lit or there, "lamp"),) + (((3 - lit, "pane"),) if lit else ()):
        with S.part(name + (", glass" if mat == "lamp" else ", dark glass"), sun=0, line=0.9, when=when) as p:
            p.mark(circle(c, z + h + .02, .31, 18), y - .02, mat); p.wire([(c + .31 * math.cos(math.tau * i / 12 * .5 + math.pi), y - .03, z + h + .02 + .10 * math.sin(math.tau * i / 12 * .5 + math.pi)) for i in range(13)], .5)
    with S.part(name + ", shine", sun=0, line=0, floor=1, when=lit or there) as p:
        if halo:
            for k in (.72, 1.25):
                p.mark(circle(c, z + h, k, 24), y + 0.32, "palmhouse_halo")
        lit_floor(p, c, y - 1.2, z, *pool, line=line, lim=lim)

# ================================================================== the ground, and what it stands on
def red_line(p, line, drop=0.36, thick=0.15, y=F):
    """The town's red stripe: only on the street outside."""
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], y, "stripe", 0.01)


MOSS = []                                                                  # what hangs from the edges of the floors: x, how wide, the height of the edge at x, how far down, y


def tuft(p, x, w, top, hang, y, r):
    """Moss that hangs from an edge: soft lobes, one beside the other, and a lighter patch on it."""
    for x, w, hang, mat, lift in ((x, w, hang, DEEP, 0.022),) + (((x + w * r.uniform(.12, .30), w * .5, hang * .5, LEAF, 0.030),) if w > 1.0 else ()):
        c, low = x, []
        while c < x + w - .03:
            d = r.uniform(.17, .31)
            d = x + w - c if x + w - c - d < .13 else d
            k = hang * (.34 + .66 * math.sin(math.pi * (c + d / 2 - x) / w) ** .8) * r.uniform(.62, 1.1)
            low += [(c + d * u, top(c + d * u) - k * v) for u, v in ((.03, .42), (.22, .88), (.52, 1.0), (.82, .80))]
            c += d
        p.mark([(x + w * i / 3, top(x + w * i / 3)) for i in range(4)] + [(x + w, top(x + w) - .04)] + low[::-1], y, mat, lift)


def edge(p, line, seed, drop=0.135, thick=0.19, y=F, hang=0.36, bare=(0, 0)):
    """The edge of a floor in this house: right under the pale rim a band of cast iron with rosettes. In places moss hangs over it, see moss().
    bare: from here to there nothing of that, it is the end of a floor at a gap, see bars()."""
    r = random.Random(seed)
    a, b = line[0][0], line[-1][0]
    p.mark([(x, z - drop) for x, z in line] + [(x, z - drop - thick) for x, z in line[::-1]], y, IRON, 0.01)
    x, own = a + r.uniform(.3, 1.8), []
    while x < b - .8:
        w = min(r.uniform(.6, 1.9), b - x - .1)
        own.append((x, w, lambda u: at(line, u) - RIM - .012, hang, y)); x += w + r.uniform(1.6, 4.2)
    own = [q for q in own if q[0] > bare[1] or q[0] + q[1] < bare[0]]
    MOSS.extend(own)
    x = a + .5
    while x < b - .3:
        if not (bare[0] < x < bare[1] or any(q[0] - .1 < x < q[0] + q[1] + .1 for q in own)):         # its ink would show through the moss
            p.mark(circle(x, at(line, x) - drop - thick / 2, .052, 7), y, IRON_LIT, 0.014)
        x += 1.0


def moss():
    """All of it is one part that is not stored a second time for the pond."""
    r = random.Random(9)
    with S.part("moss on the edges", line=.8, cast=0, **STILL) as p:
        for q in MOSS:
            tuft(p, *q, r)


def quay(name, line, x0, x1, low=WATER - 0.4, step=4.65, first=0.0):
    """The dark wall under the ground. It stands in the water."""
    with S.part(name) as p:
        L = piece(line, x0, x1)
        p.below(L, F + 0.22, LANE, low, "under")
        x = x0 + first
        while x + 0.9 < x1:
            if at(line, x + 0.4) - 0.8 > WATER + 0.3:
                p.extrude([(x, low), (x + 0.9, low), (x + 0.9, at(line, x + 0.9) - 0.80), (x, at(line, x) - 0.80)], "xz", F + 0.04, F + 0.22, "under", back=False)
            x += step
        for _ in range(round((x1 - x0) * 0.4)):
            u = R.uniform(x0 + 0.3, x1 - 0.3); h = at(line, u) - 0.84
            if h > WATER + 0.3:
                p.drip(u, h, F + 0.22, min(R.uniform(0.3, 1.2), h - WATER), "under_drip")


def ground():
    out, in_ = piece(GROUND, -9, 11), piece(GROUND, 11, 20)
    with S.part("park path", floor=1) as p:
        p.ground(out, F, LANE + 0.4, top="stone", ramp="stone", side="edge", smooth=True)
        p.chips(-8, 9.6, -RIM, F, "edge", 0.6)
        for x in (-7.0, -4.6, -2.2, 0.2, 2.6, 5.0):
            p.wire([(x, F + 0.12, 0.005), (x + 0.02, LANE + 0.4, 0.005)], 0.4)
        p.wire([(-9, 0.6, 0.005), (7, 0.6, 0.005)], 0.4)
        for x in (8.3, 9.6):
            p.wire([(x, F + 0.12, at(GROUND, x) + 0.005), (x, LANE + 0.4, at(GROUND, x) + 0.005)], 0.4)
    quay("under the park path", GROUND, -9, 11, first=1.2)
    for name, x0, x1 in (("path in the jungle", 11, 20), ("path among the roots", 24, 37)):
        L = piece(GROUND, x0, x1)
        with S.part(name, floor=1) as p:
            p.ground(L, F, LANE, top="hall_floor", ramp="hall_floor", side="edge", smooth=True)
            x = x0 + 1.4
            while x < x1 - 0.4:
                p.wire([(x, F + 0.12, at(L, x) + 0.005), (x, LANE, at(L, x) + 0.005)], 0.4); x += 2.1
            p.wire([(q[0], 0.55, q[1] + 0.005) for q in L], 0.35)
            p.chips(x0 + 0.6, min(x1, 28.6), 1 - RIM, F, "edge", 0.6)
    quay("under the house", GROUND, 11, 37, first=0.3)
    with S.part("threshold", floor=1) as p:
        p.box(11.0, 12.0, F + .14, LANE, 0.9, 1.02, "navy_edge", top="navy_edge", skip="b")
        for y in (-.5, .5, 1.5):
            p.wire([(11.0, y, 1.025), (12.0, y, 1.025)], .5)


def roots():
    """A root of the fig, as thick as a car, lies across the path."""
    top = [(19.86, 1.0), (19.90, 1.45), (20.05, 1.86), (20.35, 2.0), (21.75, 2.0), (21.86, 2.45), (22.05, 2.88), (22.35, 3.0), (23.6, 3.0), (23.86, 2.86), (24.02, 2.4), (24.08, 1.0)]
    with S.part("root across the path", floor=1) as p:
        hump(p, top, F + 0.02, 3.4, WATER - 0.3, BARK, "palmhouse_bark_lip")
    with S.part("roots over the edge") as p:                               # they hang down into the water
        for x, h, r, w in ((20.25, 1.72, .20, -.45), (20.85, 1.70, .27, .1), (21.45, 1.68, .24, -.05), (22.15, 2.2, .30, .15), (22.75, 2.66, .32, -.1), (23.45, 2.64, .30, .3)):
            limb(p, [(x, F - .02, h, r * .75), (x + w * .1, F - .22, h - .7, r), (x + w * .5, F - .16, h * .35, r * .9), (x + w, F - .3, WATER - .4, r * .7)], n=8, steps=3)
    with S.part("roots beside it") as p:
        limb(p, [(24.3, 3.6, 2.6, .62), (24.35, 1.2, 1.9, .5), (24.3, -0.9, 1.2, .40), (24.25, -1.75, 0.1, .34), (24.2, -1.8, -1.3, .30)], n=10, steps=3)
        limb(p, [(33.6, 4.4, 2.6, .95), (30.2, 4.6, 2.9, .8), (26.8, 4.4, 2.7, .75), (24.2, 3.8, 2.4, .8), (21.2, 3.6, 1.6, .75), (18.6, 3.8, 0.8, .4)], n=12, lobes=3, deep=.22, steps=3)


# ================================================================== the fig
def fig():
    x, y = 35.5, 5.3
    stem = [(x + .2, y + .2, -1.6, 3.3), (x + .1, y + .1, 0.4, 2.75), (x, y, 2.4, 2.1), (x - .1, y, 5.0, 1.75), (x, y, 8.0, 1.6), (x + .1, y + .1, 10.4, 1.62), (x + .05, y + .4, 12.6, 1.45), (x, y + .9, 14.6, .9), (x, y + 1.2, 15.6, .3)]
    with S.part("trunk of the fig") as p:
        limb(p, stem, n=27, lobes=9, deep=.2, twist=.9, steps=2)
        for way in ([(x - 1.0, y - 1.2, 4.6, .55), (x - 2.0, y - 1.5, 2.6, .55), (x - 3.4, y - 1.8, 1.3, .42), (x - 4.8, y - 2.1, 0.7, .25)],
                    [(x + .3, y - 1.6, 4.2, .50), (x + .5, y - 2.2, 2.0, .52), (x + .9, y - 2.6, 0.2, .42), (x + 1.3, y - 2.7, -1.4, .3)],
                    [(x + 1.2, y - 1.1, 5.0, .55), (x + 2.4, y - 1.3, 2.8, .52), (x + 3.7, y - 1.4, 0.6, .42), (x + 4.6, y - 1.4, -1.4, .30)],
                    [(x + 1.5, y, 4.0, .6), (x + 3.4, y + .8, 1.8, .5), (x + 5.4, y + 1.2, -1.3, .32)],
                    [(x - 1.4, y, 4.4, .6), (x - 3.6, y + 1.0, 2.4, .55), (x - 6.4, y + 1.8, 1.2, .4), (x - 8.4, y + 2.4, .8, .22)],
                    [(x - 2.2, y - .9, 14.4, .10), (x - 1.0, y - 1.35, 12.4, .34), (x - .9, y - 1.7, 10.0, .34), (x - .2, y - 1.75, 7.0, .36), (x - .7, y - 1.9, 4.0, .4), (x - 1.0, y - 2.4, 1.4, .36), (x - 1.35, y - 2.8, 0.0, .3), (x - 1.5, y - 2.9, -1.2, .26)],
                    [(x + 2.6, y - .8, 14.6, .10), (x + 1.4, y - 1.3, 12.2, .32), (x + .5, y - 1.6, 9.6, .30), (x + 1.2, y - 1.4, 6.4, .36), (x + 1.0, y - 1.7, 3.0, .42)],
                    [(x + .5, y - .7, 15.6, .10), (x + .1, y - 1.3, 13.0, .30), (x + .2, y - 1.65, 11.2, .26), (x - .6, y - 1.65, 8.4, .22), (x - .1, y - 1.7, 6.0, .16)]):
            limb(p, way, n=7, steps=3)
    with S.part("limbs of the fig", only="air") as p:                      # so high up that the pond never shows it, and so are all the others with only="air"
        limb(p, [(x - .2, y - .25, 9.0, 1.0), (x - .75, y - .35, 11.4, 1.12), (x - 2.3, y - .1, 13.9, .95), (x - 4.6, y + .3, 16.2, .72), (x - 7.4, y + .4, 19.2, .55), (x - 9.2, y + .4, 22.4, .30), (x - 9.8, y + .4, 25.4, .1)], n=10, lobes=3, deep=.2, steps=3)
        limb(p, [(x + .3, y - .25, 9.2, 1.0), (x + .95, y - .35, 11.8, 1.1), (x + 2.8, y - .05, 14.7, .9), (x + 5.0, y + .2, 17.4, .68), (x + 7.2, y + .1, 20.4, .42), (x + 8.8, y, 23.8, .1)], n=10, lobes=3, deep=.2, steps=3)
        limb(p, [(x + .1, y + .0, 10.6, 1.2), (x + .05, y + .1, 13.6, 1.2), (x - .3, y + .6, 17.0, .9), (x + .7, y + .8, 20.6, .6), (x, y + 1, 25.4, .14)], n=9, lobes=3, deep=.18, steps=3)
        limb(p, [(x + .9, y - .5, 8.4, .75), (x + 3.2, y - 1.0, 10.0, .6), (x + 6.6, y - 1.2, 10.9, .42), (x + 9.6, y - 1.0, 12.4, .10)], n=9, steps=3)
        limb(p, [(x - 4.6, y + .3, 16.2, .5), (x - 7.4, y - .2, 17.2, .4), (x - 10.6, y - .4, 18.8, .07)], n=7, steps=3)
        limb(p, [(x + 5.0, y + .2, 17.4, .46), (x + 7.6, y - .3, 18.2, .36), (x + 10.4, y - .4, 18.6, .07)], n=7, steps=3)


def twigs():
    x, y = 35.5, 5.3
    with S.part("small branches of the fig") as p:
        for way in ([(x - 6.6, y + .4, 18.2, .34), (x - 6.0, y + .2, 20.2, .22), (x - 5.2, y + .3, 22.4, .06)], [(x - .1, y + .6, 18.0, .4), (x - 1.6, y + .2, 19.0, .26), (x - 2.8, y, 19.4, .07)],
                    [(x + .6, y + .7, 19.4, .4), (x + 2.2, y + .3, 20.4, .24), (x + 3.6, y + .2, 21.6, .06)], [(x + 6.4, y + .1, 19.4, .34), (x + 5.8, y, 21.6, .2), (x + 6.4, y, 24.0, .06)],
                    [(x + 3.2, y - 1.0, 10.0, .36), (x + 4.6, y - 1.2, 11.6, .22), (x + 5.0, y - 1.3, 12.8, .06)], [(x - .9, y - .5, 9.4, .5), (x - 3.4, y - .7, 10.8, .34), (x - 6.4, y - .7, 11.6, .2), (x - 8.8, y - .6, 12.8, .06)]):
            limb(p, way, n=6, steps=2)


def under(p):
    """The bough keeps below the path on it: what is no floor and comes nearer than the hero is drawn over the path's pale rim."""
    low = set()
    for i, (x, y, z) in enumerate(p.v):
        if x > 18.85:
            top = min(at(BOUGH, min(max(x, 19), 31)) - (.66 if y < 1.0 else .05), 6.45 if x > 30.9 else 99)
            if z > top:
                p.v[i] = (x, y, top); low |= {i} if y < 1.0 else set()
    keep = [i for i, f in enumerate(p.f) if not low.issuperset(f)]
    p.f, p.mat, p.smooth = ([q[i] for i in keep] for q in (p.f, p.mat, p.smooth))


def bough():
    """The way goes up on it. At its end it forks: one limb stands upright and turns the way round."""
    with S.part("great bough") as p:
        z = lambda x, r: at(BOUGH, x) - 0.96 * r
        way = [(35.2, 4.8, 4.4, 1.5), (33.4, 3.2, 5.1, 1.35), (31.6, 1.2, 5.75, 1.22), (29.6, .35, z(29.6, 1.16), 1.16), (26.6, .3, z(26.6, 1.1), 1.1), (23.4, .3, z(23.4, 1.06), 1.06), (20.4, .3, z(20.4, 1.04), 1.04), (18.3, .3, 9.25, 1.18), (16.7, .3, 10.2, 1.12),
               (15.6, .35, 12.0, .84), (15.42, .5, 15.0, .68), (15.5, .9, 18.4, .60), (15.9, 1.6, 21.6, .46), (17.0, 2.6, 25.4, .16)]
        limb(p, way, n=18, lobes=5, deep=.13, phase=.35, twist=.8, steps=3); under(p)
        limb(p, [(18.4, .8, 9.2, .85), (19.0, 2.4, 11.4, .6), (20.0, 4.4, 14.6, .46), (19.4, 6.0, 18.4, .30), (20.2, 6.4, 23.0, .07)], n=8, steps=3)
        limb(p, [(24.6, .8, 7.8, .5), (24.0, 2.8, 8.6, .36), (22.3, 4.6, 10.2, .07)], n=7, steps=3)
    with S.part("roots round the bough", only="air") as p:                 # thinner ones have grown round it, as figs do
        for a0, a1, r, t0, t1 in ((-70, 18, .20, .10, .62), (10, -62, .24, .16, .70), (-35, -20, .15, .34, .80), (38, 60, .20, .54, .98), (-40, 40, .17, .60, .94), (75, -45, .15, .66, 1.0)):
            strand(p, way, a0, a1, r, t0, t1)
        under(p)
        for q in ([(15.5, .5, 16.4, .30), (16.6, .7, 17.6, .20), (18.3, .9, 18.3, .06)], [(15.7, 1.1, 19.6, .26), (14.6, 1.4, 21.0, .17), (13.6, 1.5, 22.6, .05)], [(15.4, .4, 13.4, .24), (14.3, .7, 14.4, .15), (13.3, .8, 14.9, .05)]):
            limb(p, q, n=6, steps=2)
    with S.part("leaves of the bough", line=.7, **STILL) as p:
        for u, d, h, w, k, m in ((17.6, 2.7, 24.6, 6.4, 2.5, DEEP), (14.2, 2.2, 23.2, 4.2, 1.8, DEEP), (15.8, 1.5, 24.4, 4.8, 2.0, LEAF), (18.6, 1.7, 23.4, 3.6, 1.5, LEAF), (13.5, 1.3, 22.4, 3.0, 1.3, LEAF), (18.2, .85, 18.5, 2.9, 1.25, LEAF), (13.3, .75, 15.1, 2.0, .9, LEAF), (16.6, 1.4, 25.0, 2.2, .9, LIGHT)):
            clump(p, u, d, h, w, k, m)
        fern(p, 16.2, 1.7, 11.1, 1.0, 6); fern(p, 27.6, 1.05, at(BOUGH, 27.6) - .1, .62, 5); fern(p, 21.0, 1.05, at(BOUGH, 21.0) - .1, .7, 5)
    with S.part("path on the bough", floor=1) as p:                        # worn pale by feet
        n = 24
        xs = [19 + 12.02 * i / n for i in range(n + 1)]
        front = lambda q: -0.86 + 0.10 * math.sin(1.7 * q) + 0.05 * math.sin(4.1 * q)
        rows = [p.pts([(x, front(x) + dy, at(BOUGH, x) + dz) for x in xs]) for dy, dz in ((0.08, -0.62), (0.0, -RIM), (RIM, 0.0))] + [p.pts([(x, 1.05, at(BOUGH, x)) for x in xs])]
        for i in range(n):
            for j, mat in enumerate((BARK, "palmhouse_bark_lip", BARK)):
                p.face((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]), mat)
        for x in (29.9, 27.2, 24.5, 21.8, 19.3):                           # iron straps hold the posts of the rope
            y = min(front(x - .09), front(x + .09)) - .01
            p.mark([(x + u, at(BOUGH, x + u) + v) for u, v in ((-.09, -RIM - .015), (.09, -RIM - .015), (.09, -.54), (-.09, -.54))], y, IRON); p.mark(circle(x, at(BOUGH, x) - .33, .05, 8), y, IRON_LIT, .012)
        for x, w in ((28.0, 1.5), (25.3, 1.1), (22.6, 1.6), (20.1, .9)):
            MOSS.append((x, w, lambda u: at(BOUGH, u) - RIM - .012, .55, min(front(x + w * k / 4) for k in range(5))))
    with S.part("boards in the fork", floor=1) as p:
        p.slab([(16.12, F + 0.1), (19, F + 0.1), (19, 1.9), (16.12, 1.9)], 11, 0.32, top="wood", side="wood", lip="wood_lip", foot="wood_dark", rim="wood")
        for x in (16.7, 17.3, 17.9, 18.45):
            p.wire([(x, F + 0.24, 11.004), (x, 1.9, 11.004)], 0.45)
        for y in (0.12, 1.4):
            p.box(16.2, 18.9, y, y + 0.3, 10.36, 10.68, "wood_dark")


def crown():
    x, y = 35.5, 5.3
    with S.part("far leaves of the crown", line=0.55, **STILL) as p:
        for u, d, z, w, h in ((-12.6, 2.6, 21.4, 7.6, 3.4), (-7.0, 3.0, 24.4, 9.6, 4.0), (0.6, 3.4, 26.4, 10.4, 4.0), (8.4, 3.0, 24.6, 9.4, 3.8), (13.6, 2.4, 21.2, 6.6, 3.0), (-3.4, 3.0, 21.0, 7.0, 2.8), (5.0, 3.0, 20.8, 7.4, 2.9),
                              (-9.6, 1.6, 12.0, 6.8, 2.8), (7.4, 1.8, 13.6, 6.4, 2.8), (-3.0, 2.4, 13.4, 6.0, 2.6)):
            clump(p, x + u, y + d, z, w, h, DEEP)
    with S.part("leaves of the crown", line=0.7, **STILL) as p, S.part("shade of the crown", draw=0) as q:
        for u, d, z, w, h, m in ((-13.0, -.2, 20.0, 5.6, 2.3, LEAF), (-9.6, .4, 22.6, 7.0, 2.8, LEAF), (-5.0, 1.0, 25.2, 7.2, 2.8, LEAF), (1.6, 1.4, 26.8, 7.0, 2.7, LEAF), (7.4, 1.0, 25.0, 6.8, 2.7, LEAF), (10.8, .2, 22.4, 6.0, 2.5, LEAF),
                                 (13.0, -.4, 19.6, 4.6, 2.0, LEAF), (-3.0, .9, 21.6, 4.6, 1.8, LEAF), (4.6, .9, 21.4, 4.8, 1.9, LEAF), (-10.6, -.7, 19.0, 3.8, 1.6, DEEP), (9.6, -.6, 18.9, 4.0, 1.6, DEEP),
                                 (-11.0, -.9, 11.6, 4.0, 1.7, LEAF), (-7.6, -.8, 12.6, 4.6, 1.9, LEAF), (-4.4, -.6, 12.0, 3.4, 1.5, DEEP), (3.6, -1.2, 12.0, 3.6, 1.6, LEAF), (6.6, -1.4, 12.9, 4.4, 1.9, DEEP), (9.0, -1.6, 12.6, 3.8, 1.7, LEAF)):
            clump(p, x + u, y + d, z, w, h, m); q.mark([(x + u + w * .46 * math.cos(math.tau * i / 9), z + h * .4 * math.sin(math.tau * i / 9)) for i in range(9)], y + d, LEAF)
        for u, d, z, w, h in ((-9.7, -.7, 25.2, 5.2, 2.3), (8.7, -.9, 23.7, 5.0, 2.2), (0.0, -.1, 25.3, 5.4, 2.4), (-10.4, -1.3, 18.9, 4.2, 1.8), (10.2, -1.3, 18.8, 4.0, 1.8), (9.5, -1.9, 12.5, 3.4, 1.5), (-15.2, .2, 22.8, 4.6, 2.0), (-13.2, -1.6, 10.3, 3.0, 1.4), (-15.8, -.3, 17.4, 3.0, 1.3), (-5.6, -.2, 22.7, 4.4, 1.9), (3.9, -.3, 21.9, 4.2, 1.8), (6.6, -.6, 24.6, 4.0, 1.7), (-8.0, -1.0, 17.6, 3.2, 1.4), (-2.6, -.3, 19.4, 3.6, 1.5), (3.4, -.4, 18.9, 3.4, 1.4)):
            clump(p, x + u, y + d, z, w, h, LEAF)
        for u, d, z, w, h in ((-10.6, .3, 23.2, 3.4, 1.3), (-4.2, .9, 25.9, 3.6, 1.4), (6.8, .9, 25.7, 3.2, 1.3), (11.4, .1, 22.9, 2.6, 1.1), (-7.0, -.9, 13.1, 2.4, 1.0), (8.6, -1.7, 13.1, 2.0, .9)):
            clump(p, x + u, y + d, z, w, h, LIGHT)
    with S.part("air roots", line=0.8, cast=0) as p:                       # thin ones that hang from the boughs
        for a, d, z0, z1 in ((29.2, 5.4, 16.6, 9.4), (30.0, 5.5, 16.0, 7.9), (32.6, 5.0, 13.8, 8.6), (40.4, 4.0, 10.2, 2.4), (41.3, 4.0, 10.4, 2.9), (42.0, 3.9, 10.6, 2.2), (42.5, 3.95, 10.7, 3.6), (43.6, 4.0, 11.2, 5.0), (22.8, 1.9, 7.6, 3.2), (23.3, 2.1, 7.6, 4.4), (26.2, .7, 6.9, 3.6), (18.7, 1.7, 8.4, 5.2)):
            q = [(a + 0.10 * math.sin(2.2 * t * 6 + a), d, z0 + (z1 - z0) * t) for t in (i / 5 for i in range(6))]
            p.tube(q, 0.055, BARK, 4, r2=0.03)


def deck():
    """Boards on a steel ring, hung from a collar on the trunk."""
    z = 7
    with S.part("deck round the trunk", floor=1) as p:
        q = [(31, F), (41, F), (41, 5.6), (39.0, 8.8), (33.0, 8.8), (31, 5.6)]
        p.slab(q, z, 0.46, top="wood", side="wood_dark", lip="wood_lip", foot="wood_dark", rim="wood")
        for i in range(1, 17):
            x = 31 + 10 * i / 17
            p.wire([(x, F + 0.12, z + 0.004), (x, 3.4, z + 0.004)], 0.4)
        edge(p, [(31.03, z), (40.97, z)], 2, bare=(39.8, 41.1))
    with S.part("ring under the deck") as p:
        p.box(31.1, 40.9, F + 0.12, F + 0.42, z - 0.92, z - 0.46, IRON, skip="t"); p.box(31.1, 40.9, 2.4, 2.7, z - 0.92, z - 0.46, IRON, skip="t")
        for x in (31.1, 33.4, 38.2, 40.6):
            p.box(x, x + 0.3, 0.15, 6.0, z - 0.86, z - 0.46, IRON, skip="t")
        p.lathe(35.45, 5.25, [(1.72, 3.9), (1.80, 3.95), (1.80, 4.35), (1.72, 4.4)], IRON, 28)
        for u, v in ((-3.7, -5.4), (-1.5, -5.6), (1.7, -5.6), (3.9, -5.4)):
            p.tube([(35.45 + u * .32, 5.25 - 1.5, 3.7), (35.45 + u, 5.25 + v, z - 0.86)], 0.11, IRON, 6)
    with S.part("railing of the deck") as p:
        p.railing(36.9, 40.8, 6.6, z, "rail", 1.1, 1.6, 0.05); p.railing(31.2, 33.4, 6.6, z, "rail", 1.1, 1.6, 0.05)


# ================================================================== iron: walk, gallery, columns
def column(p, x, y, z0, z1, r=0.17):
    """Cast iron, slender, as in every old palm house."""
    p.lathe(x, y, [(r * 2.4, z0), (r * 2.4, z0 + 0.2), (r * 1.6, z0 + 0.34), (r * 1.6, z0 + 0.8), (r, z0 + 1.0), (r, z1 - 0.9), (r * 1.5, z1 - 0.8), (r * 1.1, z1 - 0.6), (r * 2.1, z1 - 0.12), (r * 2.1, z1)], IRON, 9)


def bracket(p, x, y, z, w, h, r=0.06):
    """A quarter bow of iron with a ring in its corner."""
    s = 1 if w > 0 else -1
    q = [(x + w * (1 - math.cos(math.pi / 2 * i / 6)), y, z - h * (1 - math.sin(math.pi / 2 * i / 6))) for i in range(7)]
    p.tube(q, r, IRON, 5)
    c = min(abs(w), h) * 0.17
    ring = [(x + s * c * 1.15 + c * math.cos(math.tau * i / 10), y, z - c * 1.15 + c * math.sin(math.tau * i / 10)) for i in range(11)]
    p.tube(ring, r * 0.7, IRON, 4, caps=False)


def walk():
    z = 7
    with S.part("canopy walk", floor=1) as p:
        p.slab([(46, F), (54, F), (54, LANE), (46, LANE)], z, 0.42, top="deck", side="deck", lip="deck_lip", foot="deck_low", rim="deck")
        for i in range(1, 9):
            x = 46 + 8 * i / 9
            p.wire([(x, F + 0.12, z + 0.004), (x, LANE, z + 0.004)], 0.35)
        edge(p, [(46.03, z), (53.97, z)], 5, bare=(45.9, 47.2))
    with S.part("beams of the walk", only="air") as p:
        for y in (F + 0.15, LANE - 0.4):
            p.box(46.1, 53.9, y, y + 0.16, z - 1.0, z - 0.88, IRON); p.box(46.1, 53.9, y, y + 0.16, z - 0.54, z - 0.42, IRON, skip="t")
            for i in range(8):
                a = 46.15 + 7.7 * i / 8; b = a + 7.7 / 8
                p.extrude([(a, z - 0.88), (a + 0.09, z - 0.88), ((a + b) / 2 + 0.045, z - 0.54), ((a + b) / 2 - 0.045, z - 0.54)], "xz", y + 0.04, y + 0.12, IRON)
                p.extrude([(b - 0.09, z - 0.88), (b, z - 0.88), ((a + b) / 2 + 0.045, z - 0.54), ((a + b) / 2 - 0.045, z - 0.54)], "xz", y + 0.04, y + 0.12, IRON)
        p.rail(WALK, 46.15, 53.85, LANE - 0.08, IRON_LIT, 1.15, 1.9, 0.05)


def gallery():
    for k, (name, line, x0, x1) in enumerate((("gallery", LEFT, 22, 46), ("gallery, the other side", RIGHT, 51, 63))):
        L = piece(line, x0, x1)
        with S.part(name, floor=1) as p:
            p.ground(L, F, LANE, deep=0.5, top="deck", ramp="deck", side="deck", lip="deck_lip", smooth=True, ends="ab" if not k else "a", rim="deck")
            edge(p, piece(L, x0 + 0.03, x1 if k else x1 - 0.03), 7 + k, bare=(50.9, 52.2) if k else (44.8, 46.1))
            x = x0 + 1.5
            while x < x1 - 0.5:
                p.wire([(x, F + 0.12, at(L, x) + 0.004), (x, LANE, at(L, x) + 0.004)], 0.35); x += 1.5
        with S.part(name + ", frieze") as p:                               # cast iron along its foot: a row of bows
            q = piece(L, x0 + 0.1, x1 - 0.1)
            for y in (F + 0.10, LANE - 0.3):
                p.extrude([(x, z - 0.60) for x, z in q] + [(x, z - 0.50) for x, z in q[::-1]], "xz", y, y + 0.12, IRON, side=IRON)
                p.extrude([(x, z - 0.96) for x, z in q] + [(x, z - 0.88) for x, z in q[::-1]], "xz", y, y + 0.12, IRON, side=IRON)
            x = x0 + 0.1
            while x + 0.62 <= x1 - 0.05:
                c = at(L, x + 0.31) - 0.74
                p.wire([(x + 0.31 + 0.14 * math.cos(math.tau * i / 10), F + 0.09, c + 0.14 * math.sin(math.tau * i / 10)) for i in range(11)], 0.9)
                x += 0.62
        with S.part(name + ", rail", only="air") as p:
            p.rail(L, x0 + 0.1, (45.8 if not k else 58.3), LANE - 0.08, IRON_LIT, 1.15, 2.3, 0.05)
    with S.part("columns") as p:
        for x, z0 in ((25.45, 1.1), (45.3, WATER - 0.4), (52.2, 3.0)):
            top = at(LEFT if x < 50 else RIGHT, x) - 0.96
            column(p, x, LANE + 0.55, z0, top)
            bracket(p, x - 0.16, LANE + 0.55, top, -1.9 if x < 50 else -.95, 1.7 if x < 50 else 1.2); bracket(p, x + 0.16, LANE + 0.55, top, 1.9 if x > 50 or x < 40 else 0.8, 1.7)
            p.box(x - (1.9 if x < 50 else 1.15), x + (0.7 if 40 < x < 50 else 1.9), LANE + 0.45, LANE + 0.65, top, top + 0.16, IRON)
            for y in (F + 0.3,):
                p.box(x - 0.09, x + 0.09, y, LANE + 0.6, top, top + 0.2, IRON)
            if x > 40:                                                     # they carry the walk as well
                p.lathe(x, LANE + 0.55, [(0.17, 5.5), (0.30, 5.7), (0.30, 6.0), (0.17, 6.02)], IRON, 12)
                p.box(x - 0.1, x + (1.0 if x < 50 else 0.1), F + 0.5 if x > 50 else LANE - .1, LANE + 0.6, 5.8, 6.0, IRON)      # behind the lane: nothing reaches into the gap
                bracket(p, x + 0.16, LANE + 0.55, 5.9, 1.4 if x < 50 else 1.2, 1.2)
                if x > 50:
                    bracket(p, x - 0.16, LANE + 0.55, 5.9, -1.2, 1.2)


# ================================================================== iron and glass
def high(x):
    """How high the roof rises over the place where the ribs begin to bend."""
    d = (x - 35.5) / 14.2
    return 7.6 + (5.2 * math.sqrt(1 - d * d) if abs(d) < 1 else 0)


def vault(x, t, inset=0.0):
    """A point of the roof. t: 0 at the wall, 1 at the front edge where the picture cuts it off."""
    a = math.pi / 2 * t
    return (NEAR + (GLASS - NEAR - inset) * math.cos(a), SPRING + (high(x) - inset) * math.sin(a))


HOLE = (46.4, 52.6)                                                        # here the roof is broken


def glasshouse():
    T = [i / 9 for i in range(10)]
    for k, x in enumerate(RIBS):
        big = k % 2 == 0
        w = 0.20 if big else 0.12
        end = 0.52 if abs(x - 48.7) < 1 or HOLE[0] < x < HOLE[1] else 1.0
        with S.part(f"rib {k}", cast=1 if big else 0) as p:
            p.box(x - w, x + w, GLASS - 0.18, GLASS + 0.2, 3.8 if x < 45 else 9, SPRING, IRON, skip="b")
            t = [q for q in T if q <= end]
            p.extrude([vault(x, q) for q in t] + [vault(x, q, 0.42 if big else 0.28) for q in t[::-1]], "yz", x - w, x + w, IRON, side=IRON)
            if big:
                p.box(x - 0.32, x + 0.32, GLASS - 0.3, GLASS + 0.2, SPRING - 0.35, SPRING - 0.1, IRON)
    with S.part("long bars", **STILL) as p:
        p.box(WEST, EAST, GLASS - 0.14, GLASS + 0.14, SPRING - 0.1, SPRING + 0.14, IRON); p.box(WEST, EAST, GLASS - 0.08, GLASS + 0.08, 10.2, 10.36, IRON)
        for t, r in ((0.36, 0.07), (0.68, 0.07)):
            xs = [WEST + (EAST - WEST) * i / 40 for i in range(41)]
            for part in ([x for x in xs if x <= HOLE[0]], [x for x in xs if x >= HOLE[1]]) if t > 0.5 else (xs,):
                p.tube([(x, *vault(x, t)) for x in part], r, IRON, 5)
        for part in ([x for x in xs if x <= HOLE[0]], [x for x in xs if x >= HOLE[1]]):      # the front edge: the great bow of the dome
            p.tube([(x, *vault(x, 1.0)) for x in part], 0.17, IRON, 7)
    with S.part("glazing bars", line=0.55, cast=0) as p:
        n = 30
        for i in range(n + 1):
            x = WEST + (EAST - WEST) * i / n
            if i % 3 == 0:
                continue
            end = R.uniform(0.3, 0.6) if HOLE[0] < x < HOLE[1] else 1.0
            p.wire([(x, GLASS, 3.8 if x < 45 else 9), (x, GLASS, SPRING)] + [(x, *vault(x, q)) for q in T[1:] if q <= end], 0.8)
        for z in (7.0, 13.6):
            p.wire([(WEST, GLASS, z), (EAST, GLASS, z)], 0.7)
    with S.part("glass", line=0, cast=0, sun=0) as p:
        n = 30
        for i in range(n):
            a, b = WEST + (EAST - WEST) * i / n, WEST + (EAST - WEST) * (i + 1) / n
            for z0, z1 in ((3.8, 7.0), (7.0, 10.2), (10.2, 13.6), (13.6, SPRING)):
                if R.random() > 0.10:
                    p.mark(rect(a, b, z0, z1), GLASS + 0.05, "palmhouse_glass")
            for t0, t1 in ((0, .36), (.36, .68), (.68, 1)):
                if R.random() > 0.12 and not (t0 > .3 and HOLE[0] - .5 < (a + b) / 2 < HOLE[1] + .5):
                    m = (t0 + t1) / 2
                    for u, v in ((t0, m), (m, t1)):
                        p.poly([(a, *vault(a, u)), (b, *vault(b, u)), (b, *vault(b, v)), (a, *vault(a, v))], "palmhouse_glass")
        for x, w, z0, z1 in ((13.0, 1.5, 3.9, 16.9), (15.3, .5, 3.9, 16.9), (26.6, 1.7, 3.9, 16.9), (29.0, .5, 3.9, 16.9), (41.0, 1.4, 3.9, 16.9), (52.0, 1.5, 9, 16.9)):
            beam(p, x, w, GLASS + 0.02, z0, z1, "palmhouse_glare", 0.62)


def shards():
    """What is left of the glass where the dome is broken: it still sticks in its frame."""
    r = random.Random(8)
    step = (EAST - WEST) / 30
    with S.part("broken panes", line=.7, cast=0, sun=0) as p:
        y, z = vault(WEST + 22 * step, .5); p.box(WEST + 22 * step - .02, WEST + 22 * step + .02, y - .02, y + .02, z - .02, z + .02, IRON)      # inside the rib: the lines take their ink from it
        for x, s in ((WEST + 22 * step, 1), (WEST + 27 * step, -1)):
            t, k = .36, 0
            while t < 1 - 1e-6:
                e = min(1.0, t + r.choice((.06, .09, .16, .20)))
                m, w = t + (e - t) * r.uniform(.3, .7), r.choice((.35, .7, 1.2, 2.0))
                q = [(x, *vault(x, t)), (x + s * w, *vault(x + s * w, m)), (x, *vault(x, e))]
                p.poly(q if s > 0 else q[::-1], "palmhouse_glare"); p.wire(q, .7)
                t = e; k += 1


def base_wall():
    """Under the glass there is a warm wall, with the pipes that heat the house."""
    y = GLASS - 0.1
    with S.part("base wall") as p:
        p.box(WEST, 46.5, y, y + 0.6, -1.6, 3.5, "hall_wall"); p.box(WEST, 46.5, y - 0.12, y + 0.7, 3.5, 3.8, "hall_post", skip="k"); p.box(WEST, 46.5, y - 0.08, y, 0.8, 1.35, "hall_post", skip="k")
        for x in RIBS[:8]:
            p.box(x - 0.36, x + 0.36, y - 0.16, y, 0.8, 3.5, "hall_wall", skip="k")
        p.mark(rect(WEST, 46.5, 2.62, 2.86), y, DEEP)
        for x, h in ((13.4, .8), (17.7, 1.2), (22.8, .6), (27.9, 1.1), (31.0, .7)):
            p.drip(x, 3.5, y, h, "wall_drip")
    with S.part("light on the base wall", sun=0) as p:
        for x, w in ((12.4, 2.6), (15.8, .6), (24.6, 2.6), (28.0, .6)):
            beam(p, x, w, y, 1.35, 3.5, "hall_sun", 0.87)
    with S.part("heating pipes") as p:
        for z in (1.45, 1.85):
            p.tube([(WEST, y - 0.4, z), (31.0, y - 0.4, z)], 0.13, "pipe", 9)
        for x in (14.0, 18.6, 23.2, 27.8):
            for z in (1.45, 1.85):
                p.cyl((x, y - 0.4, z), (x + 0.24, y - 0.4, z), 0.20, "flange", 9)


def cast_leaf(p, x, z0, z1):
    """A palm leaf cast in the iron of the end walls."""
    y, n = F - .012, round((z1 - z0) / .42)
    p.wire([(x, y, z0), (x, y, z1)], .5)
    for i in range(n):
        z = z0 + .05 + (z1 - z0 - .3) * i / n; k = .21 * (1 - .45 * i / n)
        for s in (-1, 1):
            p.wire([(x, y, z), (x + s * k * .55, y, z + .24), (x + s * k, y, z + .27)], .45)


def ends():
    """The two end walls, cut open: one looks along them."""
    with S.part("west wall", only="air") as p:
        p.box(11.0, 12.0, F, F + .7, 5.0, 24, IRON); p.box(11.0, 12.0, 2.5, 3.2, 5.0, 24, IRON); p.box(11.12, 11.88, F + .7, 2.5, 5.0, 24, "pane"); p.box(10.9, 12.1, F - 0.06, 3.26, 5.0, 5.35, IRON)
        for z in (8.8, 12.9, 16.9, 20.8):
            p.box(10.9, 12.1, F - 0.06, 3.26, z, z + .25, IRON)
        for z0, z1 in ((5.7, 8.5), (9.4, 12.6), (13.5, 16.6), (17.5, 20.5), (21.4, 23.7)):
            q = rounded(11.22, 11.78, z0, z1, 0.27, 4, "cd")
            p.wire([(a, F - 0.01, b) for a, b in q + q[:1]], 0.6); cast_leaf(p, 11.5, z0 + .35, z1 - .3)
            for y in (F + .7 + 3.3 * q / 3 for q in (1, 2)):
                p.box(11.06, 11.94, y - .05, y + .05, z0 - .5, z1 + .4, IRON, skip="tbk")
        p.box(11.05, 11.95, 2.42, 3.2, 1.0, 5.0, IRON); p.box(10.95, 12.05, 2.36, 3.26, 1.0, 1.5, IRON)      # the post of the door
        for s in (-1, 1):                                                  # what carries it
            q = [(11.5 + s * (.45 + 1.15 * (1 - math.cos(math.pi / 2 * i / 6))), 2.7, 5.0 - 1.4 * (1 - math.sin(math.pi / 2 * i / 6))) for i in range(7)]
            p.tube(q, .07, IRON, 5); p.box(min(11.5 + s * .5, 11.5 + s * 1.65), max(11.5 + s * .5, 11.5 + s * 1.65), 2.62, 2.78, 5.0, 5.12, IRON)
        for y in (5.8, 9.0):
            p.box(11.36, 11.64, y - 0.12, y + 0.12, 1, SPRING + 0.4 * (GLASS - y) , IRON)
        p.box(11.3, 11.7, 3.2, GLASS, -1.6, 3.5, "hall_wall"); p.box(11.2, 11.8, 3.2, GLASS, 3.5, 3.8, "hall_post")
        for z in (10.2, SPRING):
            p.box(11.4, 11.6, 3.2, GLASS, z, z + 0.18, IRON)
        for s, x in ((-1, 10.95), (1, 12.05)):                             # the leaves of the door stand wide open
            a, b = sorted((x, x + s * .1))
            p.box(a, b, .9, 2.4, 1.04, 4.7, IRON)
            for u, back in ((a - .012, True), (b + .012, False)):          # panes above, a panel below, on both sides
                q = [(u, 1.08, 2.5), (u, 2.24, 2.5), (u, 2.24, 4.52), (u, 1.08, 4.52)]
                p.poly(q[::-1] if back else q, "pane"); p.wire(q + q[:1], .8); p.wire([(u, 1.66, 2.5), (u, 1.66, 4.52)], .9); p.wire([(u, 1.08, 3.5), (u, 2.24, 3.5)], .9)
                q = [(u, 1.08, 1.24), (u, 2.24, 1.24), (u, 2.24, 2.26), (u, 1.08, 2.26)]
                p.wire(q + q[:1], .6)
    with S.part("glass of the west wall", line=0, cast=0, sun=0) as p:
        for a, b in ((3.3, 5.7), (5.9, 8.9), (9.1, 11.9)):
            for z0, z1 in ((3.8, 10.2), (10.4, SPRING)):
                p.poly([(11.5, a, z0), (11.5, b, z0), (11.5, b, z1), (11.5, a, z1)][::-1], "palmhouse_glass"); p.poly([(11.49, a, z0), (11.49, b, z0), (11.49, b, z1), (11.49, a, z1)], "palmhouse_glass")
    with S.part("east wall", only="air") as p:                                         # the gate to the street: one of its panes is gone
        p.box(58.0, 59.0, F, F + .7, 18, 24.5, IRON); p.box(58.0, 59.0, 2.4, 3.0, 18, 24.5, IRON); p.box(58.12, 58.88, F + .7, 2.4, 18.3, 24.5, "pane")
        for y in (.3, 1.35):
            p.box(58.06, 58.94, y - .05, y + .05, 18.3, 24.5, IRON, skip="tbk")
        for z0, z1 in ((18.0, 18.32), (21.1, 21.4)):
            p.box(57.9, 59.1, F - 0.06, 3.06, z0, z1, IRON)
        for z0, z1 in ((18.65, 20.8), (21.75, 24.2)):
            q = rounded(58.22, 58.78, z0, z1, 0.27, 4, "cd"); p.wire([(a, F - 0.01, b) for a, b in q + q[:1]], 0.6); cast_leaf(p, 58.5, z0 + .35, z1 - .3)
        p.box(58.1, 58.9, 2.5, 3.0, 13.2, 18, IRON); p.box(58.0, 59.0, 2.42, 3.06, 14.0, 14.5, IRON)
        for s in (-1, 1):                                                  # what carries it
            q = [(58.5 + s * (.40 + 1.25 * (1 - math.cos(math.pi / 2 * i / 6))), 2.75, 18.0 - 1.9 * (1 - math.sin(math.pi / 2 * i / 6))) for i in range(7)]
            p.tube(q, .07, IRON, 5); p.box(min(58.5 + s * .4, 58.5 + s * 1.75), max(58.5 + s * .4, 58.5 + s * 1.75), 2.66, 2.84, 17.9, 18.04, IRON)
        for y in (5.8, 9.0):
            p.box(58.36, 58.64, y - 0.12, y + 0.12, 13, SPRING + 0.4 * (GLASS - y), IRON)
        for z in (13.2, SPRING + 1.0):
            p.box(58.4, 58.6, 3.0, GLASS, z, z + 0.18, IRON)


# ================================================================== rocks and water
def crag(p, x0, x1, low, top, y0, deep=0.7, wide=1.2, high_=1.7, seed=1, y1=None, mat=ROCK):
    """A face of rock: broad sides that look into the light, and between them narrow ones that turn away from it. top: how high it is at x."""
    r, xs, y, i = random.Random(seed), [], [], 0
    u = x0
    while u < x1 - 0.3 * wide:                                             # its plan: slowly back, quickly forward
        xs.append(u); y.append(y0 + r.uniform(0, 0.25) * deep)
        u += wide * r.uniform(0.75, 1.35); xs.append(min(u, x1)); y.append(y0 + deep * r.uniform(0.75, 1.15))
        u += wide * r.uniform(0.16, 0.34)
    if xs[-1] < x1:
        xs.append(x1); y.append(y0 + deep * .4)
    rows = max(1, round((max(top(x) for x in xs) - low) / high_))
    cut_ = [0.0] + [(k + r.uniform(-.22, .22)) / rows for k in range(1, rows)] + [1.0]
    grid = []
    for k, t in enumerate(cut_):
        push = [r.uniform(-.38, .38) * deep if 0 < k < rows else 0.0 for _ in xs]
        slide = [r.uniform(-.2, .2) * wide if 0 < k < rows and 0 < i < len(xs) - 1 else 0.0 for i in range(len(xs))]
        grid.append(p.pts([(x + e, b + q - 0.12 * (rows - k) * deep, low + (top(x) - low) * min(1, max(0, t + (r.uniform(-.10, .10) / rows if 0 < k < rows else 0)))) for x, b, q, e in zip(xs, y, push, slide)]))
    for A, B in zip(grid, grid[1:]):
        for j in range(len(xs) - 1):
            a, b, c, d = A[j], A[j + 1], B[j + 1], B[j]
            for t in (((a, b, c), (a, c, d)) if j % 4 < 2 else ((a, b, d), (b, c, d))):
                P, Q, V = (Vector(p.v[q]) for q in t)
                if (Q - P).cross(V - P).length > 1e-4:
                    p.face(t, mat)
    if y1:
        for (a, b), (c, d) in zip(zip(xs, y), zip(xs[1:], y[1:])):
            p.poly([(a, b, top(a)), (c, d, top(c)), (c, y1, top(c)), (a, y1, top(a))], mat)


def terrace(name, x0, x1, z, low, seed, on=False):
    """A step in the rock. Its upper edge is worn pale and level, below it the rock breaks away. on: another floor goes on from its right end, so there is no rim there."""
    r = random.Random(seed)
    with S.part(name, floor=1) as p:
        n = max(3, round((x1 - x0) / 0.95))
        front = [(x0, F + 0.10)] + [(x0 + (x1 - x0) * (i + r.uniform(-.25, .25)) / n, F + (r.uniform(0.05, .09) if i % 2 else r.uniform(.12, .19))) for i in range(1, n)] + [(x1, F + 0.12)]
        p.slab(front + [(x1, 7.4), (x0 + .2, 7.4), (x0 - .02, 3.0)], z, 0.60, top=ROCK, side=ROCK, lip="palmhouse_rock_lip", rim="palmhouse_rock_lip")
        if on:
            p.v = [(x1, b, c) if abs(a - x1 + RIM) < 1e-4 and abs(c - z) < 1e-6 else (a, b, c) for a, b, c in p.v]
        for _ in range(4):
            u, v = r.uniform(x0 + .5, x1 - 1.2), r.uniform(-.8, 1.8)
            p.wire([(u, v, z + .004), (u + r.uniform(.3, .5), v + r.uniform(-.3, .3), z + .004), (u + r.uniform(.7, 1.1), v + r.uniform(-.2, .5), z + .004)], 0.4)
    with S.part(name + ", rock") as p:
        crag(p, x0 + .04, x1, low, lambda x: z - 0.56, F + 0.32, deep=0.50, wide=1.0, high_=1.3, seed=seed)
        from mathutils import Matrix
        p.move = Matrix.Rotation(-math.pi / 2, 4, "Z")                      # and the side that looks to the pond
        crag(p, -7.2, -F - .5, low, lambda q: z - 0.56 - .6 * max(0, min(1, (q + .9) / .8)), x0 + .10, deep=0.55, wide=1.5, high_=1.3, seed=seed + 40)


def rocks():
    terrace("first rock", 49, 52, 1, WATER - 0.4, 3); terrace("second rock", 52, 57, 3, 0.0, 4); terrace("third rock", 57, 62.98, 5, 1.8, 8, on=True)
    with S.part("foot of the rocks") as p:
        crag(p, 51.7, 62.98, WATER - 0.4, lambda x: 1.3 + 1.6 * max(0, min(1, (x - 56) / 2)), F + 0.30, deep=.8, wide=1.6, high_=1.4, seed=21)
    ridge = [(48.9, 12.2), (49.4, 13.2), (51.2, 13.9), (53.6, 13.0), (56.4, 13.6), (59.0, 12.9), (63.4, 13.6)]
    with S.part("rock wall") as p:
        crag(p, 49.0, 63.4, WATER - 0.4, lambda x: S_height(ridge, x), 8.6, deep=1.5, wide=2.3, high_=2.8, seed=12, y1=14)
        left = [(43.0, 0.2), (43.8, 4.4), (44.5, 8.6), (45.1, 11.4), (46.0, 12.5)]
        crag(p, 43.0, 46.0, WATER - 0.4, lambda x: S_height(left, x), 8.3, deep=0.9, wide=1.0, high_=2.4, seed=15, y1=14)
        crag(p, 45.7, 49.4, WATER - 0.4, lambda x: 11.7, 9.8, deep=.5, wide=1.4, high_=2.8, seed=16)
    with S.part("stepping stones", floor=1) as p:
        for x in (38, 46):
            q = [(x + 1 + 1.02 * math.copysign(min(1, abs(math.cos(a)) * 1.25), math.cos(a)), 0.4 + 1.55 * math.sin(a)) for a in (math.tau * i / 16 for i in range(16))]
            p.slab(q, 0, 0.5, top="stone", side="stone", lip="coping", foot="under"); p.extrude([(a * .92 + (x + 1) * .08, b * .92 + .03) for a, b in q], "xy", WATER - 0.4, -0.45, "under", back=False)


def waterfall():
    x0, x1, y, top = 45.95, 49.05, 8.0, 12.1
    with S.part("waterfall", line=0.6, sun=0, cast=0) as p:
        c = (x0 + x1) / 2
        p.extrude([(x0, top), (x1, top), (x1 + 0.05, top - 1.4), (x1 + 0.25, WATER - .3), (x0 - 0.25, WATER - .3), (x0 - 0.05, top - 1.4)], "xz", y, y + 1.4, "fall", side="fall")
        r = random.Random(4)
        for u, w, a, b in ((x0 + .25, .16, 11.9, 3.0), (x0 + .7, .24, 11.0, -.4), (x0 + 1.25, .14, 12.0, 5.0), (x0 + 1.7, .26, 10.4, 0.6), (x0 + 2.2, .16, 11.9, 2.2), (x0 + 2.65, .22, 11.2, -.2), (x0 + 1.0, .12, 4.6, -.6), (x0 + 2.0, .14, 5.0, -.7)):
            p.mark([(u, a), (u + w * .5, a - 1.2), (u + w, b + 1.0), (u + w * .6, b), (u - w * .1, b + 1.6), (u - w * .3, a - 1.6)], y, "fall_shade", 0.01)
    with S.part("stone mouth of the fall") as p:
        p.box(x0 - .5, x1 + .5, y + .2, y + 3, top - .15, top + .35, ROCK, top="palmhouse_rock")
    with S.part("rocks beside the fall") as p:
        crag(p, x0 - 1.2, x0 + .22, WATER - .4, lambda u: 12.9 + .7 * math.sin(3 * u), y - .1, deep=.5, wide=.7, high_=2.4, seed=5, y1=11); crag(p, x1 - .22, x1 + 1.5, WATER - .4, lambda u: 13.2 + .5 * math.sin(4 * u), y - .1, deep=.5, wide=.8, high_=2.6, seed=6, y1=11)
        crag(p, x0 - .7, x0 + .45, WATER - .4, lambda u: .5 - .35 * (u - x0), y - .9, deep=.4, wide=.6, high_=.9, seed=7, y1=y + .2); crag(p, x1 - .75, x1 + .8, WATER - .4, lambda u: .5 + .5 * (u - x1), y - 1.0, deep=.4, wide=.7, high_=.9, seed=9, y1=y + .2)
    with S.part("foam", line=0.6, sun=0, cast=0) as p:
        for i in range(9):
            u = x0 - 0.5 + (x1 - x0 + 1.0) * i / 8
            k = 0.34 + 0.18 * math.sin(i * 2.1)
            p.mark([(u + k * 1.3 * math.cos(math.pi * j / 8), WATER - .05 + k * math.sin(math.pi * j / 8)) for j in range(9)], y - 0.25 - 0.1 * (i % 3), "fall")
        for a, b, rr in ((47.5, 6.6, 2.4), (47.4, 6.2, 3.5), (47.2, 5.8, 4.8)):
            for g0, g1 in ((200, 262), (275, 330), (348, 372)):
                q = [(a + rr * math.cos(math.radians(g)), b + .42 * rr * math.sin(math.radians(g))) for g in range(g0, g1, 8)]
                p.poly([(u, v, WATER + .012) for u, v in q] + [(u, v + .07, WATER + .012) for u, v in q[::-1]], "fall")


def shallow():
    """One sees that the pond is only ankle-deep before one steps into it: the steps of the quay go on under the water, thin rings lie round the stones, and a grey heron stands in it."""
    h = WATER + .012
    with S.part("steps of the quay under the water", sun=0, line=0, floor=1) as p:      # one over the other: the nearer to the surface the paler
        for k, x in enumerate((36.85, 37.42, 37.95)):
            p.poly([(36.18, F + .04, h + .004 * k), (x, F + .10, h + .004 * k), (x, LANE, h + .004 * k), (36.18, LANE, h + .004 * k)], "palmhouse_drowned")
    with S.part("rings on the water", sun=0, line=0, cast=0, floor=1) as p:
        def ring(x, y, a, b, w, bits):
            for g0, g1 in bits:
                n = max(3, round((g1 - g0) / 14))
                g = [math.radians(g0 + (g1 - g0) * i / n) for i in range(n + 1)]
                e = [w * min(1.0, .25 + 3.0 * min(i, n - i) / n) for i in range(n + 1)]
                q = [[(x + (a + u * k) * math.cos(c), y + (b + u * 2.2 * k) * math.sin(c), h) for c, k in zip(g, e)] for u in (0, 1)]
                for i in range(n):
                    p.poly([q[0][i], q[1][i], q[1][i + 1], q[0][i + 1]], "fall")
        ring(39, .43, 1.20, 1.72, .075, [(-88, -20), (-8, 78)]); ring(39, .43, 1.62, 2.25, .06, [(-42, 34)])          # none on the side of the quay, there one sees the steps
        ring(47, .43, 1.20, 1.72, .075, [(83, 171), (187, 280), (-63, 60)]); ring(47, .43, 1.62, 2.25, .06, [(45, 127), (180, 262)])
        for x in (36.85, 37.42, 37.95):                                    # the edges of the steps
            p.poly([(x - .05, F + .10, h + .012), (x, F + .10, h + .012), (x, LANE, h + .012), (x - .05, LANE, h + .012)], "fall")
        ring(HERON[0], HERON[1], .24, .34, .05, [(10, 170), (195, 330)]); ring(HERON[0], HERON[1], .50, .72, .05, [(-50, 60), (120, 215)])
    x, y = HERON
    up = lambda *q: [(x + a, WATER + b) for a, b in q]
    with S.part("heron", line=.8) as p:
        for a, b in ((-.05, .56), (.09, .58)):
            p.box(x + a - .018, x + a + .018, y - .012, y + .012, WATER - .2, WATER + b, "wood_dark")
        p.mark(up((-.62, .52), (-.34, .74), (-.08, .87), (.14, .91), (.28, .86), (.31, .74), (.22, .63), (.04, .55), (-.18, .53), (-.42, .53)), y - .03, "cap_steel")
        stroke(p, up((.20, .82), (.34, .97), (.33, 1.09), (.20, 1.19), (.17, 1.31), (.25, 1.42)), .095, y - .05, "park_grey")
        p.mark(up((.17, 1.46), (.27, 1.51), (.38, 1.47), (.42, 1.42), (.32, 1.36), (.19, 1.37)), y - .06, "park_grey"); p.mark(up((.39, 1.475), (.76, 1.39), (.40, 1.405)), y - .06, "hall_gold")
        for q in (((.17, .84), (-.08, .72), (-.32, .61), (-.60, .53)), ((.05, .60), (-.16, .585), (-.40, .565)), ((.19, 1.46), (.05, 1.40), (-.06, 1.31))):
            p.wire([(a, y - .07, b) for a, b in up(*q)], .9)


def thicket():
    """Dark bushes before the pale wall behind the lower gap: seen from the walk its upper edge lies at the height of the floor and looked like a ledge."""
    with S.part("thicket behind the gap", line=.6, cast=0) as p:
        for x, y, z, w, h, m in ((39.3, 10.6, 1.2, 3.6, 6.9, DEEP), (42.1, 10.4, 1.0, 3.6, 7.6, DEEP), (45.0, 10.6, 1.3, 3.8, 7.0, DEEP), (43.5, 9.9, .2, 3.0, 4.2, LEAF), (40.6, 9.9, .1, 2.8, 3.8, LEAF)):
            clump(p, x, y, z, w, h, m)


def pads():
    """Leaves of the giant water lily."""
    with S.part("water lilies", line=0.8) as p:
        for x, y, r in ((41.0, 7.6, 1.15), (39.0, 5.9, .72), (43.4, 9.6, 1.0), (40.6, 10.2, .8), (44.6, 4.0, .62)):
            p.lathe(x, y, [(r * .92, WATER - .1), (r, WATER + .16), (r * .95, WATER + .16), (r * .90, WATER + .05)], LEAF, 14, sides=[DEEP, LIGHT, DEEP])
            for i in range(7):
                a = math.tau * i / 7
                p.wire([(x + .1 * r * math.cos(a), y + .1 * r * math.sin(a), WATER + .056), (x + .84 * r * math.cos(a), y + .84 * r * math.sin(a), WATER + .056)], 0.3)


def wreck():
    """What has come down: a piece of the gallery lies in the pond, and the planks between the walk and the tree hang from its end."""
    from mathutils import Matrix
    with S.part("fallen piece of the gallery") as p:
        p.move = Matrix.Translation((43.6, 5.6, -0.35)) @ Matrix.Rotation(math.radians(-17), 4, "Y") @ Matrix.Rotation(math.radians(24), 4, "Z") @ Matrix.Rotation(math.radians(12), 4, "X")
        p.box(-2.1, 2.1, -1.3, 1.3, -.2, 0, "deck", top="deck", bottom="deck_low"); p.mark(rect(-2.1, 2.1, -.17, -.04), -1.3, IRON); r = random.Random(4); tuft(p, -1.75, 1.3, lambda u: -.03, .45, -1.3, r); tuft(p, .35, 1.5, lambda u: -.03, .5, -1.3, r)
        p.box(-2.1, 2.1, -1.2, -1.08, -.62, -.52, IRON)
        for i in range(6):
            c = -1.75 + 0.7 * i
            p.wire([(c + .15 * math.cos(math.tau * k / 8), -1.21, -.36 + .15 * math.sin(math.tau * k / 8)) for k in range(9)], 0.9)
        for x in (-1.9, 0.0, 1.9):
            p.box(x - .05, x + .05, 1.15, 1.25, 0, 1.1, IRON_LIT)
        p.tube([(-1.9, 1.2, 1.1), (0, 1.2, 1.1), (1.4, 1.2, 1.0), (2.3, 1.2, .3)], 0.05, IRON_LIT, 5)
    with S.part("planks that hang", floor=0) as p:
        for z, x, a, t in ((6.42, 45.90, 14, 0), (5.92, 45.84, -8, .1), (5.0, 45.86, 38, .3)):
            c, s_ = math.cos(math.radians(a)) * .30, math.sin(math.radians(a)) * .30
            p.extrude([(x - .05, z - .13), (x + .05, z - .13), (x + .05, z + .13), (x - .05, z + .13)], "xz", .8 + t, 2.2, "wood")
        p.wire([(46.05, .95, 6.8), (45.9, .95, 6.42), (45.84, .95, 5.9), (45.80, .95, 4.4), (45.86, .95, 3.3)], 1.5); p.wire([(46.05, 2.05, 6.8), (45.9, 2.05, 6.42), (45.84, 2.05, 5.9), (45.86, 2.05, 5.0), (45.78, 2.05, 4.3)], 1.5)
        for y, k in ((1.0, 2.6), (2.1, 1.7)):                              # and the other ends of the ropes at the deck
            p.wire([(41.0, y, 6.8), (41.14, y, 6.5), (41.12 + .05 * k, y, 6.8 - k), (41.08, y, 6.5 - k)], 1.5)
        p.extrude(rect(41.05, 41.15, 5.05, 5.32), "xz", 0.85, 2.25, "wood")
    with S.part("torn ends of the gallery", floor=1) as p:                          # what still sticks out is thin and no longer than a hand, so that the gap is as wide as it looks
        for x, d, z in ((45.95, 1, 16), (51.05, -1, 15)):
            p.tube(bend([(x - .15 * d, LANE - .1, z + 1.13), (x + .16 * d, LANE - .1, z + 1.10), (x + .22 * d, LANE - .1, z + .80)], .1, 3), 0.05, IRON_LIT, 5)
            for y, low, k in ((F + .25, .32, .24), (-.35, .26, .13), (.7, .36, .27), (1.8, .28, .18)):
                p.box(min(x, x + k * d), max(x, x + k * d), y - .03, y + .03, z - low - .03, z - low + .03, IRON)
    for when, name, mat in ((1, "red cloth in the hole", RED), (2, "green cloth in the hole", "hall_teal")):      # one sees it from afar. In the turned room it hangs beside the way down, and red means closed there
        with S.part(name, line=0.8, when=when) as p:
            x, y = 50.9, 2.56
            p.mark([(x, 14.9), (x + .75, 14.95), (x + .70, 13.0), (x + .92, 11.2), (x + .72, 9.4), (x + .50, 9.75), (x + .30, 9.1), (x + .02, 9.6), (x + .16, 11.3), (x - .06, 13.1)], y, mat)
            p.wire([(x + .4, y - .01, 14.6), (x + .32, y - .01, 12.8), (x + .52, y - .01, 11.0), (x + .4, y - .01, 10.0)], 0.5)


# ================================================================== what grows and stands in the house
def beds():
    """The ground beside the path is green all over. Its kerb goes down to the pond."""
    z, end = 1.12, 36.7
    with S.part("beds") as p:
        p.box(12.0, end, 2.86, GLASS - .1, -1.6, z, DEEP, skip="bk", right="stone")
        q = [(12.1, 1.0), (29, 1.0), (end, -.95)]
        p.extrude([(12.1, -1.4), (end, -1.4), (end, z + .02), (12.1, z + .02)], "xz", 2.5, 2.86, "hall_post", side="hall_post")
        p.box(12.1, end + .05, 2.42, 2.92, z + .02, z + .16, "stone")
        for x in (14.2, 17.0, 19.2, 25.8, 28.4, 30.6, 32.8, 34.8):
            p.wire([(x, 2.49, -1.0), (x, 2.49, z)], 0.4)
    with S.part("low green", line=0.6, cast=0, sun=0) as p:
        for i in range(17):
            x = 12.6 + 1.42 * i + R.uniform(-.3, .3)
            clump(p, x, 9.4 + R.uniform(-.8, .8), 1.5, 2.6, 1.7, DEEP, .4, flat=.9)
        for x, y, w, h, m in ((13.0, 4.2, 2.0, 1.2, DEEP), (17.6, 4.6, 2.4, 1.2, LEAF), (19.6, 3.6, 1.8, 1.0, DEEP), (26.6, 6.6, 2.6, 1.6, LEAF), (28.4, 5.6, 2.4, 1.3, DEEP), (30.8, 3.5, 1.9, .9, LEAF), (32.4, 3.7, 1.6, .8, DEEP)):
            clump(p, x, y, 1.45, w, h, m, .5, flat=.9)


def plants():
    with S.part("palms", line=0.7, **STILL) as p:
        palm(p, 13.7, 7.6, 1, 10.6, 3.1, .5, r=.24)
        palm(p, 27.6, 9.2, 1, 12.6, 3.5, -.5, n=10, r=.24)
        palm(p, 24.7, 8.2, 1, 5.0, 2.6, -.3, n=9, r=.26)
        palm(p, 19.0, 8.8, 1, 6.4, 2.5, .3, n=8, r=.2)
    with S.part("palm on the rock", line=0.7, **STILL) as p:
        palm(p, 56.6, 10.6, 13.2, 19.4, 3.0, -.7, n=9, r=.22)
        palm(p, 44.0, 10.4, 0.0, 8.6, 2.5, -.8, n=8, r=.18)
    with S.part("big leaves", line=0.75, **STILL) as p:
        for x, y, z, k, a, m in ((18.6, 5.2, 1.1, 1.5, 118, DEEP), (19.6, 4.9, 1.1, 1.9, 82, LEAF), (20.0, 4.7, 1.1, 1.3, 40, LEAF), (18.9, 4.6, 1.1, 1.1, 150, LEAF)):
            fan(p, x + 1.3 * k * .7 * math.cos(math.radians(a)), z + 1.3 * k * math.sin(math.radians(a)), y, 1.05 * k ** .5, a, m, stem=(19.3, z))
        banana(p, 27.2, 6.2, 1.1, 1.35, 7)
        taro(p, 30.9, 4.2, 1.1, 1.15, 5); taro(p, 13.0, 3.6, 1.1, .95, 4)
        fern(p, 24.9, 3.7, 1.15, 1.15); fern(p, 16.9, 3.3, 1.15, .9, 6)
        taro(p, 37.4, 6.4, .2, 1.2, 5); fern(p, 44.4, 7.6, 1.6, 1.3)
    with S.part("green on the rocks", line=0.7, cast=0, sun=0) as p:
        for x, y, z, k in ((50.2, 6.6, 1.0, 1.3), (54.0, 6.4, 3.0, 1.2), (59.4, 6.8, 5.0, 1.5), (62.3, 6.0, 5.0, 1.1), (50.0, 9.0, 13.0, 1.4), (53.4, 9.4, 13.0, 1.2), (60.4, 9.2, 12.8, 1.3), (45.2, 8.6, 11.6, 1.2), (43.6, 8.2, 3.8, .9)):
            fern(p, x, y, z, k)
        for x, y, z, w, h, m in ((51.6, 9.6, 13.9, 3.6, 1.7, DEEP), (55.4, 9.8, 13.9, 3.8, 1.7, LEAF), (61.6, 9.9, 13.9, 3.6, 1.6, DEEP), (58.8, 10.2, 13.6, 3.4, 1.6, DEEP), (60.8, 7.2, 5.3, 2.6, 1.3, DEEP), (55.6, 7.2, 3.3, 2.4, 1.2, DEEP)):
            clump(p, x, y, z, w, h, m, .6, flat=.9)
    with S.part("climber on the trunk", line=0.7, cast=0) as p:                    # it goes up the fig
        for i, (u, z, a) in enumerate(((-1.5, 2.6, 205), (-1.0, 3.4, 230), (-1.55, 4.3, 200), (-.9, 5.1, 235), (-1.4, 5.9, 195), (1.2, 8.7, -30), (1.5, 9.6, -15), (1.0, 10.4, -50), (1.5, 11.2, -20))):
            heart(p, 35.5 + u, z, 3.2, a, .85 if i % 2 else 1.0, (LEAF, DEEP) if i % 3 else (LIGHT, LEAF))


def orchid(p, x, z, y, k, seed):
    """A bunch of red orchids that sits on a limb."""
    r = random.Random(seed)
    for a in (150, 118, 62, 28):
        frond(p, x, z, y, a + r.uniform(-8, 8), .95 * k, .15 * k, .55, (DEEP, LEAF), 3, .8)
    for s_, h in ((-1, .75), (1, 1.05), (1, .55)):
        q = smooth([(x, z), (x + s_ * .22 * k, z + h * .8 * k), (x + s_ * .72 * k, z + h * k)], 4)
        p.wire([(u, y - .03, v) for u, v in q], .9)
        for i, t in enumerate((-1, -2, -4)):
            u, v = q[t][0] + r.uniform(-.06, .06) * k, q[t][1] - .10 * k
            p.mark([(u + (.19 if j % 2 == 0 else .075) * k * math.cos(math.tau * j / 10 + i), v + (.19 if j % 2 == 0 else .075) * k * math.sin(math.tau * j / 10 + i)) for j in range(10)], y - .05 - .01 * i, RED)


def orchids_on_the_fig():
    with S.part("orchids on the fig", line=.7, **STILL) as p:
        for x, z, y, k, seed in ((33.7, 12.6, 3.7, 1.15, 1), (37.7, 12.9, 3.6, 1.05, 2), (31.1, 17.0, 4.8, 1.2, 3), (41.0, 17.8, 4.7, 1.1, 4), (39.0, 10.7, 3.6, 1.0, 5), (19.3, 13.1, 2.9, .95, 6)):
            orchid(p, x, z, y, k, seed)


def plant_case():
    """A small glass house in the big one: orchids in warm air. One can stand on it."""
    x0, x1, y0, y1, z, top = 14.1, 17.9, 0.62, 2.3, 1.0, 4.0
    with S.part("plant case") as p:
        p.box(x0, x1, y0, y1, z, z + .62, IRON); p.box(x0 - .06, x1 + .06, y0 - .08, y1 + .04, z + .62, z + .72, IRON_LIT); p.box(x0 - .05, x1 + .05, y0 - .05, y1 + .03, z, z + .12, IRON)
        for i in range(5):
            x = x0 + (x1 - x0 - .1) * i / 4
            p.box(x, x + .1, y0, y0 + .1, z + .72, top - .4, IRON)
        p.box(x0, x1, y0 - .02, y0 + .12, top - .5, top - .34, IRON); p.box(x0 + .1, x1 - .1, y0 + .02, y0 + .08, 2.86, 2.92, IRON)
        for i in range(4):
            c = x0 + .52 + .925 * i
            q = circle(c, z + .32, .16, 12); p.wire([(a, y0 - .01, b) for a, b in q + q[:1]], .7)
    with S.part("light in the plant case", sun=0, line=.7) as p:
        p.box(x0 + .1, x1 - .1, y1 - .1, y1 - .04, z + .72, top - .4, "warm"); p.box(x0 + .06, x0 + .1, y0 + .12, y1 - .1, z + .72, top - .4, "warm_dark"); p.box(x1 - .1, x1 - .06, y0 + .12, y1 - .1, z + .72, top - .4, "warm_dark")
        p.box(x0 + .1, x1 - .1, y0 + .2, y1 - .1, z + .66, z + .78, "warm_deep"); p.box(x0 + .3, x1 - .3, y1 - .5, y1 - .3, top - .56, top - .46, "lamp")
    with S.part("orchids", sun=0, line=.7, cast=0) as p:
        for i, (x, h, m) in enumerate(((14.75, 1.15, 1), (15.5, .8, 0), (16.05, 1.35, 1), (16.75, .95, 0), (17.35, 1.2, 1))):
            b = z + .78
            p.lathe(x, y0 + .7, [(.10, b), (.17, b + .24), (.19, b + .24), (.19, b + .3)], "pot", 9)
            for s in (-1, 1):
                frond(p, x, b + .3, y0 + .62, 90 - s * 58, .62, .13, .5, (DEEP, DEEP), 3, .8)
            if m:
                q = smooth([(x, b + .3), (x + .06, b + h * .7), (x + .24, b + h)], 4)
                p.wire([(u, y0 + .56, v) for u, v in q], 1.0)
                for u, v in ((.24, h), (.14, h - .2), (.34, h - .12)):
                    c = (x + u, b + v)
                    p.mark([(c[0] + (.15 if k % 2 == 0 else .06) * math.cos(math.tau * k / 10 + .3), c[1] + (.15 if k % 2 == 0 else .06) * math.sin(math.tau * k / 10 + .3)) for k in range(10)], y0 + .5, RED)
    with S.part("roof of the plant case", floor=2) as p:
        p.box(14, 18, -0.74, 2.5, top - RIM, top, "deck_lip", top="fascia", bottom="deck_low"); p.box(14.03, 17.97, -.70, -.60, top - .36, top - RIM, IRON); p.box(14.03, 17.97, 2.3, 2.44, top - .36, top - RIM, IRON)
        for x in (14.05, 17.83):
            p.box(x, x + .12, -.6, 2.3, top - .34, top - RIM, IRON)
    with S.part("shine of the plant case", sun=0, line=0, floor=1) as p:
        lit_floor(p, 16, .2, 1.0, 2.9, 1.25)


def bars():
    """Where a floor has broken off and the way goes on beyond the gap: the same red bars at both edges, as in the other places. In the turned room
    both gaps lead down and not across, there are none there."""
    with S.part("bars at the gaps", when=1) as p:
        for x0, x1, z in ((44.90, 45.97, 16), (51.03, 52.10, 15), (46.03, 47.10, 7), (39.90, 40.97, 7)):
            p.stripes(x0, x1, z - .44, z - RIM - .02, F, RED, 3, .5)
        s, foot = 1.07 / 6, .42 - RIM                                      # and where the gallery begins, over the bough. It climbs there
        for x in (22.03 + 2 * i * s for i in range(3)):
            p.mark([(u, at(LEFT, u) - d) for u, d in ((x, .44), (x + s, .44), (x + s + .5 * foot, RIM + .02), (x + .5 * foot, RIM + .02))], F, RED)


def fern_basket():
    """High under the dome behind the gallery: ferns in an iron basket, and a lamp under it."""
    r = random.Random(31); x, y, z = 35.6, 3.9, 21.1
    with S.part("fern basket under the dome", when=1) as p:
        p.wire([(x, y, z + 1.35), (x, y, SPRING + high(x))], 1.8)
        for u, v in ((-.70, 0), (.70, 0), (0, -.70)):
            p.wire([(x, y, z + 1.35), (x + u, y + v, z + .56)], 1.0)
        p.lathe(x, y, [(.10, z - .06), (.30, z), (.60, z + .28), (.70, z + .56)], DEEP, 12); p.lathe(x, y, [(.72, z + .48), (.72, z + .60)], IRON, 12)
        p.lathe(x, y, [(.05, z - .22), (.17, z - .10), (.17, z - .04)], IRON, 8)
    with S.part("fern basket under the dome, glass", when=1, sun=0, line=.9) as p:
        p.mark(circle(x, z - .42, .25, 16), y - .05, "lamp")
    with S.part("fern basket under the dome, shine", when=1, sun=0, line=0) as p:
        for k in (.60, 1.05):
            p.mark(circle(x, z - .42, k, 24), y + .75, "palmhouse_halo")
    with S.part("ferns under the dome", when=1, line=.7, cast=0, **STILL) as p:
        for i in range(11):
            a = -36 + 25.2 * i
            frond(p, x + .42 * math.cos(math.radians(a)), z + .56, y - .74 - .02 * (i % 4), a, (1.20 if 0 < i < 10 else 1.0) * r.uniform(.9, 1.1), .20, .62, (LEAF, DEEP) if i % 2 else (DEEP, DEEP), 5)


def climber():
    """The west wall has not stayed bare: a climber goes up its inner side, a basket of ferns hangs before the glass. All of it behind her."""
    r = random.Random(23)
    with S.part("climber on the west wall", only="air") as p:
        p.tube(smooth([(12.30, 2.1, 5.3), (12.46, 1.95, 8.0), (12.28, 2.2, 11.0), (12.50, 1.95, 14.2), (12.28, 2.1, 17.6), (12.46, 2.0, 20.8), (12.32, 2.1, 23.6)], 3), .11, BARK, 6, r2=.05)
        p.tube(smooth([(12.55, 2.2, 5.3), (12.24, 1.9, 7.4), (12.52, 2.0, 10.0), (12.26, 1.85, 12.8), (12.45, 2.0, 15.4)], 3), .06, BARK, 5, r2=.03)
    with S.part("leaves of the climber", line=.7, cast=0, **STILL) as p:
        for top, n, k in ((10.5, 5, 0), (14.2, 4, 1), (22.9, 5, 0)):       # few masses, calm between them
            for i in range(n)[::-1]:                                       # they hang over each other like tiles, a hand apart: ink shows through what is nearer than .13
                heart(p, (12.78, 13.04)[(i + k) % 2] + r.uniform(-.06, .08), top - .60 * i + r.uniform(-.08, .08), .72 + .20 * i, (-103, -54)[(i + k) % 2] + r.uniform(-9, 9), 1.20 + r.uniform(-.16, .18),
                      (DEEP, DEEP) if i == n - 1 else (LIGHT, LEAF) if i == 1 else (LEAF, DEEP))
    x, y, z, arm = 13.25, 3.2, 17.5, 19.7
    with S.part("basket of ferns", only="air") as p:
        p.tube(bend([(12.0, y, arm), (x, y, arm), (x, y, arm - .3)], .2, 4), .05, IRON, 6); bracket(p, 12.02, y, arm - .03, .8, .9, .045)
        p.lathe(x, y, [(.20, z), (.44, z + .20), (.54, z + .50)], DEEP, 10); p.lathe(x, y, [(.56, z + .44), (.56, z + .54)], IRON, 10)
        for u, v in ((-.54, 0), (.54, 0), (0, -.54)):
            p.wire([(x, y, arm - .3), (x + u, y + v, z + .54)], 1.0)
    with S.part("ferns in the basket", line=.7, cast=0, **STILL) as p:
        for i in range(11):
            a = -34 + 24.8 * i
            frond(p, x + .34 * math.cos(math.radians(a)), z + .5, y - .56 - .02 * (i % 4), a, (1.02 if 1 < i < 7 or i < 2 else .86) * r.uniform(.9, 1.1), .18, .62, (LEAF, DEEP) if i % 2 else (DEEP, DEEP), 5)
    with S.part("lamp of the climber") as p, S.part("light of the climber", sun=0, line=0) as q:     # by night a fan of light stands behind it
        p.box(12.0, 13.15, 2.72, 3.08, 9.0, 9.1, IRON); flood(p, q, 12.8, 2.9, 9.1, 9.6, 1.25, .5)


# ================================================================== lamps and signs
def lamps():
    globe("lamp at the ramp", 8.4, 2.3, .35, 3.1, GROUND, halo=False); globe("lamp on the path", 1.2, 2.3, 0, 3.4, halo=False)
    globe("lamp behind the door", 12.9, 3.1, 1.1, 4.0, halo=False); globe("lamp at the root", 20.0, 3.3, 1.1, 2.9, halo=False); globe("lamp at the roots", 29.4, 3.1, 1.1, 2.9, halo=False); globe("lamp on the quay", 33.05, 2.0, at(GROUND, 33.05), 2.9, GROUND, pool=(2.6, 1.8), halo=False, lim=(29.5, 36.2, F, LANE))
    globe("lamp on the deck", 31.9, 2.9, 7, 2.7, lim=(31, 41, F, 9), lit=1); globe("lamp on the deck, right", 39.9, 2.9, 7, 2.7, lim=(31, 41, F, 9), lit=1); globe("lamp on the walk", 49.4, 2.2, 7, 2.7, lim=(46, 54, F, LANE))
    globe("lamp on the gallery", 24.2, 2.2, 14.55, 2.6, LEFT, lim=(22, 46, F, LANE)); globe("lamp on the gallery, 2", 31.4, 2.2, 16, 2.7, lim=(22, 46, F, LANE)); globe("lamp on the gallery, 3", 39.6, 2.2, 16, 2.7, lim=(22, 46, F, LANE), lit=1); globe("lamp at the hole", 45.5, 2.2, 16, 2.7, lim=(22, 46, F, LANE), lit=1)
    globe("lamp beyond the hole", 51.75, 2.2, 15, 2.7, RIGHT, lim=(51, 63, F, LANE), there=1); globe("lamp before the hole", 56.0, 2.2, 14.5, 2.7, RIGHT, lim=(51, 63, F, LANE), there=2)      # she runs towards the first one, past the other
    globe("lamp on the hill", 64.6, 5.6, 14, 4.2, pool=(3.2, 2.0))
    with S.part("rope along the bough") as p:                              # it shows the way
        xs = (29.9, 27.2, 24.5, 21.8, 19.3)
        for x in xs:
            z = at(BOUGH, x)
            p.box(x - .04, x + .04, .92, 1.0, z - .3, z + 1.05, IRON); p.lathe(x, .96, [(.07, z + 1.05), (.07, z + 1.16)], IRON, 7)
        for a, b in zip(xs, xs[1:]):
            sag(p, (a, .96, at(BOUGH, a) + 1.0), (b, .96, at(BOUGH, b) + 1.0), .22, 1.5, 8)
    # x, height, depth, and the room in which it shines: in the turned room the bough is closed and its lanterns are out
    lanterns = [(28.55, at(BOUGH, 28.55) + .78, .96, 1), (23.15, at(BOUGH, 23.15) + .78, .96, 1), (16.75, 13.7, 1.0, 1), (60.6, 10.6, 2.6, 0), (54.35, 9.15, 2.32, 1)]
    with S.part("lanterns", only="air") as p:
        for x, z, y, _ in lanterns:
            p.lathe(x, y, [(.16, z - .02), (.05, z + .12)], IRON, 8); p.lathe(x, y, [(.10, z - .5), (.13, z - .44)], IRON, 8)
        p.tube(bend([(15.7, 1.0, 14.6), (16.75, 1.0, 14.6), (16.75, 1.0, 13.8)], .3, 4), .05, IRON, 6)
        p.tube(bend([(62.95, 2.6, 11.5), (60.6, 2.6, 11.5), (60.6, 2.6, 10.7)], .3, 4), .05, IRON, 6); bracket(p, 62.97, 2.6, 11.46, -1.6, 1.3, .045)
        p.tube(bend([(53.8, 2.32, 8.1), (53.8, 2.32, 9.6), (54.35, 2.32, 9.6), (54.35, 2.32, 9.25)], .22, 4), .04, IRON, 6)      # at the end of the walk: there it goes on
    for name, when, some, mat in (("lanterns, glass", 0, 0, "lamp"), ("lanterns, glass in one room", 1, 1, "lamp"), ("lanterns, dark glass", 2, 1, "pane")):
        with S.part(name, sun=0, line=.8, when=when) as p:
            for x, z, y, lit in lanterns:
                if lit == some:
                    p.lathe(x, y, [(.12, z - .44), (.17, z - .3), (.17, z - .12), (.13, z - .02)], mat, 7)
    for when in (0, 1):
        with S.part("lanterns, shine" + (" in one room" if when else ""), sun=0, line=0, floor=1, when=when) as p:
            for x, z, y, lit in lanterns:
                for k in (.55, .95) if lit == when else ():
                    p.mark(circle(x, z - .22, k, 24), y + .24, "palmhouse_halo")
            if when:
                lit_floor(p, 28.5, .1, 0, 2.2, .95, BOUGH, (19, 31, -.86, 1.05)); lit_floor(p, 23.2, .1, 0, 2.2, .95, BOUGH, (19, 31, -.86, 1.05)); lit_floor(p, 17.4, .2, 11, 1.4, 1.5, lim=(16.2, 19, F, 1.9))
                lit_floor(p, 53.9, .4, 7, 1.7, 2.2, lim=(46, 54, F, LANE)); lit_floor(p, 54.6, .5, 3, 2.3, 1.7, lim=(54.15, 57, F, 7))      # the walk throws its shadow into the last one
                lit_floor(p, 60.6, 2.7, 5, 3.2, 3.9, lim=(57, 62.96, F, 7.3))
            else:
                lit_floor(p, 60.6, 2.7, 5, 1.75, 2.1, lim=(57, 62.96, F, 7.3))
    with S.part("cone of the lantern on the rocks", sun=0, line=0, when=1) as p:   # by night: it stands on the step she has to go to, and meets the wall of the hill
        x, y, z, end = 60.6, 2.7, 10.3, 62.96
        for w in (3.2, 1.75):
            k = (end - x - .12) / (w - .12)
            p.mark([(x - .12, z), (x + .12, z)] + ([(end, z - (z - 5.01) * k), (end, 5.01)] if k < 1 else [(x + w, 5.01)]) + [(x - w, 5.01)], y, "palmhouse_glow")
        reach = 3.9 * math.sqrt(1 - ((end - x) / 3.2) ** 2)
        q = [y - reach + 2 * reach * i / 14 for i in range(15)]
        q = [REAR_JAMB] + [u for u in q if u > REAR_JAMB]                  # before that the archway is open
        p.poly([(end, q[-1], 5.01), (end, q[0], 5.01)] + [(end, u, max(5.01, z - 5.3 / 3.2 * math.hypot(end - x, (u - y) * 3.2 / 3.9))) for u in q[:-1]], "hall_pool")
    lamp_over_the_water()


def lamp_over_the_water():
    """In the turned room the way goes down through the gap between the walk and the tree. A lamp hangs in it from the gallery above and lights the water."""
    x, y, z = 43.5, 1.0, 10.7
    with S.part("lamp over the water", when=2) as p:
        p.lathe(x, y, [(.56, z), (.50, z + .12), (.17, z + .40), (.08, z + .62)], IRON, 12); p.wire([(x, y, z + .62), (x, y, 15.5)], 2.0)
    with S.part("lamp over the water, glass", when=2, sun=0, line=.9) as p:
        p.mark([(x + .31 * math.cos(math.pi * (1 + i / 9)), z + .02 + .31 * math.sin(math.pi * (1 + i / 9))) for i in range(10)], y - .30, "lamp")
    with S.part("lamp over the water, shine", when=2, sun=0, line=0, floor=1) as p:
        for k in (.72, 1.25):
            p.mark(circle(x, z - .1, k, 24), y + .62, "palmhouse_halo")
        lit_floor(p, x, .25, WATER + .01, 2.45, 1.65)
    with S.part("cone of the lamp over the water", when=2, line=0, lift=0) as p:      # as light in a lift, and this place has none: so it stands still, and the pond mirrors it as light and not as a solid thing
        for w in (2.35, 1.3):
            p.mark([(x - .34, z - .06), (x + .34, z - .06), (x + w, WATER + .02), (x - w, WATER + .02)], y, "palmhouse_glow")


def finger(name, x, y, z, way, up="OUT", down="OUT", post=None):
    """A red finger post. way: 1 to the right, -1 to the left, for those who go up; a pair when it is another way for those who come down."""
    a, b = way if isinstance(way, tuple) else (way, way)
    w, h = 2.3, .66
    if post is not None:
        with S.part(name + ", post", when=0 if b else 1) as p:
            p.lathe(x, y + .34, [(.2, post), (.2, post + .1), (.07, post + .3), (.06, z + h + .25), (.12, z + h + .32), (.04, z + h + .48)], IRON, 8)
    for when, s, text in ((1, a, up), (2, b, down)):
        if not s:
            continue
        with S.part(f"{name}, {when}", when=when) as p:
            q = [(-w / 2, 0), (w / 2 - .34, 0), (w / 2 + .1, h / 2), (w / 2 - .34, h), (-w / 2, h), (-w / 2 + .16, h / 2)]
            p.extrude([(x + s * u, z + v) for u, v in q], "xz", y - .06, y + .03, RED)
            q = [(x + s * u * .95 + .0, z + h / 2 + (v - h / 2) * .80) for u, v in q]
            p.wire([(u, y - .068, v) for u, v in q + q[:1]], .5)
        with S.part(f"{name}, {when}, what", when=when, reads=1, line=0, sun=0, cast=0) as p:
            letters(p, text, [x], z + .15, .36, y - .06, "lantern_b", .17, .3)


def down(name, x, y, foot, z):
    """On through the water below: a lit box like the other signs of the way out, on a post. Only in the turned room."""
    w, h = 1.02, 2.0
    with S.part(name, when=2) as p:
        p.box(x - w, x + w, y, y + .20, z, z + h, "deck"); p.box(x - .06, x + .06, y + .20, y + .32, foot + .1, z + .5, IRON); p.lathe(x, y + .26, [(.20, foot), (.20, foot + .1), (.08, foot + .22)], IRON, 8)
    with S.part(name + ", light", when=2, sun=0) as p:
        p.mark(rounded(x - w + .10, x + w - .10, z + .10, z + h - .10, .08, 3), y, "vend_glow")
        runner(p, x + .80, z + .98, .74, y - .01, "hall_teal", -1)
        c = x - .40
        stroke(p, [(c, z + 1.76), (c, z + 1.12)], .19, y - .01, "hall_teal"); p.mark([(c - .38, z + 1.20), (c, z + .74), (c + .38, z + 1.20)], y - .01, "hall_teal")
        for d in (0, .20):
            stroke(p, [(x - .76 + 1.52 * i / 14, z + .50 - d + .055 * math.sin(i * math.pi / 3.5)) for i in range(15)], .09, y - .01, "hall_teal")


def shut(name, a, b, t=.5):
    """A chain across the way with a round plate on it: closed. She can walk through, it only tells. a, b: its two ends, x, y, the floor there and how high; the posts stand below them.
    Only in the turned room: there the bough and the far gallery lead back to where she came from."""
    ends = []
    with S.part(name, when=2) as p:
        for x, y, z, h in (a, b):
            p.lathe(x, y, [(.17, z), (.17, z + .07), (.05, z + .14), (.05, z + h), (.10, z + h + .02), (.10, z + h + .10), (.03, z + h + .16)], IRON, 7); ends.append((x, y, z + h - .05))
        sag(p, *ends, .30, 2.4, 10)
        c = Vector(ends[0]).lerp(Vector(ends[1]), t) - Vector((0, 0, .30 * 4 * t * (1 - t)))
        for u in (-.16, .16):
            p.wire([(c.x + u * 1.3, c.y, c.z + .03), (c.x + u, c.y, c.z - .06)], 1.2)
    with S.part(name + ", plate", when=2) as p:
        z = c.z - .40
        p.mark(circle(c.x, z, .44, 24), c.y - .02, "hall_cream"); p.mark(circle(c.x, z, .37, 24), c.y - .04, RED); p.mark(rect(c.x - .25, c.x + .25, z - .075, z + .075), c.y - .06, "hall_cream")


def way_out_at_the_quay():
    """Down at the water, in the picture as soon as she lands. Only in the turned room."""
    x, y, z, w = 35.35, 1.9, 1.15, 1.66
    with S.part("way out at the quay", when=2) as p:
        p.box(x - w, x + w, y, y + .22, z, z + 1.06, "deck")
        for u in (x - 1.25, x + 1.25):
            p.box(u - .06, u + .06, y + .05, y + .17, min(at(GROUND, u - .06), at(GROUND, u + .06)) - .05, z, "deck")
    with S.part("way out at the quay, light", when=2, sun=0) as p:
        p.mark(rounded(x - w + .09, x + w - .09, z + .09, z + .97, .06, 3), y, "vend_glow")
        runner(p, x + 1.48, z + .18, .72, y - .01, "hall_teal", -1); stroke(p, [(x - .66, z + .53), (x - 1.14, z + .53)], .13, y - .01, "hall_teal")
        p.mark([(x - 1.08, z + .80), (x - 1.50, z + .53), (x - 1.08, z + .26)], y - .01, "hall_teal")
    with S.part("way out at the quay, what", when=2, reads=1, line=.8, sun=0, cast=0) as p:
        letters(p, "OUT", [x + .07], z + .30, .46, y - .01, "hall_teal", .18, .24)


def way_out(name, x, y, z, up, s, when):
    """A lit sign that hangs under the wall one leaves by. s: 1 to the right."""
    with S.part(name, when=when) as p:
        p.box(x - 1.15, x + 1.15, y, y + .22, z, z + .92, "deck")
        for u in (x - .8, x + .8):
            p.box(u - .04, u + .04, y + .07, y + .15, z + .92, up, "deck")
    with S.part(name + ", light", when=when, sun=0) as p:
        p.mark(rounded(x - 1.07, x + 1.07, z + .08, z + .84, .06, 3), y, "vend_glow")
        runner(p, x - s * .80, z + .15, .62, y - .01, "hall_teal", s); stroke(p, [(x + s * .05, z + .46), (x + s * .56, z + .46)], .12, y - .01, "hall_teal")
        p.mark([(x + s * .52, z + .70), (x + s * .90, z + .46), (x + s * .52, z + .22)][::s], y - .01, "hall_teal")


def signs():
    way_out("way out", 58.5, .6, 16.75, 18.0, 1, 1); way_out("way out to the park", 11.5, .6, 3.95, 5.0, -1, 2)
    # In the turned room nothing red points anywhere: green leads down to the water and out, red says closed
    finger("sign on the rocks", 61.1, 1.9, 7.4, (-1, None), post=5); finger("sign in the fork", 18.45, 1.5, 13.5, (1, None), post=11)      # only where the way turns
    finger("sign on the gallery", 29.0, 2.7, 18.35, (1, None), post=15.75)
    down("down at the hole", 53.0, 2.75, 15, 17.0); down("down at the gap", 47.0, 1.95, 7, 8.8); way_out_at_the_quay()
    shut("the bough is closed", (31.45, -1.15, 7, 1.2), (29.45, 1.0, at(BOUGH, 29.45), 1.2), .62)
    shut("the far gallery is closed", (45.65, -1.15, 16, 1.2), (43.3, 2.1, 16, 1.2), .5)


# ================================================================== light
def flood(p, q, x, y, z, up, w, lean=0.0):
    """A lamp that shines up at the tree, by night only: its light has edges."""
    p.box(x - .22, x + .22, y - .16, y + .16, z, z + .1, IRON); p.extrude([(x - .16, z + .1), (x + .16, z + .1), (x + .26, z + .42), (x - .26, z + .42)], "xz", y - .2, y + .14, IRON)
    for k, m in ((1.0, 1.0), (.55, .86)):
        q.mark([(x - .2, z + .42), (x + .2, z + .42), (x + lean + w * k, z + up * m), (x + lean, z + up * m + .12 * w), (x + lean - w * k, z + up * m)], y + .1, "palmhouse_glow")


def light():
    with S.part("floodlights") as p, S.part("light of the floodlights", sun=0, line=0, when=1) as q, S.part("light of the floodlight on the quay", sun=0, line=0) as low:
        flood(p, q, 34.6, 3.0, 7, 9.5, 2.6, -1.0); flood(p, q, 37.0, 3.0, 7, 9.0, 2.6, 1.3); flood(p, low, 32.6, 3.1, 1.12, 5.4, 1.7, 1.6)
    with S.part("light on the ribs", sun=0, line=0) as p:                  # by night: from the foot of every second rib a fan of light goes up the glass
        for x in RIBS[0:8:2]:
            for w, h in ((1.25, 6.2), (.70, 4.4)):
                p.mark([(x - .22, 3.85), (x + .22, 3.85), (x + w, 3.85 + h), (x, 3.85 + h + .16 * w), (x - w, 3.85 + h)], GLASS - .32, "palmhouse_glow")
    with S.part("light through the hole", sun=0, line=0) as p:             # it falls the way she can fall
        for u, w, y in ((-.2, 3.0, 5.0), (3.5, .8, 5.2)):
            beam(p, 39.6 + u, w, y, WATER, 24.5, "palmhouse_ray")
        beam(p, 40.6, 1.4, 3.1, WATER, 24.5, "palmhouse_ray")
    with S.part("light in the entrance", sun=0, line=0) as p:
        for u, w in ((0, 1.6), (2.2, .5)):
            beam(p, 12.1 + u, w, 6.2, 1.1, 16.6, "palmhouse_ray", .42, 11.7, 20.0)


# ================================================================== the park
def park():
    r = random.Random(3)
    with S.part("balustrade") as p:
        a, b, y = -9, 6.9, 2.95; posts = (-6.4, -2.4, 3.9, 6.6)            # the third one stands clear of the thick wall at the end of the place; half inside it a ragged strip of it looked out
        p.box(a, b, y - .16, y + .16, .92, 1.08, "stone"); p.box(a, b, y - .14, y + .14, 0, .16, "stone")
        for x in posts:
            p.box(x - .24, x + .24, y - .22, y + .22, 0, 1.2, "stone"); p.box(x - .30, x + .30, y - .28, y + .28, 1.2, 1.32, "coping")
        x = -8.8
        while x < b - .3:
            if min(abs(x - q) for q in posts) > .34:
                p.mark([(x - .07, .16), (x + .07, .16), (x + .13, .36), (x + .05, .70), (x + .08, .92), (x - .08, .92), (x - .05, .70), (x - .13, .36)], y - .08, "stone")
            x += .52
    how = dict(cast=0, sun=0)
    with S.part("trees across the water", fog=.52, line=.45, **how) as p:
        p.mark([(-60, -6)] + crowns(r, [(-60, 9), (-30, 11), (-18, 7), (-9, 9.5), (-2, 5.5), (8, 6.5), (16, 9.0), (26, 6.4), (38, 8.6), (50, 6), (70, 9), (110, 8)], 1.7) + [(110, -6)], 38, "hill_tree")
    with S.part("trees in the park", fog=.34, line=.55, **how) as p:
        p.mark([(-50, -6)] + crowns(r, [(-50, 5), (-30, 7.0), (-20, 4.0), (-10, 1.6), (-4, 1.2), (6, 1.0), (13, 2.2), (18, 5.4), (24, 6.4), (30, 4.4), (40, 5.0), (48, 7), (70, 7)], 1.15) + [(70, -6)], 27, "hill_tree")
    with S.part("small palm house", fog=.36, line=.5, **how) as p:         # its little sister on the other bank
        x, y, z = 3.4, 33.0, 0.6
        p.box(x - 9, x + 9, y - 3, y + 3, -2, z + 1.2, "wall"); p.lathe(x, y, [(4.6, z + 1.2), (4.6, z + 5.0)], "tower_b", 18); p.lathe(x, y, [(4.9, z + 5.0), (4.9, z + 5.4)], "navy", 18)
        dome = [(4.6 * math.cos(math.pi / 2 * i / 7), z + 5.4 + 4.2 * math.sin(math.pi / 2 * i / 7)) for i in range(0, 7, 2)] + [(.7, z + 9.6)]
        p.lathe(x, y, dome, "tower_b", 18); p.lathe(x, y, [(.8, z + 9.5), (.8, z + 10.6), (1.0, z + 10.6), (.1, z + 11.8)], "navy", 8)
        for i in range(9):
            a = math.pi * (1 + (i + .5) / 9)
            p.wire([(x + 4.63 * math.cos(a), y + 4.63 * math.sin(a), z + 1.2), (x + 4.63 * math.cos(a), y + 4.63 * math.sin(a), z + 5.0)] + [(x + 1.01 * q * math.cos(a), y + 1.01 * q * math.sin(a), h) for q, h in dome], 1.4)
        for s in (-1, 1):
            a, b = sorted((x + s * 4.4, x + s * 9))
            p.extrude([(a, z + 1.2), (b, z + 1.2), (b, z + 3.4), (a, z + 3.4)], "xz", y - 2.4, y + 2, "tower_b"); p.box(a, b, y - 2.6, y + 2, z + 3.4, z + 3.7, "navy")
            for i in range(1, 6):
                p.wire([(a + (b - a) * i / 6, y - 2.41, z + 1.2), (a + (b - a) * i / 6, y - 2.41, z + 3.4)], 1.2)


def name_board():
    """What this place is called: iron letters on the wall over the door."""
    x, y, z = 8.75, F + .5, 6.0
    with S.part("name board") as p:
        p.box(x - 2.15, x + 2.15, y, y + .16, z, z + 1.7, IRON); p.box(x - 2.25, x + 2.25, y - .05, y + .2, z + 1.7, z + 1.82, IRON_LIT); p.box(x - 2.25, x + 2.25, y - .05, y + .2, z - .12, z, IRON_LIT)
        q = rounded(x - 2.03, x + 2.03, z + .1, z + 1.6, .1, 2); p.wire([(a, y - .01, b) for a, b in q + q[:1]], .6)
        for h in (z + .3, z + 1.4):
            p.box(x + 2.1, 11.2, y + .05, y + .13, h - .05, h + .05, IRON)
        p.tube([(x - 1.9, y + .08, z + 1.8), (11.1, y + .08, z + 3.6)], .045, IRON, 5)
    with S.part("name", reads=1) as p:
        for i, c in enumerate("パーム"):
            for t in KANA[c]:
                k = 1.08
                if t[0] == t[-1]:                                            # the ring of the letter "pa": a true ring, a stroke would fill it
                    ro, ri = (circle(x - 1.28 + .36 * k, z + .31 + .91 * k, r, 16) for r in (.19, .10))
                    for j in range(16):
                        p.mark([ro[j - 1], ro[j], ri[j], ri[j - 1]], y, "neon_c")
                    continue
                q = [(x + (i - 1) * 1.28 + (u - .5) * k, z + .31 + v * k) for u, v in t] if c != "ー" else [(x - .46, z + .84), (x + .46, z + .84)]
                stroke(p, q, .14, y, "neon_c")


# ================================================================== the wall of the hill, and the room in it
# In the foot of the hill, level with the third rock, lies the room in which the gardeners raised their plants (columns 63 to 69 of the grid). Its
# archway in the pale wall has lost its front corner, and a climber has grown over the hole. From the front one sees nothing but the hill: all that
# stands before the room is a cover (cover=1) and goes away while she is in there. The pale rim of its floor and the room itself are always there.
MOUTH, INNER, COLD, CEIL, REAR = 63.0, 69.55, 5.0, 9.0, 4.2                 # where one goes in, its far end (just before the thick wall on the joint of two rooms), its floor, its ceiling, how deep it is
FRONT, STREET = F + .2, 13.2                                               # the face of the hill, and what the street lies on
PIERS, ARCHES = ((63, 64), (68.2, 70.3), (74.5, 75.5), (79.7, 80.7)), (64.0, 70.3, 75.5)      # the second pier is broad: the end of the room is behind it
RING = (.50, 7.10, 1.45)                                                   # its archway: the middle and the radius, y and height
MOON = (65.55, 7.32, 1.14)                                                 # its round window: x, height, radius


def wall_of_the_hill():
    """Dark and quiet: blind arches on the living rock."""
    y, low, band = FRONT, -2, STREET - .5
    with S.part("wall of the hill", only="air") as p:
        c, h, r = RING
        ring = [(c + r * math.cos(math.radians(a)), h + r * math.sin(math.radians(a))) for a in range(0, 125, 12)]
        gap = [(REAR_JAMB, COLD), *ring, (-.52, 8.52), (-.66, 8.26), (-1.02, 8.40), (y, 8.86)]      # the front of the arch has come down
        side = [(9, low), (9, STREET), (y, STREET)] + gap[::-1] + [(REAR_JAMB, low)]
        p.extrude(side, "yz", MOUTH, MOUTH + .45, "hall_wall", sides=["", "", ""] + ["hall_wall"] * (len(gap) - 1) + ["", ""])
        p.poly([(MOUTH, REAR_JAMB, low), (MOUTH, .5, low), (MOUTH, .5, COLD - .02), (MOUTH, REAR_JAMB, COLD - .02)], "under")
        p.poly([(MOUTH, .5, low), (MOUTH, y, low), (MOUTH, y, COLD - .62), (MOUTH, .5, COLD - .62)], "under")      # nearer than she is it ends under the floors: floors are drawn behind her, and it would lie over their rim
        u = MOUTH - .012
        for i, z in enumerate((5.9, 7.0, 8.1, 10.6, 11.7)):                # courses of stone
            p.wire([(u, y if z > 9 else REAR_JAMB + .36 if z < 7.2 else 1.95, z), (u, 8.4, z)], .45)
            for v in ((.4, 3.0, 5.6) if i % 2 else (1.7, 4.3, 6.9)):
                if z > 9 or v > 2.2:
                    p.wire([(u, v, z), (u, v, z + (1.1 if z != 8.1 else 1.3))], .4)
        out = [(c + (r + .36) * math.cos(math.radians(a)), h + (r + .36) * math.sin(math.radians(a))) for a in range(0, 119, 12)]
        p.wire([(u, REAR_JAMB + .36, COLD)] + [(u, a, b) for a, b in out], .55)
        for (a, b), (d, e) in list(zip(ring, out))[1::2]:
            p.wire([(u, a, b), (u, d, e)], .5)
        for z in (5.62, 6.36):
            p.wire([(u, REAR_JAMB, z), (u, REAR_JAMB + .36, z)], .5)
        p.box(MOUTH, 80, y - .12, 1.5, band, STREET, "under", left="hall_wall", skip="tk")
        for a, b in PIERS:
            p.box(a, b, y, 1.5, 9.4 if a < 70 else low, band, "under", skip="tkbl" if a == MOUTH else "tkb"); p.box(a - .02, b + .12, y - .12, 1.5, 9.4, 9.7, "under", left="hall_wall" if a == MOUTH else "under", skip="k")
            for h in (10.7, 11.7) if a < 70 else (7.4, 8.4, 10.7, 11.7):
                p.wire([(a, y - .005, h), (b, y - .005, h)], .4)
        for a in ARCHES:
            c, rr = a + 2.1, 2.1
            arch = [(c - rr * math.cos(math.pi * i / 12), 9.7 + rr * math.sin(math.pi * i / 12)) for i in range(13)]
            p.extrude([(a, band)] + arch + [(a + 4.2, band)], "xz", y + .25, 1.5, "under", back=False)
            for k in (.0, .42):
                p.wire([(c - (rr + k) * math.cos(math.pi * i / 12), y + .24, 9.7 + (rr + k) * math.sin(math.pi * i / 12)) for i in range(13) if 9.7 + (rr + k) * math.sin(math.pi * i / 12) < band], .5)
            for h in (7.0, 8.0, 10.0, 11.0) if a > 70 else (10.0, 11.0):
                p.wire([(a, 1.49, h), (a + 4.2, 1.49, h)], .3)
            p.mark(rect(a, a + 4.2, low if a > 70 else 9.6, band), 1.5, "under", 0)
        p.box(70.3, 80, y + .06, 1.5, CEIL, 9.7, "under", skip="klr")      # from pier to pier lies a beam of stone, and one of them is the lintel of the room
        q = [(MOUTH + .02, CEIL), (70.3, CEIL), (70.3, 9.4), (68.2, 9.4), (68.2, 9.7), (64, 9.7), (64, 9.4), (MOUTH + .02, 9.4)]
        p.extrude(q, "xz", y + .06, y + .55, "under", back=False, sides=["under", "", "", "", "under", "", "", ""])
        p.mark(rect(MOUTH, 70.3, low, COLD - .58), -.40, "under", 0); p.mark(rect(INNER, 70.3, COLD - .6, CEIL), -.96, "under", 0)      # under the floor of the room, and beside it
    with S.part("living rock under the hill", only="air") as p:
        crag(p, 70.3, 80, low, lambda u: 6.0 + 1.1 * math.sin(u * 1.3) * math.sin(u * .47 + 1), F + .32, deep=.9, wide=1.9, high_=2.0, seed=31, y1=2.2, mat="under")


REAR_JAMB = RING[0] + RING[2]


def hill_before_the_room():
    """The cover: the hill as it looks from outside. Its corner beside the archway is broken, there one sees into the dark. The rim of the floor goes on into it."""
    y, low = FRONT, -2
    with S.part("hill before the room", cover=1) as p, S.part("foot of the rock before the room", only="air") as foot:
        torn = [(64.0, COLD - .62), (64.0, COLD), (63.90, 5.66), (63.70, 5.90), (63.66, 6.72), (63.46, 6.94), (63.42, 7.72), (63.20, 7.96), (63.23, 8.52), (MOUTH, 8.86)]      # it broke along the courses of the stones
        q = [(MOUTH, low), (64, low), (64, 9.4), (MOUTH, 9.4)] + torn[::-1] + [(MOUTH, COLD - .62)]
        p.extrude(q, "xz", y, y + .42, "under", back=False, sides=["", "", "", ""] + ["hall_wall"] * (len(torn) - 1) + ["", ""])
        for h, a in ((7.4, 63.45), (8.4, 63.23)):
            p.wire([(a, y - .005, h), (64, y - .005, h)], .4)
        p.mark(rect(64, 68.2, 3.6, CEIL + .1), -.90, "under", 0)           # under the beam the arch is walled up: this wall hides the room
        for h in (7.0, 8.0):
            p.wire([(64, -.91, h), (68.2, -.91, h)], .3)
        for u, h in ((65.3, 8.0), (67.0, 8.0), (66.1, 7.0), (67.6, 7.0)):
            p.wire([(u, -.91, h), (u, -.91, h + 1.0)], .3)
        p.box(68.2, 70.3, y, -.9, low, 9.4, "under", skip="tkbr")
        for h in (7.4, 8.4):
            p.wire([(68.2, y - .005, h), (70.3, y - .005, h)], .4)
        for q, x, base, top, y0, deep, wide, seed in ((p, 64.0, 3.5, lambda u: 5.75 + .75 * math.sin(.95 * (u - 63.7)) ** 2, -1.60, .42, 1.75, 41), (foot, 63.98, low, lambda u: 4.12 + .20 * math.sin(2.3 * u), -2.05, .46, 1.45, 44)):
            crag(q, x, 70.15, base, top, y0, deep=deep, wide=wide, high_=9, seed=seed, y1=-.89, mat="under")      # rock like that beside it, in few tall faces,
            near = y0 + random.Random(seed).uniform(0, .25) * deep                                             # and its side beside the hole
            q.poly([(x, -.89, base), (x, near - .12 * deep, base), (x, near, top(x)), (x, -.89, top(x))], "under")
    x0, x1, y1 = MOUTH + .30, 67.9, REAR_JAMB + .02                        # a box of dark behind the hole: what goes in stands before its back wall, and only the broken edge of the hill cuts it off
    with S.part("dark in the archway", cover=1, cast=0, line=0) as p:      # only the shade of this colour is dark at every hour, its light is not. So see to it that no sun gets in, whichever way round
        p.mark(rect(x0, x1, COLD - .1, CEIL), y1, "lab_deep", 0)
        p.poly([(x0, y1, CEIL - .3), (x1, y1, CEIL - .3), (x1, y + .2, CEIL - .3), (x0, y + .2, CEIL - .3)], "lab_deep")
    z = COLD + .014                                                        # two steps from the light into the dark, along the way the sun falls
    with S.part("shade on the floor of the archway", cover=1, sun=0, line=0, floor=1) as p:
        p.poly([(63.66, y + .18, z), (64.2, y + .18, z), (64.2, y1, z), (63.10, y1, z)], "unit_dark")
    with S.part("dark on the floor of the archway", cover=1, cast=0, line=0, floor=1) as p:
        p.poly([(63.92, y + .18, z + .006), (x1, y + .18, z + .006), (x1, y1, z + .006), (63.34, y1, z + .006)], "lab_deep")
    with S.part("keeps the sun out of the archway", cover=1, line=0, draw=0) as p:
        p.mark(rect(x0 - .2, x1 + .2, COLD - .1, CEIL + .1), y1 - .06, "lab_deep", 0)
        p.poly([(63.84, y + .10, z + .07), (x1 + .2, y + .10, z + .07), (x1 + .2, y1, z + .07), (63.26, y1, z + .07)], "lab_deep")


# ================================================================== the room
def shone(x, z, down=COLD):
    """Where the light that comes in through the window at this spot meets the floor."""
    k = z - down
    return x + .50 * k, REAR - 1.42 * k


def gardeners_room():
    wall, x0, z0, z1, y = "rail_wall", MOUTH + .4, COLD, CEIL, REAR
    cx, cz, cr = MOON
    inside = dict(sun=0, only="air")
    with S.part("floor of the gardeners' room", floor=1, **inside) as p:     # it goes on from the rock before it, in one piece with the pale rim of that
        front = [(62.98, -1.38), (63.5, -1.33), (64.0, -1.275), (64.06, -1.04), (64.7, -.98), (65.6, -.95), (66.7, -.97), (68.1, -.95), (INNER + .02, -.95)]
        A, B, C = (p.pts([(a, b + d, z0 - h) for a, b in front]) for d, h in ((0, .60), (0, RIM), (RIM, 0)))
        for i in range(len(front) - 1):
            p.face((A[i], A[i + 1], B[i + 1], B[i]), ROCK); p.face((B[i], B[i + 1], C[i + 1], C[i]), "palmhouse_rock_lip")
        p.face((*C, *p.pts([(INNER + .02, REAR, z0), (62.98, REAR, z0)])), "stone")
        p.wire([(MOUTH + .45, -1.18, z0 + .004), (MOUTH + .45, REAR_JAMB, z0 + .004)], .5)      # the sill of the archway, as thick as the wall
        for i, v in enumerate((.12, 1.34, 2.66)):                          # flagstones
            p.wire([(MOUTH + .45, v, z0 + .004), (INNER, v, z0 + .004)], .4)
        for i, (a, b) in enumerate(((-.94, .12), (.12, 1.34), (1.34, 2.66), (2.66, REAR))):
            for u in ((64.9, 66.5, 68.6) if i % 2 else (65.7, 67.3, 68.8)):
                p.wire([(u, a + (.10 if i == 0 else .02), z0 + .004), (u, b, z0 + .004)], .4)
    with S.part("walls of the gardeners' room", **inside) as p:
        p.extrude([rect(x0, INNER, z0, z1), circle(cx, cz, cr, 32)], "xz", y, y + .36, wall, side="stone", back=False, sides=[""] * 4)
        p.poly([(INNER, y, z0), (INNER, -.95, z0), (INNER, -.95, z1), (INNER, y, z1)], wall)
        p.poly([(x0, y, z1), (INNER, y, z1), (INNER, -.8, z1), (x0, -.8, z1)], "wood_dark")
        h = 6.22                                                           # below it is painted, against the damp
        p.mark(rect(x0, INNER, z0, h), y, "hall_teal"); p.poly([(INNER - .012, y, z0), (INNER - .012, -.95, z0), (INNER - .012, -.95, h), (INNER - .012, y, h)], "hall_teal")
        for q in ([(63.9, 5.0), (64.0, 5.34), (64.5, 5.22), (64.62, 5.0)], [(67.5, 5.0), (67.62, 5.24), (68.0, 5.40), (68.5, 5.20), (68.62, 5.0)], [(68.9, 6.22), (69.02, 5.96), (69.4, 6.04), (69.5, 6.22)]):
            p.mark(q, y - .006, wall)                                      # there it has come off
        p.box(x0, INNER, y - .06, y, h, h + .10, "wood", skip="klrb"); p.box(INNER - .06, INNER, -.95, y, h, h + .10, "wood", skip="rkb")
        for u in (64.9, 66.85, 68.8):                                      # beams
            p.box(u, u + .24, -.78, y, z1 - .26, z1, "wood_dark", skip="tk")
    with S.part("shade in the gardeners' room", line=0, **inside, cast=0) as p:
        p.mark([(x0, 8.62), (x0, z1), (INNER, z1), (INNER, 8.30)], y, "hall_shade", .02)
        k = INNER - .02
        p.poly([(k, y, 8.30), (k, 2.3, 7.7), (k, .4, 5.9), (k, -.5, z0), (k, -.95, z0), (k, -.95, z1), (k, y, z1)], "hall_shade")
    with S.part("round window", **inside) as p:
        p.extrude([circle(cx, cz, cr + .22, 32), circle(cx, cz, cr, 32)], "xz", y - .07, y, "stone", back=False)
        p.extrude([circle(cx, cz, cr, 32), circle(cx, cz, cr - .09, 32)], "xz", y + .14, y + .24, IRON, back=False)
        foot = (cx, cz - cr + .06)                                         # its bars are cast as a leaf of a fan palm
        for a in (28, 52, 74, 90, 106, 128, 152):
            d = math.radians(a); k = 2 * (cr - .06) * math.sin(d)
            p.tube([(foot[0] + .30 * math.cos(d), y + .19, foot[1] + .30 * math.sin(d)), (foot[0] + k * math.cos(d), y + .19, foot[1] + k * math.sin(d))], .026, IRON, 5)
        p.tube([(foot[0] + .32 * math.cos(math.pi * i / 8), y + .19, foot[1] + .32 * math.sin(math.pi * i / 8)) for i in range(9)], .034, IRON, 5)
    with S.part("light court behind the window", line=.7, **inside) as p:  # a shaft up to the street, where the lamp of the hill stands
        d = REAR + 2.0
        p.mark(rect(63.6, 68.4, 4.0, 10.8), d, "palmhouse_court"); p.mark([(63.6, 4.0), (64.3, 4.0), (66.3, 10.8), (63.6, 10.8)], d - .02, "palmhouse_court_low")
        for i, (u, z, a, k) in enumerate(((66.75, 8.72, -112, .80), (66.30, 8.50, -78, .70), (65.95, 8.86, -122, .74), (66.95, 8.12, -96, .62), (64.70, 8.75, -64, .66))):
            heart(p, u, z, d - .5 - .14 * i, a, k, (DEEP, DEEP) if i % 2 else (LEAF, DEEP))
        fern(p, 64.9, d - .6, 5.86, .95, 6, (LEAF, DEEP))
    with S.part("light through the round window", line=0, **inside, cast=0, floor=1) as p:
        up = lambda q, z: q if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) > 0 else q[::-1]
        for lo, hi in ((29, 50), (54, 72), (76, 88), (92, 104), (108, 126), (130, 151)):      # what the bars leave of it
            k = lambda a, s: (foot[0] + s * math.cos(math.radians(a)), foot[1] + s * math.sin(math.radians(a)))
            rim = [k(lo + (hi - lo) * i / 4, 2 * (cr - .10) * math.sin(math.radians(lo + (hi - lo) * i / 4))) for i in range(5)]
            q = cut([shone(*c) for c in (k(lo, .36), *rim, k(hi, .36))], 60, INNER - .02, -.84, REAR)
            if len(q) > 2:
                for m in ("hall_sun", "hall_pool"):
                    p.poly([(a, b, z0 + .012) for a, b in up(q, 0)], m)
    with S.part("shaft of light in the gardeners' room", line=0, **inside, cast=0) as p:
        edge_ = [(cx + (cr - .1) * math.cos(math.radians(a)), cz + (cr - .1) * math.sin(math.radians(a))) for a in (112, -36)]
        for (a, b), (c, d) in zip(edge_, edge_[1:]):
            (u, v), (w, h_) = shone(a, b), shone(c, d)
            q = [(a, y - .1, b), (c, y - .1, d), (w, h_, z0 + .02), (u, v, z0 + .02)]
            p.poly(q, "palmhouse_ray"); p.poly(q[::-1], "palmhouse_ray")
    potting_table(); nest(); sacks()


def potting_table():
    x0, x1, y0, y1, z = 64.20, 66.80, 2.92, 3.98, 6.0
    inside = dict(sun=0, only="air")
    with S.part("potting table", **inside) as p:
        p.box(x0, x1, y0, y1, z - .11, z, "wood", skip="k"); p.box(x0 + .08, x1 - .08, y0 + .06, y0 + .12, z - .30, z - .11, "wood_dark", skip="k")
        for x in (x0 + .10, x1 - .22):
            for y in (y0 + .05, y1 - .16):
                p.box(x, x + .12, y, y + .12, COLD, z - .11, "wood_dark", skip="tkb")
        p.box(x0 + .12, x1 - .12, y0 + .12, y1 - .1, COLD + .26, COLD + .32, "wood", skip="k")
    with S.part("things on the potting table", line=.9, **inside) as p:
        x, y = 64.72, 3.30                                                 # the watering can
        p.lathe(x, y, [(.21, z), (.21, z + .30), (.17, z + .36)], "store_brass", 14)
        p.tube([(x + .16, y - .02, z + .08), (x + .40, y - .02, z + .22), (x + .56, y - .02, z + .42)], .035, "store_brass", 7, r2=.026)
        p.cyl((x + .53, y - .02, z + .40), (x + .60, y - .02, z + .48), .035, "store_brass", 8, r2=.085)
        p.tube(smooth([(x + .12, y, z + .34), (x + .05, y, z + .60), (x - .20, y, z + .58), (x - .30, y, z + .32), (x - .20, y, z + .10)], 3), .024, "store_brass", 6)
        for i, u in enumerate((66.10, 66.46)):                             # young plants
            p.lathe(u, 3.26 + .16 * i, [(.10, z), (.145, z + .22), (.16, z + .22), (.16, z + .27)], "pot", 16)
            for a in ((62, 118) if i else (50, 95, 135)):
                frond(p, u, z + .27, 3.10 + .16 * i, a, .34, .085, .35, (LEAF, DEEP), 3, .8)
        for i, (u, k) in enumerate(((64.62, 1.0), (65.06, .9), (65.95, 1.05), (66.32, .92))):      # pots under it, one in the other
            for h in range(3 - i % 2):
                q = COLD + .32 + .09 * h * k
                p.lathe(u, 3.42, [(.13 * k, q), (.185 * k, q + .26 * k), (.205 * k, q + .26 * k), (.205 * k, q + .32 * k)], "pot", 16)
    with S.part("orchid at the window", line=.9, **inside) as p:           # what one looks at
        x, y = 65.52, 3.30
        p.lathe(x, y, [(.13, z), (.20, z + .26), (.225, z + .26), (.225, z + .34)], "hall_cream", 16)
        orchid(p, x, z + .32, y - .12, .98, 12)


def nest():
    """The white bird lives here: an old basket for ferns under a beam, lined with twigs. It sits in it at x 68.62, height 7.52: right of the longest weapon, its long tail just clears the end wall, and she stands under it at her tallest."""
    x, y, z = 68.62, .02, 7.24
    inside = dict(sun=0, only="air")
    with S.part("nest in the basket", **inside) as p:
        p.wire([(x, y, 8.90), (x, y, 8.38)], 1.6)
        for a in (-.36, .36):
            p.wire([(x, y, 8.38), (x + a, y, z + .30)], 1.0)
        p.lathe(x, y, [(.10, z), (.27, z + .08), (.37, z + .28)], "wood_dark", 16); p.lathe(x, y, [(.39, z + .26), (.39, z + .33)], IRON, 16)
        r = random.Random(3)
        for i in range(9):
            u = x - .34 + .08 * i; a = r.uniform(-.20, .20)
            p.wire([(u - .13, y - .40, z + .33 + r.uniform(-.03, .04) - a * .3), (u + .13, y - .40, z + .35 + r.uniform(-.03, .04) + a * .3)], .8)


def sacks():
    """Earth for the pots, piled up against the end wall: as far as this one gets. Beside it a pile of old pots."""
    inside = dict(sun=0, only="air")
    mat = "hall_cream"
    FINE = 48                                                              # so many corners round a sack: shade falls on whole faces
    with S.part("sacks of earth", **inside) as p:
        def sack(x, y, z, long, wide, high):
            """It lies along the wall and has sunk a little; its round end with the seam looks at the viewer."""
            def ring(k):
                out = []
                for i in range(FINE):
                    a = math.tau * i / FINE
                    c, d = math.cos(a), math.sin(a)
                    out.append((x + wide * .5 * (1 + k * math.copysign(abs(c) ** .74, c)), z + high * (.46 + .5 * k * math.copysign(abs(d) ** .80, d))))
                return out
            def end(k):
                return .30 * (1 - math.sqrt(max(0, 1 - k ** 2.4)))              # how far back the round end lies, so far from its middle
            ks = (.12, .36, .56, .73, .87, .96, 1.0)
            rings = [p.pts([(a, y + d, max(b, z)) for a, b in ring(k)]) for k, d in [(k, end(k)) for k in ks] + [(k, long - end(k)) for k in ks[::-1]]]
            for A, B in zip(rings, rings[1:]):
                for i in range(FINE):
                    j = (i + 1) % FINE
                    p.face((A[j], A[i], B[i], B[j]), mat, True)
            p.face(rings[0], mat); p.face(rings[-1][::-1], mat)
            h = z + high * .46
            p.wire([(x + wide * (.5 + .5 * k), y + end(abs(k)) - .01, h) for k in (-.86, -.6, -.3, 0, .3, .6, .86)], .7)
            for k in (-.66, -.40, -.13, .13, .40, .66):
                p.wire([(x + wide * (.5 + .5 * k), y + end(abs(k)) - .01, h - .035), (x + wide * (.5 + .5 * k), y + end(abs(k)) - .01, h + .035)], .6)
        for x, y, z, long in ((68.94, -.50, COLD, 1.05), (68.96, .62, COLD, 1.05), (68.95, -.12, COLD + .40, 1.05), (68.97, .16, COLD + .80, .95)):
            sack(x, y, z, long, .60, .42)
    with S.part("pots by the end wall", line=.9, **inside) as p:
        for u, v, n, k in ((69.16, 2.05, 5, 1.15), (68.70, 2.42, 3, 1.0)):
            for h in range(n):
                q = COLD + .11 * h * k
                p.lathe(u, v, [(.14 * k, q), (.20 * k, q + .28 * k), (.225 * k, q + .28 * k), (.225 * k, q + .35 * k)], "pot", 16)


# ================================================================== the climber that hides it
def climber_over_the_mouth():
    def within(q, x, z):
        """Is this point inside of that outline?"""
        odd = False
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
            if (b > z) != (d > z) and x < a + (c - a) * (z - b) / (d - b):
                odd = not odd
        return odd

    def curtain(p, near, leaves, shoots=(), step=.19):
        """Few and big leaves that hang over each other like tiles, the upper before the lower. leaves: x and height of the stalk, where the tip points, size, colours; from the top down.
        Each lies a step behind all those it goes under: ink shows through what is nearer than .13. shoots: what they hang on, behind all of them."""
        done = []
        for x, z, a, k, mats in leaves:
            q = turned([(u, v) for u, v in HEART] + [(u, -v) for u, v in HEART[-2:0:-1]], x, z, a, k)
            mids = [((u + x + k * .4 * math.cos(math.radians(a))) / 2, (v + z + k * .4 * math.sin(math.radians(a))) / 2) for u, v in q]
            deep = max([1 + d for o, m, d in done if any(within(o, *c) for c in q + mids) or any(within(q, *c) for c in o + m)], default=0)
            done.append((q, mids, deep))
            flip = 1 if math.cos(math.radians(a)) >= 0 else -1
            for side, mat in ((1, mats[0]), (-1, mats[1])):
                p.mark(turned([(u, v * side * flip) for u, v in HEART], x, z, a, k), near + step * deep, mat, 0.0)
        far = near + step * (1 + max(d for _, _, d in done))
        for way in shoots:
            p.tube(smooth([(x, far + .04, z) for x, z in way], 3), .035, BARK, 5, r2=.016)
        return far
    A, B, C = (LEAF, DEEP), (DEEP, DEEP), (LIGHT, LEAF)
    with S.part("stem of the climber on the hill", only="air") as p:       # it comes down the corner from the street
        limb(p, [(63.10, -1.46, 13.3, .10), (62.94, -1.50, 12.2, .11), (63.12, -1.52, 11.0, .12), (62.96, -1.54, 9.9, .13), (63.20, -1.54, 9.2, .10), (63.5, -1.5, 8.9, .05)], n=7, steps=3)
        limb(p, [(63.02, -1.50, 10.6, .09), (62.72, -1.0, 9.9, .08), (62.72, -.2, 9.3, .06), (62.80, .8, 8.9, .04)], n=6, steps=3)
    how = dict(line=.8, cast=0, sun=0, only="air")
    with S.part("climber on the hill", **how) as p:                        # what hangs before the pale wall, and round the stem over the hole: all of it stays. The upper bunch lies clear before the leaves at the hole, or ink shows through
        curtain(p, .10, ((62.86, 9.45, -104, .92, A), (62.60, 8.75, -100, .90, B), (62.98, 8.55, -84, .92, A), (62.66, 7.95, -98, .88, A), (62.96, 7.55, -86, .84, B), (62.68, 7.10, -96, .74, B)), (((62.74, 9.4), (62.84, 8.4), (62.74, 7.0)),))
        curtain(p, -3.05, ((63.06, 10.75, -72, .92, B), (62.70, 10.10, -114, .98, A), (63.42, 10.15, -58, 1.0, A), (62.98, 9.70, -96, 1.12, C)))
    with S.part("climber before the archway", line=.8, cast=0, sun=0, cover=1) as p:      # and what hangs before the hole itself: she walks through it. Below it stays open as high as she is
        curtain(p, -2.32, ((63.72, 9.45, -76, 1.18, B), (64.30, 9.25, -58, 1.10, A), (63.16, 8.95, -98, 1.16, A), (63.78, 8.60, -84, 1.24, A), (64.46, 8.35, -66, 1.10, B), (63.30, 7.95, -94, 1.12, B),
                           (64.02, 7.65, -80, 1.20, C), (64.62, 7.35, -64, .98, A), (63.62, 7.25, -92, .98, A), (64.26, 6.70, -76, 1.04, B)),
                ((( 63.3, 9.2), (63.36, 8.4), (63.42, 7.6), (63.6, 7.1)), ((63.9, 9.3), (64.05, 8.2), (64.1, 7.2), (64.3, 6.5))))
    with S.part("fern at the archway", line=.75, sun=0, cast=0, only="air") as p:
        fern(p, 62.55, 1.35, COLD, .62, 6)


# ================================================================== the hill and its street
def hill():
    z = 14
    with S.part("street on the hill", floor=1) as p:
        p.ground(piece(RIGHT, 63, 80), F, 6.4, deep=0.82, top="asphalt", side="edge", smooth=True)
        p.chips(63.6, 78, z - RIM, F, "edge", 0.7)
        red_line(p, [(63, z), (80, z)], 0.40, 0.17)
        for x in (65.0, 68.6, 72.2):
            p.poly([(x, 3.1, z + .005), (x + 2.0, 3.1, z + .005), (x + 2.0, 3.28, z + .005), (x, 3.28, z + .005)], "street_line")
    with S.part("kerb of the street") as p:
        p.box(63.0, 80, 6.4, 6.65, z - 0.3, z + 0.16, "coping"); p.box(63.0, 80, 6.65, 9.0, z - 0.3, z + 0.13, "stone")
    wall_of_the_hill()
    y = 9.0
    with S.part("houses on the hill", line=.95, only="air") as p:
        for x0, x1, top, mat in ((64.4, 69.6, 21.6, "plaster"), (69.6, 77, 26.0, "brick")):
            p.box(x0, x1, y, y + 7, 10, top, mat); p.box(x0 - .14, x1 + .14, y - .2, y + 7.1, top, top + .34, "stone")
        windows(p, S, (65.1, 67.5), (z + 4.2,), 1.5, 1.8, y, .7, .4); windows(p, S, (70.4, 73.0), (z + 4.4, z + 7.8), 1.6, 1.9, y, .5, .3)
        p.mark(rect(65.0, 69.0, z + .5, z + 2.9), y, "pane_dim"); p.box(64.9, 69.1, y - .1, y, z + .36, z + .5, "frame", skip="k")
        for x in (66.0, 67.0, 68.0):
            p.box(x - .04, x + .04, y - .05, y, z + .5, z + 2.9, "frame", skip="k")
        p.extrude([(64.8, z + 3.0), (69.2, z + 3.0), (69.4, z + 3.6), (64.6, z + 3.6)], "xz", y - 1.0, y, "cloth_b")
        p.box(65.0, 69.0, y - .06, y, z + 1.42, z + 1.5, "frame", skip="k")
        for i, x in enumerate((65.45, 66.45, 67.45, 68.5)):                # pots behind the glass, buckets before it: a flower shop
            p.mark([(x - .16, z + 1.5), (x + .16, z + 1.5), (x + .2, z + 1.8), (x - .2, z + 1.8)], y - .01, "pot")
            for a in ((50, 130, 90) if i % 2 else (65, 115, 35, 145)):
                frond(p, x, z + 1.8, y - .02, a, .62, .11, .25, (DEEP, DEEP), 3, .8)
        for x, m in ((66.35, "banner"), (67.05, "hall_cream"), (67.75, "hall_gold")):
            p.lathe(x, y - .7, [(.20, z + .13), (.26, z + .62)], "navy_edge", 9); clump(p, x, y - .72, z + .86, .86, .62, LEAF, 0, flat=.9)
            for u, v in ((-.22, .92), (.02, 1.06), (.24, .90), (-.06, .80)):
                p.mark(circle(x + u, z + v, .085, 7), y - .74, m)
    with S.part("houses further up", fog=.35, line=.6, cast=0) as p:
        for x0, x1, d, top, mat in ((59.8, 65.4, 24, 20.4, "wall"), (65.4, 72, 27, 25.0, "plaster"), (72, 84, 24, 22, "wall")):
            p.box(x0, x1, d, d + 6, 6, top, mat); p.box(x0 - .2, x1 + .2, d - .3, d + 6, top, top + .4, "stone")
            for i in range(int((x1 - x0) / 2.4)):
                for h in range(14, int(top) - 1, 3):
                    p.mark(rect(x0 + .8 + 2.4 * i, x0 + 1.9 + 2.4 * i, h + .4, h + 1.9), d, "pane_dim" if R.random() < .3 else "pane")
    with S.part("tram wire", cast=0) as p:
        p.box(68.6, 68.76, 6.0, 6.16, z, z + 6.4, "deck"); p.box(66.6, 68.7, 6.02, 6.12, z + 6.0, z + 6.12, "deck")
        sag(p, (EAST + .2, 3.2, 22.4), (66.8, 6.0, z + 6.0), .5, .9); sag(p, (66.8, 6.0, z + 6.0), (82, 6.0, z + 6.0), .6, .9)


ground(); roots(); fig(); twigs(); bough(); crown(); deck(); walk(); gallery()
glasshouse(); shards(); base_wall(); ends(); rocks(); waterfall(); pads(); wreck(); beds(); plants(); orchids_on_the_fig(); plant_case()
lamps(); signs(); light(); park(); name_board(); hill(); climber(); bars(); fern_basket(); shallow(); moss(); thicket()
hill_before_the_room(); gardeners_room(); climber_over_the_mouth()

if __name__ == "__main__":
    S.save()
