"""The old town: a wet street under a dead elevated railway. Noodle stand, shutters, a shop for artificial limbs, a canal, and a tiger of green light over
the roofs. REBUILD=1 art/place.sh oldtown

Its grid is game/rooms/oldtown_01.json. x and height are the cells of the room, height 0 is the street at the door on the left. The first picture
(x 0 to 34) follows one drawing: P() turns a point of it (pixels of 1672 x 941) into a place at any depth. Colours: art/areas/oldtown.json.
"""
import json
import math
import os
import random
import sys

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from far_parts import Depth
from parts import letters, stroke as line_of, word
from place_kit import RIM, ROOT, Part, Place, area2, bend, circle, rect, rounded

S = Place("oldtown", seed=17, palette="oldtown")
S.wide(91)
S.doors(0, 91, -3)
S.dry(27, 46, 6, -1.5, 8.5, leaks=20, edge=((27, -1.56, 5.9), (46, -1.56, 5.9)))
S.dry(-3, 3.4, 4.3, 1.45, 4, edge=((-3, 1.45, 4.3), (3.4, 1.45, 4.3)))
S.dry(3.4, 7.0, 4.1, 0.95, 4, edge=((3.45, 0.95, 4.1), (6.6, 0.95, 4.1)))
S.dry(6.8, 9.1, 4.1, 1.5, 5, edge=((6.8, 1.45, 4.1), (9.0, 1.45, 4.1)))
S.dry(16.2, 28, 5.0, 1.5, 9, edge=((16.2, 1.45, 5.0), (27, 1.45, 5.0)))
S.pool(57, 80, -4.8, 43)
S.mirror(-9, 57, -1, 12, deep=2.6)
O = "oldtown_"
STREET = S.floor(-9, 57, 25)
LANE, YARD = 7.0, 8.0                                                      # how deep the floor of the covered lane and of the goods yard reaches
MOUTH, CELLAR = (12.1, 0.95, -1.78), (5.3, 6.6, -1.72, -1.16)             # in the wall below: the mouth of a drain (middle, half its width, where its arch begins), a window
NEAR, BACK = -1.5, 3.0                                                     # the front edge of the street, and where it ends before the gap

# ================================================================== a point of the drawing
SMALL, EYE, HIGH, WIDE, CAM = 0.76 / 0.87, 3.38, 13.0, 23.1, 11.55
POINT = dict(L=0.215, R=0.81)                                              # round which point a house is made smaller: left house, right house. S: a thing for itself. T: not made smaller


def P(g, px, py, y):
    """x and height of a point of the drawing at the depth y."""
    x, v, k = px / 1672, py / 941, (16 + y) / 16
    a, f = POINT.get(g, x if isinstance(g, str) else g), 1 if g == "T" else SMALL
    z = lambda q: EYE + (0.5 - q * f) * HIGH * k
    return CAM + (a + (x - a) * f - 0.5) * WIDE * k, (z(0.51) * (0.866 - v) / 0.356 if g in ("L", "R") and v > 0.51 else z(v))


X = lambda g, px, y: P(g, px, 400, y)[0]
Z = lambda g, py, y: P(g, 800, py, y)[1]


def box_of(g, x0, y0, x1, y1, y):
    """Left, right, low, high of a box of the drawing."""
    a, b = P(g, x0, y1, y), P(g, x1, y0, y)
    return a[0], b[0], a[1], b[1]


# ================================================================== stains that the canal need not mirror
def dull(p):
    """art/ink/place.py puts a second copy of every painted patch into the water as soon as the patches of one colour on one wall are wider than 0.05 on
    average. Most walls of this place never show in the canal. Their stains get a hairline far below the water: it counts for that average, and is then
    cut away with all that lies under the water, so the copy is not made and nothing is drawn."""
    G = {}
    for f, m in zip(p.f, p.mat):
        if m in PAINTED:
            q = [Vector(p.v[i]) for i in f]; n = Vector((0, 0, 0))
            for a, b in zip(q, q[1:] + q[:1]):
                n += a.cross(b)
            if n.length < 1e-9 or any(57.1 < v.x + 0.72 * (max(v.y, -1.3) + 1.3) and v.x < 80.1 + 0.72 * (max(v.y, -1.3) + 1.3) for v in q):
                if n.length > 1e-9:
                    u = n.normalized(); G.setdefault((m, *(round(c, 3) for c in u), round(u @ q[0], 3)), [0, {}, u, u @ q[0], []])[4].append(1)
                continue
            u = n.normalized(); g = G.setdefault((m, *(round(c, 3) for c in u), round(u @ q[0], 3)), [0, {}, u, u @ q[0], []]); g[0] += n.length / 2
            for a, b in zip(f, f[1:] + f[:1]):
                g[1][frozenset((a, b))] = g[1].get(frozenset((a, b)), 0) + 1
    for (m, *_), (area, E, n, d, no) in G.items():
        k = 0.25 if m in LIGHTS else 1.0                                    # of light four times as thin things are mirrored
        L = sum((Vector(p.v[min(e)]) - Vector(p.v[max(e)])).length for e, k in E.items() if k == 1 and len(e) == 2)
        if no or n.z > 0.98 or n.y > -0.05 or 2 * area / max(L, 1e-6) < 0.04 * k:
            continue
        y = lambda z: (d - n.z * z) / n.y                                   # the same plane, at x = 0 and the height z
        if abs(n.x) > 0.02:
            continue
        a = max(30.0, (2 * area / (0.034 * k) - L) / 2 * 1.4); z = -13.0 - 0.02 * len(p.f) % 0.5; i = len(p.v)
        p.v += [(20 - a / 2, y(z), z), (20 + a / 2, y(z), z), (20 + a / 2, y(z + 0.0008), z + 0.0008), (20 - a / 2, y(z + 0.0008), z + 0.0008)]; p.f.append((i, i + 1, i + 2, i + 3)); p.mat.append(m); p.smooth.append(False)


def cull(p):
    """Backs and undersides that no camera of this place can ever see, and that throw no shadow, are left out."""
    keep = []
    for i, f in enumerate(p.f):
        q = [Vector(p.v[j]) for j in f]; n = Vector((0, 0, 0))
        for a, b in zip(q, q[1:] + q[:1]):
            n += a.cross(b)
        if n.length < 1e-9:
            continue
        n.normalize(); best = max(n.x * -9, n.x * 100) - 16 * n.y + max(n.z * -4, n.z * 36)
        if p.smooth[i] and n.y < 0.72 or best > n @ q[0] + 1e-4 or n @ Vector((-0.80, 0.95, -0.92)) < 0 and p.how.get("cast", 1):
            keep.append(i)
            if p.smooth[i] and n.y < -0.93:
                p.smooth[i] = False
    p.f, p.mat, p.smooth = ([L[i] for i in keep] for L in (p.f, p.mat, p.smooth))


_pal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/art/oldtown/palette.json"))); PAINTED, LIGHTS = set(_pal["painted_on"]), set(_pal.get("lights", []))



def thin(L, tol):
    """The same outline without the points that make less than half a dot of difference on the screen."""
    def go(a, b):
        if b - a < 2:
            return []
        (x0, z0), (x1, z1) = L[a], L[b]; k = math.hypot(x1 - x0, z1 - z0); far, at = -1, a
        for i in range(a + 1, b):
            d = abs((x1 - x0) * (L[i][1] - z0) - (z1 - z0) * (L[i][0] - x0)) / k if k > 1e-9 else math.hypot(L[i][0] - x0, L[i][1] - z0)
            if d > far:
                far, at = d, i
        return go(a, at) + [at] + go(at, b) if far > tol else []
    m = max(range(len(L)), key=lambda i: (L[i][0] - L[0][0]) ** 2 + (L[i][1] - L[0][1]) ** 2); L = list(L); n = len(L); L.append(L[0]); keep = [0] + go(0, m) + [m] + go(m, n)
    return [L[i] for i in keep] if len(keep) > 2 else L[:-1]


_mark = Part.mark
Part.mark = lambda p, outline, y, mat, lift=0.006: _mark(p, thin([tuple(q) for q in outline], 0.0062 * max(1.0, (16 + y) / 16)) if mat in PAINTED and len(outline) > 4 else outline, y, mat, lift)
S._finish = lambda p, _finish=S._finish: (p.how.get("draw", 1) and not p.how.get("turn") and (cull(p), p.how.get("reads") or dull(p)), _finish(p))[1]


# ================================================================== small helpers
def put(p, pts, mat, to=(0, -1, 0)):
    """A flat face that looks towards `to`, whichever way round its corners are given."""
    n = Vector((0, 0, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += Vector(a).cross(Vector(b))
    p.poly(pts if n.dot(Vector(to)) > 0 else pts[::-1], mat)


def plate(p, f, outline, mat, to=(0, -1, 0)):
    """Any outline (u, v) on a sloped plane. f: u, v -> a point."""
    L = list(outline)
    if area2(L) < 0:
        L.reverse()
    q = [f(*c) for c in L]
    for t in tessellate_polygon([[Vector((u, v, 0)) for u, v in L]]):
        a, b, c = (Vector(q[i]) for i in t)
        n = (b - a).cross(c - a)
        if n.length > 1e-9:
            i = p.pts([q[k] for k in t])
            p.face(i if n.dot(Vector(to)) > 0 else i[::-1], mat)


def glow(p, x, z, y, a, b, mat, n=10):
    """Light in the air: a few see-through ellipses over each other."""
    for i in range(n):
        k = 1 - 0.90 * i / n
        p.mark([(x + a * k * math.cos(math.tau * j / 20), z + b * k * math.sin(math.tau * j / 20)) for j in range(20)], y - 0.004 * i, mat)


def broken(r, x, z, w, h, fingers=2, step=0.07):
    """The outline of a place where the plaster has come off: ragged all round, below a few long fingers."""
    n = max(4, round(w / step / 1.3))
    us = [min(0.95, max(-0.95, -1 + 2 * (i + 0.5 + r.uniform(-0.2, 0.2)) / n)) for i in range(n)]
    up = lambda u, lo, hi: (1 - u * u) ** 0.32 * h * 0.5 * r.uniform(lo, hi)
    top, low = [up(u, 0.5, 1.05) for u in us], [up(u, 0.35, 0.95) for u in us]
    e = w / n * 0.12
    out = [(x - w / 2, z + h * r.uniform(-0.1, 0.12))]
    for i, u in enumerate(us):
        a = x + w / 2 * u
        if i and r.random() < 0.55:                                         # an upright step, as plaster breaks
            out.append((a - e, z + top[i - 1] * r.uniform(0.9, 1.0)))
        out.append((a, z + top[i]))
    out.append((x + w / 2, z + h * r.uniform(-0.12, 0.1)))
    long = {r.randrange(n) for _ in range(fingers)}
    q = min(0.020, w / n * 0.22)
    for i in reversed(range(n)):
        a, b = x + w / 2 * us[i], z - low[i]
        if i in long:
            k = h * r.uniform(0.25, 0.7); out += [(a + q, b), (a + q * 0.5, b - k), (a - q * 0.4, b - k * 0.97), (a - q, b - 0.01)]
        else:
            if i < n - 1 and r.random() < 0.55:
                out.append((a + e, z - low[i + 1] * r.uniform(0.9, 1.0)))
            out.append((a, b))
    return out


def crack(p, r, x, z, y, long, w=0.4):
    """A crack that runs down a wall, with one or two short branches."""
    L, a = [(x, y - 0.008, z)], r.choice((-1, 1))
    while L[0][2] - L[-1][2] < long:
        q = L[-1]; a = a if r.random() < 0.35 else -a; s = long * r.uniform(0.10, 0.26); L.append((q[0] + a * s * r.uniform(0.15, 0.7), q[1], q[2] - s))
        if r.random() < 0.3:
            p.wire([L[-1], (L[-1][0] - a * s * 0.7, q[1], L[-1][2] - s * r.uniform(0.3, 0.8))], w * 0.85)
    p.wire(L, w)


def flake(p, r, x, z, w, h, fingers=2, step=0.07, y=0.0, mat="plaster_off"):
    """The same with the thickness of the plaster, a dark line along its upper left, and small pieces that have gone round about."""
    parts = [broken(r, x, z, w * 0.72, h, min(1, fingers), step), broken(r, x + w * r.choice((-0.3, 0.3)), z + h * r.uniform(-0.35, 0.3), w * 0.5, h * r.uniform(0.35, 0.6), 1 if fingers > 1 else 0, step)]
    parts += [broken(r, x + w * r.uniform(-0.75, 0.75), z + h * r.uniform(-0.8, 0.7), w * r.uniform(0.08, 0.2), h * r.uniform(0.08, 0.2), 0, 0.04) for _ in range(5)]
    for i, L in enumerate(parts):
        p.mark([(u - 0.014, v + 0.016) for u, v in L], y - 0.001 * i, O + "plaster_rim")
    for i, L in enumerate(parts):
        p.mark(L, y - 0.008 - 0.001 * i, O + mat)


def run(p, r, x, z, h, w, y, mat):
    """Where water has run down for years: it swells and thins out again."""
    n = max(3, round(h / 0.24))
    a, b = [], []
    k = w * 0.7
    for i in range(n + 1):
        t = i / n
        k = 0.45 * k + 0.55 * w * r.uniform(0.35, 1.25) * (1 - t) ** 0.35
        c = x + r.uniform(-0.01, 0.01)
        a.append((c - k / 2 - 0.004, z - h * t)); b.append((c + k / 2 + 0.004, z - h * t))
    p.mark(a + b[::-1], y, mat)


def runs(p, r, x0, x1, z, y, mat, n, long=0.8, w=0.07):
    """A row of them, in groups, from one edge."""
    for _ in range(n):
        x = r.uniform(x0, x1)
        for _ in range(r.choice((1, 2, 2, 3))):
            if x0 < x < x1:
                run(p, r, x, z, long * r.uniform(0.25, 1.0), w * r.uniform(0.35, 1.2), y, mat)
            x += r.uniform(0.06, 0.18)


def rust(p, r, x0, x1, z0, h, n, y, at, mat):
    """Rust on a shutter: a thin line along the lower edge of a slat, and from it fine streaks that run down. at: (x, height, how much)."""
    for u, v, k in at:
        i = max(0, min(n - 1, round((v - z0) / h))); z = z0 + h * i + 0.012
        w = k * r.uniform(0.7, 1.2); a, b = max(x0 + 0.03, u - w * 0.6), min(x1 - 0.03, u + w * 0.6); m = max(3, round((b - a) / 0.09))
        p.mark([(a, z), (b, z - 0.004)] + [(b - (b - a) * j / m, z + r.uniform(0.012, 0.05) * math.sin(math.pi * (j + 0.4) / (m + 0.8))) for j in range(m + 1)], y, mat)
        for _ in range(round(4 + 9 * k)):
            q = r.uniform(a, b); run(p, r, q, z + 0.01, h * r.choice((0.7, 1.0, 1.0, 1.9, 2.8)) * r.uniform(0.7, 1.1), r.uniform(0.018, 0.045), y - 0.001, mat)


def damp(p, r, x0, x1, z, high, y, mat, fine=True):
    """What the ground has drawn up into a wall: its upper edge is torn, with single steps and islands over it."""
    x, L = x0, [(x0, z), (x0, z + high * r.uniform(0.5, 1.0))]
    while x < x1 - 0.12:
        x = min(x1, x + r.uniform(0.05, 0.22)); h = z + high * r.uniform(0.45, 1.05)
        if r.random() < 0.5:
            L.append((x - 0.012, L[-1][1]))
        L.append((x, h))
    p.mark([(min(u, x1), v) for u, v in L] + [(x1, z)], y, mat)
    if fine:
        for _ in range(round((x1 - x0) * 7)):
            u, w, h = r.uniform(x0 + 0.05, x1 - 0.05), r.uniform(0.03, 0.12), r.uniform(0.03, 0.10); w = min(w, 2 * (u - x0), 2 * (x1 - u)); p.mark(broken(r, u, z + high * r.uniform(1.0, 1.9), w, h, 0, 0.03), y, mat)


def specks(p, r, x0, x1, z0, z1, y, mat, n, size=0.035):
    for _ in range(n):
        x, z, w, h = r.uniform(x0, x1), r.uniform(z0, z1), size * r.uniform(0.4, 1.2), size * r.uniform(0.5, 2.0)
        p.mark([(x - w / 2, z), (x + w * 0.2, z - h / 2), (x + w / 2, z + h * 0.1), (x, z + h / 2)], y, mat)


def moss(p, r, x0, x1, z, y, n, high=0.3, dark=True, down=False):
    """Soft clumps: round heads side by side, the middle ones the highest. down: it hangs from an edge."""
    s = -1 if down else 1
    for i in range(n):
        w = r.uniform(0.2, 0.62)
        x = min(max(r.uniform(x0, x1), x0 + w / 2), x1 - w / 2)
        m, h = r.randint(3, 6), high * r.uniform(0.35, 1.0)
        L = [(x - w / 2, z)]
        for j in range(m):
            k = h * (0.35 + 0.65 * math.sin(math.pi * (j + 0.5) / m)) * r.uniform(0.6, 1.1); c, q = x - w / 2 + w * (j + 0.5) / m, w * 0.62 / m
            L += [(c + q * u, z + s * k * v) for u, v in ((-0.78, 0.62), (-0.1, 1.04), (0.78, 0.64))]
        L.append((x + w / 2, z))
        p.mark(L, y - 0.002 * (i % 3), O + ("moss_dark" if dark and i % 3 == 0 else "moss"))


def pipe(p, pts, r=0.085, mat=O + "pipe", turn=0.2, collars=(), n=13):
    """A pipe with round bends and a light line along its straight pieces. collars: (point, direction as x y z) of its sleeves."""
    p.tube(bend(pts, turn, 4) if len(pts) > 2 else pts, r, mat, n)
    edge = O + ("pipe_red_p" if "red" in mat else "pipe_p")
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        if abs(a[1] - b[1]) > 0.01 or r < 0.045:
            continue
        k, m, y = turn * 0.9 if i else 0.02, turn * 0.9 if i < len(pts) - 2 else 0.02, a[1] - r * 1.02
        if abs(a[0] - b[0]) < 0.01 and abs(a[2] - b[2]) > k + m + 0.05:
            s = 1 if b[2] > a[2] else -1; q = sorted((a[2] + s * k, b[2] - s * m)); p.mark(rect(a[0] + r * 0.18, a[0] + r * 0.46, *q), y, edge)
        elif abs(a[2] - b[2]) < 0.01 and abs(a[0] - b[0]) > k + m + 0.05:
            s = 1 if b[0] > a[0] else -1; q = sorted((a[0] + s * k, b[0] - s * m)); p.mark(rect(*q, a[2] + r * 0.22, a[2] + r * 0.5), y, edge)
    for c, d in collars:
        w, h = (r * 1.4, 0.055) if abs(d[2]) > 0.5 else (0.055, r * 1.4)
        p.box(c[0] - w, c[0] + w, c[1] - r * 1.8, c[1] + r, c[2] - h, c[2] + h, mat); p.mark(rect(c[0] - w * 0.8, c[0] + w * 0.8, c[2] + h * 0.35, c[2] + h * 0.7), c[1] - r * 1.8, edge)


def shade_under(p, r, x0, x1, z, y, deep, mat="eave"):
    """The dark band under a roof, its lower edge frayed by old water."""
    if deep <= 0:
        return
    L, x = [(x0, z), (x0, z - deep)], x0
    while x < x1 - 0.3:
        x += r.uniform(0.12, 0.5); k = deep * r.uniform(0.75, 1.15); L += [(min(x, x1 - 0.02), z - k)]
        if r.random() < 0.3:
            q = min(x, x1 - 0.02); L += [(q + 0.012, z - k - r.uniform(0.1, 0.35)), (q + 0.03, z - k)]; x += 0.03
    L += [(x1, z - deep), (x1, z)]
    L = [(min(u, x1), v) for u, v in L]
    p.mark(L[::-1] if area2(L) < 0 else L, y - 0.002, O + mat)


def tin(p, a, b, c, d, r, sheet=0.52, rust=0.42, edge=0.05, under=True):
    """Old sheets of iron side by side. a, b: the front edge from left to right, c, d: the back edge from right to left."""
    A, B, C, D = (Vector(q) for q in (a, b, c, d))
    n = max(1, round((B - A).length / sheet))
    f = lambda u, v, lift=0.0: tuple((A + (B - A) * u) * (1 - v) + (D + (C - D) * u) * v + Vector((0, -0.5, 1)) * lift)
    up = (0, -0.6, 1)
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        w = u1 - u0
        out, lift = r.uniform(-0.07, 0.015), 0.0
        red = r.random() < rust
        put(p, [f(u0, out, lift), f(u1, out, lift), f(u1, 1, lift), f(u0, 1, lift)], O + (r.choice(("rust", "rust", "rust_b")) if red else r.choice(("tin", "tin", "tin_b"))), up)
        e0, e1 = f(u0, out, lift), f(u1, out, lift)
        put(p, [e0, e1, (e1[0], e1[1], e1[2] - edge), (e0[0], e0[1], e0[2] - edge)], O + "tin_edge")
        put(p, [f(u0 + 0.05 * w, out + 0.01, lift + 0.004), f(u0 + 0.13 * w, out + 0.01, lift + 0.004), f(u0 + 0.13 * w, 0.99, lift + 0.004), f(u0 + 0.05 * w, 0.99, lift + 0.004)], O + "tin_seam", up)
        marks = (("tin_p", "tin_p", "rust_q") if red else ("rust_p", "rust_p", "rust_q"))
        for m in marks[:r.choice((2, 3, 3))]:                               # torn patches, longer down the slope than wide
            q, s = r.uniform(0.16, 0.42) * w, r.uniform(0.14, 0.34)
            cu, cv = r.uniform(u0 + q, u1 - q), r.uniform(0.02, 0.98)
            L = []
            for j in range(11):
                t = math.tau * j / 11
                k = r.uniform(0.55, 1.15)
                L.append((min(max(cu + q * k * math.cos(t) + 0.25 * q * math.sin(t), u0 + 0.03 * w), u1 - 0.03 * w), min(max(cv + s * k * math.sin(t), out + 0.02), 0.99)))
            plate(p, lambda u, v: f(u, v, lift + 0.006), L, O + m, up)
    if under:
        put(p, [f(0, 0, -0.06), f(1, 0, -0.06), f(1, 1, -0.06), f(0, 1, -0.06)], O + "tin_dark", (0, 0, -1))
        put(p, [f(0, 0.02, -0.02), f(1, 0.02, -0.02), f(1, 0.02, -0.16), f(0, 0.02, -0.16)], O + "tin_dark")


def caster(name, *boxes):
    """Nobody sees it, but the sun does: a roof as one plain body, so that no light falls through between its sheets."""
    with S.part(name, draw=0) as p:
        for b in boxes:
            p.box(*b, "wall")


def slats(p, r, x0, x1, z0, z1, y, n, rust=6):
    """A rolling shutter: every slat stands out a little at its foot."""
    h = (z1 - z0) / n
    for i in range(n):
        z = z0 + h * i
        put(p, [(x0, y - 0.03, z), (x1, y - 0.03, z), (x1, y, z + h), (x0, y, z + h)], O + "shutter")
        p.box(x0, x1, y - 0.035, y, z - 0.012, z + 0.012, O + "shutter_dark", skip="klrt")
        for _ in range(r.choice((0, 1, 1, 2))):                             # where the edge has caught the light
            a = r.uniform(x0 + 0.1, x1 - 0.9); b = a + r.uniform(0.25, 1.4)
            p.mark([(a, z + h * 0.80), (min(b, x1 - 0.05), z + h * 0.80), (min(b, x1 - 0.05), z + h * 0.88), (a, z + h * 0.88)], y - 0.012, O + "shutter_edge", 0.004)


def lantern(at, name, x, y, z, high=0.92, w=0.36):
    """A paper lantern full of light. It is a flat drawing: the camera never turns. z: its foot."""
    top = z + high
    side = [(0.17, 0.09), (0.62, 0.115), (0.84, 0.18), (0.96, 0.28), (1.0, 0.40), (1.0, 0.58), (0.96, 0.70), (0.85, 0.80), (0.64, 0.87), (0.20, 0.91)]
    side = [(w * a, z + high * b) for a, b in side]
    with at.part(name, sun=0, cast=0) as p:
        p.extrude([(x + a, b) for a, b in side] + [(x - a, b) for a, b in side[::-1]], "xz", y, y + 0.02, O + "lantern")
        for a, b, c in ((0.47, top - high * 0.10, top), (0.43, z, z + high * 0.095)):
            p.box(x - w * a, x + w * a, y - 0.03, y + 0.02, b, c, O + "cap")
        p.box(x - 0.02, x + 0.02, y, y + 0.02, top, top + 0.27, O + "cap"); p.box(x - 0.042, x + 0.042, y - 0.02, y + 0.02, z - 0.30, z, O + "tassel")
    with at.part(name + ", light in it", sun=0, cast=0, line=0) as p:
        oval = lambda a, b, c: [(x + a * math.cos(math.tau * i / 28), c + b * math.sin(math.tau * i / 28)) for i in range(28)]
        for i, (a, b, c, m) in enumerate(((0.84, 0.345, 0.47, "lantern_b"), (0.70, 0.30, 0.455, "lantern_mid"), (0.53, 0.24, 0.43, "lantern_c"), (0.36, 0.18, 0.41, "lantern_hot"))):
            p.mark(oval(w * a, high * b, z + high * c), y - 0.004 * i, O + m)
    with at.part(name + ", ribs", sun=0, cast=0) as p:
        p.poly([(x, y + 0.015, top - 0.04), (x + 0.0008, y + 0.015, top - 0.04), (x, y + 0.015, top - 0.0392)], O + "ribs")
        wide = lambda q: next(a[0] + (b[0] - a[0]) * (q - a[1]) / (b[1] - a[1]) for a, b in zip(side, side[1:]) if a[1] <= q <= b[1])
        for i in range(9):
            q = z + high * (0.165 + 0.67 * i / 8); k = wide(q) - 0.01; d = 0.035 * high * (1 if i > 3 else -1) * abs(i - 4) / 4
            p.wire([(x + k * u, y - 0.03, q + d * (1 - u * u)) for u in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.5)
        for u in (-0.5, 0.5):
            p.wire([(x + u * a, y - 0.03, b) for a, b in side], 0.42)
    with at.part(name + ", glow", sun=0, cast=0, line=0) as p:
        glow(p, x, z + high * 0.45, y + 0.25, w * 2.6, high * 0.95, O + "glow_red")


def tube(at, name, x0, x1, z, y, wide=1.5, high=0.7, r=0.055, strong="glow"):
    """A lamp that is a tube, in its holder, and its light on what stands behind it."""
    with at.part(name, sun=0, cast=0) as p:
        p.extrude(rounded(x0 - 0.13, x1 + 0.13, z - r * 1.5, z + r * 1.5, r * 0.9), "xz", y, y + 0.09, O + "holder")
        p.mark(rounded(x0, x1, z - r, z + r, r * 0.9), y, O + "tube")
        p.mark(rect(x0 + 0.03, x1 - 0.03, z - r * 0.98, z - r * 0.5), y - 0.006, O + "tube_edge")
    with at.part(name + ", glow", sun=0, cast=0, line=0) as p:
        glow(p, (x0 + x1) / 2, z - 0.05, y + 0.13, (x1 - x0) / 2 + wide, high, O + strong)


def wood_wires(p, x0, x1, z0, z1, y, step, w=0.5):
    x = x0 + step
    while x < x1 - 0.05:
        p.wire([(x, y - 0.008, z0), (x, y - 0.008, z1)], w); x += step


# ================================================================== the street
def street():
    r = random.Random(3)
    with S.part("street", floor=1) as p:
        p.ground(STREET, NEAR, BACK, deep=0.52, top="floor", side=O + "kerb", lip=O + "lip")
        for (xa, za), (xb, zb) in zip(STREET, STREET[1:]):                  # behind it the lane and the yard go on
            a, b = max(xa, 26.5), min(xb, 55.0)
            if b > a:
                y = LANE + 0.02 if b <= 47 else YARD + 0.02
                q = lambda x: za + (zb - za) * (x - xa) / (xb - xa); put(p, [(a, BACK, q(a)), (b, BACK, q(b)), (b, y, q(b)), (a, y, q(a))], "floor", (0, 0, 1)); put(p, [(a, y, q(a)), (b, y, q(b)), (b, y, -8), (a, y, -8)], O + "kerb", (0, 1, 0))
        for x in (-7.6, -4.9, -1.9, 1.35, 4.6, 7.4, 10.3, 13.7, 16.4, 19.9, 23.0, 26.2, 30.0, 33.4, 36.9, 40.6, 48.0, 51.6, 55.0):
            z = p._height(STREET, x) + 0.004
            if x < 28 or x > 47 or 28.5 < x < 43.5:
                p.wire([(x, NEAR + 0.08, z), (x + r.uniform(-0.1, 0.1), 0.62, z)], 0.32)
        for x in (-6.0, -2.7, 0.2, 3.3, 6.0, 9.2, 12.2, 15.1, 18.2, 21.5, 24.4):
            p.wire([(x, 0.62, 0.004), (x + r.uniform(-0.1, 0.1), BACK, 0.004)], 0.28)
        p.wire([(-9, 0.62, 0.004), (24.9, 0.62, 0.004)], 0.28)
        p.chips(-8, 24.6, -RIM, NEAR, O + "kerb", 0.8, 0.34)
        p.chips(29, 43.5, -1 - RIM, NEAR, O + "kerb", 0.6, 0.34); p.chips(47.6, 56, -RIM, NEAR, O + "kerb", 0.6, 0.34)
        for x0, x1, z in ((-8.8, 24.8, 0), (28.4, 43.8, -1), (47.2, 56.8, 0)):
            runs(p, r, x0, x1, z - RIM, NEAR, O + "kerb_drip", round((x1 - x0) * 0.9), 0.36, 0.05); moss(p, r, x0, x1, z - 0.52, NEAR, round((x1 - x0) * 1.5), 0.17)
    with S.part("the wall under the street") as p:
        mouth = [(MOUTH[0] + MOUTH[1] * math.cos(math.pi * i / 16), MOUTH[2] + 0.78 * math.sin(math.pi * i / 16)) for i in range(17)]
        mouth = [(MOUTH[0] + MOUTH[1], -2.27)] + mouth + [(MOUTH[0] - MOUTH[1], -2.27)]
        p.extrude([[(-9, -14), (57, -14)] + [(x, z - 0.48) for x, z in STREET[::-1]], mouth, rect(*CELLAR)], "xz", NEAR + 0.10, 4, O + "dam", side=O + "dam", back=False, sides=["", O + "dam"] + [""] * (len(STREET) - 1) + [""])   # no top: nearer than y 0 it would be drawn over the street
        for (xa, za), (xb, zb) in zip(STREET, STREET[1:]):                  # a dark joint under the kerb stones
            put(p, [(xa, NEAR + 0.092, za - 0.50), (xb, NEAR + 0.092, zb - 0.50), (xb, NEAR + 0.092, zb - 0.64), (xa, NEAR + 0.092, za - 0.64)], O + "hole")
        y = NEAR + 0.10
        for course, (lo, hi) in enumerate(((-1.92, -0.64), (-3.3, -1.92))):
            x = -9.0 - course * 0.9
            while x < 57:                                                   # big stones, some darker, some lighter
                w = r.uniform(1.6, 3.4)
                for u, v in ((CELLAR[0] - 0.24, CELLAR[1] + 0.24), (MOUTH[0] - MOUTH[1] - 0.3, MOUTH[0] + MOUTH[1] + 0.3)):   # the stones keep clear of window and drain mouth
                    if x < u < x + w + 0.7:
                        w = u - x
                    elif abs(x - u) < 1e-6 or u < x < v:
                        x = v
                a, b = max(-9, x), min(57, x + w); s = min(p._height(STREET, a), p._height(STREET, b)); z0, z1 = s + lo, s + hi; q = r.random()
                if b - a > 0.6:
                    if q < 0.55:
                        p.mark(rect(a + 0.02, b - 0.02, z0 + 0.02, z1 - 0.02), y, O + ("dam_panel" if q < 0.36 else "dam_light"))
                    p.mark([(a + 0.04, z1 - 0.03), (b - 0.05, z1 - 0.03), (b - 0.05, z1 - 0.055), (a + 0.04 + (b - a) * r.uniform(0.2, 0.7), z1 - 0.055), (a + 0.065, z1 - 0.06), (a + 0.065, z0 + (z1 - z0) * r.uniform(0.1, 0.6)), (a + 0.04, z0 + 0.1)], y - 0.003, O + "dam_edge")
                    p.wire([(a, y - 0.01, z1), (a, y - 0.01, z0)], 0.42)
                    if course == 0:
                        p.wire([(a, y - 0.01, z0), (b, y - 0.01, z0)], 0.36); runs(p, r, a, b, z1 + 0.03, y - 0.004, O + "dam_drip", 4, 1.5, 0.13); runs(p, r, a, b, z1 + 0.03, y - 0.005, O + "dam_moss", 2, 0.55, 0.10)
                    if r.random() < 0.6:
                        u, v = r.uniform(a + 0.2, b - 0.2), r.uniform(z0 + 0.2, z1 - 0.3); p.mark(broken(r, u, v, r.uniform(0.2, 0.5), r.uniform(0.06, 0.14), 0), y - 0.004, O + "dam_drip")
                    if r.random() < 0.22:
                        crack(p, r, r.uniform(a + 0.2, b - 0.2), z1, y - 0.004, r.uniform(0.35, 1.0), 0.36)
                x += w
        for a in (4.2, 4.6, 22.3, 22.75):                                   # rust below the drains
            run(p, r, a, -0.80, r.uniform(0.6, 1.3), 0.12, y - 0.008, O + "dam_rust")
        for x0, x1 in ((-8.8, 24.8), (47.2, 56.8)):
            moss(p, r, x0, x1, -0.62, y - 0.012, round((x1 - x0) * 0.8), 0.16, down=True)
    with S.part("drains") as p:
        for x0, x1 in ((3.95, 5.02), (22.05, 23.12)):
            z0, z1 = -0.80, -0.44
            p.box(x0, x1, NEAR - 0.07, NEAR + 0.1, z0, z1, O + "drain")
            p.mark(rect(x0 + 0.09, x1 - 0.09, z0 + 0.08, z1 - 0.08), NEAR - 0.07, O + "hole")
            for i in range(1, 6):
                a = x0 + 0.09 + (x1 - x0 - 0.18) * i / 6
                p.box(a - 0.014, a + 0.014, NEAR - 0.10, NEAR - 0.075, z0 + 0.08, z1 - 0.08, O + "drain")
            p.box(x0 + 0.09, x1 - 0.09, NEAR - 0.10, NEAR - 0.075, (z0 + z1) / 2 - 0.014, (z0 + z1) / 2 + 0.014, O + "drain")
    with S.part("two pipes on the wall", turn=(0, 0, 0, 0)) as p:
        pipe(p, [(15.2, -1.60, -14), (15.2, -1.60, -1.62), (54.6, -1.60, -1.62)], 0.085, O + "pipe_red", 0.22, [((x, -1.60, -1.62), (1, 0, 0)) for x in (17.6, 21.4, 25.2)])
        pipe(p, [(16.8, -1.60, -14), (16.8, -1.60, -2.02), (53.9, -1.60, -2.02)], 0.085, O + "pipe_red", 0.22, [((x, -1.60, -2.02), (1, 0, 0)) for x in (19.4, 23.6)])
    below_street(r)
    with S.part("wall at the canal", line=0.85) as p:                       # its narrow end, which one sees from the water
        x = 57.004
        for z in (-0.64, -1.92, -3.30):
            p.wire([(x, NEAR + 0.1, z), (x, 3.98, z)], 0.5)
        for i, z in enumerate((-0.64, -1.92, -3.30)):
            for q in range(2):
                y = NEAR + 1.3 + 2.2 * q + (i % 2) * 1.0; p.wire([(x, y, z), (x, y, z - (1.28, 1.38, 1.5)[i])], 0.5)
        g = lambda L, m, k=0.0: put(p, [(x + k, y, z) for y, z in L], O + m, (1, 0, 0)); y = NEAR + 0.1; top = []
        while y < 3.98:
            top.append((y, -3.5 + r.uniform(-0.05, 0.05))); y += r.uniform(0.25, 0.5)
        g([(NEAR + 0.1, -4.9)] + top + [(3.98, -3.5), (3.98, -4.9)], "dam_wet"); g(top + [(y, z + 0.03) for y, z in top[::-1]], "dam_salt", 0.002)
        for _ in range(6):
            y, h, w = r.uniform(NEAR + 0.3, 3.5), r.uniform(0.6, 2.4), r.uniform(0.08, 0.2); g([(y, -0.64), (y + w, -0.64), (y + w * 0.8, -0.64 - h * 0.6), (y + w * 0.4, -0.64 - h), (y + w * 0.15, -0.64 - h * 0.5)], r.choice(("dam_drip", "dam_moss")), 0.004)
    with S.part("kerb at the gap") as p:
        p.box(8.75, 15.6, BACK - 0.28, BACK, 0, 0.10, O + "kerb", top=O + "ledge", skip="b")
    wet(r)


def below_street(r):
    """What the old wall under the street has to tell: a cellar with a light on, a drain in whose water the tiger shines, a ring for boats, the line of the tide."""
    y = NEAR + 0.10
    x, w, z = MOUTH
    with S.part("drain mouth", sun=0, cast=0) as p:
        p.box(x - w - 0.02, x + w + 0.02, 2.6, 2.7, -2.4, -0.9, O + "hole"); p.box(x - w - 0.02, x - w, y + 0.02, 2.6, -2.4, z, O + "tunnel"); p.box(x + w, x + w + 0.02, y + 0.02, 2.6, -2.4, z, O + "tunnel")
        k = [(x + (w + 0.01) * math.cos(math.pi * i / 12), z + 0.79 * math.sin(math.pi * i / 12)) for i in range(13)]
        for (a, c), (b, d) in zip(k, k[1:]):                                # its vault, green where the water throws the light up
            put(p, [(a, y + 0.02, c), (b, y + 0.02, d), (b, 2.6, d), (a, 2.6, c)], O + ("tunnel_g" if a < x + 0.35 and c < z + 0.72 else "tunnel"), (x - a, 0, z - c))
        p.poly([(x - w, y + 0.02, -2.25), (x + w, y + 0.02, -2.25), (x + w, 2.6, -2.25), (x - w, 2.6, -2.25)], O + "tunnel_water")
        for _ in range(26):
            q, d, h = r.uniform(x - w + 0.1, x + w - 0.1), r.uniform(-1.2, 2.3), r.uniform(0.10, 0.5); a, b = max(x - w, q - h), min(x + w, q + h); t = r.uniform(0.04, 0.13)
            p.poly([(a, d, -2.24), (b - 0.05, d, -2.24), (b, d + t, -2.24), (a + 0.04, d + t, -2.24)], O + ("tunnel_glow" if abs(q - x + 0.1) < 0.45 and d < 1.4 else "tunnel_glow_b"))
    with S.part("drain mouth, stones") as p:
        n = 9
        for i in range(n):                                                  # wedge stones round it, the middle one stands out
            a0, a1 = math.pi * i / n + 0.012, math.pi * (i + 1) / n - 0.012; f = lambda a, k, h: (x + (w + k) * math.cos(a), z + (0.78 + h) * math.sin(a)); m = i == n // 2
            p.extrude([f(a0, 0, 0), f(a0, 0.26, 0.24), f((a0 + a1) / 2, 0.262, 0.245 + 0.06 * m), f(a1, 0.26, 0.24), f(a1, 0, 0), f((a0 + a1) / 2, 0, 0)], "xz", y - (0.10 if m else 0.055), y + 0.02, O + "dam_stone", front=O + ("dam_stone" if i % 3 else "dam_light"))
        for s in (-1, 1):
            p.box(*sorted((x + s * w, x + s * (w + 0.26))), y - 0.055, y + 0.02, -2.6, z - 0.01, O + "dam_stone")
        p.box(x - w - 0.26, x + w + 0.26, y - 0.14, y + 0.06, -2.46, -2.27, O + "dam_stone", top=O + "dam_light"); moss(p, r, x - w - 0.2, x - 0.3, -2.27, y - 0.14, 3, 0.10); moss(p, r, x + 0.4, x + w + 0.2, -2.46, y - 0.14, 4, 0.16, down=True); runs(p, r, x - 0.7, x + 0.6, -2.46, y - 0.004, O + "dam_moss", 5, 1.6, 0.16)
    with S.part("drain mouth, grille") as p:
        for i in range(1, 8):
            q = x - w + 2 * w * i / 8; h = z + 0.78 * math.sqrt(max(0, 1 - ((q - x) / w) ** 2))
            if i not in (3,):
                p.box(q - 0.022, q + 0.022, y + 0.10, y + 0.15, -2.27, h, O + "grate")
            else:                                                           # one bar has rusted through
                p.box(q - 0.022, q + 0.022, y + 0.10, y + 0.15, z + 0.12, h, O + "grate"); p.extrude([(q - 0.02, -2.27), (q + 0.024, -2.27), (q + 0.13, -1.98), (q + 0.09, -1.97)], "xz", y + 0.08, y + 0.12, O + "grate")
        p.box(x - w, x + w, y + 0.085, y + 0.105, z - 0.03, z + 0.025, O + "grate")
    x0, x1, z0, z1 = CELLAR
    with S.part("cellar window", sun=0, cast=0) as p:
        g = y + 0.16; p.box(x0, x1, g, g + 0.05, z0, z1, O + "frost"); m = (x0 + x1) / 2
        p.mark([(x0 + 0.62 + 0.40 * math.cos(math.tau * i / 18), z1 - 0.16 + 0.34 * math.sin(math.tau * i / 18)) if z1 - 0.16 + 0.34 * math.sin(math.tau * i / 18) < z1 else (x0 + 0.62 + 0.40 * math.cos(math.tau * i / 18), z1) for i in range(18)], g, O + "frost_b"); p.mark([(x0 + 0.62 + 0.2 * math.cos(math.tau * i / 14), z1 - 0.18 + 0.15 * math.sin(math.tau * i / 14)) for i in range(14)], g - 0.004, O + "frost_c")
        for q, u, h in ((0.12, 0.13, 0.30), (0.30, 0.09, 0.22), (0.92, 0.17, 0.26), (1.12, 0.10, 0.36)):                  # jars behind the glass
            q += x0; p.mark([(q, z0), (q + u, z0), (q + u, z0 + h * 0.7), (q + u * 0.7, z0 + h * 0.8), (q + u * 0.7, z0 + h), (q + u * 0.3, z0 + h), (q + u * 0.3, z0 + h * 0.8), (q, z0 + h * 0.7)], g - 0.006, O + "frost_d")
    with S.part("cellar window, frame") as p:
        p.box(x0 - 0.24, x1 + 0.24, y - 0.07, y + 0.02, z1, z1 + 0.22, O + "dam_stone", bottom=O + "hole"); p.box(x0 - 0.16, x1 + 0.16, y - 0.12, y + 0.18, z0 - 0.12, z0, O + "dam_stone", top=O + "ledge")
        for a, b in ((x0 - 0.10, x0), (x1, x1 + 0.10)):
            p.box(a, b, y - 0.03, y + 0.18, z0, z1, O + "dam_stone")
        p.box((x0 + x1) / 2 - 0.02, (x0 + x1) / 2 + 0.02, y + 0.12, y + 0.16, z0, z1, O + "frame")
        for i in range(1, 6):
            q = x0 + (x1 - x0) * i / 6; p.box(q - 0.014, q + 0.014, y + 0.02, y + 0.05, z0, z1, O + "grate")
        runs(p, r, x0 - 0.1, x1 + 0.1, z0 - 0.12, y - 0.004, O + "dam_drip", 4, 0.8, 0.10)
    with S.part("cellar window, light", sun=0, cast=0, line=0) as p:
        glow(p, (x0 + x1) / 2 - 0.05, z0 + 0.12, y - 0.13, 1.15, 0.72, O + "glow", 7); p.mark([(x0 + 0.02, z0), (x1 - 0.02, z0), (x1 - 0.06, z0 + 0.03), (x0 + 0.05, z0 + 0.03)], y - 0.125, O + "gold_p")
    with S.part("rings for boats", turn=(0, 0, 0, 0)) as p:
        A, B, c = (7.55, -1.02), (9.55, -1.12), 0.15
        for a, b in (A, B):
            p.box(a - 0.13, a + 0.13, y - 0.05, y, b - 0.10, b + 0.13, O + "grate"); p.bolts([(a - 0.08, b + 0.08), (a + 0.08, b + 0.08)], y - 0.05, 0.02); p.tube([(a + c * math.cos(math.tau * i / 14), y - 0.09, b - c * 0.9 + c * math.sin(math.tau * i / 14)) for i in range(15)], 0.026, O + "grate", 6, caps=False); run(p, r, a, b - 0.12, 0.7, 0.07, y - 0.002, O + "dam_rust")
        rope = [(A[0] + 0.02 + (B[0] - A[0]) * i / 10, y - 0.12, A[1] - 0.27 + (B[1] - A[1]) * i / 10 - 0.52 * (1 - (i / 5 - 1) ** 2)) for i in range(11)]; p.tube(rope, 0.034, O + "rope", 7)
        q = rope[-1]; p.tube([q, (q[0] + 0.05, y - 0.13, q[2] + 0.06), (q[0] + 0.10, y - 0.13, q[2] - 0.05), (q[0] + 0.11, y - 0.12, q[2] - 0.45), (q[0] + 0.07, y - 0.12, q[2] - 0.86)], 0.034, O + "rope", 7)
        q = (q[0] + 0.07, q[2] - 0.86); p.box(q[0] - 0.05, q[0] + 0.05, y - 0.16, y - 0.08, q[1] - 0.05, q[1] + 0.05, O + "rope"); [p.wire([(q[0] + d * 0.3, y - 0.12, q[1] - 0.05), (q[0] + d, y - 0.12, q[1] - 0.24)], 0.5) for d in (-0.05, 0.0, 0.06)]
    with S.part("the line of the tide", cast=0, line=0) as p:              # up to here the water stands in spring
        x = -9.0
        while x < 57:
            w = r.uniform(1.6, 3.2); a, b = x, min(57, x + w); x = b
            if b < MOUTH[0] - 1.3 or a > MOUTH[0] + 1.3:
                h = min(-2.20, min(S_height(a), S_height(b)) - 1.75); n = max(3, round((b - a) / 0.3)); up = [(a + (b - a) * i / n, h + r.uniform(-0.035, 0.035)) for i in range(n + 1)]
                p.mark([(a, h - 0.36), (b, h - 0.36)] + up[::-1], y - 0.0015, O + "dam_wet"); p.mark([(u, v - 0.012) for u, v in up] + [(u, v + r.uniform(0.006, 0.03)) for u, v in up[::-1]], y - 0.002, O + "dam_salt")


def S_height(x):
    """How high the street is at x."""
    return next((za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(STREET, STREET[1:]) if xa <= x <= xb), 0.0)


def streak(p, r, x, y, w, mat, h=0.3):
    """A horizontal stroke of light on the wet floor, broken off at both ends."""
    a, b, h = x - w / 2, x + w / 2, h * r.uniform(0.6, 1.3)
    d = lambda: min(0.35 * w, r.uniform(0.02, 0.22))
    q = [(a, y - h * 0.1), (a + d(), y - h / 2), (b - d(), y - h / 2), (b, y + h * r.uniform(-0.2, 0.2)), (b - d(), y + h / 2), (a + d(), y + h / 2)]
    p.poly([(u, v, 0.006) for u, v in q], mat)


def pool(p, r, x, wide, mats=("wet_brown", "wet_orange", "wet_gold", "wet_hot"), film=True, eye=13.0, front=-1.36, back=2.78):
    """What one lamp leaves on the street: a column cut into level strokes, frayed at both sides, its heart nearly white. eye: the middle of the
    picture from which the column stands upright, as a mirror image does. x: its middle at the depth 0."""
    X0 = x
    for m, k, full, thick in ((0, 2.2, 0.92, 0.34), (1, 1.45, 0.74, 0.20), (2, 1.0, 0.66, 0.24), (3, 0.55, 0.36, 0.15)):
        if m == 0 and not film:
            continue
        y, c = back, x
        while y > front:
            h = min(thick * r.uniform(0.35, 1.5), y - front + 0.04); x = eye + (X0 - eye) * (16 + y - h / 2) / 16
            if r.random() < full:
                c = x + r.uniform(-0.09, 0.09) * wide; a, b, d, e = wide * k / 2 * r.uniform(0.45, 1.2), wide * k / 2 * r.uniform(0.45, 1.2), r.uniform(0.0, 0.10) * min(1, wide), r.uniform(0.0, 0.10) * min(1, wide)
                p.poly([(c - a, y - h, 0.004 + 0.002 * m), (c + b - e, y - h, 0.004 + 0.002 * m), (c + b, y, 0.004 + 0.002 * m), (c - a + d, y, 0.004 + 0.002 * m)], O + mats[m])
            y -= h
    for _ in range(round(9 * wide)):                                        # thin strokes that have come loose
        s, y = r.choice((-1, 1)), r.uniform(front + 0.06, back - 0.18); streak(p, r, eye + (X0 - eye) * (16 + y) / 16 + s * wide * r.uniform(0.55, 1.35), y, wide * r.uniform(0.15, 0.6), O + mats[r.choice((1, 1, 2))], 0.07)


def wet(r):
    """What the lamps leave on the wet street, and between them the evening sky and the dark houses."""
    with S.part("sky on the wet street", sun=0, cast=0, floor=1, line=0) as p:
        for x0, x1, n in ((8.6, 16.2, 22), (4.6, 8.6, 8), (22.8, 26, 5), (-7, -2, 6)):
            for _ in range(n):
                w = min(r.uniform(1.4, 4.6), (x1 - x0) * 0.8); streak(p, r, r.uniform(x0 + w / 2, x1 - w / 2), r.uniform(-1.3, 2.7), w, O + r.choice(("wet_violet", "wet_violet", "wet_pale")), 0.32)
        for x, w in ((6.95, 0.45), (8.55, 0.6), (16.6, 0.9), (17.6, 0.7), (23.3, 0.5), (7.6, 0.4), (3.5, 0.3), (20.6, 0.4)):
            y = 2.75
            while y > -1.3:                                                 # posts and walls stand on their heads in it
                h = r.uniform(0.12, 0.6); c = 12.5 + (x - 12.5) * (16 + y - h / 2) / 16 * 0.95 + r.uniform(-0.05, 0.05)
                if r.random() < 0.85:
                    p.poly([(c - w / 2 * r.uniform(0.8, 1.2), y - h, 0.004), (c + w / 2 * r.uniform(0.8, 1.2), y - h, 0.004), (c + w / 2, y, 0.004), (c - w / 2, y, 0.004)], O + "wet_dark")
                y -= h
    amber, green = ("wet_brown", "wet_orange", "wet_gold", "wet_hot"), ("wet_green_b", "wet_green_b", "wet_green", "wet_green")
    with S.part("light on the wet street", sun=0, cast=0, floor=1, line=0) as p:
        for x, w, m, film, eye, y0, y1 in ((4.25, 0.95, amber, True, 11.55, -1.36, 2.78), (6.0, 1.1, amber, True, 11.55, -1.36, 2.78), (18.6, 1.5, amber, True, 15, -1.2, 2.3), (21.0, 1.1, amber, True, 16, -1.36, 1.7), (-3.4, 0.7, amber, True, 11.55, -1.36, 2.78),
                                           (9.8, 0.95, amber, False, 13, -0.9, 0.7), (14.3, 0.8, amber, False, 15, 0.0, 1.4), (11.9, 1.1, green, False, 14, -1.3, 0.5), (15.4, 0.6, green, False, 16, -0.8, 0.3), (12.5, 0.7, green, False, 14, 1.3, 2.3), (7.6, 0.6, amber, False, 12, 0.9, 1.9)):
            pool(p, r, x, w, m, film, eye, y0, y1)


# ================================================================== the left house
def fit(x):
    """The stand is a quarter narrower than in the drawing and stands further right: the wall between two rooms covers all up to x 3.5."""
    return 3.6 + (x + 0.42) * 0.75


def stand():
    """The noodle stand: a warm room behind a counter."""
    g, r = "L", random.Random(11); X0, P0, B0 = globals()["X"], globals()["P"], globals()["box_of"]
    X = lambda *q: fit(X0(*q)); P = lambda *q: (fit(P0(*q)[0]), P0(*q)[1]); box_of = lambda *q: (fit(B0(*q)[0]), fit(B0(*q)[1]), *B0(*q)[2:])
    x0, x1, top, sill = fit(-0.42), fit(4.05), 4.0, 1.15
    with S.part("stand, room", sun=0, cast=0) as p:
        p.box(x0, x1, 3.88, 4.0, 0, 4.1, O + "room"); p.box(x0 - 0.1, x0, 2.0, 4.0, 0, 4.1, O + "room_b"); p.box(x1 - 0.02, x1 + 0.1, 2.0, 4.0, 0, 4.1, O + "room"); p.box(x0, x1, 2.0, 4.0, 4.0, 4.1, O + "room")
        p.box(*box_of(g, 246, 612, 262, 716, 3.8)[:2], 3.74, 3.88, 0, 4.0, O + "room_b")
        a, b, c, d = box_of(g, 274, 653, 330, 716, 3.7); p.box(a, x1, 3.4, 3.88, 0, d, O + "cabinet_b", front=O + "cabinet")
        a, b, c, d = box_of(g, 283, 622, 330, 652, 3.8); p.box(a, x1, 3.78, 3.88, c + 0.05, d, O + "room_c"); p.mark(rect(a + 0.35, x1 - 0.05, c + 0.09, d - 0.10), 3.78, O + "cabinet"); p.mark([(a + 0.06, c + 0.05), (a + 0.30, c + 0.05), (a + 0.26, c + 0.17), (a + 0.04, c + 0.17)], 3.78, O + "room_b")
        for a, b in ((33, 62), (79, 112), (116, 147), (149, 171)):          # what there is to eat today
            a, b, c, d = box_of(g, a, 606, b, 632, 2.2); p.box(a, b, 2.2, 2.21, c, d + 0.1, O + "paper"); p.mark(rect(a + 0.03, b - 0.03, c + 0.01, c + 0.05), 2.2, O + "gold_p")
        a, b, c, d = box_of(g, 30, 645, 45, 716, 3.8); p.wire([(a, 3.86, c), (a, 3.86, d), (b, 3.86, d)], 0.4)
        p.mark(rect(fit(-0.30), fit(0.55), 1.15, 2.3), 3.88, O + "room_d"); p.mark(rect(fit(2.1), fit(2.9), 1.15, 2.95), 3.88, O + "room_d")
    with S.part("stand, light in the room", sun=0, cast=0, line=0) as p:
        q = P(g, 100, 660, 3.5); glow(p, q[0], q[1], 3.52, 1.3, 0.9, O + "glow"); q = P(g, 300, 690, 3.3); glow(p, q[0], q[1], 3.3, 1.2, 0.9, O + "glow")
    cook(g)
    with S.part("stand, posts", line=0.72) as p:
        a = X(g, 322, 1.9); p.box(a, x1 + 0.03, 1.9, 2.1, 0, 4.05, O + "shutter_side"); p.mark(rect(a + 0.012, a + 0.05, 0, 4.0), 1.9, O + "post_p")
        p.box(x0 - 0.06, x0 + 0.09, 1.9, 2.1, 0, 4.05, O + "shutter_side"); p.mark(rect(x0 + 0.045, x0 + 0.08, 0, 4.0), 1.9, O + "post_p")
    with S.part("stand, beams", line=0.72, sun=0, cast=0) as p:
        a, b, c, d = box_of(g, -90, 487, 340, 537, 2.05); p.box(a, x1 + 0.02, 2.04, 2.12, Z(g, 537, 2.05), 4.1, O + "plank")
        for q in (4.4, 5.2, 5.9, 6.5):
            p.wire([(q, 2.03, 3.5), (q, 2.03, 3.98)], 0.45)
        z = Z(g, 533, 1.9); p.box(x0 - 0.12, x1 + 0.02, 1.86, 2.04, z - 0.05, z + 0.07, O + "room_c"); p.mark(rect(x0 - 0.12, x1 + 0.02, z + 0.02, z + 0.07), 1.86, O + "gold_p")
        z = Z(g, 503, 1.7); p.box(-2.9, X(g, 347, 1.6), 1.60, 1.72, z - 0.04, z + 0.06, O + "room_c"); p.mark(rect(-2.9, X(g, 347, 1.6), z - 0.04, z - 0.005), 1.60, O + "gold_p")
    tube(S, "stand, tube", X(g, 128, 1.75), X(g, 246, 1.75), Z(g, 509, 1.75), 1.74, 0.9, 0.42, 0.065)
    with S.part("stand, cloth", line=0.72, sun=0, cast=0) as p:
        t, low = Z(g, 541, 1.8), Z(g, 611, 1.8)
        for i, (a, b) in enumerate(((-6, 40), (43, 126), (129, 232), (235, 322))):
            a, b = X(g, a, 1.8), X(g, b, 1.8)
            p.extrude([(a + 0.02, low + r.uniform(0, 0.015)), (b - 0.015, low), (b, t), (a, t)], "xz", 1.78, 1.80, O + "cloth")
            n = max(1, round((b - a) / 0.42))
            for j in range(n + 1):                                          # the loops it hangs by
                q = a + (b - a) * j / n; p.box(max(a, q - 0.06), min(b, q + 0.06), 1.785, 1.80, t, t + 0.10, O + "cloth")
            for u, h in ((0.12, 0.75), (0.9, 0.62)):
                q = a + (b - a) * u; p.mark([(q, t), (q + 0.045, t), (q + 0.025, t - (t - low) * h), (q + 0.012, t - (t - low) * h)], 1.78, O + "cloth_fold")
        a, b = X(g, 43, 1.8), X(g, 322, 1.8)
        p.mark([(a - 0.35, low + 0.02), (a + 0.05, low + 0.02), (a + 0.16, low + 0.35), (a + 0.05, t - 0.1), (a - 0.35, t - 0.1)], 1.779, O + "cloth_hot"); p.mark([(b, low + 0.02), (b - 0.42, low + 0.02), (b - 0.52, low + 0.35), (b - 0.42, t - 0.1), (b, t - 0.1)], 1.779, O + "cloth_hot")
    (bx, bz), (_, tz) = P(g, 181, 604, 1.75), P(g, 181, 556, 1.75); S.figure("bowl on the cloth", "bowl", bx, 1.77, bz, tz - bz, dict(mid=O + "bowl_print", light=O + "bowl_print", deep=O + "bowl_print", line=O + "bowl_print"), reads=1)
    with S.part("stand, counter", line=0.72, sun=0) as p:
        a, b = X(g, 17, 1.5), X(g, 323, 1.5)
        p.box(a, b, 1.55, 2.0, 0, sill - 0.08, O + "counter"); p.box(a - 0.05, b + 0.05, 1.38, 2.6, sill - 0.10, sill + 0.03, O + "counter_edge", top=O + "stool_top"); p.mark(rect(a - 0.05, b + 0.05, sill - 0.012, sill + 0.03), 1.38, O + "gold_p")
        p.box(a, b, 1.52, 1.55, 0, 0.16, O + "counter"); wood_wires(p, a, b, 0.16, sill - 0.1, 1.55, 0.345)
    with S.part("stand, shade under the counter", sun=0, cast=0, line=0) as p:
        p.mark(rect(a, b, sill - 0.34, sill - 0.10), 1.55, O + "shade", 0.012)
    for which, name, when in (((77, 163, 247), "", 0),):
        with S.part("stools" + name, line=0.72, sun=0, when=when) as p:
            for q in which:
                q = X(g, q, 1.1); z = Z(g, 757, 1.1)
                p.box(q - 0.32, q + 0.32, 0.92, 1.24, z - 0.12, z + 0.05, O + "stool", top=O + "stool_top"); p.mark(rect(q - 0.32, q + 0.32, z + 0.005, z + 0.05), 0.92, O + "gold_p")
                for s in (-1, 1):
                    for y, k in ((0.96, 1.0), (1.20, 0.94)):
                        p.extrude([(q + s * 0.19 * k, z - 0.12), (q + s * 0.27 * k, z - 0.12), (q + s * 0.32 * k, 0), (q + s * 0.23 * k, 0)], "xz", y - 0.035, y + 0.035, O + "stool")
                p.box(q - 0.25, q + 0.25, 0.97, 0.99, 0.24, 0.29, O + "stool")
        with S.part("stools, shade" + name, when=when, sun=0, cast=0, line=0, floor=1) as p:
            for q in which:
                q = X(g, q, 1.1); p.poly([(q + 0.42 * math.cos(math.tau * i / 20), 1.15 + 0.34 * math.sin(math.tau * i / 20), 0.008) for i in range(20)], O + "shade")
    with S.part("on the counter", sun=0, cast=0) as p:
        for a, n in ((5.83, 4), (6.17, 4)):                                 # clean bowls
            k, z, s = 0.17 if a < 6 else 0.15, sill + 0.03, 0.068       # a stack is one drawing
            L = [(a + k * 0.45, z)]
            for i in range(n):
                L += [(a + k * 0.84, z + s * i + 0.045), (a + k, z + s * i + 0.095), (a + k * (1.0 if i == n - 1 else 0.86), z + s * i + (0.112 if i == n - 1 else 0.098))]
            p.extrude(L + [(2 * a - u, v) for u, v in L[::-1]], "xz", 1.75, 1.77, O + "bowl_white")
            for i in range(n):
                q = z + s * i; p.mark([(a + k * 0.05, q + 0.004), (a + k * 0.45, q + 0.004), (a + k * 0.82, q + 0.045), (a + k * 0.96, q + 0.088), (a + k * 0.5, q + 0.075)], 1.75, O + "bowl_shade")
                if i:
                    p.mark(rect(a - k * 0.84, a + k * 0.84, q + 0.022, q + 0.034), 1.748, O + "bowl_line")
        for a in (291,):                                                    # chopsticks
            a = X(g, a, 1.7); p.box(a - 0.10, a + 0.10, 1.62, 1.80, sill + 0.03, sill + 0.26, O + "stool")
            p.mark([(a - 0.10, sill + 0.255), (a + 0.10, sill + 0.255), (a + 0.115, sill + 0.45), (a - 0.115, sill + 0.45)], 1.72, O + "room_d")
            for d in (-0.075, -0.045, -0.015, 0.015, 0.045, 0.075):
                h = 0.44 + 0.025 * math.cos(97 * d); p.mark([(a + d - 0.008, sill + 0.255), (a + d + 0.008, sill + 0.255), (a + d * 1.3 + 0.009, sill + h), (a + d * 1.3 - 0.009, sill + h)], 1.715, O + "gold_p")
    for i, q in enumerate((47, 301)):
        lantern(S, f"lantern {i + 1}", X(g, q, 1.25), 1.25, Z(g, 598, 1.25), Z(g, 523, 1.25) - Z(g, 598, 1.25), 0.355)


def cook(g):
    x, z = 5.08, P(g, 183, 714, 2.5)[1]; h = (P(g, 183, 630, 2.5)[1] - z) * 1.0
    dark = O + "figure_line"
    for i, (n, *c) in enumerate((("shirt", "shirt_deep", "shirt_mid", "shirt_light", None), ("apron", "apron_deep", "apron_mid", "apron_light", None), ("skin", "skin_deep", "skin_mid", "skin_light", None), ("lines", "hair", "hair", "hair", None), ("arm", "skin_deep", "skin_mid", "shirt_light", None))):
        S.figure(f"cook, {n}", f"cook_{n}", x, 2.5 - 0.012 * i, z, h, dict(deep=O + c[0], mid=O + c[1], light=O + c[2], line=dark))
    q = 0.66 * h
    S.figure("pot", "cook_pot", x - 0.92 * h, 2.2, 1.17, q, dict(deep=O + "pot_deep", mid=O + "pot_mid", light=O + "pot_light", line=dark))
    S.figure("steam", "steam", x - 0.88 * h, 2.6, 1.17 + 0.40 * h, 0.78 * h, dict(deep=O + "steam_a", mid=O + "steam_b", light=O + "steam_c"))


def left_house():
    g, r = "L", random.Random(5)
    # ---------------------------------------------------------- the ground floor beside the stand, the shutter
    with S.part("left house, ground floor") as p:
        a = 3.52; p.box(-9, a, 1.95, 6, 0, 4.2, O + "plaster", skip="b"); shade_under(p, r, -9, a, 4.1, 1.95, 0.7); p.box(-9, a, 1.93, 1.95, 0, 1.25, O + "foot", skip="kb")
        flake(p, r, 2.75, 1.62, 0.42, 0.46, 2, y=1.95, mat="plaster_off"); flake(p, r, 0.35, 2.75, 0.5, 0.36, 2, y=1.95, mat="plaster_off"); crack(p, r, 0.9, 3.9, 1.95, 0.9); runs(p, r, -5, a, 4.1, 1.95, O + "plaster_drip", 11, 0.9); runs(p, r, -5, a, 1.25, 1.93, O + "foot_drip", 10, 0.6); moss(p, r, -4, a, 0, 1.93, 9, 0.35)
        x0, x1 = 6.99, X(g, 652, 2.5)
        p.box(x0, x1, 2.62, 5.0, 0, 4.4, O + "block", skip="f")
        p.box(X(g, 641, 2.45), x1, 2.42, 2.62, 0, 3.52, O + "shutter_side"); p.box(x0 - 0.02, x0 + 0.05, 2.42, 2.62, 0, 3.5, O + "shutter_side")
        z = Z(g, 538, 2.4)
        p.box(x0 - 0.02, x1, 2.36, 2.62, z, 4.2, O + "steel", front=O + "steel"); p.box(x0 - 0.02, x1 + 0.03, 2.28, 2.62, z - 0.05, z + 0.08, O + "shutter_side")
        for q in (560,):
            q = 7.5; p.wire([(q, 2.35, z + 0.08), (q, 2.35, 4.2)], 0.6)
        runs(p, r, x0, x1, 4.15, 2.36, O + "side_drip", 8, 0.45, 0.05)
    with S.part("shutter") as p:
        x0, x1, z1 = 7.01, X(g, 641, 2.5), Z(g, 538, 2.5)
        slats(p, r, x0, x1, 0, z1, 2.56, 18)
        spots = ((560, 581, .22), (608, 690, .42), (590, 728, .26), (618, 712, .22), (590, 765, .34), (604, 786, .46), (560, 792, .40), (622, 750, .2), (540, 803, .16), (470, 690, .12), (400, 782, .16), (436, 803, .2))
        rust(p, r, x0, x1, 0, z1 / 18, 18, 2.52, [(*P(g, a, b, 2.5), k) for a, b, k in spots if a > 585], O + "shutter_rust")
        runs(p, r, x0, x1, z1, 2.52, O + "shutter_wet", 3, 1.6, 0.12); runs(p, r, x0, x1, 1.6, 2.52, O + "shutter_wet", 2, 1.0, 0.10)
    with S.part("shutter, shade over it", sun=0, cast=0, line=0) as p:
        shade_under(p, r, x0, x1, z1, 2.50, 0.42, "shade_soft"); shade_under(p, r, x0, x1, z1, 2.49, 0.2, "shade_soft")
    # ---------------------------------------------------------- its end at the gap: plaster, drain pipes, a box
    with S.part("left house, end") as p:
        x0, x1 = X(g, 652, 2.5), X(g, 686, 2.5)
        p.box(x0, x1, 2.5, 5.0, 0, 4.3, O + "plaster", right=O + "side", skip="b"); z = Z(g, 716, 2.5); shade_under(p, r, x0, x1, 4.2, 2.5, 0.75)
        p.box(x0, x1, 2.485, 2.5, 0, z, O + "foot", skip="kb"); p.mark(rect(x0, x1, 3.05, 3.12), 2.5, O + "plaster_dirt")
        a, b = P(g, 663, 690, 2.5); flake(p, r, a, b, 0.32, 0.55, 2, 0.06, y=2.5, mat="plaster_off")
        runs(p, r, x0, x1, 4.1, 2.5, O + "plaster_drip", 5, 1.5, 0.08); specks(p, r, x0, x1, 1.4, 3.9, 2.5, O + "plaster_drip", 9); runs(p, r, x0, x1, z, 2.485, O + "foot_drip", 4, 0.8, 0.08); moss(p, r, x0, x1, 0, 2.485, 5, 0.34); damp(p, r, x0, x1, z - 0.01, 0.16, 2.484, O + "foot_drip"); [flake(p, r, u, v, 0.14, 0.2, 1, 0.04, y=2.5) for u, v in ((x0 + 0.2, 1.75), (x1 - 0.16, 1.45))]
    with S.part("left house, drain pipes", line=0.72) as p:
        x0, x1 = X(g, 655, 2.4), X(g, 662, 2.4)
        pipe(p, [(x1, 2.40, 4.2), (x1, 2.40, 3.2), (x0 - 0.1, 2.40, 3.2)], 0.05, turn=0.1, collars=(((x1, 2.4, 3.75), (0, 0, 1)),))
        x = X(g, 690, 2.7); pipe(p, [(x + 0.28, 2.75, 4.0), (x + 0.02, 2.75, 3.7), (x + 0.02, 2.75, 0)], 0.075, turn=0.12, collars=[((x + 0.02, 2.75, q), (0, 0, 1)) for q in (3.35, 2.4, 0.75)])
        pipe(p, [(x + 0.2, 3.3, 3.95), (x + 0.2, 3.3, 0)], 0.07, collars=[((x + 0.2, 3.3, q), (0, 0, 1)) for q in (3.1, 1.6)]); p.cyl((x, 2.75, 3.12), (x + 0.24, 2.75, 3.12), 0.085, O + "pipe", 10)
        p.box(x + 0.06, x + 0.40, 2.62, 3.5, 0, 1.15, O + "side", right=O + "block_dark"); p.box(x + 0.03, x + 0.43, 2.59, 3.53, 1.15, 1.2, O + "block")
    # ---------------------------------------------------------- roofs over both
    caster("sun: roofs on the left", (-9, 6.65, 1.0, 2.6, 4.05, 4.12), (6.8, 9.05, 1.62, 5.2, 4.0, 4.1), (-9, 4.4, 3.45, 8.0, 6.18, 6.26))
    with S.part("awning of the stand", line=0.72, cast=0) as p:
        a, b = ((q[0] + 2.9, q[1]) for q in (P(g, 299, 478, 1.0), P(g, 330, 441, 2.6)))
        c, y = 3.5, 1.68; h = a[1] + (b[1] - a[1]) * (y - 1.0) / 1.62      # left of c the roof ends further back: there the wall between two rooms may stand before it
        tin(p, (c, 1.0, a[1]), (a[0], 1.0, a[1]), (b[0] + 0.1, 2.62, b[1]), (c, 2.62, b[1]), r); tin(p, (-9, y, h), (c, y, h), (c, 2.62, b[1]), (-9, 2.62, b[1]), r)
        put(p, [(c, 1.0, a[1]), (c, y, h), (c, y, a[1] - 0.12), (c, 1.0, a[1] - 0.12)], O + "tin_dark", (-1, 0, 0)); p.box(-9, c, y + 0.05, y + 0.13, h - 0.20, h - 0.06, O + "tin_dark")
        put(p, [(a[0], 1.0, a[1]), (b[0] + 0.1, 2.62, b[1]), (b[0] + 0.1, 2.62, a[1] - 0.12), (a[0], 1.0, a[1] - 0.12)], O + "tin_dark", (1, 0, 0))
        for x in (X(g, 340, 1.9) + 2.9,):                                     # brackets
            p.extrude([(1.05, a[1] - 0.12), (1.2, a[1] - 0.12), (2.0, a[1] - 0.55), (2.0, a[1] - 0.72)], "yz", x - 0.05, x + 0.05, O + "tin_dark")
        p.box(c, a[0], 1.05, 1.13, a[1] - 0.20, a[1] - 0.06, O + "tin_dark")
    with S.part("roof over the shutter", line=0.72, cast=0) as p:
        a0, a1, b0, b1 = P(g, 330, 480, 1.5), P(g, 700, 480, 1.5), P(g, 352, 458, 2.8), P(g, 690, 458, 2.8); a0, b0 = (a0[0] + 2.9, a0[1]), (b0[0] + 2.9, b0[1])
        tip = (X(g, 727, 1.5), 1.5, a0[1] - 0.16)
        tin(p, (a0[0], 1.5, a0[1]), (a1[0], 1.5, a1[1]), (b1[0], 2.8, b1[1]), (b0[0], 2.8, b0[1]), r, 0.5)
        put(p, [(a1[0], 1.5, a1[1]), tip, (tip[0], 5.3, tip[2]), (b1[0], 5.3, b1[1]), (b1[0], 2.8, b1[1])][:0] or [(a1[0], 1.5, a1[1]), tip, (b1[0], 2.8, b1[1])], O + "rust", (0.5, -0.6, 1))
        put(p, [tip, (tip[0], 5.4, tip[2]), (b1[0], 5.4, b1[1]), (b1[0], 2.8, b1[1])], O + "roof_end", (1, 0, 0.6))
        put(p, [(a0[0], 1.5, a0[1] - 0.05), (a1[0], 1.5, a1[1] - 0.05), tip, (tip[0], 1.5, tip[2] - 0.07), (a0[0], 1.5, tip[2] - 0.07)], O + "tin_dark"); put(p, [(a0[0], 1.5, tip[2] - 0.07), (tip[0], 1.5, tip[2] - 0.07), (tip[0], 5.4, tip[2] - 0.07), (a0[0], 5.4, tip[2] - 0.07)], O + "tin_dark", (0, 0, -1))
        put(p, [tip, (tip[0], 5.4, tip[2]), (tip[0], 5.4, tip[2] - 0.07), (tip[0], 1.5, tip[2] - 0.07)], O + "tin_edge", (1, 0, 0))
    with S.part("parapet over the shutter") as p:
        a, b, c, d = P(g, 456, 420, 3.0), P(g, 668, 420, 3.0), P(g, 690, 458, 3.0), P(g, 456, 460, 3.0)
        q = P(g, 330, 441, 3.2); p.box(q[0], d[0], 3.2, 5.2, 4.3, q[1], O + "block", top=O + "block_dark"); p.box(q[0], d[0], 3.14, 5.2, q[1], q[1] + 0.06, O + "block", front=O + "ledge", top=O + "block_dark"); runs(p, r, q[0], d[0], q[1], 3.2, O + "block_drip", 4, 0.3, 0.05)
        p.extrude([(d[0], 4.3), (c[0], 4.3), (c[0], c[1]), b, (d[0], b[1])], "xz", 3.0, 5.2, O + "block"); p.box(d[0] - 0.04, b[0] + 0.05, 2.94, 5.24, b[1] - 0.02, b[1] + 0.07, O + "block", front=O + "ledge", top=O + "block_dark")
        runs(p, r, d[0] + 0.1, b[0], b[1] - 0.02, 3.0, O + "block_drip", 14, 0.45, 0.06)
        for q in (5.4, 6.7, 7.6):
            p.wire([(q, 2.99, 4.5), (q, 2.99, b[1])], 0.45)
        a, b = P(g, 456, 397, 5.0), P(g, 536, 397, 5.0); p.extrude([(a[0], 4.9), (b[0] + 0.2, 4.9), (b[0], b[1]), a], "xz", 5.0, 7.5, O + "block_dark")
    # ---------------------------------------------------------- the upper floor
    with S.part("upper floor", line=0.72) as p:
        x1, z0, z1 = X(g, 404, 4.0), 4.3, Z(g, 341, 4.0)
        p.box(-9, x1, 4.0, 6.6, z0, z1, O + "wall", right=O + "side", skip="b")
        runs(p, r, -5, x1, z1 - 0.28, 4.0, O + "wall_drip", 22, 1.1, 0.09); runs(p, r, -5, x1, 5.2, 4.0, O + "wall_drip", 7, 0.5, 0.06); specks(p, r, -4, x1, 4.8, 6.2, 4.0, O + "wall_drip", 30, 0.05)
        flake(p, r, *P(g, 180, 392, 4), 0.35, 0.2, 1, y=4.0, mat="wall_off"); flake(p, r, *P(g, 60, 425, 4), 0.5, 0.2, 2, y=4.0, mat="wall_off"); flake(p, r, *P(g, 300, 432, 4), 0.4, 0.16, 1, y=4.0, mat="wall_off")
        runs(p, r, -5, x1, z1 - 0.28, 4.0, O + "wall_drip", 9, 2.0, 0.04); shade_under(p, r, -9, x1, z1, 4.0, 0.30); [crack(p, r, x, z, 4.0, s) for x, z, s in ((-0.25, 6.0, 1.1), (4.15, 6.1, 0.8), (-2.2, 5.9, 1.2))]
        for q in (212, 160 - 175):
            q = X(g, q, 4); p.wire([(q, 3.99, z0), (q, 3.99, z1)], 0.5)
        a, b, c, d = box_of(g, 220, 346, 343, 412, 3.95)                    # a dark window
        p.box(a - 0.07, b + 0.07, 3.90, 4.0, c - 0.07, d + 0.05, O + "frame", front=O + "frame"); p.mark(rect(a, b, c, d), 3.90, O + "glass")
        m = (a + b) / 2; p.box(m - 0.05, m + 0.05, 3.84, 3.90, c, d, O + "frame"); q = c + (d - c) * 0.47; p.box(a, b, 3.86, 3.90, q - 0.035, q + 0.035, O + "frame"); p.box(a - 0.12, b + 0.12, 3.80, 4.0, c - 0.14, c - 0.06, O + "ledge")
    with S.part("upper floor, pipes", line=0.72) as p:
        z = lambda *q: [(P(g, a, b, 3.85)[0], 3.85, P(g, a, b, 3.85)[1]) for a, b in q]
        a = z((-420, 368), (106, 368), (117, 417), (222, 417), (229, 436), (251, 436)); pipe(p, a, 0.078, turn=0.2, collars=[(z(q)[0], (1, 0, 0)) for q in ((98, 368), (123, 417), (203, 417), (247, 436), (0, 368))])
        a = z((157, 343), (157, 440)); pipe(p, a, 0.062, collars=[(z(q)[0], (0, 0, 1)) for q in ((157, 352), (157, 433))]); q = z((157, 417))[0]; p.box(q[0] - 0.12, q[0] + 0.12, 3.74, 3.95, q[2] - 0.12, q[2] + 0.12, O + "pipe")
        a = z((213, 343), (213, 440)); pipe(p, [(a[0][0], 3.95, a[0][2]), (a[1][0], 3.95, a[1][2])], 0.03)
    unit(g)
    with S.part("upper roof", line=0.72, cast=0) as p:
        a0, a1, b0, b1 = P(g, 0, 339, 3.4), P(g, 424, 339, 3.4), P(g, 0, 320, 4.8), P(g, 402, 320, 4.8)
        tin(p, (-9, 3.4, a0[1]), (a1[0], 3.4, a1[1]), (b1[0], 4.8, b1[1]), (-9, 4.8, b0[1]), r, 0.62)
        low = Z(g, 372, 3.4)
        E, F, far = (a1[0] + 0.36, 3.75, low + 0.22), (b1[0], 4.8, b1[1]), 7.0
        put(p, [(a1[0], 3.4, a1[1]), E, (E[0], far, E[2]), (F[0], far, F[2]), F], O + "roof_end", (1, 0, 0.6)); put(p, [E, (E[0], far, E[2]), (E[0], far, E[2] - 0.08), (E[0], E[1], E[2] - 0.08)], O + "tin_edge", (1, 0, 0)); put(p, [(a1[0], 3.4, a1[1]), E, (E[0], E[1], E[2] - 0.08), (a1[0], 3.4, a1[1] - 0.09)], O + "tin_edge", (1, -1, 0))
        for i in range(1, 6):
            y = E[1] + (far - E[1]) * i / 6; p.wire([(E[0], y, E[2] + 0.01), (F[0], max(y, 4.9), F[2] + 0.01)], 0.5)
        put(p, [(-9, 3.4, a1[1] - 0.06), (a1[0], 3.4, a1[1] - 0.06), (a1[0], far, a1[1] - 0.06), (-9, far, a1[1] - 0.06)], O + "tin_dark", (0, 0, -1))
        p.box(-9, b1[0] + 0.05, 4.76, 7.0, b1[1] - 0.1, b1[1] + 0.07, O + "block", front=O + "ledge")
    with S.part("block on the roof") as p:
        a, b, c, d = box_of(g, -420, 287, 192, 322, 6.4); p.box(a, b, 6.4, 9.5, 6.3, d, O + "block", right=O + "block_dark", skip="b")
        for q in (40, 78, 108, 150, 170):
            q = X(g, q, 6.4); p.wire([(q, 6.39, 6.4), (q, 6.39, d)], 0.5)
        p.mark(rect(X(g, 108, 6.4), X(g, 152, 6.4), 6.4, d - 0.03), 6.4, O + "block_dark"); runs(p, r, a, b, d, 6.4, O + "block_drip", 16, 0.5, 0.05)
        p.box(a, X(g, 236, 6.2), 6.15, 9.6, d, Z(g, 279, 6.2), O + "block_dark"); u, v = P(g, 42, 267, 6.5), P(g, 232, 267, 6.5); p.box(u[0], v[0], 6.6, 9.3, d, v[1], O + "block_dark")
        p.extrude([(b, 6.3), (X(g, 262, 6.6), 6.3), (X(g, 262, 6.6), Z(g, 290, 6.6)), (X(g, 240, 6.6), Z(g, 281, 6.6)), (b, Z(g, 281, 6.6))], "xz", 6.5, 9.4, O + "block_dark")
        for a, b, q in ((190, 285, 6.95), (275, 314, 6.9)):                 # boards and tins that somebody left there
            p.box(X(g, a, 5.6), X(g, b, 5.6), 5.4, 5.9, q - 0.12, q, O + "side")
    with S.part("rail on the roof", cast=0) as p:
        z = lambda *q: [(P(g, a, b, 5.8)[0], 5.8, P(g, a, b, 5.8)[1]) for a, b in q]
        pipe(p, z((255, 304), (384, 304), (384, 322)), 0.045, O + "block_dark", 0.12, n=8); a = z((370, 322), (370, 277)); p.cyl(a[0], a[1], 0.035, O + "block_dark", 6); p.cyl((a[1][0], 5.8, a[1][2] - 0.35), (a[1][0], 5.8, a[1][2] - 0.05), 0.055, O + "block_dark", 6)
        for q in (322, 338):
            a = z((q, 304), (q, 322)); p.cyl(a[0], a[1], 0.03, O + "block_dark", 6)


def unit(g):
    """The box that cools a room, on two brackets."""
    x0, x1, z0, z1 = box_of(g, 373, 373, 447, 434, 3.0)
    with S.part("air conditioner") as p:
        p.box(x0, x1, 3.0, 3.75, z0, z1, "unit", front=O + "unit", left=O + "unit_dark", right=O + "unit_side")
        w, h = x1 - x0, z1 - z0
        k = rounded(x0 + 0.05, x1 - 0.05, z0 + 0.05, z1 - 0.05, 0.05); p.wire([(a, 2.99, b) for a, b in k + k[:1]], 0.45)
        cx, cz, q = x0 + w * 0.36, z0 + h * 0.52, h * 0.38
        p.mark(rect(cx - q * 1.12, cx + q * 1.12, cz - q * 1.12, cz + q * 1.12), 3.0, O + "sign_drip"); p.mark(circle(cx, cz, q, 28), 2.99, O + "unit_dark")
        for i in range(9):
            d = q * (-0.8 + 0.2 * i); a = math.sqrt(max(0, q * q - d * d)) * 0.94; p.mark(rect(cx - a, cx + a, cz + d - 0.013, cz + d + 0.013), 2.985, O + "grille")
        p.mark(rect(cx - 0.012, cx + 0.012, cz - q, cz + q), 2.98, O + "grille")
        a = x0 + w * 0.73; k = [(a, z0 + h * 0.67), (a + w * 0.17, z0 + h * 0.67), (a + w * 0.17, z0 + h * 0.84), (a, z0 + h * 0.84), (a, z0 + h * 0.67)]; p.wire([(u, 2.99, v) for u, v in k], 0.5); p.wire([(a, 2.99, z0 + h * 0.31), (a, 2.99, z0 + h * 0.15), (a + w * 0.17, 2.99, z0 + h * 0.15), (a + w * 0.17, 2.99, z0 + h * 0.31)], 0.45)
        p.bolts([(x0 + 0.08, z0 + 0.09), (x1 - 0.08, z0 + 0.09)], 3.0, 0.02)
        p.box(x0 - 0.03, x1 + 0.03, 3.0, 3.75, z0 - 0.07, z0, O + "unit_dark"); p.box(x0 + w * 0.08, x1 - w * 0.12, 3.02, 3.1, z0 - 0.32, z0 - 0.26, O + "unit_dark")
        for x in (x0 + w * 0.17, x1 - w * 0.22):
            p.box(x - 0.045, x + 0.045, 3.02, 4.0, z0 - 0.26, z0 - 0.07, O + "unit_dark")
        pipe(p, [(x0, 3.4, z0 + h * 0.55), (x0 - 0.35, 3.4, z0 + h * 0.55), (x0 - 0.35, 4.0, z0 + h * 0.55)], 0.04, turn=0.08, n=8); pipe(p, [(x1 - w * 0.2, 3.2, z0 - 0.07), (x1 - w * 0.2, 3.2, z0 - 0.5)], 0.03, n=6)


# ================================================================== the right house
def right_house():
    g, r = "R", random.Random(8)
    x0, top = X(g, 1139, 2.6), 5.02
    with S.part("right house, walls", line=0.72) as p:
        xa, xb, xc, xd = (X(g, q, 2.5) for q in (1214, 1586, 1586, 1622))
        p.extrude([(x0, 0), (xa, 0), (xa, 3.4), (xc, 3.4), (xc, 0), (xd, 0), (xd, 3.4), (25.45, 3.4), (25.45, 0), (25.45, -0.3), (28.0, -1.15), (28.0, top), (x0, top)], "xz", 2.6, 9.4, O + "plaster", side=O + "side_low", back=False); p.box(x0 - 0.004, x0, 2.61, 9.5, 0, top, O + "side", skip="rbt")
        zf = Z(g, 712, 2.6); p.box(x0, xa, 2.585, 2.6, 0, zf, O + "foot", skip="kb"); p.box(xc, xd, 2.585, 2.6, 0, zf - 0.05, O + "foot", skip="kb")
        put(p, [(x0 - 0.012, 2.6, 0), (x0 - 0.012, 9.5, 0), (x0 - 0.012, 9.5, 2.2), (x0 - 0.012, 2.6, 2.2)], O + "side", (-1, 0, 0))
        for y in (3.4, 4.6, 6.2, 8.0):                                      # panels of its dark side
            p.wire([(x0 - 0.02, y, 0), (x0 - 0.02, y, top)], 0.55)
        for z in (3.45, 2.2):
            p.wire([(x0 - 0.02, 2.6, z), (x0 - 0.02, 9.5, z)], 0.6)
        W = lambda a, b: P(g, a, b, 2.6)                                    # the plaster has come off
        for a, b, w, h, n in ((1163, 612, 0.52, 0.95, 3), (1160, 588, 0.20, 0.35, 1), (1204, 700, 0.44, 0.60, 1), (1194, 568, 0.16, 0.22, 1), (1186, 598, 0.13, 0.16, 1), (1206, 548, 0.2, 0.2, 1)):
            flake(p, r, *W(a, b), w, h, n, y=2.6, mat="plaster_off" if h > 0.3 else "wall_off")
        runs(p, r, x0 + 0.05, xa - 0.05, 4.72, 2.6, O + "plaster_drip", 3, 2.2, 0.08); runs(p, r, x0, 28, top - 0.3, 2.6, O + "plaster_drip", 40, 1.3, 0.09); specks(p, r, x0, xa, 1.3, 4.2, 2.6, O + "plaster_drip", 34, 0.05)
        runs(p, r, x0, xa, zf, 2.585, O + "foot_drip", 6, 0.8, 0.09); moss(p, r, x0, xa, 0, 2.585, 8, 0.42); damp(p, r, x0, xa, zf - 0.01, 0.2, 2.584, O + "foot_drip"); damp(p, r, x0, xa, 0.0, 0.34, 2.582, O + "foot_low"); specks(p, r, x0, xa, 0.1, 1.1, 2.584, O + "foot_low", 22, 0.05); runs(p, r, xc, xd, 3.3, 2.6, O + "plaster_drip", 5, 1.2, 0.07); specks(p, r, xc, xd, 1.2, 3.2, 2.6, O + "plaster_drip", 10, 0.05); moss(p, r, xc, xd, 0, 2.585, 2, 0.2)
        shade_under(p, r, x0, 28.0, top - 0.02, 2.6, 0.34); shade_under(p, r, x0, xa, 3.42, 2.6, 0.0)
        for x, z, s in ((17.25, 4.4, 1.0), (16.25, 2.2, 0.8), (16.85, 1.15, 0.6), (24.7, 4.7, 1.1), (23.6, 4.7, 0.5)):
            crack(p, r, x, z, 2.6, s)
    with S.part("right house, end at the lane", line=0.72) as p:
        k = rect(25.6, 28.0, 0, 1.0); p.mark([(25.6, -0.2), (28.0, -1.0), (28.0, 0.30), (27.4, 0.34), (27.38, 0.46), (26.7, 0.62), (26.68, 0.70), (25.6, 0.95)], 2.6, O + "foot_low2"); damp(p, r, 25.6, 28.0, 0.28, 0.32, 2.597, O + "plaster_dirt"); flake(p, r, 27.55, 2.7, 0.42, 0.7, 2, y=2.6); flake(p, r, 26.0, 3.9, 0.3, 0.3, 1, y=2.6, mat="wall_off"); crack(p, r, 27.0, 4.6, 2.6, 1.4); moss(p, r, 26.9, 28.0, -0.85, 2.58, 4, 0.3)
        pipe(p, [(28.12, 2.72, 5.1), (28.12, 2.72, -1.0)], 0.07, collars=[((28.12, 2.72, z), (0, 0, 1)) for z in (4.2, 2.3, 0.2)])
    posterette(S, "poster by the shutter", 26.62, 0.95, 2.6, 0.78, -0.04)
    corner(g)
    shop(g, xa, xb, r)
    with S.part("right shutter") as p:
        a, b = xd, 25.45; z1 = Z(g, 552, 2.5)
        p.box(a, a + 0.09, 2.42, 2.6, 0, 3.4, O + "shutter_side"); p.box(b - 0.02, b + 0.08, 2.42, 2.6, 0, 3.4, O + "shutter_side"); p.box(a, b + 0.08, 2.40, 2.6, z1, 3.42, O + "steel"); slats(p, r, a + 0.09, b - 0.02, 0, z1, 2.56, 18)
        rust(p, r, a + 0.1, b - 0.02, 0, z1 / 18, 18, 2.52, ((24.1, 0.35, .3), (24.9, 0.2, .4), (25.2, 0.9, .25), (24.4, 1.5, .2)), O + "shutter_rust")
    roofs(g, r)


def corner(g):
    """Pipes, meters and boxes at the corner by the gap."""
    z = lambda y, *q: [(P(g, a, b, y)[0], y, P(g, a, b, y)[1]) for a, b in q]
    with S.part("pipes at the corner", line=0.72) as p:
        a = z(2.42, (1178, 418), (1178, 503), (1126, 503), (1126, 815)); pipe(p, a, 0.082, turn=0.22, collars=[(z(2.42, q)[0], d) for q, d in (((1178, 459), (0, 0, 1)), ((1170, 503), (1, 0, 0)), ((1126, 646), (0, 0, 1)), ((1126, 746), (0, 0, 1)))])
        a = z(2.40, (1250, 433), (1216, 433), (1212, 461), (1178, 461)); pipe(p, a, 0.075, turn=0.2, collars=((z(2.40, (1185, 461))[0], (1, 0, 0)),))
        a = z(2.45, (1150, 418), (1150, 490), (1128, 500)); pipe(p, a, 0.055, turn=0.12, collars=((z(2.45, (1150, 487))[0], (0, 0, 1)),))
        a = z(3.3, (1062, 488), (1076, 500), (1076, 640)); pipe(p, a, 0.10, turn=0.12, collars=[(z(3.3, q)[0], (0, 0, 1)) for q in ((1076, 520), (1076, 548), (1076, 626))]); a = z(3.2, (1086, 548), (1086, 640)); pipe(p, a, 0.05)
    with S.part("boxes at the corner", line=0.72) as p:
        a, b, c, d = box_of(g, 1096, 636, 1118, 718, 2.9); p.box(a, b, 2.9, 3.7, c, d, "unit", front="unit", left=O + "side", top=O + "side_low"); k = rect(a + 0.05, b - 0.05, c + 0.06, d - 0.06); p.wire([(u, 2.89, v) for u, v in k + k[:1]], 0.45)
        p.box(a - 0.42, a, 3.05, 3.9, c + 0.02, d - 0.04, O + "side", left=O + "block_dark"); p.box(a + 0.06, a + 0.16, 3.0, 3.1, 0, c, O + "block_dark"); p.box(b - 0.12, b - 0.04, 3.0, 3.1, 0, c, O + "block_dark")
        x = a - 0.42
        p.box(x - 0.02, b, 3.2, 4.6, 0, 0.98, O + "block_dark", top=O + "block"); p.box(x - 0.26, x, 3.1, 4.4, 0, 0.82, O + "block_dark", top=O + "block"); p.box(x - 0.62, x - 0.2, 3.0, 4.2, 0, 0.45, O + "block_dark", top=O + "block")
        for q, h in ((x + 0.25, 0.98), (x - 0.42, 0.45)):
            p.wire([(q, 3.19 if h > 0.9 else 2.99, 0), (q, 3.19 if h > 0.9 else 2.99, h)], 0.45)


def shop(g, xa, xb, r):
    """Arms and hands made to measure: two windows in dark steel, a sign, a ledge."""
    B = lambda *q, y=2.5: box_of(g, *q, y)
    with S.part("shop, inside", line=0.72, sun=0, cast=0) as p:
        m = X(g, 1413, 2.5); low = 1.06
        a, b, c, d = B(1220, 574, 1406, 731)                                # the room with the hand: amber, brighter towards the foot
        p.box(xa, m, 3.7, 3.8, 0, 3.4, O + "amber_b"); p.box(xa, m, 2.6, 3.8, c - 0.1, c, O + "amber_d"); p.box(xa - 0.02, xa, 2.6, 3.8, 0, 3.4, O + "amber_a"); p.box(m, m + 0.05, 2.6, 3.8, 0, 3.4, O + "amber_a"); p.box(xa, m, 2.6, 3.8, 3.35, 3.4, O + "amber_a")
        e, f = X(g, 1275, 3.6), X(g, 1400, 3.6)
        p.mark(rect(xa, m, 2.55, 3.4), 3.7, O + "amber_a"); p.mark(rect(e, m, 1.0, 2.55), 3.7, O + "amber_c"); a, b, c, d = B(1287, 603, 1386, 730, y=3.62)
        p.box(a, b, 3.62, 3.7, 1.0, d, O + "amber_d"); p.mark(rect(a, b, 1.0, c + 0.42), 3.62, O + "amber_e"); p.mark(rect(a + 0.02, b - 0.02, d - 0.03, d), 3.62, O + "gold_p")
        a, b, c, d = B(1306, 713, 1362, 731, y=3.0); p.box(a, b, 2.95, 3.3, 1.02, d, O + "room_b", top=O + "gold_dim")
        q = X(g, 1254, 3.2); p.box(xa, q + 0.18, 3.1, 3.7, 1.0, 1.42, O + "room"); p.box(xa, q + 0.05, 3.1, 3.7, 1.42, 1.46, O + "gold_dim"); p.box(xa + 0.22, q - 0.04, 3.2, 3.6, 1.46, 1.74, O + "cabinet_b"); p.mark(rect(xa + 0.05, q + 0.05, 1.08, 1.22), 3.1, O + "room_b")
        # the room with the computer: darker, shelves full of boxes
        p.box(m, xb, 3.9, 4.0, 0, 3.4, O + "dark_room"); p.box(xb - 0.02, xb + 0.02, 2.6, 4.0, 0, 3.4, O + "dark_room"); a, b = X(g, 1424, 3.6), X(g, 1482, 3.6); p.box(b, b + 0.06, 3.5, 3.9, 0, 3.0, O + "shelf")
        for q, boxes in ((622, ((1430, 14, 20), (1458, 24, 22))), (655, ((1430, 24, 26), (1462, 14, 14))), (680, ((1432, 14, 12), (1456, 14, 16))), (705, ((1430, 20, 10),))):
            z = Z(g, q, 3.6); p.box(a, b, 3.5, 3.9, z - 0.04, z, O + "shelf")
            for i, (u, w, h) in enumerate(boxes):
                u, w, h = X(g, u, 3.6), w * 0.0135, h * 0.0125; p.box(u, u + w, 3.55, 3.85, z, z + h, O + ("room_c" if (i + q) % 2 else "shelf"))
        p.mark(rect(X(g, 1490, 3.9), X(g, 1512, 3.9), 0.9, 3.1), 3.9, O + "room"); p.mark(rect(X(g, 1526, 3.9), X(g, 1560, 3.9), 0.9, 3.1), 3.9, O + "room"); p.box(m + 0.05, xb - 0.05, 2.5, 3.4, 1.0, 1.05, O + "shelf");
        for a, w, h, c in ((1436, 0.24, 0.10, "shelf"), (1456, 0.17, 0.25, "cabinet_b"), (1477, 0.19, 0.17, "room_c")):
            a = X(g, a, 2.75); p.box(a, a + w, 2.7, 2.85, 1.05, 1.05 + h, O + c); p.mark(rect(a, a + w, 1.05 + h - 0.03, 1.05 + h), 2.7, O + "gold_p")
    with S.part("shop, light inside", sun=0, cast=0, line=0) as p:
        q = P(g, 1336, 700, 3.5); glow(p, q[0], q[1], 3.5, 1.05, 0.75, O + "glow")
    computer(g)
    (hx, hz), (_, ht) = P(g, 1333, 712, 2.95), P(g, 1333, 612, 2.95)
    S.figure("the hand in the window", "hand", hx, 2.93, hz + 0.02, ht - hz, dict(deep=O + "hand_deep", mid=O + "hand_mid", light=O + "hand_light", line=O + "hand_line"))
    tube(S, "tube over the hand", X(g, 1295, 3.2), X(g, 1366, 3.2), Z(g, 590, 3.2), 3.2, 0.5, 0.5, 0.05)
    tube(S, "tube over the computer", X(g, 1462, 2.4), X(g, 1545, 2.4), Z(g, 551, 2.4), 2.40, 0.7, 0.42, 0.05)
    with S.part("shop, frame", line=0.72) as p:
        m = X(g, 1413, 2.5); lowest = 0.0
        z0, z1 = Z(g, 574, 2.5), Z(g, 548, 2.5)
        b0, b1, c0, c1, q = X(g, 1253, 2.5), X(g, 1261, 2.5), X(g, 1406, 2.5), X(g, 1422, 2.5), X(g, 1346, 2.5)
        holes = [(xa + 0.08, b0, 1.04, z0 - 0.02), (b1, c0, 1.04, z0 - 0.02), (c1, xb - 0.10, 1.04, z0 - 0.02), (xa + 0.08, b0, z0 + 0.06, z1), (b1, q - 0.03, z0 + 0.06, z1), (q + 0.03, c0, z0 + 0.06, z1), (c1, xb - 0.10, z0 + 0.06, z1), (xa + 0.08, c0, 0.0, 0.93), (c1, xb - 0.10, 0.0, 0.93)]
        p.extrude([rect(xa, xb, -0.02, 3.42)] + [rect(*h) for h in holes], "xz", 2.42, 2.62, O + "steel")
        p.mark(rect(xa + 0.1, c0 - 0.02, 1.012, 1.034), 2.42, O + "gold_p"); p.mark(rect(c1 + 0.03, c1 + 1.0, 1.012, 1.034), 2.42, O + "gold_p")
        for a, b, lo, hi in holes[:3]:                                      # light on its edges
            p.mark(rect(b + 0.012, b + 0.03, lo + 0.05, hi - 0.05), 2.42, O + "steel_edge"); p.mark(rect(a + 0.05, b - 0.05, lo - 0.035, lo - 0.015), 2.42, O + "steel_edge")
        p.box(m + 0.14, xb - 0.10, 2.52, 2.62, 0.08, 0.92, O + "cupboard"); p.box(m + 0.14, xb - 0.1, 2.5, 2.62, 0, 0.09, O + "steel")
        for q in (1472, 1526):
            q = X(g, q, 2.5); p.wire([(q, 2.51, 0.09), (q, 2.51, 0.92)], 0.7)
        for q in (1464, 1518, 1568):
            q = X(g, q, 2.5); p.box(q, q + 0.02, 2.49, 2.52, 0.55, 0.68, O + "steel_edge")
    with S.part("shop, glass", sun=0, cast=0, line=0) as p:
        a, b = xa + 0.1, X(g, 1406, 2.5)
        p.mark(rect(a, xb - 0.1, Z(g, 574, 2.5) + 0.07, Z(g, 548, 2.5)), 2.60, O + "tint")
        for q, w in ((18.65, 0.5), (19.4, 0.16), (21.5, 0.42)):
            p.mark([(q, 1.04), (q + w, 1.04), (q + w + 0.9, 3.0), (q + 0.9, 3.0)], 2.58, O + "glass_shine")
    with S.part("shop, wall under the hand") as p:
        a, b = xa + 0.09, X(g, 1406, 2.5); p.box(a, b, 2.48, 2.6, 0, 0.92, O + "plaster", skip="b")
        for q, w, h in ((1272, 0.62, 0.42), (1236, 0.3, 0.2), (1338, 0.3, 0.2), (1398, 0.24, 0.24)):       # the damp has loosened its upper edge
            q = X(g, q, 2.48); L = [c for c in broken(r, q, 0.92, w, h, 2, 0.06)]; p.mark([(min(max(u, a + 0.01), b - 0.01), min(v, 0.915)) for u, v in L], 2.48, O + ("plaster_off" if w > 0.5 else "plaster_dirt"))
        runs(p, r, a, b, 0.92, 2.48, O + "plaster_drip", 9, 0.5, 0.05); p.mark(broken(r, X(g, 1318, 2.48), 0.26, 0.14, 0.18, 1, 0.05), 2.48, O + "plaster_dirt"); specks(p, r, a, b, 0.1, 0.8, 2.48, O + "plaster_drip", 16, 0.05)
        damp(p, r, a, b, 0, 0.17, 2.478, O + "plaster_dirt"); damp(p, r, a, b, 0, 0.09, 2.474, O + "foot_low", False); [flake(p, r, X(g, u, 2.48), v, w, h, 1, 0.035, y=2.476) for u, v, w, h in ((1244, 0.34, 0.16, 0.2), (1376, 0.40, 0.2, 0.16), (1396, 0.24, 0.12, 0.2))]; moss(p, r, a, a + 0.9, 0, 2.48, 3, 0.22)
    with S.part("ledge over the shop") as p:
        a, b, c, d = B(1204, 530, 1590, 541, y=2.2); p.box(a, b, 2.05, 2.62, c, d + 0.02, O + "ledge", bottom=O + "steel"); p.box(b, 25.75, 2.3, 2.62, c + 0.01, d + 0.02, O + "ledge")
        for q in (1290, 1395, 1500):
            q = X(g, q, 2.05); p.wire([(q, 2.04, c), (q, 2.04, d + 0.02)], 0.45)
    with S.part("sign", line=0.72, sun=0) as p:
        a, b, c, d = B(1241, 434, 1584, 524, y=2.2)
        p.box(a, b, 2.2, 2.6, c, d, O + "sign_frame"); k = rounded(a + 0.10, b - 0.10, c + 0.10, d - 0.10, 0.06); p.extrude(k, "xz", 2.17, 2.2, O + "sign"); p.wire([(u, 2.15, v) for u, v in k + k[:1]], 0.7)
        for u, v in ((a + 0.2, c + 0.2), (b - 0.2, c + 0.2), (a + 0.2, d - 0.2), (b - 0.2, d - 0.2)):
            p.mark(circle(u, v, 0.05, 12), 2.17, O + "sign_frame")
        runs(p, r, a + 0.2, b - 0.2, d - 0.10, 2.17, O + "sign_drip", 9, 0.35, 0.03); specks(p, r, a + 0.2, b - 0.2, c + 0.2, d - 0.2, 2.17, O + "sign_drip", 14, 0.03)
    (a0, z0), (a1, z1) = P(g, 1275, 512, 2.15), P(g, 1568, 446, 2.15); h = (a1 - a0) / 4.613
    S.figure("arm on the sign", "arm", (a0 + a1) / 2, 2.15, z0, h, dict(deep=O + "arm", mid=O + "sign_print", light=O + "sign_print", line=O + "sign_print"), reads=1)
    with S.part("telephone box", line=0.72) as p:
        a, b, c, d = B(1593, 650, 1615, 690, y=2.45); p.box(a, b, 2.44, 2.6, c, d, "unit", left=O + "unit_dark"); q = (a + b) / 2; p.box(q - 0.035, q + 0.035, 2.5, 2.56, 0, c, "frame"); p.mark(rect(a + 0.07, b - 0.07, c + 0.30, d - 0.05), 2.44, O + "unit_dark"); p.mark(rect(a + 0.07, b - 0.07, c + 0.23, c + 0.27), 2.44, O + "arm"); p.wire([(u, 2.43, v) for u, v in circle(q, c + 0.13, 0.06, 12)], 0.4)
        z = lambda y, *q: [(P(g, u, v, y)[0], y, P(g, u, v, y)[1]) for u, v in q]
        pipe(p, z(2.5, (1584, 501), (1610, 501), (1616, 478), (1700, 478)), 0.075, turn=0.18, collars=((z(2.5, (1590, 501))[0], (1, 0, 0)), (z(2.5, (1626, 478))[0], (1, 0, 0))))


def computer(g):
    """An old one, seen a little from the side, with green writing."""
    x = lambda q: X(g, q, 2.85)
    z = lambda q: Z(g, q, 2.85)
    with S.part("old computer", sun=0, cast=0) as p:
        f0, f1, lo, hi = x(1497), x(1563), z(701), z(638)
        p.box(f0, f1, 2.85, 3.5, lo, hi, O + "crt", front=O + "crt"); put(p, [(f0, 2.85, lo), (f0, 2.85, hi), (x(1482), 3.4, hi - 0.03), (x(1482), 3.4, lo + 0.02)], O + "crt_side", (-1, -0.3, 0))
        a, b, c, d = f0 + 0.10, f1 - 0.09, lo + 0.13, hi - 0.10; p.extrude([rounded(a, b, c, d, 0.03), rounded(a + 0.05, b - 0.05, c + 0.05, d - 0.05, 0.03)], "xz", 2.835, 2.85, O + "crt_side"); p.mark(rect(a + 0.05, b - 0.05, c + 0.05, d - 0.05), 2.846, O + "screen_dark", 0.002)
        lines = ((0.06, 0.62, 0.90), (0.72, 0.92, 0.90), (0.06, 0.20, 0.74), (0.24, 0.52, 0.74), (0.06, 0.20, 0.60), (0.24, 0.50, 0.60), (0.06, 0.22, 0.44), (0.27, 0.52, 0.46), (0.06, 0.26, 0.28), (0.06, 0.55, 0.12), (0.62, 0.92, 0.12))
        for u0, u1, v in lines:
            w, h = b - a - 0.1, d - c - 0.1; p.mark(rect(a + 0.05 + w * u0, a + 0.05 + w * u1, c + 0.05 + h * v - 0.018, c + 0.05 + h * v + 0.012), 2.840, O + "screen_text", 0.002)
        k0, k1, kz, kl = x(1500), x(1571), z(712), 1.05                     # the keys and the case under it
        p.box(k0, k1, 2.62, 3.5, kl, kz - 0.02, O + "crt"); put(p, [(k0, 2.62, kz - 0.02), (k1, 2.62, kz - 0.02), (f1 + 0.02, 2.84, lo), (f0 - 0.02, 2.84, lo)], O + "crt", (0, -1, 1)); put(p, [(k0, 2.62, kl), (k0, 2.62, kz - 0.02), (f0 - 0.02, 2.84, lo), (x(1482), 3.4, lo), (x(1482), 3.4, kl)], O + "crt_side", (-1, -0.3, 0))
        for i in range(3):
            v = 0.25 + 0.25 * i; a, b = (k0 + (f0 - k0) * v) + 0.10, (k1 + (f1 - k1) * v) - 0.10; q = kz - 0.02 + (lo - kz + 0.02) * v; p.wire([(a, 2.62 + 0.22 * v - 0.008, q + 0.004), (b, 2.62 + 0.22 * v - 0.008, q + 0.004)], 0.45)
        p.mark(rect(k0 + 0.32, k1 - 0.12, kl + 0.03, kl + 0.16), 2.62, O + "dark_room"); p.bolts([(f1 - 0.12, lo + 0.06)], 2.85, 0.02, 0.4)
    with S.part("old computer, glow", sun=0, cast=0, line=0) as p:
        glow(p, (f0 + f1) / 2, (lo + hi) / 2, 2.83, 0.62, 0.5, O + "glow_green")


def roofs(g, r):
    """The tin roof of the right house and what stands on it."""
    x0 = X(g, 1139, 2.6)
    a, b = P(g, 1112, 411, 1.5), P(g, 1168, 382, 3.6)
    caster("sun: roof on the right", (16.3, 28.2, 2.12, 9.4, 4.9, 4.98))
    with S.part("roof of the right house", line=0.72, cast=0) as p:
        tin(p, (a[0], 1.5, a[1]), (28.2, 1.5, a[1]), (28.2, 3.6, b[1]), (b[0], 3.6, b[1]), r, 0.6, 0.6)
        far = 9.6                                                          # its left side falls away from us
        L, H = Vector((a[0] - 0.05, 1.5, a[1])), Vector((b[0], 3.6, b[1]))
        n = 9
        for i in range(n):
            u, v = i / n, (i + 1) / n; q = lambda t: Vector((a[0], 1.5 + (far - 1.5) * t, a[1])); h = lambda t: Vector((b[0], 3.6 + (far - 3.6) * t, b[1]))
            put(p, [tuple(q(u)), tuple(q(v)), tuple(h(v)), tuple(h(u))], O + r.choice(("rust", "tin", "rust_b")), (-1, 0, 0.8)); k = Vector((0, 0, -0.06)); put(p, [tuple(q(u)), tuple(q(v)), tuple(q(v) + k), tuple(q(u) + k)], O + "tin_edge", (-1, 0, 0))
        z = a[1] - 0.06; put(p, [(a[0], 1.5, z), (28.2, 1.5, z), (28.2, far, z), (a[0], far, z)], O + "tin_dark", (0, 0, -1)); p.box(a[0], 28.2, 1.55, 1.62, z - 0.12, z, O + "tin_dark"); p.box(a[0] + 0.03, a[0] + 0.12, 1.6, far, z - 0.12, z, O + "tin_dark")
        p.box(b[0], 28.2, 3.58, far, b[1] - 0.1, b[1] + 0.06, O + "block", front=O + "ledge")
    with S.part("attic") as p:
        a, b, c, d = box_of(g, 1346, 349, 1497, 382, 4.0); t = P(g, 1341, 341, 4.0)[1]
        p.box(a, b, 4.0, 7.5, 5.6, d, O + "side_low", left=O + "side", skip="b"); p.extrude([(X(g, 1303, 3.9), 5.66), (X(g, 1341, 3.9), t), (b + 0.03, t), (b + 0.03, d), (a, d), (a, 5.66)], "xz", 3.86, 7.6, O + "block"); runs(p, r, a, b, d, 4.0, O + "side_drip", 9, 0.35, 0.05)
        u, v, w, h = box_of(g, 1430, 356, 1484, 379, 4.0); p.box(u, v, 3.94, 4.0, w, h, O + "frame"); [p.box(u + 0.04, v - 0.04, 3.90, 3.94, w + 0.04 + 0.055 * i, w + 0.065 + 0.055 * i, O + "unit_dark") for i in range(5)]
    with S.part("upper storey") as p:
        x1, z0, z1 = X(g, 1553, 5.0), 5.6, Z(g, 262, 5.0)
        p.box(x1, 26.6, 5.0, 9.5, z0, z1, O + "wall", left=O + "block_dark", skip="b"); u = X(g, 1500, 5.0)
        p.extrude([(u, z0), (x1, z0), (x1, z1), (u, Z(g, 306, 5.0))], "xz", 5.05, 9.5, O + "block_dark"); p.wire([(X(g, 1523, 5), 5.04, z0), (X(g, 1523, 5), 5.04, Z(g, 330, 5)), (X(g, 1540, 5), 5.04, Z(g, 326, 5)), (X(g, 1540, 5), 5.04, z0)], 0.55)
        runs(p, r, x1, 26.4, z1 - 0.1, 5.0, O + "wall_drip", 10, 0.8, 0.09)
        a, b, c, d = box_of(g, 1583, 312, 1690, 364, 4.95); p.box(a, 26.4, 4.93, 5.0, c, d, O + "frame"); m = (a + 26.4) / 2; p.box(m - 0.04, m + 0.04, 4.86, 4.93, c, d, O + "frame"); [p.box(a + 0.05, 26.35, 4.88, 4.93, c + 0.06 + 0.115 * i, c + 0.085 + 0.115 * i, O + "unit_dark") for i in range(9)]
        a, b, c = P(g, 1452, 343, 4.6), P(g, 1561, 262, 4.6), Z(g, 254, 4.6)  # its own small roof: it falls to the left, then runs level
        p.extrude([(a[0], a[1]), (a[0] + 0.02, a[1] + 0.12), (b[0], c + 0.03), (26.8, c + 0.03), (26.8, c - 0.12), (b[0] + 0.03, c - 0.12)], "xz", 4.55, 7.8, O + "roof_end", front=O + "tin_b"); p.box(b[0], 26.8, 4.50, 4.55, c - 0.03, c + 0.03, O + "tin_edge"); put(p, [(a[0], 4.54, a[1]), (b[0] + 0.03, 4.54, c - 0.12), (b[0] + 0.03, 4.54, c - 0.02), (a[0], 4.54, a[1] + 0.10)], O + "tin_edge")
        for i in range(1, 7):
            y = 4.6 + 3.2 * i / 7; p.wire([(a[0] + 0.02, y, a[1] + 0.13), (b[0], y, c + 0.04)], 0.5)
        for k in (0.36, 0.7):
            q = lambda y: (a[0] + (b[0] - a[0]) * k, y, a[1] + 0.13 + (c + 0.04 - a[1] - 0.13) * k); p.wire([q(4.6), q(7.8)], 0.45)
    with S.part("tarpaulin on the roof", line=0.72, cast=0) as p:            # somebody has mended the slope
        q = lambda u, y, up=0.02: (a[0] + (b[0] - a[0]) * u, y, a[1] + 0.13 + (c + 0.04 - a[1] - 0.13) * u + up)
        us, n = [0.20, 0.31, 0.44, 0.56, 0.70], 4
        for i in range(n):
            put(p, [q(us[i], 4.50, 0.03 + 0.02 * (i % 2)), q(us[i + 1], 4.50, 0.03 + 0.02 * ((i + 1) % 2)), q(us[i + 1] + 0.02, 7.3), q(us[i] + 0.02, 7.3)], O + ("tarp" if i % 2 else "tarp_b"), (0, -0.5, 1))
        low = [(us[0], -0.34), (0.26, -0.24), (0.33, -0.36), (0.42, -0.30), (0.50, -0.42), (0.58, -0.30), (0.64, -0.36), (us[-1], -0.27)]
        top = [(q(u, 4.49, 0.03 + 0.02 * (i % 2))[0], q(u, 4.49, 0.03 + 0.02 * (i % 2))[2]) for i, u in enumerate(us)]; p.mark([(q(u, 0)[0], q(u, 0, 0)[2] + d) for u, d in low] + top[::-1], 4.50, O + "tarp"); p.mark([(q(0.33, 0)[0], q(0.33, 0, 0)[2] - 0.35), (q(0.36, 0)[0], q(0.36, 0, 0)[2] - 0.33), (q(0.34, 0)[0], q(0.34, 0, 0)[2]), (q(0.31, 0)[0], q(0.31, 0, 0)[2])], 4.49, O + "tarp_d"); p.mark([(q(0.50, 0)[0], q(0.50, 0, 0)[2] - 0.41), (q(0.535, 0)[0], q(0.535, 0, 0)[2] - 0.36), (q(0.50, 0)[0], q(0.50, 0, 0)[2]), (q(0.47, 0)[0], q(0.47, 0, 0)[2])], 4.49, O + "tarp_d")
        for u, v in ((0.27, 0.30), (0.62, 0.66)):
            p.tube([q(u, 4.46, -0.42), q(u, 4.46, 0.05), q(v, 7.4, 0.05)], 0.022, O + "rope", 5)
        for u, y in ((0.24, 5.4), (0.60, 5.0)):
            k = q(u, y); p.box(k[0] - 0.11, k[0] + 0.11, y, y + 0.3, k[2] - 0.06, k[2] + 0.12, O + "drain")
        k = q(0.86, 5.6); p.cyl((k[0], 5.6, k[2] - 0.2), (k[0], 5.6, k[2] + 0.26), 0.07, O + "tin_b", 10); p.cyl((k[0], 5.6, k[2] + 0.26), (k[0], 5.6, k[2] + 0.36), 0.14, O + "tin_b", 10, 0.05)
    with S.part("pipe over the roof") as p:
        z = lambda *q: [(P(g, u, v, 4.7)[0], 4.7, P(g, u, v, 4.7)[1]) for u, v in q]
        pipe(p, z((1700, 362), (1549, 362), (1549, 400)), 0.075, turn=0.2, collars=((z((1560, 362))[0], (1, 0, 0)),)); q = z((1549, 400))[0]; e = P(g, 1549, 416, 2.4); pipe(p, [(q[0], 3.3, b[1]) if 0 else (q[0], 4.7, q[2]), (q[0], 3.4, 5.72), (q[0] - 0.05, 1.42, 5.15), (q[0] - 0.05, 1.42, 4.75)], 0.075, turn=0.15)
    with S.part("dark block on the roof") as p:
        a, b = P(g, 1590, 205, 7.0), 31.0; p.box(a[0], b, 7.0, 9.6, 7.2, a[1], O + "block_dark"); p.box(a[0] + 0.45, b, 6.9, 9.7, a[1], a[1] + 0.12, O + "block_dark"); p.wire([(a[0] + 0.5, 6.99, 7.6), (a[0] + 0.5, 6.99, a[1])], 0.5)
        z = a[1] + 0.12; q = a[0] + 0.62
        for d in (0, 1.4):
            p.box(q + d, q + d + 0.07, 7.1, 7.2, z, z + 0.62, O + "block_dark")
        p.box(q - 0.1, b, 7.1, 7.2, z + 0.40, z + 0.47, O + "block_dark")


# ================================================================== the dead railway
U, N, END = Vector((-0.804, 0.595, 0)), Vector((0.595, 0.804, 0)), Vector((13.0, 2.3, 0))


def Q(s, d, z):
    """A point of the slanted track: s along it from its broken end, d across it from its near edge."""
    return tuple(END + U * s + N * d + Vector((0, 0, z)))


def beam(p, s0, s1, d0, d1, z0, z1, mat, end=None, near=None, low=None):
    """A straight block along the track. end: the face that looks to its broken end, near: the one towards us, low: seen from below."""
    a = lambda *q: Q(*q)
    put(p, [a(s0, d0, z0), a(s1, d0, z0), a(s1, d0, z1), a(s0, d0, z1)], near or mat, tuple(-N)); put(p, [a(s0, d0, z0), a(s0, d1, z0), a(s0, d1, z1), a(s0, d0, z1)], end or mat, tuple(-U))
    put(p, [a(s0, d0, z0), a(s1, d0, z0), a(s1, d1, z0), a(s0, d1, z0)], low or mat, (0, 0, -1)); put(p, [a(s0, d0, z1), a(s1, d0, z1), a(s1, d1, z1), a(s0, d1, z1)], mat, (0, 0, 1))
    put(p, [a(s0, d1, z0), a(s1, d1, z0), a(s1, d1, z1), a(s0, d1, z1)], mat, tuple(N)); put(p, [a(s1, d0, z0), a(s1, d1, z0), a(s1, d1, z1), a(s1, d0, z1)], mat, tuple(U))


def railway():
    """It comes out of the upper left, high over the roofs, and breaks off in the air."""
    r = random.Random(21)
    W, Z0, Z1 = 3.3, 13.7, 15.0
    far = 62
    with S.part("railway") as p:
        beam(p, 0.0, far, 0, W, Z0, Z1, O + "girder", low=O + "under_deep")
        beam(p, 0.3, far, 0.02, 0.42, Z0 - 0.28, Z0, O + "girder", low=O + "under"); beam(p, 0.5, far, W - 0.5, W - 0.02, Z0 - 0.28, Z0, O + "girder", low=O + "under")
        for s in (0.8, 6.2, 12.0, 17.6, 23.0, 30.4, 36.0, 42.0, 48.0):      # ribs across, every second a broad slab
            beam(p, s, s + 0.45, 0.42, W - 0.5, Z0 - 0.20, Z0, O + "girder_dark", low=O + "under")
        for s in (11.6, 24.9, 39.0):
            beam(p, s, s + 3.4, 0.0, W, Z0 - 0.36, Z0 - 0.02, O + "girder", low=O + "under")
        line = lambda s, d, z0, z1: p.wire([Q(s, d - 0.012, z0), Q(s, d - 0.012, z1)], 0.55)
        s = 1.5
        while s < far:
            line(s, 0, Z0, Z1); s += r.uniform(2.1, 3.2)
        p.wire([Q(0, -0.012, Z1 - 0.18), Q(far, -0.012, Z1 - 0.18)], 0.55); p.wire([Q(0, -0.012, Z0 + 0.12), Q(far, -0.012, Z0 + 0.12)], 0.45)
        for _ in range(80):                                                 # stains down its side
            s, h, w = far * r.random(), r.uniform(0.2, 0.95), r.uniform(0.04, 0.13)
            put(p, [Q(s, -0.008, Z1 - 0.18), Q(s + w, -0.008, Z1 - 0.18), Q(s + w * 0.7, -0.008, Z1 - 0.18 - h), Q(s + w * 0.4, -0.008, Z1 - 0.18 - h)], O + "girder_drip", tuple(-N))
        for d in (0.05, W - 0.2):                                           # low walls on both sides
            beam(p, 0.9, far, d, d + 0.15, Z1, Z1 + 0.78, O + "girder_dark", near=O + "girder_dark")
        s = 1.7
        while s < far:
            p.wire([Q(s, 0.04, Z1), Q(s, 0.04, Z1 + 0.78)], 0.5); s += 1.55
        for d in (0.85, 0.95, 2.05, 2.15):                                  # two rails on it, and light on the edge where it breaks off
            put(p, [Q(-0.2, d, Z1 + 0.05), Q(14, d, Z1 + 0.05), Q(14, d + 0.07, Z1 + 0.05), Q(-0.2, d + 0.07, Z1 + 0.05)], O + "rail_rust", (0, 0, 1))
        for i in range(12):
            put(p, [Q(0.5 + 1.1 * i, 0.5, Z1 + 0.02), Q(0.95 + 1.1 * i, 0.5, Z1 + 0.02), Q(0.95 + 1.1 * i, 2.6, Z1 + 0.02), Q(0.5 + 1.1 * i, 2.6, Z1 + 0.02)], O + "girder_drip", (0, 0, 1))
        put(p, [Q(0.02, -0.014, Z1 - 0.09), Q(12, -0.014, Z1 - 0.05), Q(12, -0.014, Z1 - 0.01), Q(0.02, -0.014, Z1 - 0.01)], O + "rail_rust", tuple(-N))
        for s, w, h in ((0.2, 0.10, 0.8), (0.42, 0.07, 0.4), (0.6, 0.12, 0.55), (1.3, 0.08, 0.35), (3.4, 0.12, 0.6), (3.62, 0.08, 0.9), (4.6, 0.10, 0.4), (7.0, 0.12, 0.7), (7.3, 0.07, 0.35)):
            put(p, [Q(s, -0.012, Z1 - 0.18), Q(s + w, -0.012, Z1 - 0.18), Q(s + w * 0.8, -0.012, Z1 - 0.18 - h * 0.5), Q(s + w * 0.55, -0.012, Z1 - 0.18 - h), Q(s + w * 0.4, -0.012, Z1 - 0.18 - h * 0.45), Q(s + w * 0.1, -0.012, Z1 - 0.18 - h * 0.6)], O + "rail_rust", tuple(-N))
        for s, w, h in ((0.0, 0.7, 0.5), (0.0, 1.5, 0.28), (0.0, 0.35, 0.9)):  # where it broke off
            beam(p, -w, 0.02, 0.4 + 1.9 * h - 0.3, 1.2 + 1.9 * h - 0.3, Z0 + 0.25 + h * 0.3, Z0 + 0.62 + h * 0.4, O + "girder_dark")
        for i in range(9):
            d = 0.3 + 0.33 * i; a = Vector(Q(0, d, Z0 + r.uniform(0.3, 1.1))); p.tube([tuple(a), tuple(a - U * r.uniform(0.3, 0.8) + Vector((0, 0, r.uniform(-0.3, 0.05)))), tuple(a - U * r.uniform(0.8, 1.5) + Vector((0, 0, r.uniform(-0.8, -0.2))))], 0.03, O + "rust_b", 5)
    with S.part("railway, masts", cast=0) as p:
        for s, h, k in ((20.6, 5.0, 0.11), (18.4, 1.35, 0.07), (32.6, 1.2, 0.05), (46.0, 4.5, 0.11), (7.4, 3.6, 0.1)):
            a = Q(s, 0.02, Z1 - 0.3); p.cyl(a, (a[0], a[1], Z1 + h), k, O + "girder_dark", 8)
    with S.part("railway, light", sun=0, cast=0) as p:
        for s in (23.4, 27.0, 34.2, 38.0, 43.6, 51.0, 13.0):                # slits in the low wall
            put(p, [Q(s, 0.035, Z1 + 0.22), Q(s + 1.25, 0.035, Z1 + 0.22), Q(s + 1.25, 0.035, Z1 + 0.56), Q(s, 0.035, Z1 + 0.56)], O + "rail_lamp", tuple(-N))
        for s in (8.6, 21.4, 34.6, 48.0):                                   # tubes under it
            beam(p, s, s + 0.20, 0.75, 2.45, Z0 - 0.12, Z0 - 0.02, O + "rail_lamp")
    with S.part("railway, pillar") as p:
        s, w = 25.6, 2.0
        beam(p, s, s + w, 0.55, 0.55 + w, -1, Z0 - 0.7, O + "girder", near=O + "girder_dark"); beam(p, s - 0.03, s, 0.95, 1.05, -1, Z0 - 0.9, O + "girder_drip", end=O + "girder_drip")
        zs = Z0 - 1.25                                                     # its head: arms to both sides, slanted below
        for d0, d1, e0, e1 in ((-0.5, 0.55, 0.1, 0), (0.55 + w, W + 0.55, 0, 0.1)):
            lo0, lo1 = (Z0 - 0.62, zs) if d0 < 0 else (zs, Z0 - 0.62)
            f = [Q(s - 0.25, d0, lo0), Q(s - 0.25, d1, lo1), Q(s - 0.25, d1, Z0 - 0.02), Q(s - 0.25, d0, Z0 - 0.02)]; b = [Q(s + w + 0.25, d0, lo0), Q(s + w + 0.25, d1, lo1), Q(s + w + 0.25, d1, Z0 - 0.02), Q(s + w + 0.25, d0, Z0 - 0.02)]
            put(p, f, O + "girder", tuple(-U)); put(p, [f[0], f[1], b[1], b[0]], O + "under", (0, 0, -1)); put(p, [f[0], b[0], b[3], f[3]], O + "girder_dark", tuple(-N)); put(p, [f[1], b[1], b[2], f[2]], O + "girder", tuple(N))
        f, b = (Q(s - 0.25, 0.55, zs), Q(s - 0.25, 0.55 + w, zs), Q(s - 0.25, 0.55 + w, Z0 - 0.02), Q(s - 0.25, 0.55, Z0 - 0.02)), None; put(p, list(f), O + "girder", tuple(-U))
        put(p, [Q(s - 0.25, 0.55, zs), Q(s - 0.25, 0.55 + w, zs), Q(s + w + 0.25, 0.55 + w, zs), Q(s + w + 0.25, 0.55, zs)], O + "under", (0, 0, -1))


# ================================================================== between the houses: a road on piers, towers, screens, the tiger
def gap():
    FOOT = -4.79                                                           # just over the water of the canal: what stands in it gets a pale line round its foot
    T = lambda px, py, y: P("T", px, py, y)
    A = lambda px, py, y: P(0.535, px, py, y)
    r = random.Random(4)
    H0 = -1.45                                                             # lower than the drawing has it at this depth: so more of the android shows over it
    with S.part("road over the water", sun=0, cast=0) as p:
        p.box(-60, 150, 30, 33, H0 - 2.45, H0 - 1.62, O + "bridge", bottom=O + "bridge_dark", top=O + "bridge_rim"); p.box(-60, 150, 30.6, 32.5, H0 - 3.10, H0 - 2.72, O + "bridge_dark"); p.box(-60, 150, 30, 30.1, H0 - 1.10, H0 - 1.0, O + "bridge_dark")
        x = -24.0
        while x < 116:
            p.mark(rect(x, x + 0.10, H0 - 1.62, H0 - 1.1), 30, O + "bridge_dark"); x += 1.62
        for i in range(-6, 20):
            x = 9.92 + 5.45 * i
            p.extrude([(x - 1.25, H0 - 2.45), (x - 1.25, H0 - 2.95), (x - 0.86, H0 - 3.35), (x - 0.86, -16), (x + 0.86, -16), (x + 0.86, H0 - 3.35), (x + 1.25, H0 - 2.95), (x + 1.25, H0 - 2.45)], "xz", 30.2, 31.8, O + "bridge", front=O + "bridge_dark"); p.wire([(x + 0.4, 30.19, H0 - 3.5), (x + 0.4, 30.19, -16)], 0.4)
    with S.part("road, windows under it", sun=0, cast=0, line=0) as p:
        for i in range(-6, 20):
            x = 9.92 + 5.45 * i
            for a, b, c in ((1.4, 2.7, "far_amber"), (2.8, 3.9, "near_light") if i % 2 else (3.0, 4.2, "far_peach")):
                p.mark(rect(x + a, x + b, H0 - 2.68, H0 - 2.50), 30.5, O + c)
    # ------------------------------------------------ towers before the tiger: the drawing's own, corner for corner
    L = Depth(S, "tower with the paws", 67, O + "near", O + "near_dark", O + "near_roof", cap=9, foot=-22, sink=0.55, curve=1.1, steps=14, line=0.8, low=FOOT)
    K = lambda D, px, py, dy=0.0: P("T", px, py, D.y + dy)
    def lit(w, px0, px1, z0, z1, mat, dy=0.0):
        """Windows on a wall, by pixels sideways."""
        a, b = (T(q, 400, w.a[1])[0] for q in (px0, px1)); k = 1 / max(0.05, abs(w.dir[0])); w.lit((a - w.a[0]) * k, (b - w.a[0]) * k, z0, z1, O + mat)
    top = 10.5
    f = L.fade(top)
    xl, xc, xr = K(L, 614, 400, 2.4)[0], K(L, 764, 400)[0], K(L, 936, 400, 1.6)[0]
    w, s = L.prism([(xl, 69.4), (xc, 67.0), (xr, 68.6)], top, fade=f, back=[(xl + 14, 74)])
    z = lambda py, y=67.6: P("T", 700, py, y)[1]
    for a, b, c in ((683, 697, 410), (700, 718, 407), (721, 738, 404), (740, 756, 400)):
        lit(w, a, b, z(c), z(c - 9), "far_amber")
    for a, b in ((739, 747), (752, 761)):
        for c, d in ((480, 428), (526, 484)):
            lit(w, a, b, z(c), z(d), "far_amber")
    w.ledge(top - 0.9, w=0.5); s.ledge(top - 0.9, w=0.5); w.strip(0.5, 2.6, FOOT, top - 0.9, O + "near_dark"); w.seam(w.long * 0.62, FOOT, top - 1, 0.45); s.seam(s.long * 0.17, FOOT, top, 0.6); s.seam(s.long * 0.93, FOOT, top, 0.5)
    for a, b, c in ((834, 851, "far_green"), (853, 871, "far_green"), (873, 885, "far_amber"), (888, 897, "far_peach")):
        lit(s, a, b, z(389), z(384), c)
    for a, h in ((640, 1.6), (656, 1.1)):                                   # boxes and an aerial on its roof
        u = K(L, a, 400, 2.4); L.box(u[0], 2.6, top + h, top - 1, dy=2.0, d=2, fade=f, edge=0.7)
    u = K(L, 652, 400, 2.4)[0]; L.pole(u, top, top + 2.6, 0.35, 2.1, f); u = K(L, 884, 400, 1)[0]; L.box(u, 2.4, top + 0.9, top - 1, dy=1.4, d=1.5, fade=f, edge=0.7); L.pole(u + 0.5, top, top + 1.4, 0.4, 1.3, f)
    for a, b, c, d in ((905, 913, 690, 560), (893, 899, 690, 600)):
        for i in range(4):
            lit(s, a + 12, b + 12, z(d + 26 * i + 20), z(d + 26 * i), "far_amber" if i % 2 else "far_peach")
    L.done()
    G = Depth(S, "towers in the light of the tiger", 62, O + "lit", O + "lit_dark", O + "lit_roof", cap=15, foot=-24, sink=0.55, curve=1.1, steps=14, line=0.85, low=FOOT)
    u = lambda px, dy=0.0: K(G, px, 400, dy)[0]
    h = lambda py, dy=0.0: K(G, 700, py, dy)[1]
    def block(a, b, py, dy=0.0, d=7, **how):
        return G.box(u(a, dy), u(b, dy) - u(a, dy), h(py, dy), dy=dy, d=d, **how)
    _, s1, _ = block(1068, 1128, 336, 0.6); _, s2, _ = block(1126, 1300, 284, 0.0); block(1182, 1248, 263, 1.0, 4, z0=h(290)); _, s3, _ = block(1298, 1457, 294, 0.3); _, s4, _ = block(1455, 1535, 331, 1.2); _, s5, _ = block(1533, 1700, 372, 1.6); block(1206, 1225, 256, 1.6, 2, z0=h(270))
    for a, b in ((1209, 1216), (1246, 1253), (1259, 1266)):
        lit(s2, a, b, h(382), h(317 if a < 1230 else 323), "far_amber")
    for i in range(9):
        lit(s3, 1340 + 12 * i, 1350 + 12 * i, h(316), h(306), "far_green")
    for i in range(4):
        lit(s1, 1074 + 11 * i, 1083 + 11 * i, h(346), h(341), "far_green_b"); lit(s2, 1136 + 13 * i, 1146 + 13 * i, h(338), h(333), "far_amber")
    for a, b, c, d in ((1548, 1556, 420, 404), (1560, 1568, 420, 404), (1572, 1580, 420, 404), (1612, 1620, 452, 412), (1624, 1632, 452, 412), (1548, 1592, 470, 464), (1640, 1684, 500, 494), (1560, 1580, 520, 508), (1656, 1664, 412, 396), (1668, 1676, 412, 396)):
        lit(s5, a, b, h(c), h(d), "far_amber" if a % 3 else "far_green")
    for a, b, c, d in ((1470, 1480, 372, 352), (1484, 1494, 372, 352), (1464, 1520, 410, 404)):
        lit(s4, a, b, h(c), h(d), "far_peach" if c < 400 else "far_amber")
    block(1590, 1650, 356, 2.4, 3, z0=h(376)); block(1560, 1572, 350, 2.4, 2, z0=h(376))
    for s, q in ((s5, 0.25), (s5, 0.78), (s1, 0.55), (s2, 0.3), (s2, 0.72), (s3, 0.5), (s3, 0.85), (s4, 0.4), (s5, 0.5)):
        s.seam(s.long * q, FOOT, s.z1 - 0.7, 0.5); s.ledge(s.z1 - 0.7, w=0.5)
    s2.strip(1.2, 2.0, FOOT, s2.z1 - 0.7); s3.strip(2.2, 2.6, FOOT, s3.z1 - 0.7)
    for a, t, q in ((1340, 1452, 281), (1000, 1000, 0)):                    # a rail on the lower roof
        if q:
            G.ink([(u(a), 62.4, h(q)), (u(t), 62.4, h(q))], 0.9, G.fade(16)); [G.pole(u(a) + (u(t) - u(a)) * i / 6, h(295), h(q), 0.25, 0.4, G.fade(16)) for i in range(7)]
    block(1093, 1122, 322, 1.2, 3, z0=h(338)); G.pole(u(1106), h(323), h(312), 0.3, 1.4, G.fade(15))
    G.done()
    B = Depth(S, "green gate", 69.4, O + "lit", O + "lit_dark", O + "lit_roof", cap=9, foot=-20, sink=0.6, steps=6, line=0.8, low=FOOT)
    u = lambda px: K(B, px, 400)[0]; h = lambda py: K(B, 700, py)[1]
    _, s, _ = B.box(u(930), u(1072) - u(930), h(386), h(462), d=6); s.lit(0, s.long, h(415), h(403), O + "far_green"); s.strip(0, s.long, h(462), h(440)); s.ledge(h(425), w=0.5)
    B.ink([(u(930), 69.4, h(373)), (u(1072), 69.4, h(373))], 1.0)
    for i in range(10):
        a = u(934) + (u(1068) - u(934)) * i / 9; B.pole(a, h(386), h(373), 0.32)
        if i < 9:
            B.lamp(a + 0.5, a + 1.7, h(384), h(377), O + "far_green_b", 0.3)
    for a, b in ((934, 962), (1056, 1070)):
        B.box(u(a), u(b) - u(a), h(460), d=5, dy=0.4)
    B.done()
    # ------------------------------------------------ the tall screen with the android, the small pink one
    low, k = -2.6, 0.76                                                    # it stands lower than in the drawing, for the tower keeps its size, and so it is a little smaller
    a, b = A(808, 398, 66.7), A(900, 412, 66.7)
    with S.part("tall screen", sun=0, cast=0, line=0.8) as p:
        p.poly([(a[0], 66.7, FOOT), (b[0], 66.7, FOOT), (b[0], 66.7, b[1] + low), (a[0], 66.7, a[1] + low)], O + "panel"); p.poly([(a[0], 66.66, FOOT), (a[0] + 0.12, 66.66, FOOT), (a[0] + 0.12, 66.66, a[1] + low), (a[0], 66.66, a[1] + low)], O + "far_peach")
    c = A(858, 430, 66.5); S.figure("the android on the tall screen", "android_cut", c[0], 66.5, c[1] + low + 0.5 - 24.4 * k, 24.4 * k, dict(deep=O + "android_deep", mid=O + "android_mid", light=O + "android_light", line=O + "android_line"))
    M = Depth(S, "low houses in the gap", 55, O + "near", O + "near_dark", O + "near_roof", cap=4, foot=-18, sink=0.62, curve=1.1, steps=14, line=0.8, low=FOOT)
    Y = lambda px, py, dy=0.0: A(px, py, 55 + dy)
    def house(x0, x1, py, dy, **how):
        p, q = Y(x0, py, dy), Y(x1, py, dy); return M.box(p[0], q[0] - p[0], p[1] + low * 0.9, dy=dy, d=5, **how)
    _, s, _ = house(640, 768, 556, 2.0); _, t, _ = house(640, 812, 596, 0.0); _, v, _ = house(700, 836, 636, -1.5); house(640, 712, 532, 3.4); house(734, 760, 546, 2.6)
    for w, u0, z1, sizes, mat in ((s, 0.55, 1.2, (1.3, 0.35, 1.3), "far_green_b"), (t, 0.35, 1.7, (1.6, 1.6, -0.6, 0.7, 0.7), "far_peach"), (v, 0.1, 1.9, (2.6, 2.6, 2.4), "far_amber")):
        q = w.long * u0 * 0.4 if w is not v else 0.2
        for k in sizes:
            if k > 0:
                w.lit(q, q + k * 1.3, w.z1 - z1 - (0.9 if w is not v else 0.3), w.z1 - z1, O + mat)
            q += abs(k) * 1.3 + 0.15
        w.ledge(w.z1 - 0.6, w=0.45); w.seam(w.long * 0.35, FOOT, w.z1 - 0.6, 0.45); w.seam(w.long * 0.75, FOOT, w.z1 - 0.6, 0.45)
    _, s, _ = house(982, 1066, 528, 4.0); _, t, _ = house(1012, 1034, 480, 5.5); M.pole(Y(1022, 480)[0], t.z1, t.z1 + 1.5, 0.25, 5.6); house(968, 990, 548, 4.6); house(1062, 1100, 600, 2.0)
    M.done()
    a, b = A(1010, 561, 58.8), A(1048, 561, 58.8)
    with S.part("small screen", sun=0, cast=0, line=0.7) as p:
        p.poly([(a[0], 58.8, FOOT), (b[0], 58.8, FOOT), (b[0], 58.8, b[1] + low * 0.6), (a[0], 58.8, a[1] + low * 0.6)], O + "pink")
    h = 6.5; S.figure("the android on the small screen", "android_small_cut", (a[0] + b[0]) / 2, 58.6, a[1] + low * 0.6 - 1.2 - h, h, dict(deep=O + "small_deep", mid=O + "small_mid", light=O + "small_light", line=O + "small_line"))
    with S.part("evening under the gate", sun=0, cast=0, line=0) as p:      # what one sees through it: the last light over the water
        u, w = A(966, 400, 70.6)[0], A(1066, 400, 70.6)[0]
        for q0, q1, c in ((452, 500, "sky_a"), (500, 545, "sky_b"), (545, 900, "sky_c")):
            p.mark(rect(u, w, A(0, q1, 70.6)[1] + low, A(0, q0, 70.6)[1] + low), 70.6, O + c)
    with S.part("far bank", sun=0, cast=0, line=0.8) as p:                  # low sheds on the other side of the water
        for a, b in ((-46, -0.4), (21.6, 138)):                             # one stone bank for all of them, so that seen from the track none swims in the haze
            p.box(a, b, 56.6, 64, FOOT, FOOT + 0.62, O + "near_dark", top=O + "near", skip="kb"); p.box(a, b, 56.56, 56.6, FOOT + 0.5, FOOT + 0.62, O + "near_roof", skip="kblr")
            q = a + 2.0
            while q < b - 2:
                p.box(q, q + 0.5, 56.3, 56.6, FOOT, FOOT + 0.62, O + "near_dark", top=O + "near", skip="kb"); q += r.uniform(5, 9)
        x = -44.0
        while x < 134:
            w = r.uniform(2, 7)
            if not 0 < x < 21:
                p.box(x, x + w, 57.4, 60, FOOT, FOOT + r.uniform(0.6, 3.6), O + "near", top=O + "near_roof")
            x += w + r.uniform(0.5, 9)
    with S.part("haze over the water", sun=0, cast=0, line=0) as p:         # it hides where the towers and the figure of light come out of the water
        for i, z in enumerate((-2.4, -2.9, -3.3, -3.6, -3.85, -4.1)):
            p.mark(rect(-60, 150, FOOT, z), 50 - 0.1 * i, O + "haze")
        for i, z in enumerate((-2.3, -2.8, -3.2, -3.6, -4.0, -4.3)):        # and right before the figure of light: seen from the roofs she fades out in it
            p.mark(rect(7.0, 17.0, FOOT, z), 65.8 - 0.05 * i, O + "haze")
    # ------------------------------------------------ left of the ring: the tower with the green windows
    H = Depth(S, "tower left of the gap", 60, O + "near", O + "near_dark", O + "near_roof", cap=15, foot=-22, sink=0.55, curve=1.1, steps=14, line=0.85, low=FOOT)
    u = lambda px, dy=0.0: K(H, px, 400, dy)[0]; h = lambda py, dy=0.0: K(H, 700, py, dy)[1]
    w, s = H.prism([(u(444, 4), 64), (u(545), 60), (u(628, 3), 63)], h(284), back=[(u(560), 70)])
    H.box(u(478, 3), u(562, 3) - u(478, 3), h(262, 3), h(290), dy=3, d=4); H.box(u(560, 2.6), u(612, 2.6) - u(560, 2.6), h(272, 2.6), h(290), dy=2.6, d=4)
    for a, t in ((487, 240), (548, 250), (599, 243), (606, 248)):
        H.pole(u(a, 3), h(280), h(t), 0.7 if a > 590 else 0.3, 3, H.fade(16))
    for i in range(6):
        lit(w, 500 + 10 * i, 509 + 10 * i, h(318), h(306), "far_green") if 500 + 10 * i < 540 else None; lit(w, 475 + 10 * i, 484 + 10 * i, h(364), h(352), "far_peach")
        lit(s, 551, 558, h(338 + 14 * i), h(327 + 14 * i), "far_amber")
    for a, b, c in ((583, 598, 350), (583, 598, 364), (583, 598, 378), (586, 592, 408), (586, 592, 420)):
        lit(s, a, b, h(c), h(c - 11), "far_peach")
    for t in (w, s):
        t.ledge(t.z1 - 0.9, w=0.5); t.seam(t.long * 0.45, FOOT, t.z1 - 0.9, 0.5); t.seam(t.long * 0.8, FOOT, t.z1 - 0.9, 0.45)
    H.done()
    with S.part("light of the tiger on the towers", sun=0, cast=0, line=0) as p:
        u = lambda px: T(px, 400, 60.5)[0]; h = lambda py: T(700, py, 60.5)[1]
        # thin upright strokes only: broad ones the water of the canal would mirror as solid green
        for a, b, c, d, n in ((930, 1500, 240, 420, 60), (1060, 1240, 250, 470, 26), (640, 940, 330, 470, 34), (700, 800, 350, 590, 10), (720, 1500, 130, 260, 26)):
            for i in range(n):
                q, w = u(r.uniform(a, b)), r.uniform(0.05, 0.18); p.mark(rect(q, q + w, h(d + r.uniform(-70, 50)), h(c + r.uniform(0, 60))), 60.5 - 0.002 * i, O + "haze_green")
    S.hologram("the tiger", "tiger", 34.5, 70, 9.3, 25.3, "green")
    S.hologram("the ring", "kai", -6.05, 30, 10.9, 6.9, "amber", reads=1)


# ================================================================== the covered lane
def sheet_figure(p, name, x, z, y, high, rows, lift=0.002):
    """A drawing of art/source/holo as flat patches of a part: for what hangs only in one of the two rooms."""
    f = json.load(open(f"{ROOT}/art/source/holo/{name}.json"))
    for k, t in enumerate(("deep", "mid", "light", "line")):
        for s in f["tones"].get(t, ()):
            R = [[Vector((q[0], q[1], 0)) for q in ring] for ring in s]; V = [(x + q[0] * high, y - lift * (k + 1), z + q[1] * high) for ring in s for q in ring]
            for t3 in tessellate_polygon(R):
                put(p, [V[i] for i in t3], rows[t])


def posterette(at, name, x, z, y, high=0.8, tilt=0.0, when=0):
    """A sheet of paper with the lost cat on it: his picture, two lines that nobody can read from here."""
    w = high * 0.72; c, q = math.cos(tilt), math.sin(tilt); t = lambda u, v: (x + u * c - v * q, z + high / 2 + u * q + v * c)
    with at.part(name, sun=0, cast=0, line=0.72, when=when) as p:
        L = [t(-w / 2, -high / 2), t(w / 2 - 0.05, -high / 2), t(w / 2, -high / 2 + 0.07), t(w / 2, high / 2), t(-w / 2, high / 2)]; p.extrude(L, "xz", y - 0.015, y, O + "poster")
        for v, k in ((-0.24, 0.34), (-0.34, 0.24)):
            p.mark([t(-w * k, high * v - 0.013), t(w * k, high * v - 0.013), t(w * k, high * v + 0.013), t(-w * k, high * v + 0.013)], y - 0.015, O + "poster_line")
        p.mark([t(-w * 0.12, high * 0.40), t(w * 0.12, high * 0.40), t(w * 0.12, high * 0.47), t(-w * 0.12, high * 0.47)], y - 0.016, O + "poster_line")
    at.figure(name + ", the cat", "cat_poster", x, y - 0.03, z + high * 0.36, w * 0.36, dict(deep=O + "print_deep", mid=O + "print_mid", light=O + "print_light", line=O + "print_line"))


def planks(p, r, x0, x1, z0, z1, y, mats, w=0.52, lines=0.42, holes=()):
    """Boards side by side on a wall: a few of another tone, a joint between them. holes: (left, right, low, high) where there are none."""
    x = x0
    while x < x1 - 0.05:
        b = min(x1, x + w * r.uniform(0.75, 1.25)); b = x1 if x1 - b < 0.2 else b; bits = [(z0, z1)]
        for h0, h1, lo, hi in holes:
            if x < h1 and b > h0:
                bits = [(c, d) for a, e in bits for c, d in ((a, min(e, lo)), (max(a, hi), e)) if d - c > 0.05]
        m = r.choice(mats)
        for lo, hi in bits:
            if m:
                p.mark(rect(x, b, lo, hi), y, O + m, 0.002)
            if x > x0 and lines:
                p.wire([(x, y - 0.012, lo), (x, y - 0.012, hi)], lines)
            for _ in range(r.choice((0, 0, 1))):                            # the grain of the wood
                u, v = r.uniform(x + 0.08, b - 0.08), r.uniform(lo, hi); k = min(hi, v + r.uniform(0.3, 1.1)); p.mark([(u, v), (u + 0.018, v + 0.04), (u + 0.014, k), (u - 0.004, k)], y - 0.003, O + "lane_line")
        x = b


def arrow_plate(at, name, x, z, y, wide, high, way, when, mat="sign", ropes=0.0):
    """A cream plate with a red arrow. way 1: to the right."""
    with at.part(name, sun=0, cast=0, line=0.8, when=when) as p:
        x0, x1, z0, z1 = x - wide / 2, x + wide / 2, z - high / 2, z + high / 2
        p.box(x0 - 0.05, x1 + 0.05, y, y + 0.07, z0 - 0.05, z1 + 0.05, O + "sign_frame"); p.box(x0, x1, y - 0.02, y, z0, z1, O + mat, skip="k")
        k, t = high * 0.30, high * 0.11; a, b = x - way * wide * 0.36, x + way * wide * 0.36; n = b - way * k * 1.25
        p.mark([(a, z - t), (n, z - t), (n, z - k), (b, z), (n, z + k), (n, z + t), (a, z + t)], y - 0.02, O + "red_p"); q = random.Random(int(x * 7)); specks(p, q, x0 + 0.1, x1 - 0.1, z0 + 0.08, z1 - 0.08, y - 0.021, O + "sign_drip", 7, 0.03)
        for a in ((x0 + 0.2, x1 - 0.2) if ropes else ()):
            p.box(a - 0.014, a + 0.014, y + 0.02, y + 0.05, z1 + 0.05, z1 + 0.05 + ropes, O + "lpost")


def green_lantern(x, y, z, high=1.18, w=0.46):
    """The one that is different: green, and with the tiger on it."""
    top = z + high
    side = [(0.17, 0.09), (0.62, 0.115), (0.84, 0.18), (0.96, 0.28), (1.0, 0.40), (1.0, 0.58), (0.96, 0.70), (0.85, 0.80), (0.64, 0.87), (0.20, 0.91)]; side = [(w * a, z + high * b) for a, b in side]
    with S.part("green lantern", sun=0, cast=0) as p:
        p.extrude([(x + a, b) for a, b in side] + [(x - a, b) for a, b in side[::-1]], "xz", y, y + 0.02, O + "lantern_g")
        for a, b, c in ((0.47, top - high * 0.10, top), (0.43, z, z + high * 0.095)):
            p.box(x - w * a, x + w * a, y - 0.03, y + 0.02, b, c, O + "cap")
        p.box(x - 0.02, x + 0.02, y, y + 0.02, top, 5.95, O + "cap"); p.box(x - 0.045, x + 0.045, y - 0.02, y + 0.02, z - 0.34, z, O + "tassel_g")
    with S.part("green lantern, light in it", sun=0, cast=0, line=0) as p:
        oval = lambda a, b, c: [(x + a * math.cos(math.tau * i / 28), c + b * math.sin(math.tau * i / 28)) for i in range(28)]
        for i, (a, b, c, m) in enumerate(((0.84, 0.345, 0.48, "lantern_g1"), (0.70, 0.30, 0.47, "lantern_g2"), (0.56, 0.25, 0.46, "lantern_g3"))):
            p.mark(oval(w * a, high * b, z + high * c), y - 0.004 * i, O + m)
    with S.part("green lantern, ribs", sun=0, cast=0) as p:
        p.poly([(x, y + 0.015, top - 0.04), (x + 0.0008, y + 0.015, top - 0.04), (x, y + 0.015, top - 0.0392)], O + "ribs_g"); wide = lambda q: next(a[0] + (b[0] - a[0]) * (q - a[1]) / (b[1] - a[1]) for a, b in zip(side, side[1:]) if a[1] <= q <= b[1])
        for i in range(9):
            q = z + high * (0.165 + 0.67 * i / 8); k = wide(q) - 0.01; d = 0.035 * high * (1 if i > 3 else -1) * abs(i - 4) / 4; p.wire([(x + k * u, y - 0.03, q + d * (1 - u * u)) for u in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.4)
    S.figure("green lantern, tiger", "cat_poster", x + 0.01, y - 0.045, z + high * 0.36, 0.265, dict(deep=O + "tiger_ink", mid=O + "tiger_ink_b", light=O + "tiger_ink_c", line=O + "tiger_ink_c"))
    with S.part("green lantern, glow", sun=0, cast=0, line=0) as p:
        glow(p, x, z + high * 0.45, y + 0.25, w * 2.9, high * 1.05, O + "glow_green2")


def lane():
    """The street goes under a roof: a wall of boards, two shutters, one door with a light, the lantern maker and what he has hung up."""
    r = random.Random(31)
    x0, x1, y, low, top = 29.3, 46.0, LANE, -1.0, 6.0
    D0, D1, DZ = 39.2, 42.4, 2.5                                            # the door
    with S.part("lane, wall", sun=0, cast=0) as p:
        p.extrude([rect(x0, x1, low - 0.2, top), rect(D0, D1, low - 0.1, DZ)], "xz", y, y + 0.3, O + "lane_wall")
        gaps = ((D0 - 0.26, D1 + 0.26, low, DZ + 0.28), (30.4, 33.8, low, 2.72), (43.1, 45.7, low, 2.72)); planks(p, r, x0, x1, low, top, y, ("", "", "", "lane_wall_b", "lane_wall_c", "lane_wall_d"), holes=gaps)
        for a, b in ((x0, x1),):                                            # rails along it
            p.box(a, b, y - 0.08, y, 4.34, 4.50, O + "lane_beam"); p.mark(rect(a, b, 4.465, 4.495), y - 0.08, O + "lane_edge")
        for a, b in ((x0, 30.4), (33.8, D0 - 0.3), (D1 + 0.3, 43.1)):
            p.box(a, b, y - 0.06, y, low, low + 0.34, O + "lane_beam"); p.mark(rect(a, b, low + 0.31, low + 0.335), y - 0.06, O + "lane_edge"); damp(p, r, a, b, low + 0.34, 0.5, y - 0.004, O + "lane_low")
        shade_under(p, r, x0, x1, top, y - 0.004, 0.62, "lane_shade")
        runs(p, r, x0, x1, 5.4, y - 0.005, O + "lane_shade", 9, 0.9, 0.08)
        for a, b in ((34.6, 1.9), (38.4, 3.3), (43.0, 3.5), (36.9, 5.0)):   # nails, knots, a board that has been mended
            specks(p, r, a - 0.4, a + 0.4, b - 0.5, b + 0.5, y - 0.004, O + "lane_line", 5, 0.05)
        p.box(37.55, 38.75, y - 0.05, y, 2.2, 2.42, O + "lane_wall"); p.box(37.62, 38.7, y - 0.055, y, 1.72, 1.92, O + "lane_beam"); p.bolts([(37.66, 2.31), (38.64, 2.31), (37.72, 1.82), (38.6, 1.82)], y - 0.06, 0.025)
    for i, (a, b) in enumerate(((30.5, 33.7), (43.2, 45.6))):
        with S.part(f"lane, shutter {i + 1}", sun=0, cast=0, line=0.8) as p:
            h = 3.55 / 17; p.box(a - 0.1, b + 0.1, y - 0.14, y, 2.5, 2.74, O + "shutter_side"); p.box(a - 0.1, a, y - 0.12, y, low, 2.5, O + "shutter_side"); p.box(b, b + 0.1, y - 0.12, y, low, 2.5, O + "shutter_side"); slats(p, r, a, b, low, 2.52, y - 0.02, 17)
            rust(p, r, a, b, low, 3.52 / 17, 17, y - 0.06, [(a + (b - a) * u, v, k) for u, v, k in ((0.75, -0.5, .4), (0.3, -0.75, .5), (0.6, 0.5, .25), (0.88, 0.1, .3))], O + "shutter_rust"); runs(p, r, a, b, 2.5, y - 0.055, O + "shutter_wet", 6, 1.2, 0.1)
            p.box((a + b) / 2 - 0.2, (a + b) / 2 + 0.2, y - 0.09, y - 0.05, low + 0.12, low + 0.2, O + "steel_edge")
    # ---------------------------------------------------------- the door with a light behind it, a curtain, and somebody at work
    with S.part("lane, room behind the door", sun=0, cast=0, line=0) as p:
        p.poly([(D0 - 0.2, y + 0.9, low - 0.1), (D1 + 0.2, y + 0.9, low - 0.1), (D1 + 0.2, y + 0.9, DZ + 0.2), (D0 - 0.2, y + 0.9, DZ + 0.2)], O + "paper_warm"); m = 40.75
        for i, (a, b, c) in enumerate(((1.35, 1.55, "paper_mid"), (0.95, 1.1, "paper_hot"))):
            p.mark([(m + a * math.cos(math.tau * j / 28), 0.55 + b * math.sin(math.tau * j / 28)) for j in range(28)], y + 0.9 - 0.01 * i, O + c)
        p.poly([(D0 - 0.2, y + 0.3, low), (D1 + 0.2, y + 0.3, low), (D1 + 0.2, y + 0.9, low), (D0 - 0.2, y + 0.9, low)], O + "paper_dim")
        man = [(40.18, low), (41.28, low), (41.30, -0.25), (41.34, 0.12), (41.22, 0.34), (41.02, 0.44), (40.95, 0.52), (40.98, 0.60), (41.02, 0.72), (41.00, 0.88), (40.90, 0.99), (40.76, 1.02), (40.62, 0.98), (40.53, 0.87), (40.52, 0.72), (40.57, 0.60), (40.60, 0.52), (40.50, 0.44), (40.28, 0.35), (40.14, 0.14), (40.10, -0.2), (39.86, -0.34), (39.62, -0.30), (39.58, -0.40), (39.86, -0.50), (40.16, -0.48)]
        p.mark(man, y + 0.75, O + "shadow_man"); p.mark(rect(39.3, 40.0, low, -0.46), y + 0.76, O + "shadow_man"); p.mark(rect(39.42, 39.66, -0.46, -0.2), y + 0.76, O + "shadow_man")
        p.mark(rect(D0 - 0.2, D1 + 0.2, 1.9, 1.95), y + 0.8, O + "paper_dim"); p.mark(rect(41.86, 41.91, low, DZ), y + 0.8, O + "paper_dim")
    with S.part("lane, door", sun=0, cast=0, line=0.85) as p:
        p.box(D0 - 0.24, D0, y - 0.12, y + 0.3, low, DZ + 0.02, O + "lane_beam"); p.box(D1, D1 + 0.24, y - 0.12, y + 0.3, low, DZ + 0.02, O + "lane_beam"); p.box(D0 - 0.34, D1 + 0.34, y - 0.16, y + 0.3, DZ, DZ + 0.26, O + "lane_beam"); p.mark(rect(D0 - 0.34, D1 + 0.34, DZ + 0.215, DZ + 0.25), y - 0.16, O + "lane_edge")
        p.mark(rect(D0 - 0.05, D0 - 0.012, low, DZ), y - 0.12, O + "gold_p"); p.mark(rect(D1 + 0.012, D1 + 0.05, low, DZ), y - 0.12, O + "gold_p"); p.box(D0 - 0.3, D1 + 0.3, y - 0.5, y + 0.3, low, low + 0.10, O + "dam_stone", top=O + "ledge")
        p.cyl((D0, y - 0.02, 2.38), (D1, y - 0.02, 2.38), 0.03, O + "gold_dim", 8)
        for i in range(3):                                                  # the curtain
            a = D0 + 0.04 + 1.05 * i; b = a + 1.02; h = 0.92 + (0.0, 0.05, -0.02)[i]; k = [(a, 2.36), (a + 0.02, h), (a + 0.3, h + 0.04), (a + 0.62, h - 0.01), (b - 0.02, h + 0.03), (b, 2.36)]; p.extrude(k, "xz", y - 0.06, y - 0.04, O + "noren")
            for u, w in ((0.22, 0.05), (0.52, 0.07), (0.80, 0.045)):
                p.mark([(a + u, 2.36), (a + u + w, 2.36), (a + u + w * 0.6, h + 0.25), (a + u + w * 0.3, h + 0.25)], y - 0.06, O + "noren_b")
            p.mark([(a + 0.02, h + 0.0), (a + 0.3, h + 0.045), (a + 0.62, h - 0.005), (b - 0.02, h + 0.035), (b - 0.02, h + 0.11), (a + 0.02, h + 0.08)], y - 0.062, O + "noren_l")
        p.mark(circle(D0 + 1.60, 1.62, 0.27, 22), y - 0.064, O + "noren_p"); p.mark(circle(D0 + 1.60, 1.62, 0.20, 22), y - 0.068, O + "noren"); p.mark([(D0 + 1.48, 1.57), (D0 + 1.60, 1.76), (D0 + 1.72, 1.57), (D0 + 1.60, 1.63)], y - 0.072, O + "noren_p")
    # ---------------------------------------------------------- the pillar of the dead railway comes down through the roof
    with S.part("pillar in the lane", sun=0) as p:
        a, b, c, d = 31.4, 32.8, 4.2, 5.4; p.box(a, b, c, d, low, 13.1, O + "pillar", left=O + "pillar_b", right=O + "pillar_b", skip="b"); p.box(a - 0.12, b + 0.12, c - 0.12, d + 0.1, low, low + 0.5, O + "pillar_b", top=O + "pillar")
        for z in (1.9, 4.5, 8.6, 11.0):
            p.wire([(a, c - 0.01, z), (b, c - 0.01, z)], 0.5)
        runs(p, r, a, b, 6.0, c, O + "pillar_p", 7, 2.4, 0.12); runs(p, r, a, b, 12.9, c, O + "pillar_p", 9, 2.6, 0.12); damp(p, r, a, b, low + 0.5, 0.4, c, O + "pillar_p"); crack(p, r, 32.4, 3.9, c, 1.2); flake(p, r, 32.55, 2.6, 0.24, 0.3, 1, 0.05, y=c, mat="pillar_p")
        p.extrude([(31.05, 13.75), (31.05, 13.35), (31.35, 13.0), (32.85, 13.0), (33.15, 13.35), (33.15, 13.75)], "xz", -0.6, 5.5, O + "pillar_b")
    posterette(S, "poster in the lane", 32.08, 0.35, 4.2, 0.92, 0.03)
    # ---------------------------------------------------------- the roof from below: joists, two beams, posts that stand behind the way
    with S.part("lane, ceiling", sun=0, cast=0) as p:
        p.poly([(29, -1.3, 5.99), (29, LANE + 1.5, 5.99), (46, LANE + 1.5, 5.99), (46, -1.3, 5.99)], O + "ceil"); p.poly([(27, -1.3, 5.99), (27, 2, 5.99), (29, 2, 5.99), (29, -1.3, 5.99)], O + "ceil")
        for i in range(14):
            x = 29.15 + 1.27 * i; p.box(x, x + 0.17, -1.25, LANE, 5.70, 5.99, O + "joist", skip="kt")
        for a, b in ((-0.95, 0.24), (0.98, 0.26), (4.3, 0.26)):
            p.box(28.6 if a < 2 else 29.3, 46, a, a + b, 5.40, 5.72, O + "joist_b", skip="t")
    with S.part("lane, posts", sun=0, line=0.85) as p:
        for x in (29.6, 38.0, 45.5):
            z = S_height(x); p.box(x, x + 0.26, 1.0, 1.24, z, 5.42, O + "lpost"); p.mark(rect(x + 0.205, x + 0.245, z + 0.3, 5.4), 1.0, O + "lpost_p"); p.box(x - 0.10, x + 0.36, 0.92, 1.32, z, z + 0.30, O + "dam_stone")
            for s in ((-1, 1) if 30 < x < 45 else (1,) if x < 30 else (-1,)):
                a = x + 0.13; p.extrude([(a + s * 0.13, 4.42), (a + s * 0.13, 4.62), (a + s * 0.92, 5.42), (a + s * 1.12, 5.42)], "xz", 1.04, 1.18, O + "lpost")
            p.extrude([(1.0, 4.36), (1.0, 4.58), (-0.72, 5.42), (-0.95, 5.42)], "yz", x + 0.06, x + 0.20, O + "lpost")
    lanterns = ((32.75, 2.62, 0.90), (33.95, 3.55, 0.94), (35.15, 2.95, 0.84), (37.75, 3.10, 0.88), (39.0, 3.72, 0.94), (40.75, 2.98, 0.84), (42.95, 3.45, 0.94))
    for i, (x, z, h) in enumerate(lanterns):
        y1 = 1.5 + (i % 3) * 0.22; lantern(S, f"lantern {i + 3}", x, y1, z, h, h * 0.385)
        with S.part(f"cord of lantern {i + 3}", sun=0, cast=0, line=0) as p:
            p.box(x - 0.014, x + 0.014, y1 + 0.004, y1 + 0.02, z + h + 0.2, 5.95, O + "lpost")
    green_lantern(36.45, 1.62, 3.42)
    with S.part("lane, light on the wall", sun=0, cast=0, line=0) as p:
        for x, z, a, b, m in ((34.1, 3.5, 2.9, 1.9, "glow"), (39.6, 3.6, 2.6, 1.7, "glow"), (43.0, 3.6, 1.9, 1.6, "glow"), (36.45, 4.0, 1.8, 1.5, "glow_green2")):
            glow(p, x, z, y - 0.2, a, b, O + m, 7)
    # ---------------------------------------------------------- its floor: joints, warm light, the last daylight at both ends
    with S.part("lane, floor", sun=0, cast=0, floor=1) as p:
        for x in (29.4, 31.7, 34.0, 36.4, 38.7, 41.0, 43.2):
            p.wire([(x, BACK, low + 0.004), (x + r.uniform(-0.15, 0.15), LANE, low + 0.004)], 0.28)
        p.wire([(28, BACK + 0.6, low + 0.004), (44, BACK + 0.6, low + 0.004)], 0.25)
    with S.part("lane, light on the floor", sun=0, cast=0, floor=1, line=0) as p:
        el = lambda x, d, a, b, k, n=30: [(x + a * math.cos(math.tau * i / n), d + b * math.sin(math.tau * i / n), low + 0.004 + 0.002 * k) for i in range(n)]
        for x, d, a, b in ((33.6, 1.1, 1.9, 1.5), (36.0, 1.0, 1.5, 1.2), (39.4, 1.2, 1.9, 1.5), (42.6, 1.1, 1.7, 1.4)):
            for k, (q, m) in enumerate(((1.0, "lane_pool"), (0.62, "lane_pool"), (0.34, "lane_pool_b"))):
                v, L, R = max(-1.36, d - b * q), [], []                     # its sides go in steps, as light on wet boards and stones does
                while v < d + b * q - 0.05:
                    h = min(r.uniform(0.10, 0.34), d + b * q - v); c = a * q * math.sqrt(max(0.05, 1 - ((v + h / 2 - d) / (b * q)) ** 2)); u0, u1 = x - c * r.uniform(0.82, 1.08), x + c * r.uniform(0.82, 1.08); L += [(u0, v), (u0, v + h)]; R += [(u1, v), (u1, v + h)]; v += h
                put(p, [(u, w, low + 0.004 + 0.002 * k) for u, w in L + R[::-1]], O + m, (0, 0, 1))
        p.poly([(D0, LANE - 0.5, low + 0.012), (D0 - 0.75, 3.2, low + 0.012), (D1 - 0.55, 3.2, low + 0.012), (D1, LANE - 0.5, low + 0.012)], O + "lane_pool_b"); p.poly([(40.1, LANE - 0.5, low + 0.014), (39.6, 4.4, low + 0.014), (40.75, 4.4, low + 0.014), (41.3, LANE - 0.5, low + 0.014)], O + "wet_dark")
        for _ in range(9):                                                  # wet feet have carried the rain in
            x, d = r.choice((r.uniform(28.2, 30.5), r.uniform(41.5, 43.8))), r.uniform(-1.1, 2.6); streak(p, r, x, d, r.uniform(0.6, 1.8), O + "wet_violet", 0.26)
    maker()
    # ---------------------------------------------------------- a gap between shop and lane: the evening behind it
    arrow_plate(S, "plate: on to the yard", 41.0, 5.02, 0.55, 1.62, 0.66, 1, 1, ropes=0.4); arrow_plate(S, "plate: to the street", 41.0, 5.02, 0.55, 1.62, 0.66, -1, 2, ropes=0.4)


def maker():
    """The old man who makes lanterns, his table, his shelf, and a small roof one can stand on."""
    r = random.Random(12); low = -1.0
    with S.part("stall, back", sun=0, cast=0, line=0.8) as p:
        p.box(34.2, 37.8, 3.4, 3.55, low, 1.86, O + "stall_b"); planks(p, r, 34.2, 37.8, 0.0, 1.8, 3.4, ("", "stall_c", ""), 0.45, 0.36); p.box(34.2, 34.3, 1.9, 3.4, low, 1.86, O + "stall_b", right=O + "stall_c"); p.box(37.7, 37.8, 1.9, 3.4, low, 1.86, O + "stall_b", left=O + "stall_c")
        p.box(34.3, 35.75, 3.1, 3.4, 0.92, 0.98, O + "stall_e"); p.box(36.9, 37.7, 3.1, 3.4, 1.0, 1.06, O + "stall_e")
        for x, z, w, h in ((34.55, 0.98, 0.17, 0.40), (34.98, 0.98, 0.17, 0.40), (35.42, 0.98, 0.19, 0.44)):                # lanterns that have no paper yet
            k = [(x + w * math.sin(math.pi * (0.12 + 0.76 * i / 8)), z + h * i / 8) for i in range(9)]; p.wire([(a, 3.2, b) for a, b in k], 0.5); p.wire([(2 * x - a, 3.2, b) for a, b in k], 0.5)
            for i in range(1, 8):
                a, b = k[i]; p.wire([(a, 3.2, b), (2 * x - a, 3.2, b)], 0.35)
            p.box(x - 0.07, x + 0.07, 3.18, 3.22, z + h - 0.02, z + h + 0.03, O + "stall_e")
        for x, h, c in ((36.98, 0.30, "room_c"), (37.16, 0.22, "cloth"), (37.34, 0.34, "stall_e"), (37.52, 0.26, "noren")):  # rolls of paper
            p.box(x, x + 0.13, 3.14, 3.36, 1.06, 1.06 + h, O + c)
    with S.part("stall, table", sun=0, line=0.8) as p:
        p.box(34.25, 37.75, 1.75, 2.35, low, 0.08, O + "stall"); planks(p, r, 34.25, 37.75, low + 0.1, 0.06, 1.75, ("", "stall_c", ""), 0.5, 0.5); p.box(34.25, 37.75, 1.71, 1.75, low, low + 0.12, O + "stall_b"); p.box(34.1, 37.9, 1.6, 2.45, 0.08, 0.2, O + "stall_e", top=O + "stool_top"); p.mark(rect(34.1, 37.9, 0.165, 0.2), 1.6, O + "gold_p")
        for x in (34.12, 37.74):
            p.box(x, x + 0.14, 1.62, 1.78, 0.2, 1.78, O + "stall"); p.mark(rect(x + 0.09, x + 0.125, 0.25, 1.75), 1.62, O + "lpost_p"); p.extrude([(1.62, 1.12), (1.62, 1.28), (0.42, 1.78), (0.2, 1.78)], "yz", x + 0.03, x + 0.11, O + "stall")
    with S.part("stall, light", sun=0, cast=0, line=0) as p:
        glow(p, 35.35, 0.75, 2.3, 1.25, 0.8, O + "glow", 8); glow(p, 36.0, 1.3, 3.3, 1.6, 0.8, O + "glow", 7)
    x, z, h = 36.5, 0.2, 1.42
    for i, (n, *c) in enumerate((("coat", "coat_deep", "coat_mid", "coat_light", None), ("skin", "skin_deep", "skin_mid", "skin_light", None), ("lines", "white_deep", "white_mid", "coat_fold", None), ("sleeve", "coat_deep", "coat_mid", "coat_light", None), ("hand", "skin_deep", "skin_mid", "shirt_light", None))):
        S.figure(f"lantern maker, {n}", f"maker_{n}", x, 2.62 - 0.012 * i, z, h, dict(deep=O + c[0], mid=O + c[1], light=O + c[2], line=O + "figure_line"))
    lantern(S, "lantern he paints", 35.42, 2.28, 0.26, 0.82, 0.30)
    with S.part("on his table", sun=0, cast=0, line=0.8) as p:
        for x, w, h, c in ((36.98, 0.15, 0.17, "cloth"), (37.2, 0.14, 0.22, "steel"), (37.42, 0.16, 0.14, "cabinet_b")):
            p.box(x, x + w, 1.75, 1.9, 0.2, 0.2 + h, O + c); p.mark(rect(x, x + w, 0.2 + h - 0.035, 0.2 + h - 0.01), 1.75, O + "gold_p")
        for d in (-0.05, 0.0, 0.05):
            p.wire([(37.28 + d * 0.4, 1.8, 0.42), (37.28 + d, 1.8, 0.66)], 0.6)
        p.box(34.4, 34.95, 1.8, 2.2, 0.2, 0.25, O + "poster"); p.box(34.45, 34.9, 1.82, 2.18, 0.25, 0.29, O + "poster")
    # the roof over it: sheets of tin with a pale edge
    with S.part("stall, roof", floor=2, line=0.8) as p:
        p.box(34, 38, -1.3, 3.8, 1.80, 1.90, O + "tin_dark"); f = lambda x, y, z=2.0: (x, y, z)
        for i in range(8):
            a, b = 34 + 0.5 * i, 34.5 + 0.5 * i; m = r.choice(("rust", "rust_b", "tin", "rust")); p.box(a, b, -1.3, 3.8, 1.90, 2.0, O + m, skip="b", front=O + "deck_lip"); p.wire([(b, -1.3, 2.004), (b, 3.8, 2.004)], 0.4)
            for _ in range(2):
                u, v, w, h = r.uniform(a + 0.12, b - 0.12), r.uniform(-0.6, 3.3), r.uniform(0.05, 0.11), r.uniform(0.15, 0.45); p.poly([(u - w, v, 2.004), (u, v - h, 2.004), (u + w, v - h * 0.2, 2.004), (u + w * 0.6, v + h, 2.004), (u - w * 0.7, v + h * 0.7, 2.004)], O + ("tin_p" if "rust" in m else "rust_p"))
        for i in range(9):
            q = 34.1 + 0.46 * i; p.box(q, q + 0.05, -1.32, -1.28, 1.76, 1.82, O + "tin_dark")


def lane_roof():
    """The big flat roof of rusty sheets: the second floor of the way."""
    r = random.Random(12)
    with S.part("roof of the lane", floor=1) as p:
        p.slab([(27, -1.5), (46, -1.5), (46, 8.5), (29, 8.5), (29, 2), (27, 2)], 7.0, 1.0, top=O + "rust_t", side=O + "fascia", lip=O + "lip", rim=O + "fascia", foot=O + "ceil")
        x = 27.0
        while x < 46:                                                       # sheets on its front
            b = min(46, x + r.uniform(0.7, 0.95)); b = 46 if 46 - b < 0.3 else b; m = r.random()
            if m < 0.55:
                p.mark(rect(x + 0.02, b - 0.02, 6.05, 6.87), -1.5, O + ("fascia_b" if m < 0.25 else "fascia_c"), 0.003)
            p.wire([(x, -1.512, 6.02), (x, -1.512, 6.87)], 0.5) if x > 27 else None; p.mark(rect(x + 0.05, x + 0.085, 6.05, 6.86), -1.503, O + "fascia_e", 0.004)
            for _ in range(r.choice((0, 1, 1, 2))):
                p.mark(broken(r, r.uniform(x + 0.25, b - 0.2), r.uniform(6.2, 6.75), r.uniform(0.18, 0.5), r.uniform(0.08, 0.2), 0, 0.05), -1.506, O + r.choice(("fascia_p", "fascia_c", "rust_p")), 0.004)
            x = b
        runs(p, r, 27, 46, 6.87, -1.51, O + "fascia_d", 20, 0.55, 0.06); p.box(27, 46, -1.54, -1.50, 5.98, 6.06, O + "tin_dark")
        for i in range(24):                                                 # the sheets on top, their seams run into the picture
            a = 29 + 0.71 * i
            if a >= 46:
                break
            b = min(46, a + 0.71); m = r.choice(("rust_t", "rust_u", "tin_t", "rust_u", "rust_t")); p.poly([(a, -1.38, 7.004), (b, -1.38, 7.004), (b, 8.5, 7.004), (a, 8.5, 7.004)], O + m); p.wire([(a, -1.38, 7.008), (a, 8.5, 7.008)], 0.4)
            for _ in range(3):
                u, v, w, h = r.uniform(a + 0.15, b - 0.15), r.uniform(-0.8, 7.8), r.uniform(0.06, 0.14), r.uniform(0.2, 0.7); w = min(w, u - a - 0.02, b - u - 0.02); v = min(v, 8.4 - h); p.poly([(u - w, v, 7.007), (u, max(-1.36, v - h), 7.007), (u + w, max(-1.3, v - h * 0.2), 7.007), (u + w * 0.6, v + h, 7.007), (u - w * 0.7, v + h * 0.7, 7.007)], O + ("rust_p" if "tin" in m else r.choice(("tin_p", "rust_q"))))
        p.wire([(29, 3.4, 7.009), (46, 3.4, 7.009)], 0.45)


# ================================================================== the goods yard
def bent_arrow(pts, w, head=1.9, long=1.5):
    """The outline of an arrow along a bent line. head: how much wider its point is than its shaft."""
    P = [Vector(q) for q in pts]; u = (P[-1] - P[-2]).normalized(); tip = P[-1]; P[-1] = tip - u * w * long; way = [(b - a).normalized() for a, b in zip(P, P[1:])]; A, B = [], []
    for i, q in enumerate(P):
        a, b = way[max(i - 1, 0)], way[min(i, len(way) - 1)]; m = Vector((-(a + b).y, (a + b).x)).normalized(); k = w / 2 / max(0.4, m.dot(Vector((-b.y, b.x)))); A.append(q + m * k); B.append(q - m * k)
    n = Vector((-u.y, u.x)); return [tuple(q) for q in A] + [tuple(P[-1] + n * w * head / 2), tuple(tip), tuple(P[-1] - n * w * head / 2)] + [tuple(q) for q in B[::-1]]


def rust_spot(p, r, x, z, w, h, y, mat="rust_q", tears=2, step=0.05):
    """Paint that has come off iron: a torn spot, and what has run down from it."""
    p.mark(broken(r, x, z, w, h * 0.62, 0, step), y - 0.002, O + mat, 0.003); p.mark(broken(r, x + w * r.uniform(-0.3, 0.3), z + h * 0.34, w * 0.5, h * 0.42, 0, step), y - 0.002, O + mat, 0.0035)
    for _ in range(3):
        p.mark(broken(r, x + w * r.uniform(-0.9, 0.9), z + h * r.uniform(-0.8, 0.8), w * r.uniform(0.08, 0.2), h * r.uniform(0.08, 0.16), 0, step), y - 0.002, O + mat, 0.003)
    for i in range(tears):
        run(p, r, x + w * (0.30 - 0.52 * i / max(1, tears - 1) + r.uniform(-0.05, 0.05)), z - h * 0.18, h * (0.5 + 0.9 * r.random()), r.uniform(0.025, 0.045), y - 0.004, O + mat)


def yard():
    """Freight that nobody has fetched: two crates under a tarpaulin, a container, planks up to the roof. On the wall behind it an arrow."""
    r = random.Random(47); y = YARD
    with S.part("yard, wall") as p:
        p.box(47.4, 55, y, y + 0.4, -0.2, 6.2, O + "plaster", right=O + "side_low", left=O + "side_low"); p.box(47.2, 55.1, y - 0.25, y + 0.6, 6.2, 6.42, O + "tin_dark"); p.box(47.2, 55.1, y - 0.28, y - 0.25, 6.2, 6.42, O + "tin_edge")
        runs(p, r, 47.4, 55, 6.2, y, O + "plaster_drip", 22, 1.5, 0.12); shade_under(p, r, 47.4, 55, 6.2, y, 0.3)
        flake(p, r, 48.0, 1.7, 0.7, 1.0, 2, y=y); flake(p, r, 54.2, 5.0, 0.8, 0.6, 1, y=y); flake(p, r, 50.0, 5.5, 0.5, 0.3, 1, y=y, mat="wall_off"); crack(p, r, 53.4, 6.0, y, 1.6); crack(p, r, 48.7, 6.1, y, 0.9); damp(p, r, 47.4, 55, 0, 0.55, y - 0.002, O + "foot_low2"); specks(p, r, 47.5, 55, 0.4, 2.0, y - 0.003, O + "plaster_dirt", 16, 0.06); moss(p, r, 47.4, 55, 0, y - 0.01, 9, 0.4)
    for when in (1, 2):
        with S.part(f"arrow on the wall {when}", when=when, cast=0) as p:
            q = [(51.7, 1.3), (51.7, 2.75), (48.55, 4.65)]; p.mark(bent_arrow(q if when == 1 else [q[2], q[1], (51.7, 1.35)], 0.60), y - 0.005, O + "red_paint")
            g = random.Random(when)
            for u, v, w, h in ((51.62, 2.2, 0.22, 0.10), (50.3, 3.62, 0.3, 0.09), (51.85, 1.7, 0.12, 0.2), (49.9, 3.80, 0.12, 0.12), (51.2, 3.12, 0.16, 0.08)):   # the paint is old
                p.mark(broken(g, u, v, w, h, 0, 0.04), y - 0.008, O + "plaster_c")
            for u, h in ((51.45, 0.5), (51.95, 0.35), (50.6, 0.55), (49.6, 0.4)):
                run(p, g, u, 1.4 if u > 51.3 else 3.15 + (51.0 - u) * 0.62, h, 0.05, y - 0.006, O + "red_paint")
    with S.part("yard, floor", sun=0, cast=0, floor=1) as p:
        for x in (48.6, 50.9, 53.2):
            p.wire([(x, BACK, 0.004), (x, y, 0.004)], 0.28)
        p.wire([(47, BACK + 0.6, 0.004), (55, BACK + 0.6, 0.004)], 0.25)
    # ---------------------------------------------------------- crates
    with S.part("crates", floor=1, line=0.85) as p:
        for a, b in ((49.0, 50.48), (50.52, 52.0)):
            p.box(a, b, -1.36, 1.2, 0.0, 1.94, O + "crate", left=O + "crate_s", right=O + "crate_s"); q = -1.36
            for i in range(1, 5):
                p.wire([(a + 0.14, q - 0.008, 0.06 + 1.84 * i / 5), (b - 0.14, q - 0.008, 0.06 + 1.84 * i / 5)], 0.5)
            for c, d in ((a, a + 0.16), (b - 0.16, b)):
                p.box(c, d, q - 0.045, q, 0, 1.94, O + "crate_b", skip="k")
            for c, d in ((0.0, 0.17), (1.70, 1.90)):
                p.box(a + 0.16, b - 0.16, q - 0.04, q, c, d, O + "crate_b", skip="klr")
            k = 1 if a < 50 else -1; m, w = (a + b) / 2, 0.58; p.extrude([(m - k * w, 0.17), (m - k * (w - 0.18), 0.17), (m + k * w, 1.70), (m + k * (w - 0.18), 1.70)], "xz", q - 0.035, q, O + "crate_b", back=False)
            p.bolts([(c, d) for c in (a + 0.08, b - 0.08) for d in (0.09, 1.80)], q - 0.045, 0.02); specks(p, r, a + 0.2, b - 0.2, 0.3, 1.6, q - 0.004, O + "crate_d", 6, 0.05); damp(p, r, a, b, 0.0, 0.13, q - 0.047, O + "crate_d", False)
    with S.part("number on the crate", cast=0, reads=1, line=0.85) as p:       # a number is not to be read in a mirror
        letters(p, "2", [49.36], 0.86, 0.42, -1.366, O + "crate_ink", 0.13)
    with S.part("tarpaulin over the crates", floor=1, line=0.85) as p:
        q = -1.56; p.box(48.96, 52.04, q, 1.26, 1.94, 2.0, O + "tarp_e", front=O + "deck_lip", top=O + "tarp_t")
        hem = [(48.96, 1.52), (49.35, 1.36), (49.8, 1.18), (50.15, 1.30), (50.55, 1.52), (50.95, 1.38), (51.3, 1.16), (51.65, 1.28), (52.04, 1.50)]; p.extrude([(48.96, 1.94)] + hem + [(52.04, 1.94)], "xz", q, q + 0.05, O + "tarp_e", back=False)
        for a, b, c in ((49.78, 1.24, 0.13), (50.52, 1.56, -0.08), (51.28, 1.22, 0.12), (49.2, 1.46, 0.07), (51.8, 1.42, -0.07)):              # its folds
            p.mark([(a, b), (a + c * 0.5, b + 0.02), (a + c, 1.93), (a + c * 0.45, 1.93)], q, O + "tarp_f")
        p.box(48.96, 49.0, q, 1.26, 1.5, 1.94, O + "tarp_e"); p.box(52.0, 52.04, q, 1.26, 1.5, 1.94, O + "tarp_e")
        for a in (49.8, 51.3):                                              # rope that holds it down
            p.tube([(a, q - 0.02, 1.22), (a + 0.02, q - 0.02, 0.6), (a - 0.02, q - 0.01, 0.12)], 0.022, O + "rope", 5)
    # ---------------------------------------------------------- the container: folded iron between a frame, on three beams
    with S.part("container", floor=1, line=0.8) as p:
        for x in (52.1, 53.25, 54.4):
            p.box(x, x + 0.5, -1.32, 1.3, 0, 0.32, O + "crate_s", front=O + "crate_d")
        n, a, b = 12, 52.2, 54.8; w = (b - a) / n; k = []
        for i in range(n):
            u = a + w * i; k += [(u, -1.27), (u + w * 0.14, -1.37), (u + w * 0.52, -1.37), (u + w * 0.66, -1.27)]
        p.extrude([(a, 1.3)] + k + [(b, -1.27), (b, 1.3)], "xy", 0.52, 3.72, O + "box", back=False)
        for c, d in ((52.0, 52.2), (54.8, 55.0)):
            p.box(c, d, -1.42, 1.4, 0.32, 3.92, O + "box_f", left=O + "box_s", right=O + "box_s")
        p.box(52.0, 55.0, -1.42, 1.4, 0.32, 0.52, O + "box_f"); p.box(52.0, 55.0, -1.42, 1.4, 3.72, 3.92, O + "box_f"); p.box(52.0, 55.0, -1.44, 1.42, 3.92, 4.0, O + "box_f", top=O + "box_t", front=O + "deck_lip")
        for c in (52.0, 54.8):
            for z in (0.32, 3.72):
                p.mark(rect(c + 0.05, c + 0.15, z + 0.05, z + 0.15), -1.42, O + "hole")
        p.box(53.0, 53.95, -1.40, -1.37, 1.72, 2.66, O + "sign_frame"); p.box(53.03, 53.92, -1.415, -1.40, 1.75, 2.63, O + "sign", skip="k"); specks(p, r, 53.1, 53.85, 1.8, 2.55, -1.418, O + "sign_drip", 5, 0.03)
        rust_spot(p, r, 52.52, 3.28, 0.5, 0.5, -1.375, "box_r"); rust_spot(p, r, 54.36, 1.0, 0.62, 0.5, -1.375, "box_r", 3); rust_spot(p, r, 52.8, 0.74, 0.5, 0.2, -1.375, "box_r", 0); rust_spot(p, r, 54.5, 3.5, 0.36, 0.22, -1.375, "box_r", 1); runs(p, r, 52.0, 55.0, 3.72, -1.43, O + "box_d", 9, 0.3, 0.05); runs(p, r, 52.2, 54.8, 3.70, -1.374, O + "box_d", 9, 1.3, 0.08)
        moss(p, r, 52.0, 55.0, 0.0, -1.44, 4, 0.2)
    with S.part("number of the container", cast=0, reads=1, line=0.8) as p:
        letters(p, "3", [53.47], 1.88, 0.62, -1.42, O + "red_p", 0.17)
    # ---------------------------------------------------------- the planks up to the roof
    top = lambda x: 7 - (x - 46) / 2
    with S.part("planks", floor=1, line=0.85) as p:
        n = 14; e = 0.447
        for i in range(n):
            a, b = 46 + 6 * i / n, 46 + 6 * (i + 1) / n; m = r.choice(("board", "board", "board_b")); y0 = -1.2 + r.uniform(-0.05, 0.03)
            put(p, [(a, y0, top(a)), (b, y0, top(b)), (b, 0.6, top(b)), (a, 0.6, top(a))], O + m, (0, 0, 1)); put(p, [(a, y0, top(a) - 0.09), (b, y0, top(b) - 0.09), (b, y0, top(b)), (a, y0, top(a))], O + "deck_lip"); p.wire([(b, y0, top(b) + 0.004), (b, 0.6, top(b) + 0.004)], 0.5)
            if i % 2 == 0 and i:
                p.box(a + 0.02, a + 0.10, -1.12, 0.5, top(a) - 0.04, top(a) + 0.05, O + "board_d", skip="b")
        for q in (-1.12, 0.34):                                             # two beams carry them
            p.extrude([(46.05, top(46.05) - 0.09), (52, top(52) - 0.09), (52, top(52) - 0.3), (46.05, top(46.05) - 0.3)], "xz", q, q + 0.18, O + "board_s")
        put(p, [(46, -1.2, top(46) - 0.092), (52, -1.2, top(52) - 0.092), (52, 0.6, top(52) - 0.092), (46, 0.6, top(46) - 0.092)], O + "board_u", (0, 0, -1)); p.box(51.7, 52.0, -1.1, 0.5, 3.62, 3.92, O + "steel")
    with S.part("planks, rope", cast=0, line=0.85) as p:
        P4 = [(46.3 + 1.8 * i, top(46.3 + 1.8 * i)) for i in range(4)]
        for x, z in P4:
            p.box(x - 0.045, x + 0.045, 0.55, 0.64, z - 0.35, z + 1.08, O + "lpost")
        for (a, u), (b, v) in zip(P4, P4[1:]):
            p.tube([(a + (b - a) * i / 7, 0.53, u + 1.0 + (v - u) * i / 7 - 0.24 * math.sin(math.pi * i / 7)) for i in range(8)], 0.026, O + "rope", 5)
            for t, w, h in ((0.36, 0.17, 0.62), (0.7, 0.13, 0.46)):         # strips of red cloth, one sees them from below
                x, z = a + (b - a) * t, u + 1.0 + (v - u) * t - 0.24 * math.sin(math.pi * t); p.extrude([(x - w / 2, z), (x + w / 2, z - 0.03), (x + w * 0.72, z - h), (x + w * 0.1, z - h * 0.8), (x - w * 0.42, z - h * 1.05)], "xz", 0.50, 0.515, O + "cloth_red"); p.mark([(x - w * 0.1, z - 0.02), (x + w * 0.16, z - 0.03), (x + w * 0.2, z - h * 0.7)], 0.50, O + "cloth_red_d")
    # ---------------------------------------------------------- one lamp over the freight
    with S.part("lamp of the yard", cast=0, line=0.85) as p:
        p.tube([(55.1, 1.75, 9.6), (54.25, 1.75, 9.6), (54.0, 1.75, 9.45), (54.0, 1.75, 9.2)], 0.05, O + "drain", 8); p.extrude([(53.82, 9.24), (54.18, 9.24), (54.52, 8.92), (53.48, 8.92)], "xz", 1.5, 2.0, O + "drain")
    with S.part("lamp of the yard, light", sun=0, cast=0, line=0) as p:
        p.mark([(53.6, 8.925), (54.4, 8.925), (54.28, 8.80), (53.72, 8.80)], 1.6, O + "tube"); glow(p, 54, 8.82, 1.55, 1.1, 0.8, O + "glow_soft", 16); [p.poly([(53.7, 1.75 + 0.01 * i, 8.85), (54.3, 1.75 + 0.01 * i, 8.85), (min(55.0, 54.3 + 0.6 * h), 1.75 + 0.01 * i, 8.85 - h), (53.7 - 0.6 * h, 1.75 + 0.01 * i, 8.85 - h)][::-1], O + "lamp_beam") for i, h in enumerate((1.2, 5.0))]
    with S.part("lamp of the yard, on the container", sun=0, cast=0, floor=1, line=0) as p:
        for k, (a, b) in enumerate(((1.30, 1.0), (0.85, 0.62))):
            p.poly([(53.55 + a * math.cos(math.tau * i / 26), 0.15 + b * math.sin(math.tau * i / 26), 4.004 + 0.002 * k) for i in range(26)], O + "lamp_pool")


def leg():
    """The steel leg of the dead railway: one looks through it. Down at the street a locked gate."""
    r = random.Random(55)
    with S.part("steel leg", cast=0, line=0.85) as p:
        for q, m, s in ((-1.5, "leg", "leg_s"), (1.7, "leg_b", "leg_b")):
            for x in (55.0, 56.55):
                p.box(x, x + 0.45, q, q + 0.6, 0.0, 13.9, O + m, left=O + s, right=O + s, skip="kbt"); p.box(x - 0.06, x + 0.51, q - 0.04, q + 0.64, 0, 0.22, O + s)
                if q < 0:
                    p.mark(rect(x + 0.05, x + 0.085, 0.24, 13.8), q, O + "leg_p"); rust_spot(p, r, x + 0.24, 6.4 + x % 1, 0.2, 0.3, q, "rust_q", 1); rust_spot(p, r, x + 0.2, 10.4 - x % 1, 0.22, 0.4, q, "rust_q", 1); runs(p, r, x, x + 0.45, 13.8, q, O + "leg_d", 4, 2.2, 0.08)
            for i in range(4):
                z, y = 0.25 + 3.42 * i, q + 0.2
                for a, b in ((55.40, 56.60), (56.60, 55.40)):
                    d = 0.075; p.extrude([(a - d, z + 0.1), (a + d, z + 0.1), (b + d, z + 3.3), (b - d, z + 3.3)], "xz", y + (0.06 if a > b else 0), y + (0.12 if a > b else 0.06), O + m, side=O + s, back=False)
                p.box(55.42, 56.58, y - 0.03, y + 0.15, z - 0.12, z + 0.10, O + m, bottom=O + s)
                if q < 0:
                    p.box(55.86, 56.14, y - 0.05, y, z + 1.5, z + 1.9, O + "leg_s"); p.bolts([(55.93, z + 1.58), (56.07, z + 1.58), (55.93, z + 1.82), (56.07, z + 1.82)], y - 0.05, 0.018)
        for x in (55.02, 56.72):                                            # and on its narrow sides
            for i in range(4):
                z = 0.35 + 3.42 * i; p.extrude([(-0.9, z), (-0.76, z), (1.7, z + 3.1), (1.56, z + 3.1)], "yz", x, x + 0.08, O + "leg_b")
    with S.part("gate", cast=0, line=0.7) as p:
        q = -0.95; p.poly([(55.45, q, 0.0), (56.55, q, 0.0), (56.55, q, 5.4), (55.45, q, 5.4)], O + "mesh"); p.box(55.45, 56.55, q - 0.06, q + 0.04, 5.3, 5.44, O + "leg"); p.box(55.45, 56.55, q - 0.06, q + 0.04, 2.62, 2.74, O + "leg")
        for i in range(-3, 15):
            for k in (1, -1):
                a, b, u, v = 55.45, 56.55, 0.38 * i, 0.38 * i + 0.95
                if k < 0:
                    u, v = v, u
                t0, t1 = sorted(((0.0 - u) / (v - u), (5.3 - u) / (v - u))); t0, t1 = max(0, t0), min(1, t1)
                if t1 - t0 > 0.05:
                    p.wire([(a + (b - a) * t0, q - 0.012, u + (v - u) * t0), (a + (b - a) * t1, q - 0.012, u + (v - u) * t1)], 0.42)
        p.poly([(55.0, -0.9, 0.0), (55.0, 1.7, 0.0), (55.0, 1.7, 5.4), (55.0, -0.9, 5.4)][::-1], O + "mesh")
        p.tube([(55.3, -1.54, 1.32), (55.62, -1.58, 1.14), (56.0, -1.6, 1.08), (56.38, -1.58, 1.14), (56.72, -1.54, 1.32)], 0.035, O + "chain", 6); p.box(55.87, 56.13, -1.66, -1.58, 0.78, 1.04, O + "lock"); p.tube([(55.93, -1.62, 1.02), (55.94, -1.62, 1.17), (56.0, -1.62, 1.21), (56.06, -1.62, 1.17), (56.07, -1.62, 1.02)], 0.022, O + "chain", 6)
    stop_disc("no way through", 56.0, 2.42, -1.56, 0.62)


def stop_disc(name, x, z, y, a, when=0):
    """A round red plate with a pale bar."""
    with S.part(name, cast=0, line=0.85, when=when) as p:
        p.extrude(circle(x, z, a, 30), "xz", y, y + 0.05, O + "disc"); p.mark(circle(x, z, a * 0.87, 30), y, O + "disc_red", 0.004); p.mark(rect(x - a * 0.56, x + a * 0.56, z - a * 0.16, z + a * 0.16), y, O + "disc_p", 0.008); q = random.Random(int(x * 10)); [p.mark(broken(q, x + u * a, z + v * a, a * 0.3, a * 0.2, 0, 0.04), y, O + "disc_rust", 0.010) for u, v in ((-0.42, -0.52), (0.5, 0.45))]


# ================================================================== on the roofs
def on_the_roof():
    """Pigeons live here: their loft, a washing line."""
    r = random.Random(39); low = 7.0
    with S.part("pigeon loft", line=0.85) as p:
        p.box(39.2, 42.8, 0.6, 3.0, low, 8.75, O + "loft", left=O + "loft_s", right=O + "loft_s", skip="b"); planks(p, r, 39.2, 42.8, low, 8.75, 0.6, ("", "", "loft_b"), 0.42, 0.45); p.box(39.1, 42.9, 0.5, 3.1, low, low + 0.14, O + "board_s")
        a, b, c, d = 39.5, 41.2, 7.4, 8.5
        for u0, u1, v0, v1 in ((a - 0.1, b + 0.1, d, d + 0.1), (a - 0.1, b + 0.1, c - 0.1, c), (a - 0.1, a, c, d), (b, b + 0.1, c, d), (a, b, 7.86, 7.92)):
            p.box(u0, u1, 0.53, 0.6, v0, v1, O + "board_s")
        p.box(41.5, 42.5, 0.54, 0.6, 7.12, 8.6, O + "loft_d"); line_of(p, [(41.58, 7.2), (42.42, 8.52)], 0.10, 0.535, O + "board_s"); [p.box(41.5, 42.5, 0.51, 0.54, z, z + 0.1, O + "board_s") for z in (7.14, 8.48)]; p.box(42.32, 42.4, 0.49, 0.53, 7.75, 7.92, O + "steel")
    with S.part("pigeon loft, wire", sun=0, cast=0) as p:
        p.mark(rect(39.5, 41.2, 7.4, 8.5), 0.592, O + "hole"); p.mark([(39.5, 7.4), (41.2, 7.4), (41.2, 8.5), (40.85, 8.5), (40.3, 7.8), (39.5, 7.66)], 0.586, O + "loft_in"); p.mark(rect(39.5, 41.2, 7.86, 7.92), 0.58, O + "board_s"); p.mark([(39.86, 7.92), (39.95, 7.96), (40.02, 8.12), (39.98, 8.2), (39.88, 8.2), (39.84, 8.12), (39.72, 8.0), (39.6, 7.94)], 0.576, O + "loft_bird"); p.mark([(40.36, 7.4), (40.44, 7.42), (40.56, 7.6), (40.54, 7.68), (40.44, 7.68), (40.38, 7.58), (40.26, 7.48), (40.12, 7.42)], 0.576, O + "loft_bird")
        for i in range(1, 11):
            p.wire([(39.5 + 0.155 * i, 0.56, 7.4), (39.5 + 0.155 * i, 0.56, 8.5)], 0.45)
        for z in (7.56, 7.72, 8.06, 8.22, 8.38):
            p.wire([(39.5, 0.56, z), (41.2, 0.56, z)], 0.45)
    with S.part("pigeon loft, lamp", sun=0, cast=0, line=0) as p:
        p.mark(circle(41.36, 8.62, 0.085, 14), 0.45, O + "tube"); glow(p, 41.36, 8.6, 0.42, 0.95, 0.6, O + "glow_hot", 6)
    with S.part("pigeon loft, roof", floor=2, line=0.85) as p:
        p.box(39, 43, -1.2, 3.2, 8.78, 8.9, O + "tin_dark", bottom=O + "ceil"); x = 39.0
        for i in range(8):
            m = r.choice(("rust_t", "tin_t", "rust_u", "rust_t")); p.box(x, x + 0.5, -1.2, 3.2, 8.9, 9.0, O + m, skip="b", front=O + "deck_lip"); u, v, w, h = x + r.uniform(0.15, 0.3), r.uniform(0, 2.4), r.uniform(0.05, 0.1), r.uniform(0.2, 0.5); p.poly([(u - w, v, 9.004), (u, v - h, 9.004), (u + w, v - h * 0.2, 9.004), (u + w * 0.6, v + h, 9.004), (u - w * 0.7, v + h * 0.7, 9.004)], O + ("rust_p" if "tin" in m else "tin_p")); x += 0.5
        for x in (39.3, 42.55):
            p.extrude([(0.6, 8.05), (0.6, 8.22), (-0.72, 8.78), (-0.95, 8.78)], "yz", x, x + 0.13, O + "board_s")
    with S.part("washing", line=0.8) as p:
        for x in (43.9, 45.75):
            p.box(x - 0.04, x + 0.04, 1.6, 1.68, low, 9.5, O + "lpost"); p.box(x - 0.2, x + 0.2, 1.58, 1.60, 9.28, 9.36, O + "lpost")
        rope = [(43.9 + 1.85 * i / 8, 1.62, 9.4 - 0.16 * math.sin(math.pi * i / 8)) for i in range(9)]; p.tube(rope, 0.016, O + "rope", 4)
        for x, w, h, m in ((44.12, 0.52, 0.98, "wash_a"), (44.80, 0.38, 0.66, "wash_b"), (45.26, 0.40, 0.92, "wash_c")):
            z = 9.30; L = [(x, z), (x + w, z - 0.02), (x + w + 0.03, z - h), (x + w * 0.66, z - h - 0.05), (x + w * 0.3, z - h + 0.02), (x - 0.03, z - h - 0.02)]; p.extrude(L, "xz", 1.60, 1.61, O + m)
            for u in (0.24, 0.62):
                p.mark([(x + w * u, z - 0.05), (x + w * u + 0.07, z - 0.05), (x + w * u + 0.05, z - h * 0.85)], 1.60, O + m + "d")


def attic():
    """The house whose gable carries the island of track: a steep tin roof with light on it, a flat top, a chimney with an arrow, the gable."""
    r = random.Random(8); hot = lambda x: 10 - (x - 31) / 2
    with S.part("attic, front", line=0.85) as p:
        p.extrude([(31, 7.0), (36.94, 7.0), (31, 9.97)], "xz", -1.42, 1.95, O + "side_low", front=O + "plaster_b", back=False); runs(p, r, 31.1, 33.6, 8.55, -1.42, O + "plaster_drip", 7, 0.8, 0.10); damp(p, r, 31, 36.4, 7.0, 0.22, -1.424, O + "plaster_dirt"); crack(p, r, 32.2, 9.0, -1.42, 1.0)
        a, b, c, d = 31.6, 32.7, 7.55, 8.25; p.box(a - 0.07, b + 0.07, -1.47, -1.42, c - 0.07, d + 0.07, O + "frame"); p.mark(rect(a, b, c, d), -1.47, O + "hole"); [p.box(a, b, -1.50, -1.47, c + 0.13 * i, c + 0.13 * i + 0.05, O + "frame") for i in range(1, 5)]
    with S.part("attic, tin roof", floor=1, line=0.85) as p:
        n = 8
        for i in range(n):
            a, b = 31 + 6 * i / n, 31 + 6 * (i + 1) / n; m = ("rust_t", "rust_u", "tin_t", "rust_t", "rust_u", "rust_t", "tin_t", "rust_u")[i]
            put(p, [(a, -1.5, hot(a)), (b, -1.5, hot(b)), (b, 2, hot(b)), (a, 2, hot(a))], O + m, (0, 0, 1)); put(p, [(a, -1.5, hot(a) - 0.1), (b, -1.5, hot(b) - 0.1), (b, -1.5, hot(b)), (a, -1.5, hot(a))], O + "deck_lip"); p.wire([(a, -1.5, hot(a) + 0.004), (a, 2, hot(a) + 0.004)], 0.5)
            for _ in range(2):
                u, v, w, h = r.uniform(a + 0.2, b - 0.2), r.uniform(-0.9, 1.4), r.uniform(0.08, 0.16), r.uniform(0.15, 0.4); L = [(u - w, v), (u, v - h), (u + w, v - h * 0.2), (u + w * 0.6, v + h), (u - w * 0.7, v + h * 0.7)]; put(p, [(q, t, hot(q) + 0.006) for q, t in L], O + ("rust_p" if "tin" in m else r.choice(("tin_p", "rust_q"))), (0, 0, 1))
        put(p, [(31, -1.48, hot(31) - 0.1), (37, -1.48, hot(37) - 0.1), (37, 2, hot(37) - 0.1), (31, 2, hot(31) - 0.1)], O + "tin_dark", (0, 0, -1)); p.box(31.0, 31.14, -1.46, 2.0, 9.9, 10.02, O + "tin_dark")
    with S.part("attic, upper room", floor=1, line=0.85) as p:
        p.box(27, 31, -1.42, 2, 7, 9.86, O + "plaster_b", left=O + "side_low", right=O + "side_low"); p.box(27, 31.06, -1.5, 2.04, 9.86, 10.0, O + "kerb", top="floor", front=O + "deck_lip")
        q = -1.42; runs(p, r, 27, 31, 9.86, q, O + "plaster_drip", 15, 1.3, 0.12); shade_under(p, r, 27, 31, 9.86, q, 0.16); damp(p, r, 27, 31, 7.0, 0.26, q - 0.004, O + "plaster_dirt"); flake(p, r, 30.3, 8.2, 0.7, 0.9, 2, y=q, mat="plaster_off"); flake(p, r, 27.4, 8.9, 0.34, 0.3, 1, y=q, mat="wall_off"); crack(p, r, 29.7, 9.8, q, 1.2); specks(p, r, 27.1, 30.9, 7.2, 8.2, q - 0.004, O + "plaster_dirt", 14, 0.05)
        a, b, c, d = 28.0, 29.3, 7.75, 8.95; p.box(a - 0.09, b + 0.09, q - 0.05, q, c - 0.02, d + 0.08, O + "frame"); p.mark(rect(a, b, c + 0.05, d), q - 0.05, O + "pane_d"); p.mark([(a + 0.1, c + 0.12), (a + 0.26, c + 0.12), (a + 0.62, d - 0.08), (a + 0.46, d - 0.08)], q - 0.054, O + "glass_shine"); p.box(a - 0.16, b + 0.16, q - 0.12, q, c - 0.1, c, O + "ledge")
        for u, v, w, h in (((a + b) / 2 - 0.03, (a + b) / 2 + 0.03, c, d), (a, b, (c + d) / 2 + 0.12, (c + d) / 2 + 0.18)):
            p.box(u, v, q - 0.08, q - 0.05, w, h, O + "frame")
        pipe(p, [(29.75, q - 0.1, 9.86), (29.75, q - 0.1, 7.0)], 0.06, collars=[((29.75, q - 0.1, z), (0, 0, 1)) for z in (9.2, 7.7)])
    with S.part("chimney", floor=1, line=0.8) as p:
        q = -1.36; p.box(27, 29, q, 1.76, 10, 11.78, O + "tile", left=O + "tile_s", right=O + "tile_s"); p.box(26.9, 29.1, -1.46, 1.86, 11.78, 12.0, O + "kerb", top="floor", front=O + "deck_lip"); p.box(27.1, 28.9, -1.40, 1.7, 11.66, 11.78, O + "kerb")
        for j in range(1, 7):
            z = 10 + 0.28 * j; p.wire([(27, q - 0.006, z), (29, q - 0.006, z)], 0.35) if z < 11.6 else None
        for j in range(6):
            for i in range(5):
                x = 27.0 + 0.42 * i + 0.21 * (j % 2)
                if 27.05 < x < 28.95:
                    p.wire([(x, q - 0.006, 10 + 0.28 * j), (x, q - 0.006, min(11.66, 10.28 + 0.28 * j))], 0.35)
                if r.random() < 0.28 and x + 0.42 < 29:
                    p.mark(rect(x + 0.015, x + 0.405, 10.015 + 0.28 * j, min(11.64, 10.265 + 0.28 * j)), q, O + r.choice(("tile_b", "tile_c")), 0.002)
        runs(p, r, 27.1, 28.9, 11.66, q - 0.003, O + "tile_d", 7, 0.7, 0.09)
    with S.part("chimney, arrow", cast=0) as p:
        p.mark(bent_arrow([(28.0, 10.28), (28.0, 11.5)], 0.24, 3.0, 2.0), -1.37, O + "white_paint"); g = random.Random(3); [p.mark(broken(g, u, v, 0.12, 0.05, 0, 0.03), -1.376, O + "tile_b") for u, v in ((27.95, 10.5), (28.05, 10.86), (27.86, 11.16))]
    with S.part("gable", line=0.85) as p:
        q = -1.5; p.box(26, 27, q, 1.6, 5.0, 13.8, O + "plaster_b", left=O + "side_low", right=O + "side_low", bottom=O + "ceil"); runs(p, r, 26, 27, 13.8, q, O + "plaster_drip", 9, 3.2, 0.12); flake(p, r, 26.42, 6.7, 0.5, 0.8, 2, y=q); flake(p, r, 26.6, 11.4, 0.4, 0.6, 1, y=q, mat="wall_off"); crack(p, r, 26.3, 12.6, q, 1.6); crack(p, r, 26.8, 10.0, q, 1.1); damp(p, r, 26, 27, 5.0, 0.3, q - 0.004, O + "plaster_dirt")
        for z in (7.0, 10.0):
            p.wire([(26, q - 0.004, z), (27, q - 0.004, z)], 0.4)
        p.box(25.94, 27.04, q - 0.05, 1.64, 4.78, 5.02, O + "lpost"); p.box(25.9, 27.1, q - 0.06, 1.66, 13.62, 13.8, O + "lpost")
        for z, x in ((12.9, 26.14), (12.9, 26.86)):
            p.bolts([(x, z)], q, 0.05)
    with S.part("post under the gable", line=0.85) as p:
        z = S_height(26.5); p.box(26.2, 26.8, 0.8, 1.4, z, 4.8, O + "lpost"); p.mark(rect(26.70, 26.76, z + 0.5, 4.7), 0.8, O + "lpost_p"); p.box(26.05, 26.95, 0.65, 1.55, z - 0.2, z + 0.36, O + "dam_stone"); [p.box(26.17, 26.83, 0.77, 1.43, q, q + 0.12, O + "steel") for q in (1.2, 3.4)]
        p.extrude([(0.8, 3.6), (0.8, 3.95), (-0.9, 4.8), (-1.3, 4.8)], "yz", 26.38, 26.62, O + "lpost")
    posterette(S, "poster on the gable", 26.5, 8.65, -1.5, 0.82, 0.05)


# ================================================================== the dead railway
def girder(name, r, a, b, y0, y1):
    """A piece of the railway one runs on: a bed of dirt with sleepers, rails behind her feet, and under it two iron girders with cross beams between them."""
    with S.part(name, floor=1, line=0.85) as p:
        p.box(a, b, y0, y1, 14.88, 15.0, O + "bed", front=O + "deck_lip", bottom=O + "iron_u", left=O + "iron_s", right=O + "iron_s"); x = a + 0.2
        while x < b - 0.4:
            w = r.uniform(0.30, 0.38); e = r.uniform(-0.06, 0.06); p.poly([(x, y0 + 0.42 + e, 15.004), (x + w, y0 + 0.42 + e, 15.004), (x + w, 1.55, 15.004), (x, 1.55, 15.004)], O + r.choice(("sleeper", "sleeper", "sleeper_b"))); x += 0.86
    with S.part(name + ", iron", line=0.85) as p:
        p.box(a, b, y0 + 0.02, y1, 14.70, 14.88, O + "iron", bottom=O + "iron_u", left=O + "iron_s", right=O + "iron_s", skip="t"); p.mark(rect(a, b, 14.725, 14.76), y0 + 0.02, O + "iron_p")
        for u, v, m in ((y0 + 0.02, y0 + 0.32, "iron"), (y1 - 0.32, y1, "iron_s")):
            p.box(a, b, u, v, 14.0, 14.16, O + m, bottom=O + "iron_u", left=O + "iron_s", right=O + "iron_s"); p.box(a, b, u + 0.10, v - 0.10, 14.16, 14.70, O + m, left=O + "iron_s", right=O + "iron_s", skip="tb")
        n = max(2, round((b - a) / 1.15))
        for i in range(n + 1):                                              # upright ribs, cross beams
            x = min(b - 0.05, max(a + 0.05, a + (b - a) * i / n)); p.box(x - 0.05, x + 0.05, y0 + 0.03, y0 + 0.12, 14.16, 14.70, O + "iron", right=O + "iron_s", left=O + "iron_s", skip="tbk")
            if i % 2 == 0:
                p.box(x - 0.12, x + 0.12, 0.02, y1 - 0.3, 14.12, 14.44, O + "iron_u", bottom=O + "iron_b", skip="fkt")   # from y 0 on: what lies nearer is drawn after the floor
        p.mark(rect(a, b, 14.105, 14.145), y0 + 0.02, O + "iron_p")
        for _ in range(round((b - a) / 1.7)):
            x = a + (b - a) * (r.randrange(n) + 0.5) / n + r.uniform(-0.15, 0.15); rust_spot(p, r, x, r.uniform(14.3, 14.6), r.uniform(0.2, 0.44), r.uniform(0.12, 0.26), y0 + 0.115, "iron_r", 1)
        runs(p, r, a, b, 14.70, y0 + 0.115, O + "iron_d", round((b - a) * 1.6), 0.45, 0.08)
        for y in (0.46, 1.34):
            p.box(a, b, y, y + 0.09, 15.0, 15.12, O + "rail_s", top=O + "rail")
        for _ in range(round((b - a) / 3)):                                 # grass has come up between them
            x = r.uniform(a + 0.4, b - 0.4); moss(p, r, x - 0.25, x + 0.25, 15.0, r.choice((0.42, 1.3)), 2, r.uniform(0.2, 0.34))


def torn(p, x, d, y0, y1):
    """Where it broke off. d: to which side it hangs out."""
    f = lambda a, y, z: (x + d * a, y, z); to = (d, 0, 0.2)
    p.extrude([(x - d * 0.02, 14.92), (x + d * 0.26, 14.82), (x + d * 0.16, 14.62), (x + d * 0.42, 14.44), (x + d * 0.20, 14.2), (x + d * 0.30, 14.06), (x - d * 0.02, 14.0)], "xz", y0 + 0.12, y0 + 0.32, O + "iron_s"); p.extrude([(x - d * 0.02, 14.9), (x + d * 0.5, 14.78), (x + d * 0.34, 14.6), (x + d * 0.62, 14.36), (x + d * 0.18, 14.12), (x - d * 0.02, 14.0)], "xz", y1 - 0.8, y1 - 0.5, O + "iron_u", front=O + "iron_b")
    for y, a, z in ((y0 + 0.5, 0.72, 14.36), (y0 + 0.9, 0.5, 14.62), (y1 - 1.1, 0.86, 14.5)):
        p.tube([f(-0.05, y, 14.8), f(a * 0.55, y, 14.78), f(a, y, z)], 0.032, O + "iron_r2", 6)


def island():
    """The piece of track that the gable still holds up. On it, on warm glass, sits an old tomcat before an old projector: that is the tiger."""
    r = random.Random(3); a0, a1 = 21.0, 27.0
    girder("island of track", r, a0, a1, -1.5, 2.6)
    with S.part("island of track, ends", cast=0, line=0.85) as p:
        torn(p, a1, 1, -1.5, 2.6); torn(p, a0, -1, -1.5, 2.6)
        for y in (-0.5, 1.3):                                               # the brace that carries it
            p.extrude([(26.0, 10.5), (26.0, 11.1), (22.3, 14.0), (21.4, 14.0)], "xz", y, y + 0.3, O + ("leg" if y < 0 else "leg_b"), side=O + "leg_s", back=False)
        p.mark([(26.0, 10.93), (26.0, 11.0), (22.16, 14.0), (22.03, 14.0)], -0.5, O + "leg_p"); p.box(25.86, 26.02, -0.66, 1.74, 10.3, 11.4, O + "leg_s", front=O + "leg"); p.bolts([(25.94, 10.42), (25.94, 11.28)], -0.66, 0.03)
    with S.part("buffer stop", floor=1, line=0.9) as p:
        for i in range(5):
            z, d = 15 + 0.4 * i, 0.03 * (i % 2); p.box(21 + d, 22 - d, -0.95 + d, 1.2, z + 0.012, z + 0.4, O + ("beam" if i % 2 == 0 else "beam_b"), left=O + "beam_s", right=O + "beam_s", top=O + ("bed" if i == 4 else "beam_s"), skip="b")
            for u, v, w in ((21.1, 0.14, 0.4), (21.42, 0.25, 0.46)):
                p.mark(rect(u, u + w, z + v, z + v + 0.018), -0.95 + d, O + "beam_d")
        p.box(20.97, 22.03, -0.98, 1.22, 16.90, 17.0, O + "beam_b", top=O + "bed", front=O + "deck_lip"); p.box(21.44, 21.56, 0.95, 1.07, 17, 17.6, O + "drain")
        for x in (21.08, 21.84):
            p.box(x, x + 0.08, -1.0, -0.93, 15.0, 16.9, O + "drain")
    with S.part("buffer stop, red disc", when=1, cast=0, line=0.85) as p:
        c = (21.5, 16.05); p.extrude(circle(*c, 0.46, 26), "xz", -1.07, -1.02, O + "disc"); p.mark(circle(*c, 0.39, 26), -1.07, O + "disc_red"); p.mark(rect(21.24, 21.76, 15.97, 16.13), -1.078, O + "disc_p")
    with S.part("red cloth over the street", when=2, cast=0, line=0.85) as p:
        k = 0.92; p.box(21.44, 21.56, 0.97, 1.07, 17, 18.5 + k, O + "drain"); p.box(19.55, 21.62, 0.98, 1.04, 18.36 + k, 18.44 + k, O + "drain")       # k: so high that the buffer stop before it hides nothing of the arrow
        p.extrude([(u, z + k) for u, z in ((21.42, 18.36), (19.62, 18.36), (19.56, 16.42), (20.0, 16.66), (20.5, 16.4), (21.0, 16.66), (21.42, 16.46))], "xz", 1.0, 1.02, O + "cloth_red")
        for u, w in ((19.86, 0.07), (20.9, 0.09), (21.2, 0.05)):
            p.mark([(u, 18.34 + k), (u + w, 18.34 + k), (u + w * 0.7, 16.66 + k), (u + w * 0.2, 16.66 + k)], 1.0, O + "cloth_red_d")
        sheet_figure(p, "bowl", 20.52, 17.36 + k, 0.99, 0.78, dict(deep=O + "disc_p", mid=O + "disc_p", light=O + "disc_p", line=O + "disc_p")); p.mark(bent_arrow([(20.52, 17.24 + k), (20.52, 16.72 + k)], 0.13, 2.6, 1.8), 0.99, O + "disc_p")
    # ---------------------------------------------------------- the plate of warm glass, the tomcat, the machine
    with S.part("warm plate", sun=0, cast=0, line=0.85) as p:
        a, b, c, d = 22.95, 25.55, 1.5, 2.7; p.box(a, b, c, d, 15, 15.54, O + "machine_d", right=O + "machine_d"); p.box(a - 0.04, b + 0.04, c - 0.04, d + 0.04, 15.54, 15.62, O + "glass_g", top=O + "glass_t")
        for i in range(4):
            u = a + 0.12 + 0.62 * i; p.mark(rect(u, u + 0.5, 15.1, 15.44), c, O + "machine_e"); [p.wire([(u + 0.06, c - 0.01, z), (u + 0.44, c - 0.01, z)], 0.4) for z in (15.2, 15.28, 15.36)]
        p.poly([(24.2 + 0.98 * math.cos(math.tau * i / 22), 2.0 + 0.3 * math.sin(math.tau * i / 22), 15.625) for i in range(22)], O + "glass_s")
    S.figure("cat, dark round him", "cat_rim", 24.2, 1.88, 15.618, 0.80, dict(line=O + "fur_ink")); S.figure("cat", "tiger", 24.2, 1.85, 15.62, 0.80, dict(deep=O + "fur_deep", mid=O + "fur_mid", light=O + "fur_light", line=O + "fur_line"))
    with S.part("projector", sun=0, cast=0, line=0.85) as p:
        p.box(26.02, 26.78, 1.6, 2.4, 15, 15.72, O + "machine_d"); p.box(25.95, 26.85, 1.55, 2.45, 15.0, 15.1, O + "machine_e"); p.box(25.84, 27.0, 1.5, 2.5, 15.72, 16.72, O + "machine", top=O + "machine_l", left=O + "machine_e"); p.box(25.8, 27.04, 1.46, 2.54, 16.66, 16.76, O + "machine_l")
        p.mark(rect(26.4, 26.9, 15.9, 16.5), 1.5, O + "machine_e"); [p.mark(rect(26.45, 26.85, z, z + 0.055), 1.494, O + "tube") for z in (15.97, 16.09, 16.21, 16.33)]; p.mark(circle(26.1, 16.28, 0.11, 14), 1.5, O + "machine_e"); p.mark(circle(26.1, 16.28, 0.06, 12), 1.494, O + "glass_g"); p.mark(rect(25.95, 26.28, 15.86, 15.94), 1.5, O + "red_p")
        p.extrude([(25.84, 16.44), (25.40, 16.56), (25.40, 15.98), (25.84, 16.12)], "xz", 1.72, 2.2, O + "machine_e"); p.extrude([(25.44, 16.60), (25.34, 16.62), (25.34, 15.92), (25.44, 15.94)], "xz", 1.66, 2.26, O + "machine_l")
        p.box(25.30, 25.34, 1.74, 2.18, 16.02, 16.52, O + "glass_hot")
        for x, z, k in ((25.98, 17.34, 0.52), (26.98, 17.20, 0.44)):        # the two reels: that is what one knows it by
            holes = [circle(x + k * 0.52 * math.cos(math.tau * j / 5 + 0.3), z + k * 0.52 * math.sin(math.tau * j / 5 + 0.3), k * 0.20, 9) for j in range(5)]
            p.extrude([circle(x, z, k, 24)] + holes, "xz", 1.84, 1.88, O + "machine_l", back=False); p.extrude(circle(x, z, k * 0.86, 20), "xz", 1.90, 2.0, O + "film", back=False); p.mark(circle(x, z, k * 0.15, 12), 1.84, O + "machine_e"); p.box(x - 0.05, x + 0.05, 1.9, 2.1, 16.7, z, O + "machine_e", skip="kt")
        p.tube([(25.60, 1.88, 17.0), (25.74, 1.88, 16.76)], 0.02, O + "machine_e", 5)
        for y, z, a in ((1.62, 15.9, 0.24), (1.9, 16.2, 0.34), (2.2, 15.98, 0.2)):                                  # its back is broken open
            p.tube([(27.0, y, z), (27.0 + a * 0.6, y, z + 0.05), (27.0 + a, y, z - 0.22)], 0.022, O + ("red_paint" if y < 1.8 else "machine_e"), 5)
        p.poly([(27.002, 1.6, 15.8), (27.002, 2.4, 15.86), (27.002, 2.3, 16.5), (27.002, 1.9, 16.38), (27.002, 1.56, 16.56)], O + "glass_hot")
        p.tube([(26.4, 1.55, 15.06), (25.9, 1.1, 15.04), (25.4, 1.42, 15.05), (25.0, 1.46, 15.1)], 0.03, O + "machine_e", 5)
    with S.part("projector, light", sun=0, cast=0, line=0) as p:
        glow(p, 24.25, 15.75, 2.75, 1.95, 1.15, O + "glow_green", 7); glow(p, 25.36, 16.27, 1.6, 0.55, 0.5, O + "glow_green", 5); glow(p, 27.05, 16.1, 1.45, 0.6, 0.6, O + "glow_green", 5)
        for i, (u, v) in enumerate(((0.0, 0.0), (0.16, 0.10), (0.30, 0.2))):
            p.poly([(25.34, 1.86 - 0.004 * i, 16.5 - v * 0.4), (22.7 + u, 1.86 - 0.004 * i, 17.35 - v), (22.7 + u, 1.86 - 0.004 * i, 15.66 + v * 0.2), (25.34, 1.86 - 0.004 * i, 16.04 + v * 0.4)], O + "beam_g")
    with S.part("light of the tiger, down through the hole", sun=0, cast=0, line=0) as p:
        for i, (a, b, c, d) in enumerate(((25.7, 27.1, 33.0, 29.9), (26.2, 27.1, 32.5, 30.6))):
            p.poly([(a, 1.62 - 0.01 * i, 14.0), (b, 1.62 - 0.01 * i, 14.9), (c, 1.62 - 0.01 * i, 9.0), (d, 1.62 - 0.01 * i, 9.9 if i else 10.0)][::-1], O + "beam_g")
        p.poly([(26.6, -1.0, 14.0), (27.1, -1.0, 14.4), (32.2, -1.0, 9.35), (30.6, -1.0, 9.95)][::-1], O + "beam_g")
    with S.part("light of the tiger on the roof", sun=0, cast=0, line=0, floor=1) as p:
        hot = lambda x: 10.0 if x <= 31 else 10 - (x - 31) / 2
        for k, (a, b) in enumerate(((1.0, 1.0), (0.62, 0.66))):
            L = [(30.9 + 1.7 * a * math.cos(math.tau * i / 26), 0.25 + 1.0 * b * math.sin(math.tau * i / 26)) for i in range(26)]
            for side in (0, 1):
                q = []
                for (x, y), (u, v) in zip(L, L[1:] + L[:1]):
                    i0, i1 = (x <= 31) != side, (u <= 31) != side
                    if i0:
                        q.append((x, y))
                    if i0 != i1:
                        t = (31 - x) / (u - x); q.append((31, y + (v - y) * t))
                put(p, [(x, y, hot(x) + 0.010 + 0.002 * k) for x, y in q], O + "pool_g", (0, 0, 1))
    with S.part("rug and bowl of the tomcat", sun=0, cast=0, line=0.8, floor=1) as p:
        p.poly([(22.32, 0.5, 15.13), (23.62, 0.56, 15.13), (23.74, 1.3, 15.13), (22.42, 1.24, 15.13)], O + "rug"); p.poly([(22.46, 0.62, 15.134), (23.5, 0.66, 15.134), (23.58, 1.18, 15.134), (22.54, 1.12, 15.134)], O + "rug_b"); p.extrude([(22.62, 15.14), (22.54, 15.30), (22.98, 15.30), (22.90, 15.14)], "xz", 0.72, 1.0, O + "disc", side=O + "disc")


def long_track():
    """The long piece: her last look at the tiger before the leap. On it a goods wagon that has rusted fast."""
    r = random.Random(59)
    girder("long track", r, 31.0, 59.0, -1.5, 1.6)
    with S.part("long track, ends and braces", cast=0, line=0.85) as p:
        torn(p, 31.0, -1, -1.5, 1.6)
        torn(p, 59.0, 1, -1.5, 1.6)
        for y in (0.46, 1.34):                                              # the rails bend down over the edge
            k = 0.55 * (y > 1); p.tube([(58.9, y + 0.045, 15.07), (59.6 + k, y + 0.045, 15.02), (60.25 + k, y + 0.045, 14.74), (60.78 + k, y + 0.045, 14.14), (61.06 + k, y + 0.045, 13.3), (61.12 + k, y + 0.045, 12.6 + k)], 0.075, O + "rail_e", 7, cap=O + "rail")
        for a, b in ((55.0, 53.2), (57.0, 58.6)):
            d = 1 if b > a else -1; p.extrude([(a, 11.7), (a, 12.25), (b - d * 0.45, 14.0), (b, 14.0)], "xz", -1.2, -0.95, O + "leg", side=O + "leg_s", back=False)
        for a, b in ((31.7, 30.9), (32.5, 33.6)):
            p.box(*sorted((a, b)), -1.1, 1.4, 13.75, 14.0, O + "pillar_b")
    with S.part("wagon", floor=1, line=0.85) as p:
        p.box(39, 47, -1.3, 1.4, 15.52, 15.84, O + "wagon", left=O + "wagon_s", right=O + "wagon_s", bottom=O + "iron_u"); x = 39.0
        while x < 46.99:
            b = min(47, x + 0.5); p.box(x, b, -1.36 + r.uniform(-0.03, 0.03), 1.42, 15.84, 16.0, O + r.choice(("wagon_t", "wagon_t", "wagon_u")), front=O + "deck_lip", skip="kb"); x = b
        for x in (39.05, 41.0, 45.0, 46.83):
            p.box(x, x + 0.12, -1.34, -1.28, 15.5, 15.86, O + "wagon_s", front=O + "wagon"); p.box(x, x + 0.12, 1.28, 1.42, 16.0, 17.1, O + "wagon_s")
        for x in (40.0, 41.5, 44.4, 45.9):
            p.extrude(circle(x, 15.42, 0.42, 22), "xz", -1.10, -0.96, O + "iron_s", front=O + "iron_u", back=False); p.extrude(circle(x, 15.42, 0.33, 20), "xz", -1.13, -1.10, O + "iron", back=False); p.extrude(circle(x, 15.42, 0.11, 12), "xz", -1.2, -1.13, O + "rail_s", back=False)
        for x in (40.75, 45.15):
            p.box(x - 1.15, x + 1.15, -1.18, -1.08, 15.38, 15.54, O + "wagon_s"); p.box(x - 0.24, x + 0.24, -1.2, -1.1, 15.2, 15.5, O + "wagon_s")
        p.box(38.6, 39.0, -0.5, -0.2, 15.55, 15.75, O + "iron_s"); p.box(47.0, 47.4, -0.5, -0.2, 15.55, 15.75, O + "iron_s")
        for u, w in ((39.5, 0.4), (43.6, 0.5), (45.6, 0.34), (46.5, 0.3)):
            rust_spot(p, r, u, 15.68, w, 0.16, -1.302, "wagon_r", 1)
    with S.part("load of the wagon", line=0.85) as p:
        p.box(42.15, 44.85, 0.45, 1.3, 16, 17.72, O + "crate", left=O + "crate_s", right=O + "crate_s", skip="b")
        for a in (42.15, 43.42, 44.69):
            p.box(a, a + 0.16, 0.40, 0.45, 16, 17.72, O + "crate_b", skip="k")
        for z in (16.0, 16.85, 17.5):
            p.box(42.31, 44.69, 0.415, 0.45, z, z + 0.16, O + "crate_b", skip="klr")
        for a, b, k in ((42.31, 43.42, 1), (43.58, 44.69, -1)):
            u, v = (a, b) if k > 0 else (b, a); p.extrude([(u, 16.16), (u + k * 0.16, 16.16), (v, 16.85), (v - k * 0.16, 16.85)], "xz", 0.42, 0.45, O + "crate_b", back=False)
        specks(p, r, 42.4, 44.6, 16.2, 17.4, 0.446, O + "crate_d", 8, 0.05)
        for x in (42.3, 44.55):                                             # props that hold the boards up in front
            p.extrude([(0.42, 16.95), (0.42, 17.12), (-0.62, 17.74), (-0.88, 17.74)], "yz", x, x + 0.14, O + "crate_s")
    with S.part("boards on the load", floor=2, line=0.85) as p:
        p.box(42, 45, -1.0, -0.86, 17.72, 17.84, O + "crate_s"); x = 42.0
        for i in range(8):
            b = x + 0.375; y0 = -1.12 + r.uniform(-0.05, 0.05); p.box(x, b, y0, 1.5, 17.84, 18.0, O + r.choice(("board", "board_b", "board")), front=O + "deck_lip", bottom=O + "board_u", skip="k"); x = b
    for when, way in ((1, 1), (2, -1)):
        with S.part(f"plate on the wagon {when}", cast=0, when=when, line=0.8) as p:
            q = -1.36; p.box(42.0, 44.4, q - 0.03, q + 0.03, 15.40, 15.92, O + "sign", skip="k"); a, b = (42.35, 44.05) if way > 0 else (44.05, 42.35); p.mark(bent_arrow([(a, 15.66), (b, 15.66)], 0.13, 2.7, 1.8), q - 0.03, O + "red_p"); specks(p, r, 42.1, 44.3, 15.46, 15.86, q - 0.032, O + "sign_drip", 6, 0.03); p.bolts([(42.1, 15.83), (44.3, 15.83)], q - 0.03, 0.025)
    with S.part("barrier at the broken end", when=2, line=0.85) as p:
        y = 1.42
        for x in (57.5, 58.62):
            p.box(x, x + 0.1, y, y + 0.1, 15, 16.34, O + "drain"); p.box(x - 0.06, x + 0.16, y - 0.35, y + 0.4, 15, 15.07, O + "drain")
        z0, z1, a, b = 15.92, 16.24, 57.3, 58.95; p.box(a, b, y - 0.05, y, z0, z1, O + "disc")
        for i in range(5):
            u = a + 0.02 + 0.34 * i; p.mark([(max(a, u - 0.12), z0), (min(b, u + 0.06), z0), (min(b, u + 0.24), z1), (min(b, u + 0.06), z1)], y - 0.05, O + "disc_red")
        p.box(58.58, 58.76, y - 0.02, y + 0.14, 16.34, 16.42, O + "drain")
    with S.part("barrier, lamp", sun=0, cast=0, when=2, line=0.85) as p:
        p.extrude(rounded(58.55, 58.79, 16.42, 16.74, 0.10), "xz", 1.40, 1.56, O + "tube"); p.box(58.52, 58.82, 1.39, 1.57, 16.70, 16.78, O + "drain")
    with S.part("barrier, knocked over", when=1, line=0.85) as p:           # who comes to leap finds it half over the edge: nobody goes on along the track here
        y, c, q = 0.72, math.cos(-0.47), math.sin(-0.47); f = lambda u, v: (59.12 + u * c - v * q, 15.17 + u * q + v * c); quad = lambda a, b, d, e: [f(a, d), f(b, d), f(b, e), f(a, e)]
        p.extrude(quad(-1.12, 1.30, 0, 0.36), "xz", y, y + 0.06, O + "disc", side=O + "disc")
        for i in range(6):
            u = -1.06 + 0.42 * i; p.mark([f(max(-1.12, u - 0.14), 0), f(u + 0.09, 0), f(min(1.30, u + 0.30), 0.36), f(u + 0.07, 0.36)], y, O + "disc_red")
        p.extrude(quad(0.86, 0.97, 0.36, 0.7), "xz", y + 0.06, y + 0.15, O + "drain", back=False)                       # what is left of one leg
        p.box(57.5, 57.6, 1.42, 1.52, 15, 15.42, O + "drain"); p.box(57.44, 57.66, 1.07, 1.82, 15, 15.07, O + "drain")
        a = f(1.22, 0.05); p.tube([(a[0], y - 0.02, a[1]), (a[0] + 0.05, y - 0.02, a[1] - 0.5)], 0.02, O + "drain", 5); p.extrude([(a[0] + u, a[1] + v) for u, v in ((-0.06, -0.5), (-0.10, -0.86), (0.0, -0.94), (0.16, -0.92), (0.2, -0.58), (0.14, -0.48))], "xz", y - 0.08, y + 0.08, O + "lamp_dead")
    with S.part("barrier, light", sun=0, cast=0, line=0, when=2) as p:
        glow(p, 58.67, 16.58, 1.36, 1.3, 1.2, O + "glow_soft", 16)


# ================================================================== the canal, the loading arm, the quay
def canal():
    """What the train has left in the water, the slip for boats, the quay."""
    r = random.Random(71); at = lambda u, v: (58.72 + u - v * 0.02, -2.28 + u * 0.02 + v)     # along its roof edge, and up from there
    with S.part("wagon in the canal", line=0.85) as p:                      # it lies on the bottom, and only a hand's breadth of it in the water
        y0, y1 = 6.0, 8.5; q = [at(0, 0), at(8.0, 0), at(8.0, -2.86), at(0, -2.74)]
        p.extrude(q[::-1], "xz", y0, y1, O + "wagon", side=O + "wagon_s", back=False); L = [at(-0.12, 0), at(8.12, 0), at(8.12, 0.16), at(-0.12, 0.16)]; p.extrude(L, "xz", y0 - 0.12, y1 + 0.1, O + "wagon_u", side=O + "wagon_t")
        for i in range(9):
            u = 0.05 + 0.96 * i; p.extrude([at(u, 0), at(u + 0.13, 0), at(u + 0.13, -2.7), at(u, -2.7)], "xz", y0 - 0.07, y0, O + "wagon_s", back=False, side=O + "wagon_s") if i not in (4,) else None
        p.mark([at(3.08, -0.25), at(4.86, -0.25), at(4.86, -2.36), at(3.08, -2.36)], y0 - 0.012, O + "hole"); p.extrude([at(4.6, -0.2), at(6.1, -0.2), at(6.1, -2.42), at(4.6, -2.42)], "xz", y0 - 0.12, y0 - 0.04, O + "wagon", back=False); p.extrude([at(4.68, -0.4), at(4.86, -0.4), at(6.02, -2.3), at(5.84, -2.3)], "xz", y0 - 0.16, y0 - 0.12, O + "wagon_s", back=False)
        for u, v, w, h in ((1.4, -0.6, 0.7, 0.4), (6.9, -1.1, 0.8, 0.6), (5.4, -1.6, 0.5, 0.3), (2.5, -0.9, 0.3, 0.4)):
            a = at(u, v); rust_spot(p, r, a[0], a[1], w, h, y0 - 0.002 if u < 4.5 or u > 6.2 else y0 - 0.122, "wagon_r", 2)
        L = [at(-0.02, -2.42), at(8.02, -2.42), at(8.02, -2.28), at(-0.02, -2.28)]; p.extrude(L, "xz", y0 - 0.14, y0, O + "wagon_s", side=O + "wagon_s", back=False)           # the beam it stood on
        for u, n in ((0.8, 4), (3.2, 5), (6.0, 4), (7.6, 2)):               # grass on its roof
            a = at(u, 0.16); moss(p, r, a[0] - 0.4, a[0] + 0.4, a[1] - 0.05, y0 + 0.3, n, 0.6)
        a = at(0.9, 0); [p.mark([(a[0] + d, a[1] - 0.02), (a[0] + d + 0.12, a[1]), (a[0] + d + 0.08, a[1] - h)], y0 - 0.075, O + "moss") for d, h in ((0.0, 0.5), (0.2, 0.8), (0.42, 0.4), (5.6, 0.2))]
    with S.part("birds on the sunken wagon", sun=0, cast=0, line=0.7) as p:
        for u, way, m in ((2.2, 1, "bird_a"), (4.6, -1, "bird_b"), (5.15, 1, "bird_a"), (7.3, -1, "bird_b")):
            x, z = at(u, 0.17); L = [(-0.30, 0.10), (-0.10, 0.09), (0.06, 0.07), (0.16, 0.14), (0.20, 0.26), (0.28, 0.28), (0.20, 0.33), (0.13, 0.36), (0.06, 0.31), (0.02, 0.23), (-0.12, 0.19)]; p.extrude([(x + way * a, z + b) for a, b in L], "xz", y0 + 0.5, y0 + 0.52, O + m, back=False); p.wire([(x, y0 + 0.5, z), (x, y0 + 0.5, z + 0.08)], 0.7)
    line, y1 = [(76, -5), (80, -3), (97, -3)], 4.5
    with S.part("slip and quay", floor=1) as p:
        p.ground(line, -1.5, y1, deep=0.52, top="floor", side=O + "kerb", lip=O + "lip"); fall = lambda x: -3 if x >= 80 else -5 + (x - 76) / 2
        for x in (80.0, 82.4, 84.8, 87.2, 89.6):
            p.wire([(x, -1.42, fall(x) + 0.006), (x, y1, fall(x) + 0.006)], 0.34)
        p.wire([(80, 1.7, -2.994), (97, 1.7, -2.994)], 0.3)
    with S.part("wall of the quay") as p:
        p.below(line, NEAR + 0.10, 6, -14, O + "dam", 0.50); y = NEAR + 0.10
        for z in (-3.62, -4.7):
            p.wire([(80, y - 0.004, z), (97, y - 0.004, z)], 0.5) if z > -4.6 else None
        runs(p, r, 80, 96, -3.55, y - 0.002, O + "dam_drip", 18, 1.2, 0.2); moss(p, r, 78, 96, -3.56, y - 0.012, 12, 0.18, down=True); x = 80.6
        while x < 95:
            w = r.uniform(1.8, 3.2); p.wire([(x, y - 0.004, -3.6), (x, y - 0.004, -5.2)], 0.5); r.random() < 0.6 and p.mark(rect(x + 0.05, x + w - 0.05, -5.1, -3.68), y, O + "dam_panel", 0.001); x += w
        p.box(76.2, 76.44, y1 - 0.4, y1 - 0.16, -6, -2.5, O + "lpost"); p.tube([(76.32, y1 - 0.44, -2.9), (76.12, y1 - 0.44, -3.1), (76.3, y1 - 0.46, -3.25), (76.52, y1 - 0.44, -3.1), (76.32, y1 - 0.44, -2.9)], 0.05, O + "rope", 5)
    with S.part("bollards", line=0.85) as p:
        for x in (79.75, 85.3):
            p.cyl((x, 3.9, -3.1), (x, 3.9, -2.45), 0.17, O + "drain", 12); p.cyl((x, 3.9, -2.45), (x, 3.9, -2.3), 0.24, O + "drain", 12)
        p.tube([(79.75, 3.7, -2.62), (81.5, 3.7, -2.92), (83.6, 3.7, -2.92), (85.3, 3.7, -2.62)], 0.04, O + "rope", 5)


def water_before_the_walls():
    """The canal runs on before the wall of the street: a few strokes of the evening and of the lamps on it."""
    r = random.Random(8)
    with S.part("light on the water before the walls", sun=0, cast=0, line=0) as p:
        for x0, x1, n, m in ((44, 56.8, 13, ("wet_violet", "wet_pale", "wet_violet")), (80.5, 90, 8, ("wet_violet", "wet_brown", "wet_orange")), (4.8, 7.2, 6, ("wet_brown", "wet_orange")), (11, 13.4, 6, ("wet_green_b", "wet_green")), (16, 42, 14, ("wet_violet",))):
            for _ in range(n):
                y, w = r.uniform(-7.5, -2.0), r.uniform(0.7, 2.6); a = r.uniform(x0, max(x0 + 0.1, x1 - w)); b, h = min(x1, a + w), r.uniform(0.10, 0.26); p.poly([(a, y, -4.785), (b - 0.2, y - 0.02, -4.785), (b, y + h, -4.785), (a + 0.15, y + h * 0.9, -4.785)], O + r.choice(m))


def boat():
    """A small flat boat, moored where the slip begins: that is what the red sign is about. She passes well before it."""
    r = random.Random(12); y0, y1 = 3.1, 4.35; up = [(71.35, -3.92), (71.9, -4.16), (72.8, -4.30), (73.8, -4.33), (74.7, -4.27), (75.35, -4.12)]; down = [(75.15, -5.0), (72.0, -5.0)]
    with S.part("boat", line=0.85) as p:
        p.extrude([(x, z + 0.03) for x, z in up] + down, "xz", y1 - 0.07, y1, O + "boat_s", back=False)                 # its far side, seen from within
        p.poly([(72.0, y0, -4.72), (75.2, y0, -4.72), (75.2, y1, -4.72), (72.0, y1, -4.72)], O + "boat_i")
        for a, b in ((72.45, 72.75), (73.75, 74.05)):
            p.box(a, b, y0 + 0.05, y1 - 0.05, -4.44, -4.37, O + "board_d", front=O + "board_s")
        p.extrude(up + down, "xz", y0, y0 + 0.07, O + "boat", back=False); put(p, [(71.35, y0, -3.92), (71.35, y1, -3.92), (72.0, y1, -5.0), (72.0, y0, -5.0)], O + "boat_s", (-1, 0, 0)); put(p, [(75.35, y0, -4.12), (75.35, y1, -4.12), (75.15, y1, -5.0), (75.15, y0, -5.0)], O + "boat_s", (1, 0, 0))
        p.extrude([(x, z - 0.02) for x, z in up] + [(x, z + 0.07) for x, z in up[::-1]], "xz", y0 - 0.06, y0 + 0.10, O + "boat_w", back=False); p.mark([(x, z - 0.17) for x, z in up] + [(x, z - 0.12) for x, z in up[::-1]], y0, O + "disc_p"); runs(p, r, 72.2, 75.0, -4.52, y0 - 0.002, O + "boat_d", 6, 0.3, 0.07)
        p.box(74.68, 74.76, 3.68, 3.76, -4.72, -1.6, O + "drain"); p.tube([(72.0, 3.5, -4.0), (74.55, 3.9, -4.2)], 0.035, O + "board_d", 6); p.extrude([(71.5, -4.02), (71.52, -3.88), (72.0, -3.94), (72.0, -4.06)], "xz", 3.42, 3.46, O + "board_d", back=False)   # a pole for the light, an oar
        p.tube([(75.2, 3.9, -4.1), (75.6, 4.0, -4.32), (76.05, 4.05, -3.9), (76.3, 4.06, -3.2)], 0.035, O + "rope", 5); p.extrude(circle(71.62, -4.35, 0.17, 14), "xz", y0 - 0.12, y0 - 0.02, O + "tyre")


def shallows():
    """What sticks out of the canal and tells how little water there is: stones, two old tyres."""
    r = random.Random(33)
    with S.part("stones in the canal", line=0.8) as p:
        for x, y, w, d, z in ((67.9, 2.1, 0.62, 0.36, 0.13), (68.75, 2.65, 0.34, 0.24, 0.07), (64.1, 3.2, 0.75, 0.42, 0.17), (61.9, 3.9, 0.42, 0.3, 0.12), (70.35, 4.9, 0.7, 0.4, 0.2), (72.9, 1.9, 0.45, 0.28, 0.08), (66.1, 4.4, 0.4, 0.26, 0.10)):
            L = [(x + w * k * math.cos(q), y + d * k * math.sin(q)) for k, q in ((r.uniform(0.62, 1.15), math.tau * (i + r.uniform(-0.28, 0.28)) / 7 + 0.3) for i in range(7))]; p.extrude(L, "xy", -5.0, -4.8 + z, O + "stone_w", front=O + "stone_t")
    with S.part("tyres in the canal", line=0.8) as p:
        x, z, a = 67.55, -4.42, 0.60; p.extrude([circle(x, z, a, 18), circle(x, z, a * 0.56, 13)], "xz", 5.35, 5.72, O + "tyre", side=O + "tyre_s"); p.mark([(x + a * 0.80 * math.cos(q), z + a * 0.80 * math.sin(q)) for q in (math.pi * (0.25 + 0.5 * i / 8) for i in range(9))] + [(x + a * 0.72 * math.cos(q), z + a * 0.72 * math.sin(q)) for q in (math.pi * (0.75 - 0.5 * i / 8) for i in range(9))], 5.35, O + "tyre_p")
        x, y = 63.0, 1.95; p.extrude([[(x + 0.62 * math.cos(math.tau * i / 20), y + 0.62 * math.sin(math.tau * i / 20)) for i in range(20)], [(x + 0.34 * math.cos(math.tau * i / 11), y + 0.34 * math.sin(math.tau * i / 11)) for i in range(11)]], "xy", -5.0, -4.58, O + "tyre_s", front=O + "tyre")


def arm():
    """The loading arm she jumps to, its red sign, its chain, the tower of the goods lift."""
    r = random.Random(81); w0, w1 = -1.4, 2.0
    with S.part("loading arm", floor=1, line=0.85) as p:
        p.box(71, 81.0, w0 - 0.05, w1, 17.86, 18.0, O + "bed", front=O + "deck_lip", left=O + "iron_s", right=O + "iron_s", bottom=O + "iron_u")
        for x in (73, 75, 77, 79):
            p.wire([(x, w0, 18.004), (x, w1, 18.004)], 0.4)
    with S.part("loading arm, iron", line=0.85) as p:
        for y, m, s_ in ((w0, "leg", "leg_s"), (w1 - 0.24, "leg_b", "leg_b")):
            for z0, z1 in ((17.72, 17.86), (17.0, 17.16)):
                p.box(71, 81.0, y, y + 0.24, z0, z1, O + m, bottom=O + "iron_u", left=O + s_, right=O + s_)
            for i in range(11):
                x = min(80.88, 71 + i); p.box(x, x + 0.12, y + 0.04, y + 0.18, 17.16, 17.72, O + m, right=O + s_, left=O + s_, skip="tbk")
                if i < 10:
                    a, b = (x + 0.12, x + 1.0) if i % 2 == 0 else (x + 1.0, x + 0.12); p.extrude([(a - 0.05, 17.16), (a + 0.05, 17.16), (b + 0.05, 17.72), (b - 0.05, 17.72)], "xz", y + 0.08, y + 0.14, O + m, side=O + s_, back=False)
        p.mark(rect(71, 81, 17.80, 17.83), w0, O + "leg_p"); p.mark(rect(71, 81, 17.10, 17.13), w0, O + "leg_p")
        for u in (72.3, 75.6, 78.4):
            rust_spot(p, r, u, 17.79, 0.4, 0.1, w0, "iron_r", 2)
        for i in range(6):
            x = 71.05 + 1.95 * i; p.box(x, x + 0.18, 0.02, w1 - 0.24, 17.02, 17.18, O + "leg_b", bottom=O + "leg_b", skip="fkt")
        for y in (w0 + 0.12, 1.2):                                          # struts under the wooden end
            p.extrude([(71.0, 17.02), (71.0, 17.2), (68.9, 17.74), (68.3, 17.74)], "xz", y, y + 0.14, O + "leg", side=O + "leg_s", back=False)
    with S.part("loading arm, wooden end", floor=2, line=0.85) as p:
        for i in range(8):
            a = 68 + 0.375 * i; p.box(a, a + 0.375, w0 - 0.02, 1.6 + r.uniform(-0.1, 0.1), 17.84, 18.0, O + r.choice(("board", "board_b", "board")), front=O + "deck_lip", bottom=O + "board_u", left=O + "board_s", right=O + "board_s", skip="kr" if i == 0 else "klr")
        for y in (w0 + 0.12, 1.2):
            p.box(68.05, 71, y, y + 0.16, 17.72, 17.84, O + "board_s")
    for when in (1, 2):
        with S.part(f"red sign over the water {when}", when=when, cast=0, line=0.85, reads=1) as p:
            x0, x1, z0, z1, y = 70.45, 71.95, 11.3, 16.9, 1.0; p.box(x0, x1, y, y + 0.25, z0, z1, O + "cloth_red", left=O + "sign_red_s", right=O + "sign_red_s"); m = 0.10
            for a, b, c, d in ((x0 + m, x1 - m, z0 + m, z0 + m + 0.05), (x0 + m, x1 - m, z1 - m - 0.05, z1 - m), (x0 + m, x0 + m + 0.05, z0 + m, z1 - m), (x1 - m - 0.05, x1 - m, z0 + m, z1 - m)):
                p.mark(rect(a, b, c, d), y, O + "disc_p")
            word(p, "ボート", 71.2, 16.52, 1.08, y - 0.002, O + "disc_p", 0.15, 0.16)
            if when == 1:
                p.mark(bent_arrow([(71.2, 12.66), (71.2, 11.62)], 0.24, 2.6, 1.7), y - 0.002, O + "disc_p")
            for a, b, w, h in ((70.8, 11.9, 0.3, 0.2), (71.7, 14.9, 0.2, 0.3), (70.66, 16.3, 0.16, 0.2)):
                p.mark(broken(random.Random(int(b * 9)), a, b, w, h, 0, 0.05), y - 0.006, O + "cloth_red_d")
            for x in (70.75, 71.6):
                p.box(x, x + 0.06, y + 0.08, y + 0.14, z1, 17.05, O + "drain")
    with S.part("red chain", sun=0, cast=0, line=0.7) as p:                 # all the way down to the water: here one falls well
        x, y = 69.45, 0.95; z = 17.72
        while z > -2.3:                                                     # broad links and narrow ones by turns
            for w in (-1, 1):
                p.mark([(x + w * 0.17 * math.sin(math.pi * j / 6), z - 0.33 + 0.36 * math.cos(math.pi * j / 6)) for j in range(7)] + [(x + w * 0.075 * math.sin(math.pi * j / 4), z - 0.33 + 0.23 * math.cos(math.pi * j / 4)) for j in range(4, -1, -1)], y, O + "chain_red"); p.mark([(x + w * 0.17 * math.sin(math.pi * j / 6), z - 0.33 + 0.36 * math.cos(math.pi * j / 6)) for j in range(3, 7)] + [(x + w * 0.12 * math.sin(math.pi * j / 6), z - 0.33 + 0.30 * math.cos(math.pi * j / 6)) for j in range(6, 2, -1)], y - 0.002, O + "sign_red_p")
            p.box(x - 0.05, x + 0.05, y - 0.02, y + 0.07, z - 1.06, z - 0.52, O + "chain_red", skip="ktb"); z -= 0.94
        z = -2.4; p.box(69.12, 69.78, y - 0.12, y + 0.2, z - 0.7, z, O + "chain_red", left=O + "sign_red_s", right=O + "sign_red_s"); p.mark(rect(69.2, 69.7, z - 0.42, z - 0.30), y - 0.12, O + "disc_p"); p.tube([(69.45, y, z - 0.7), (69.45, y, z - 1.0), (69.6, y, z - 1.2), (69.82, y, z - 1.12), (69.86, y, z - 0.92)], 0.06, O + "drain", 7)
    with S.part("goods tower", line=0.85) as p:
        for x in (80.6, 84.1):
            p.box(x, x + 0.3, 4.0, 4.4, -3, 23, O + "leg_b", skip="kbt"); p.box(x, x + 0.3, 1.6, 2.1, -3, 23, O + "leg", left=O + "leg_s", right=O + "leg_s", skip="kbt"); p.mark(rect(x + 0.04, x + 0.07, -2.9, 22.9), 1.6, O + "leg_p"); p.box(x - 0.1, x + 0.4, 1.5, 2.2, -3, -2.7, O + "dam_stone")
            for z in (0.5, 5.2, 9.0, 14.4, 19.0):
                rust_spot(p, r, x + 0.15, z + r.uniform(-1, 1), 0.2, 0.34, 1.6, "iron_r", 1)
        for i in range(5):
            z = -2.6 + 4.6 * i; p.extrude([(80.9, z), (81.1, z), (84.1, z + 4.4), (83.9, z + 4.4)], "xz", 4.1, 4.2, O + "leg_b", back=False); p.box(80.9, 84.1, 4.05, 4.25, z + 4.4, z + 4.6, O + "leg_b", skip="k")
        for z in (1.0, 5.4, 9.8, 14.2, 18.9, 22.6):
            p.box(80.9, 84.1, 2.02, 2.14, z, z + 0.18, O + "leg_s", skip="klr") if z < 18 or z > 20 else None
        p.box(80.4, 84.6, 1.5, 4.5, 22.9, 23.3, O + "leg_s", front=O + "leg"); p.extrude([circle(82.5, 22.2, 0.6, 22)] + [[(82.5 + q * math.cos(math.tau * (k + v) / 5), 22.2 + q * math.sin(math.tau * (k + v) / 5)) for q, v in ((0.20, 0.22), (0.47, 0.10), (0.49, 0.5), (0.47, 0.90), (0.20, 0.78))] for k in range(5)], "xz", 2.7, 2.9, O + "leg_b", back=False); p.box(82.44, 82.56, 2.72, 2.84, 22.2, 22.9, O + "leg_b")
        for x in (81.9, 83.1):
            p.box(x - 0.02, x + 0.02, 2.78, 2.82, -3, 22.2, O + "drain", skip="kbt")
    for when, m, e in ((1, "leg", "iron_s"), (2, "lift_y", "deck_lip")):   # in the usual room it is rusty and dull, the other way round yellow
        with S.part(f"lift {when}", lift=0, when=when, line=0.85) as p:
            x0, x1 = 81.08, 83.92; p.box(x0, x1, -1.4, 1.5, -3.26, -3.0, O + m, top=O + "wagon_t", bottom=O + "iron_u", left=O + "leg_s", right=O + "leg_s"); p.box(x0, x1, -1.44, -1.40, -3.07, -3.0, O + "deck_lip")
            for i in range(9 if when == 2 else 0):
                a = x0 + 0.06 + 0.32 * i; p.mark([(a, -3.24), (a + 0.14, -3.24), (min(x1, a + 0.28), -3.09), (a + 0.14, -3.09)], -1.4, O + "lift_k")
            for z in (-2.45, -1.95) if when == 2 else ():
                p.box(x0, x1, 1.36, 1.44, z, z + 0.08, O + m)
            for x in (x0, (x0 + x1) / 2 - 0.05, x1 - 0.1) if when == 2 else ():
                p.box(x, x + 0.1, 1.36, 1.46, -3.0, -1.87, O + m)
            for i in range(1, 6):
                p.wire([(x0 + 2.84 * i / 6, -1.38, -2.996), (x0 + 2.84 * i / 6, 1.4, -2.996)], 0.4)
    with S.part("lift, gate shut", when=1, cast=0, line=0.8) as p:          # a folding gate between the posts, and the plain red disc on it
        x0, x1, z0, z1, y, n = 80.92, 84.08, -2.9, -0.62, 1.60, 7; w = (x1 - x0) / n
        for z in (z0 - 0.06, z1):
            p.box(x0, x1, y - 0.05, y + 0.08, z, z + 0.12, O + "gate")
        for i in range(-1, n):
            for k, (a, b) in enumerate(((x0 + w * i, x0 + w * (i + 2)), (x0 + w * (i + 2), x0 + w * i))):
                u, v = z0 + 0.06, z1; d = (b - a) / (v - u); t0, t1 = max(u, u + (min(max(a, x0), x1) - a) / d), v
                t1 = u + (min(max(b, x0), x1) - a) / d if b != min(max(b, x0), x1) else v; p.extrude([(a + d * (t0 - u) - 0.028, t0), (a + d * (t0 - u) + 0.028, t0), (a + d * (t1 - u) + 0.028, t1), (a + d * (t1 - u) - 0.028, t1)], "xz", y + 0.02 * k, y + 0.02 * k + 0.02, O + ("gate" if k else "gate_b"), back=False)
    stop_disc("lift, red disc", 82.5, -1.62, 1.42, 0.62, 1)
    with S.part("call box of the lift, dead", when=1, sun=0, cast=0, line=0.85) as p:                                   # it hangs by its last screw
        y, c, q = 1.5, math.cos(0.33), math.sin(0.33); f = lambda u, v: (85.52 + u * c - v * q, 1.2 + u * q + v * c); quad = lambda a, b, d, e: [f(a, d), f(b, d), f(b, e), f(a, e)]
        p.extrude(quad(-0.92, 0.08, -1.92, 0.08), "xz", y, y + 0.2, O + "machine_d"); p.extrude(quad(-0.84, 0.0, -1.84, 0.0), "xz", y - 0.03, y, O + "machine_e", back=False); a = f(-0.42, -0.26); p.mark(circle(*a, 0.13, 14), y - 0.03, O + "lamp_dead"); p.mark([f(*k) for k in ((-0.66, -1.5), (-0.2, -1.62), (-0.24, -0.72), (-0.5, -0.62), (-0.58, -0.98))], y - 0.03, O + "iron_b")
        for u, v, z in ((-0.5, -1.2, -1.5), (-0.36, -1.1, -1.15)):          # its wires hang out
            a = f(u, v); p.tube([(a[0], y - 0.03, a[1]), (a[0] - 0.05, y - 0.12, a[1] - 0.25), (a[0] + 0.04, y - 0.12, z)], 0.022, O + ("red_paint" if u < -0.4 else "drain"), 5)
        p.box(85.44, 85.60, y + 0.02, y + 0.12, 1.1, 1.5, O + "drain"); p.tube([(85.12, y + 0.3, 0.2), (85.12, y + 0.3, -1.4), (84.4, y + 0.3, -1.7)], 0.035, O + "drain", 6)
    with S.part("call box of the lift", sun=0, cast=0, when=2, line=0.85) as p:
        y = 1.5; p.box(84.62, 85.62, y, y + 0.2, -0.75, 1.25, O + "machine_d"); p.box(84.7, 85.54, y - 0.03, y, -0.67, 1.17, O + "machine_e", skip="k"); p.mark(bent_arrow([(85.12, -0.42), (85.12, 0.68)], 0.2, 2.8, 1.8), y - 0.03, O + "glass_g"); p.mark(circle(85.12, 0.92, 0.12, 14), y - 0.03, O + "glass_g")
        p.tube([(85.12, y + 0.1, -0.75), (85.12, y + 0.1, -1.4), (84.4, y + 0.3, -1.7)], 0.035, O + "drain", 6)
    with S.part("lift, light", sun=0, cast=0, line=0, when=2) as p:
        glow(p, 85.12, 0.3, 1.4, 1.3, 1.5, O + "glow_green", 6); p.mark(rect(81.4, 83.6, 1.12, 1.22), 1.98, O + "tube"); glow(p, 82.5, 1.0, 1.95, 2.2, 1.8, O + "glow_soft", 16); glow(p, 82.5, 22.45, 1.95, 1.7, 1.1, O + "glow_soft", 14); p.mark(rect(81.7, 83.3, 22.62, 22.72), 1.98, O + "tube")


def warehouse():
    """The last house: a passage with light in it, and behind it the next lane of the old town."""
    r = random.Random(90); a0, a1 = 86.0, 91.3
    with S.part("passage", sun=0, cast=0, line=0.85) as p:
        p.box(a0, 91.3, 4.5, 4.7, -3.1, 2.05, O + "pass"); y = 4.5
        for x in (86.0, 88.55, 91.1):
            p.box(x, x + 0.2, y - 0.14, y, -3, 2, O + "pass_d")
        p.box(a0, a1, y - 0.1, y, 1.55, 1.75, O + "pass_d"); damp(p, r, a0, a1, -3, 0.5, y - 0.004, O + "pass_b"); p.poly([(a0, -1.5, 1.995), (a0, 4.6, 1.995), (a1, 4.6, 1.995), (a1, -1.5, 1.995)], O + "ceil")
        for x in (86.6, 87.9, 89.2, 90.5):
            p.box(x, x + 0.16, -1.3, 4.5, 1.78, 2.0, O + "joist", skip="kt")
        for x, w, h, z, m in ((86.4, 1.15, 1.3, -3.0, "crate"), (86.75, 0.9, 0.95, -1.7, "stall_e"), (89.5, 1.1, 1.05, -3.0, "tarp_e")):
            p.box(x, x + w, 3.2, 4.2, z, z + h, O + m, right=O + "crate_s", top=O + "crate_b"); [p.wire([(x, 3.19, z + h * k), (x + w, 3.19, z + h * k)], 0.5) for k in (0.33, 0.66)]
    with S.part("passage, light", sun=0, cast=0, line=0) as p:
        glow(p, 87.4, 0.9, 4.3, 1.7, 1.5, O + "glow_hot", 6); glow(p, 90.0, 0.9, 4.3, 1.7, 1.5, O + "glow_hot", 6)
    lantern(S, "lantern in the passage 1", 87.4, 1.1, 0.62, 0.86, 0.33); lantern(S, "lantern in the passage 2", 90.0, 1.1, 0.62, 0.86, 0.33)
    with S.part("passage, floor", sun=0, cast=0, line=0, floor=1) as p:
        for x in (87.4, 90.0):
            for k, q in enumerate((1.0, 0.6)):
                v, L, R = max(-1.36, 0.8 - 1.5 * q), [], []
                while v < 0.8 + 1.5 * q - 0.05:
                    h = min(r.uniform(0.10, 0.34), 0.8 + 1.5 * q - v); c = 1.6 * q * math.sqrt(max(0.05, 1 - ((v + h / 2 - 0.8) / (1.5 * q)) ** 2)); u0, u1 = x - c * r.uniform(0.82, 1.08), x + c * r.uniform(0.82, 1.08); L += [(u0, v), (u0, v + h)]; R += [(u1, v), (u1, v + h)]; v += h
                put(p, [(u, w, -2.994 + 0.002 * k) for u, w in L + R[::-1]], O + "lane_pool", (0, 0, 1))
    with S.part("warehouse") as p:
        y = -1.5; p.box(a0, a1, y, 9, 2.0, 26, O + "tile", left=O + "tile_s", right=O + "tile_s", bottom=O + "ceil"); p.box(a0 - 0.06, a1, y - 0.06, y, 2.0, 2.3, O + "kerb"); p.box(a0 - 0.06, a1, y - 0.05, y, 7.9, 8.1, O + "kerb"); p.box(a0 - 0.06, a1, y - 0.05, y, 14.9, 15.1, O + "kerb")
        z, j, WIN = 2.3, 0, (4.9, 9.4, 12.0, 16.6, 20.2)
        while z < 25.1:
            z += 0.42; j += 1; free = [(a0, a1)] if not any(q - 0.2 < z < q + 1.72 for q in WIN) else [(a0, 86.74), (88.16, 88.99), (90.41, a1)]
            for u, v in free:
                p.wire([(u, y - 0.006, z), (v, y - 0.006, z)], 0.3)
            for _ in range(2):
                x = a0 + 0.02 + 0.62 * r.randrange(8) + 0.31 * (j % 2); p.mark(rect(x, min(a1, x + 0.6), z + 0.015, z + 0.405), y, O + r.choice(("tile_b", "tile_c", "tile_c")), 0.002)
        runs(p, r, a0, a1, 25.8, y - 0.004, O + "tile_d", 6, 3.0, 0.2); runs(p, r, a0, a1, 7.9, y - 0.004, O + "tile_d", 9, 1.6, 0.14); runs(p, r, a0, a1, 14.9, y - 0.004, O + "tile_d", 9, 1.8, 0.14)
        for j, z in enumerate(WIN):
            for i, x in enumerate((86.75, 89.0)):
                on = (i + 2 * j) % 5 == 1; p.box(x - 0.1, x + 1.5, y - 0.1, y, z - 0.18, z, O + "kerb", top=O + "ledge"); p.box(x, x + 1.4, y - 0.04, y, z, z + 1.7, O + "frame", skip="k"); p.mark(rect(x + 0.09, x + 1.31, z + 0.09, z + 1.61), y - 0.04, O + ("room_lit" if on else "pane_d"))
                if on:
                    p.mark(rect(x + 0.09, x + 1.31, z + 1.0, z + 1.61), y - 0.041, O + "room_lit_b"); p.mark([(x + 0.09, z + 0.09), (x + 0.36, z + 0.09), (x + 0.30, z + 0.8), (x + 0.42, z + 1.61), (x + 0.09, z + 1.61)], y - 0.042, O + "room_cloth"); p.mark([(x + 0.95, z + 0.09), (x + 1.2, z + 0.09), (x + 1.16, z + 0.34), (x + 0.99, z + 0.34)], y - 0.042, O + "room_dark"); [p.mark([(x + 1.05, z + 0.34), (x + 1.1, z + 0.34), (x + u, z + v), (x + u - 0.1, z + v - 0.08)], y - 0.042, O + "room_dark") for u, v in ((0.92, 0.66), (1.1, 0.8), (1.25, 0.6))]
                on or p.mark([(x + 0.2, z + 0.2), (x + 0.42, z + 0.2), (x + 0.95, z + 1.5), (x + 0.73, z + 1.5)], y - 0.045, O + "glass_shine")
                p.mark(rect(x, x + 1.4, z + 0.98, z + 1.06), y - 0.06, O + "frame"); p.mark(rect(x + 0.66, x + 0.74, z, z + 1.7), y - 0.065, O + "frame"); runs(p, r, x, x + 1.4, z - 0.18, y - 0.004, O + "tile_d", 3, 0.7, 0.1)
        pipe(p, [(86.3, y - 0.12, 26), (86.3, y - 0.12, 2.6), (86.3, y - 0.12, 2.3)], 0.07, collars=[((86.3, y - 0.12, z), (0, 0, 1)) for z in (4, 8.8, 13, 17.6)])
    with S.part("warehouse, side", line=0.85) as p:
        x = a0 - 0.004; f = lambda y0, y1, z0, z1, m, k=0.0: put(p, [(x - k, y0, z0), (x - k, y1, z0), (x - k, y1, z1), (x - k, y0, z1)], O + m, (-1, 0, 0))
        for i in range(1, 19):
            z = 2.3 + 1.26 * i
            for u, v in ((-1.5, 0.28), (2.12, 4.38), (6.22, 9)) if any(q - 0.2 < z < q + 1.82 for q in (4.7, 9.6, 12.3, 16.6, 20.6)) else ((-1.5, 9),):
                p.wire([(x - 0.006, u, z), (x - 0.006, v, z)], 0.3)
        for _ in range(44):
            y, z, w = r.uniform(-1.4, 7.6), 2.3 + 0.42 * r.randrange(1, 54), r.choice((0.62, 0.62, 1.24)); f(y, y + w, z + 0.02, z + 0.40, r.choice(("tile_sb", "tile_sc")), 0.002)
        for z0, z1 in ((7.9, 8.1), (14.9, 15.1)):
            p.box(x - 0.06, x, -1.5, 9, z0, z1, O + "kerb", skip="r")
        for j, (y, z, on) in enumerate(((0.3, 4.7, 0), (4.4, 4.7, 0), (0.3, 9.6, 1), (4.4, 9.6, 0), (0.3, 12.3, 0), (4.4, 16.6, 1), (0.3, 16.6, 0), (4.4, 20.6, 0), (0.3, 20.6, 0))):
            p.box(x - 0.12, x, y - 0.12, y + 1.92, z - 0.18, z, O + "kerb", skip="r"); p.box(x - 0.05, x, y, y + 1.8, z, z + 1.8, O + "frame", skip="r"); f(y + 0.12, y + 1.68, z + 0.1, z + 1.7, "room_lit" if on else "pane_d", 0.056)
            on and f(y + 0.12, y + 1.68, z + 1.05, z + 1.7, "room_lit_b", 0.062); on and f(y + 1.3, y + 1.68, z + 0.1, z + 1.7, "room_cloth", 0.068)
            p.box(x - 0.09, x - 0.074, y + 0.86, y + 0.94, z, z + 1.8, O + "frame", skip="r"); p.box(x - 0.09, x - 0.074, y, y + 1.8, z + 1.1, z + 1.18, O + "frame", skip="r")
            for u, w, h in ((0.2, 0.16, 0.9), (1.5, 0.2, 0.6)):
                put(p, [(x - 0.01, y + u, z - 0.18), (x - 0.01, y + u + w, z - 0.18), (x - 0.01, y + u + w * 0.7, z - 0.18 - h), (x - 0.01, y + u + w * 0.3, z - 0.18 - h * 0.9)], O + "tile_sd", (-1, 0, 0))
        for y, w, h in ((-0.9, 0.3, 3.2), (2.9, 0.4, 2.0), (3.6, 0.2, 4.0), (7.2, 0.5, 2.6), (1.3, 0.2, 1.4)):
            for top in (25.9, 14.9):
                put(p, [(x - 0.01, y, top), (x - 0.01, y + w, top), (x - 0.01, y + w * 0.75, top - h * 0.7), (x - 0.01, y + w * 0.4, top - h), (x - 0.01, y + w * 0.15, top - h * 0.6)], O + "tile_sd", (-1, 0, 0))
    with S.part("number of the house", cast=0, reads=1, line=0.85) as p:
        p.box(86.62, 88.62, -1.60, -1.5, 2.62, 3.82, O + "sign_frame"); p.box(86.67, 88.57, -1.62, -1.60, 2.67, 3.77, O + "sign", skip="k"); letters(p, "B2", [87.62], 2.84, 0.76, -1.62, O + "red_p", 0.16); specks(p, r, 86.75, 88.5, 2.7, 3.7, -1.622, O + "sign_drip", 9, 0.03)
    with S.part("next lane", line=0.85) as p:                               # the game puts the next room here; this is for a room that stands alone
        x0, x1 = 91.3, 97; p.box(x0, x1, 2.4, 9, -3.1, 3.4, O + "plaster_b"); runs(p, r, x0, x1, 3.4, 2.4, O + "plaster_drip", 8, 1.2, 0.12); damp(p, r, x0, x1, -3, 0.6, 2.398, O + "foot_low2", False); tin(p, (91.3, 1.1, 3.35), (97, 1.1, 3.35), (97, 3.4, 4.1), (91.3, 3.4, 4.1), r)
        p.box(92.35, 94.65, 2.3, 2.4, -3, 0.6, O + "lane_beam")
    with S.part("next lane, door", sun=0, cast=0, line=0.85) as p:
        p.mark(rect(92.5, 94.5, -3, 0.4), 2.3, O + "paper_mid"); [p.extrude([(92.52 + 0.67 * i, 0.4), (92.54 + 0.67 * i, -0.72), (93.14 + 0.67 * i, -0.78), (93.16 + 0.67 * i, 0.4)], "xz", 2.24, 2.26, O + "cloth_red") for i in range(3)]


def lantern_string(name, when, H, L):
    """Small lanterns on a rope. H: where each one hangs (x, depth, height). L: the rope."""
    h, w = 0.78, 0.30; side = [(0.17, 0.09), (0.70, 0.13), (0.96, 0.28), (1.0, 0.48), (0.94, 0.70), (0.64, 0.87), (0.20, 0.91)]; side = [(w * a, h * b) for a, b in side]
    with S.part(name + ", rope", when=when, sun=0, cast=0, line=0.7) as p:
        p.tube([tuple(Vector(a).lerp(Vector(b), k) - Vector((0, 0, 0.05 * (k > 0)))) for a, b in zip(L, L[1:]) for k in (0, 0.5)] + [L[-1]], 0.022, O + "lpost", 5)
    with S.part(name, when=when, sun=0, cast=0) as p:
        for x, y, z in H:
            z -= h; p.mark([(x + a, z + b) for a, b in side] + [(x - a, z + b) for a, b in side[::-1]], y, O + "lantern"); p.mark(rect(x - 0.14, x + 0.14, z + h * 0.9, z + h), y - 0.02, O + "cap"); p.mark(rect(x - 0.13, x + 0.13, z, z + h * 0.09), y - 0.02, O + "cap"); p.mark(rect(x - 0.035, x + 0.035, z - 0.22, z), y, O + "tassel")
            for i in range(5):
                q = h * (0.2 + 0.6 * i / 4); k = w * (0.98 if 0 < i < 4 else 0.84); p.wire([(x - k, y - 0.02, z + q), (x + k, y - 0.02, z + q)], 0.42)
    with S.part(name + ", light in them", when=when, sun=0, cast=0, line=0) as p:
        for x, y, z in H:
            for i, (a, b, m) in enumerate(((0.80, 0.33, "lantern_b"), (0.62, 0.27, "lantern_c"), (0.38, 0.18, "lantern_hot"))):
                p.mark([(x + w * a * math.cos(math.tau * j / 14), z - h * 0.54 + h * b * math.sin(math.tau * j / 14)) for j in range(14)], y - 0.003 * i, O + m)
    with S.part(name + ", glow", when=when, sun=0, cast=0, line=0) as p:
        for x, y, z in H if when == 2 else H[:2]:                           # over the canal none: the water would mirror it as solid red
            glow(p, x, z - h * 0.5, y + 0.2, 0.72, 0.66, O + "glow_red", 3)


def lights_for_the_way_back():
    """Only in the room the other way round: a string of lanterns from the buffer stop down to the corner over the green shutter. Along it she jumps."""
    H = [(21 - 11.6 * i / 14, 1.3 + (i % 2) * 0.35, 4.7 + 13 * (1 - i / 14) ** 2) for i in range(15)]
    lantern_string("string of lanterns", 2, H, [(21.5, 1.06, 18.0)] + [(x, y + 0.03, z + 0.12) for x, y, z in H] + [(8.75, 1.45, 4.98)])
    with S.part("string of lanterns, its post", when=2, sun=0, cast=0, line=0.85) as p:
        p.box(8.60, 8.70, 1.42, 1.52, 3.9, 5.12, O + "drain", skip="k"); p.extrude([(8.60, 4.62), (8.60, 4.76), (8.05, 4.12), (8.05, 3.98)], "xz", 1.44, 1.50, O + "drain", back=False); p.box(8.58, 8.82, 1.42, 1.52, 4.94, 5.02, O + "drain", skip="k")


def lights_for_the_leap():
    """Only in the room the usual way round: the same lanterns, from a post at the broken end down to the boat. They say: it goes on down there."""
    a, b = (58.74, 1.5, 18.15), (74.72, 3.72, -1.72); f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, b[2] + (a[2] - b[2]) * (1 - t) ** 2)
    n, k, H = 13, [f(i / 400) for i in range(401)], []; way = [0.0]
    for u, v in zip(k, k[1:]):
        way.append(way[-1] + math.dist(u, v))
    for i in range(n):                                                      # as far from one to the next along the rope
        at = 1.5 + (way[-1] - 2.1) * i / (n - 1); H.append(k[min(range(401), key=lambda j: abs(way[j] - at))])
    lantern_string("lanterns down to the boat", 1, [(x, y - 0.03, z - 0.1) for x, y, z in H], [a] + H + [b])
    with S.part("lanterns down to the boat, post", when=1, line=0.85) as p:
        p.box(58.66, 58.76, 1.46, 1.56, 15, 18.25, O + "drain", skip="k"); p.box(58.5, 58.92, 1.44, 1.58, 15, 15.1, O + "drain")


def far_things_that_move():
    H0 = -1.45
    with S.part("tram", sun=0, cast=0, line=0.7, goes=(214, 0, 36, 10, 9)) as p:                                     # every now and then it crosses the bridge
        x0, x1, y, z0, z1 = -62.0, -48.0, 31.0, H0 - 1.55, H0 + 0.95; p.extrude(rounded(x0, x1, z0, z1, 0.4), "xz", y, y + 1.6, O + "tram", back=False); p.mark(rect(x0 + 0.3, x1 - 0.3, z1 - 0.28, z1 - 0.18), y, O + "tram_e"); p.mark(rect(x0 + 0.1, x1 - 0.1, z0 + 0.62, z0 + 0.74), y, O + "tram_r")
        for i in range(9):
            a = x0 + 0.62 + 1.44 * i; p.mark(rounded(a, a + 1.2, z0 + 0.95, z1 - 0.42, 0.1), y, O + "far_amber")
            if i in (1, 2, 4, 7):                                           # somebody rides in it
                u = a + 0.3 + 0.13 * (i % 4); p.mark([(u, z0 + 0.95), (u + 0.5, z0 + 0.95), (u + 0.46, z0 + 1.2), (u + 0.34, z0 + 1.27), (u + 0.36, z0 + 1.46), (u + 0.25, z0 + 1.55), (u + 0.14, z0 + 1.46), (u + 0.16, z0 + 1.27), (u + 0.04, z0 + 1.2)], y - 0.01, O + "tram_e")
        p.box(-55.4, -54.6, y + 0.6, y + 0.8, z1, z1 + 0.5, O + "tram_e")
    with S.part("small aircraft", sun=0, cast=0, line=0.6, goes=(-190, 5, 55, 25, 10)) as p:
        x, y, z = 130.0, 78.0, 44.0; p.extrude([(x, z), (x + 0.9, z - 0.55), (x + 3.4, z - 0.5), (x + 4.4, z + 0.1), (x + 5.2, z + 1.2), (x + 4.7, z + 1.2), (x + 3.7, z + 0.42), (x + 1.2, z + 0.5)], "xz", y, y + 1.2, O + "near_dark", back=False); p.box(x + 1.6, x + 3.0, y - 1.4, y, z - 0.16, z, O + "near"); p.mark(rect(x + 0.7, x + 1.5, z + 0.05, z + 0.28), y, O + "far_amber"); p.mark(circle(x + 0.1, z, 0.22, 10), y - 0.02, O + "glass_hot"); p.mark(circle(x + 4.9, z + 1.2, 0.2, 10), y - 0.02, O + "chain_red")



street()
stand()
left_house()
posterette(S, "poster beside the stand", 1.32, 1.5, 1.93, 0.86, -0.04)
right_house()
railway()
gap()
lane()
lane_roof()
yard()
leg()
on_the_roof()
attic()
island()
long_track()
canal()
arm()
warehouse()
lights_for_the_way_back()
lights_for_the_leap()
boat()
shallows()
water_before_the_walls()
far_things_that_move()
S.save()
