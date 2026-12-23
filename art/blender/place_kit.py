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
        front: material of the end you see first (xz: towards the viewer, yz: right, xy: top). sides: material per outline edge."""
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

    def slab(self, outline, z, h, top="floor", side="edge", lip="lip", bevel=None, foot=None):
        """A concrete platform with a pale worn rim: outline in x and y, its walking surface at height z."""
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
            self.face((B[i], B[j], C[j], C[i]), lip)
        self.face(C, top)
        self.face(A[::-1], foot or side)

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

    def part(self, name, fog=0.0, line=1.0, sun=1, cast=1, floor=0, draw=1, reads=0, when=0, turn=None):
        """fog: 0 to 1, how far it sinks into the sky colour. line: weight of its outlines. sun=0: indoors, lit from above.
        cast=0: throws no shadow. floor=1: its top is walked on, so feet are drawn over it.
        floor=2: you can jump up through it, so all of it is drawn behind the hero.
        draw=0: nobody sees it, only its shadow.
        reads=1: one sign with writing. It stays readable when the place is turned the other way round.
        when=1: not there when it is turned round. when=2: only there then.
        turn=(x, depth, height, speed): it goes round that point like a wheel seen from the front, speed in degrees a second."""
        how = dict(fog=fog, line=line, sun=sun, cast=cast, floor=floor, draw=draw, reads=reads, when=when)
        if turn:
            how.update(turn=[float(q) for q in turn], cast=0, sun=0)
        return Part(self, name, **how)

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

    def mirror(self, x0, x1, z0, z1, deep=4.4, px=20):
        """What the wet floors reflect: this part of the wall behind them, which stands at the depth deep."""
        self.says["mirror"] = [x0, x1, z0, z1, px, deep]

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
  draw   0: nobody sees it, only its shadow
  reads  1: a sign with writing, which stays readable when the place is turned the other way round
  when   1: not there when the place is turned round. 2: only there then
  turn   four numbers, x, depth, height, speed: it goes round that point like a wheel, speed in degrees a second

What the hero can stand on is not decided here but in the grid of game/rooms/{name}_01.json.

When you are done, save this file and run:   art/place.sh {name}
"""
