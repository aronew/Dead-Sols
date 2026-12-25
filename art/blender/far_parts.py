"""Pieces for the far cities of the districts: harbour_city.py, towers_city.py, oldtown_city.py.

A far city is a few layers of towers in the haze. Every tower is darkest at its own top and sinks into the colour of the sky towards its foot:
that keeps every top crisp and leaves the foot of the picture calm. The kit knows one fog per part, so a layer has one part for every step of the
haze, and every wall is cut where the next step begins. The haze is the sky of the hour itself: no colours of its own, right at every hour.

At depth y the picture shows 23.1 * (16 + y) / 16 cells in width and 13 * (16 + y) / 16 in height: 156 x 88 at y 92, 312 x 175 at y 200. The eye
is in its middle, some 9 cells over the city's zero where one comes into a room, and up to 45 where one has climbed. The game sets copies side by
side every 350 cells. What stands no deeper than y 205 fits into one of them from x -120 to 230.
"""
import math

from place_kit import circle

LEFT, RIGHT = -120.0, 230.0


class Fade:
    """How a tower sinks into the haze. top: where it begins, foot: where it is done, sink: how much of it is haze then. soft: begins and ends gently."""

    def __init__(self, top, foot=-8.0, sink=0.85, curve=1.3, soft=False):
        self.top, self.foot, self.sink, self.curve, self.soft = top, foot, sink, curve, soft

    def at(self, z):
        s = min(1.0, max(0.0, (self.top - z) / (self.top - self.foot)))
        return self.sink * (s * s * (3 - 2 * s) if self.soft else s) ** self.curve

    def height(self, much):
        """The height at which it has faded so much."""
        s = (much / self.sink) ** (1 / self.curve)
        if s >= 1:
            return -1e9
        if self.soft:
            s = 0.5 - math.sin(math.asin(1 - 2 * s) / 3)
        return self.top - s * (self.top - self.foot)


class Depth:
    """One layer of the city. mat: what its towers are made of, dark: grooves, poles and other thin things, roof: seen from above. cap: nothing begins to fade higher than
    this. steps: how many steps of haze. start: haze even at the tops."""

    def __init__(self, place, name, y, mat, dark=None, roof=None, cap=60.0, foot=-8.0, sink=0.85, curve=1.3, start=0.0, steps=12, line=0.6, low=-60.0, pane=None, soft=False):
        self.y, self.mat, self.dark, self.roof, self.pane, self.low = y, mat, dark or mat, roof or mat, pane or mat, low
        self.how = dict(foot=foot, sink=sink, curve=curve, soft=soft)
        self.cap, self.start, self.steps = cap, start, steps
        part = lambda kind, k, n, line, much=1.0: place.part(f"{name} {kind} {k}", fog=round(self.start + (0.92 - self.start) * (k + 0.5) / n * much, 4), line=line, sun=0, cast=0)
        self.body = [part("walls", k, steps, 0) for k in range(steps)]
        self.inks = [part("ink", k, 6, line) for k in range(6)]
        self.lamps = [part("lights", k, 5, 0, 0.55) for k in range(5)]
        self.k = (16 + y) / 108                                          # what is k times as large here looks as large as at y 92

    def fade(self, top, **own):
        cap = self.cap * (1 + 0.09 * math.sin(top * 7.3))                # no two towers side by side begin at one height
        return Fade(min(top, cap), **{**self.how, **own})

    @staticmethod
    def cuts(fade, z0, z1, n):
        """[step, from, to] for every piece of a wall between two heights."""
        out, hi = [], z1
        for k in range(n):
            lo = max(z0, fade.height(0.92 * (k + 1) / n)) if k + 1 < n else z0
            if hi - lo > 1e-6:
                out.append((k, lo, hi)); hi = lo
        return out

    @staticmethod
    def step(fade, z, n):
        return min(n - 1, int(fade.at(z) / 0.92 * n))

    # ------------------------------------------------------------ bodies
    def quad(self, a, b, z0, z1, fade, mat):
        """An upright wall from a to b (x, y), left to right as one looks at it."""
        for k, lo, hi in self.cuts(fade, z0, z1, self.steps):
            self.body[k].poly([(a[0], a[1], lo), (b[0], b[1], lo), (b[0], b[1], hi), (a[0], a[1], hi)], mat)

    def ink(self, points, w=1.0, fade=None):
        """A line. Upright ones are cut into the steps of the haze."""
        fade = fade or self.fade(1e9)
        for (xa, ya, za), (xb, yb, zb) in zip(points, points[1:]):
            if abs(xa - xb) + abs(ya - yb) < 1e-6:
                for k, lo, hi in self.cuts(fade, min(za, zb), max(za, zb), len(self.inks)):
                    if k + 1 < len(self.inks):                         # none in the thickest haze
                        self.inks[k].wire([(xa, ya, lo), (xa, ya, hi)], w)
            else:
                self.inks[self.step(fade, (za + zb) / 2, len(self.inks))].wire([(xa, ya, za), (xb, yb, zb)], w)

    def prism(self, chain, z1, z0=None, fade=None, mat=None, roof=None, back=(), edge=0.9):
        """A tower over a ground plan. chain: its corners (x, y) from behind on the left round the front to behind on the right; what lies between
        the last and the first is never seen. back: more corners of the roof there. Returns its walls."""
        z0, fade, mat = self.low if z0 is None else z0, fade or self.fade(z1), mat or self.mat
        out = []
        for a, b in zip(chain, chain[1:]):
            self.quad(a, b, z0, z1, fade, mat)
            out.append(Wall(self, a, b, z0, z1, fade))
        k = self.step(fade, z1, self.steps)
        self.body[k].poly([(x, y, z1) for x, y in list(chain) + list(back)], roof or (self.roof if mat == self.mat else mat))
        if edge:
            for i, (x, y) in enumerate(chain):
                self.ink([(x, y, z0), (x, y, z1)], edge if i in (0, len(chain) - 1) else edge * 0.8, fade)
            self.ink([(x, y, z1) for x, y in chain], edge, fade)
        return out

    def box(self, x, w, z1, z0=None, dy=0.0, d=12.0, **how):
        """Returns its left side, its front and its right side."""
        y = self.y + dy
        return self.prism([(x, y + d), (x, y), (x + w, y), (x + w, y + d)], z1, z0, **how)

    def corner(self, x, a, b, turn, z1, z0=None, dy=0.0, **how):
        """A tower that stands with a corner towards us, at x. Its left wall is a long, its right one b, which is turned away by so many degrees."""
        y, t = self.y + dy, math.radians(turn)
        left, right = (x - a * math.sin(t), y + a * math.cos(t)), (x + b * math.cos(t), y + b * math.sin(t))
        return self.prism([left, (x, y), right], z1, z0, back=[(left[0] + right[0] - x, left[1] + right[1] - y)], **how)

    def drum(self, x, r, z1, z0=None, dy=0.0, n=14, flat=1.0, **how):
        """A round one. Its middle stands r behind the layer."""
        y = self.y + dy + r * flat
        chain = [(x - r * math.cos(math.pi * i / n), y - r * flat * math.sin(math.pi * i / n)) for i in range(n + 1)]
        edge = how.pop("edge", 0.9)
        walls = self.prism(chain, z1, z0, edge=0, **how)
        if edge:
            fade = walls[0].fade
            for p in (chain[0], chain[-1]):
                self.ink([(*p, walls[0].z0), (*p, z1)], edge, fade)
            self.ink([(*p, z1) for p in chain], edge, fade)
        return walls

    def card(self, points, dy, fade, mat=None, edge=0.0):
        """A flat shape that faces us, any convex outline of (x, z): round shoulders, gables, braces."""
        L = list(points)
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(L, L[1:] + L[:1])) < 0:
            L.reverse()
        zs, y = [p[1] for p in L], self.y + dy
        for k, lo, hi in self.cuts(fade, min(zs), max(zs), self.steps):
            c = _between(L, lo, hi)
            if len(c) > 2:
                self.body[k].poly([(p[0], y, p[1]) for p in c], mat or self.mat)
        if edge:
            self.ink([(p[0], y, p[1]) for p in L + L[:1]], edge, fade)

    def beam(self, a, b, t, dy, fade, mat=None):
        """A straight thin member from a to b (x, z), t thick: masts, cranes, cables of a bridge."""
        dx, dz = b[0] - a[0], b[1] - a[1]
        s = t / 2 / math.hypot(dx, dz)
        self.card([(a[0] + dz * s, a[1] - dx * s), (b[0] + dz * s, b[1] - dx * s), (b[0] - dz * s, b[1] + dx * s), (a[0] - dz * s, a[1] + dx * s)], dy, fade, mat or self.dark)

    def pole(self, x, z0, z1, t=0.3, dy=0.0, fade=None, mat=None):
        self.card([(x - t / 2, z0), (x + t / 2, z0), (x + t / 2, z1), (x - t / 2, z1)], dy, fade or self.fade(z0), mat or self.dark)

    # ------------------------------------------------------------ lights
    def lamp(self, x0, x1, z0, z1, mat, dy=-0.1, fade=None):
        fade = fade or self.fade(1e9)
        y = self.y + dy
        self.lamps[self.step(fade, (z0 + z1) / 2, len(self.lamps))].poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], mat)

    def done(self):
        for p in self.body + self.inks + self.lamps:
            if p in self.inks and p.wires:                       # lines take their colour from the first face of their part: one nobody sees
                p.poly([(0, self.y + 6, self.low - 9), (0.01, self.y + 6, self.low - 9), (0, self.y + 6, self.low - 8.99)], self.mat)
            if p.f or p.wires:
                p.__exit__(None)


class Wall:
    """One side of a tower, to put windows on. u runs along it from its left end, as one looks at it."""

    def __init__(self, depth, a, b, z0, z1, fade):
        self.depth, self.a, self.z0, self.z1, self.fade = depth, a, z0, z1, fade
        self.long = math.hypot(b[0] - a[0], b[1] - a[1])
        self.dir = ((b[0] - a[0]) / self.long, (b[1] - a[1]) / self.long)

    def at(self, u, z, lift=0.08):
        ux, uy = self.dir
        return (self.a[0] + ux * u + uy * lift, self.a[1] + uy * u - ux * lift, z)

    def _patch(self, parts, k, u0, u1, z0, z1, mat, lift):
        parts[k].poly([self.at(u0, z0, lift), self.at(u1, z0, lift), self.at(u1, z1, lift), self.at(u0, z1, lift)], mat)

    def strip(self, u0, u1, z0, z1, mat=None, lift=0.05):
        """A groove, a rib, a paler band: paint on the wall, as hazy as the wall itself."""
        D = self.depth
        for k, lo, hi in D.cuts(self.fade, z0, z1, D.steps):
            self._patch(D.body, k, u0, u1, lo, hi, mat or D.dark, lift)

    def lit(self, u0, u1, z0, z1, mat, lift=0.1):
        """A window, or a line of light."""
        D = self.depth
        n = len(D.lamps)
        if z1 - z0 < 6:
            self._patch(D.lamps, D.step(self.fade, (z0 + z1) / 2, n), u0, u1, z0, z1, mat, lift)
        else:
            for k, lo, hi in D.cuts(self.fade, z0, z1, n):
                self._patch(D.lamps, k, u0, u1, lo, hi, mat, lift)

    def seam(self, u, z0, z1, w=0.5):
        self.depth.ink([self.at(u, z0, 0.02), self.at(u, z1, 0.02)], w, self.fade)

    def ledge(self, z, u0=0.0, u1=None, w=0.5):
        self.depth.ink([self.at(u0, z, 0.02), self.at(self.long if u1 is None else u1, z, 0.02)], w, self.fade)

    def ladder(self, r, u0, u1, top, rows, mats, panes=2, pitch=1.3, high=0.5, miss=0.1, gap=0.13):
        """Rows of small windows over each other, up a stair or a shaft. mats: colours, chosen for a whole row and sometimes for one pane."""
        k = self.depth.k
        s = (u1 - u0 + gap * k) / panes
        dark = 0
        for j in range(rows):
            z = top - j * pitch * k
            dark = dark - 1 if dark > 0 else (r.choice((1, 1, 2)) if r.random() < miss else 0)
            if dark:
                continue
            m = r.choice(mats)
            thin = 0.42 if r.random() < 0.16 else 1.0
            last = panes - (1 if r.random() < 0.13 else 0)
            for i in range(last):
                if r.random() > 0.05:
                    self.lit(u0 + i * s, u0 + (i + 1) * s - gap * k, z - high * thin * k, z, m if r.random() < 0.8 else r.choice(mats))

    def dashes(self, r, u, top, n, mats, w=0.42, high=1.0, pitch=1.65, miss=0.2):
        """Single upright windows in a column."""
        z, k = top, self.depth.k
        for _ in range(n):
            h = high * k * r.choice((0.65, 1.0, 1.0, 1.0, 1.4))
            if r.random() > miss:
                self.lit(u, u + w * k, z - h, z, r.choice(mats))
            z -= h + (pitch - high) * k

    def row(self, r, u, z, sizes, mats, high=0.46, gap=0.16):
        """A few windows side by side. sizes: how wide they are; below 0 a dark one."""
        k = self.depth.k
        m = r.choice(mats)
        for s in sizes:
            if s > 0:
                self.lit(u, u + s * k, z - high * k, z, m if r.random() < 0.8 else r.choice(mats))
            u += (abs(s) + gap) * k

    def scatter(self, r, u0, u1, z0, z1, mats, much=0.2, w=0.55, high=0.6, du=1.5, dz=2.1):
        """Lonely windows in a loose grid."""
        k = self.depth.k
        n, m = int((u1 - u0) / (du * k)), int((z1 - z0) / (dz * k))
        for i in range(n):
            for j in range(m):
                if r.random() < much:
                    u, z = u0 + (i + 0.5) * du * k, z0 + (j + 0.5) * dz * k
                    self.lit(u, u + w * k * r.choice((1, 1, 1.9)), z, z + high * k, r.choice(mats))


def _between(L, lo, hi):
    """The part of a convex outline between two heights."""
    for z, keep in ((lo, 1), (hi, -1)):
        out = []
        for p, q in zip(L, L[1:] + L[:1]):
            a, b = (p[1] - z) * keep, (q[1] - z) * keep
            if a >= 0:
                out.append(p)
            if a * b < 0:
                t = a / (a - b)
                out.append((p[0] + (q[0] - p[0]) * t, z))
        L = out
        if len(L) < 3:
            return []
    return L


def halo(p, x, y, z, r, mat, soft=None, n=18):
    """A little air that glows round a lamp: discs of see-through light over each other. p: a part with line=0. soft: a thinner row, for the large ones."""
    large = r > 5 and soft
    many = 10 if large else 5
    for i in range(many):
        p.mark(circle(x, z, r * (1 - 0.95 / many * i), n + (10 if large else 0)), y - 0.02 * i, soft if large else mat)


def veil(p, y, low, high, rows, x0=LEFT, x1=RIGHT):
    """Mist that lies over what stands behind it: strips over each other, the thickest at the foot. rows: from the thickest to the thinnest."""
    n = len(rows)
    for i, mat in enumerate(rows):
        a, b = low + (high - low) * i / n, low + (high - low) * (i + 1) / n
        p.mark([(x0, a if i else a - 60), (x1, a if i else a - 60), (x1, b), (x0, b)], y, mat)


def lines_first(place, name="behind everything"):
    """See-through mist has to be painted over the lines behind it. The game draws first what lies farther off on the whole: this pushes the lines back."""
    with place.part(name, line=1.0, sun=0, cast=0) as p:
        p.wire([(LEFT, 330, -60), (RIGHT, 330, 170)], 0.001)


def ripples(p, r, x, y, z, w, mat, n=6):
    """What a lamp leaves on the water before it: short lines under each other. p: a part with line=0, mat: a see-through row."""
    z -= r.uniform(0, 0.5)
    for i in range(n):
        q, h = w * r.uniform(0.35, 1.3) * (1 - 0.05 * i), r.uniform(0.09, 0.16) + 0.02 * i
        a = x + r.uniform(-0.35, 0.35) * w
        if r.random() < 0.88:
            p.poly([(a - q / 2, y, z - h), (a + q / 2, y, z - h), (a + q / 2, y, z), (a - q / 2, y, z)], mat)
        z -= r.uniform(0.38, 0.75) + 0.1 * i


def bank(p, r, x, y, z, w, h, mat):
    """A flat bank of mist: two long lenses over each other."""
    for q in (1.0, 0.62):
        a = x + w * (1 - q) * r.uniform(0.2, 0.8)
        p.mark([(a + w * q * (0.5 - 0.5 * math.cos(math.pi * i / 9)), z + h * q * 0.5 * math.sin(math.pi * i / 9)) for i in range(10)]
               + [(a + w * q * (0.5 + 0.5 * math.cos(math.pi * i / 9)), z - h * q * 0.35 * math.sin(math.pi * i / 9)) for i in range(1, 9)], y, mat)
