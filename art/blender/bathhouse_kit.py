"""Small helpers of the bath house, most of them taken over from the first place of the old town (oldtown.py runs when it is imported, so they are copied)."""
import json
import math
import os

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

from place_kit import Part, area2, bend, rect, rounded

O, B = "oldtown_", "bathhouse_"
_pal = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../game/art/oldtown/palette.json")))
PAINTED = set(_pal["painted_on"])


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


def broken(r, x, z, w, h, fingers=0, step=0.07):
    """The outline of a place where the plaster has come off: ragged all round. fingers: so many long ones below, for what runs, never for plaster."""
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
        for k_, m in enumerate(marks[:r.choice((2, 3, 3))]):                            # torn patches, longer down the slope than wide
            q, s = r.uniform(0.16, 0.42) * w, r.uniform(0.14, 0.34)
            cu, cv = r.uniform(u0 + q, u1 - q), r.uniform(0.02, 0.98)
            L = []
            for j in range(11):
                t = math.tau * j / 11
                k = r.uniform(0.55, 1.15)
                L.append((min(max(cu + q * k * math.cos(t) + 0.25 * q * math.sin(t), u0 + 0.03 * w), u1 - 0.03 * w), min(max(cv + s * k * math.sin(t), out + 0.02), 0.99)))
            plate(p, lambda u, v: f(u, v, lift + 0.006 + 0.005 * k_), L, O + m, up)
    if under:
        put(p, [f(0, 0, -0.06), f(1, 0, -0.06), f(1, 1, -0.06), f(0, 1, -0.06)], O + "tin_dark", (0, 0, -1))
        put(p, [f(0, 0.02, -0.02), f(1, 0.02, -0.02), f(1, 0.02, -0.16), f(0, 0.02, -0.16)], O + "tin_dark")


def lantern(at, name, x, y, z, high=0.92, w=0.36):
    """A paper lantern full of light. It is a flat drawing: the camera never turns. z: its foot."""
    top = z + high
    side = [(0.17, 0.09), (0.62, 0.115), (0.84, 0.18), (0.96, 0.28), (1.0, 0.40), (1.0, 0.58), (0.96, 0.70), (0.85, 0.80), (0.64, 0.87), (0.20, 0.91)]
    side = [(w * a, z + high * b) for a, b in side]
    with at.part(name, sun=0, cast=0, clean=1) as p:
        p.extrude([(x + a, b) for a, b in side] + [(x - a, b) for a, b in side[::-1]], "xz", y, y + 0.02, O + "lantern")
        for a, b, c in ((0.47, top - high * 0.10, top), (0.43, z, z + high * 0.095)):
            p.box(x - w * a, x + w * a, y - 0.03, y + 0.02, b, c, O + "cap")
        p.box(x - 0.02, x + 0.02, y, y + 0.02, top, top + 0.27, O + "cap"); p.box(x - 0.042, x + 0.042, y - 0.02, y + 0.02, z - 0.30, z, O + "tassel")
    with at.part(name + ", light in it", sun=0, cast=0, line=0, clean=1) as p:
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


_mark = Part.mark


def use(S):
    """Outlines of stains get as few points as the eye needs, and faces no camera sees are left out."""
    Part.mark = lambda p, outline, y, mat, lift=0.006: _mark(p, thin([tuple(q) for q in outline], 0.0062 * max(1.0, (16 + y) / 16)) if mat in PAINTED and len(outline) > 4 else outline, y, mat, lift)
    S._finish = lambda p, _finish=S._finish: (p.how.get("draw", 1) and not p.how.get("turn") and cull(p), _finish(p))[1]


def flat(p, L, z, mat):
    """A flat patch on a level floor: points (x, depth)."""
    L = list(L)
    if area2(L) < 0:
        L.reverse()
    for t in tessellate_polygon([[Vector((u, v, 0)) for u, v in L]]):
        a, b, c = (Vector(L[k]) for k in t)
        q = t if (b - a).cross(c - a) > 0 else t[::-1]
        p.poly([(L[k][0], L[k][1], z) for k in q], mat)


def curve(pts, n=6, closed=True):
    """A smooth line through the given points."""
    P = [Vector(q) for q in pts]; m, out = len(P), []
    for i in range(m if closed else m - 1):
        a, b, c, d = (P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out if closed else out + [tuple(P[-1])]


def within(L, a, b, at, upright=False):
    """Where a level line from a to b at this height runs inside an outline. upright: a line from the height a to b at this x."""
    L = [(v, u) for u, v in L] if upright else L; X = sorted(u0 + (u1 - u0) * (at - v0) / (v1 - v0) for (u0, v0), (u1, v1) in zip(L, L[1:] + L[:1]) if (v0 <= at) != (v1 <= at))
    return [(max(a, u), min(b, v)) for u, v in zip(X[::2], X[1::2]) if min(b, v) > max(a, u)]


def without(holes, a, b, at, upright=False):
    """What is left of such a line outside of all these outlines."""
    out = []
    for u, v in sorted(q for L in holes for q in within(L, a, b, at, upright)):
        if u > a + 0.03:
            out.append((a, u))
        a = max(a, v)
    return out + ([(a, b)] if b > a + 0.03 else [])


def grid(p, x0, x1, z0, z1, y, step, w=0.3, rows=True, cols=True, holes=()):
    """The joints of a tiled wall. holes: outlines they stop at, such as windows: a line on the wall would show through what hangs close before it."""
    if cols:
        x = math.ceil(x0 / step + 1e-6) * step
        while x < x1 - 0.01:
            [p.wire([(x, y - 0.008, a), (x, y - 0.008, b)], w) for a, b in without(holes, z0, z1, x, True)]; x += step
    if rows:
        z = math.ceil(z0 / step + 1e-6) * step
        while z < z1 - 0.01:
            [p.wire([(a, y - 0.008, z), (b, y - 0.008, z)], w) for a, b in without(holes, x0, x1, z)]; z += step


def missing(p, r, x, z, n, y, x1=99.0, step=0.62, mat=B + "mortar", edge=B + "mortar_d", half=True):
    """Tiles that have fallen off: whole squares of the grid, n of them, each beside another one. Of one more only a corner is left. x1: where the wall ends."""
    q = [(math.floor(x / step), math.floor(z / step))]
    while len(q) < n:
        i, j = r.choice(q); u, v = r.choice(((1, 0), (-1, 0), (0, 1), (0, -1), (1, 0), (-1, 0)))
        if (i + u, j + v) not in q and (i + u + 1) * step < x1:
            q.append((i + u, j + v))
    for i, j in q:
        a, b, c, d = i * step, (i + 1) * step, j * step, (j + 1) * step; p.mark(rect(a, b, c, d), y, mat)
        if (i, j + 1) not in q:                                             # the tile above it throws a thin shadow into the gap
            p.mark(rect(a, b, d - 0.055, d), y - 0.003, edge)
        if (i - 1, j) not in q:
            p.mark(rect(a, a + 0.045, c, d), y - 0.003, edge)
        for s in r.sample((0.16, 0.38, 0.60, 0.78), r.choice((0, 1, 1, 2))):      # here and there a stroke of the trowel, never two alike
            k, e, t = r.uniform(0.06, 0.34), r.uniform(0.08, 0.30), r.uniform(-0.05, 0.07); p.mark([(a + k, c + step * s), (b - e, c + step * s + t), (b - e - 0.05, c + step * s + t + 0.03), (a + k + 0.04, c + step * s + 0.022)], y - 0.003, edge)
    if half:
        free = [(i + u, j, u) for i, j in q for u in (1, -1) if (i + u, j) not in q and (i + u + 1) * step < x1]
        if free:
            i, j, u = r.choice(free); a, b = (i * step, (i + 1) * step) if u > 0 else ((i + 1) * step, i * step); c, d = j * step, (j + 1) * step
            p.mark([(a, c), (a + (b - a) * 0.72, c), (a + (b - a) * 0.38, c + step * 0.46), (a + (b - a) * 0.22, d), (a, d)], y, mat)


def bared(p, r, L, y, mat, course=0.25, brick=0.62, w=0.3):
    """Where plaster has come off one sees the courses of the bricks."""
    p.mark(L, y, mat); z0, z1 = min(v for _, v in L), max(v for _, v in L); z = math.ceil(z0 / course) * course; k = 0
    while z < z1 + course:
        [p.wire([(a + 0.03, y - 0.014, z), (b - 0.03, y - 0.014, z)], w) for a, b in within(L, -99, 999, z) if b - a > 0.14]
        x = math.ceil((min(u for u, _ in L) - 0.3) / brick) * brick + (brick / 2 if round(z / course) % 2 else 0)
        while x < max(u for u, _ in L):
            [p.wire([(x, y - 0.014, a), (x, y - 0.014, b)], w) for a, b in within(L, z - course, z, x, True) if b - a > 0.10]; x += brick
        z += course


# The letter of every bath house, two strokes of a brush: (to the right, up, half its width), all of it in a square of 1.
YU = (((0.150, 0.840, 0.020), (0.128, 0.800, 0.046), (0.108, 0.700, 0.050), (0.092, 0.560, 0.046), (0.092, 0.420, 0.042), (0.112, 0.300, 0.036), (0.140, 0.235, 0.024), (0.170, 0.290, 0.018), (0.220, 0.415, 0.020), (0.300, 0.545, 0.026), (0.420, 0.655, 0.033),
       (0.560, 0.700, 0.040), (0.710, 0.680, 0.049), (0.835, 0.595, 0.057), (0.888, 0.470, 0.059), (0.855, 0.345, 0.054), (0.755, 0.262, 0.046), (0.635, 0.240, 0.039), (0.520, 0.268, 0.032), (0.432, 0.330, 0.024), (0.385, 0.392, 0.010)),
      ((0.520, 0.965, 0.018), (0.548, 0.925, 0.046), (0.572, 0.840, 0.052), (0.585, 0.700, 0.046), (0.590, 0.540, 0.045), (0.580, 0.380, 0.045), (0.548, 0.235, 0.042), (0.478, 0.120, 0.033), (0.380, 0.042, 0.020), (0.318, 0.014, 0.004)))


def half_plane(L, side, at, i=0):
    """The part of an outline that lies to the right of x = at (side 1) or to the left of it (-1). i=1: above, below a height."""
    out = []
    for a, b in zip(L, L[1:] + L[:1]):
        u, v = side * (a[i] - at), side * (b[i] - at)
        if u >= 0:
            out.append(a)
        if u * v < 0:
            t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def framed(L, x0, x1, z0, z1):
    """What a window shows of an outline."""
    for side, at, i in ((1, x0, 0), (-1, x1, 0), (1, z0, 1), (-1, z1, 1)):
        L = half_plane(L, side, at, i) if L else L
    return L


def bath_letter(p, x, top, high, y, mat, slits=(), n=4):
    """x: its middle, top: its upper edge. slits: (from, to) where the cloth is open and shows nothing of it."""
    K = high / 0.983
    for stroke in YU:
        P = curve(stroke, n, False); E = []
        for i, (u, v, w) in enumerate(P):
            a, b = P[max(i - 1, 0)], P[min(i + 1, len(P) - 1)]; k = math.hypot(b[0] - a[0], b[1] - a[1]); s, c = -(b[1] - a[1]) / k * w, (b[0] - a[0]) / k * w; f = lambda q: (x + (u + s * q - 0.50) * K, top + (v + c * q - 0.983) * K); E.append((f(1), f(-1)))
        for (a, b), (c, d) in zip(E, E[1:]):
            part = [[a, b, d, c]]
            for s0, s1 in slits:
                part = [q for L in part for q in (half_plane(L, -1, s0), half_plane(L, 1, s1)) if len(q) > 2]
            for L in part:
                if abs(area2(L)) > 1e-7:
                    p.mark(L, y, mat)


def round_it(p, x, y, R, lift=0.012, step=0.16):
    """Lays what is painted flat in this part so far round a pillar: x, y its middle, R(z) how thick it is there."""
    v, old, p.v, p.f, mats, smooth = p.v, p.f, [], [], p.mat, p.smooth; p.mat, p.smooth = [], []
    for face, mat in zip(old, mats):
        L = [(v[i][0] - x, v[i][2]) for i in face]; a = min(u for u, _ in L)
        while a < max(u for u, _ in L):
            q = L
            for s, at in ((1, a), (-1, a + step)):                          # one upright strip of it after the other
                cut = []
                for (u0, w0), (u1, w1) in zip(q, q[1:] + q[:1]):
                    d0, d1 = s * (u0 - at), s * (u1 - at)
                    if d0 >= 0:
                        cut.append((u0, w0))
                    if d0 * d1 < 0:
                        cut.append((u0 + (u1 - u0) * d0 / (d0 - d1), w0 + (w1 - w0) * d0 / (d0 - d1)))
                q = cut
            if len(q) > 2 and abs(area2(q)) > 1e-6:
                p.poly([(x + (R(w) + lift) * math.sin(u / R(w)), y - (R(w) + lift) * math.cos(u / R(w)), w) for u, w in q], mat)
            a += step
