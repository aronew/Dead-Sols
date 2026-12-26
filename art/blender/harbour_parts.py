"""Tools of the place harbour: where a point of its picture lies in the room, bodies that sink into the haze, curved and leaning walls, lit rooms
behind glass, palms, small people."""
import math

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

EYE, SHARE = 3.38, 0.76 / 0.87                                             # the eye over her feet; there they stand at 87 % of the picture, here at 76 %
PIER, ROUND, SIGN, WOMAN, PAV = 0.156, 0.30, 0.42, 0.7125, 0.90           # what belongs together is made smaller round one point


# ================================================================== where things of the picture stand
def shares(px, py, an):
    """A pixel of that picture (1672 x 941) in ours, in cells from its middle, to the right and up, at the depth 0."""
    return (an + (px / 1672 - an) * SHARE - 0.5) * 23.1, (0.5 - py / 941 * SHARE) * 13.0


def own(px, py, y, an):
    u, v = shares(px, py, an)
    k = (16 + y) / 16
    return 11.55 + u * k, EYE + v * k


def spot(px, py, y, an):
    x, z = own(px, py, y, an)
    return (x, y, z)


# ================================================================== haze
class Mist:
    """One building or a few, sinking into the haze towards the foot. The haze is the sky of the hour itself. Every shape is cut at a few heights;
    each slice has its own fog. Walls have no lines of their own, ink() draws them. Points go round against the clock as one looks at the face.
    top, foot: where it begins and where it is done, a, b: how much there is above and below, soft: more than 1 begins gently, lamps: how much of it lies over lit windows."""

    def __init__(self, place, name, top, foot, a, b, steps=9, soft=1.0, lamps=0.5, sun=1, cast=0, line=0.9, ink="harbour_house"):
        self.top, self.foot, self.a, self.b, self.n, self.soft, self.row = top, foot, a, b, steps, soft, ink
        self.lights = {k for k, v in place.palette["colours"].items() if k in place.palette["lights"] or len(v[0]) == 9}
        self.cuts = [1e9] + [top - (top - foot) * (i + 0.013) / steps for i in range(1, steps)] + [-1e9]
        part = lambda kind, k, line, much: place.part(f"{name} {kind} {k}", fog=round(self.fog(top - (top - foot) * (k + 0.5) / steps) * much, 4), line=line, sun=sun, cast=cast)
        self.body = [part("walls", k, 0, 1.0) for k in range(steps)]
        self.lamps = [part("lights", k, 0, lamps) for k in range(steps)]
        self.inks = [part("ink", k, line, 1.0) for k in range(steps)]

    def fog(self, z):
        t = min(1.0, max(0.0, (self.top - z) / (self.top - self.foot)))
        return self.a + (self.b - self.a) * t ** self.soft

    def step(self, z):
        return next(k for k in range(self.n) if z > self.cuts[k + 1])

    def poly(self, ps, mat):
        zs = [p[2] for p in ps]
        lit = mat in self.lights
        if max(zs) - min(zs) < (1.6 if lit else 0.02):
            (self.lamps if lit else self.body)[self.step((max(zs) + min(zs)) / 2)].poly(ps, mat)
            return
        for k in range(self.n):
            hi, lo = self.cuts[k], self.cuts[k + 1]
            if min(zs) >= hi or max(zs) <= lo:
                continue
            ring = list(ps)
            for z, keep in ((hi, -1), (lo, 1)):
                out = []
                for p, q in zip(ring, ring[1:] + ring[:1]):
                    a, b = (p[2] - z) * keep, (q[2] - z) * keep
                    if a >= 0:
                        out.append(p)
                    if a * b < 0:
                        t = a / (a - b)
                        out.append(tuple(p[i] + (q[i] - p[i]) * t for i in range(3)))
                ring = out
            if len(ring) > 2:
                (self.lamps if lit else self.body)[k].poly(ring, mat)

    def ink(self, points, w=1.0):
        for p, q in zip(points, points[1:]):
            if p[2] < q[2]:
                p, q = q, p
            for k in range(self.n):
                hi, lo = self.cuts[k], self.cuts[k + 1]
                if p[2] - q[2] < 1e-6:
                    if lo < p[2] <= hi:
                        self.inks[k].wire([p, q], w)
                    continue
                if q[2] >= hi or p[2] <= lo:
                    continue
                at = lambda z: tuple(p[i] + (q[i] - p[i]) * (p[2] - z) / (p[2] - q[2]) for i in range(3))
                self.inks[k].wire([p if p[2] <= hi else at(hi), q if q[2] >= lo else at(lo)], w)

    def plate(self, loops, mat):
        """A flat shape with holes: the first loop is its outline."""
        pts = [p for l in loops for p in l]
        for t in tessellate_polygon([[Vector(p) for p in l] for l in loops]):
            a, b, c = (Vector(pts[i]) for i in t)
            n, o = (b - a).cross(c - a), [Vector(p) for p in loops[0]]
            w = sum((o[i].cross(o[(i + 1) % len(o)]) for i in range(len(o))), Vector())
            self.poly([pts[i] for i in (t if n.dot(w) > 0 else t[::-1])], mat)

    # ------------------------------------------------------------ simple bodies
    def box(self, x0, x1, y0, y1, z0, z1, mat, side=None, top=None, back=False, w=0.9, ends="lr", under=None):
        """Its front, its two sides, its top. w: how strong its outline is."""
        side, top = side or mat, top or mat
        A, B, C, D = (x0, y0), (x1, y0), (x1, y1), (x0, y1)
        q = lambda a, b, m: self.poly([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], m)
        q(A, B, mat)
        if "r" in ends:
            q(B, C, side)
        if "l" in ends:
            q(D, A, side)
        self.poly([(*A, z1), (*B, z1), (*C, z1), (*D, z1)], top)
        if under:
            self.poly([(*D, z0), (*C, z0), (*B, z0), (*A, z0)], under)
        if w:
            for a in (A, B):
                self.ink([(*a, z0), (*a, z1)], w)
            self.ink([(*A, z1), (*B, z1)], w)
            for a, b, e in ((A, D, "l"), (B, C, "r")):
                if e in ends:
                    self.ink([(*a, z1), (*b, z1)], w * 0.7)
                    self.ink([(*b, z0), (*b, z1)], w)
        return Flat((x0, y0), (x1, y0))

    def done(self):
        for p in self.body + self.lamps + self.inks:
            if p in self.inks and p.wires:                               # lines take their colour from the first face of their part: one nobody sees
                p.poly([(0, 81, -99), (0.01, 81, -99), (0, 81, -98.99)], self.row)
            if p.f or p.wires:
                p.__exit__(None)


# ================================================================== walls: s runs along them to the right as one looks at them, z up, out towards us
class Flat:
    """A straight wall from a to b (x, y). slope: how much everything on it rises for a cell to the right."""
    step = 1e9

    def __init__(self, a, b, slope=0.0):
        self.a, self.long, self.slope = a, math.hypot(b[0] - a[0], b[1] - a[1]), slope
        self.d = ((b[0] - a[0]) / self.long, (b[1] - a[1]) / self.long)
        self.ends = (0.0, self.long)

    def at(self, s, z, out=0.0):
        return (self.a[0] + self.d[0] * s + self.d[1] * out, self.a[1] + self.d[1] * s - self.d[0] * out, z + self.slope * s)

    def px(self, px, py, an):
        u, v = shares(px, py, an)
        n = (self.d[1], -self.d[0])
        t = ((self.a[0] - 11.55) * n[0] + (self.a[1] + 16) * n[1]) / (u * n[0] + 16 * n[1])
        s = (11.55 + u * t - self.a[0]) * self.d[0] + (-16 + 16 * t - self.a[1]) * self.d[1]
        return s, EYE + v * t - self.slope * s


class Round:
    """The side of a drum that we see, from the angle a0 to a1 (270 looks at us). It leans: tx for a cell to the right, ty for a cell into the picture."""

    def __init__(self, x, y, r, a0=180.0, a1=360.0, tx=0.0, ty=0.0, step=9.0):
        self.x, self.y, self.r, self.a0, self.tx, self.ty = x, y, r, a0, tx, ty
        self.long = math.radians(a1 - a0) * r
        self.step = math.radians(step) * r
        self.ends = (0.0, self.long)

    def at(self, s, z, out=0.0):
        a = math.radians(self.a0) + s / self.r
        x, y = (self.r + out) * math.cos(a), (self.r + out) * math.sin(a)
        return (self.x + x, self.y + y, z + self.tx * x + self.ty * (y + self.r))

    def px(self, px, py, an):
        u, v = shares(px, py, an)
        ox, oy = 11.55 - self.x, -16.0 - self.y
        a, b, c = u * u + 256, 2 * (ox * u + oy * 16), ox * ox + oy * oy - self.r ** 2
        D = b * b - 4 * a * c
        t = (-b - math.sqrt(max(0.0, D))) / (2 * a)
        x, y = ox + u * t, oy + 16 * t
        s = ((math.atan2(y, x) - math.radians(self.a0)) % (2 * math.pi)) * self.r
        return s, EYE + v * t - self.tx * x - self.ty * (y + self.r)


def _steps(w, s0, s1, more=()):
    """Where a wall is cut between two places: at its own regular steps, so that neighbours fit, and where something begins or ends."""
    cuts = {s0, s1, *[m for m in more if s0 < m < s1]}
    if w.step < 1e8:
        i = math.ceil((s0 + 1e-6) / w.step)
        while i * w.step < s1 - 1e-6:
            if min(abs(i * w.step - c) for c in cuts) > w.step * 0.12:
                cuts.add(i * w.step)
            i += 1
    return sorted(cuts)


def pane(m, w, s0, s1, z0, z1, mat, out=0.04):
    """A flat piece on a wall (or behind it, with out below 0)."""
    c = _steps(w, s0, s1)
    for a, b in zip(c, c[1:]):
        m.poly([w.at(a, z0, out), w.at(b, z0, out), w.at(b, z1, out), w.at(a, z1, out)], mat)


def wall(m, w, z0, z1, mat, s0=None, s1=None, holes=(), out=0.0, zs=None):
    """The wall itself. holes: [s0, s1, z0, z1]. zs: a function that gives its upper edge at a place."""
    s0, s1 = w.ends[0] if s0 is None else s0, w.ends[1] if s1 is None else s1
    cs = _steps(w, s0, s1, [v for h in holes for v in h[:2]])
    cz = sorted({z0, z1, *[v for h in holes for v in h[2:] if z0 < v < z1]})
    for a, b in zip(cs, cs[1:]):
        run = None
        for lo, hi in list(zip(cz, cz[1:])) + [(None, None)]:
            free = lo is not None and not any(h[0] - 1e-6 <= a and b <= h[1] + 1e-6 and h[2] - 1e-6 <= lo and hi <= h[3] + 1e-6 for h in holes)
            if free:
                run = (run[0] if run else lo, hi)
            if run and not free or run and hi == z1:
                m.poly([w.at(a, run[0], out), w.at(b, run[0], out), w.at(b, run[1], out), w.at(a, run[1], out)], mat)
                run = None


def flat_ring(m, w, z, mat, out0, out1, up=True, s0=None, s1=None):
    """A ledge or a ceiling along a wall, between two distances from it."""
    c = _steps(w, w.ends[0] if s0 is None else s0, w.ends[1] if s1 is None else s1)
    for a, b in zip(c, c[1:]):
        q = [w.at(a, z, out1), w.at(b, z, out1), w.at(b, z, out0), w.at(a, z, out0)]
        m.poly(q if up else q[::-1], mat)


def seam(m, w, s0, s1, z, weight=0.9, out=0.02):
    """A line along a wall."""
    m.ink([w.at(s, z, out) for s in _steps(w, s0, s1)], weight)


def post(m, w, s, z0, z1, weight=0.9, out=0.02):
    """An upright line on a wall."""
    m.ink([w.at(s, z0, out), w.at(s, z1, out)], weight)


def bar(m, w, s, z0, z1, wide, mat, out=0.06):
    m.poly([w.at(s - wide / 2, z0, out), w.at(s + wide / 2, z0, out), w.at(s + wide / 2, z1, out), w.at(s - wide / 2, z1, out)], mat)


# ================================================================== a lit room behind glass
def palm(m, at, h, mat, n=8, turn=0.0):
    """A pot plant as a dark shape: broad leaves that hang over. at(ds, dz): a point beside its foot."""
    def q(*ps):
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ps, ps[1:] + ps[:1])) < 0:
            ps = ps[::-1]
        m.poly([at(*p) for p in ps], mat)
    q((-0.11 * h, 0), (0.11 * h, 0), (0.14 * h, 0.18 * h), (-0.14 * h, 0.18 * h))
    q((-0.02 * h, 0.15 * h), (0.02 * h, 0.15 * h), (0.025 * h, 0.56 * h), (-0.02 * h, 0.56 * h))
    n = max(n, 9)
    for i in range(n):                                                     # narrow leaves in a fan, the outer ones hang down
        a = math.radians(-22 + 224 * i / (n - 1)) + 0.10 * math.sin(i * 2.6 + turn * 5)
        l = h * (0.42 + 0.07 * math.sin(i * 1.9 + turn * 7))
        c, s = math.cos(a), math.sin(a)
        root = (0.0, 0.52 * h)
        u = lambda along, across: (root[0] + c * l * along - s * h * across, root[1] + s * l * along + c * h * across - 0.16 * h * along * along)
        q(u(0.0, 0.0), u(0.30, -0.030), u(0.62, -0.040), u(1.05, 0.0), u(0.62, 0.040), u(0.30, 0.030))


class Room:
    """What one sees behind the glass of a wall: ceiling with lamps, a back wall in warm tones, partitions, furniture, bars in front."""

    def __init__(self, m, w, s0, s1, z0, z1, rng, deep=2.2, tones=("in", "in_mid", "in_dim"), hot="in_hot", dark="in_dark", shape="in_shape", bars="mull", h="harbour_", wide=(0.9, 2.6), shine=None, over=0.4):
        self.shine = h + shine if shine else None
        self.m, self.w, self.s0, self.s1, self.z0, self.z1, self.r, self.deep = m, w, s0, s1, z0, z1, rng, deep
        self.hot, self.dark, self.shape, self.bars = h + hot, h + dark, h + shape, h + bars
        tones = [h + t for t in tones]
        r = rng
        s = s0 - deep * over
        last = None
        while s < s1 + deep * over - 1e-6:                                        # the back wall, one piece of wall after the other
            e = min(s1 + deep * over, s + r.uniform(*wide))
            t = r.choice([q for q in tones if q != last] or tones)
            pane(m, w, s, e, z0 - 0.02, z1 + 0.02, t, -deep)
            s, last = e, t
        flat_ring(m, w, z1, tones[0], -deep, 0.0, up=False, s0=s0, s1=s1)
        flat_ring(m, w, z0, self.dark, -deep, 0.0, up=True, s0=s0, s1=s1)

    def light(self, low, high, mat, out=-0.12, n=3, soft=0.5):
        """Light that fills the room, brightest between two heights and fading out below: clear strips over each other, right behind the glass."""
        for i in range(n):
            pane(self.m, self.w, self.s0, self.s1, max(self.z0, low - soft * i * (high - low)), high, mat, out - 0.03 * i)

    def lamps(self, n, high=0.07, long=(0.7, 1.8), below=0.12, spread=0.35):
        """Lines of light under the ceiling."""
        r, H = self.r, self.z1 - self.z0
        for _ in range(n):
            l = r.uniform(*long)
            s, z = r.uniform(self.s0, max(self.s0, self.s1 - l)), self.z1 - (below + spread * r.random()) * H
            pane(self.m, self.w, s, min(self.s1, s + l), z, z + high, self.shine or self.hot, -self.deep + r.uniform(0.05, 0.9))

    def things(self, n, tall=(0.12, 0.34), wide=(0.5, 1.5), mats=None, foot=0.0):
        """Desks, shelves, counters: plain shapes on the floor."""
        r, H = self.r, self.z1 - self.z0
        for _ in range(n):
            w = r.uniform(*wide)
            s = r.uniform(self.s0, max(self.s0, self.s1 - w))
            pane(self.m, self.w, s, min(self.s1, s + w), self.z0 + foot * H, self.z0 + (foot + r.uniform(*tall)) * H, r.choice(mats or [self.dark]), -r.uniform(0.7, self.deep - 0.15))

    def shelf(self, s, wide, z0, z1, mat=None, back=None):
        pane(self.m, self.w, s, s + wide, z0, z1, mat or self.dark, -(back or self.deep * 0.7))

    def palm(self, s, h, back=0.7, turn=0.0, mat=None, foot=None):
        w, z = self.w, self.z0 if foot is None else foot
        palm(self.m, lambda ds, dz: w.at(s + ds, z + dz, -back), h, mat or self.shape, turn=turn)

    def glass(self, z0, z1, mat, s0=None, s1=None):
        """A paler piece of the glass itself."""
        pane(self.m, self.w, self.s0 if s0 is None else s0, self.s1 if s1 is None else s1, z0, z1, mat, -0.02)

    def frame(self, posts, rows, thick=0.12, thin=0.06, strong=()):
        """posts: places of the upright bars, rows: heights of the others. strong: which of the posts are thicker."""
        m, w = self.m, self.w
        for z in rows:
            pane(m, w, self.s0, self.s1, z - thin / 2, z + thin / 2, self.bars, 0.03)
        for i, s in enumerate(posts):
            bar(m, w, s, self.z0, self.z1, thick if i in strong else thin, self.bars, 0.05)
        for z in (self.z0, self.z1):
            seam(m, w, self.s0, self.s1, z, 0.8, 0.06)
        for s in (self.s0, self.s1):
            post(m, w, s, self.z0, self.z1, 0.7, 0.06)


def evenly(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


# ================================================================== windows on a far tower
def ladder(m, w, r, s0, s1, top, foot, pitch, high, mats, panes=2, miss=0.1, gap=0.12, out=0.08, slope=0.0):
    """Rows of small windows over each other. slope: how much a row falls to the right."""
    n = int((top - foot) / pitch)
    one = (s1 - s0 + gap) / panes
    dark = 0
    for j in range(n):
        dark = dark - 1 if dark > 0 else r.choice((1, 1, 2)) if r.random() < miss else 0
        if dark:
            continue
        t, z = r.choice(mats), top - j * pitch
        for i in range(panes):
            if r.random() < 0.05:
                continue
            a, b = s0 + i * one, s0 + (i + 1) * one - gap
            q = t if r.random() < 0.8 else r.choice(mats)
            m.poly([w.at(a, z - high - slope * (a - s0), out), w.at(b, z - high - slope * (b - s0), out), w.at(b, z - slope * (b - s0), out), w.at(a, z - slope * (a - s0), out)], q)


def person(m, w, s, z, h, mat, lean=0.0, out=-0.5, way=1, wide=1.0):
    """Somebody in a coat, seen small."""
    body = [(-0.075, 0.0), (-0.015, 0.0), (0.0, 0.25), (0.03, 0.0), (0.09, 0.0), (0.085, 0.27), (0.125, 0.42), (0.13, 0.62), (0.10, 0.80), (0.035, 0.86), (-0.035, 0.86), (-0.10, 0.80), (-0.13, 0.62), (-0.115, 0.42), (-0.085, 0.27)]
    q = lambda a, b: w.at(s + (a * wide * way + lean * b) * h, z + b * h, out)
    ps = [q(a, b) for a, b in body]
    m.poly(ps if way > 0 else ps[::-1], mat)
    m.poly([q(0.01 + 0.058 * math.cos(i * math.pi / 4), 0.925 + 0.072 * math.sin(i * math.pi / 4)) for i in range(8)][::1 if way > 0 else -1], mat)
