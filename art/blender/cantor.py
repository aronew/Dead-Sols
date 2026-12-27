"""Relay Cantor: a pale egg that hangs in the air, a slot with a lamp in its breast, a hose at its back and three long copper panels under it.
An exact model: its render is inked straight into finished drawings (art/ink/exact.py). The clips are in clips_cantor.py; every number there is
a pose of the function `pose` below.

It was measured from the drawing it is made after, and is that drawing mirrored: it looks to the right, so the hose hangs at the left.
x is ahead, y goes into the picture, z is up; the lowest tip of the calm figure is at 0, 0. The hose, the panels and the bars on them bend,
so they are not moved but built again for every drawing (shape keys)."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import inkmat as im
from clips_cantor import CLIPS  # noqa: F401  (read by render_sprites.py)

D = math.radians
# lit, shadow
C = dict(cream=("#DEC2AA", "#AE927E"), low=("#AE927E", "#94796A"), dark=("#1E1B26", "#1E1B26"), wall=("#3E3646", "#2A2533"), rail=("#4A4252", "#4A4252"), blue=("#3E3E58", "#3E3E58"),
         copper=("#A26246", "#71452F"), umber=("#623A2E", "#623A2E"), back=("#71452F", "#4A2D26"), hose=("#443B4D", "#1E1B26"),
         coral=("#FE7E5A", "#FE7E5A"), hot=("#FFE3C8", "#FFE3C8"), dim=("#C9654A", "#C9654A"), halo=("#5A2A24", "#5A2A24"), bright=("#FFC39E", "#FFC39E"))
S = 543.6                                               # pixels of the drawing in one cell
TILT = 20.0                                             # one sees it a little from below
at = lambda X, Y: ((501.0 - X) / S, (1211.0 - Y) / S)   # a point of the drawing in cells
ZC = at(0, 290)[1]                                      # the middle of the egg
MID = Vector((0, 0, ZC))
AXIS = Matrix.Rotation(D(-TILT), 4, "X")                # the egg's own axes in the picture
TOP = Vector((0, 0, 2.30))                              # what it hangs from: a point just over its crown

# ------------------------------------------------------------------ the egg
# half as wide as it is at a height of the drawing
WIDE = ((15, 0), (17, 14), (21, 25), (28, 38), (35, 47), (47, 59), (60, 69), (85, 86), (110, 100), (135, 109.5), (160, 117.5), (185, 124), (210, 130.5), (235, 136), (260, 140.5), (285, 143), (310, 144), (335, 143),
        (360, 140.5), (385, 138), (410, 135), (435, 130.5), (460, 125), (485, 117.5), (510, 104), (530, 92), (545, 87), (549, 80), (551, 0))
FLAT = math.cos(D(TILT)) * 1.012
PROF = np.array([(w / S, (at(0, y)[1] - ZC) / FLAT) for y, w in WIDE])
# rounder: more points between the measured ones
_t = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(PROF, axis=0).T))])
LONG = _t[-1]
SOFT = _t[-4]
_axis = np.array(AXIS.to_3x3())


def ring_at(s):
    """Radius and height of the egg at a way s along its side, from the crown."""
    return np.interp(s, _t, PROF[:, 0]), np.interp(s, _t, PROF[:, 1])


def on_egg(d, lift=0.0):
    """From a direction on a ball (in the egg's axes) to its skin. lift: so far off it."""
    d = np.asarray(d, float)
    s = np.arccos(np.clip(d[..., 2], -1, 1)) / math.pi * LONG
    r, h = ring_at(s)
    r2, h2 = ring_at(np.minimum(s + .05, LONG))
    r1, h1 = ring_at(np.maximum(s - .05, 0))
    n = np.stack([h1 - h2, r2 - r1], -1)
    n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-9)
    q = np.maximum(np.hypot(d[..., 0], d[..., 1]), 1e-9)
    r, h = r + n[..., 0] * lift, h + n[..., 1] * lift
    return np.stack([r * d[..., 0] / q, r * d[..., 1] / q, h], -1)


def way_out(d):
    """The way straight out of the skin there."""
    v = on_egg(d, 1.0) - on_egg(d, 0.0)
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def seen(X, Y):
    """The direction, in the egg's axes, of the place on its front that one sees at a point of the drawing."""
    x, z = at(X, Y)
    y = np.linspace(-.6, .6, 4001)
    p = np.stack([np.full_like(y, x), y, np.full_like(y, z - ZC)], -1) @ _axis              # into the egg's axes (transposed = turned back)
    s = np.interp(-p[:, 2], -PROF[1:-2, 1], _t[1:-2])
    gap = np.hypot(p[:, 0], p[:, 1]) - np.interp(s, _t, PROF[:, 0]) + np.where((p[:, 2] > PROF[0, 1]) | (p[:, 2] < PROF[-1, 1]), 1, 0)
    k = int(np.argmax(gap < 0)) if (gap < 0).any() else int(np.argmin(gap))
    p, s = p[k], s[k] / LONG * math.pi
    a = math.atan2(p[1], p[0])
    return np.array([math.sin(s) * math.cos(a), math.sin(s) * math.sin(a), math.cos(s)])


FRONT = _axis.T @ np.array([0, -1.0, 0])
UP = _axis.T @ np.array([0, 0, 1.0])
SIDE = np.array([1.0, 0, 0])


def to_map(d):
    """A flat map of the skin with the front in its middle: how many degrees away from it, and which way."""
    a = np.degrees(np.arccos(np.clip(d @ FRONT, -1, 1)))
    x, y = d @ SIDE, d @ UP
    q = max(math.hypot(x, y), 1e-9)
    return np.array([a * x / q, a * y / q])


def from_map(p):
    p = np.atleast_2d(p)
    a = np.hypot(p[:, 0], p[:, 1])
    q = np.maximum(a, 1e-9)
    s = np.sin(np.radians(a))[:, None]
    return np.cos(np.radians(a))[:, None] * FRONT + s * (p[:, :1] / q[:, None] * SIDE + p[:, 1:] / q[:, None] * UP)


def outline(pts):
    """A plate as traced from the drawing -> on the map. A third number 1: the plate goes on there, round to the back."""
    out = []
    flags = [len(p) > 2 for p in pts]
    n = len(pts)
    for i, p in enumerate(pts):
        m = to_map(seen(p[0], p[1]))
        if flags[i]:
            far = m / np.hypot(*m) * 168
            if not flags[i - 1]:
                out.append(m)
            out.append(far)
            if not flags[(i + 1) % n]:
                out.append(m)
        else:
            out.append(m)
    return np.array(out)


def drawn_in(poly, by):
    """The same outline, a little smaller: that leaves the seams between the plates."""
    p = np.asarray(poly, float)
    p = p[np.hypot(*(p - np.roll(p, 1, 0)).T) > 1e-6]
    e = np.roll(p, -1, 0) - p
    e /= np.linalg.norm(e, axis=1, keepdims=True)
    turn = np.sign((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum())
    n = np.stack([-e[:, 1], e[:, 0]], 1) * turn                       # inwards
    a, b = np.roll(n, 1, 0), n
    m = (a + b) / np.maximum(1 + (a * b).sum(1, keepdims=True), .35)
    far = np.hypot(*p.T) > 150
    return np.where(far[:, None], p, p + m * by)


def inside(p, poly):
    x, y = p[:, 0], p[:, 1]
    hit = np.zeros(len(p), bool)
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        cross = (a[1] > y) != (b[1] > y)
        if cross.any():
            hit ^= cross & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + 1e-12) + a[0])
    return hit


def finer(poly, step=3.0):
    out = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        n = max(1, int(math.ceil(np.hypot(*(b - a)) / step)))
        out += [a + (b - a) * k / n for k in range(n)]
    return np.array(out)


def patch(poly, holes=(), step=7.0):
    """Triangles that fill an outline on the map, with points in between so that they can follow the curve."""
    poly = finer(poly)
    rims = [poly] + [finer(np.asarray(h)) for h in holes]
    pts, edges = [], []
    for r in rims:
        k = len(pts)
        pts += [Vector(p) for p in r]
        edges += [(k + i, k + (i + 1) % len(r)) for i in range(len(r))]
    lo, hi = poly.min(0), poly.max(0)
    grid = np.stack(np.meshgrid(np.arange(lo[0] + 2, hi[0], step), np.arange(lo[1] + 2, hi[1], step)), -1).reshape(-1, 2)
    grid = grid[inside(grid, poly)]
    for r in rims:
        a, b = r, np.roll(r, -1, 0)
        d = b - a
        u = np.clip(((grid[:, None] - a) * d).sum(-1) / np.maximum((d * d).sum(-1), 1e-9), 0, 1)
        grid = grid[(np.linalg.norm(grid[:, None] - (a + d * u[..., None]), axis=-1).min(1) > 2.0)] if len(grid) else grid
    pts += [Vector(p) for p in grid]
    v, _, f, *_ = delaunay_2d_cdt(pts, edges, [], 0, 1e-5)
    v = np.array([tuple(p) for p in v])
    mid = np.array([v[list(t)].mean(0) for t in f])
    keep = inside(mid, poly)
    for h in rims[1:]:
        keep &= ~inside(mid, h)
    f = [t for t, k in zip(f, keep) if k]
    f = [t if np.cross(v[t[1]] - v[t[0]], v[t[2]] - v[t[0]]) > 0 else t[::-1] for t in f]
    return v, f


def rim_of(f):
    """The open edges of a patch, in its own sense."""
    e = {}
    for t in f:
        for a, b in zip(t, t[1:] + t[:1]):
            e[a, b] = 1
    return [(a, b) for a, b in e if (b, a) not in e]


def plate(poly, holes=(), thick=.034, lift=0.0, step=7.0):
    """A piece of the shell: its outside, its inside and its edge. Returns points, faces and which faces are the edge."""
    v, f = patch(poly, holes, step)
    f = [tuple(t) for t in f]
    d = from_map(v)
    a, b = on_egg(d, lift), on_egg(d, lift - thick)
    n = len(v)
    rim = [(p, q, q + n, p + n) for p, q in rim_of(f)]
    return (np.vstack([a, b]), f + [tuple(i + n for i in t[::-1]) for t in f] + [t[::-1] for t in rim]), [0] * len(f) + [1] * (len(f) + len(rim)), np.vstack([way_out(d)] * 2)


# the plates, clockwise from the crown, in pixels of the drawing. A 1 behind a point: there it goes on round the back
SLOT = ((483, 125), (527, 127), (540, 180), (547, 226), (549, 290), (549, 340), (547, 384), (541, 450), (534, 510), (462, 511), (455, 461), (446, 398), (439, 391), (437, 345), (436, 300), (440, 232), (450, 179), (479, 163))
PLATES = dict(
    crownR=((495, 17), (483, 122), (482, 128), (478.5, 163), (450, 179), (443, 211), (440, 231), (420, 244), (400, 264), (384, 286), (371, 309), (359, 335), (350, 336, 1), (340, 270, 1), (350, 200, 1), (365, 130, 1), (400, 60, 1), (450, 15, 1), (485, 5, 1)),
    crownL=((500, 17), (512, 5, 1), (541, 25, 1), (543, 33), (551, 75), (550, 79), (574, 100), (584, 140), (592, 180), (598.5, 234), (613, 249), (628, 270), (643, 294), (655, 296, 1), (655, 360, 1), (650, 420, 1), (637, 461, 1), (622, 461), (613, 446), (607, 436), (592, 420), (570, 400),
            (549, 382), (549, 340), (549, 290), (547, 226), (540, 180), (527, 127), (520, 125.5), (486, 123)),
    sideL=((570, 62), (585, 50, 1), (610, 90, 1), (640, 170, 1), (656, 240, 1), (656, 283, 1), (644, 283), (630, 263), (616, 246), (602, 231), (595, 180), (587, 138), (579, 98)),
    waistR=((438, 241), (436.5, 300), (437.5, 345), (439.5, 391), (420, 410), (400, 436), (396, 446), (386.5, 400), (381.5, 360), (379, 304), (386, 293), (401, 272), (421, 252)),
    sideR=((374, 330), (377.5, 360), (383, 400), (392.5, 447), (393, 453), (383, 477), (370, 486, 1), (350, 420, 1), (345, 352, 1), (363, 350)),
    footR=((446, 399), (430, 408), (415, 425), (402, 451), (404.5, 470), (408.5, 500), (413, 545), (428, 551), (425.5, 537), (440, 525), (462, 511), (455, 461)),
    footL=((546, 386), (560, 395), (577, 409), (589, 422), (587, 470), (583.5, 523), (589, 538), (586, 545), (573, 551), (572, 535), (560, 522), (545, 514), (534, 510), (540, 450)),
)
PAINT = dict(footR="low")
CUTS = dict(crownR=((393, 148.5), (415, 122.5), (437, 99), (460.5, 77.5)), crownL=((608, 437), (613.5, 401), (618, 372)))       # short lines cut into a plate
AWAY = dict(crownR=(.62, .30), crownL=(-.62, .30), sideL=(-1.0, .15), waistR=(.95, -.10), sideR=(1.0, -.25), footR=(.50, -.75), footL=(-.50, -.75))       # which way a plate lifts off
PIECES = tuple(PLATES)

# ------------------------------------------------------------------ the panels: across, down from the root, in cells
SPREAD = 34.7                                           # as in the drawing
turned = lambda X, Y, X0, Y0, a: ((X0 - X) / S * math.cos(D(a)) + (Y - Y0) / S * -math.sin(D(a)), (X0 - X) / S * math.sin(D(a)) + (Y - Y0) / S * math.cos(D(a)))
side = lambda *pts: [turned(x, y, 405, 587, SPREAD) for x, y in pts]
middle = lambda *pts: [turned(x, y, 501, 587, 0) for x, y in pts]
OUTER = side((380, 590), (184, 785), (18, 980), (192, 1060), (311, 822), (431, 583))
CLAMP = side((416, 585), (364, 662), (376, 689), (404, 636), (431, 583))
BARS = [side(*q) for q in (((147, 832), (172, 806), (276, 854), (261, 882)), ((126, 857), (139, 843), (183, 862), (175, 876)), ((72, 921), (97, 890), (218, 944), (203, 975)), ((35, 964), (62, 930), (193, 988), (175, 1022)))]
KITE = middle((496, 575), (506, 575), (513, 640), (547, 650), (633, 1102), (515, 1211), (370, 1102), (459, 650), (492, 640))
KITEBARS = [middle(*q) for q in (((592, 985), (596, 1016), (478, 1016), (477, 985)), ((598, 1031), (602, 1066), (414, 1065), (416, 1031)), ((606, 1087), (610, 1123), (412, 1123), (413, 1087)))]
BLADES = (((466, 576), (440, 644), (458, 657), (490, 672), (496, 576)), ((505, 576), (516, 672), (548, 657), (567, 645), (539, 576)))
# where each of them hangs, and how deep in the picture: L at the side of the hose, M in the middle, R ahead
ROOT = dict(L=Vector((*at(597, 587), 0)).xzy + Vector((0, .140, 0)), M=Vector((*at(501, 587), 0)).xzy, R=Vector((*at(405, 587), 0)).xzy + Vector((0, .112, 0)))
HUB = Vector((*at(501, 578), 0)).xzy
THICK = .020
LMR = "LMR"
REACH = dict(L=max(p[1] for p in OUTER), R=max(p[1] for p in OUTER), M=max(p[1] for p in KITE))
ENDS = dict(L=[(-OUTER[2][0], OUTER[2][1]), (-OUTER[3][0], OUTER[3][1])], R=[OUTER[2], OUTER[3]], M=[KITE[4], KITE[6]])       # the two corners the light leaves from: the outer one first

# ------------------------------------------------------------------ the hose
PLUG = (Vector((*at(612, 140), 0)).xzy + Vector((0, .02, 0)), Vector((-60, 0, 16)).normalized())              # where it is plugged in, and which way that looks
LINE = [(664, 126), (690, 121.5), (718, 121), (745, 126), (771, 139), (796, 160), (816, 187), (831, 219), (841, 255), (844, 292), (840, 330), (828, 368), (808, 403), (781, 431), (750, 451), (717, 467), (684, 484), (655, 504), (631, 530), (615, 560), (607, 592)]
HOSE = 17.2 / S
NODES = len(LINE)
SHARE = [min(max((k / (NODES - 1) - .10) / .82, 0), 1) for k in range(NODES)]
SHARE = [u * u * (3 - 2 * u) for u in SHARE]           # how much each point of it belongs to its lower end
REST_HOSE = [Vector((*at(x, y), 0)).xzy + Vector((0, .02 + .165 * w, 0)) for (x, y), w in zip(LINE, SHARE)]


def curve(P, n=3):
    """A soft line through some points."""
    P = np.asarray(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [P[-1]])


def tube(P, r, n=14):
    """A round hose along a line; how it is turned does not jump."""
    P = curve(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    a = np.array([0, -1.0, 0])
    rows = []
    for p, t in zip(P, T):
        a = a - t * (a @ t)
        a /= np.linalg.norm(a)
        b = np.cross(t, a)
        rows += [p + (a * math.cos(q) + b * math.sin(q)) * r for q in (math.tau * k / n for k in range(n))]
    return np.array(rows)


def tube_faces(rows, n=14):
    f = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(rows - 1) for j in range(n)]
    return f + [tuple(range(n)), tuple(range(rows * n - 1, (rows - 1) * n - 1, -1))]


# ------------------------------------------------------------------ flat things that bend
def flat_patch(poly, step=.05):
    """An outline (across, down) filled with small triangles."""
    v, f = patch(np.asarray(poly, float) * 60, (), step * 60)
    return v / 60, f


class Slab:
    """A plate cut out of an outline: a front, a back and an edge, that follow the bend of its panel."""

    def __init__(self, poly, front, back):
        v, f = flat_patch(poly)
        n = len(v)
        self.uvw = np.vstack([np.column_stack([v, np.full(n, front)]), np.column_stack([v, np.full(n, back)])])
        f = [tuple(t) for t in f]
        self.faces = [t[::-1] for t in f] + [tuple(i + n for i in t) for t in f] + [(a, b, b + n, a + n) for a, b in rim_of(f)]
        self.kind = [0] * len(f) + [1] * len(f) + [2] * (len(self.faces) - 2 * len(f))


def bent(uvw, long, bend, curl):
    """Lays points of a flat panel (across, down, towards the back) on a bent one. bend: how far its tip lags in the picture, curl: how far
    it comes forward, in degrees. Returned in the panel's own frame: it hangs down from its root."""
    n = 40
    w = np.linspace(0, 1.3, n)
    g = np.minimum(w, 1.0) ** 1.6
    a, b = np.radians(bend) * g, np.radians(curl) * g
    way = np.stack([np.sin(a) * np.cos(b), -np.sin(b), -np.cos(a) * np.cos(b)], -1)
    step = np.diff(w)[:, None] * long
    mid = np.vstack([np.zeros(3), np.cumsum((way[1:] + way[:-1]) / 2 * step, 0)])
    across = np.stack([np.cos(a), np.zeros(n), np.sin(a)], -1)
    deep = np.cross(across, way)
    deep *= np.sign(deep[:, 1:2] + 1e-12)
    t = uvw[:, 1] / long
    at_ = lambda q: np.stack([np.interp(t, w, q[:, k]) for k in range(3)], -1)
    before = np.minimum(t, 0)[:, None] * long * np.array([0, 0, -1.0])                      # what sticks out over the root stays straight
    return at_(mid) + before + at_(across) * uvw[:, :1] + at_(deep) * uvw[:, 2:3]


# ------------------------------------------------------------------ the model
def build():
    same = dict(dark="egg", cream="egg", low="egg", wall="egg", rail="egg", blue="egg", halo="egg")
    mats = {}

    def ink(name, group=None):
        key = f"c_{name}" + (f"_{group}" if group else "")
        if key not in mats:
            lit, dark = C[name]
            mats[key] = im.ink_material(key, lit, dark, part="c_" + (group or same.get(name, name)), emissive=lit == dark, crease=False, bias=-.20 if (group or "").startswith("panel") else dict(cream=-.09, low=-.40, hose=.10, wall=.1).get(name, .02), shadow_len=.0005)
        return mats[key]
    o = {}

    def part(name, geo, paints, kinds=None, smooth=True, where="egg"):
        v, f = geo
        o[name] = im.mesh_object(name, v, f, None, smooth=smooth)
        for m in paints:
            o[name].data.materials.append(m)
        if kinds is not None:
            o[name].data.polygons.foreach_set("material_index", kinds)
        o[name].rotation_mode = "QUATERNION"
        o[name]["on"] = where
        return o[name]
    # inside: a dark egg with the slot cut out of it, and a smaller one at the bottom of the slot
    slot = outline(SLOT)
    far = [(172 * math.cos(q), 172 * math.sin(q)) for q in (math.tau * k / 60 for k in range(60))]
    v, f = patch(np.array(far), [slot], 9.0)
    part("inner", (on_egg(from_map(v), -.004), [tuple(t) for t in f]), [ink("dark")])
    f = [tuple(t) for t in f]
    n = len(v)
    d = from_map(v)
    edge = [e for e in rim_of(f) if np.hypot(*v[e[0]]) < 100]
    used = sorted({i for e in edge for i in e})
    no = {i: k for k, i in enumerate(used)}
    m = len(used)
    vv = np.vstack([on_egg(d[used], -.004), on_egg(d[used], -.115)])
    part("wall", (vv, [(no[a], no[a] + m, no[b] + m, no[b]) for a, b in edge]), [ink("dark")])
    part("floor", im.loft([[(r * math.cos(q), r * math.sin(q), h) for q in (math.tau * j / 48 for j in range(48))] for r, h in [(max(ring_at(s)[0] - .105, .002), ring_at(s)[1] * .94) for s in np.linspace(.02, SOFT, 30)]]), [ink("dark")])
    # the shell
    for name, pts in PLATES.items():
        geo, kind, ways = plate(drawn_in(outline(pts), .42))
        ob = part("shell_" + name, geo, [ink(PAINT.get(name, "cream")), ink("wall")], kind)
        ob.data.normals_split_custom_set_from_vertices(ways.tolist())
        ob["plate"] = name
        if name in CUTS:
            line = [to_map(seen(*p)) for p in CUTS[name]]
            c = curve([(*p, 0) for p in line], 6)[:, :2]
            t = np.gradient(c, axis=0)
            t /= np.linalg.norm(t, axis=1, keepdims=True)
            q = np.stack([-t[:, 1], t[:, 0]], 1) * .55
            a, b = on_egg(from_map(c + q), .004), on_egg(from_map(c - q), .004)
            k = len(c)
            ob = part("cut_" + name, (np.vstack([a, b]), [(i, i + 1, i + 1 + k, i + k) for i in range(k - 1)]), [ink("dark")])
            ob["plate"] = name
    # where the plates meet behind: a round cap over their points
    rim = [(168.5 * math.cos(q), 168.5 * math.sin(q)) for q in (math.tau * k / 32 for k in range(32))]
    part("cap", (on_egg(from_map(np.array(rim + [(180.0, 0.0)])), .006), [(k, (k + 1) % 32, 32) for k in range(32)]), [ink("dark", "hub")])
    # in the slot: a rail at its side, a blue block, the lamp

    def lay(pts, depth, step=3.0):
        """A shape of the drawing, laid on the bottom of the slot: drawn there as one sees it."""
        v, f = flat_patch([at(*p) for p in pts], .03)
        out = []
        for x, z in v:
            Y = 1211 - z * S
            q = seen(501 - x * S, Y)
            y = float((_axis @ on_egg(q))[1]) + depth
            out.append(_axis.T @ np.array([x, y, z - ZC]))
        return np.array(out), [tuple(t) for t in f]
    part("rail", lay(((453, 186), (463, 192), (458, 225), (454, 262), (453, 320), (454, 362), (459, 420), (461, 452), (456, 438), (448, 400), (442, 395), (440, 340), (440, 262), (445, 222)), .050), [ink("rail")])
    part("block", lay(((461, 452), (480, 450.5), (521, 450.5), (535, 453), (531, 487), (501, 485), (466, 490)), .046), [ink("blue")])
    o["lamp_at"] = None
    lamp = _axis.T @ np.array([0, float((_axis @ on_egg(seen(500.5, 303)))[1]) + .036, at(0, 303)[1] - ZC])
    global LAMP
    LAMP = Vector(lamp)
    disc = lambda r, y: ([(r * math.cos(q), y, r * math.sin(q)) for q in (math.tau * k / 48 for k in range(48))], [tuple(range(48))])
    ray = lambda s, w0, w1, y: ([(-w0, y, 0), (w0, y, 0), (w0, y, s * .24), (w1, y, s), (-w1, y, s), (-w0, y, s * .24)], [(0, 1, 2, 3, 4, 5) if s > 0 else (5, 4, 3, 2, 1, 0)])
    up, low = (303 - 167) / S, (442 - 303) / S
    for name, paint, r, w0, w1, y in (("halo", "halo", 43 / S, 13.5 / S, 9 / S, .004), ("glow", "coral", 36 / S, 9.6 / S, 5.4 / S, 0), ("faint", "dim", 36 / S, 9.6 / S, 5.4 / S, 0), ("core", "hot", 25 / S, 5.4 / S, 3.0 / S, -.004)):
        part(f"lamp_{name}_disc", disc(r, y), [ink(paint, "egg")], smooth=False)
        part(f"lamp_{name}_up", ray(up, w0, w1, y), [ink(paint, "egg")], smooth=False)
        part(f"lamp_{name}_low", ray(-low, w0, w1, y), [ink(paint, "egg")], smooth=False)
    # under it a copper collar, darker towards its sides
    n = 72
    rows = [[(r * math.cos(q), r * math.sin(q), h) for q in (math.tau * j / n for j in range(n))] for r, h in ((.118, -.47), (.1285, -.475), (.1285, -.548), (.121, -.556), (.02, -.556))]
    kinds = []
    for i in range(4):
        for j in range(n):
            a = (360 * (j + .5) / n - 270 + 180) % 360 - 180                                 # how far from its front: + to the right
            kinds.append(1 if i >= 2 else 0 if -42 < a < 38 else 2 if a <= -42 else 1 if a < 62 else 2)
    v, f = im.loft(rows)
    part("collar", (v, f), [ink("copper"), ink("dark", "copper"), ink("umber", "copper")], kinds + [1, 1])
    o["collar"].data.materials[0] = im.ink_material("c_collar", C["copper"][0], C["copper"][0], part="c_copper", emissive=True, crease=False)
    part("neck", im.cylinder((0, .02, -.55), (0, .02, -.60), .055, .040, 24), [ink("dark", "hub")])
    # where the hose is plugged in
    x = PLUG[1]
    P0 = Vector(_axis.T @ np.array(PLUG[0] - MID))
    w = Vector(_axis.T @ np.array(x))
    global PLUG_AT, PLUG_WAY
    PLUG_AT, PLUG_WAY = P0, w
    tubes = lambda a, b, r, r2=None: im.cylinder(P0 + w * a, P0 + w * b, r, r2, 32)
    part("socket", tubes(-.06, .060, .049), [ink("hose", "plug")], where="plug")
    part("flange", tubes(.040, .116, .062, .058), [ink("dark", "plug2")], where="plug")
    part("ring", tubes(.054, .106, .0635, .0600), [ink("copper", "plug2")], where="plug")
    o["ring"].data.materials[0] = im.ink_material("c_ring", C["copper"][0], C["dark"][0], part="c_plug2", crease=False, bias=.12, shadow_len=.0005)
    # the two dark blades at the root of the panels
    for k, pts in enumerate(BLADES):
        poly = [at(*p) for p in pts]
        poly = [(q[0] - HUB.x, q[1] - HUB.z) for q in poly]
        part(f"blade{k}", im.prism(poly if k else poly, -.045, -.012), [ink("dark", "hub")], smooth=False, where="hub")
    # the panels, the bars on them, and the hose: these are built again for every drawing
    global SLABS
    SLABS = {}
    for t in LMR:
        s = -1 if t == "L" else 1
        flip = lambda pts: [(s * u, w_) for u, w_ in pts]
        sl = SLABS[t] = Slab(flip(KITE if t == "M" else OUTER), 0, THICK)
        ob = part("panel" + t, (sl.uvw, sl.faces), [ink("copper", "panel" + t), ink("back", "panel" + t), ink("back", "edge" + t)], sl.kind, smooth=False, where="live")
        if t != "M":
            q = SLABS["clamp" + t] = Slab(flip(CLAMP), -.005, 0)
            part("clamp" + t, (q.uvw, q.faces), [ink("dark", "panel" + t)], smooth=False, where="live")
        bars = [flip(b) for b in (KITEBARS if t == "M" else BARS)]
        SLABS["bars" + t] = bars
        v = np.zeros((len(bars) * 16, 3))
        f = [((b * 16 + i), (b * 16 + i + 1), (b * 16 + i + 9), (b * 16 + i + 8)) for b in range(len(bars)) for i in range(7)]
        for paint in ("dim", "coral", "bright"):
            part(f"bars{t}_{paint}", (v, f), [ink(paint, "panel" + t)], smooth=False, where="live")
    rows = len(curve(REST_HOSE))
    part("hose", (tube(REST_HOSE, HOSE), tube_faces(rows)), [ink("hose")], where="live")
    del o["lamp_at"]
    for ob in o.values():
        if ob["on"] == "live":
            ob.shape_key_add(name="Basis")
    return o


# ------------------------------------------------------------------ the pose
REST = dict(at=(0, 0), swing=0.0, nod=0.0, yaw=0.0, plug=0.0,                                      # the whole: where, how far its lower end swings ahead, how far it looks up, turned to the right, and the plug round the egg
            ang=(-SPREAD, 0.0, SPREAD), tilt=(0, 0, 0), twist=(0, 0, 0), out=(0, 0, 0), bend=(0, 0, 0), curl=(0, 0, 0),      # every panel (L, M, R): its angle in the picture (+ ahead), towards us, round its own length, away from the hub, bent
            gape=(0,) * len(PIECES), size=1.0, ray=1.0, lamp="on",                                   # how far each plate of the shell is lifted off, the lamp and its two rays
            bars=((1,) * 4, (1,) * 3, (1,) * 4), light=("on", "on", "on"), hose=None,
            only=None)                                                                               # just one part of it, for the pieces it bursts into: egg, lamp, L, M, R or hose
rot = lambda a, x: Matrix.Rotation(D(a), 4, x)


def frames(p):
    """The matrices of a pose: body, egg, hub and panels."""
    whole = Matrix.Translation((p["at"][0], 0, p["at"][1])) @ Matrix.Translation(TOP) @ rot(-p["swing"], "Y") @ Matrix.Translation(-TOP)
    spin = Matrix.Translation(MID) @ AXIS @ rot(p["yaw"], "Z") @ AXIS.inverted() @ rot(-p["nod"], "X") @ Matrix.Translation(-MID)
    body = whole @ spin
    egg = body @ Matrix.Translation(MID) @ AXIS
    out = dict(body=body, egg=egg, plug=egg @ rot(p["plug"], "Z"))
    face = (rot(-p["swing"], "Y") @ AXIS @ rot(p["yaw"], "Z") @ AXIS.inverted())                     # how the fan of the panels is turned
    level = rot(p["swing"], "Y") @ face
    h = body @ HUB
    out["round"] = Matrix.Translation(body @ (HUB + rot(p["plug"], "Z") @ (ROOT["L"] - HUB))) @ level @ rot(p["plug"], "Z")
    out["hub"] = Matrix.Translation(h) @ level @ rot(-(p["swing"] * .55 + p["ang"][1] * .45), "Y") @ rot(p["tilt"][1] * .4 - p["nod"] * .5, "X")
    for k, t in enumerate(LMR):
        r = body @ ROOT[t]
        out[t] = Matrix.Translation(r) @ level @ rot(-p["ang"][k], "Y") @ rot(-p["tilt"][k], "X") @ rot(p["twist"][k], "Z") @ Matrix.Translation((0, 0, -p["out"][k]))
    return out


def hose_rest(M):
    """Where the hose would lie if it had no weight, for these places of its two ends."""
    a = M["plug"] @ Matrix.Rotation(D(TILT), 4, "X") @ Matrix.Translation(-MID)
    # its lower end sits on the root of the panel beside it and turns a little as that does; when it runs round the egg the whole hose goes with it
    down = M["L"].to_3x3() @ Vector((0, 0, -1))
    off = math.degrees(math.atan2(down.x, -down.z)) + SPREAD
    b = M["round"] @ rot(-.30 * max(min(off, 60), -45), "Y") @ Matrix.Translation(-ROOT["L"])
    return [(a @ q).lerp(b @ q, w) for q, w in zip(REST_HOSE, SHARE)]


def bar_points(quad, long):
    """A bar of light on a panel: two rows of eight points. It begins at the outer edge, long says how far it reaches in."""
    a, b, c, d = [np.array(q, float) for q in quad]
    t = np.linspace(0, 1, 8)[:, None] * max(long, 0)
    return np.vstack([a + (d - a) * t, b + (c - b) * t])


def pose(o, f, **k):
    """See REST for the words, clips_cantor.py for what makes them move."""
    p = dict(REST, **k)
    M = frames(p)
    live = {}
    for i, t in enumerate(LMR):
        T = np.array(M[t])
        put = lambda uvw: bent(uvw, REACH[t], p["bend"][i], p["curl"][i]) @ T[:3, :3].T + T[:3, 3]
        live["panel" + t] = put(SLABS[t].uvw)
        if t != "M":
            live["clamp" + t] = put(SLABS["clamp" + t].uvw)
        for paint, word in (("dim", "dim"), ("coral", "on"), ("bright", "hot")):
            state = p["light"][i] if isinstance(p["light"][i], (tuple, list)) else (p["light"][i],) * 4
            rows = [bar_points(q, p["bars"][i][b] if state[b] == word else 0) for b, q in enumerate(SLABS["bars" + t])]
            uv = np.vstack(rows)
            live[f"bars{t}_{paint}"] = put(np.column_stack([uv, np.full(len(uv), -.004)]))
    # one panel never cuts through another: they lie one behind the other, whatever they do. In this picture one does not see how far behind
    front = sorted(LMR, key=lambda t: (M[t].translation.y, t))
    deep = live["panel" + front[0]][:, 1].max()
    back = dict.fromkeys(LMR, 0.0)
    for t in front[1:]:
        back[t] = max(0.0, deep + .02 - live["panel" + t][:, 1].min())
        for n in live:
            if n[4 if n.startswith("bars") else 5] == t:
                live[n][:, 1] += back[t]
        deep = live["panel" + t][:, 1].max()
    live["hose"] = tube([(q[0], q[1] + back["L"] * w, q[2]) for q, w in zip(p["hose"] or hose_rest(M), SHARE)], HOSE)
    for name, ob in o.items():
        if p["only"]:
            t = name.split("_")[0]
            what = "lamp" if t == "lamp" else t[-1] if t[:-1] in ("panel", "clamp", "bars") else "hose" if ob["on"] in ("live", "plug") else "egg"
            ob.hide_render = what != p["only"]
            ob.keyframe_insert("hide_render", frame=f)
        elif ob["on"] in ("live", "plug") or not name.startswith("lamp_"):
            ob.hide_render = False
            ob.keyframe_insert("hide_render", frame=f)
        if ob["on"] == "live":
            key = ob.shape_key_add(name=f"d{f}", from_mix=False)
            key.data.foreach_set("co", np.asarray(live[name], np.float32).ravel())
            for g, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
                key.value = v
                key.keyframe_insert("value", frame=g)
            continue
        T = M[ob["on"]]
        scale = Vector((1, 1, 1))
        if name.startswith("lamp_"):
            _, kind, what = name.split("_")
            on = dict(on=("glow", "halo"), hot=("glow", "core", "halo"), dim=("faint",), off=())[p["lamp"]]
            T = T @ Matrix.Translation(LAMP) @ Matrix.Rotation(D(TILT), 4, "X")
            scale = Vector((p["size"], 1, p["size"])) if what == "disc" else Vector((.5 + .5 * p["size"], 1, p["ray"]))
            ob.hide_render = kind not in on or p["only"] not in (None, "lamp")
            ob.keyframe_insert("hide_render", frame=f)
        elif "plate" in ob:
            g = p["gape"][PIECES.index(ob["plate"])]
            way = AWAY[ob["plate"]]
            T = T @ Matrix.Translation(Vector(_axis.T @ np.array([way[0], -.35, way[1]])) * g)
        ob.location, ob.rotation_quaternion, ob.scale = T.translation, T.to_quaternion(), scale
        for path in ("location", "rotation_quaternion", "scale"):
            ob.keyframe_insert(path, frame=f)


def points(**k):
    """Places the game wants to know, in cells. lamp; for every panel (left, mid, right) its root and the two corners its light leaves from, 0 the outer one;
    tip, the lowest corner of the middle one; top, the point it hangs from; plug; and joints, for the wounds and the pieces."""
    p = dict(REST, **k)
    M = frames(p)
    q = lambda v: [round(float(v[0]), 4), round(float(v[2]), 4)]
    global LAMP
    lamp = M["egg"] @ LAMP_AT
    out = dict(lamp=q(lamp), top=q(M["body"] @ TOP), plug=q(M["plug"] @ PLUG_IN))
    J = {}
    for i, t in enumerate(LMR):
        name = dict(L="left", M="mid", R="right")[t]
        T = np.array(M[t])
        put = lambda u, w: (bent(np.array([[u, w, 0.0]]), REACH[t], p["bend"][i], p["curl"][i]) @ T[:3, :3].T + T[:3, 3])[0]
        for j, c in enumerate(ENDS[t]):
            out[f"{name}{j}"] = q(put(*c))
        J["root" + t], J["end" + t] = q(put(0, 0)), q(put(0, REACH[t]))
        if t == "M":
            out["tip"] = q(put(*KITE[5]))
    egg = lambda x, z: q(M["body"] @ Vector((x, -.1, z)))
    # the game looks for a body: waist, chest, neck lie along the egg, so that a cut stays on it
    J.update(waist=egg(0, 1.30), chest=egg(0, 1.72), neck=egg(0, 2.12), hipN=egg(.03, 1.32), kneeN=egg(.03, 1.80), ankleN=egg(0, 2.10), shoulderN=egg(-.05, 1.45), elbowN=egg(-.03, 1.90))
    h = p["hose"] or hose_rest(M)
    J["hose0"], J["hose1"] = q(h[3]), q(h[-4])
    out["joints"] = {n: [round(v[0], 3), round(v[1], 3)] for n, v in J.items()}
    return out


LAMP_AT = Vector(_axis.T @ np.array([0, float((_axis @ on_egg(seen(500.5, 303)))[1]) + .036, at(0, 303)[1] - ZC]))
PLUG_IN = Vector(_axis.T @ np.array(PLUG[0] + PLUG[1] * .08 - MID))
