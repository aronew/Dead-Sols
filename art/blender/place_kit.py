"""Building kit for places. A place is ordinary Blender geometry; art/ink/place.py turns it into flat colour, hard sun
shadows and thin ink lines, and the game draws that live in true perspective.

Units are cells. x goes right, z up, y into the picture. The hero runs along y = 0.
Every part is a closed shape with its faces pointing outwards. The name of a material is a row in the place's palette.json.
Loose edges (edges without a face) are drawn as ink: seams, cracks, wires.
"""
import json
import math
import os
import random
import shutil

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# The wall between two rooms (gate.py) in cells, measured from the joint and the floor of the door: half as wide as its front, where
# its back stands, how high the door is, and how far it reaches down and up
GATE = dict(half=2.25, back=1.3, high=4.0, low=-40.0, top=46.0)

# How thick the pale rim is that runs along the front of everything the hero can stand on, and along nothing else
RIM = 0.12


def area2(p):
    return sum(p[i][0] * p[(i + 1) % len(p)][1] - p[(i + 1) % len(p)][0] * p[i][1] for i in range(len(p))) / 2


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def rounded(x0, x1, z0, z1, r, n=5, corners="abcd"):
    """A rectangle with round corners: a bottom left, b bottom right, c top right, d top left."""
    out = []
    for name, cx, cz, a0 in (("a", x0, z0, 180), ("b", x1, z0, 270), ("c", x1, z1, 0), ("d", x0, z1, 90)):
        if name not in corners:
            out.append((cx, cz))
            continue
        ox, oz = cx + (r if cx == x0 else -r), cz + (r if cz == z0 else -r)
        out += [(ox + r * math.cos(math.radians(a0 + 90 * i / n)), oz + r * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return out


def circle(cx, cz, r, n=48, a0=0.0, a1=360.0):
    full = abs(a1 - a0) >= 360
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n if full else n + 1)]


def arc(p, c, q, n=8):
    """Quarter-round from p to q pulled towards the corner c."""
    return [tuple((1 - t) ** 2 * p[k] + 2 * (1 - t) * t * c[k] + t * t * q[k] for k in range(len(p))) for t in (i / n for i in range(n + 1))]


def bend(pts, r, n=6):
    """Rounds the corners of a path, for pipes."""
    pts = [Vector(p) for p in pts]
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        k = min(r, (a - b).length * 0.5, (c - b).length * 0.5)
        p, q = b + (a - b).normalized() * k, b + (c - b).normalized() * k
        out += [p.lerp(b, t).lerp(b.lerp(q, t), t) for t in (i / n for i in range(n + 1))]
    return out + [pts[-1]]


class Part:
    """One object. Use it with `with place.part("name") as p:`"""

    def __init__(self, place, name, **how):
        self.place, self.name, self.how, self.rng = place, name, how, place.rng
        self.v, self.f, self.mat, self.smooth, self.wires = [], [], [], [], []
        self.move = Matrix.Identity(4)

    def __enter__(self):
        return self

    def __exit__(self, kind, *_):
        if kind is None:
            self.place._finish(self)

    def pts(self, ps):
        i = len(self.v)
        self.v += [tuple(self.move @ Vector(p)) for p in ps]
        return list(range(i, i + len(ps)))

    def face(self, idx, mat, smooth=False):
        self.f.append(tuple(idx)); self.mat.append(mat); self.smooth.append(smooth)

    def poly(self, ps, mat):
        self.face(self.pts(ps), mat)

    # ------------------------------------------------------------ solids
    def box(self, x0, x1, y0, y1, z0, z1, mat, skip="", **own):
        """own: another material for front, back, left, right, top or bottom. skip: leave out faces by first letter (f k l r t b)."""
        i = self.pts([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)])
        for name, key, q in (("front", "f", (0, 1, 5, 4)), ("back", "k", (3, 2, 6, 7)), ("left", "l", (2, 0, 4, 6)),
                             ("right", "r", (1, 3, 7, 5)), ("top", "t", (4, 5, 7, 6)), ("bottom", "b", (2, 3, 1, 0))):
            if key not in skip:
                self.face([i[k] for k in q], own.get(name, mat))

    def extrude(self, loops, plane, a0, a1, mat, front=None, side=None, back=True, smooth=False, sides=None):
        """Pushes a flat shape along an axis. loops: one outline, or [outline, hole, hole ...].
        plane 'xz' goes from y = a0 to a1, 'yz' from x = a0 to a1, 'xy' from z = a0 to a1.
        front: material of the end you see first (xz: towards the viewer, yz: right, xy: top). sides: material per outline edge, "" leaves
        that side out."""
        if not isinstance(loops[0][0], (tuple, list, Vector)):
            loops = [loops]
        loops = [list(L) for L in loops]
        for k, L in enumerate(loops):
            if (area2(L) > 0) != (k == 0):
                L.reverse()
                if sides and k == 0:
                    sides = sides[-2::-1] + sides[-1:]
        put = {"xz": lambda p, a: (p[0], a, p[1]), "yz": lambda p, a: (a, p[0], p[1]), "xy": lambda p, a: (p[0], p[1], a)}[plane]
        near, far = (a0, a1) if plane == "xz" else (a1, a0)      # the end whose outline runs the right way round
        N = [self.pts([put(p, near) for p in L]) for L in loops]
        F = [self.pts([put(p, far) for p in L]) for L in loops]
        for idx, m, flip in ((N, front or mat, False), (F, mat, True)):
            if flip and not back:
                continue
            if len(loops) == 1 and not smooth and self._convex(loops[0]):
                self.face(idx[0][::-1] if flip else idx[0], m)
                continue
            flat = [i for ring in idx for i in ring]
            for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in L] for L in loops]):
                a, b, c = (sum((list(L) for L in loops), [])[k] for k in t)
                t = [flat[k] for k in t]
                up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
                self.face(t if up != flip else t[::-1], m)
        for k, L in enumerate(loops):
            for i in range(len(L)):
                j = (i + 1) % len(L)
                if not sides or k or sides[i] != "":
                    self.face((F[k][i], F[k][j], N[k][j], N[k][i]), sides[i] if sides and k == 0 and sides[i] else (side or mat), smooth)

    @staticmethod
    def _convex(p):
        s = [(p[(i + 1) % len(p)][0] - p[i][0]) * (p[(i + 2) % len(p)][1] - p[(i + 1) % len(p)][1])
             - (p[(i + 1) % len(p)][1] - p[i][1]) * (p[(i + 2) % len(p)][0] - p[(i + 1) % len(p)][0]) for i in range(len(p))]
        return min(s) > -1e-9

    def cyl(self, p, q, r, mat, n=20, r2=None, caps=True, cap=None):
        self.tube([p, q], r, mat, n, caps, r2, cap)

    def tube(self, path, r, mat, n=12, caps=True, r2=None, cap=None):
        path = [Vector(p) for p in path]
        t = [(path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized() for i in range(len(path))]
        u = t[0].orthogonal().normalized()
        if abs(t[0].y) < 0.9:                      # start the ring facing the viewer, so facets look the same on every pipe
            u = (Vector((0, -1, 0)) - t[0] * t[0].dot(Vector((0, -1, 0)))).normalized()
        rings = []
        for i, c in enumerate(path):
            u = (u - t[i] * u.dot(t[i])).normalized()
            w = t[i].cross(u)
            k = r + ((r2 if r2 is not None else r) - r) * (i / (len(path) - 1))
            rings.append(self.pts([c + (u * math.cos(a) + w * math.sin(a)) * k for a in (math.tau * (j + 0.5) / n for j in range(n))]))
        for A, B in zip(rings, rings[1:]):
            for j in range(n):
                self.face((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]), mat, True)
        if caps:
            self.face(rings[0][::-1], cap or mat)
            self.face(rings[-1], cap or mat)

    def lathe(self, x, y, profile, mat, n=20, caps=True, sides=None):
        """Turned around an upright axis, for lanterns, tanks and pots. profile: (radius, height) from the bottom up.
        sides: a material for each band."""
        rings = [self.pts([(x + r * math.cos(a), y + r * math.sin(a), z) for a in (math.tau * (j + 0.5) / n for j in range(n))]) for r, z in profile]
        for i, (A, B) in enumerate(zip(rings, rings[1:])):
            for j in range(n):
                self.face((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]), sides[i] if sides else mat, True)
        if caps:
            self.face(rings[0][::-1], sides[0] if sides else mat)
            self.face(rings[-1], sides[-1] if sides else mat)

    def wire(self, pts, w=0.6):
        """An ink line that belongs to no face. w is its weight; 1 is a full outline."""
        i = self.pts(pts)
        self.wires += [(a, b, w) for a, b in zip(i, i[1:])]

    # ------------------------------------------------------------ things painted on a surface
    def mark(self, outline, y, mat, lift=0.006):
        """A flat patch on a wall that faces the viewer."""
        L = list(outline)
        if area2(L) < 0:
            L.reverse()
        if self._convex(L):
            self.face(self.pts([(p[0], y - lift, p[1]) for p in L]), mat)
            return
        i = self.pts([(p[0], y - lift, p[1]) for p in L])
        for t in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in L]]):
            a, b, c = (L[k] for k in t)
            up = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
            self.face([i[k] for k in (t if up else t[::-1])], mat)

    def blot(self, x, z, w, h, n=16, rough=0.35):
        """The outline of a flake: a wobbly blob."""
        r = self.rng
        k = [1 + r.uniform(-rough, rough) for _ in range(n)]
        k = [(k[i] + 0.5 * (k[i - 1] + k[(i + 1) % n])) / 2 for i in range(n)]
        return [(x + w / 2 * k[i] * math.cos(math.tau * i / n), z + h / 2 * k[i] * math.sin(math.tau * i / n)) for i in range(n)]

    def drip(self, x, z, y, h, mat, w=0.035):
        """Where the rain has run down: starts wide at the top and thins out."""
        r = self.rng
        a, b = [], []
        for i in range(5):
            t = i / 4
            k = w * (1 - t) ** 0.6 + 0.006
            c = x + r.uniform(-0.008, 0.008)
            a.append((c - k, z - h * t)); b.append((c + k, z - h * t))
        self.mark(b[::-1] + a, y, mat)

    def crack(self, x, z, y, size, w=0.45, lift=0.008):
        r = self.rng
        a = r.uniform(-2.2, -0.9)
        p = [(x, y - lift, z)]
        for _ in range(r.randint(3, 5)):
            a += r.uniform(-0.9, 0.9)
            s = size * r.uniform(0.15, 0.35)
            p.append((p[-1][0] + s * math.cos(a), y - lift, p[-1][2] + s * math.sin(a)))
        self.wire(p, w)
        if r.random() < 0.5:
            q = p[len(p) // 2]
            b = a + r.choice((-1, 1)) * 1.1
            self.wire([q, (q[0] + size * 0.2 * math.cos(b), q[1], q[2] + size * 0.2 * math.sin(b))], w)

    def wear(self, x0, x1, z0, z1, y, base, amount=1.0, drips=True):
        """A few honest signs of age on a wall. Few: the calm is the point."""
        r, wide = self.rng, x1 - x0
        for _ in range(round(wide * 0.10 * amount + r.random() * 0.6)):
            w = r.uniform(0.25, 0.6)
            x, z = r.uniform(x0 + w, x1 - w), r.uniform(z0 + 0.4, z1 - 0.4)
            self.mark(self.blot(x, z, w, w * r.uniform(1.0, 1.9)), y, base + "_flake")
        for _ in range(round(wide * 0.16 * amount + r.random() * 0.6)):
            self.crack(r.uniform(x0 + 0.3, x1 - 0.3), r.uniform(z0 + 0.6, z1 - 0.2), y, r.uniform(0.4, 0.9))
        if drips:
            for _ in range(round(wide * 0.5 * amount)):
                x = r.uniform(x0 + 0.1, x1 - 0.1)
                for _ in range(r.randint(1, 3)):
                    self.drip(x, z1, y, r.uniform(0.15, 0.8) * min(1.0, (z1 - z0) / 2), base + "_drip", r.uniform(0.015, 0.045))
                    x += r.uniform(0.05, 0.16)

    def stripes(self, x0, x1, z0, z1, y, mat, n=3, slant=0.6):
        """Hazard paint."""
        s = (x1 - x0) / (2 * n)
        for i in range(n):
            x = x0 + 2 * i * s
            self.mark([(x, z0), (x + s, z0), (x + s + slant * (z1 - z0), z1), (x + slant * (z1 - z0), z1)], y, mat)

    def chips(self, x0, x1, z, y, base, amount=1.0, deep=0.55, seams=True):
        """Broken bits along the upper edge of a front face, with a seam every few cells."""
        r = self.rng
        x = x0 + r.uniform(0.5, 1.6)
        while x < x1 - 0.5:
            if seams:
                self.wire([(x, y - 0.008, z), (x + r.uniform(-0.01, 0.01), y - 0.008, z - r.uniform(0.75, 1.0) * deep * 1.35)], 0.55)
            for side in ((-1, 1) if r.random() < 0.35 else (r.choice((-1, 1)),)):
                if r.random() < 0.72 * amount:
                    w, h, n = r.uniform(0.18, 0.62), r.uniform(0.10, 0.34), r.randint(4, 7)
                    pts = [(x + side * w * i / n, z - h * (1 - (i / n) ** 1.4) * r.uniform(0.65, 1.15)) for i in range(n)] + [(x + side * w, z)]
                    self.mark([(x, z)] + pts, y, base + "_flake")
                    self.wire([(a, y - 0.012, b) for a, b in pts], 0.5)
                    if r.random() < 0.5:
                        a, b = pts[0]
                        self.crack(a, b, y, r.uniform(0.2, 0.45), 0.4)
            for _ in range(r.randint(0, 3)):
                self.drip(x + r.uniform(-0.9, 0.9), z, y, r.uniform(0.12, 0.62) * deep * 1.5, base + "_drip", r.uniform(0.012, 0.05))
            x += r.uniform(1.6, 3.4)

    def slab(self, outline, z, h, top="floor", side="edge", lip="lip", bevel=None, foot=None, rim=None):
        """A concrete platform with a pale worn rim: outline in x and y, its walking surface at height z.
        rim: another colour for the rim along the sides, so that only the front edge shines and one sees where it ends."""
        bevel = bevel or RIM
        L = list(outline)
        if area2(L) < 0:
            L.reverse()
        n, inner = len(L), []
        for i in range(n):                          # the outline moved inwards by the width of the rim
            a, b, c = Vector(L[i - 1]), Vector(L[i]), Vector(L[(i + 1) % n])
            u, v = (b - a).normalized(), (c - b).normalized()
            nu, nv = Vector((-u.y, u.x)), Vector((-v.y, v.x))
            m = nu + nv
            inner.append(b + m * (bevel / max(0.3, m.dot(nu))))
        A = self.pts([(p[0], p[1], z - h) for p in L])
        B = self.pts([(p[0], p[1], z - bevel) for p in L])
        C = self.pts([(p[0], p[1], z) for p in inner])
        for i in range(n):
            j = (i + 1) % n
            self.face((A[i], A[j], B[j], B[i]), side)
            self.face((B[i], B[j], C[j], C[i]), rim if rim and abs(L[i][1] - L[j][1]) > 1e-6 else lip)
        self.face(C, top)
        self.face(A[::-1], foot or side)

    def ground(self, line, y0, y1, deep=0.82, low=None, top="floor", side="edge", lip="lip", step=None, ramp=None, riser=None, smooth=False, ends="", bevel=None, rim=None):
        """The ground along a line, as place.floor() reads it from the room's grid: flat pieces, stairs, slopes and ledges, all in one,
        with the pale rim along the front and along every step. It reaches from the depth y0 to y1.
        deep: how thick it is; below stairs its lower edge is a straight line. low: it is solid down to this height instead.
        top, step, ramp: what flat pieces, stairs and slopes are made of. riser: the upright side of the steps.
        smooth: no steps, however steep it is. ends: which ends are seen, a the left one, b the right one. rim: another colour for the rim there.
        One step is a quarter of a cell high. The line she walks on runs through the middle of every step."""
        b = bevel or RIM
        step, ramp, riser = step or top, ramp or top, riser or side
        tops = []                                   # from x, height, to x, height, material
        for (xa, za), (xb, zb) in zip(line, line[1:]):
            if xb - xa < 1e-6:
                continue
            k = abs(zb - za) / (xb - xa)
            if k < 1e-6 or k < 0.4 or smooth:
                tops.append([xa, za, xb, zb, top if k < 1e-6 else ramp])
                continue
            n = round(abs(zb - za) * 4)
            d, up = (xb - xa) / n, (zb - za) / n
            for i in range(n + 1):                  # the first and the last step belong to the floors they lead to
                q = [max(xa, xa + (i - 0.5) * d), za + i * up, min(xb, xa + (i + 0.5) * d), za + i * up]
                tops.append(q + [top if i in (0, n) else step])
        whole = [tops[0]]
        for t in tops[1:]:
            p = whole[-1]
            if t[4] == p[4] and abs(p[1] - p[3]) < 1e-6 and abs(t[1] - t[3]) < 1e-6 and abs(p[3] - t[1]) < 1e-6:
                p[2] = t[2]
            else:
                whole.append(t)
        pool = {}

        def at(x, y, z):
            key = (round(x, 4), round(y, 4), round(z, 4))
            if key not in pool:
                pool[key] = self.pts([(x, y, z)])[0]
            return pool[key]

        def flat(ps, mat):
            i = [at(*p) for p in ps]
            i = [a for n, a in enumerate(i) if a != i[n - 1]]
            if len(i) > 2:
                self.face(i, mat)
        under = (lambda x: low) if low is not None else (lambda x: self._height(line, x) - deep)
        upper = []                                  # the upper edge of the front, below the rim
        for n, (xa, za, xb, zb, mat) in enumerate(whole):
            before = whole[n - 1][3] if n else (under(xa) + b if "a" in ends else None)
            after = whole[n + 1][1] if n + 1 < len(whole) else (under(xb) + b if "b" in ends else None)
            left, right = before is not None and before < za - 1e-6, after is not None and after < zb - 1e-6
            k = (zb - za) / (xb - xa)
            c, e = xa + (b if left else 0.0), xb - (b if right else 0.0)
            zc, ze = za + k * (c - xa), za + k * (e - xa)
            flat([(c, y0 + b, zc), (e, y0 + b, ze), (e, y1, ze), (c, y1, zc)], mat)
            flat([(xa, y0, za - b), (xb, y0, zb - b), (e, y0 + b, ze), (c, y0 + b, zc)], lip)
            if left:
                flat([(xa, y1, za - b), (xa, y0, za - b), (c, y0 + b, zc), (c, y1, zc)], lip if n or not rim else rim)
                q = [(xa, y0, before - b)] + ([(xa, y0 + b, before)] if n else [])
                flat(q + [(xa, y0, za - b), (xa, y1, za - b), (xa, y1, before if n else before - b)], riser if za - before < 0.3 else side)
            if right:
                last = n + 1 == len(whole)
                flat([(xb, y0, zb - b), (xb, y1, zb - b), (e, y1, ze), (e, y0 + b, ze)], rim if rim and last else lip)
                q = [(xb, y0, zb - b), (xb, y0, after - b)] + ([] if last else [(xb, y0 + b, after)])
                flat(q + [(xb, y1, after - b if last else after), (xb, y1, zb - b)], riser if zb - after < 0.3 else side)
            for p in ((xa, za - b), (xb, zb - b)):
                if not upper or max(abs(p[0] - upper[-1][0]), abs(p[1] - upper[-1][1])) > 1e-6:
                    upper.append(p)
        if low is not None:
            foot = [(line[0][0], low), (line[-1][0], low)]
        else:
            foot = [(x, z - deep) for x, z in line]
        L = foot + upper[::-1]
        idx = [at(x, y0, z) for x, z in L]
        for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in L]]):
            p, q, r = (L[i] for i in t)
            size = (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
            if abs(size) > 1e-9:
                self.face([idx[i] for i in (t if size > 0 else t[::-1])], side)
        if low is None:                             # seen from below
            for (xa, za), (xb, zb) in zip(foot, foot[1:]):
                if xb - xa > 1e-6:
                    flat([(xa, y1, za), (xb, y1, zb), (xb, y0, zb), (xa, y0, za)], side)

    @staticmethod
    def _height(line, x):
        """The height of a line at x."""
        for (xa, za), (xb, zb) in zip(line, line[1:]):
            if xa - 1e-6 <= x <= xb + 1e-6 and xb - xa > 1e-6:
                return za + (zb - za) * (x - xa) / (xb - xa)
        return line[0][1] if x < line[0][0] else line[-1][1]

    def below(self, line, y0, y1, low, mat, deep=0.82):
        """The wall under the ground, set back a little. It has no top: seen from high up that would show through the rim."""
        self.extrude([(line[0][0], low), (line[-1][0], low)] + [(x, z - deep + 0.02) for x, z in line[::-1]], "xz", y0, y1, mat, side=mat, sides=[mat, mat] + [""] * (len(line) - 1) + [mat])

    def rail(self, line, x0, x1, y, mat, h=1.15, step=2.0, r=0.05, bars=(0.5,)):
        """A handrail that follows the ground, up and down stairs. line: the ground."""
        at = lambda x: self._height(line, x)
        xs = [x0] + [x for x, _ in line if x0 + 0.05 < x < x1 - 0.05] + [x1]
        xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 1e-6]
        for k in (1.0,) + tuple(bars):
            path = [(x, y, at(x) + h * k) for x in xs]
            self.tube(bend(path, 0.25) if len(path) > 2 else path, r if k == 1.0 else r * 0.6, mat, 8)
        n = max(1, round((x1 - x0) / step))
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            x = min(max(x, x0 + 0.06), x1 - 0.06)
            z = at(x)
            self.box(x - 0.045, x + 0.045, y - 0.04, y + 0.04, z - 0.15, z + h - r * 0.5, mat)

    # ------------------------------------------------------------ common pieces
    def railing(self, x0, x1, y, z, mat, h=1.45, step=2.2, r=0.055, ends="ab"):
        """Bent tube on posts, with one middle bar."""
        k = 0.22
        path = [(x0, y, z + (0 if "a" in ends else h)), (x0, y, z + h), (x1, y, z + h), (x1, y, z + (0 if "b" in ends else h))]
        path = [p for i, p in enumerate(path) if i == 0 or (Vector(p) - Vector(path[i - 1])).length > 1e-6]
        self.tube(bend(path, k), r, mat, 8)
        n = max(1, round((x1 - x0) / step))
        for i in range(0 if "a" not in ends else 1, n + (1 if "b" not in ends else 0)):
            x = x0 + (x1 - x0) * i / n
            self.box(x - 0.045, x + 0.045, y - 0.035, y + 0.035, z, z + h - r * 0.6, mat)
        self.box(x0, x1, y - 0.025, y + 0.025, z + h * 0.52 - 0.035, z + h * 0.52 + 0.035, mat)

    def bolts(self, pts, y, r=0.045, w=0.45):
        for x, z in pts:
            c = circle(x, z, r, 10)
            self.wire([(p[0], y - 0.008, p[1]) for p in c + c[:1]], w)


class Place:
    """palette: the area this place belongs to, for example "station". All places of an area share its colours."""

    def __init__(self, name, seed=1, palette=None):
        self.name, self.rng, self.area = name, random.Random(seed), palette or name
        self.palette = json.load(open(f"{ROOT}/game/art/{self.area}/palette.json"))
        os.makedirs(f"{ROOT}/game/art/{name}", exist_ok=True)
        self.says = {"palette": self.area, "roofs": [], "edges": []}      # what else the game has to know about it
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.file = f"{ROOT}/art/source/{name}.blend"
        kept = []
        if os.path.exists(self.file):                      # what somebody added by hand stays when the rest is built again
            old = f"{ROOT}/build/raw/{name}/old.blend"     # from a copy: Blender does not save over a file it has read from
            os.makedirs(os.path.dirname(old), exist_ok=True)
            shutil.copyfile(self.file, old)
            with bpy.data.libraries.load(old, link=False) as (there, here):
                here.collections = [c for c in there.collections if c == "MINE"]
            kept = here.collections
        self.built = bpy.data.collections.new("BUILT")
        self.mine = kept[0] if kept else bpy.data.collections.new("MINE")
        for c in (self.built, self.mine):
            bpy.context.scene.collection.children.link(c)
        self.mats, self.names = {}, {}

    def material(self, key):
        if key not in self.mats:
            row = self.palette["colours"].get(key)
            if row is None:
                raise SystemExit(f"No colour called '{key}' in game/art/{self.area}/palette.json")
            m = bpy.data.materials.get(key) or bpy.data.materials.new(key)
            m.use_fake_user = True
            h = row[0].lstrip("#")
            m.diffuse_color = [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)] + [1]
            self.mats[key] = m
        return self.mats[key]

    def wide(self, cells):
        """How wide the room is. With it, art/place.sh also makes the same place the other way round: <name>_flip."""
        self.says["wide"] = cells

    def part(self, name, fog=0.0, line=1.0, sun=1, cast=1, floor=0, draw=1, reads=0, when=0, turn=None, ride=None, lift=None, goes=None, tuck=0, only="", hang=0.0, cover=0, swing=None, clean=0):
        """fog: 0 to 1, how far it sinks into the sky colour. line: weight of its outlines. sun=0: indoors, lit from above.
        cast=0: throws no shadow. floor=1: its top is walked on, so feet are drawn over it.
        floor=2: you can jump up through it, so all of it is drawn behind the hero.
        tuck=1: its left and right ends count as standing behind the hero, as floors do. For walls that floors run up to: else they cover the floor's end.
        draw=0: nobody sees it, only its shadow.
        reads=1: one sign with writing. It stays readable when the place is turned the other way round.
        when=1: not there when it is turned round. when=2: only there then.
        turn=(x, depth, height, speed): it goes round that point like a wheel seen from the front, speed in degrees a second.
        ride=(to the right, up, seconds): it goes that far and back again, and waits a while at both ends.
        goes=(to the right, up, seconds, rest, start): it goes that far, one way only. Then it is gone for rest seconds and comes again from
        where you built it. start: so many seconds of that are over when the game begins. Let it begin and end where nobody sees it.
        only="water": nobody sees it but the open water: it is in the mirror, and above the water there is nothing. Build it upright at its true
        place, the game turns it over. It throws no shadow. only="air": the other way round, it is there and the water does not show it.
        lift=0: it belongs to the first lift in the room's file (1 to the second) and goes up and down with it. Build it where the lift
        stands at its lower floor, its plate as high as the floor there. It counts as floor=1 and never gets wet. Light one can see through goes along with it.
        lift=0 and turn=(x, depth, height, speed): it does not ride along, but goes round that point while the lift moves, speed in degrees for
        every cell the lift rises. With hang= as well it is a rope, so many cells long, that hangs from that point down to the lift: it gets
        shorter as the lift comes up.
        swing=(height, how much, seconds, start): it hangs at that height and sways to the left and right without end, for one cell of its length by so
        much. All straps of a rack can be one part.
        clean=1: blood and oil never stay on it. For painted people who look on, and for fine figures on a roof: they would turn red from head to foot.
        cover=1: it hides a secret place ("secret" in the room's file). While she is inside it goes away in strokes of a broad brush, with its lines, the
        shadow it throws, and what water shows of it, and comes back when she has left. So build all of what is behind it, and with sun=0: once a
        front wall is away nothing else keeps the sun out. It has to stand still. Several parts can be covers, they go as one."""
        how = dict(fog=fog, line=line, sun=sun, cast=cast, floor=floor, tuck=tuck, draw=draw, reads=reads, when=when)
        if turn:
            how.update(turn=[float(q) for q in turn], cast=0, sun=0)
        if ride:
            how.update(turn=[0.0] * 4 + [float(q) for q in ride], cast=0, sun=0)
        if goes:
            how.update(turn=[0.0] * 4 + self._way(goes), cast=0, sun=0)
        if swing:
            how.update(turn=[0.0, 0.0, *[float(q) for q in swing]], cast=0, sun=0)
        if only:
            how.update(only=self._only(name, only))
        if lift is not None:
            how.update(turn=([float(q) for q in turn] + [0.0, 0.0] if turn else [0.0] * 6) + [-1.0 - lift] + ([float(hang)] if turn else []), cast=0, sun=0, floor=floor or 1)
        if cover:
            if turn or ride or goes or lift is not None or only:
                raise SystemExit(f"{name}: a part with cover=1 stands still, and water and air show it alike")
            how.update(cover=1)
        if clean:
            how.update(clean=1)
        return Part(self, name, **how)

    @staticmethod
    def _only(name, only):
        if only not in ("water", "air"):
            raise SystemExit(f"{name}: only= is \"water\" or \"air\"")
        return only

    @staticmethod
    def _way(goes):
        """To the right, up, seconds, rest, start. The last two can be left out."""
        q = [float(v) for v in goes]
        if not 3 <= len(q) <= 5 or q[2] <= 0:
            raise SystemExit(f"goes={list(goes)}: it takes [to the right, up, seconds, rest, start]")
        return q + [0.0] * (5 - len(q))

    def hologram(self, name, figure, x, y, z, high, colours, front=False, fog=0.0, reads=0, goes=None, rings=True, column=None, spin=None, angle=0, seen_from=None, only="", when=0):
        """Light one can see through, standing in the air: the drawing art/source/holo/<figure>.json (docs/rooms.md says what is in it).
        x: its middle. y: how deep in the picture. z: its foot. high: how many cells it is high where it stands; at the depth y it is drawn
        16 / (16 + y) as large. colours: a word such as "coral". The palette then has the rows coral_deep, coral_mid, coral_light, coral_line,
        coral_ring and coral_halo, each with an alpha for every hour, and coral_dark if a drawing has hair or the like that is darker than its
        folds. front: it passes in front of the hero, faintly; y is below 0 then.
        rings=False: without the rings of its file. column=[how wide, from which height, to which], in shares of its height: the faint column
        of light it stands in, from the roof or the lamp under it to over its head; False: none; left out: the one of its file, if it has one.
        spin: seconds in which a solid turns once round, 0: it stands still, below 0: the other way round; left out: as its file says. angle:
        how far it is turned to begin with, in degrees, seen from above against the clock. seen_from: the x of the picture's middle from which
        a solid shows the outline it was drawn with; from elsewhere one sees it a little from the side.
        fog, reads, goes, only: as for a part. Wet floors and open water show it. It throws no shadow, and nobody can stand on it."""
        if front and y >= 0:
            raise SystemExit(f"{name}: front=True is for light in front of the hero, so its y has to be below 0")
        if seen_from is not None:
            angle += math.degrees(math.atan2(seen_from - x, 16 + y))
        tones = [t for t in ("dark", "deep", "mid", "light", "line", "ring", "halo") if t != "dark" or f"{colours}_dark" in self.palette["colours"]]
        self._stand(name, figure, x, y, z, high, {t: f"{colours}_{t}" for t in tones},
                    dict(fog=fog, reads=reads, goes=goes, colours=colours, front=int(front), rings=int(rings), column=[0.0] * 3 if column is False else column and [float(q) for q in column],
                         spin=spin if spin is None else float(spin), angle=float(angle), only=only or None, when=when or None))

    def figure(self, name, figure, x, y, z, high, rows, fog=0.0, reads=0, goes=None, only="", when=0, near=None, soft=0, starts=None):
        """The same kind of drawing as solid flat paint: signs, posters, people. rows: the row of the palette for each of its tones,
        {"deep": …, "mid": …, "light": …, "line": …}, and "dark" if it has that; those it does not use can be left out. It has no sun and no shadow of its own, so give it
        rows that suit the place it hangs in. A row one can see through (steam, smoke) stays so. Everything else as for S.hologram, but it has
        no glow, no rings, no column and no foot that dissolves. only="water": somebody whom only the water shows. when: 1 only in the room as
        it is drawn, 2 only in the one turned round. near=(from x, to x): its drawings begin when the hero is there, it holds the last one, and goes
        back when she is gone. soft=1: with goes= it comes and goes little by little, in strokes, instead of at once.
        starts=(from x, to x, from height, to height), with goes: nobody sees it until her feet are in this box for the first time. Then it goes its way once,
        softly, and is gone until the next run."""
        if starts and not goes:
            raise SystemExit(f"{name}: starts= only makes sense with goes=")
        self._stand(name, figure, x, y, z, high, dict(rows), dict(fog=fog, reads=reads, goes=goes, only=only or None, when=when or None, near=near and [float(q) for q in near], soft=soft or None, starts=starts and [float(q) for q in starts], **{t: rows[t] for t in rows}))

    def _stand(self, name, figure, x, y, z, high, rows, how):
        """Puts a drawing into the .blend, to be seen and moved there. The game gets it from its file (art/ink/figures.py), not from these faces."""
        file = f"{ROOT}/art/source/holo/{figure}.json"
        if not os.path.exists(file):
            raise SystemExit(f"{name}: there is no figure art/source/holo/{figure}.json")
        f = json.load(open(file))
        v, faces, mat = [], [], []
        if f.get("kind", "flat") == "solid":
            v = [(p[0] * high, p[1] * high, p[2] * high) for p in f["points"]]
            faces, mat = [q["at"] if isinstance(q, dict) else q for q in f["faces"]], ["mid"] * len(f["faces"])
        else:
            for t, shapes in (f["poses"][0] if "poses" in f else f)["tones"].items():
                for s in shapes:
                    i = len(v)
                    v += [(p[0] * high, 0.0, p[1] * high) for ring in s for p in ring]
                    for q in tessellate_polygon([[Vector((p[0], p[1], 0)) for p in ring] for ring in s]):
                        faces.append([i + k for k in q]); mat.append(t)
        mat = ["deep" if t == "dark" and t not in rows else t for t in mat]
        used = [t for t in ("dark", "deep", "mid", "light", "line", "ring", "halo") if t in mat or "colours" in how and t in rows or f.get("kind") == "solid" and t in rows]
        for t in used:
            if t not in rows:
                raise SystemExit(f"{name}: {figure} has the tone '{t}', but rows= says no colour for it")
        me = bpy.data.meshes.new(name)
        me.from_pydata(v, [], faces)
        for t in used:
            me.materials.append(self.material(rows[t]))
        me.polygons.foreach_set("material_index", [used.index(t) for t in mat])
        ob = bpy.data.objects.new(name, me)
        ob.location = (x, y, z)
        how = dict(how, figure=figure, high=float(high))
        if how.get("only"):
            self._only(name, how["only"])
        if how["goes"]:
            how["goes"] = self._way(how["goes"])
        for k, q in how.items():
            if q is not None:
                ob[k] = q
        self.built.objects.link(ob)

    def floor(self, x0, x1, top=0):
        """The ground of the room's grid from column x0 to x1, as a line for Part.ground: (x, height) from left to right, two points
        at one x where there is a ledge. Beyond the room it goes on level. top: look only from this row downwards."""
        d = json.load(open(f"{ROOT}/game/rooms/{self.name}_01.json"))
        grid, zero = d["grid"], d.get("ground", 17)
        wide, out = len(grid[0]), []
        for x in range(math.floor(x0), math.ceil(x1)):
            c = min(max(x, 0), wide - 1)
            row = next(y for y in range(top, len(grid)) if grid[y][c] == "#")
            a = b = zero - row
            s = grid[row - 1][c]
            if s in "><":
                i = j = c
                while i > 0 and grid[row - 1][i - 1] == s:
                    i -= 1
                while j < wide and grid[row - 1][j] == s:
                    j += 1
                at = lambda q: zero - row + ((q - i) if s == ">" else (j - q)) / (j - i)
                a, b = at(c), at(c + 1)
            for p in ((max(x, x0), a), (min(x + 1, x1), b)):
                if len(out) > 1 and abs((out[-1][1] - out[-2][1]) * (p[0] - out[-1][0]) - (p[1] - out[-1][1]) * (out[-1][0] - out[-2][0])) < 1e-6 and p[0] > out[-1][0] > out[-2][0]:
                    out.pop()
                if not out or out[-1] != p:
                    out.append(p)
        return out

    def doors(self, left, x, right):
        """The doors to the next rooms: heights of their floors, and where the right one is. The game puts a thick wall there; here it
        only throws its shadow into the room. Keep 3.5 cells of floor at every door free, nothing nearer to the viewer than 1.5
        within 2.3 cells of it, and go on building for some 6 cells beyond it."""
        g = GATE
        for name, at, z, when in (("shadow of the next room", x, right, 1), ("shadow of the next room, turned round", 0, left, 2)):
            if z is not None:
                with self.part(name, draw=0, when=when) as p:
                    p.box(at - g["half"], at + g["half"], -1.6, g["back"], z + g["high"], z + g["top"], "wall")
                    p.box(at - 3.4, at + 3.4, g["back"], 3.6, z, z + g["top"], "wall")

    def dry(self, x0, x1, height, deep0, deep1, leaks=0, edge=None):
        """A roof the rain knows of: from x0 to x1, how high, and how deep into the picture it covers.
        edge: two points (x, depth, height), the edge where the water runs off it. What can be stood on needs none, water runs off it anyway.
        leaks: so many drops find a way through, and boards and steel below it are wet all the same."""
        self.says["roofs"].append([x0, x1, height, deep0, deep1, leaks])
        if edge:
            self.says["edges"].append([list(q) for q in edge])

    def spout(self, p, x, y, z, way=1, mat="unit"):
        """A short pipe out of the edge of a floor, to the right (way 1) or to the left: here the rain runs off in a string. A place that has
        one gets no strings anywhere else, only drops, so that every string has a reason."""
        p.cyl((x - way * 0.1, y, z), (x + way * 0.34, y, z - 0.05), 0.1, mat, 12)
        self.says.setdefault("spouts", []).append([x + way * 0.27, y, z - 0.12])

    def mirror(self, x0, x1, z0, z1, deep=4.4, px=20, low=None):
        """What the wet floors reflect: this part of the wall behind them, which stands at the depth deep.
        low: a narrow floor shows only the feet of what stands behind it. Then all of the picture is pressed together to this height, as a painter would do it."""
        self.says["mirror"] = [x0, x1, z0, z1, px, deep] + ([float(low)] if low else [])

    def pool(self, x0, x1, height, deep, calm=None):
        """Open water between two banks, from x0 to x1, that runs into the picture for so many cells. In front of the banks it is as wide as
        the picture. It mirrors everything above it. Build nothing that shows its surface: the game draws it.
        calm: how much the mirror is torn into strokes, 1 as everywhere. Below 1 (0.3: a still night) an upright edge stays one gentle wave, and
        the water shows the ink lines, the small things and the light one can see through as well."""
        if calm is not None and calm < 1:
            self.says["calm"] = float(calm)
        self.says["pool"] = [x0, x1, height, deep]

    def over_water(self):
        """This place stands beside a room with open water: the water there shows it, all of it, its ink lines too. Build nothing under the water."""
        self.says["mirrored"] = 1

    def mist(self, y, low, top, row, much, x0=-120.0, x1=220.0, seed=1, cut=0.35, only=""):
        """A soft sheet of mist at the depth y, thick at its foot (height low) and gone at about top, in the colour of a row of the palette. much: how
        dense, 0 to 1. cut: how torn it is, 0 to 0.5. At x0 and x1 it fades. It drifts slowly. What stands behind it, lines too, is drawn before it."""
        self._air("mist", [x0, x1, y, low, top, much, seed, cut], row, only)

    def shine(self, x, y, z, r, row, much, only="", flat=1.0, when=0):
        """A soft round glow in the air, r cells wide to each side, in the middle as strong as much says (0 to 1)."""
        self._air("shine", [x, y, z, r, much, flat], row, only)
        if when:                                                  # 1: only in the room as it is drawn, 2: only in the one turned round
            self.says["air"][-1].append(when)

    def clouds(self, y, x0, x1, low, top, row, much=1.0, seed=1):
        """Long flat clouds that glide, on one sheet far away. Three rows of the palette, one after the other: thin pale ones, the brightest, dark ones."""
        self._air("clouds", [x0, x1, y, low, top, much, seed, 0.0], row, "")

    def _air(self, kind, size, row, only):
        if row not in self.palette["colours"]:
            raise SystemExit(f"{kind}: no colour called '{row}'")
        self.says.setdefault("air", []).append([kind, [float(q) for q in size], row, self._only(kind, only) if only else ""])

    def veils(self, *deep):
        """Sheets of mist one can see through (rows with eight digits) hang at these depths. Everything behind such a sheet is then drawn before
        it, its lines too, so the mist lies over them. Without this the lines of far things are drawn over all mist."""
        self.says["veils"] = [float(q) for q in deep]

    def clock(self, x, deep, height, r):
        """A clock face. The game draws its hands."""
        self.says["clock"] = [x, deep, height, r]

    def _finish(self, p):
        me = bpy.data.meshes.new(p.name)
        me.from_pydata(p.v, [(a, b) for a, b, _ in p.wires], p.f)
        keys = list(dict.fromkeys(p.mat))
        for k in keys:
            me.materials.append(self.material(k))
        if p.f:
            me.polygons.foreach_set("material_index", [keys.index(k) for k in p.mat])
            me.polygons.foreach_set("use_smooth", p.smooth)
        if p.wires:
            want = {(min(a, b), max(a, b)): w for a, b, w in p.wires}
            at = me.attributes.new("ink", "FLOAT", "EDGE")
            at.data.foreach_set("value", [want.get((min(e.vertices), max(e.vertices)), 0.0) for e in me.edges])
        ob = bpy.data.objects.new(p.name, me)
        for k, v in p.how.items():
            ob[k] = v
        self.built.objects.link(ob)

    def save(self):
        """The place as a file to work in: art/source/<name>.blend. art/place.sh reads that file, not the script."""
        from inkmat import save_for_editing
        for key in self.palette["colours"]:
            self.material(key)
        scene = bpy.context.scene
        scene["place"] = json.dumps(self.says)
        cam = bpy.data.objects.new("GAME CAMERA", bpy.data.cameras.new("GAME CAMERA"))      # what the player sees
        cam.data.sensor_fit, cam.data.angle = "VERTICAL", 2 * math.atan(6.5 / 16)
        cam.location, cam.rotation_euler = (11.6, -16, 4.4), (math.pi / 2, 0, 0)
        cam.data.clip_end = 400
        scene.collection.objects.link(cam)
        scene.camera = cam
        scene.render.resolution_x, scene.render.resolution_y = 1920, 1080
        view = bpy.context.view_layer
        view.active_layer_collection = view.layer_collection.children[self.mine.name]        # new objects go to MINE
        save_for_editing(self.file, NOTES.format(name=self.name, colours=len(self.palette["colours"])))


NOTES = """This is the place the game draws, as ordinary Blender geometry.

1 unit is 1 cell. x goes right, z goes up, y goes into the picture. The hero is 2.2 cells tall and runs along y = 0.
Move GAME CAMERA along x to see what the player sees.

BUILT   was made by art/blender/{name}.py. You can change it here.
MINE    is for your own models. Put them into this collection.

Any model works. Two kinds of material:
  - one of the {colours} colours of this place (wall, floor, frame, lamp ...): it changes with the hour exactly as painted
  - your own, with a Base Color: shadow tone, ink colour and the other hours are worked out from it

Custom properties of an object (Object Properties, Custom Properties). All are optional:
  fog    0 to 1: how far it sinks into the colour of the sky
  line   1 is a normal outline, 0 is none
  sun    0: indoors, no sun shadows on it
  cast   0: throws no shadow
  floor  1: its top is walked on, so feet are drawn over it. 2: you can jump up through it
  tuck   1: its left and right ends count as standing behind the hero, as floors do. For walls that floors run up to
  draw   0: nobody sees it, only its shadow
  only   water: it is only seen in open water. air: everywhere but there
  cover  1: it hides a secret place, and goes away while she is in there
  reads  1: a sign with writing, which stays readable when the place is turned the other way round
  when   1: not there when the place is turned round. 2: only there then
  turn   four numbers, x, depth, height, speed: it goes round that point like a wheel, speed in degrees a second
         three more, to the right, up, seconds: it rides that far and back again, over and over; -1, -2 for the seconds: it is lift 0, 1 of the room
         and two more, rest, start: it goes that way only once, is gone for so many seconds and comes again

An object with the property "figure" is a drawing from art/source/holo. Its faces are only here to be seen: move it and scale it as you like.
  high     its height in cells, before you scaled it
  colours  a word such as coral: it is light one can see through, in the rows coral_deep, coral_mid, coral_light, coral_line, coral_ring, coral_halo
  front    1: it passes in front of the hero, faintly
  deep mid light line   instead of colours: the rows of a drawing in flat paint
  goes     to the right, up, seconds, rest, start. fog and reads as above

What the hero can stand on is not decided here but in the grid of game/rooms/{name}_01.json.

When you are done, save this file and run:   art/place.sh {name}
"""
