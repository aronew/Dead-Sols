"""Draws the two carps of the container yard, as light and as cut paper: art/source/holo/stacks_koi_a.json and stacks_koi_b.json.
python3 art/blender/stacks_koi.py

Beside each of them stands a small one, stacks_koi_a_small.json: the same carp with fewer rays and scales, for paper in a lamp, where it is no longer than a hand.

A carp seen from above. Everything hangs on its back line: s runs from the snout (0) to the root of the tail (1), d to the side in shares of
its length, to the left as the fish swims. Shapes are laid over each other from the lowest to the uppermost; at the end each one is cut out of
those below it, so nothing lies double. Only the thin lines lie on top of the tones and cut nothing: that saves half of all corners."""
import json
import math
import os
import random
import sys

sys.path = [p for p in sys.path if os.path.abspath(p or ".") != os.path.dirname(os.path.abspath(__file__))]      # a file beside this one has the name of a part of Python
import numpy as np
import shapely
from shapely.geometry import LineString, MultiPolygon, Point, Polygon

HOLO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "art/source/holo")
HALF = [(0, 0.0), (0.012, 0.020), (0.03, 0.034), (0.07, 0.051), (0.13, 0.066), (0.20, 0.080), (0.30, 0.0905), (0.42, 0.090), (0.55, 0.077), (0.70, 0.053), (0.84, 0.033), (0.95, 0.024), (1.0, 0.023)]


def smooth(pts, n=12, closed=False):
    """A soft curve through points."""
    p = [np.array(q, float) for q in pts]
    out = []
    m = len(p)
    for i in range(m if closed else m - 1):
        a, b, c, d = (p[(i + k) % m] for k in (-1, 0, 1, 2)) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, m - 1)])
        for j in range(n):
            t = j / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


class Fish:
    def __init__(self, bow, seed, small=False):
        """bow: how the back line turns, (s, degrees), beyond 1 for the tail. small: drawn for a small size, with fewer lines."""
        self.small = small
        self.r = random.Random(seed)
        s = np.linspace(0, 1.75, 701)
        a = np.radians(np.interp(s, *zip(*bow)))
        k = np.ones(25) / 25
        a = np.convolve(np.pad(a, 12, mode="edge"), k, "valid")
        d = s[1] - s[0]
        x = np.concatenate([[0], np.cumsum(np.cos(a[:-1]) * d)])
        z = np.concatenate([[0], np.cumsum(np.sin(a[:-1]) * d)])
        self.s, self.a, self.xz = s, a, np.stack([x, z], 1)
        self.layers = []

    def at(self, s, d=0.0):
        s = np.clip(np.asarray(s, float), -0.05, 1.75)
        x, z, a = (np.interp(s, self.s, q) for q in (self.xz[:, 0], self.xz[:, 1], self.a))
        over = np.minimum(s, 0)
        return np.stack([x + over - np.sin(a) * d, z + np.cos(a) * d], -1)

    def half(self, s):
        return np.interp(s, *zip(*HALF))

    def lay(self, tone, shape):
        if not isinstance(shape, shapely.Geometry):
            shape = Polygon(shape)
        if not shape.is_valid:
            shape = shape.buffer(0)
        self.layers.append((tone, shape))

    def stroke(self, tone, pts, w, taper=True, inside=None):
        """A line of the brush: thin at both ends."""
        p = np.array(pts, float)
        t = np.gradient(p, axis=0)
        t /= np.hypot(*t.T)[:, None] + 1e-12
        n = np.stack([-t[:, 1], t[:, 0]], 1)
        u = np.linspace(0, 1, len(p))
        k = w / 2 * (np.sin(np.pi * np.clip(u, 0.02, 0.98)) ** 0.5 if taper is True else np.interp(u, *zip(*taper)) if taper else np.ones(len(p)))
        q = Polygon(np.concatenate([p + n * k[:, None], (p - n * k[:, None])[::-1]]))
        q = q if q.is_valid else q.buffer(0)
        self.lay(tone, q.intersection(inside) if inside is not None else q)

    # ------------------------------------------------------------ the parts, from the lowest to the uppermost
    def fan(self, root, way, spread, long, rays, seed, base="deep", web="mid", edge="light", wave=0.05, curl=0.0, w=0.0042, narrow=0.35, comb=0.05):
        """A fin: rays that spread from a root, skin between them, a bright torn hem. way: degrees, curl: how much the rays bend."""
        r = random.Random(seed)
        root = np.array(root, float)
        if self.small:
            rays, w = (4 if rays > 4 else 2), w * 2.0
        def ray(u, l):                                              # u 0 to 1 over the fan, l 0 to 1 along the ray
            a = math.radians(way + (u - 0.5) * spread)
            full = long * (1 - 0.35 * abs(2 * u - 1) ** 1.8) * (1 + wave * math.sin(u * 9.0 + seed))
            b = a + math.radians(curl) * l * l + math.radians(5) * l * math.sin(l * 4.0 + u * 5 + seed)
            side = np.array([-math.sin(a), math.cos(a)]) * (u - 0.5) * narrow * long * 0.5
            return root + side * (1 - 0.6 * l) + np.array([math.cos(b), math.sin(b)]) * full * l
        us, ls = np.linspace(0, 1, rays * 6 + 1), np.linspace(0, 1, 12)
        tooth = lambda u: 1 - comb * (0.5 + 0.5 * math.cos(u * rays * 2 * math.pi)) ** 1.5
        def skin(k, u0, u1):                                        # laid together from narrow strips, so it stays whole however much it curls
            v = [u for u in us if u0 <= u <= u1]
            strips = [Polygon([ray(p, l * k * tooth(p)) for l in ls] + [ray(q, l * k * tooth(q)) for l in ls[::-1]]).buffer(1e-4) for p, q in zip(v, v[1:])]
            return shapely.union_all(strips).buffer(-1e-4)
        whole, inner = skin(1.0, 0, 1), skin(0.925, 0.02, 0.98)
        left, right = [ray(0, l * (1 - comb)) for l in ls], [ray(1, l * (1 - comb)) for l in ls]
        self.lay(edge, whole)
        self.lay(base, inner)
        for i in range(rays):                                       # every second strip of skin catches the light
            a, b = (i + 0.16) / rays, (i + 0.62) / rays
            k0, k1 = r.uniform(0.0, 0.2), r.uniform(0.70, 0.90)
            q = [ray(a, l) for l in np.linspace(k0, k1, 9)] + [ray(b, l) for l in np.linspace(k1 * r.uniform(0.80, 0.98), k0, 9)]
            self.lay(web, Polygon(q).buffer(0).intersection(inner))
        for i in range(1, rays):
            u = i / rays
            self.stroke("line", [ray(u, l) for l in np.linspace(0.05, r.uniform(0.62, 0.92), 12)], w, taper=[(0, 1), (0.6, 0.7), (1, 0.15)])
        self.stroke("line", left[1:], w * 1.25, taper=[(0, 1), (1, 0.4)])
        self.stroke("line", right[1:], w * 1.25, taper=[(0, 1), (1, 0.4)])

    def veil(self, lobes, w=0.0045):
        """The long tail: ribbons that go on along the back line and open out. lobes: (side at the root, side at the end, half as wide, long, seed)."""
        for d0, d1, wide, long, seed in lobes[:3] if self.small else lobes:
            r = random.Random(seed)
            t = np.linspace(0, 1, 40)
            mid = d0 + (d1 - d0) * t ** 1.35 + 0.018 * np.sin(t * 7 + seed) * t
            k = (wide * np.sin(np.pi * np.clip(0.06 + t * 0.80, 0, 1)) ** 0.75 * (0.55 + 0.75 * t) + 0.004) * np.sqrt(np.clip(1 - t ** 5, 0, 1)) + 0.0004
            edge = 1 + 0.10 * np.sin(t * 16 + seed) * t
            c = lambda f: self.at(0.955 + t * long, mid + f * k * edge)
            whole = Polygon(np.concatenate([c(1), c(-1)[::-1]])).buffer(0)
            self.lay("light", whole)
            inner = Polygon(np.concatenate([c(0.88)[:-1], c(-0.88)[:-1][::-1]])).buffer(0).intersection(whole)
            self.lay("deep", inner)
            for f in (0.0,) if self.small else (-0.56, 0.02, 0.58):
                g, h = (f - 0.34, f + 0.34) if self.small else (f - 0.15, f + 0.15)
                e = r.randint(28, 37)
                b = r.randint(1, 6)
                self.lay("mid", Polygon(np.concatenate([c(g)[b:e], c(h)[b:e - 3][::-1]])).buffer(0).intersection(inner))
            for f in () if self.small else (-0.27, 0.30):
                self.stroke("line", c(f)[2:r.randint(26, 36)], w, taper=[(0, 1), (0.6, 0.7), (1, 0.1)])
            self.stroke("line", c(1)[:36], w * 1.2, taper=[(0, 1), (1, 0.3)])
            self.stroke("line", c(-1)[:36], w * 1.2, taper=[(0, 1), (1, 0.3)])

    def body(self, light, patches):
        """light: 1 when the light falls on the left side, -1 on the right one. patches: outlines in s and d as shares of the half width."""
        s = np.concatenate([np.linspace(0, 0.1, 16), np.linspace(0.1, 1.0, 46)[1:]])
        k = self.half(s)
        B = Polygon(np.concatenate([self.at(s, k), self.at(s, -k)[::-1]])).buffer(0)
        self.B = B
        self.lay("mid", B)
        shade = Polygon(np.concatenate([self.at(s, -light * k * 1.05), self.at(s, -light * k * (0.40 + 0.10 * np.sin(s * 9)))[::-1]])).buffer(0).intersection(B)
        self.lay("deep", shade)
        for q in patches:
            c = smooth(q, 7, closed=True)
            self.lay("light", Polygon(self.at(c[:, 0], c[:, 1] * self.half(c[:, 0]))).buffer(0).intersection(B.buffer(-0.004)))
        # scales: rows of small bows, only where the back is broad, open towards the tail
        for i, a in enumerate((0.27, 0.36, 0.45, 0.54) if self.small else np.arange(0.265, 0.90, 0.040)):
            n = 2 if self.small else 4 if a < 0.66 else 3 if a < 0.80 else 2
            for j in range(-n, n):
                d = (j + (0.5 if i % 2 else 1.0)) / n
                if abs(d) > 0.93 or abs(d) < 0.09:
                    continue
                h = self.half(a) / n * 0.50
                f = np.array((-1, -0.45, 0.45, 1) if self.small else (-1, -0.62, 0, 0.62, 1))
                bow = lambda w: self.at(a + 0.024 * (1 - f * f) * (1.6 if self.small else 1) + w, d * self.half(a) + f * h)
                self.lay("line", Polygon(np.concatenate([bow(0), bow(0.0070 if self.small else 0.0036)[-2:0:-1]])))
        # the back fin lies along the middle, a little to one side
        u = np.linspace(0, 1, 26)
        r0 = 0.36 + 0.36 * u
        top = light * 0.052 * np.sin(np.pi * np.clip(u * 0.97 + 0.02, 0, 1)) ** 0.7 * (1 + 0.10 * np.cos(u * 40))
        lean = Polygon(np.concatenate([self.at(r0, -light * 0.004 * np.ones(26)), self.at(r0 + 0.045 * u, top)[::-1]])).buffer(0)
        self.lay("light", lean)
        for v in () if self.small else np.linspace(0.08, 0.92, 9):
            a, b = 0.36 + 0.36 * v, 0.36 + 0.36 * v + 0.045 * v
            self.stroke("line", self.at(np.linspace(a, b, 5), np.linspace(0, 0.86, 5) * np.interp(v, u, top)), 0.0034, taper=[(0, 1), (1, 0.2)])
        self.stroke("line", self.at(np.linspace(0.20, 0.99, 50), -light * 0.004), 0.0055, taper=[(0, 0.2), (0.2, 1), (0.8, 1), (1, 0.3)])
        # the head: gill covers, eyes, nostrils, barbels
        for q in (1, -1):
            f = np.linspace(0, 1, 14)
            self.stroke("line", self.at(0.215 - 0.075 * f ** 2.2, q * self.half(0.2) * (0.16 + 0.82 * f)), 0.0062)
            if self.small:
                self.lay("line", Point(self.at(0.074, q * 0.040)).buffer(0.014, 2))
                continue
            self.stroke("line", self.at(0.178 - 0.060 * f ** 2.0, q * self.half(0.17) * (0.34 + 0.60 * f)), 0.0036)
            e = self.at(0.074, q * 0.0415)
            self.lay("line", Point(e).buffer(0.0120, 10)); self.lay("deep", Point(e).buffer(0.0078, 10)); self.lay("line", Point(self.at(0.071, q * 0.0425)).buffer(0.0026, 6))
            self.lay("line", Point(self.at(0.030, q * 0.013)).buffer(0.0030, 6))
        self.stroke("line", self.at(np.linspace(0.05, 0.19, 12), 0.0 * np.ones(12)), 0.0030)
        self.stroke("line", np.concatenate([self.at(s[::-1], -k[::-1]), self.at(s[1:], k[1:])]), 0.0062, taper=False)

    def whisker(self, q, long, turn):
        t = np.linspace(0, 1, 18)
        self.stroke("line", self.at(0.026 - long * 0.9 * t * (1 - 0.25 * t), q * (0.026 + long * np.sin(t * turn) * 0.62)), 0.0052, taper=[(0, 1), (1, 0.15)])

    # ------------------------------------------------------------ into the file
    def save(self, name, about, bends, circles):
        order = ["deep", "mid", "light"]
        out, above, lines = {t: [] for t in order}, Polygon(), []
        fine, thin = (0.0185, 0.0052) if self.small else (0.0092, 0.0023)      # how far a border and a line may be made simpler
        for tone, shape in reversed(self.layers):
            shape = shapely.make_valid(shape).buffer(0)
            if tone == "line":
                lines.append(shape.simplify(thin).difference(above, grid_size=1e-6))
                continue
            out[tone].append(shape.difference(above, grid_size=1e-6)); above = shapely.union_all([above, shape], grid_size=1e-6)
        over = shapely.union_all(lines, grid_size=1e-6).simplify(thin * 0.6)
        x0, z0, x1, z1 = shapely.union_all([above, over]).bounds
        high, mid = z1 - z0, (x0 + x1) / 2
        put = lambda p: np.stack([(p[:, 0] - mid) / high, (p[:, 1] - z0) / high], 1)
        # one net for all tones: every border is made simpler once, so that neighbours still meet
        areas = lambda g: MultiPolygon([q for q in shapely.get_parts(g) if q.geom_type == "Polygon" and q.area > 0])
        tones = {t: areas(shapely.union_all(v, grid_size=1e-6)) for t, v in out.items()}
        cover = shapely.coverage_simplify(np.array([tones[t] for t in order]), fine)
        done, n = {}, 0
        for t, g in [*zip(order, cover), ("line", over)]:
            done[t] = []
            for q in getattr(g, "geoms", [g]):
                if q.geom_type != "Polygon" or q.area < (6e-6 if t == "line" else 2e-5):
                    continue
                rings = [q.exterior] + [h for h in q.interiors if Polygon(h).area > (2e-5 if t == "line" else 5e-7)]
                rings = [put(np.array(h.coords)[:-1]) for h in rings]
                n += sum(map(len, rings))
                done[t].append([[[round(float(v), 5) for v in p] for p in h] for h in rings])
        to = lambda s, d=0.0: put(self.at(s, d)[None])[0]
        fix = []
        for what, at, way, long, deg, sec, late in bends[:2] if self.small else bends:
            a, w = to(*at), to(*way) - to(*at)
            fix.append(dict(what=what, at=[round(float(v), 4) for v in a], way=[round(float(v), 3) for v in w / np.hypot(*w)], long=round(long / high, 4), degrees=deg, seconds=sec, late=late))
        wide = (x1 - x0) / high
        d = dict(about=about, kind="flat", tones=done, bends=fix, rings=circles, foot=0.0)
        json.dump(d, open(f"{HOLO}/{name}.json", "w"), separators=(",", ":"))
        print(f"{name}: {n} points, {wide:.2f} times as wide as high, body {1 / high:.3f} of its height long")


ABOUT = "One of the two carps of light over the container yard, seen from above. Drawn by art/blender/stacks_koi.py. The small one of paper in the lamp of the crane driver comes from the same file, so both sway alike"


def swims(f, lobes, light, patches):
    """What both have alike: every fin stands off the back line by the same angle, however that line turns."""
    root = lambda s, q: f.at(s, q * f.half(s) * 0.86)
    way = lambda s: math.degrees(float(np.interp(s, f.s, f.a)))
    f.veil(lobes)
    a, b = way(0.60), way(0.235)
    f.fan(root(0.60, 1), a + 75, 46, 0.17, 3, 4, curl=-32); f.fan(root(0.60, -1), a - 76, 46, 0.17, 3, 6, curl=26)
    f.fan(root(0.235, 1), b + 76, 74, 0.355, 7, 1, curl=-48); f.fan(root(0.235, -1), b - 82, 74, 0.355, 7, 7, curl=44)
    f.body(light, patches)
    f.whisker(1, 0.10, 2.3); f.whisker(-1, 0.105, 2.2)


def a(small=False):
    """The coral one: it swims up, round something that lies to its right. Its tail swings out behind it."""
    # s runs from the snout to the tail, so a line that starts downwards swims upwards
    f = Fish([(0, -128), (0.25, -118), (0.55, -96), (0.85, -66), (1.1, -50), (1.4, -62), (1.75, -96)], 3, small)
    swims(f, [(0.012, 0.225, 0.048, 0.60, 2), (-0.012, -0.235, 0.050, 0.66, 5), (0.006, 0.105, 0.040, 0.47, 8), (-0.006, -0.10, 0.041, 0.50, 11), (0.0, 0.0, 0.030, 0.36, 14)], 1,
          [[(0.035, 0.2), (0.09, 0.62), (0.15, 0.45), (0.17, -0.1), (0.12, -0.55), (0.05, -0.3)],
           [(0.25, 0.9), (0.33, 1.1), (0.45, 0.95), (0.47, 0.3), (0.40, -0.2), (0.43, -0.7), (0.33, -0.95), (0.27, -0.35), (0.24, 0.3)],
           [(0.57, 0.95), (0.67, 1.1), (0.73, 0.4), (0.69, -0.5), (0.61, -0.75), (0.585, 0.0)], [(0.82, 1.1), (0.92, 1.1), (0.93, -0.3), (0.86, -0.9), (0.83, 0.1)]])
    f.save("stacks_koi_a" + "_small" * small, ABOUT, [("back half of the body", (0.30, 0), (1.0, 0), 0.55, 7, 9, 0.0), ("tail", (0.88, 0), (1.35, 0), 0.45, 15, 9, -0.20),
                                                      ("upper breast fin", (0.235, 0.075), (0.30, 0.40), 0.20, 13, 9, -0.35)],
           [dict(z=0.80, wide=1.10, flat=0.12, tilt=-5), dict(z=0.24, wide=0.94, flat=0.13, tilt=-9)])


def b(small=False):
    """The cyan one: it dives, round the same thing from the other side."""
    f = Fish([(0, 48), (0.25, 60), (0.55, 84), (0.85, 114), (1.1, 130), (1.4, 116), (1.75, 82)], 8, small)
    swims(f, [(0.012, 0.235, 0.050, 0.64, 3), (-0.012, -0.215, 0.047, 0.58, 6), (0.006, 0.10, 0.041, 0.50, 9), (-0.006, -0.105, 0.040, 0.46, 12), (0.0, 0.0, 0.030, 0.37, 15)], -1,
          [[(0.03, -0.1), (0.10, 0.55), (0.18, 0.7), (0.21, 0.0), (0.16, -0.6), (0.08, -0.5)],
           [(0.30, 1.0), (0.42, 1.1), (0.53, 0.9), (0.50, 0.1), (0.55, -0.6), (0.43, -1.05), (0.34, -0.6), (0.35, 0.2)],
           [(0.66, 1.0), (0.78, 1.1), (0.80, 0.0), (0.75, -1.0), (0.68, -0.6), (0.69, 0.3)], [(0.90, 1.1), (0.97, 1.1), (0.97, -1.0), (0.91, -0.6)]])
    f.save("stacks_koi_b" + "_small" * small, ABOUT, [("back half of the body", (0.30, 0), (1.0, 0), 0.55, 7, 9, 0.5), ("tail", (0.88, 0), (1.35, 0), 0.45, 15, 9, 0.30),
                                                      ("upper breast fin", (0.235, -0.075), (0.30, -0.40), 0.20, 13, 9, 0.15)],
           [dict(z=0.78, wide=1.06, flat=0.12, tilt=5), dict(z=0.20, wide=0.96, flat=0.13, tilt=9)])


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def whole_pieces(g, least):
    """Areas without holes: an area with a hole is cut in two along an upright line through the hole, until none is left."""
    from shapely.geometry import box
    out, todo = [], [q for q in getattr(g, "geoms", [g])]
    while todo:
        q = todo.pop()
        if q.geom_type != "Polygon":
            todo += [k for k in getattr(q, "geoms", []) if k.geom_type == "Polygon"]
        elif q.area > least:
            holes = [h for h in q.interiors if Polygon(h).area > least * 0.5]
            if not holes:
                out.append([[round(v, 4) for v in p] for p in list(q.exterior.coords)[:-1]])
                continue
            x, (x0, z0, x1, z1) = Polygon(holes[0]).centroid.x, q.bounds
            todo += [q.intersection(box(x0 - 1, z0 - 1, x, z1 + 1)), q.intersection(box(x, z0 - 1, x1 + 1, z1 + 1))]
    return out


def shapes():
    """Both carps as painted areas for art/blender/stacks_things.py, 1 high: the tones of the small drawing with its rays, scales, eyes and barbels. They
    become light on a wall, paper on a string, a pattern on a sheet. whole: the bare outline, for what lies under them."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    out = {}
    for key in "ab":
        d = json.load(open(f"{ROOT}/art/source/holo/stacks_koi_{key}_small.json"))["tones"]
        get = lambda t: unary_union([Polygon(q[0], q[1:]).buffer(0) for q in d.get(t, [])])
        bare = unary_union([get(t) for t in ("deep", "mid", "light")]).buffer(0.006).buffer(-0.006).simplify(0.005)
        out[key] = dict(whole=whole_pieces(Polygon(max(getattr(bare, "geoms", [bare]), key=lambda q: q.area).exterior), 0.002),
                        **{t: whole_pieces(get(t), 0.00006 if t == "line" else 0.00025) for t in ("mid", "light", "line")})
    # and the woman under her umbrella from the promenade of the district: on a roof over there she stands still, so she need not be a figure that moves
    d = json.load(open(f"{ROOT}/art/source/holo/umbrella_woman_waits.json")); d = (d["poses"][0] if "poses" in d else d)["tones"]
    get = lambda t, up: unary_union([q for q in (Polygon(r[0], r[1:]).buffer(0) for r in d.get(t, [])) if (q.bounds[3] > 0.85) == up]).simplify(0.0025)
    bare = unary_union([unary_union([Polygon(r[0], r[1:]).buffer(0) for r in d[t]]) for t in d]).buffer(0.003).buffer(-0.003).simplify(0.0025)
    out["watcher"] = dict(whole=whole_pieces(bare, 0.0002), umb=whole_pieces(get("mid", True), 0.0002), umb_b=whole_pieces(get("deep", True), 0.0002), mid=whole_pieces(get("mid", False), 0.0001),
                          light=whole_pieces(get("light", False), 0.00005), line=whole_pieces(get("line", False), 0.00004) + whole_pieces(get("line", True), 0.00004))
    json.dump(out, open(f"{ROOT}/art/source/stacks_carps.json", "w"), separators=(",", ":"))
    print({k: {t: (len(v), sum(map(len, v))) for t, v in one.items()} for k, one in out.items()})


if __name__ == "__main__":
    for size in (False, True):
        a(size)
        b(size)
    shapes()
