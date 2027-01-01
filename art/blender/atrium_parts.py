"""Tools of the place atrium: faces turned to the eye, flat patches, ink, lamps, signs, small people. Most of them are the tools of the first place of the
White Towers (towers.py), so that both places are drawn by the same hand. use(S) has to be called first."""
import math
import os
import sys

from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import bend, circle, rect
from parts import smooth
import atrium_desk as desk

S = None
C, N = "towers_", "atrium_"                                                # the colours of the district, and those of this place
F = -1.5                                                                   # the front of all floors
EYE = Vector((50, -16, 6))


def use(place):
    global S
    S = place


class Skin:
    """Faces that share their corners, so that only true edges get a line. Every face is turned towards the eye."""

    def __init__(self, p, eye=EYE):
        self.p, self.pool, self.eye = p, {}, eye

    def at(self, q):
        key = tuple(round(v, 4) for v in q)
        if key not in self.pool:
            self.pool[key] = self.p.pts([q])[0]
        return self.pool[key]

    def face(self, ps, mat, eye=None, soft=False):
        v = [Vector(q) for q in ps]
        n = Vector((0, 0, 0))
        for a, b in zip(v, v[1:] + v[:1]):
            n += a.cross(b)
        i = [self.at(q) for q in ps]
        i = [a for k, a in enumerate(i) if a != i[k - 1]]
        if len(i) > 2:
            self.p.face(i if n.dot(Vector(eye or self.eye) - v[0]) > 0 else i[::-1], mat, soft)


def seed(p, mat):
    """Lines without a face take the ink of the first face of their part: this one is too small to be seen."""
    p.face(p.pts([(0, 60, -30), (0.01, 60, -30), (0, 60, -29.99)]), mat)


def lines(name, mat, sets, **how):
    """Ink that lies on something. sets: (points, weight)."""
    with S.part(name, cast=0, **how) as p:
        seed(p, mat)
        for pts, w in sets:
            p.wire(pts, w)


def flat(p, ps, mat):
    """A level patch seen from above."""
    a = sum(ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1] for i in range(len(ps)))
    p.poly(ps if a > 0 else ps[::-1], mat)


def roof(p, ps, mat):
    """A level patch seen from below."""
    a = sum(ps[i][0] * ps[(i + 1) % len(ps)][1] - ps[(i + 1) % len(ps)][0] * ps[i][1] for i in range(len(ps)))
    p.poly(ps if a < 0 else ps[::-1], mat)


def oval(x, y, r, ry=None, n=96, a0=0.0, a1=360.0):
    q = circle(0, 0, 1, n, a0, a1)
    return [(x + r * a, y + (ry or r) * b) for a, b in q]


def inside(q, hull):
    """What of a convex shape lies inside another one."""
    for (ax, ay), (bx, by) in zip(hull, hull[1:] + hull[:1]):
        side = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        out = []
        for a, b in zip(q, q[1:] + q[:1]):
            u, v = side(a), side(b)
            if u >= 0:
                out.append(a)
            if u * v < 0:
                t = u / (u - v); out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
        q = out
    return q


def band(p, x, y, r, w, z, mat, n=160, a0=0.0, a1=360.0, up=False):
    """A flat ring at the height z, seen from below, or with up from above."""
    A, B = circle(x, y, r + w / 2, n, a0, a1), circle(x, y, r - w / 2, n, a0, a1)
    m = len(A)
    for i in range(m if a1 - a0 >= 360 else m - 1):
        j = (i + 1) % m
        (flat if up else roof)(p, [(*A[i], z), (*A[j], z), (*B[j], z), (*B[i], z)], mat)


def lamp(p, x, y, z, w=0.40, h=0.165):
    """The amber lamp of the way: a low brass box with light in its front and on its lid."""
    p.box(x - w / 2, x + w / 2, y, y + 0.06, z, z + h, C + "brass")
    p.box(x - w / 2 + 0.02, x + w / 2 - 0.02, y - 0.006, y, z + 0.02, z + h - 0.02, C + "amber", skip="k")
    p.box(x - w / 2 + 0.05, x + w / 2 - 0.05, y - 0.012, y, z + 0.05, z + h - 0.045, C + "flame_c", skip="k")


def person(p, x, y, z, h, mat, way=1, walks=True):
    """Somebody far away: one dark shape."""
    q = [(-.17, 0), (-.10, 0), (0.005, .44), (.10, 0), (.17, 0), (.085, .38), (.09, .54), (.135, .50), (.12, .74), (.085, .82), (.045, .835), (.055, .87), (.06, .95), (.02, 1.0), (-.035, .985), (-.05, .92), (-.03, .86), (-.03, .835), (-.09, .81), (-.13, .66), (-.115, .45), (-.075, .46), (-.075, .30)]
    p.mark([(x + way * a * h * 1.25, z + b * h) for a, b in q], y, mat)


def up_arrow(p, x, z, k, y, mat, way="up"):
    """A broad arrow, k high (or long). x, z: its middle."""
    q = [(-.17, -.5), (.17, -.5), (.17, 0), (.42, 0), (0, .5), (-.42, 0), (-.17, 0)]
    turn = dict(up=lambda a, b: (a, b), down=lambda a, b: (-a, -b), left=lambda a, b: (-b, a), right=lambda a, b: (b, -a))[way]
    p.mark([(x + k * turn(a, b)[0], z + k * turn(a, b)[1]) for a, b in q], y, mat)


def lift_arrows(name, n, xs, z, w, way, only=0):
    """Three small arrows in the front of a lift's plate. way: 1 up in the room as it is built and down in the turned one, -1 the other way round. only: they are there in one of the two rooms alone."""
    for when, up in ((1, way), (2, -way)):
        if only and only != when:
            continue
        with S.part(f"{name}, arrows {when}", lift=n, when=when, sun=0, cast=0, line=0) as p:
            for x in xs:
                q = [(-w, -.21), (0, -.08), (w, -.21), (w, -.15), (0, -.02), (-w, -.15)]
                p.mark([(x + a, z + (b if up > 0 else -.23 - b)) for a, b in q], F - .004, C + "steel_c", .01)


JET = [(.0, .02), (.06, .06), (.30, .055), (.42, .075), (.60, .07), (.70, .06), (1.0, -.02), (.98, -.045), (.62, -.05), (.38, -.18), (.30, -.18), (.40, -.05), (.12, -.035), (.02, .0), (-.03, .17), (.03, .17), (.12, .055)]


def small_jet(p, x, z, k, y, mat, way=1):
    """The aircraft of the signs, flat, k long. x, z: its middle."""
    f = lambda q: [(x + way * k * (a - .5), z + k * b) for a, b in q]
    p.mark(f([(0, .015), (.05, .055), (.62, .06), (.74, .055), (.90, .02), (1.0, -.015), (.90, -.035), (.12, -.035)]), y, mat)
    p.mark(f([(.02, .02), (-.04, .19), (.04, .19), (.17, .05)]), y, mat, .008); p.mark(f([(.60, .0), (.42, -.0), (.26, -.19), (.35, -.19)]), y, mat, .010); p.mark(f([(.44, .05), (.36, .15), (.42, .15), (.56, .05)]), y, mat, .012)


def leaf_pot(name, x, y, z, k=1.0):
    """A plant with a few large leaves in a white box."""
    with S.part(name, sun=0, cast=0, line=.5, clean=1) as p:
        p.extrude([(x - .27 * k, z), (x + .27 * k, z), (x + .32 * k, z + .62 * k), (x - .32 * k, z + .62 * k)], "xz", y - .3, y + .3, C + "white", side=C + "wall_l")
        for i, (a, l) in enumerate(((150, .95), (118, 1.25), (95, 1.45), (68, 1.3), (32, .95), (130, .8), (52, .85))):
            u = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) * l * k; n_ = Vector((-u.y, u.x)).normalized() * .12 * k; o = Vector((x, z + .6 * k))
            p.mark([tuple(o - n_ * .4), tuple(o + u * .45 - n_ - Vector((0, .02))), tuple(o + u - Vector((0, .12 * abs(u.x)))), tuple(o + u * .5 + n_), tuple(o + n_ * .4)], y - .02 - i * .02, C + ("leaf" if i % 2 else "leaf_d"))


def aside(L, d):
    """A curve (x, y) moved to its left by d."""
    o = []
    for i, (x, y) in enumerate(L):
        a, b = L[max(0, i - 1)], L[min(len(L) - 1, i + 1)]
        l = math.dist(a, b) or 1
        o.append((x - (b[1] - a[1]) / l * d, y + (b[0] - a[0]) / l * d))
    return o


def finer(L, n=4):
    return smooth(L, n)


def offices(name, x0, x1, z0, z1, y, lit=(), bay=2.0, line=.6, seed_=1, scenes=(), low=None, k=1.0, **how):
    """A strip of dark office glass in the wall at the depth y, with bars and a slanting sheen, and lit rooms (from bay, to bay) with people at work in them
    (scenes: one name of atrium_desk.py for every room, low: how high their floor lies, k: how large everything in them is)."""
    n = round((x1 - x0) / bay); b = (x1 - x0) / n; h = z1 - z0; own = dict(dict(sun=0, cast=0, clean=1), **how); low = z0 if low is None else low
    with S.part(name, line=line, **own) as p:
        p.mark(rect(x0, x1, z0, z1), y - .01, C + "glass_n", 0)
    with S.part(name + ", rooms", line=0, **own) as p:
        for u, v in lit:
            a, e, m = x0 + u * b, x0 + (v + 1) * b, max(z0, low + 1.0 * k); p.mark(rect(a, e, z0, m), y - .02, N + "room_d", 0); p.mark(rect(a, e, m, z1), y - .02, N + "room", 0)
    with S.part(name + ", inside", line=0, **own) as p:
        dark = [i for i in range(n) if not any(u <= i <= v for u, v in lit)]
        for i in dark[1::3]:
            a = x0 + i * b; p.mark([(a + .1 * b, z0), (a + .45 * b, z0), (a + .95 * b, z1), (a + .60 * b, z1)], y - .024, N + "sheen", 0)
        for (u, v), scene in zip(lit, scenes):
            a, e = x0 + u * b, x0 + (v + 1) * b; put = lambda row, L, out: [p.mark(q, y - .026 - out, (C if row == desk.WHO else N) + row, 0) for q in L]
            p.mark(rect(a + .2, e - .2, z1 - .07 * h - .08, z1 - .07 * h), y - .026, N + "room_l", 0); desk.fill(scene, a, low, a, e, z0, z1, put, k, .0012)
    lines(name + ", bars", N + "glass", [([(x0 + i * b, y - .05, z0 + .02), (x0 + i * b, y - .05, z1 - .02)], .6) for i in range(1, n)], **{k_: v for k_, v in own.items() if k_ != "cast"})


def arrow_sign(name, x, z, way, when, y=None, k=1.0):
    """A small dark sign with nothing but an arrow."""
    y = F if y is None else y
    with S.part(name, sun=0, cast=0, line=.7, when=when) as p:
        p.box(x - .62 * k, x + .62 * k, y - .10, y, z - .40 * k, z + .40 * k, C + "steel_c", front=C + "white_b"); p.mark(rect(x - .56 * k, x + .56 * k, z - .34 * k, z + .34 * k), y - .10, C + "sign_d", .004)
        up_arrow(p, x, z, .62 * k, y - .11, C + "cyan", way)


def big_arrow(name, x, z, k, y, angle, when):
    """An arrow painted on a wall, k long. angle: 0 points up, 90 to the left, 270 to the right."""
    a = math.radians(angle); c, s = math.cos(a), math.sin(a)
    with S.part(name, sun=0, cast=0, line=0, when=when) as p:
        p.mark([(x + k * (u * c - v * s), z + k * (u * s + v * c)) for u, v in ((-.16, -.5), (.16, -.5), (.16, .02), (.40, .02), (0, .5), (-.40, .02), (-.16, .02))], y - .02, C + "sign")


def window_slot(name, x0, x1, z0, z1, y=None, every=1.5, seed_=1, much=.35, lit=(), **how):
    """A tall narrow strip of dark glass let into a white front, with floors in it and short lines of cyan light. lit: the floors, counted from below, where somebody is still at work."""
    import random
    r = random.Random(seed_); y = F if y is None else y; own = dict(dict(sun=0, cast=0), **how); w = x1 - x0
    with S.part(name, line=.6, **own) as p:
        p.mark(rect(x0, x1, z0, z1), y - .004, C + "far_glass", 0)
    with S.part(name + ", floors", line=0, **own) as p:
        p.mark(rect(x0, x0 + .09, z0, z1), y - .008, C + "far_glass_e", 0); p.mark(rect(x0 + .09, x1, z1 - .12, z1), y - .008, C + "far_glass_e", 0)      # the glass lies deeper than the wall
        z, i = z0 + every * .6, 0
        while z < z1 - .3:
            h = min(every, z1 - .12 - z)
            if i in lit:
                p.mark(rect(x0 + .09, x1, z + .06, z + h - .06), y - .007, N + "room", 0); p.mark(rect(x0 + .16, x1 - .07, z + h - .36, z + h - .26), y - .010, N + "room_l", 0); p.mark(rect(x0 + .09, x1, z + .06, z + .06 + h * .32), y - .009, N + "room_d", 0)
            elif r.random() < .35:
                p.mark(rect(x0 + .09, x1, z + .06, z + h - .06), y - .007, C + "far_glass_c", 0)
            if i not in lit and r.random() < much:
                a = x0 + .09 + (w - .09) * r.uniform(.10, .35); p.mark(rect(a, min(x1 - .06, a + w * r.uniform(.35, .6)), z + .30, z + .40), y - .011, C + "cyan", 0)
            p.mark(rect(x0 + .05, x1, z - .035, z + .035), y - .010, C + "far_glass_a", 0); z += every; i += 1


def joints(name, sets, y=None, mat="white", w=.45, **how):
    """Thin joints on a front that looks at us. sets: (x, x, z) lies, (z, z, x, "up") stands."""
    y = F if y is None else y
    lines(name, C + mat, [([(q[2], y - .006, q[0]), (q[2], y - .006, q[1])] if len(q) > 3 else [(q[0], y - .006, q[2]), (q[1], y - .006, q[2])], w) for q in sets], **dict(dict(sun=0), **how))


def bench(name, x0, x1, y, z, h=.46, deep=.62, **how):
    """A white bench that seems to float: its foot stands far back in its own shadow, and under it lies a line of light."""
    with S.part(name, line=.6, **dict(dict(cast=0), **how)) as p:
        p.box(x0 + .3, x1 - .3, y + .2, y + deep - .05, z, z + h - .16, C + "grey", skip="tb"); p.box(x0, x1, y, y + deep, z + h - .16, z + h, C + "white", top=C + "white_b", bottom=C + "belly", right=C + "wall_l", left=C + "shade_w", skip="k")
    with S.part(name + ", light", sun=0, cast=0, line=0, **{k: v for k, v in how.items() if k in ("when", "fog")}) as p:
        p.box(x0 + .3, x1 - .3, y + .17, y + .2, z + h - .25, z + h - .17, C + "cyan", skip="k"); flat(p, [(x0 + .1, y + .1, z + .006), (x1 - .1, y + .1, z + .006), (x1 - .1, y + deep, z + .006), (x0 + .1, y + deep, z + .006)], C + "shade")


def folded_coat(name, x, y, z, row="coat_v"):
    """A coat that somebody has folded and put down. One sleeve hangs over the edge. x, y, z: where it lies, its left end on the edge of a seat."""
    at = lambda q: [(x + a, z + b) for a, b in q]
    with S.part(name, sun=0, cast=0, line=.5, clean=1) as p:
        p.mark(at([(.02, 0), (.66, 0), (.70, .05), (.68, .10), (.03, .10), (-.02, .05)]), y + .02, C + row, 0); p.mark(at([(.05, .09), (.64, .09), (.68, .14), (.63, .19), (.10, .20), (.02, .15)]), y + .01, C + row, 0)
        p.mark(at([(.40, .18), (.56, .17), (.58, -.20), (.46, -.22)]), y - .03, C + row, 0); p.mark(at([(.455, -.19), (.585, -.17), (.58, -.25), (.455, -.27)]), y - .035, C + "shirt", 0)


def grass(name, x0, x1, y0, y1, z, high, n, seed_=1, much=.07, seconds=5.0, tones=("leaf_d", "leaf_c", "leaf_b", "leaf"), **how):
    """Long soft grass that the wind moves: thin leaves that rise and bend over, dark ones behind, light ones in front. It sways from its roots, in three heaps that do not keep step."""
    import random
    r = random.Random(seed_); L = sorted(((r.uniform(y0, y1), r.uniform(x0, x1), i) for i in range(n)), reverse=True)
    for g in range(3):
        with S.part(f"{name} {g}", line=.35, clean=1, swing=(z, much, seconds + g * .8, g * 1.7), **how) as p:
            for y, x, i in L:
                if i % 3 != g:
                    continue
                h = high * r.uniform(.55, 1.0); lean = r.choice((-1, 1, 1)) * r.uniform(.12, .75) * h; w = .036 + .024 * h; t = [0, .3, .6, .85, 1]
                M = [(x + lean * u ** 2, z + h * (u - .25 * abs(lean) / h * u ** 3)) for u in t]
                A = [(a - w * k, b) for (a, b), k in zip(M, (.6, 1, .8, .4, 0))]; B = [(a + w * k, b) for (a, b), k in zip(M, (.6, 1, .8, .4, 0))]
                u = (y1 - y) / max(.01, y1 - y0); p.mark(B[:-1] + A[::-1], y, N + tones[min(len(tones) - 1, int((u * .7 + r.random() * .3) * len(tones)))], 0)


def pane_rail(name, x0, x1, y, z, h=1.08, step=2.2, **how):
    """A railing of glass: a white bar on a few thin posts, and panes that one hardly sees."""
    with S.part(name + ", glass", sun=0, cast=0, line=0, clean=1, **how) as p:
        p.mark(rect(x0, x1, z + .08, z + h - .05), y + .02, C + "glass_g", 0)
        for i in range(max(1, int((x1 - x0) / 3.4))):
            a = x0 + .5 + i * 3.4; p.mark([(a, z + .10), (a + .30, z + .10), (a + .85, z + h - .08), (a + .55, z + h - .08)], y + .015, C + "glass_l", 0)
    with S.part(name, sun=0, cast=0, line=.6, clean=1, **how) as p:
        p.box(x0, x1, y - .05, y + .05, z + h - .07, z + h, C + "white_b", right=C + "wall_l", left=C + "shade_w", skip="k"); n = max(1, round((x1 - x0) / step))
        for i in range(n + 1):
            x = x0 + .03 + (x1 - x0 - .06) * i / n; p.box(x - .025, x + .025, y - .02, y + .02, z, z + h - .07, C + "shade_w", skip="ktb")


def side_slot(name, x, y0, y1, z0, z1, every=1.5, seed_=1, much=.4, lit=(), eye=1, **how):
    """The same strip of dark windows in a wall one looks along, at x. eye: 1 one sees it from the right, -1 from the left."""
    import random
    r = random.Random(seed_); own = dict(dict(sun=0, cast=0), **how); at = Vector((x + 40 * eye, -16, (z0 + z1) / 2))
    q = lambda k, a, b, lo, hi, m, o: k.face([(x + eye * o, a, lo), (x + eye * o, b, lo), (x + eye * o, b, hi), (x + eye * o, a, hi)], m)
    with S.part(name, line=.6, **own) as p:
        q(Skin(p, at), y0, y1, z0, z1, C + "far_glass", .02)
    with S.part(name + ", floors", line=0, **own) as p:
        k = Skin(p, at); q(k, y1 - .22, y1, z0, z1, C + "far_glass_e", .06); z, i = z0 + every * .6, 0; w = y1 - y0
        while z < z1 - .3:
            h = min(every, z1 - z)
            if i in lit:
                q(k, y0, y1 - .22, z + .06, z + h - .06, N + "room", .04); q(k, y0 + .1, y1 - .4, z + h - .36, z + h - .26, N + "room_l", .10); q(k, y0, y1 - .22, z + .06, z + .06 + h * .32, N + "room_d", .07)
            elif r.random() < much:
                a = y0 + w * r.uniform(.08, .30); q(k, a, a + w * r.uniform(.3, .5), z + .30, z + .42, C + "cyan", .12)
            elif r.random() < .4:
                q(k, y0, y1 - .22, z + .06, z + h - .06, C + "far_glass_c", .04)
            q(k, y0, y1, z - .035, z + .035, C + "far_glass_a", .10); z += every; i += 1
