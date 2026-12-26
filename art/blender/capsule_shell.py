"""A round shell with things drawn on it: bands, stripes, slots, panel lines, light and shadow. capsule.py makes the teleporter with it.

The drawing is flat and is then bent round the shell. A place on it is (a, z): a is the way round in degrees, 0 the middle of the front,
90 the side, 180 the back; z is the height. A shell has two halves, s = 1 is the right one and s = -1 the left one, its mirror image.
Lines are best drawn with points at every STEP degrees: then all of them share their points, and nothing wavers.
"""
import bisect
import math

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, intersect_line_line_2d

STEP = 6.0
NONE = 0.0005                                                            # the weight of a line nobody sees
NEAR = 0.012                                                             # points closer to each other than this become one
CRUMB = 0.0004                                                           # art/ink leaves out faces smaller than this, and there would be holes
VIEWS = [Vector((math.tan(math.radians(h)), -1.0, math.tan(math.radians(v)))).normalized() for h in (-38, -19, 0, 19, 38) for v in (-26, -13, 0, 13, 26)]
K = 0.8 * math.pi / 180


class Shell:
    def __init__(self, wide, deep, low, high, foot, head):
        """wide, deep: half of it. foot, head: (how high the rounding of that end is, how full: 2 is an ellipse, more is fuller)."""
        self.A, self.B, self.low, self.high, self.foot, self.head = wide, deep, low, high, foot, head
        z = [low + foot[0] * (1 - math.cos(math.pi / 2 * i / 60)) for i in range(61)] + [high - head[0] * math.cos(math.pi / 2 * i / 60) for i in range(61)]
        self.z, self.v = z, [0.0]
        for p, q in zip(z, z[1:]):
            self.v.append(self.v[-1] + math.hypot(q - p, wide * (self.f(q) - self.f(p))))
        self.straight = (low + foot[0], high - head[0])                  # between these heights its sides are upright

    def f(self, z):
        """How much of its width is left at that height, 0 to 1."""
        for t, (h, n) in ((self.low + self.foot[0] - z, self.foot), (z - self.high + self.head[0], self.head)):
            if t > 0:
                return max(0.0, 1 - min(1.0, t / h) ** n) ** (1 / n)
        return 1.0

    def reach(self, x):
        """The lowest and the highest place where it is still x wide."""
        return [end + way * h * (1 - max(0.0, 1 - (x / self.A) ** n) ** (1 / n)) for end, (h, n), way in ((self.low, self.foot, 1), (self.high, self.head, -1))]

    def at(self, a, z, s=1, inside=0.0):
        """The point in the room. inside: so far under the surface."""
        r, f = math.radians(a), self.f(z)
        p = Vector((s * self.A * f * math.sin(r), -self.B * f * math.cos(r), z))
        return p - self.out(a, z, s) * inside if inside else p

    def out(self, a, z, s=1):
        """Which way it faces there."""
        r, e = math.radians(a), 1e-4
        lo, hi = max(self.low + 1e-6, z - e), min(self.high - 1e-6, z + e)
        return Vector((s * math.sin(r) / self.A, -math.cos(r) / self.B, -(self.f(hi) - self.f(lo)) / (hi - lo))).normalized()

    def side(self, x, z):
        """The way round to where it is x beside the middle: for lines that run straight up."""
        f = self.A * self.f(z)
        return math.degrees(math.asin(min(1.0, x / f))) if f > 1e-6 else 90.0

    def wide(self, a, z):
        return self.A * self.f(z) * math.sin(math.radians(a))

    # ------------------------------------------------------------------ lines for the drawing
    def way(self, z):
        """The way from the lower end up along the surface."""
        i = min(max(bisect.bisect_right(self.z, z) - 1, 0), len(self.z) - 2)
        a, b = self.z[i], self.z[i + 1]
        return self.v[i] + (self.v[i + 1] - self.v[i]) * ((z - a) / (b - a) if b > a else 0.0)

    def height(self, v):
        i = min(max(bisect.bisect_right(self.v, v) - 1, 0), len(self.v) - 2)
        a, b = self.v[i], self.v[i + 1]
        return self.z[i] + (self.z[i + 1] - self.z[i]) * ((v - a) / (b - a) if b > a else 0.0)

    def heights(self, z0, z1, step=0.09):
        """Heights from z0 to z1, evenly along the surface where it is round, and nothing between where it is straight."""
        a, b = self.straight
        out = [z0]
        for u, v in ((z0, min(a, z1)), (max(b, z0), z1)):
            if v > u:
                n = max(1, round((self.way(v) - self.way(u)) / step))
                out += [self.height(self.way(u) + (self.way(v) - self.way(u)) * i / n) for i in range(n + 1)]
        out.append(z1)
        return [z for i, z in enumerate(out) if i == 0 or z - out[i - 1] > 1e-5]

    def upright(self, x, z0, z1, back=False, tips=False, step=0.09):
        """A line that runs straight up, x beside the middle. tips: on to the ends of the shell, where it meets the one that comes up the back."""
        zs = self.heights(z0, z1, step)
        if tips:
            more = []
            for i, z in enumerate((z0, z1)):
                a = self.side(x, z)
                n = max(1, round((90 - a) / 16))
                more.append([self.reach(x / math.sin(math.radians(a + (90 - a) * k / n)))[i] for k in range(1, n + 1)])
            zs = more[0][::-1] + zs + more[1]
        return [(180 - self.side(x, z) if back else self.side(x, z), z) for z in zs]

    @staticmethod
    def level(z, a0, a1, step=STEP):
        """A level line, with a point at every step."""
        lo, hi = min(a0, a1), max(a0, a1)
        mid = [step * i for i in range(math.ceil(lo / step + 0.2), math.floor(hi / step - 0.2) + 1)]
        run = [(a, z) for a in (lo, *mid, hi)]
        return run if a0 < a1 else run[::-1]

    # ------------------------------------------------------------------ light and shadow
    def lit(self, a, z, s, sun):
        """Above 0: in the light. sun: (from which side, how high, how far round the light reaches), in degrees."""
        n, (side, up, reach) = self.out(a, z, s), sun
        u, w, c = math.radians(side), math.radians(up), math.cos(math.radians(reach))
        return math.hypot(n.x, n.y) * (math.cos(s * math.radians(a) - u) - c) * math.cos(w) + n.z * math.sin(w)

    def edge_of_light(self, s, sun, beside=0.0, marks=(), step=0.07):
        """Where light and shadow meet: one line, from the front below round to the side, up there, and on over the head to the back.
        beside: it begins and ends so far beside the middle. marks: heights at which it has to have a point, because a line crosses it there."""
        (z0, z1), (side, _, reach) = self.straight, sun
        up = (side + reach) * s if s > 0 else reach - side                                       # so far round it is upright
        run = []
        for a0, a1, lo, hi in ((0.0, up, self.low + 1e-3, z0), (up, 180.0, z1, self.high - 1e-3)):
            for i in range(241):
                a = a0 + (a1 - a0) * i / 240
                u, v = lo, hi
                if self.lit(a, u, s, sun) > 0 or self.lit(a, v, s, sun) < 0:
                    u, v = (hi, hi) if lo < z0 - 1e-6 else (lo, lo)
                for _ in range(40):
                    m = (u + v) / 2
                    u, v = (u, m) if self.lit(a, m, s, sun) > 0 else (m, v)
                run.append((a, u))
        out = []
        for p, q in zip(run, run[1:]):                                       # only so far as it is beside the middle, and with a point at every mark
            x, y = self.wide(*p), self.wide(*q)
            cuts = [(beside - x) / (y - x)] if (x - beside) * (y - beside) < 0 else []
            cuts += [(z - p[1]) / (q[1] - p[1]) for z in marks if (p[1] - z) * (q[1] - z) < 0]
            row = [p, *[(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for t in sorted(cuts)], q]
            row[1:-1] = [(round(a / STEP) * STEP if any(abs(z - m) < 1e-9 for m in marks) and abs(a / STEP - round(a / STEP)) < 0.27 else a, z) for a, z in row[1:-1]]
            for k, r in enumerate(row[:-1]):
                if self.wide(*r) > beside - 1e-6:
                    out.append((r, 0 < k < len(row) - 1 or abs(r[1] - z0) + abs(r[0] - up) < 1e-6 or abs(r[1] - z1) + abs(r[0] - up) < 1e-6))
        # thin it out: a point every step, but the fixed ones stay
        pts = [out[0][0]]
        fixed = [i for i, (_, f) in enumerate(out) if f] + [len(out) - 1]
        at = 0
        for i in fixed:
            seg = [q for q, _ in out[at:i + 1]]
            way = [0.0]
            for p, q in zip(seg, seg[1:]):
                way.append(way[-1] + (self.at(*p) - self.at(*q)).length)
            n = max(1, round(way[-1] / step))
            if abs(seg[0][0] - seg[-1][0]) < 1e-6:                            # the upright part
                n = 1
            if way[-1] < 0.02:
                at = i
                continue
            for k in range(1, n + 1):
                j = min(bisect.bisect_left(way, way[-1] * k / n), len(seg) - 1)
                pts.append(seg[j])
            at = i
        return pts

    # ------------------------------------------------------------------ the drawing becomes a shell
    def weave(self, p, s, lines, paint, a0, a1, z0, z1, inside=0.0, hollow=False, columns=(54.0, 132.0), fill=0.085):
        """lines: [(points, weight)]; weight 0: two colours meet there, but no line is drawn. paint(a, z): the material there, or None where
        nothing is. z0, z1: where it is so flat that no more points are needed. hollow: seen from inside. columns: where its outline can be.
        fill: how far apart the points are that make it round. Gives back where on the drawing each point lies: {index: (a, z)}."""
        flat = lambda a, z: Vector((a * K, self.way(z)))
        back = lambda q: (min(max(q.x / K, 0.0), 180.0), self.height(q.y))
        room = lambda q: self.at(*back(q), 1, inside)
        V, X, E = [], [], {}

        def point(q):
            x = room(q)
            for i, y in enumerate(X):
                if (x - y).length_squared < NEAR ** 2 and abs(V[i].x - q.x) < 0.5:
                    return i
            V.append(q); X.append(x)
            return len(V) - 1

        def edge(i, j, w):
            if i != j:
                e = (min(i, j), max(i, j))
                E[e] = max(E.get(e, 0), w)

        def draw(pts, w):
            ids = [point(flat(*q)) for q in pts]
            for i, j in zip(ids, ids[1:]):
                edge(i, j, w)
        for pts, w in sorted(lines, key=lambda q: -q[1]):                    # what is drawn comes first: its points stay where they are
            draw(pts, w)
        u, v = max(z0, self.straight[0]), min(z1, self.straight[1])
        if columns and v > u:
            for i in range(math.ceil(max(columns[0], a0) / STEP - 1e-6), math.floor(min(columns[1], a1) / STEP + 1e-6) + 1):
                if paint(i * STEP, u + 1e-4) and paint(i * STEP, v - 1e-4):
                    draw([(i * STEP, u), (i * STEP, v)], 0)
        # where lines cross or touch they share a point
        for _ in range(5):
            again = False
            for e in list(E):
                if e not in E:
                    continue
                a, b = V[e[0]], V[e[1]]
                cuts = []
                for g in list(E):
                    if g == e or set(g) & set(e):
                        continue
                    c, d = V[g[0]], V[g[1]]
                    if max(a.x, b.x) < min(c.x, d.x) or max(c.x, d.x) < min(a.x, b.x) or max(a.y, b.y) < min(c.y, d.y) or max(c.y, d.y) < min(a.y, b.y):
                        continue
                    q = intersect_line_line_2d(a, b, c, d)
                    if q:
                        i = point(Vector(q[:2]))
                        cuts.append(i)
                        if i not in g:
                            w = E.pop(g)
                            for k in g:
                                edge(i, k, w)
                xa, xb = X[e[0]], X[e[1]]
                d = xb - xa
                for i, x in enumerate(X):
                    if i in e or i in cuts or min(abs(V[i].x - a.x), abs(V[i].x - b.x)) > 0.6:
                        continue
                    t = (x - xa).dot(d) / max(d.length_squared, 1e-12)
                    if 0.01 < t < 0.99 and (x - xa - d * t).length_squared < (NEAR * 0.7) ** 2 and min(a.x, b.x) - 0.01 < V[i].x < max(a.x, b.x) + 0.01:
                        cuts.append(i)
                cuts = [i for i in dict.fromkeys(cuts) if i not in e]
                if cuts:
                    again = True
                    w = E.pop(e)
                    row = [e[0], *sorted(cuts, key=lambda i: (X[i] - xa).dot(d)), e[1]]
                    for i, j in zip(row, row[1:]):
                        edge(i, j, w)
            if not again:
                break
        segs = [(X[i], X[j]) for i, j in E]
        # points between the lines, in even rows, so that it is round. No nearer to a line than half the way from row to row
        more = []
        for z in self.heights(z0, z1, fill):
            if self.straight[0] + 1e-6 < z < self.straight[1] - 1e-6:
                continue
            r = self.A * self.f(z) * math.radians(STEP)
            step = STEP * (1 if r > 0.055 else 2 if r > 0.026 else 3)
            for i in range(math.ceil(a0 / step), math.floor(a1 / step) + 1):
                a = i * step
                if paint(a, min(max(z, z0 + 1e-4), z1 - 1e-4)) is None:
                    continue
                q = flat(a, z)
                x = room(q)
                if all(self._away(x, u, v, 0.042) for u, v in segs) and all((x - y).length > 0.05 for y in more):
                    V.append(q); X.append(x); more.append(x)
        keys = list(E)
        vs, es, fs, _, oe, _ = delaunay_2d_cdt(V, keys, [], 0, 1e-7)
        real = [back(v) for v in vs]
        heavy = {}
        for (a, b), who in zip(es, oe):
            w = max((E[keys[k]] for k in who if k < len(keys)), default=None)
            if w is not None:
                heavy[(min(a, b), max(a, b))] = w
        P3 = [self.at(*q, s, inside) for q in real]
        size = lambda t: (P3[t[1]] - P3[t[0]]).cross(P3[t[2]] - P3[t[0]])
        edges = lambda t: [(t[c], t[(c + 1) % 3]) for c in range(3)]
        tri = []
        for t in fs:
            mat = paint(*back(sum((vs[i] for i in t), Vector((0, 0))) / 3))
            if mat and size(t).length > 1e-9:
                tri.append([list(t if (vs[t[1]] - vs[t[0]]).cross(vs[t[2]] - vs[t[0]]) > 0 else t[::-1]), mat])
        turn = s if not hollow else 0

        def bent(a, b, c, d):
            """Below 0: the faces a b c and b a d make a dent there."""
            return -((P3[b] - P3[a]).cross(P3[c] - P3[a]) * s).normalized().dot(P3[d] - P3[a])
        if turn:                                                             # as few dents as can be: a round thing has only one outline
            by = {}
            for k, (t, _) in enumerate(tri):
                for a, b in edges(t):
                    by[(a, b)] = k
            todo, left = [e for e in by if e[0] < e[1]], 40000
            while todo and left:
                a, b = todo.pop()
                left -= 1
                k, l = by.get((a, b)), by.get((b, a))
                if k is None or l is None or tri[k][1] != tri[l][1] or heavy.get((min(a, b), max(a, b))):
                    continue
                c, d = next(v for v in tri[k][0] if v not in (a, b)), next(v for v in tri[l][0] if v not in (a, b))
                if bent(a, b, c, d) > -1e-5 or (vs[d] - vs[a]).cross(vs[c] - vs[a]) < 1e-7 or (vs[c] - vs[b]).cross(vs[d] - vs[b]) < 1e-7:
                    continue
                for t in (tri[k][0], tri[l][0]):
                    for e in edges(t):
                        by.pop(e, None)
                tri[k][0], tri[l][0] = [a, d, c], [d, b, c]
                for m in (k, l):
                    for e in edges(tri[m][0]):
                        by[e] = m
                todo += [(min(e), max(e)) for e in ((a, d), (d, b), (b, c), (c, a))]
        small = [real[t[0]] for t, _ in tri if size(t).length / 2 < CRUMB]
        if small:
            print(f"   {len(small)} crumbs of {len(tri)} faces, at", [(round(a, 1), round(z, 3)) for a, z in small[:6]])
        # a drawn line cuts the surface: each side gets points of its own
        n, root = 3 * len(tri), list(range(3 * len(tri)))

        def find(i):
            while root[i] != i:
                root[i] = root[root[i]]
                i = root[i]
            return i
        by = {}
        for k, (t, _) in enumerate(tri):
            for c, (a, b) in enumerate(edges(t)):
                by.setdefault((min(a, b), max(a, b)), []).append((k, c))
        for e, who in by.items():
            if len(who) == 2 and not heavy.get(e):
                (k, c), (l, d) = who
                for i, j in ((3 * k + c, 3 * l + (d + 1) % 3), (3 * k + (c + 1) % 3, 3 * l + d)):
                    root[find(i)] = find(j)
        idx, where = {}, {}
        for k, (t, _) in enumerate(tri):
            for c in range(3):
                r = find(3 * k + c)
                if r not in idx:
                    idx[r] = p.pts([P3[t[c]]])[0]
                    where[idx[r]] = real[t[c]]
        flip = (s < 0) != hollow
        out, soft = [], []
        for k, (t, mat) in enumerate(tri):
            i = [idx[find(3 * k + c)] for c in range(3)]
            n = size(t).normalized() * (-1 if flip else 1)
            out.append(n)
            side = [n.dot(v) for v in VIEWS]
            soft.append(not hollow and min(side) < 0.14 and max(side) > -0.14)
            p.face(i[::-1] if flip else i, mat, soft[-1])
        for e, who in by.items():
            w = heavy.get(e, 0)
            if len(who) == 1 or w:
                first = min(range(len(who)), key=lambda n: out[who[n][0]].y)        # the line belongs to the side that faces the viewer more
                for n, (k, c) in enumerate(who):
                    p.wires.append((idx[find(3 * k + c)], idx[find(3 * k + (c + 1) % 3)], w if w and n == first else NONE))
            elif turn and soft[who[0][0]] and soft[who[1][0]]:
                (k, c), (l, _) = who
                a, b = edges(tri[k][0])[c]
                if bent(a, b, next(v for v in tri[k][0] if v not in e), next(v for v in tri[l][0] if v not in e)) < 1e-6:
                    p.wires.append((idx[find(3 * k + c)], idx[find(3 * k + (c + 1) % 3)], NONE))               # a dent is never an outline
        return where

    @staticmethod
    def _away(q, u, v, far):
        d = v - u
        t = max(0.0, min(1.0, (q - u).dot(d) / max(d.length_squared, 1e-12)))
        return (q - u - d * t).length_squared > far * far
