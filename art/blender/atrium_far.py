"""What stands round the place atrium: still water as far as one sees, and in it white leaning towers of the district, pale with distance. On one of them
burns the small lamp that throws the globe of amber light into the sky. All of it is mirrored in the water."""
import json
import math
import os
import random


from atrium_parts import C, Skin, lines, person, rect, small_jet
from place_kit import circle

GLOBE = (-7.5, 50.0, 21.0, 12.4)                                           # where the globe hangs: x, how deep, how high, its radius
LAMP = 6.2                                                                 # how high the lamp under it burns


class Tower:
    """A white tower that leans. foot, head: from x, to x, at the heights low and top. deep: how far it reaches into the picture."""

    def __init__(self, S, name, y, deep, low, top, foot, head, eye, line=.5, fog=0.0):
        self.S, self.name, self.y, self.deep, self.low, self.top, self.foot, self.head, self.eye = S, name, y, deep, low, top, foot, head, eye
        self.how = dict(sun=0, cast=0, line=line, fog=fog)

    def at(self, s, z, out=0.0):
        """A point of its front: s from 0 (left edge) to 1."""
        t = (z - self.low) / (self.top - self.low); a, b = (self.foot[i] + (self.head[i] - self.foot[i]) * t for i in (0, 1))
        return (a + (b - a) * s, self.y - out, z)

    def side(self, right, s, z, out=0.0):
        """A point of a side: s from 0 (front) to 1 (back)."""
        x, y, z = self.at(1 if right else 0, z); return (x + (out if right else -out) - (.18 if right else -.18) * self.deep * s * .5, y + self.deep * s, z)

    def quad(self, k, f, s0, s1, z0, z1, mat, out=.05, lift=0.0):
        k.face([f(s0, z0, out), f(s1, z0 + lift, out), f(s1, z1 + lift, out), f(s0, z1, out)], mat)

    def body(self, front="far_face", left="far_shade", right="far_pale", crown=2.0):
        """Its three sides one may see. crown: so much higher its right edge ends than its left one."""
        with self.S.part(self.name, **self.how) as p:
            k = Skin(p, self.eye); e = lambda s: self.top + crown * s
            k.face([self.at(0, self.low), self.at(1, self.low), self.at(1, e(1)), self.at(0, e(0))], C + front)
            for r, m in ((0, left), (1, right)):
                h = e(r); k.face([self.side(r, 0, self.low), self.side(r, 1, self.low), self.side(r, 1, h - 1.5), self.side(r, 0, h)], C + m)
        self.crown = crown
        return self

    def stripe(self, s0, s1, mat="far_white", out=.06, z0=None, z1=None, line=.4):
        """An upright band on its front, from the foot to the roof."""
        with self.S.part(f"{self.name}, band {s0:.2f}", **dict(self.how, line=line)) as p:
            a, b = self.low if z0 is None else z0, self.top if z1 is None else z1; e = self.crown if z1 is None else 0
            Skin(p, self.eye).face([self.at(s0, a, out), self.at(s1, a, out), self.at(s1, b + e * s1, out), self.at(s0, b + e * s0, out)], C + mat)
        return self

    def glass(self, s0, s1, f=None, seed=1, every=(1.2, 1.8), much=.34, warm=.0, name="glass", z0=None, z1=None, top=None):
        """A band of dark glass from the foot to the roof, with floors in it, and here and there a strip of cyan light or a warm room."""
        f = f or self.at; r = random.Random(seed); lo = self.low if z0 is None else z0; hi = (self.top + self.crown * .5 - .9) if z1 is None else z1
        with self.S.part(f"{self.name}, {name}", **self.how) as p:
            k = Skin(p, self.eye); self.quad(k, f, s0, s1, lo, hi, C + "far_glass", .08)
        w = s1 - s0
        with self.S.part(f"{self.name}, {name}, floors", **dict(self.how, line=0)) as p:
            k = Skin(p, self.eye); z = lo + .5
            while z < hi - 1.4:
                h = r.uniform(*every)
                if r.random() < .30:
                    self.quad(k, f, s0 + w * .04, s1 - w * .04, z + .08, min(hi - .1, z + h - .05), C + "far_glass_c", .10)
                self.quad(k, f, s0, s1, z - .05, z + .06, C + "far_glass_a", .12)
                if r.random() < warm:
                    a = s0 + w * r.choice((.06, .52)); self.quad(k, f, a, a + w * .40, z + .12, z + h - .22, C + "room_l", .13)
                elif r.random() < much:
                    a = s0 + w * r.uniform(.05, .35); b = s1 - w * r.uniform(.05, .30); self.quad(k, f, a, b, z + .32, z + .62, C + r.choice(("cyan", "cyan", "cyan_b")), .14)
                    if r.random() < .4:
                        self.quad(k, f, a, a + (b - a) * .5, z + .78, z + .95, C + "cyan", .14)
                z += h
        return self

    def joints(self, sets, mat="far_face", name="joints", f=None):
        """Thin lines on its stone: (s, s, z) level ones, (z, z, s) upright ones with an s below 1."""
        f = f or self.at; q = []
        for a, b, c in sets:
            q.append(([f(a, c, .07), f(b, c + .25, .07)], .45) if max(a, b) <= 1 else ([f(c, a, .07), f(c, b, .07)], .35))
        lines(f"{self.name}, {name}", C + mat, q, sun=0, fog=self.how["fog"]); return self

    def notches(self, sets, mat="far_deep", f=None, name="notches"):
        f = f or self.at
        with self.S.part(f"{self.name}, {name}", **dict(self.how, line=.35)) as p:
            k = Skin(p, self.eye)
            for s, z, w, h in sets:
                self.quad(k, f, s, s + w, z, z + h, C + mat, .07)
        return self

    def rays(self, curves, wide=.15, name="lines of light", glow=True):
        """A dense sheaf of fine lines of light on its front. curves: points (s, z), from the foot up; every line grows thinner and ends in a hair. glow: a faint field of light between the first and the last one."""
        f = self.at; w = abs(self.foot[1] - self.foot[0]); how = dict(self.how, line=0)
        if glow:
            with self.S.part(f"{self.name}, {name}, field", **how) as p:
                k = Skin(p, self.eye); a, b = curves[0], curves[-1]
                for i in range(len(a) - 1):
                    k.face([f(*a[i], .09), f(*b[i], .09), f(*b[i + 1], .09), f(*a[i + 1], .09)], C + "field")
        with self.S.part(f"{self.name}, {name}", **how) as p:
            for j, q in enumerate(curves):
                k, L, by = Skin(p, self.eye), [], curves[j - 1 if j else 1]
                for i, (s, z) in enumerate(q):
                    (sa, za), (sb, zb) = q[max(0, i - 1)], q[min(len(q) - 1, i + 1)]; t = i / (len(q) - 1); room = abs(s - by[i][0]) * w          # where they crowd together they are finer
                    l = (math.hypot((sb - sa) * w, zb - za) or 1) / (max(.022, min(wide, room * .42)) / 2 * (1 - t ** 5 * .8)); n = (-(zb - za) / l / w, (sb - sa) * w / l)
                    L.append((f(s + n[0], z + n[1], .11), f(s - n[0], z - n[1], .11)))
                for (a, b), (c, d) in zip(L, L[1:]):
                    k.face([a, b, d, c], C + "cyan", soft=True)
        return self

    def fold(self, s0, s1, mat="far_panel", line=.4):
        """Its front is no board but bent: from the slanting edge (s0 at the foot, s1 at the roof) to its right end it has a second tone. s0 below 0: from that edge to its left end."""
        right = s0 >= 0; a, b, end = abs(s0), abs(s1), 1 if right else 0
        with self.S.part(f"{self.name}, fold", **dict(self.how, line=line)) as p:
            Skin(p, self.eye).face([self.at(a, self.low, .03), self.at(end, self.low, .03), self.at(end, self.top + self.crown * end, .03), self.at(b, self.top + self.crown * b, .03)], C + mat)
        return self

    def shoulder(self, right, out, top, front="far_face", cap="far_white", fall=1.0):
        """A lower piece that stands beside it, so that the tower steps back on its way up. out: how wide, as a share of its front. fall: how much lower its outer end is."""
        s0, s1 = (1, 1 + out) if right else (-out, 0); inner, outer = (s0, s1) if right else (s1, s0)
        with self.S.part(f"{self.name}, shoulder {top:.0f}", **self.how) as p:
            k = Skin(p, self.eye); z = lambda s: top - (fall if s == outer else 0)
            k.face([self.at(s0, self.low, .0), self.at(s1, self.low, .0), self.at(s1, z(s1), .0), self.at(s0, z(s0), .0)], C + front)
            x = lambda s, h, d: (self.at(s, h)[0], self.y + d, h); k.face([x(inner, z(inner), 0), x(outer, z(outer), 0), x(outer, z(outer), self.deep * .6), x(inner, z(inner), self.deep * .6)], C + cap)
            k.face([self.at(outer, self.low), x(outer, self.low, self.deep * .6), x(outer, z(outer), self.deep * .6), self.at(outer, z(outer))], C + ("far_pale" if right else "far_shade"))
        return self


def fan(s0, s1, z0, tops, n, bow=.10, m=14):
    """Lines that stand close together at the foot and open like a fan on their way up. s0: where the foot is, from, to. s1: the same at the top. tops: how high the first and the last one reach."""
    out = []
    for i in range(n):
        u = i / (n - 1); a, b = s0[0] + (s0[1] - s0[0]) * u, s1[0] + (s1[1] - s1[0]) * u; z1 = tops[0] + (tops[1] - tops[0]) * u + 2.6 * math.sin(1.9 * math.pi * u)
        out.append([(a + (b - a) * (t ** 1.7) + bow * math.sin(math.pi * t) * (.5 - u), z0 + (z1 - z0) * t) for t in (j / m for j in range(m + 1))])
    return out


def waist(s0, mid, s1, z0, zm, z1, n, m=18):
    """Lines that come from a broad foot, run together in a narrow waist and part again above it, each on the other side. mid: where the waist is, and how wide."""
    out = []
    for i in range(n):
        u = i / (n - 1); a, c, b = s0[0] + (s0[1] - s0[0]) * u, mid[0] + mid[1] * (.5 - u), s1[1] + (s1[0] - s1[1]) * u; h = z1 - 7.0 * u; q = []
        for t in (j / m for j in range(m + 1)):
            z = z0 + (h - z0) * t; v = (zm - z) / (zm - z0) if z < zm else (z - zm) / (h - zm); e = v ** 1.6; q.append((c + ((a if z < zm else b) - c) * e, z))
        out.append(q)
    return out


def water(S):
    S.pool(-60, 160, -.25, 74, calm=0.3)
    with S.part("far bank", sun=0, cast=0, line=.35) as p:                 # the other side of the water: a low wall, and a few lamps on it
        p.box(-150, 260, 73.4, 74, -.5, .55, C + "house_c", top=C + "house_top", skip="kb")
    with S.part("far bank, lights", sun=0, cast=0, line=0) as p:
        for i in range(34):
            x = -60 + i * 6.5 + (i * 37 % 5) * .5
            if i % 3 != 1:
                p.box(x, x + (.9 if i % 4 else 2.4), 73.32, 73.4, .12, .30, C + ("low_l" if i % 4 else "cyan_b"), skip="k")
    with S.part("far bank, houses", sun=0, cast=0, line=.35) as p:         # low halls on the other side, paler than the towers, so that the water ends in something
        r = random.Random(4); x = -60.0
        while x < 160:
            w, h = r.uniform(7, 17), r.choice((1.6, 2.2, 2.9, 3.6)); p.box(x, x + w, 75, 79, 0, h, C + "low", top=C + "low_top", skip="kb")
            if r.random() < .6:
                p.box(x + w * .25, x + w * .6, 75.5, 78, h, h + r.uniform(.5, 1.1), C + "low_b", top=C + "low_top", skip="kb")
            x += w + r.choice((0, 0, .8, 4.0))


def lamp_tower(S):
    """The tower under the globe. In the open room on its top hangs a small ball of paper in the light of a lamp, a ring of wire round it: that is what the
    light throws into the sky, a hundred times as large."""
    gx, gy, gz, gr = GLOBE; y = gy - 1.5
    T = Tower(S, "lamp tower", y, 6, -2.5, LAMP - 1.7, (gx - 4.6, gx + 3.0), (gx - 3.0, gx + 2.4), (11, -16, 6)).body(crown=0)
    T.stripe(0, .10).glass(.56, .84, seed=5, much=.5).joints([(0, .56, 1.2), (.84, 1, 2.6), (.84, 1, .2)])
    zt = LAMP - 1.7
    with S.part("lamp house", sun=0, cast=0, line=.5) as p:                # a floor, a roof, a back wall in the light; open towards us and above
        p.box(gx - 3.5, gx + 2.9, y - .3, y + 5, zt, zt + .35, C + "far_white", skip="kb"); p.box(gx - 2.7, gx + 2.1, y + 3.0, y + 3.2, zt + .35, LAMP + 1.1, C + "amber_w", skip="kb")
        for x in (gx - 2.9, gx + 2.1):
            p.box(x, x + .22, y + .1, y + .4, zt + .35, LAMP + 1.25, C + "far_white", skip="kb", left=C + "far_shade")
    with S.part("lamp house, light", sun=0, cast=0, line=0) as p:
        for r_, m in ((1.75, "col_c"), (1.35, "col_b")):
            p.mark(circle(gx - .3, LAMP, r_, 28), y + .9 - r_ * .05, C + m)
        p.mark(circle(gx - .3, zt + .42, .8, 20, 0, 180), y + 1.6, C + "flame_w")
    k = .82
    S.figure("the small globe", "globe", gx - .3, y + .5, LAMP - k, 2 * k, dict(deep=C + "paper_d", mid=C + "paper", light=C + "paper_l", line=C + "paper_w"))
    pts = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source", "holo", "globe_ring.json")))["points"]
    m = [tuple(sum(q[i] for q in pts[j:j + 6]) / 6 for i in range(3)) for j in range(0, len(pts), 24)]
    with S.part("the small globe, ring", sun=0, cast=0, line=0) as p:
        q = [(gx - .3 + a * 2 * k, y + .5 + b * 2 * k, LAMP - k + c * 2 * k) for a, b, c in m]; p.tube(q + q[:2], .06, C + "card", 4, False)
    with S.part("light of the lamp", sun=0, cast=0, line=0) as p:          # a fan of light from the lamp up to the globe, fainter on its way
        x0, z0, z1 = gx - .3, LAMP + 1.0, gz - gr * .55; n = 7
        for wide, d in ((1.0, 0), (.62, .06)):
            f = lambda t, s: (x0 + (gx - x0) * t + s * wide * (.9 + (gr * .80 - .9) * t), gy - .6 - d, z0 + (z1 - z0) * t)
            for i in range(n):
                a, b = i / n, (i + 1) / n; Skin(p, (11, -40, 6)).face([f(a, -1), f(a, 1), f(b, 1), f(b, -1)], C + f"beam_{min(12, 2 + int(i * 1.5))}")


def globe(S):
    """The globe of amber light of the first place, from its other side and much nearer."""
    x, y, z, r = GLOBE
    S.hologram("globe", "globe", x, y, z - r, 2 * r, "amber", spin=0, angle=150, seen_from=18.0, rings=False)
    S.hologram("globe ring", "globe_ring", x, y, z - r, 2 * r, "amber")


def towers(S):
    """The white towers in the water. Two lean towards each other behind the garden on the roof, with a bridge of glass between them; two stand behind the walk on the right."""
    eye = (34, -16, 14)
    A = Tower(S, "tower A", 54, 12, -2.5, 46, (26, 43), (35, 44.5), eye).body(crown=3.5)
    A.stripe(0, .07).glass(.70, .92, seed=8).stripe(.64, .70, "far_pale").joints([(.07, .64, 24), (.07, .64, 36), (.92, 1, 17), (.92, 1, 30)]).notches([(.16, 38.5, .22, .7), (.16, 37.2, .14, .5)])
    A.rays(fan((.13, .27), (.10, .60), -2.0, (27, 33), 26))                # a fan that opens from the water up
    B = Tower(S, "tower B", 60, 14, -2.5, 52, (70, 91), (68.5, 80), eye).body(crown=-3.5)
    B.fold(.74, .46).stripe(.0, .05).glass(.11, .31, seed=12).stripe(.31, .36, "far_pale").joints([(.36, .60, 9), (.36, .56, 21), (.36, .52, 33), (.05, .11, 15), (.05, .11, 28)]).notches([(.64, 40.5, .2, .7), (.64, 39.1, .12, .5), (.80, 12.0, .14, .6)])
    B.shoulder(True, .16, 24.5).shoulder(True, .30, 13.0, "far_panel").shoulder(False, .10, 18.0, "far_panel")
    x0, x1, z, y = 41.0, 72.0, 27.0, 61.5                                     # the bridge of glass
    with S.part("glass bridge", sun=0, cast=0, line=.45) as p:
        p.box(x0, x1, y, y + 3, z - .8, z, C + "tube", top=C + "tube_b", bottom=C + "tube_c", skip="k"); p.box(x0, x1, y + .1, y + 3, z + 3.1, z + 3.45, C + "tube_b", skip="k")
    with S.part("glass bridge, glass", sun=0, cast=0, line=0) as p:
        p.mark(rect(x0, x1, z, z + 3.1), y + .2, C + "pane"); p.box(x0, x1, y - .02, y, z + .02, z + .16, C + "cyan", skip="k")
    with S.part("glass bridge, people", sun=0, cast=0, line=0) as p:
        for x, h, w in ((52.5, 1.8, -1), (53.9, 1.95, 1)):
            person(p, x, y + .1, z + .1, h, C + "people", w)
    for i, (w, h, t, rest, start) in enumerate(((1, 1.9, 34, 9, 12), (-1, 1.85, 30, 14, 3), (1, 1.95, 31, 21, 30))):      # some walk over, from one tower into the other
        with S.part(f"glass bridge, somebody walks {i}", sun=0, cast=0, line=0, goes=(w * (x1 - x0 - 1), 0, t, rest, start)) as p:
            person(p, x0 + .5 if w > 0 else x1 - .5, y + .1, z + .1, h, C + "people", w)
    lines("glass bridge, ribs", C + "tube", [([(x0 + i * 3.05 + .8, y - .03, z), (x0 + i * 3.05 + .2, y - .03, z + 3.1)], .6) for i in range(10)], sun=0)
    eye = (90, -16, 8)
    D = Tower(S, "tower D", 48, 12, -2.5, 40, (101, 118), (107, 117.5), eye).body(crown=3).stripe(0, .06).glass(.66, .90, seed=31, much=.4).stripe(.60, .66, "far_pale")
    D.joints([(.06, .60, 27), (.06, .60, 34), (.90, 1, 13), (.90, 1, 25)]).notches([(.18, 35.6, .2, .6), (.18, 34.5, .12, .4)]).rays(waist((.07, .44), (.30, .06), (.10, .58), -2.0, 8.5, 25, 24))          # a sheaf with a waist
    E = Tower(S, "tower E", 66, 12, -2.5, 34, (84, 97), (86, 94), eye, .4, .28).body(crown=-2).fold(-.30, -.52, "far_shade").glass(.56, .72, seed=23).joints([(.72, 1, 9), (.72, 1, 20)])
    E.shoulder(False, .22, 21.5).shoulder(False, .40, 9.5, "far_panel").shoulder(True, .20, 14.0)


def jets(S):
    """Two aircraft far away, small and slow, each with a thin white trail."""
    for i, (x, z, k, way, t, rest, start) in enumerate(((150, 41, 4.6, -1, 95, 25, 52), (-75, 55, 3.6, 1, 120, 40, 20))):
        with S.part(f"far aircraft {i}", sun=0, cast=0, line=0, goes=(way * 225, 3, t, rest, start)) as p:
            small_jet(p, x, z, k, 77, C + "jet_far", way); p.mark([(x - way * k * .55, z + .03), (x - way * k * 4.5, z - .05), (x - way * k * 4.5, z + .05), (x - way * k * .55, z + .15)], 77.1, C + "cloud_b", 0)


def build(S):
    jets(S); water(S); towers(S); lamp_tower(S); globe(S)
