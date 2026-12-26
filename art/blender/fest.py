"""The store for festival floats: what all its pieces share. A town keeps the floats of its summer night parade here: big paper lanterns in
the shape of things, one in every bay left and right of a shaft, and a wooden platform goes up between them.

It is built like the parking tower (park.py) and takes its place in every second lift of a district: fest_foot, fest_a, fest_b, fest_c,
fest_side, fest_both, fest_top, and fest_lift, the platform. The same floors, the same bays, the same rules for a piece. s is a side
everywhere: 0 the left one, 1 the right one.
Tones: dark cedar in front and behind, red lacquer on what moves, and between them the floats, which are all the colour there is.
Some of them have a light inside. By day they are painted paper, from dusk on they shine, and the others sleep: so every storey has
one of each. How paper looks with a light in it is in the rows fest_paper, fest_red, fest_gold, fest_blue and fest_leaf of the palette;
what such a float throws on boards and wall is fest_warm, and the air round it is fest_halo.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from cars import QUIET
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon
from park import BACK, F, HIGH, L, LOW, PIER, R, RAIL, RAIL0, RAIL1, bar, both_ways, cut, drops_only, floor_plan, hush, mx, rim_again, sx
from parts import sag, smooth, stroke
from place_kit import RIM, circle, rect, rounded

BEAM, BOARD, IRON, RED, INK = "fest_beam", "fest_board", "flange", "fest_lacquer", "clock_ink"
LIT = dict(paper="fest_paper", red="fest_red", gold="fest_gold", blue="fest_blue", leaf="fest_leaf")          # with a light inside
OUT = dict(paper="fest_cloth", red="banner", gold="cloth_c", blue="fest_indigo", leaf="bush")                      # asleep
FOAM = "banner_mark", "vend_glow"                                          # white paint, asleep and lit
MID = 4.80                                                                 # the middle of a bay
DECK = 0.46                                                                # how high a float stands: the top of its cart
SIDE = 1.24                                                                # and the boards that close a bay at its outer end
ROPE = 2.20                                                                # how deep the ropes hang


# ================================================================== what runs through the whole tower
def posts(S, low=LOW, high=HIGH):
    """Two timber posts, one at each side of the shaft. They say that the bays behind them are closed."""
    with S.part("posts", sun=0) as p:
        for s in (0, 1):
            a, b = sx(s, L - RAIL, L)
            p.box(a, b, RAIL0, RAIL1, low, high, BEAM, skip="tb")
            c, d = sx(s, L - RAIL + 0.03, L - RAIL + 0.25)
            p.box(c, d, 2.35, 2.60, low, high, BOARD, skip="tbk")
    with S.part("light on the posts", sun=0, line=0) as p:
        for s in (0, 1):
            p.mark(rect(*sx(s, L - 0.075, L - 0.012), low, high), RAIL0, "wood_top", 0.008)


def straps(S, s, *zs):
    """Steel plates round a post, where a beam meets it. zs: from height to height."""
    with S.part(f"steel on the post {s}", sun=0) as p:
        a, b = sx(s, L - RAIL - 0.03, L + 0.03)
        for z0, z1 in zs:
            p.box(a, b, RAIL0 - 0.04, RAIL0 + 0.12, z0, z1, IRON, skip="k")
            for z in (z0 + 0.12, z1 - 0.12):
                p.mark(circle((a + b) / 2, z, 0.045, 8), RAIL0 - 0.04, "ink", 0.01)


def ropes(S, low=LOW, high=HIGH):
    """The platform hangs on them."""
    with S.part("ropes", sun=0) as p:
        for s in (0, 1):
            x, r = mx(s, L + 0.56), 0.06
            p.box(x - r, x + r, ROPE - r, ROPE + r, low, high, "cloth_c", skip="tbk")
            for i in range(round((high - low) * 5)):                       # its twist
                z = low + i * 0.2
                p.wire([(x - r, ROPE - r - 0.006, z), (x + r, ROPE - r - 0.006, z + 0.11)], 0.4)
        hush(p, lambda a, b: a[2] == b[2] and abs(a[1] - ROPE + 0.066) > 1e-4)


def back_wall(S, low=LOW, high=HIGH):
    """Cedar boards. A beam at the foot of every storey hides where one piece ends and the next one begins."""
    with S.part("boards behind", sun=0, line=0.6) as p:
        p.box(-5, 27, BACK, BACK + 0.2, low, high, BOARD, skip="klrtb")
        for i in range(1, 32):
            x = -5 + i
            p.wire([(x, BACK - 0.008, low + 0.42), (x, BACK - 0.008, high)], 0.55)
        p.box(-5, 27, BACK - 0.35, BACK, low, low + 0.42, BOARD, skip="klr")
    z, w = low + 0.42, T.SUN * (high - low - 0.42)
    q = cut([(8.4, z), (10.6, z), (10.6 + w, high), (8.4 + w, high)], 5.0, 17.0, z, high)
    both_ways(S, "sun on the boards", lambda p, at: p.mark([(at(a), b) for a, b in q], BACK, "hall_ray", 0.03))      # by day only: at night the shaft belongs to the lanterns


# ================================================================== a shelf with a float on it
def shoe(p, s, z0, z1, y=-1.30, back=-0.4):
    """What a beam rests in at the outer wall: a steel plate with two bolts. It closes the beam where another piece, the wall, begins."""
    a, b = sx(s, 2.27, 2.58)
    p.box(a, b, y, back, z0, z1, IRON)
    for z in (z0 + 0.13, z1 - 0.13):
        p.mark(circle((a + b) / 2, z, 0.045, 8), y, "ink", 0.01)


def girder(S, s, top=-0.02, under_floor=False):
    """The beams a storey stands on, and the dark boards over the one below. under_floor: a floor lies on them. Then nothing has a top, for
    that would be seen through the front of the floor."""
    a, b = sx(s, 0.0, L - RAIL + 0.02)
    with S.part(f"beam {s}", sun=0) as p:
        t = top - 0.20
        q = [(-1.16, LOW), (-1.16, t), (-1.24, t), (-1.24, top), (BACK, top), (BACK, LOW)]
        p.extrude(q, "yz", a, b, BEAM, sides=[None, None, None, BOARD if not under_floor else "", "", "under"])
        shoe(p, s, LOW + 0.015, top - 0.06 if under_floor else 0.17, back=-1.1 if under_floor else -0.4)      # under a floor it must not go deep, or it is seen through its front
        c, d = sx(s, L - RAIL - 0.62, L - RAIL)                            # the plate that ties it to the post
        p.box(c, d, -1.22, -1.10, LOW + 0.12, t - 0.06, IRON, skip="k")
        for x in (c + 0.13, d - 0.13):
            for z in (LOW + 0.24, t - 0.18):
                p.mark(circle(x, z, 0.04, 8), -1.22, "ink", 0.01)
        if not under_floor:                                                # the ends of the boards on it
            for i in range(1, 7):
                x = mx(s, 2.0 + i * 0.86)
                p.wire([(x, -1.248, t), (x, -1.248, top)], 0.5)
    straps(S, s, (LOW + 0.10, LOW + 0.72))


def bay(S, s, light=False, beam=True):
    """A closed bay. light: its float has a light inside. beam: with the beams it stands on."""
    if beam:
        girder(S, s)
    with S.part(f"under the cart {s}", sun=0, cast=0) as p:
        x = mx(s, MID)
        p.poly([(x + 2.45 * a, 0.30 + 1.15 * b, 0.0) for a, b in circle(0, 0, 1, 28)], "hall_shade")
    with S.part(f"boards at the outer wall {s}", sun=0, line=0.6) as p:    # or one would see concrete there
        a, b = sx(s, 2.2, 3.5)
        p.box(a, b, SIDE, 3.7, 0, HIGH, BOARD, skip="tbk" + "lr"[s])
        for i in (1, 2):
            p.wire([(mx(s, 3.5 - i * 0.62), SIDE - 0.008, 0), (mx(s, 3.5 - i * 0.62), SIDE - 0.008, HIGH)], 0.55)
    if light:
        glow(S, s)
    else:
        with S.part(f"dark behind it {s}", sun=0, cast=0) as p:
            p.mark(rect(*sx(s, 0.0, L - 0.36), 0.0, HIGH), 2.3, "hall_shade", 0.0)


def oval(x, z, a, b, n=40):
    return [(x + a * u, z + b * v) for u, v in circle(0, 0, 1, n)]


def glow(S, s, z=2.35, k=1.0):
    """What a float with a light inside throws round itself: on the boards behind, on the shelf, on the ceiling and on the post."""
    x = mx(s, MID)
    with S.part(f"light on the wall {s}", sun=0, cast=0) as p:
        for a, b in ((4.5, 3.7), (3.4, 2.8)):
            p.mark(cut(oval(mx(s, MID - 2.1), z - 0.25, a * k, b * k), -5.0, 27.0, LOW + 0.02, HIGH), BACK - 0.36, "fest_halo", 0.02 + 0.02 * (a < 4))
    with S.part(f"light in the air {s}", sun=0, cast=0) as p:
        p.mark(cut(oval(mx(s, MID - 0.45), z - 0.05, 2.9 * k, 2.4 * k), *sx(s, 2.2, L + 2.0), 0.02, HIGH), SIDE - 0.02, "fest_halo", 0.0)
    a, b = sx(s, 2.0, L - RAIL)
    with S.part(f"light on the shelf {s}", sun=0, cast=0) as p:
        q = [(min(max(x + 2.9 * u, a), b), 0.5 + 1.7 * v) for u, v in circle(0, 0, 1, 40)]
        p.poly([(u, max(v, -1.22), 0.004) for u, v in q], "fest_warm")
        p.poly([(u, max(v, -1.10), HIGH - 0.01) for u, v in q[::-1]], "fest_warm")
        p.mark(rect(*sx(s, L - RAIL + 0.01, L - 0.08), 0.55, 4.0), RAIL0, "fest_warm", 0.012)


# ================================================================== paper
class Skin:
    """A paper body round a line in the plane of the picture, on hoops of bamboo. spine: (x, z, half as thick across the line, half as deep).
    mat: a colour, or a function that gives one for (how far along, 0 to 1, and which way it looks: 0 above the line, 90 towards us, 180 below).
    hoops: how many one sees, evenly along it. way: -1 if the whole thing was turned round, so that above stays above.
    dome: how long its round ends are, for every bit of half thickness there; 0 leaves an end open. level: mat gets the height instead of
    how far along it is."""

    def __init__(self, p, spine, mat, y=0.0, way=1, n=20, steps=4, hoops=6, weight=0.42, dome=(0.8, 0.8), level=False):
        q = smooth(spine, steps) if steps > 1 else [tuple(v) for v in spine]
        self.y, self.way = y, way
        for end, on in ((0, dome[0]), (1, dome[1])):                       # round ends
            (x, z, h, d), (u, v, _, _) = (q[-1], q[-2]) if end else (q[0], q[1])
            if on and h > 0.03:
                k = math.hypot(x - u, z - v) or 1.0
                more = [(x + (x - u) / k * h * on * math.sin(t), z + (z - v) / k * h * on * math.sin(t), h * math.cos(t), d * math.cos(t)) for t in (math.radians(a) for a in ((16, 32, 47, 61, 74, 86) if h < 0.9 else (11, 22, 33, 44, 54, 64, 74, 82, 88)))]
                q = q + more if end else more[::-1] + q
        self.q, m, first = q, len(q), len(p.mat)
        rings = [p.pts([self._at(i, math.tau * j / n) for j in range(n)]) for i in range(m)]
        for i in range(m - 1):
            c = Vector(((q[i][0] + q[i + 1][0]) / 2, y, (q[i][1] + q[i + 1][1]) / 2))
            for j in range(n):
                f = (rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j])
                v = [Vector(p.v[k]) for k in f]
                nor = (v[2] - v[0]).cross(v[3] - v[1])
                if nor.length < 1e-9:
                    continue
                nor.normalize()
                if nor.dot(sum(v, Vector()) / 4 - self._moved(p, c)) < 0:
                    f, nor = f[::-1], -nor
                if nor.y > 0.62:                                           # nobody sees it from there
                    continue
                p.face(f, mat if isinstance(mat, str) else mat(c.z if level else (i + 0.5) / (m - 1), (j + 0.5) * 360 / n), True)
        for i, j, on in ((0, 1, dome[0]), (m - 1, m - 2, dome[1])):        # a lid on the little hole that is left
            if on:
                a, b = Vector(self._at(i, 0.0, 0.0)), Vector(self._at(j, 0.0, 0.0))
                v = [Vector(p.v[k]) for k in rings[i]]
                nor = sum(((v[k] - v[0]).cross(v[k + 1] - v[0]) for k in range(1, n - 1)), Vector())
                p.face(rings[i] if nor.dot(p.move @ a - p.move @ b) > 0 else rings[i][::-1], mat if isinstance(mat, str) else mat(q[i][1] if level else float(i > 0), 90.0), True)
        self.p, self.weight = p, weight
        if any(dome):
            if isinstance(mat, str):
                self.lining(p.mat[-1])
            else:
                self.lining(max(set(p.mat[first:]), key=p.mat[first:].count), look=lambda i, j: mat((q[i][1] + q[i + 1][1]) / 2 if level else (i + 0.5) / (m - 1), (j + 0.5) * 360 / n), n=n)
        far = [0.0]
        for a, b in zip(q, q[1:]):
            far.append(far[-1] + math.dist(a[:2], b[:2]))
        thick = max(v[2] for v in q)
        for k in range(1, hoops + 1):
            i = min(range(m), key=lambda j: abs(far[j] - far[-1] * k / (hoops + 1)))
            if 0 < i < m - 1 and q[i][2] > 0.3 * thick:
                self.hoop(i)

    def lining(self, mat, k=0.80, look=None, n=0):
        """The pieces of a round body are flat, so hair cracks stay between them. Paper of the same colour in its middle closes them.
        look: the colour of every piece, if there is more than one; n: how many pieces go once round it."""
        p, q = self.p, self.q
        thick = max(v[2] for v in q)
        on = [i for i in range(len(q)) if q[i][2] > 0.3 * thick]
        on = range(on[0], on[-1] + 1)
        if look and any(look(i, j) != mat for i in on[:-1] for j in range(n // 2)):
            to = lambda i, j: self._at(i, math.acos(max(-k, min(k, math.cos(math.tau * j / n)))))
            for i in on[:-1]:
                a = 0
                while a < n // 2:
                    b = a + 1
                    while b < n // 2 and look(i, b) == look(i, a):
                        b += 1
                    v = [(x, self.y, z) for x, _, z in (to(i, a), to(i, b), to(i + 1, b), to(i + 1, a))]
                    if abs(math.cos(math.tau * a / n) - math.cos(math.tau * b / n)) > 1e-6 and math.dist(v[0], v[1]) > 1e-4 and math.dist(v[2], v[3]) > 1e-4:
                        turn = sum(c[0] * d[2] - d[0] * c[2] for c, d in zip(v, v[1:] + v[:1]))
                        w = p.pts(v if turn > 0 else v[::-1])
                        p.face(w, look(i, a)); p.wires += [(c, d, QUIET) for c, d in zip(w, w[1:] + w[:1])]
                    a = b
            return
        side = [self._at(i, 0.0, k) for i in on] + [self._at(i, math.pi, k) for i in reversed(on)]
        i = p.pts(side)
        for t in tessellate_polygon([[Vector((v[0], v[2], 0)) for v in side]]):
            a, b, c = (side[j] for j in t)
            up = (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0]) > 0
            p.face([i[j] for j in (t if up else t[::-1])], mat)
        p.wires += [(u, v, QUIET) for u, v in zip(i, i[1:] + i[:1])]

    def _moved(self, p, c):
        return p.move @ c

    def _at(self, i, w, k=1.0, out=0.0):
        q = self.q
        x, z, h, d = q[i]
        a, b = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
        tx, tz = b[0] - a[0], b[1] - a[1]
        r = math.hypot(tx, tz) or 1.0
        nx, nz = -tz / r * self.way, tx / r * self.way
        return (x + nx * (h * k + out) * math.cos(w), self.y - (d * k + out) * math.sin(w), z + nz * (h * k + out) * math.cos(w))

    def hoop(self, i, weight=None, a0=-30, a1=210):
        self.p.wire([self._at(i, math.radians(a), 1.0, 0.012) for a in range(a0, a1 + 1, 20)], weight or self.weight)

    def on(self, u, w, out=0.014):
        """The point so far along it that looks that way."""
        t = min(max(u, 0.0), 0.9999) * (len(self.q) - 1)
        i, k = int(t), t - int(t)
        a, b = Vector(self._at(i, math.radians(w), 1.0, out)), Vector(self._at(i + 1, math.radians(w), 1.0, out))
        return tuple(a.lerp(b, k))

    def line(self, pts, weight=0.8):
        """Ink on the paper, through these points (u, w)."""
        self.p.wire([self.on(u, w) for u, w in (smooth(pts, 4) if len(pts) > 2 else pts)], weight)

    def near(self, x, z):
        """How deep the paper lies at a spot of the picture, on the side one sees."""
        m, off = len(self.q) - 1, lambda v: math.hypot(v[0] - x, v[2] - z)
        _, i, a = min((off(self._at(i, math.radians(a))), i, a) for i in range(m + 1) for a in range(6, 175, 8))
        return min((off(v), v[1]) for v in (self.on((i + d / 8) / m, a + e, 0.0) for d in range(-8, 9) for e in range(-8, 9)))[1]       # in steps this small, or a line has teeth when it is seen from below

    def ink(self, pts, weight=0.9, out=0.03):
        """The same as line, but through points (x, z) of the picture."""
        self.p.wire([(x, self.near(x, z) - out, z) for x, z in pts], weight)

    def dab(self, u, w, r, mat, out=0.03, n=20, squash=1.0):
        """A round spot that lies on it, turned to us."""
        x, y, z = self.on(u, w, out)
        self.p.mark([(x + r * a, z + r * squash * b) for a, b in circle(0, 0, 1, n)], y, mat)
        return x, y, z


def ball(p, x, z, r, mat, y=0.0, deep=None, way=1, high=None, n=18, hoops=3, weight=0.42, step=15, **how):
    """A round lantern. high: half as high, deep: half as deep."""
    h, d = high or r, deep or r * 0.8
    return Skin(p, [(x, z + h * math.sin(math.radians(a)), max(r * math.cos(math.radians(a)), 0.01), max(d * math.cos(math.radians(a)), 0.01)) for a in range(-90, 91, step)],
                mat, y, way, n, 1, hoops, weight, (0, 0), **how)


def placed(s, way):
    """Points of a float, drawn round x = 0 and looking to the right, in the bay on this side. way: -1 it looks to the left."""
    c = mx(s, MID)
    return lambda q: [(c + way * v[0], *v[1:]) for v in q]


def plate(p, q, y0, y1, mat, n=0, closed=True, side=None):
    """Paper on a flat frame. n: its corners are rounded, so many points between two of them."""
    p.extrude(smooth(q, n, closed)[:-1] if n else q, "xz", y0, y1, mat, side=side)


def cart(S, s, half=2.35, wheels=(-1, 1), x=None, y=-0.95):
    """The low cart a float stands on. y: its front."""
    x = x or mx(s, MID)
    with S.part(f"cart {s}", sun=0) as p:
        p.box(x - half, x + half, y, 1.20, DECK - 0.17, DECK, RED, top=BOARD); p.box(x - half + 0.12, x + half - 0.12, y + 0.15, 1.10, DECK - 0.30, DECK - 0.17, BOARD, skip="t")
        for w in wheels:
            u = x + w * (half - 0.52)
            p.extrude(circle(u, 0.25, 0.25, 28), "xz", y - 0.13, y - 0.02, BEAM); p.mark(circle(u, 0.25, 0.075, 12), y - 0.13, "hall_cab", 0.01)


def inside(q, d):
    """The same line, so much further to the right of the way it goes."""
    out = []
    for i, (x, z) in enumerate(q):
        (a, b), (c, e) = q[max(i - 1, 0)], q[min(i + 1, len(q) - 1)]
        n = math.hypot(c - a, e - b) or 1.0
        out.append((x + (e - b) / n * d, z - (c - a) / n * d))
    return out


def crest(x, z, w, h, way=1):
    """The edge of a wave that breaks to the right: from its foot over its back to the tip, and back under it to the foot of the next one."""
    a = smooth([(0.0, 0.0), (0.10, 0.36), (0.34, 0.76), (0.72, 0.98), (1.12, 0.96), (1.40, 0.72), (1.46, 0.44)], 4)
    b = smooth([(1.46, 0.44), (1.30, 0.60), (1.06, 0.62), (0.88, 0.44), (0.90, 0.20), (1.12, 0.03), (1.50, 0.0)], 4)
    f = lambda q: [(x + u / 1.5 * w, z + v * h) for u, v in q]
    return f(a), f(b)


# ================================================================== the floats
def carp(S, s, way=1, c=LIT):
    """A carp that leaps through a wave."""
    A = placed(s, way)
    cart(S, s, 2.45)
    with S.part(f"wave behind {s}", sun=0) as p:
        up = [crest(-2.35, 0.95, 1.7, 1.15), crest(-0.65, 0.95, 1.6, 0.95), crest(0.95, 0.95, 1.6, 1.25)]
        p.extrude(A([(-2.35, DECK)] + [q for a, b in up for q in a + b[1:]] + [(2.55, DECK)]), "xz", 0.75, 0.88, c["blue"])
        for a, _ in up:
            stroke(p, A(inside(a, 0.07)), 0.12, 0.745, FOAM[c is LIT])
    with S.part(f"carp {s}", sun=0) as p:
        bar(p, A([(0.1, DECK), (0.1, 1.9)]), 0.16, -0.05, 0.11, RED)
        red = lambda u, w: c["red"] if (0.32 < u < 0.47 or 0.60 < u < 0.74) and not 105 < w < 300 else c["paper"]
        body = Skin(p, A([(-1.72, 1.52, 0.20, 0.13), (-1.25, 1.62, 0.40, 0.28), (-0.55, 1.98, 0.74, 0.52), (0.25, 2.46, 0.95, 0.68), (1.02, 2.86, 0.92, 0.68), (1.62, 3.08, 0.70, 0.54), (1.98, 3.18, 0.44, 0.36)]), red, 0.0, way, hoops=0)
        for i in range(6):                                                 # scales
            for j in range(4):
                u, w = 0.27 + i * 0.066, 32 + j * 34 + (17 if i % 2 else 0)
                body.line([(u + 0.018, w - 16), (u - 0.012, w - 10), (u - 0.024, w), (u - 0.012, w + 10), (u + 0.018, w + 16)], 0.62)
        body.line([(0.735, 18), (0.715, 45), (0.71, 75), (0.72, 105), (0.74, 135), (0.765, 155)], 1.1)          # the gill
        body.line([(0.765, 30), (0.75, 52), (0.745, 75), (0.753, 100), (0.77, 122)], 0.6)
        x, y, z = body.dab(0.86, 62, 0.20, c["gold"], 0.05); p.mark(circle(x, z, 0.115, 16), y, INK, 0.02); p.mark(circle(x + 0.04 * way, z + 0.05, 0.035, 8), y, c["paper"], 0.03)
        body.line([(0.965, 40), (0.945, 80), (0.955, 120)], 0.9)          # the mouth
        for q in ([(2.12, 3.02), (2.34, 2.92), (2.42, 2.70), (2.34, 2.50)], [(2.02, 2.88), (2.14, 2.66), (2.12, 2.44), (1.98, 2.30)]):
            p.wire([(u, -0.42, v) for u, v in A(smooth(q, 6))], 1.5)
    with S.part(f"fins {s}", sun=0) as p:
        tail = [(-1.60, 1.42), (-1.62, 1.70), (-1.95, 2.20), (-2.52, 2.68), (-2.42, 2.12), (-2.22, 1.62), (-2.42, 1.22), (-2.60, 0.72), (-2.02, 0.98)]
        plate(p, A(tail), -0.05, 0.05, c["red"], 4)
        for a, b in (((-1.72, 1.66), (-2.34, 2.42)), ((-1.74, 1.60), (-2.26, 2.02)), ((-1.74, 1.50), (-2.30, 1.24)), ((-1.70, 1.44), (-2.36, 0.88))):
            p.wire([(u, -0.06, v) for u, v in A([a, b])], 0.55)
        back = [(-0.98, 2.30), (-0.86, 2.86), (-0.42, 3.36), (0.30, 3.80), (0.78, 3.98), (0.86, 3.62), (0.46, 3.18), (-0.30, 2.66)]
        plate(p, A(back), 0.02, 0.10, c["red"], 4)
        for a, b in (((-0.72, 2.54), (-0.66, 3.02)), ((-0.36, 2.78), (-0.22, 3.40)), ((0.04, 3.06), (0.24, 3.66)), ((0.42, 3.30), (0.62, 3.84))):
            p.wire([(u, 0.012, v) for u, v in A([a, b])], 0.55)
        plate(p, A([(0.98, 2.22), (0.60, 1.62), (0.02, 1.34), (0.10, 1.74), (0.42, 2.24), (0.70, 2.46)]), -0.86, -0.78, c["red"], 4)
        for a, b in (((0.72, 2.16), (0.22, 1.56)), ((0.62, 2.28), (0.22, 1.86))):
            p.wire([(u, -0.868, v) for u, v in A([a, b])], 0.55)
    with S.part(f"wave before {s}", sun=0) as p:
        up = [crest(-2.45, 0.72, 1.75, 0.92), crest(-0.70, 0.72, 1.75, 0.80), crest(1.05, 0.72, 1.45, 0.92)]
        p.extrude(A([(-2.45, DECK)] + [q for a, b in up for q in a + b[1:]] + [(2.5, DECK)]), "xz", -0.93, -0.80, c["blue"])
        for a, b in up:
            stroke(p, A(inside(a, 0.08)), 0.14, -0.935, FOAM[c is LIT])
        for k in (-1.95, -0.2, 1.45):
            p.wire([(u, -0.94, v) for u, v in A(smooth([(k - 0.35, 0.62), (k - 0.10, 1.0), (k + 0.22, 1.16)], 4))], 0.6)


def moon(S, s, way=1, c=LIT):
    """The full moon, and a rabbit that looks up from its cloud."""
    A = placed(s, way)
    cart(S, s, 2.2)
    with S.part(f"moon {s}", sun=0) as p:
        x, = A([(0.35, 0)])
        ball(p, x[0], 2.80, 1.92, c["gold"], 0.35, 0.72, way, n=40, hoops=5, weight=0.38, step=6)
        for q in (-0.9, 0.9):
            bar(p, A([(0.35 + q, DECK), (0.35 + q * 0.8, 1.35)]), 0.14, 0.30, 0.44, RED)
    puffs = [(-2.45, 0.74), (-2.52, 1.02), (-2.22, 1.24), (-1.92, 1.20), (-1.70, 1.50), (-1.22, 1.56), (-0.92, 1.28), (-0.62, 1.34), (-0.30, 1.14), (0.10, 1.20), (0.42, 0.98), (0.95, 1.06), (1.28, 0.86), (1.85, 0.92), (2.25, 0.72), (2.20, DECK), (-2.30, DECK)]
    with S.part(f"cloud {s}", sun=0) as p:
        top = smooth(puffs[:15], 4)
        p.extrude(A(top + puffs[15:]), "xz", -0.55, -0.40, c["blue"]); stroke(p, A(inside(top, 0.07)), 0.12, -0.555, FOAM[c is LIT])
        for q in ([(-1.72, 0.78), (-1.25, 0.96), (-0.92, 0.82), (-1.05, 0.66)], [(0.30, 0.66), (0.72, 0.80), (1.05, 0.68)]):
            stroke(p, A(smooth(q, 4)), 0.07, -0.56, FOAM[c is LIT])
    with S.part(f"rabbit {s}", sun=0) as p:
        k, X, Z = 1.18, -1.05, 1.18
        at = lambda q: A([(X + v[0] * k, Z + v[1] * k, *[w * k for w in v[2:]]) for v in q])
        for q, y in (([(0.40, 1.30), (0.10, 1.72), (-0.22, 2.16), (-0.40, 2.12), (-0.36, 1.72), (0.02, 1.22)], -0.50), ([(0.62, 1.40), (0.52, 1.86), (0.34, 2.36), (0.14, 2.38), (0.10, 1.98), (0.26, 1.36)], -0.78)):
            plate(p, at(q), y, y + 0.10, c["paper"], 4)
        plate(p, at([(0.50, 1.52), (0.42, 1.88), (0.28, 2.20), (0.20, 2.18), (0.22, 1.90), (0.32, 1.50)]), -0.80, -0.785, c["red"], 4)
        ball(p, *at([(-0.86, 0.42)])[0], 0.20 * k, c["paper"], -0.60, 0.16, way, hoops=0)
        Skin(p, at([(-0.62, 0.46, 0.34, 0.28), (-0.30, 0.58, 0.47, 0.40), (0.12, 0.66, 0.48, 0.40), (0.42, 0.86, 0.34, 0.30)]), c["paper"], -0.60, way, hoops=4)
        plate(p, at([(-0.46, 0.02), (-0.62, 0.26), (-0.46, 0.58), (-0.14, 0.60), (0.10, 0.34), (0.40, 0.14), (0.42, 0.02)]), -1.22, -1.08, c["paper"], 3)
        plate(p, at([(0.36, 0.56), (0.52, 0.30), (0.62, 0.02), (0.88, 0.02), (0.82, 0.14), (0.74, 0.40), (0.62, 0.66)]), -1.12, -1.0, c["paper"], 3)
        head = Skin(p, at([(0.34, 1.14, 0.30, 0.28), (0.58, 1.24, 0.36, 0.32), (0.86, 1.28, 0.22, 0.20)]), c["paper"], -0.66, way, hoops=0)
        x, y, z = head.dab(0.62, 72, 0.085 * k, c["red"], 0.04); p.mark(circle(x, z, 0.045 * k, 10), y, INK, 0.012)
        head.dab(0.95, 85, 0.045 * k, INK, 0.03)


def octopus(S, s, way=1, c=LIT):
    """An octopus that pours tea."""
    A = placed(s, way)
    cart(S, s, 2.3)
    with S.part(f"arms behind {s}", sun=0) as p:
        for q, r in (([(-0.5, 1.35), (-1.2, 1.45), (-1.85, 1.30), (-2.22, 1.60), (-2.05, 1.95), (-1.80, 1.85)], 0.22), ([(0.4, 1.4), (1.3, 1.30), (2.0, 0.95), (2.42, 1.15), (2.3, 1.5), (2.05, 1.4)], 0.22)):
            p.tube([(u, 0.45, v) for u, v in A(smooth(q, 5))], r, c["red"], 16, r2=0.07)
    with S.part(f"octopus {s}", sun=0) as p:
        band = lambda z, w: c["paper"] if 2.36 < z < 2.70 else c["red"]
        Skin(p, A([(0.0, 1.02, 0.72, 0.56), (0.0, 1.45, 0.90, 0.68), (0.0, 1.95, 1.02, 0.80), (0.0, 2.36, 1.14, 0.90), (0.0, 2.70, 1.28, 0.98), (0.0, 3.16, 1.40, 1.0)]), band, 0.1, way, n=32, hoops=8, dome=(0.3, 0.94), level=True)
        e = way
        for u in (-0.42, 0.42):
            x, = A([(u, 0)])
            p.extrude(circle(x[0], 1.88, 0.31, 26), "xz", -0.86, -0.50, c["paper"]); p.mark(circle(x[0] + 0.05 * e, 1.85, 0.165, 18), -0.86, INK, 0.01); p.mark(circle(x[0] + 0.10 * e, 1.93, 0.05, 8), -0.86, c["paper"], 0.02)
        for u in (-0.95, -0.35, 0.30, 0.90):                               # dots on the band
            x, = A([(u, 0)])
            y = 0.1 - math.sqrt(max(0.0, 1 - (u / 1.22) ** 2)) * 0.95
            p.mark(circle(x[0], 2.53, 0.10, 16), y - 0.05, c["blue"], 0.0)
        x, = A([(0.0, 0)])
        p.extrude(circle(x[0] + 0.04 * e, 1.40, 0.155, 18), "xz", -0.84, -0.45, c["gold"]); p.mark(circle(x[0] + 0.05 * e, 1.40, 0.085, 14), -0.84, INK, 0.01)
        k = A([(-1.10, 2.62), (-1.55, 2.98), (-1.70, 2.78), (-1.42, 2.56), (-1.72, 2.40), (-1.60, 2.18), (-1.10, 2.44)])     # the knot of its headband
        p.extrude(k, "xz", 0.0, 0.10, c["paper"])
    with S.part(f"arms {s}", sun=0) as p:
        arms = (([(-0.45, 1.25), (-0.95, 1.10), (-1.35, 0.70), (-1.95, 0.72), (-2.12, 1.05), (-1.86, 1.22), (-1.70, 1.05)], 0.25, -0.55),
                ([(0.10, 1.15), (0.10, 0.82), (-0.30, 0.66), (-0.82, 0.72), (-0.90, 1.0), (-0.66, 1.06)], 0.23, -0.72),
                ([(0.45, 1.25), (0.80, 0.98), (1.10, 0.68), (1.62, 0.72), (1.78, 1.0), (1.52, 1.12)], 0.24, -0.66),
                ([(0.70, 1.55), (1.28, 1.62), (1.72, 2.05), (1.78, 2.62), (1.98, 3.02), (2.18, 3.00)], 0.25, -0.60))
        for q, r, y in arms:
            way_ = A(smooth(q, 5))
            m = len(way_)
            deep = [y + (0.25 - y) * max(0.0, 1 - i / 6) ** 2 for i in range(m)]
            p.tube([(u, d, v) for (u, v), d in zip(way_, deep)], r, c["red"], 16, r2=0.07)
            for i in range(6, m - 3, 4):                                   # suckers along its underside
                t = i / (m - 1)
                k = r + (0.07 - r) * t
                p.mark(circle(way_[i][0], way_[i][1], k * 0.42, 10), y - k * 1.0, c["paper"], 0.012)
    with S.part(f"teapot {s}", sun=0) as p:
        x, z = 1.62, 3.42
        f = lambda q: A([(x + u, z + v) for u, v in q])
        ball(p, *f([(0, 0)])[0], 0.62, lambda u, w: c["paper"] if 0.40 < u < 0.62 else c["blue"], -0.62, 0.50, way, 0.50, 28, 0, step=10)
        plate(p, f([(-0.48, -0.10), (-0.92, 0.14), (-1.08, 0.46), (-0.96, 0.50), (-0.78, 0.30), (-0.46, 0.20)]), -1.02, -0.86, c["blue"], 3)
        p.tube([(u, -0.62, v) for u, v in f(smooth([(-0.36, 0.34), (-0.32, 0.86), (0.10, 1.02), (0.46, 0.82), (0.46, 0.30)], 4))], 0.05, c["gold"], 8)
        ball(p, *f([(0, 0.52)])[0], 0.13, c["gold"], -0.62, 0.12, way, 0.10, 14, 0)
    with S.part(f"cup {s}", sun=0) as p:
        q = A([(-1.98, 2.00)])[0]
        p.lathe(q[0], 0.40, [(0.16, q[1]), (0.30, q[1] + 0.16), (0.33, q[1] + 0.40)], c["blue"], 18); p.lathe(q[0], 0.40, [(0.335, q[1] + 0.30), (0.34, q[1] + 0.40)], c["paper"], 18)


def cat(S, s, way=1, c=LIT):
    """A cat asleep on its cushion."""
    A = placed(s, way)
    cart(S, s, 2.45)
    with S.part(f"cushion {s}", sun=0) as p:
        q = [(-2.44, 1.04), (-2.05, 0.94), (-1.0, 0.98), (1.0, 0.98), (2.05, 0.94), (2.44, 1.04), (2.33, 0.76), (2.44, 0.48), (2.05, 0.51), (0.0, 0.48), (-2.05, 0.51), (-2.44, 0.48), (-2.33, 0.76)]
        plate(p, A(q), -0.80, 1.12, c["leaf"], 4)
        for u in (-1.6, -0.8, 0.0, 0.8, 1.6):
            p.mark(A([(u - 0.13, 0.70), (u, 0.59), (u + 0.13, 0.70), (u, 0.81)]), -0.80, c["paper"], 0.012)
    with S.part(f"cat {s}", sun=0) as p:
        def coat(u, w):
            if 0.20 < u < 0.40 and not 100 < w < 290:
                return c["gold"]
            return INK if 0.52 < u < 0.66 and not 80 < w < 290 else c["paper"]
        body = Skin(p, A([(-1.95, 1.62, 0.55, 0.50), (-1.45, 1.95, 1.02, 0.78), (-0.65, 2.15, 1.28, 0.92), (0.20, 2.05, 1.18, 0.88)]), coat, 0.25, way, n=28, hoops=7)
        body.line([(0.20, 95), (0.26, 120), (0.33, 142)], 0.9)             # the hind leg
        head = Skin(p, A([(0.86, 1.70, 0.78, 0.62), (1.10, 1.71, 0.82, 0.66), (1.34, 1.72, 0.83, 0.67), (1.58, 1.71, 0.82, 0.66), (1.82, 1.70, 0.78, 0.62)]),
                    lambda u, w: c["gold"] if u > 0.60 and not 70 < w < 300 else c["paper"], -0.42, way, n=28, hoops=0, dome=(0.62, 0.62))
        for u, m in ((0.72, c["paper"]), (1.88, c["gold"])):               # ears
            e = 1 if u > 1 else -1                                         # which way is out
            q = [(u + 0.30 * e, 2.20), (u + 0.19 * e, 2.62), (u + 0.04 * e, 2.86), (u - 0.19 * e, 2.62), (u - 0.31 * e, 2.20)][::-e]
            foot = [(u - 0.31 * e, 1.95), (u + 0.12 * e, 1.95)][::-e]      # it reaches down into the head, so that its foot is never seen
            p.extrude(A(q + foot), "xz", -0.62, -0.42, m)
            v = [(a * 0.55 + (u + 0.0) * 0.45, 2.24 + (b - 2.2) * 0.62) for a, b in q]
            p.mark(A(v), -0.62, c["red"], 0.012)
        f = lambda q, w, m=INK: stroke(p, A(smooth(q, 5)), w, -1.10, m)
        f([(0.72, 1.70), (0.86, 1.58), (1.04, 1.58), (1.16, 1.70)], 0.075); f([(1.48, 1.70), (1.60, 1.58), (1.78, 1.58), (1.92, 1.70)], 0.075)
        p.mark(A([(1.24, 1.50), (1.42, 1.50), (1.33, 1.38)]), -1.10, c["red"], 0.012)
        f([(1.12, 1.30), (1.22, 1.24), (1.33, 1.34), (1.44, 1.24), (1.54, 1.30)], 0.05)
        for z, d in ((1.44, 0.10), (1.34, 0.0)):
            for a, b in ((0.86, 0.30), (1.80, 2.38)):
                p.wire([(u, -1.08, v) for u, v in A([(a, z), (b, z + d)])], 0.7)
        q = A(smooth([(-1.80, 0.40, 1.74), (-2.16, 0.12, 1.66), (-2.36, -0.26, 1.42), (-2.28, -0.70, 1.10), (-1.86, -0.92, 0.98), (-1.10, -0.92, 1.02), (-0.30, -0.92, 1.05), (0.10, -0.90, 1.12)], 5))
        p.tube(q[:-5], 0.18, c["paper"], 16)
        Skin(p, [(x, z, 0.186, 0.186) for x, _, z in q[-6:]], c["gold"], -0.915, way, n=16, steps=1, hoops=0, dome=(0, 1.0))      # the tip of its tail
        stroke(p, A(smooth([(0.36, 1.18), (0.80, 0.98), (1.40, 0.95), (1.98, 1.12)], 12)), 0.14, -0.99, c["red"])
        x, z = A([(1.30, 0.86)])[0]
        hush(p, lambda a, b: max(a[1], b[1]) < -0.95 and max(math.hypot(v[0] - x, v[2] - z) for v in (a, b)) < 0.19)      # the collar goes on behind the bell
        ball(p, x, z, 0.17, c["gold"], -1.06, 0.14, way, hoops=0)


def whale(S, s, way=1, c=OUT):
    """A whale asleep, with a fountain of paper."""
    A = placed(s, way)
    cart(S, s, 2.3)
    with S.part(f"cradle {s}", sun=0) as p:
        for u in (-0.75, 1.15):
            q = [(u - 0.42, DECK), (u + 0.42, DECK), (u + 0.55, 1.05), (u + 0.30, 0.92), (u - 0.30, 0.92), (u - 0.55, 1.05)]
            p.extrude(A(q), "xz", -0.62, -0.46, BEAM); p.extrude(A(q), "xz", 0.60, 0.76, BEAM)
    with S.part(f"whale {s}", sun=0) as p:
        skin = lambda u, w: c["paper"] if 124 < w < 260 and 0.30 < u else c["blue"]
        body = Skin(p, A([(-2.05, 2.96, 0.06, 0.04), (-1.84, 2.42, 0.22, 0.18), (-1.38, 1.98, 0.50, 0.42), (-0.60, 1.86, 0.88, 0.72), (0.35, 1.98, 1.12, 0.90), (1.10, 2.00, 1.12, 0.90)]), skin, 0.05, way, n=32, hoops=9, dome=(0.8, 1.12))
        for w in (128, 142, 156):
            body.line([(0.40 + 0.03 * k, w) for k in range(17)], 0.6)
        body.ink(A(smooth([(0.72, 1.76), (0.98, 1.50), (1.45, 1.40), (1.90, 1.48), (2.12, 1.60)], 5)), 1.0)       # its mouth
        body.ink(A(smooth([(0.84, 2.02), (0.95, 1.92), (1.10, 1.92), (1.21, 2.02)], 5)), 1.3)                     # its eye is shut
        for a, b in ((0.63, 58), (0.55, 68), (0.47, 60), (0.40, 74), (0.52, 84)):       # far enough down that none of them ever sticks out over its back
            body.dab(a, b, 0.07, c["paper"], 0.02, 12)
        plate(p, A([(0.35, 1.55), (0.18, 1.05), (-0.28, 0.72), (-0.42, 0.92), (-0.28, 1.35), (-0.02, 1.66)]), -0.98, -0.88, c["blue"], 4)
        for e in ([(-2.04, 2.84), (-2.32, 3.04), (-2.48, 3.58), (-2.14, 3.54), (-1.98, 3.16)], [(-2.08, 2.84), (-1.86, 3.16), (-1.50, 3.52), (-1.30, 3.36), (-1.50, 2.98), (-1.86, 2.76)]):
            plate(p, A(e), -0.20, -0.10, c["blue"], 4)
    with S.part(f"fountain {s}", sun=0) as p:
        for q, m in (([(0.62, 3.0), (0.60, 3.6), (0.30, 4.15), (-0.20, 4.25), (-0.45, 3.95), (-0.30, 3.72)], "blue"), ([(0.72, 3.0), (0.74, 3.7), (1.04, 4.2), (1.52, 4.25), (1.76, 3.95), (1.62, 3.72)], "blue"),
                     ([(0.64, 3.0), (0.60, 3.5), (0.28, 3.78), (0.02, 3.62), (0.08, 3.42)], "paper"), ([(0.70, 3.0), (0.74, 3.5), (1.06, 3.78), (1.30, 3.62), (1.24, 3.42)], "paper")):
            stroke(p, A(smooth(q, 5)), 0.13, 0.0 if m == "paper" else 0.03, c[m])


def crane(S, s, way=1, c=OUT):
    """A crane with spread wings."""
    A = placed(s, way)
    cart(S, s, 1.8)
    with S.part(f"legs {s}", sun=0) as p:
        for u in (-0.17, 0.17):
            bar(p, A([(u, DECK), (u * 0.8, 1.55)]), 0.075, 0.08, 0.15, c["gold"])
        plate(p, A([(-0.20, 1.86), (-0.62, 1.30), (-0.58, 0.86), (-0.26, 1.04), (0.0, 0.74), (0.26, 1.04), (0.58, 0.86), (0.62, 1.30), (0.20, 1.86)]), 0.22, 0.30, c["blue"], 0)
    k = 0.84                                                               # how far the wings reach
    with S.part(f"wings {s}", sun=0) as p:
        for e in (-1, 1):
            n = 7
            for i in range(n):                                             # feathers, the outermost first
                t = i / (n - 1)
                a = math.radians(26 - 112 * t ** 0.9)
                bx, bz = 1.72 - 1.42 * t, 3.66 - 0.95 * t ** 1.2
                long = 1.02 + 0.46 * math.sin(math.pi * min(1.0, 0.25 + t * 0.85))
                ux, uz = math.cos(a), math.sin(a)
                f = lambda u, v: (e * (bx + ux * u - uz * v) * k, bz + uz * u + ux * v)
                w, y = 0.235, 0.42 - 0.035 * i
                p.extrude(A([f(-0.2, -w * 0.4), f(long * 0.60, -w), f(long - 0.18, -w), f(long - 0.03, -w * 0.55), f(long, 0), f(long - 0.03, w * 0.55), f(long - 0.18, w), f(long * 0.60, w), f(-0.2, w * 0.4)]), "xz", y, y + 0.03, c["paper"])
                p.mark(A([f(long * 0.60, -w + 0.012), f(long - 0.18, -w + 0.012), f(long - 0.03, -w * 0.52), f(long - 0.01, 0), f(long - 0.03, w * 0.52), f(long - 0.18, w - 0.012), f(long * 0.60, w - 0.012)]), y, c["blue"], 0.006)
            q = [(0.0, 1.95), (0.0, 2.70), (0.34, 3.18), (0.95, 3.76), (1.58, 4.10), (2.06, 4.12), (2.10, 3.86), (1.74, 3.48), (1.32, 3.20), (1.04, 2.86), (0.72, 2.56), (0.46, 2.05)]
            plate(p, A([(e * u * k, v) for u, v in q]), 0.02, 0.10, c["paper"], 3)
            for g in (((0.56, 2.66), (0.86, 3.10), (1.36, 3.56), (1.86, 3.88)),):
                p.wire([(u, 0.012, v) for u, v in A(smooth([(e * a * k, b) for a, b in g], 4))], 0.55)
    with S.part(f"crane {s}", sun=0) as p:
        Skin(p, A([(0.0, 1.70, 0.46, 0.44), (0.0, 2.05, 0.50, 0.48), (0.02, 2.45, 0.40, 0.40), (0.08, 2.84, 0.21, 0.21)]), lambda z, w: c["blue"] if z < 1.62 else c["paper"], -0.10, way, n=28, hoops=6, dome=(1.0, 0.3), level=True)
        neck = smooth([(0.08, 2.80), (0.05, 3.16), (0.18, 3.48), (0.44, 3.72), (0.52, 4.00), (0.38, 4.24)], 5)
        p.tube([(u, -0.12, v) for u, v in A(neck[:7])], 0.18, c["paper"], 16, r2=0.165); p.tube([(u, -0.12, v) for u, v in A(neck[6:-3])], 0.165, c["blue"], 16, r2=0.13)
        Skin(p, A([(0.34, 4.30, 0.18, 0.17), (0.48, 4.31, 0.185, 0.17), (0.60, 4.29, 0.13, 0.12)]), lambda u, w: c["red"] if not 72 < w < 288 else c["paper"], -0.14, way, n=20, hoops=0)
        p.extrude(A([(0.68, 4.36), (1.34, 4.14), (0.68, 4.20)]), "xz", -0.18, -0.10, c["gold"])
        p.mark(circle(A([(0.52, 0)])[0][0], 4.27, 0.042, 12), -0.34, INK, 0.0)


def drum(S, s, way=1, c=OUT):
    """A great drum in its frame, and the two sticks for it."""
    A = placed(s, way)
    x0 = mx(s, MID)
    cart(S, s, 2.35)
    with S.part(f"frame of the drum {s}", sun=0) as p:
        for y0, y1 in ((-0.78, -0.56), (0.92, 1.14)):
            for e in (-1, 1):
                a, b = sorted((x0 + e * 1.86, x0 + e * 2.12))
                p.box(a, b, y0, y1, DECK, 4.10, RED)
                p.box(a - 0.06, b + 0.06, y0 - 0.05, y1 + 0.05, DECK, DECK + 0.26, "hall_cab")
        for e in (-1, 1):
            a, b = sorted((x0 + e * 1.90, x0 + e * 2.08))
            p.box(a, b, -0.56, 0.92, 1.0, 1.2, RED); p.box(a, b, -0.56, 0.92, 3.7, 3.9, RED)
        top = [(-2.42, 4.34), (-2.30, 4.10), (-1.6, 4.02), (1.6, 4.02), (2.30, 4.10), (2.42, 4.34), (2.30, 4.40), (1.7, 4.30), (-1.7, 4.30), (-2.30, 4.40)]       # no longer than this, or a tip looks out behind the post
        p.extrude([(x0 + u, v) for u, v in top], "xz", -0.86, -0.50, RED); p.extrude([(x0 + u, v) for u, v in top], "xz", 0.86, 1.18, RED)
        for y0 in (-0.80, 0.96):
            p.box(x0 - 1.86, x0 + 1.86, y0, y0 + 0.16, 0.86, 1.06, RED)
    with S.part(f"drum {s}", sun=0) as p:
        g = math.radians(-34 * way)
        p.move = Matrix.Translation((x0, 0.18, 2.58)) @ Matrix.Rotation(g, 4, "Z")
        n, prof = 40, [(-1.12, 1.12), (-0.98, 1.17), (-0.62, 1.29), (-0.2, 1.36), (0.2, 1.36), (0.62, 1.29), (0.98, 1.17), (1.12, 1.12)]
        Skin(p, [(u, 0.0, r, r) for u, r in prof], "hall_cab" if c is LIT else "fest_wood", 0.0, 1, n, 1, 0, dome=(0, 0))
        low = [math.radians(a) for a in range(126, 199, 9)]                # its own shadow, with a clean edge from end to end
        ring = [p.pts([(u, -(r + 0.05) * math.sin(a), (r + 0.05) * math.cos(a)) for a in low]) for u, r in prof[:1] + prof[1:-1] + prof[-1:]]
        for a, b in zip(ring, ring[1:]):
            for k in range(len(low) - 1):
                p.face((a[k + 1], b[k + 1], b[k], a[k]), "hall_shade", True)
        p.wires += [(u, v, QUIET) for r in ring for u, v in zip(r, r[1:])] + [(u, v, QUIET) for a, b in zip(ring, ring[1:]) for u, v in ((a[0], b[0]), (a[-1], b[-1]))]
        for e in (-1, 1):                                                  # the skins, and the ropes that hold them
            q = circle(0, 0, 1.12, n)
            i = p.pts([(e * 1.125, u, v) for u, v in q])
            p.face(i if e > 0 else i[::-1], c["paper"])
            Skin(p, [(e * u, 0.0, r, r) for u, r in ((0.90, 1.215), (1.13, 1.135))][::e], c["red"], 0.0, 1, n, 1, 0, dome=(0, 0))
            for k in range(16):
                a = math.tau * (k + 0.5) / 16
                u, v = 1.275 * math.cos(a), 1.275 * math.sin(a)
                if u < 0.5:
                    p.poly([(e * 0.80 + 0.05 * math.cos(t), u * 1.004 - 0.012, v * 1.004 + 0.05 * math.sin(t)) for t in (math.tau * m / 8 for m in range(8))], "ink")
        e = way                                                            # three commas on the skin one sees
        for k in range(3):
            t = math.tau * k / 3 + 0.5
            f = lambda u, v: (u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t))
            arc = lambda r0, r1, a0, a1, n=9: [((r0 + (r1 - r0) * i / n) * math.cos(math.radians(a0 + (a1 - a0) * i / n)), (r0 + (r1 - r0) * i / n) * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
            comma = circle(0.46, 0.0, 0.27, 14, 165, 372) + arc(0.75, 0.80, 14, 88) + arc(0.80, 0.44, 88, 34)[1:]
            i = p.pts([(e * 1.135, *f(u, v)) for u, v in comma])
            for a, b, d in tessellate_polygon([[Vector((u, v, 0)) for u, v in comma]]):
                q = [Vector(p.v[i[m]]) for m in (a, b, d)]
                nor = (q[1] - q[0]).cross(q[2] - q[0])
                p.face([i[m] for m in ((a, b, d) if nor.y < 0 else (d, b, a))], INK)
        p.move = Matrix.Identity(4)
    with S.part(f"what it hangs from {s}", sun=0) as p:
        for u in (-0.95, 0.95):
            p.box(x0 + u - 0.05, x0 + u + 0.05, 0.02, 0.12, 3.70, 4.05, "cloth_c")
            p.box(x0 + u - 0.12, x0 + u + 0.12, -0.50, 0.90, 4.05, 4.20, RED)


def umbrellas(S, s, way=1, c=LIT):
    """Three paper umbrellas over each other on one pole, with fringes and paper balls."""
    x0 = mx(s, MID)
    cart(S, s, 1.9)
    tiers = ((1.95, 2.52, 0.62, 28, ("red", "paper")), (3.02, 1.84, 0.50, 24, ("paper", "blue")), (3.90, 1.16, 0.40, 20, ("gold", "red")))
    with S.part(f"pole {s}", sun=0) as p:
        p.cyl((x0, 0.15, DECK), (x0, 0.15, 4.42), 0.11, RED, 14); ball(p, x0, 4.46, 0.15, c["gold"], 0.15, 0.15, hoops=0)
        p.lathe(x0, 0.15, [(0.62, DECK), (0.56, DECK + 0.22), (0.24, DECK + 0.34)], "hall_cab", 20)
    for t, (z, r, h, n, two) in enumerate(tiers):
        with S.part(f"umbrella {t} {s}", sun=0) as p:
            k = 0.52                                                       # so deep it is, as a share of its width
            at = lambda a, q, up: (x0 + r * q * math.cos(a), 0.15 + r * q * k * math.sin(a), z + h * up)
            prof = ((1.0, 0.0), (0.76, 0.34), (0.48, 0.66), (0.22, 0.90), (0.05, 1.0))
            rings = [p.pts([at(math.tau * j / n, q, up) for j in range(n)]) for q, up in prof]
            for i in range(len(prof) - 1):
                for j in range(n):
                    m = c["gold"] if i == 1 and t == 0 else c[two[(j // 2) % 2]]
                    p.face((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]), m, True)
            for j in range(0, n, 2):                                       # ribs
                p.wire([(u, v - 0.008, w + 0.008) for u, v, w in (at(math.tau * j / n, q, up) for q, up in prof)], 0.45)
            low = [p.pts([(u, v, w - 0.01) for u, v, w in (at(math.tau * j / n, q, up) for j in range(n))]) for q, up in ((1.0, 0.0), (0.05, 0.62))]
            for j in range(n):
                p.face((low[0][j], low[1][j], low[1][(j + 1) % n], low[0][(j + 1) % n]), c["paper"], True)
                if j % 2 == 0:
                    p.wire([tuple(Vector(p.v[low[k][j]]) + Vector((0, -0.004, -0.012))) for k in (0, 1)], 0.35)
        with S.part(f"fringe {t} {s}", sun=0) as p:
            a = [at(math.tau * j / n, 0.995, 0.0) for j in range(n)]
            for j in range(n):                                             # strips of paper along its front edge
                (u, v, w), (u2, v2, _) = a[j], a[(j + 1) % n]
                if v < 0.2:
                    d = (0.34, 0.28, 0.24)[t]
                    q = [(u, v, w), (u2, v2, w), (u2, v2, w - d), ((u + u2) / 2, (v + v2) / 2, w - d - 0.08), (u, v, w - d)]
                    p.poly(q[::-1] if u2 > u else q, c["paper"] if j % 2 else c["red" if two[0] != "red" else "gold"])
    with S.part(f"paper balls {s}", sun=0) as p:
        for u, y, z, m in ((-1.95, -0.62, 1.06, "gold"), (-0.98, -0.95, 0.92, "leaf"), (0.98, -0.95, 0.92, "blue"), (1.95, -0.62, 1.06, "gold")):
            p.wire([(x0 + u, y, 1.92), (x0 + u, y, z + 0.2)], 0.7)
            ball(p, x0 + u, z, 0.25, c[m], y, 0.22, hoops=3, n=16)


# ================================================================== the store behind: in the dark, with little colour
def lamp_ball(p, x, y, z, r=0.36, mat="fest_dim"):
    ball(p, x, z, r, mat, y, r, high=r * 1.08, n=14, hoops=3, weight=0.4)
    p.box(x - r * 0.4, x + r * 0.4, y - r * 0.4, y + r * 0.4, z + r * 1.02, z + r * 1.22, "frame"); p.box(x - r * 0.36, x + r * 0.36, y - r * 0.4, y + r * 0.4, z - r * 1.2, z - r * 1.02, "frame")


def coil(p, x, y, z, r=0.42):
    """A coil of rope that lies on the shelf."""
    for i in range(3):
        p.lathe(x, y, [(r * 0.92, z + i * 0.15), (r, z + i * 0.15 + 0.045), (r, z + i * 0.15 + 0.105), (r * 0.92, z + i * 0.15 + 0.15)], "wood_top", 18)


def shelves(S, low, high, x0=8.35, x1=13.65):
    """Two shelves behind the shaft, half a storey higher than the floors beside it, so that nobody takes them for a floor.
    low, high: what lies on them, (what, x) from the left."""
    y0, y1 = 4.7, BACK
    with S.part("shelves", sun=0, cast=0, fog=0.10, line=0.5) as p:
        for z, things in ((1.45, low), (3.55, high)):
            p.box(x0, x1, y0, y1, z - 0.14, z, BEAM, skip="kb"); p.box(x0, x1, y0 + 0.1, y1, z - 0.16, z - 0.14, "under", skip="kt")
            for x in (x0 + 0.35, x1 - 0.35):
                p.extrude([(y0 + 0.25, z - 0.14), (y1, z - 0.14), (y1, z - 0.62)], "yz", x - 0.05, x + 0.05, BOARD)
            for what, x in things:
                if what == "lantern":
                    lamp_ball(p, x, 5.35, z + 0.46)
                elif what == "small":
                    lamp_ball(p, x, 5.25, z + 0.33, 0.26)
                elif what == "rope":
                    coil(p, x, 5.35, z)
                elif what == "box":
                    p.box(x - 0.42, x + 0.42, 5.05, 5.85, z, z + 0.52, "wood_dark"); p.box(x - 0.45, x + 0.45, 5.02, 5.88, z + 0.52, z + 0.60, "wood_dark")
                    p.wire([(x, 5.04, z), (x, 5.04, z + 0.52)], 0.6)
                elif what == "rolls":
                    for u, v in ((-0.26, 0.13), (0.0, 0.13), (0.26, 0.13), (-0.13, 0.35), (0.13, 0.35)):
                        p.cyl((x + u, 4.95, z + v), (x + u, 5.9, z + v), 0.125, "cloth", 12, cap="stone")
                elif what == "umbrella":
                    for u in (-0.16, 0.12):
                        p.lathe(x + u, 5.5, [(0.03, z), (0.12, z + 0.30), (0.10, z + 1.0), (0.03, z + 1.15)], "banner" if u < 0 else "fest_indigo", 10)


# ================================================================== the open bays
def walkway(S, s, wall_y=3.6):
    """No float stands here: a wooden floor with a pale rim, and a wall of plaster between dark posts."""
    with S.part(f"walkway {s}", sun=0, floor=1) as p:
        p.slab(floor_plan(s, 0.0, wall_y), 0, 0.34, top="wood", side=BEAM, lip="lip", rim="edge")
        hush(p, lambda a, b: a[0] == b[0] == mx(s, L) and max(a[2], b[2]) < -0.3)      # or it shines through the rim of the platform beside it
    planks(S, f"boards of the walkway {s}", *sx(s, 0.0, L - 0.18), F + RIM, wall_y, sun=0)
    rim_again(S, f"rim of the walkway {s}", sx(s, *PIER))
    girder(S, s, -0.33, True)
    with S.part(f"wall of the walkway {s}", sun=0) as p:
        c, d = sx(s, 0.0, L - 0.32)
        p.box(c, d, wall_y, wall_y + 0.2, 0, HIGH, "plaster", skip="tb"); p.box(c, d, wall_y - 0.07, wall_y, 0, 0.92, BOARD, skip="kb")
        p.box(c, d, wall_y - 0.10, wall_y, 0.92, 1.04, BEAM, skip="k"); p.box(c, d, wall_y - 0.12, wall_y, 4.05, 4.30, BEAM, skip="k")
        for x in (3.72, 7.5):
            u, v = sorted((mx(s, x - 0.13), mx(s, x + 0.13)))
            p.box(u, v, wall_y - 0.13, wall_y, 0, HIGH, BEAM, skip="tbk")
        for i in range(1, 8):
            x = mx(s, 3.72 + i * 0.475)
            p.wire([(x, wall_y - 0.08, 0.02), (x, wall_y - 0.08, 0.90)], 0.4)


def planks(S, name, x0, x1, y0, y1, z=0.0, step=0.62, **how):
    """The joints between the boards of a floor. They run along it. End them a little before the floor does: a line is drawn a bit longer
    than it is, and from below that bit would stand out into the air."""
    with S.part(name, **{**dict(sun=0, floor=1, cast=0), **how}) as p:
        n = round((y1 - y0) / step)
        for i in range(1, n):
            y = y0 + (y1 - y0) * i / n
            p.wire([(x0, y, z + 0.006), (x1, y, z + 0.006)], 0.42)


def paper_lamp(S, name, x, y, top, r=0.42, cord=0.4, wall_y=None, floor=True, k=1.0, ends=(-9.0, 31.0)):
    """A round paper lamp that is lit from dusk on, and its light. wall_y: how deep the wall behind it stands. ends: from which x to which
    there is a floor and a wall for it to fall on."""
    z = top - cord - r * 1.1
    with S.part(name, sun=0) as p:
        p.box(x - 0.02, x + 0.02, y - 0.02, y + 0.02, z + r, top, "frame", skip="tb")
        ball(p, x, z, r, "fest_paper", y, r, high=r * 1.05, n=20, hoops=2)
        p.lathe(x, y, [(r * 0.42, z + r * 0.98), (r * 0.42, z + r * 1.16)], "frame", 14); p.lathe(x, y, [(r * 0.38, z - r * 1.14), (r * 0.38, z - r * 0.98)], "frame", 14)
    with S.part(name + ", its light", sun=0, cast=0) as p:
        if wall_y:
            p.mark(cut(oval(x, z - 0.35, 2.0 * k, 1.75 * k), *ends, 0.0, HIGH), wall_y, "fest_warm", 0.03); p.mark(cut(oval(x, z - 0.15, 1.05 * k, 0.95 * k), *ends, 0.0, HIGH), wall_y, "fest_warm", 0.05)
        if floor:
            p.poly([(min(max(x + 1.9 * k * u, ends[0]), ends[1]), y - 0.9 + 1.2 * v, 0.014) for u, v in circle(0, 0, 1, 32)], "fest_warm")


def maker(S, s, wall_y=3.6):
    """Where the floats are made: a bench with paper, glue and brushes, a fish that is only ribs yet, a stool, a lamp over it."""
    X = lambda u: mx(s, u)
    B = lambda p, a, b, *q, **k: p.box(*sorted((X(a), X(b))), *q, **k)
    y0, y1, top = wall_y - 1.0, wall_y - 0.14, 0.92
    paper_lamp(S, f"lamp over the bench {s}", X(5.55), wall_y - 0.95, HIGH, 0.46, 0.55, wall_y - 0.13)
    with S.part(f"bench {s}", sun=0, line=0.8) as p:
        B(p, 4.05, 7.05, y0, y1, top - 0.10, top, "wood"); B(p, 4.15, 6.95, y0 + 0.06, y1, top - 0.26, top - 0.10, BEAM, skip="t")
        for u in (4.22, 6.88):
            B(p, u - 0.07, u + 0.07, y0 + 0.08, y0 + 0.22, 0, top - 0.26, BEAM, skip="tb")
        B(p, 4.25, 6.85, y0 + 0.12, y1, 0.22, 0.30, BEAM)
        for u in (4.75, 5.12, 5.49):                                       # rolls of paper under it
            p.cyl((X(u), y0 + 0.16, 0.46), (X(u), y1 - 0.05, 0.46), 0.155, ("cloth", "banner", "cloth")[round((u - 4.75) / 0.37)], 16, cap="stone")
        B(p, 5.95, 6.70, y0 + 0.16, y1 - 0.1, 0.30, 0.62, "wood_dark"); p.wire([(X(5.95), y0 + 0.15, 0.50), (X(6.70), y0 + 0.15, 0.50)], 0.5)
    with S.part(f"on the bench {s}", sun=0, line=0.6) as p:
        q = [(4.30, top + 0.012), (5.05, top + 0.012), (5.05, top - 0.34), (4.92, top - 0.40), (4.78, top - 0.34), (4.62, top - 0.40), (4.46, top - 0.33), (4.30, top - 0.38)]     # a sheet that hangs over the edge
        p.extrude([(X(u), v) for u, v in q], "xz", y0 - 0.02, y0 + 0.02, "cloth"); p.poly([(X(u), v, top + 0.012) for u, v in ((4.30, y0), (5.05, y0), (5.05, y1 - 0.2), (4.30, y1 - 0.2))][::1 if s == 0 else -1], "cloth")
        p.lathe(X(4.52), y1 - 0.30, [(0.10, top), (0.12, top + 0.26)], "fest_indigo", 14)                             # brushes in a pot
        for a, b in ((-0.19, 0.44), (0.0, 0.56), (0.18, 0.46)):
            bar(p, [(X(4.52) + a * 0.4, top + 0.2), (X(4.52) + a, top + b)], 0.045, y1 - 0.31, y1 - 0.27, "wood_top")
            p.extrude([(X(4.52) + a + u, top + b + v) for u, v in ((-0.03, -0.01), (0.03, -0.01), (0.055, 0.07), (0.0, 0.20), (-0.055, 0.07))], "xz", y1 - 0.32, y1 - 0.26, "banner" if a == 0 else INK)
        p.lathe(X(6.72), y0 + 0.30, [(0.13, top), (0.16, top + 0.10), (0.16, top + 0.22), (0.13, top + 0.25)], "hall_cab", 16); bar(p, [(X(6.72), top + 0.22), (X(6.90), top + 0.56)], 0.045, y0 + 0.28, y0 + 0.32, "wood_top")
    with S.part(f"ribs of a fish {s}", sun=0, line=0) as p:                # bare strips of bamboo on a rod. So thin that an outline would make them black
        y, n, thin = y0 + 0.42, 20, 0.019
        ribs = ((5.18, 0.10), (5.38, 0.24), (5.62, 0.34), (5.88, 0.36), (6.12, 0.28), (6.30, 0.15))
        z0 = top + 0.44
        for u, r in ribs:
            p.tube([(X(u) + 0.10 * r * math.cos(math.tau * i / n), y + r * 0.72 * math.cos(math.tau * i / n), z0 + r * math.sin(math.tau * i / n)) for i in range(n + 1)], thin, BEAM, 5)
        for a in (90, 38, -12, -90):
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.tube([(X(u), y - r * 0.72 * c, z0 + r * d) for u, r in ribs], thin, BEAM, 5)
    with S.part(f"its tail and stand {s}", sun=0) as p:
        plate(p, [(X(u), v) for u, v in ((5.20, z0 + 0.06), (4.98, z0 + 0.30), (4.86, z0 + 0.24), (4.96, z0), (4.86, z0 - 0.24), (4.98, z0 - 0.30), (5.20, z0 - 0.06))], y - 0.01, y + 0.02, "banner")      # its tail is done
        for u in (5.55, 6.02):
            bar(p, [(X(u), top), (X(u), z0 - 0.30)], 0.05, y - 0.03, y + 0.03, BEAM)
    with S.part(f"stool {s}", sun=0, line=0.8) as p:
        x, y = X(6.35), y0 - 0.48
        p.lathe(x, y, [(0.25, 0.50), (0.27, 0.53), (0.27, 0.58), (0.25, 0.60)], "banner", 20)
        for a in (-0.17, 0.17):
            bar(p, [(x + a * 1.25, 0.0), (x + a, 0.50)], 0.06, y - 0.14, y - 0.08, BEAM); bar(p, [(x + a * 1.25, 0.0), (x + a, 0.50)], 0.06, y + 0.08, y + 0.14, BEAM)
        p.box(x - 0.18, x + 0.18, y - 0.13, y - 0.09, 0.20, 0.25, BEAM)
    with S.part(f"drawings on the wall {s}", sun=0) as p:
        w = wall_y - 0.02
        p.mark(rect(*sorted((X(4.10), X(5.00))), 1.92, 3.10), w, "cloth", 0.012); p.mark(rect(*sorted((X(6.25), X(7.10))), 2.30, 3.15), w, "cloth", 0.012)
        x, z = X(4.55), 2.50                                               # a fish
        stroke(p, [(x - 0.30 + 0.0, z - 0.16), (x - 0.12, z + 0.04), (x + 0.10, z + 0.16), (x + 0.30, z + 0.10), (x + 0.16, z - 0.10), (x - 0.06, z - 0.16), (x - 0.30, z + 0.16)], 0.045, w - 0.014, INK)
        p.mark(oval(X(6.675), 2.74, 0.24, 0.24, 22), w, "banner", 0.02)     # and a sun
        stroke(p, [(X(6.675) - 0.32, 2.50), (X(6.675) - 0.10, 2.56), (X(6.675) + 0.10, 2.46), (X(6.675) + 0.32, 2.52)], 0.045, w - 0.03, INK)


def paper_rack(S, s, wall_y=3.6):
    """Rolls of paper in a rack, and two boxes."""
    X = lambda u: mx(s, u)
    B = lambda p, a, b, *q, **k: p.box(*sorted((X(a), X(b))), *q, **k)
    y0, y1 = wall_y - 0.80, wall_y - 0.12
    paper_lamp(S, f"lamp at the door {s}", X(4.95), wall_y - 0.95, HIGH, 0.44, 0.75, wall_y - 0.13)
    with S.part(f"rack for paper {s}", sun=0, line=0.8) as p:
        for u in (5.45, 7.25):
            B(p, u - 0.06, u + 0.06, y0, y1, 0, 2.30, BEAM, skip="b")
        for i, z in enumerate((0.16, 0.86, 1.56)):
            B(p, 5.51, 7.19, y0 + 0.03, y1, z - 0.07, z, BEAM)
            for j in range(4):
                u, m = 5.76 + j * 0.39, ("cloth", "banner", "fest_indigo", "cloth", "cloth_c", "cloth", "bush", "cloth", "cloth", "cloth_c", "cloth", "banner")[(i * 4 + j) % 12]
                p.cyl((X(u), y0 + 0.05 - 0.05 * ((i + j) % 2), z + 0.185), (X(u), y1 - 0.02, z + 0.185), 0.18, m, 18, cap=m); p.mark(circle(X(u), z + 0.185, 0.065, 12), y0 + 0.05 - 0.05 * ((i + j) % 2), "wood_top", 0.01)
        B(p, 5.35, 7.35, y0 - 0.04, y1, 2.30, 2.38, BEAM)
    with S.part(f"boxes {s}", sun=0) as p:
        B(p, 4.02, 4.94, y0 + 0.02, y1, 0, 0.62, "wood"); B(p, 3.98, 4.98, y0 - 0.02, y1, 0.62, 0.72, "wood")
        B(p, 4.12, 4.76, y0 + 0.10, y1, 0.72, 1.16, "wood_dark"); B(p, 4.09, 4.79, y0 + 0.06, y1, 1.16, 1.24, "wood_dark")


def umbrella_stand(S, s, wall_y=3.6):
    """Folded umbrellas in a barrel, one that dries open, and two lanterns on hooks."""
    X = lambda u: mx(s, u)
    m = 1 if s == 0 else -1
    paper_lamp(S, f"lamp at the door {s}", X(4.95), wall_y - 0.95, HIGH, 0.44, 0.75, wall_y - 0.13)
    with S.part(f"barrel {s}", sun=0, line=0.8) as p:
        x, y = X(4.55), wall_y - 0.62
        for a, b, c, h in ((-0.16, 0.06, "banner", 1.72), (0.02, -0.10, "fest_indigo", 1.86), (0.18, 0.05, "cloth", 1.66)):
            d = 0.10 * (a / 0.16)
            k = Matrix.Translation((x + a, y + b, 0.30)) @ Matrix.Rotation(math.radians(7 * a / 0.16), 4, "Y")
            p.move = k
            p.lathe(0, 0, [(0.05, 0.0), (0.12, 0.35), (0.10, h - 0.75), (0.05, h - 0.45)], c, 12); p.lathe(0, 0, [(0.03, h - 0.45), (0.03, h - 0.18)], "wood_top", 8)
            p.move = Matrix.Identity(4)
        p.lathe(x, y, [(0.30, 0.0), (0.36, 0.22), (0.37, 0.42), (0.33, 0.66)], "wood", 22)
        for z in (0.14, 0.50):
            p.lathe(x, y, [(0.362 if z > 0.3 else 0.345, z), (0.375, z + 0.08)], "frame", 22)
    with S.part(f"open umbrella {s}", sun=0, line=0.8) as p:                         # it dries, lying on its rim and the end of its handle
        n, a, r = 24, math.radians(50), 0.92
        p.move = Matrix.Translation((X(6.05), wall_y - 1.05, r * math.sin(a))) @ Matrix.Rotation(a * m, 4, "Y")
        prof = ((r, 0.0), (0.72, 0.21), (0.44, 0.38), (0.18, 0.49), (0.03, 0.52))
        out, deep = [[p.pts([(q * (1 - d) * math.cos(math.tau * k / n), q * (1 - d) * math.sin(math.tau * k / n), z - d) for k in range(n)]) for q, z in prof] for d in (0.0, 0.03)]
        for i in range(4):
            for k in range(n):
                a_, b_ = [(r_[i][k], r_[i][(k + 1) % n], r_[i + 1][(k + 1) % n], r_[i + 1][k]) for r_ in (out, deep)]
                p.face(a_, ("banner", "fest_cloth", "banner", "banner")[i], True); p.face(b_[::-1], "fest_cloth", True)
        for k in range(1, n, 3):                                           # its ribs
            c, d = math.cos(math.tau * k / n), math.sin(math.tau * k / n)
            p.wire([(q * c * 1.012, q * d * 1.012, z + 0.006) for q, z in prof], 0.5)
        p.lathe(0, 0, [(0.05, 0.50), (0.04, 0.62)], "wood_dark", 10); p.lathe(0, 0, [(0.045, -r * math.tan(a) + 0.02), (0.045, 0.4)], "wood_top", 10)
        p.move = Matrix.Identity(4)
    with S.part(f"lanterns on hooks {s}", sun=0, line=0.7) as p:
        for u, r, c in ((5.72, 0.24, "fest_dim"), (6.45, 0.28, "fest_dim"), (7.12, 0.22, "fest_dim")):
            p.box(X(u) - 0.02, X(u) + 0.02, wall_y - 0.42, wall_y - 0.10, 3.72, 3.76, "frame", skip="k"); p.box(X(u) - 0.012, X(u) + 0.012, wall_y - 0.41, wall_y - 0.385, 3.30 + r, 3.74, "frame", skip="tb")
            lamp_ball(p, X(u), wall_y - 0.40, 3.30 - 0.1, r, c)
