"""Drowned Porter: a carrier as big as a cart, on hands and feet. A shell with a slit of light at its lower edge, a crate strapped on its back, barrels for
forearms and hands as wide as she is long. An exact model: its render is inked straight into finished drawings (art/ink/exact.py), nobody paints
over it. How he moves: clips_porter.py.

Every stiff piece hangs on one plain 4x4 matrix. x is to the right in the picture, y into it, z up; the floor is z = 0 and he looks to the right, half at us
(yaw: 0 looks right, 90 at us). N is the arm and leg that is nearer to us, his right one. The picture is taken from a little above (ABOVE): what is nearer
stands lower in it, so the hands are really in front of the feet.
"""
import math
import os
from fnmatch import fnmatch

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

import inkmat as im

D = math.radians
rot = lambda a, axis: Matrix.Rotation(D(a), 4, axis)
move = lambda *v: Matrix.Translation(v[0] if len(v) == 1 else v)
ABOVE, RAISE = 9.5, .05                         # from how many degrees above he is seen, and where the floor line of the game cuts through him

# lit, shadow
C = dict(cream=("#D3C0AB", "#67584C"), moss=("#8A7E60", "#4C4435"), weed=("#6F664C", "#433C2F"), box=("#5A4542", "#372826"), beam=("#644E4A", "#3F2F2C"), shut=("#45343A", "#33262A"), shutbeam=("#4E3B3F", "#3A2B2F"),
         iron=("#83705C", "#564941"), strap=("#814E50", "#54333A"), red=("#6C4341", "#432E2D"), slime=("#77703F", "#4A452E"), wood=("#836A55", "#4E4038"),
         grey=("#665650", "#2C2525"), stone=("#57494A", "#302829"), dark=("#2A2425", "#1B1718"), joint=("#4C4243", "#262122"), knuckle=("#D9C7B3", "#6C5C50"), paper=("#B9573F", "#6E332B"))
PLAIN = dict(black="#1B1718", ink="#1D1617", pit="#2B2122", lamp="#F8C772", hot="#FFF1C4", dim="#6A4E30", glass="#241D1D", hollow="#67584C")       # the same in light and shadow

# the lengths of him, in cells
UARM, FARM = .60, .78
THIGH, SHIN, ANKLE = .45, .43, .15
HIP = .24
SHOULDER = Vector((.02, .58, .00))              # from the middle of the shell
BOX = (.50, .50, .285)                          # half of its length, width and height


# ------------------------------------------------------------------ shapes
def noise(x, y, seed=0):
    """Smooth and between 0 and 1."""
    def h(i, j):
        q = (i * 374761393 + j * 668265263 + seed * 1442695041) & 0xFFFFFFFF
        q = ((q ^ (q >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((q ^ (q >> 16)) & 0xFFFF) / 65535
    i, j = math.floor(x), math.floor(y)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (h(i, j) * (1 - u) + h(i + 1, j) * u) * (1 - v) + (h(i, j + 1) * (1 - u) + h(i + 1, j + 1) * u) * v


def table(x, *pts):
    """Straight lines from point to point: (x, y)"""
    if x <= pts[0][0]:
        return pts[0][1]
    for (a, p), (b, q) in zip(pts, pts[1:]):
        if x <= b:
            return p + (q - p) * (x - a) / (b - a)
    return pts[-1][1]


def outward(geo):
    b = bmesh.new()
    vs = [b.verts.new(p) for p in geo[0]]
    for f in geo[1]:
        try:
            b.faces.new([vs[i] for i in f])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    b.verts.index_update()
    out = [tuple(v.co) for v in b.verts], [tuple(v.index for v in f.verts) for f in b.faces]
    b.free()
    return out


class Kit:
    """Collects the pieces of every bone. Pieces with the same line name have no line between them. quiet: no line at its own folds either.
    For the far side everything is built as it stands, for the near side as in a mirror."""

    def __init__(self, mats):
        self.m, self.b, self.ids = mats, {}, {}

    def pid(self, bone, line):
        return self.ids.setdefault((bone[-1] if bone[-1] in "NF" else "") + line, 100 + 7 * len(self.ids))

    def add(self, bone, geo, paint, line, quiet=True, open_=False, mirror=False, at=None):
        v, f = geo if open_ else outward(geo)
        if at is not None:
            v = [tuple(at @ Vector(p)) for p in v]
        if mirror:
            v = [(x, -y, z) for x, y, z in v]
        self.b.setdefault(bone, im.Builder()).add((v, f), self.m[paint + ("_" if quiet and paint in C else "")], pid=self.pid(bone, line))

    def sheet(self, bone, at, us, vs, paint, line, mirror=False, closed=False):
        """A fine net over a curved face. at(u, v): the place. paint and line may be functions of the middle of a mesh."""
        n = len(us)
        v = [tuple(at(a, b)) for b in vs for a in us]
        if mirror:
            v = [(x, -y, z) for x, y, z in v]
        heaps = {}
        for j in range(len(vs) - 1):
            for i in range(n if closed else n - 1):
                k = (i + 1) % n
                a, b = (us[i] + us[k] + (360 if k < i else 0)) / 2, (vs[j] + vs[j + 1]) / 2
                key = (paint(a, b) if callable(paint) else paint, line(a, b) if callable(line) else line)
                if key[0]:
                    heaps.setdefault(key, []).append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
        for (p, q), f in heaps.items():
            used = sorted({i for g in f for i in g})
            new = {i: t for t, i in enumerate(used)}
            self.b.setdefault(bone, im.Builder()).add(([v[i] for i in used], [tuple(new[i] for i in g) for g in f]), self.m[p + ("_" if p in C else "")], pid=self.pid(bone, q))

    def mark(self, bone, a, b, up, w, line, mirror=False, paint="ink", bend=0.0):
        """A stroke of ink on a face: thick in the middle, pointed at its ends. up: the way out of that face."""
        a, b, up = Vector(a), Vector(b), Vector(up).normalized()
        side = up.cross(b - a).normalized()
        n = 6
        v, f = [], []
        for i in range(n + 1):
            t = i / n
            h = w * .5 * (.35 + .65 * math.sin(math.pi * t)) if 0 < t < 1 else w * .12
            q = a.lerp(b, t) + up * .005 + side * bend * math.sin(math.pi * t)
            v += [tuple(q - side * h), tuple(q + side * h)]
        f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]
        self.add(bone, (v, f), paint, line, open_=True, mirror=mirror)

    def stroke(self, bone, way, w, line, mirror=False, paint="ink"):
        """An even line of ink along a curved face, its ends a little thinner. way: (place, the way out)"""
        v, n = [], len(way)
        for i, (p, up) in enumerate(way):
            up = up.normalized()
            side = up.cross(way[min(i + 1, n - 1)][0] - way[max(i - 1, 0)][0]).normalized()
            h = w * .5 * min(1, .35 + .65 * min(i, n - 1 - i) / 2.5)
            v += [tuple(p + up * .004 - side * h), tuple(p + up * .004 + side * h)]
        self.add(bone, (v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]), paint, line, open_=True, mirror=mirror)

    def ring(self, bone, c, up, r, line, mirror=False, w=.011, paint="ink"):
        c, up = Vector(c), Vector(up).normalized()
        a = up.orthogonal().normalized()
        b = up.cross(a)
        n = 14
        p = lambda q, k: tuple(c + up * .005 + (a * math.cos(math.tau * k / n) + b * math.sin(math.tau * k / n)) * q)
        v = [p(q, k) for q in (r - w / 2, r + w / 2) for k in range(n)]
        self.add(bone, (v, [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]), paint, line, open_=True, mirror=mirror)

    def done(self):
        return {k: b.build(k, smooth_angle=0) for k, b in self.b.items()}


def block(x0, x1, y0, y1, z0, z1, c=.0):
    """A box; c takes its edges off on all sides."""
    if not c:
        return im.box(x0, x1, y0, y1, z0, z1)
    r = lambda z, k: [(x0 + c + k, y0 + k, z), (x1 - c - k, y0 + k, z), (x1 - k, y0 + c + k, z), (x1 - k, y1 - c - k, z), (x1 - c - k, y1 - k, z), (x0 + c + k, y1 - k, z), (x0 + k, y1 - c - k, z), (x0 + k, y0 + c + k, z)]
    return im.loft([r(z0, c * .6), r(z0 + c * .6, 0), r(z1 - c * .6, 0), r(z1, c * .6)])


def tube(*r, n=24, sx=1.0, sy=1.0, power=1.0):
    """Rings round z: (z, radius[, x, y]). power < 1: more square."""
    def ring(z, q, x=0.0, y=0.0):
        s = lambda v: math.copysign(abs(v) ** power, v)
        return [(x + q * sx * s(math.cos(math.tau * k / n)), y + q * sy * s(math.sin(math.tau * k / n)), z) for k in range(n)]
    return im.loft([ring(*q) for q in r])


# ------------------------------------------------------------------ the shell
A_FRONT, A_BACK, B_SIDE, C_UP = .57, .50, .70, .53


def edge(phi):
    """How low the shell reaches, all round. 0 is his front."""
    a = abs(phi)
    return table(a, (0, -.455), (11, -.450), (26, -.400), (45, -.290), (62, -.205), (90, -.170), (130, -.20), (180, -.22))


def shell_at(phi, t, off=0.0):
    """t: 0 at the crown, 1 at the lower edge."""
    e = edge(phi)
    a = t * math.acos(max(-1, e / C_UP))
    c, s = math.cos(a), math.sin(a)
    r = s ** 1.02 if c > 0 else s ** .42
    f = math.cos(D(phi))
    wide = 1 + .035 * math.exp(-(phi / 13) ** 2)                      # his front plate stands out a little, like a keel
    return Vector(((A_FRONT if f > 0 else A_BACK) * r * f * wide + off * f * s, (B_SIDE * r + off * s) * math.sin(D(phi)), C_UP * c + off * c))


def span(a, b, n):
    return [a + (b - a) * i / n for i in range(n + 1)]


US = span(-180, -112, 34) + span(-112, 112, 448)[1:] + span(112, 180, 34)[1:-1]
VS = span(0, .30, 24) + span(.30, 1, 110)[1:]


SEAMS = (([(-112, .52), (-85, .44), (-70, .345), (-51, .263), (-28.5, .20), (-11, .175)], .013), ([(-55, .575), (-54.5, .523), (-52, .434), (-46.5, .37), (-39, .319), (-30, .287), (-21.5, .275), (-15, .292), (-10.5, .319), (-7, .357)], .013),
         ([(16.5, .205), (18.5, .275), (19, .338), (19, .472), (18, .535), (17, .637), (17, .82), (17, 1)], .0135), ([(20.5, .22), (27.5, .275), (32.5, .345), (36, .42), (40, .49)], .013),
         ([(-4.5, .415), (-3.5, .446), (-3, .491)], .012), ([(-2.5, .535), (-2.5, .599), (-2.5, .663), (-3, .71)], .013), ([(-4, .80), (-5.5, .875)], .012), ([(30.5, .497), (39, .51)], .011))
HOLLOWS = (((-27.5, .277), (-21.5, .277), (-10, .178)), ((19.5, .389), (24.5, .459), (18.5, .487)), ((-61, .555), (-54.5, .512), (-54.5, .58), (-60, .614)), ((40, .485), (47, .46), (49, .56), (45, .55)))


def growth():
    """Where the river has grown on him: porter_growth.png, taken from the drawing. Rows of the shell, 448 wide, then 200 rows for each barrel."""
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../source/porter_growth.png")
    p = bpy.data.images.load(os.path.abspath(f), check_existing=True)
    p.colorspace_settings.name = "Non-Color"
    w, h = p.size
    a = np.empty(w * h * 4, np.float32)
    p.pixels.foreach_get(a)
    return (a.reshape(h, w, 4)[::-1, :, 0] * 255).round()


def smooth(q, n=6):
    """A soft line through these points."""
    out, m = [], len(q)
    for i in range(m - 1):
        a, b, c, d = (Vector(q[min(max(j, 0), m - 1)]) for j in (i - 1, i, i + 1, i + 2))
        for s in range(n):
            t = s / n
            out.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return out + [tuple(q[-1])]


def shell(k):
    us, vs = US, VS

    green = growth()

    def paint(u, v):
        i, j = int((u + 112) * 2), min(int(np.searchsorted(vs, v)) - 1, len(vs) - 1)
        q = green[j][i] if 0 <= i < 448 else 0
        return "weed" if q > 190 else "moss" if q > 60 else "cream"

    k.sheet("chest", shell_at, us, vs, paint, lambda u, v: "shell" if abs(u) < 112 else "back", closed=True)
    # the seams and the hollows where they meet, laid over from the drawing: (angle, how far down)
    for q, w in SEAMS:
        k.stroke("chest", [(shell_at(u, v), shell_at(u, v, .1) - shell_at(u, v)) for u, v in smooth(q)], w, "shell")
    for q in HOLLOWS:
        v = [tuple(shell_at(a, b, .004)) for a, b in q]
        k.add("chest", (v, [tuple(range(len(v)))]), "hollow", "shell", open_=True)
    # the edge is thick, and it is dark under it
    n = [u for u in us if True]
    k.sheet("chest", lambda u, v: shell_at(u, 1, -.0) * 1.0 + (Vector((0, 0, 0)) if v == 0 else (shell_at(u, 1) * -.10 * v + Vector((0, 0, .02 * v)))), n[::4], [0, 1], "cream", "rim", closed=True)
    k.sheet("chest", lambda u, v: shell_at(u, 1) * (.90 - .9 * v) + Vector((0, 0, .02)), n[::8], [0, 1], "black", "under", closed=True)


def head(k):
    """Under the shell: a dark head with a grey jaw. It can look about a little."""
    k.add("head", im.ellipsoid((0, 0, 0), (.30, .29, .16), 40, 20), "black", "skull")
    # the jaw: a collar round its lower half, broad in front
    us = span(-96, 96, 48)
    prof = [(.305, -.035), (.335, -.045), (.330, -.100), (.27, -.150), (.12, -.175)]
    low = lambda u: 1 - .55 * (abs(u) / 96) ** 2.2
    def at(u, v):
        i = min(int(v), len(prof) - 2)
        (a, b), (c, d) = prof[i], prof[i + 1]
        r, z = a + (c - a) * (v - i), b + (d - b) * (v - i)
        z = -.02 + (z + .02) * low(u) + .13 * (abs(u) / 96) ** 2.0
        return Vector((r * math.cos(D(u)), r * .90 * math.sin(D(u)), z))
    k.sheet("head", at, us, [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4], "grey", "jaw")
    k.sheet("head", lambda u, v: at(u, 0) * (1 - .12 * v), us, [0, 1], "stone", "jawlip")
    k.mark("head", at(-20, 1.1), at(-25, 1.7), at(-20, 1.2), .014, "jaw")
    # the slit
    q = lambda u, z, r: Vector((r * math.cos(D(u)), r * .90 * math.sin(D(u)), z))
    for name, w, h in (("open", 13, .020), ("wide", 18, .038), ("thin", 12, .011)):
        for paint in ("lamp", "hot", "dim"):
            us2 = span(-w, w, 8)
            v = [tuple(q(u, .018 + s * h * (.86 if abs(u) == w and s < 0 else 1), .318)) for s in (-1, 1) for u in us2]
            m = len(us2)
            k.add(f"eye_{name}_{paint}", (v, [(i, i + 1, i + 1 + m, i + m) for i in range(m - 1)]), paint, "eye", open_=True)


# ------------------------------------------------------------------ the crate and its straps
def crate(k):
    a, b, h = BOX
    rnd = lambda *q: noise(*q, 77)
    # the body, sunk in; round it the beams, on every corner an iron shoe. face A: he carries it towards us; B: before him
    k.add("box", im.box(-a + .035, a - .035, -b + .035, b - .035, -h + .03, h - .03), "pit", "in", quiet=False)
    faces = [("A", rot(0, "Z"), a, b), ("B", rot(90, "Z"), b, a), ("C", rot(180, "Z"), a, b), ("D", rot(270, "Z"), b, a)]
    for name, R, w, d in faces:
        plank, beam = ("box", "beam") if name in "AD" else ("shut", "shutbeam")
        P = lambda x, z, out: R @ Vector((x, -d + out, z))
        up = R.to_3x3() @ Vector((0, -1, 0))
        def slab(x0, x1, z0, z1, o0, o1, paint, line, c=0.0):
            v = [P(x, z, o) for o in (o0, o1) for x, z in ((x0 + c * (o == o0), z0 + c * (o == o0)), (x1 - c * (o == o0), z0 + c * (o == o0)), (x1 - c * (o == o0), z1 - c * (o == o0)), (x0 + c * (o == o0), z1 - c * (o == o0)))]
            k.add("box", ([tuple(q) for q in v], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), paint, line)
        n = 4
        z0, z1 = -h + .10, h - .10
        for i in range(n):                                         # the boards behind the frame
            u0, u1 = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            slab(-w + .08, w - .08, u0 + .001, u1 - .001, .030, .05, plank, f"{name}board{i}")
            for j in range(2):                                     # its grain
                x = -w + .16 + (2 * w - .34) * rnd(i * 3.1 + j * 1.7, ord(name[0]) * .37)
                l = .05 + .13 * rnd(i * 1.3 + 9, j * 2.3 + ord(name[0]))
                z = u0 + (u1 - u0) * (.25 + .5 * rnd(j * 4.4, i * 1.9))
                if x + l < w - .10:
                    k.mark("box", P(x, z, .030), P(x + l, z + .006 * (rnd(i, j) - .5), .030), up, .010, f"{name}board{i}")
        # one board has been mended, one is chipped
        if name in "AC":
            for x in (.03, .15):
                k.mark("box", P(x, z0 + .004, .03), P(x + .004, z0 + .068, .03), up, .012, f"{name}board0")
            k.mark("box", P(.03, z0 + .012, .03), P(.10, z0 + .022, .03), up, .012, f"{name}board0")
        # the beams: above, below, and the posts
        slab(-w + .015, w - .015, h - .105, h - .010, .006, .06, beam, name + "top")
        slab(-w + .015, w - .015, -h + .010, -h + .105, .006, .06, beam, name + "low")
        for s in (-1, 1):
            x = sorted((s * (w - .010), s * (w - .092)))
            slab(x[0], x[1], -h + .06, h - .06, .004, .06, beam, f"{name}post{s}")
            k.mark("box", P(s * (w - .05), -h * .45, .004), P(s * (w - .045), h * .15, .004), up, .010, f"{name}post{s}")
            for v in (-1, 1):                                      # the iron
                x = sorted((s * (w + .012), s * (w - .125)))
                zz = sorted((v * (h + .012), v * (h - (.135 if v > 0 else .115))))
                slab(x[0], x[1], zz[0], zz[1], -.014, .06, "iron" if name in "AD" else "ironB", f"{name}iron{s}{v}")
                k.ring("box", P(s * (w - .055), v * (h - .058), -.014), up, .024, f"{name}iron{s}{v}")
                for q in (-.045, .045):
                    k.ring("box", P(s * (w - .055) + q, v * (h - .058) - q * .9, -.014), up, .004, f"{name}iron{s}{v}", w=.008)
        for j in range(4):
            x = -w + .22 + (2 * w - .5) * rnd(j * 2.7, 3.3 + ord(name[0]))
            for v in (-1, 1):
                k.mark("box", P(x, v * (h - .055), .006), P(x + .05 + .1 * rnd(j, v + 5.5), v * (h - .060), .006), up, .010, name + ("top" if v > 0 else "low"))
    # the lid: boards across, two battens over them
    for i in range(5):
        y0, y1 = -b + .05 + (2 * b - .10) * i / 5, -b + .05 + (2 * b - .10) * (i + 1) / 5
        k.add("box", im.box(-a + .02, a - .02, y0 + .002, y1 - .002, h - .04, h - .012), "beam", f"lid{i}")
        for j in range(3):
            x = -a + .12 + .7 * rnd(i * 2.2, j * 3.1 + 40)
            k.mark("box", (x, (y0 + y1) / 2 + .03 * (rnd(j, i) - .5), h - .012), (x + .06 + .14 * rnd(j + 3.3, i), (y0 + y1) / 2 + .03 * (rnd(j, i) - .5), h - .012), (0, 0, 1), .010, f"lid{i}")
    for x in (-.27, .27):
        k.add("box", im.box(x - .055, x + .055, -b + .03, b - .03, h - .02, h + .012), "box", f"batten{x}")
        for y in (-.32, 0, .32):
            k.ring("box", (x, y, h + .012), (0, 0, 1), .012, f"batten{x}", w=.012)
    # underneath, seen when he stands up
    for i in range(4):
        y0, y1 = -b + .06 + (2 * b - .12) * i / 4, -b + .06 + (2 * b - .12) * (i + 1) / 4
        k.add("box", im.box(-a + .05, a - .05, y0 + .004, y1 - .004, -h + .012, -h + .05), "box", f"floor{i}")


def ribbon(k, bone, pts, wide, paint, line, thick=.016, tip=False):
    """A strap through these places. pts: (place, the way out of what it lies on)"""
    v, f = [], []
    n = len(pts)
    for i, (p, up) in enumerate(pts):
        p, up = Vector(p), Vector(up).normalized()
        go = (Vector(pts[min(i + 1, n - 1)][0]) - Vector(pts[max(i - 1, 0)][0])).normalized()
        side = up.cross(go).normalized()
        w = wide * .5 * (.06 if tip and i == n - 1 else 1)
        v += [tuple(p - side * w), tuple(p + side * w), tuple(p + side * w + up * thick), tuple(p - side * w + up * thick)]
    for i in range(n - 1):
        a, b = 4 * i, 4 * i + 4
        f += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    f += [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    k.add(bone, (v, f), paint, line)


BOXYAW = -29                                     # he carries it with a corner to the front


# ------------------------------------------------------------------ what is left of the crate when he falls apart, and what was in it
def jagged(x0, x1, z0, z1, seed, ends=(0, 1)):
    """The outline of a board that broke off: long splinters at its right end, at its left one, or at both."""
    n = 5
    e = lambda x, way, q: [(x + way * (.10 * noise(i * 1.7, q, seed) + (.05 if i % 2 else -.02)), z0 + (z1 - z0) * i / n) for i in range(n + 1)]
    right = e(x1, 1, 3.3) if ends[1] else [(x1, z0), (x1, z1)]
    left = e(x0, -1, 7.7) if ends[0] else [(x0, z0), (x0, z1)]
    return right + left[::-1]


def plank(k, bone, pts, y0, y1, paint, line, at=None, grain=2):
    """A flat piece of wood, y0 is its good side."""
    n = len(pts)
    v = [(x, y0, z) for x, z in pts] + [(x, y1, z) for x, z in pts]
    k.add(bone, (v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]), paint, line, at=at)
    xs, zs = [p[0] for p in pts], [p[1] for p in pts]
    R = at or Matrix()
    for j in range(grain):
        z = min(zs) + (max(zs) - min(zs)) * (.28 + .4 * j + .1 * noise(j * 3.1, len(line), 5))
        x = min(xs) + .12 + (max(xs) - min(xs) - .3) * noise(j * 2.3, z * 9, 7)
        k.mark(bone, R @ Vector((x, y0, z)), R @ Vector((x + .10 + .08 * noise(j, 4.4, 9), y0, z + .008)), R.to_3x3() @ Vector((0, -1, 0)), .011, line)


def wreck(k):
    a, b, h = BOX
    for bone, w, dull, s in (("x_wallA", a, False, 1), ("x_wallB", b, True, -1)):
        wood, beam_, iron_ = ("shut", "shutbeam", "ironB") if dull else ("box", "beam", "iron")
        P = lambda q: [(s * x, z) for x, z in q][::s]
        for i, e in enumerate((.16, -.10, .30, .02)):
            u0, u1 = -h + .10 + (2 * h - .20) * i / 4, -h + .10 + (2 * h - .20) * (i + 1) / 4
            plank(k, bone, P(jagged(-w + .08, e, u0 + .004, u1 - .004, 60 + i + 9 * dull, (0, 1))), .030, .06, wood, f"b{i}")
        plank(k, bone, P(jagged(-w + .015, .06, h - .105, h - .010, 71, (0, 1))), .0, .075, beam_, "top", grain=1)
        plank(k, bone, P(jagged(-w + .015, -.12, -h + .010, -h + .105, 73, (0, 1))), .0, .075, beam_, "low", grain=1)
        plank(k, bone, P([(-w + .010, -h + .06), (-w + .092, -h + .06), (-w + .092, h - .06), (-w + .010, h - .06)]), -.004, .075, beam_, "post", grain=0)
        for v in (-1, 1):
            z = sorted((v * (h + .012), v * (h - .125)))
            plank(k, bone, P([(-w - .012, z[0]), (-w + .125, z[0]), (-w + .125, z[1]), (-w - .012, z[1])]), -.02, .09, iron_, f"iron{v}", grain=0)
            k.ring(bone, (s * (-w + .055), -.02, v * (h - .058)), (0, -1, 0), .024, f"iron{v}")
    # the lid, broken across its battens
    for i, (e0, e1) in enumerate(((-.42, .30), (-.36, .44), (-.47, .12), (-.30, .40))):
        z0, z1 = -.30 + .15 * i, -.30 + .15 * (i + 1)
        plank(k, "x_lid", jagged(e0, e1, z0 + .003, z1 - .003, 81 + i, (i % 2, 1)), .0, .03, "beam", f"l{i}")
    plank(k, "x_lid", jagged(-.055, .055, -.26, .36, 91, (0, 0)), -.03, .0, "box", "batten", at=move(-.12, 0, 0), grain=0)
    for z in (-.2, .02, .24):
        k.ring("x_lid", (-.12, -.03, z), (0, -1, 0), .013, "batten", w=.012)
    plank(k, "x_plank", jagged(-.38, .34, -.055, .055, 95), .0, .035, "box", "p")
    plank(k, "x_slat", jagged(-.24, .26, -.05, .05, 97), .0, .06, "shutbeam", "p")
    # a jar with a cloth tied over it
    k.add("x_jar", tube((-.20, .10), (-.19, .125), (-.08, .185), (.04, .195), (.12, .165), (.165, .105), (.19, .10), n=32), "wood", "jar")
    k.add("x_jar", tube((.165, .118), (.20, .128), (.225, .110), (.232, .02), n=24), "cream", "cloth")
    k.add("x_jar", tube((.140, .150), (.150, .152), (.180, .118), n=24), "cream", "cloth")
    k.add("x_jar", tube((.158, .127), (.176, .127), n=24), "red", "cord")
    k.add("x_jar", tube((-.045, .1915), (.0, .1975), n=32), "strap", "band")
    k.mark("x_jar", (-.10, -.160, .06), (-.13, -.105, -.10), (-.5, -1, 0), .013, "jar")
    # a coat, wet and heavy, as it falls
    fold = lambda x, z: .045 * math.sin(x * 21 + z * 2.4) * table(z, (-.50, 1.0), (.25, .15))
    out_ = lambda x, z: -.075 * math.sqrt(max(0, 1 - (x / (table(z, (-.52, .31), (.0, .20), (.28, .17)) + .01)) ** 2)) + fold(x, z)
    xs = span(-1, 1, 40)
    low = lambda u: -.50 + .035 * math.sin(u * 7.0) + .05 * u
    for back in (0, 1):
        at = lambda u, v, back=back: (lambda z: (lambda x: Vector((x, -out_(x, z) * .8 if back else out_(x, z), z)))(u * table(z, (-.52, .31), (.0, .20), (.28, .17))))(low(u) + (.30 - low(u)) * v)
        k.sheet("x_coat", at, xs, span(0, 1, 30), "weed" if not back else "slime", "coat")
    for s in (-1, 1):
        q = [Vector((s * .15, 0, .24)), Vector((s * .27, -.03, .10)), Vector((s * .33, -.05, -.10)), Vector((s * .315, -.06, -.27))]
        rings = []
        for c, r_ in zip(map(Vector, smooth(q, 5)), span(0, 1, 60)):
            w = .085 + .02 * r_
            rings.append([(c.x + w * math.cos(math.tau * i / 16), c.y + .055 * math.sin(math.tau * i / 16), c.z + s * 0) for i in range(16)])
        k.add("x_coat", im.loft(rings), "weed", f"sleeve{s}")
        k.mark("x_coat", (s * .27, -.11, .06), (s * .31, -.115, -.10), (0, -1, 0), .012, f"sleeve{s}")
        k.add("x_coat", im.loft([[(s * .02, y, .16), (s * .10, y, .30), (s * .15, y, .33), (s * .16, y, .27)] for y in (-.10, -.07)]), "moss", f"collar{s}")
    k.mark("x_coat", (.0, -.085, .20), (.01, -.11, -.44), (0, -1, 0), .016, "coat")
    for x, z0, z1 in ((-.11, .02, -.40), (.12, -.06, -.42), (.20, -.22, -.46), (-.20, -.20, -.44)):
        k.mark("x_coat", (x * .9, out_(x * .9, z0) - .01, z0), (x * 1.1, out_(x * 1.1, z1) - .01, z1), (0, -1, 0), .013, "coat")
    for z in (.08, -.04, -.16):
        k.ring("x_coat", (.045, -.10, z), (0, -1, 0), .012, "coat")
    # a child's lantern: paper on hoops, a loop, a stick
    ribs = 7
    for i in range(ribs):
        z0, z1 = -.13 + .26 * i / ribs, -.13 + .26 * (i + 1) / ribs
        r_ = lambda z: .155 * math.sqrt(max(0, 1 - (z / .175) ** 2))
        k.add("x_lamp", tube((z0 + .001, r_(z0)), ((z0 + z1) / 2, r_((z0 + z1) / 2) + .012), (z1 - .001, r_(z1)), n=28), "paper", f"rib{i}")
    for z in (-.15, .13):
        k.add("x_lamp", tube((z, .085), (z + .035, .085), n=20), "dark", f"cap{z}")
    k.add("x_lamp", tube((-.24, .012), (-.15, .012), n=8), "red", "tassel")
    k.add("x_lamp", tube((-.31, .034), (-.23, .018), n=10), "red", "tassel")
    ring_ = [(Vector((.075 * math.cos(q), 0, .165 + .105 * math.sin(q))), 0) for q in [math.pi * i / 14 for i in range(15)]]
    k.add("x_lamp", im.loft([[(c.x * f, y, .165 + (c.z - .165) * f) for f, y in ((.88, -.01), (1.1, -.01), (1.1, .01), (.88, .01))] for c, _ in ring_]), "dark", "loop")
    k.add("x_lamp", tube((-.30, .013), (.34, .013), n=10), "wood", "stick", at=move(.20, -.01, .29) @ rot(68, "Y"))


def box_rest():
    """Where the crate sits on the shell."""
    return move(-.35, .22, .51) @ rot(-23, "Z") @ rot(-24, "Y") @ rot(23 - BOXYAW, "Z")


def straps(k):
    """Two of them: under the crate's lid, down its two front faces, over the shoulders and into the dark under the shell."""
    a, b, h = BOX
    B = box_rest()
    back = B.inverted()
    for tag, s in (("L", -1), ("R", 1)):
        # over the crate, in its own frame
        if s < 0:
            face = lambda x, z, o=0.0: Vector((x, -b - .016 - o, z))
            n, x0, x1 = Vector((0, -1, 0)), -.04, -.27
            over = [(Vector((x0, b * .9, h + .014)), Vector((0, 0, 1))), (Vector((x0, 0, h + .014)), Vector((0, 0, 1))), (Vector((x0, -b + .02, h + .014)), Vector((0, 0, 1)))]
        else:
            face = lambda x, z, o=0.0: Vector((a + .016 + o, x, z))
            n, x0, x1 = Vector((1, 0, 0)), -.07, .23
            over = [(Vector((-a * .9, x0, h + .014)), Vector((0, 0, 1))), (Vector((0, x0, h + .030)), Vector((0, 0, 1))), (Vector((a - .02, x0, h + .014)), Vector((0, 0, 1)))]
        bend = [(face(x0, h - .005), (n + Vector((0, 0, 1))))]
        down = [(face(x0 + (x1 - x0) * t, h - .03 - 2 * h * t), n) for t in (0, .33, .66, .97)]
        ribbon(k, "box", over + bend + down, .105, "strap", "strap" + tag)
        for t in (.22, .47, .72):
            q = face(x0 + (x1 - x0) * t, h - .03 - 2 * h * t, .016)
            k.mark("box", q + Vector((0, 0, .012)), q + (Vector((.028, 0, -.010)) if s < 0 else Vector((0, .028, -.010))), n, .012, "strap" + tag)
        # from there over the shoulder: the shell carries it
        q = lambda t, o: B @ face(x0 + (x1 - x0) * t, h - .03 - 2 * h * t, o)
        n = B.to_3x3() @ n
        way = [(q(.70, .010), n), (q(.86, .045), n)]
        for u, t, o in (((80, .50, .040), (76, .59, .026), (72, .68, .018), (68, .77, .016), (64, .87, .016), (59, 1, .016)) if s < 0 else ((60, .50, .03), (58.5, .60, .02), (55, .70, .016), (53, .80, .016), (47, .90, .016), (43, 1, .016))):
            p = shell_at(s * u, t, o)
            q = shell_at(s * u, t, o + .1) - p
            way.append((p, q))
        end = shell_at(s * (55 if s < 0 else 37), 1.0, -.03) + Vector((0, 0, -.09))
        way.append((end, way[-1][1]))
        a_, b_ = smooth([p for p, _ in way], 4), smooth([q.normalized() for _, q in way], 4)
        ribbon(k, "chest", list(zip(a_, b_)), .105, "strap", "strap" + tag, tip=True)


# ------------------------------------------------------------------ belly and hips
RINGS = 6


def belly(k):
    """Rings that slide out of each other when he stands up."""
    for j in range(RINGS):
        t = j / (RINGS - 1)
        r = .235 + .165 * t
        h = .105
        k.add(f"belly{j}", tube((-h, r * .90), (-h + .03, r * .985), (.0, r * 1.02), (h - .02, r), (h, r * .93), n=40, sx=.90, sy=1.10), "grey", f"belly{j}")
        k.add(f"belly{j}", tube((-h - .07, r * .86), (h + .07, r * .86), n=32, sx=.90, sy=1.10), "black", f"core")
        for s in (-1, 1):                                          # a fold down its front
            a = D(s * 24)
            k.add(f"belly{j}", ([(x * r * .915 * math.cos(a) , r * 1.12 * x * math.sin(a) + dy, z) for x, dy, z in ((1.0, -.008, -h + .02), (1.0, .008, -h + .02), (1.02, .008, h - .02), (1.02, -.008, h - .02))], [(0, 1, 2, 3)]), "ink", f"belly{j}", open_=True)
    e = lambda z, x0, x1, y, c: [(x1, y - c, z), (x1 - c, y, z), (x0 + c, y, z), (x0, y - c, z), (x0, -y + c, z), (x0 + c, -y, z), (x1 - c, -y, z), (x1, -y + c, z)]
    k.add("hips", im.loft([e(-.17, -.10, .12, .12, .05), e(-.06, -.18, .18, .19, .07), e(.09, -.21, .21, .24, .09), e(.15, -.18, .18, .21, .09)]), "dark", "hips")
    for s in (-1, 1):                                              # two bands of iron round them
        k.add("hips", im.loft([[(x, s * y0, z), (x, s * y1, z), (x - .05, s * y1, z), (x - .05, s * y0, z)] for x, y0, y1, z in ((.20, .08, .16, .14), (.215, .08, .16, .02), (.185, .065, .14, -.09), (.11, .05, .11, -.185))]), "grey", f"band{s}")


# ------------------------------------------------------------------ arms and legs, built for the far side (y > 0)
STAVES = 11


def barrel(k, bone, m, mine):
    """The forearm: a barrel over a barrel. mine: the near one has its hoop left, the far one is broken open"""
    turn_ = 9 if mine else 20
    green = growth()[-400:-200] if mine else growth()[-200:]
    for i in range(STAVES):                                        # the outer staves
        a0, a1 = turn_ + 360 * i / STAVES, turn_ + 360 * (i + 1) / STAVES
        mid = (a0 + a1) / 2
        top = -.085 + .035 * noise(i * 2.3, 1.0, 5 + mine) if mine else table((mid + 180) % 360 - 180, (-120, -.05), (-60, -.05), (-20, -.10), (20, -.28), (70, -.20), (130, -.05))
        low = -.80 - .03 * noise(i * 3.7, 4.0, 8 + mine)
        R = lambda z: table(z, (-.80, .325), (-.60, .338), (-.30, .325), (.0, .290))
        cut = .0 if mine else .05
        P0, P1 = (lambda z, off=0.0: Vector(((R(z) - off) * math.cos(D(a0)), (R(z) - off) * math.sin(D(a0)), z))), (lambda z, off=0.0: Vector(((R(z) - off) * math.cos(D(a1)), (R(z) - off) * math.sin(D(a1)), z)))
        slant = lambda s: top + (cut * (.5 - s) if not mine else .0)
        place_ = lambda u, z, off=0.0: P0(z, off).lerp(P1(z, off), u)
        zs = span(low, top, 64)
        fit = lambda u, v: place_(u, low + (slant(u) - low) * v)
        def paint(u, v):
            z = low + (slant(u) - low) * v
            ang = -((mid - 360 / STAVES * (.5 - u) + 180) % 360 - 180) if mine else (mid - 360 / STAVES * (.5 - u) + 180) % 360 - 180
            i, j = int((ang + 112) * 2), int((-.085 - z) / .725 * 199)
            return "slime" if 0 <= i < 448 and 0 <= j < 200 and green[j][i] > 60 else "red"
        k.sheet(bone, fit, span(0, 1, 26), span(0, 1, 110), paint, f"stave{i}", mirror=m)
        k.sheet(bone, lambda u, v: place_(u, slant(u), .045 * v), span(0, 1, 26), [0, 1], "red", f"stave{i}", mirror=m)      # its upper end, and its inside
        k.sheet(bone, lambda u, v: place_(u, slant(u) - .30 * v, .045), span(0, 1, 26), [0, 1], "pit", f"inside", mirror=m)
        for j in range(2):                                         # the grain
            u = .22 + .56 * noise(i * 1.9, j * 5.1, 51 + mine)
            z = -.60 + .52 * noise(i * 2.7, j * 3.3, 57 + mine)
            q = place_(u, z)
            k.mark(bone, q, place_(u + .03, z + .06 + .08 * noise(i, j, 59)), (q.x, q.y, 0), .010, f"stave{i}", mirror=m)
    k.add(bone, tube((-.60, .27), (-.10, .235), n=20), "black", "well", mirror=m)
    # the older staves inside: they stick out over the elbow
    n = 10 if mine else 8
    for i in range(n):
        if (i in (1, 2, 3, 4, 9)) if mine else (i in (3, 4, 5, 6)):
            continue
        a0, a1 = (-30 if mine else 24) + 360 * i / n + 2, (-30 if mine else 24) + 360 * (i + 1) / n - 2
        top = (.15 + .05 * noise(i * 3.1, 2.0, 61)) if mine else table(i, (0, .16), (1, .06), (2, .08), (7, .22))
        ring = lambda r, z: [(r * math.cos(D(a)), r * math.sin(D(a)), z) for a in (a0, a1)]
        q = ring(.250, -.32) + ring(.21, -.32)[::-1], ring(.258, top) + ring(.218, top - .01)[::-1]
        k.add(bone, im.loft(list(q)), "wood", f"old{i}", mirror=m)
        c = Vector((.255 * math.cos(D((a0 + a1) / 2)), .255 * math.sin(D((a0 + a1) / 2)), 0)) * math.cos(D((a1 - a0) / 2))
        for j in range(2):
            z = -.02 + .13 * noise(i * 1.1, j * 4.0, 63)
            t = Vector((-c.y, c.x, 0)).normalized() * (.10 * (noise(i, j * 2.0, 65) - .5))
            k.mark(bone, c + t + Vector((0, 0, z)), c + t + Vector((0, 0, z + .07)), c, .010, f"old{i}", mirror=m)
    if mine:                                                       # the hoop
        R = .338
        for i in range(STAVES):
            a0, a1 = turn_ + 360 * i / STAVES, turn_ + 360 * (i + 1) / STAVES
            ring = lambda z, r: [(r * math.cos(D(a)), r * math.sin(D(a)), z) for a in (a0, a1)]
            q = [ring(z, R + .040) + ring(z, R - .02)[::-1] for z in (-.715, -.595)]
            k.add(bone, im.loft(q), "iron", "hoop" + str(i // 2 if i % 2 else (i // 2)), mirror=m)
            c = Vector((math.cos(D((a0 + a1) / 2)), math.sin(D((a0 + a1) / 2)), 0))
            if i % 2 == 0:
                k.ring(bone, c * (R + .040) * math.cos(D(180 / STAVES)) + Vector((0, 0, -.655)), c, .024, "hoop" + str(i // 2 if i % 2 else (i // 2)), mirror=m)


FINGERS = ((-.265, .150, .155, .20, .165), (-.095, .158, .175, .215, .175), (.078, .156, .17, .205, .17), (.240, .140, .14, .175, .155))       # y, width, three lengths: from the thumb outwards


def limbs(k, t):
    m = t == "N"
    add = lambda bone, geo, paint, line, **q: k.add(bone + t, geo, paint, line, mirror=m, **q)
    # the shoulder: a pale cap over a dark ball
    add("uarm", im.ellipsoid((0, 0, -.02), (.215, .215, .215), 32, 18), "black", "ball")
    us, vs = span(0, 360, 72)[:-1], span(0, 1, 26)
    cap = lambda u, v: Vector((.245 * math.sin(D(118 * v)) ** .8 * math.cos(D(u)), .245 * math.sin(D(118 * v)) ** .8 * math.sin(D(u)), .03 + .215 * math.cos(D(118 * v))))
    k.sheet("cap" + t, cap, us, vs, "cream", "cap", mirror=m, closed=True)
    k.sheet("cap" + t, lambda u, v: cap(u, 1) * (1 - .22 * v), us, [0, 1], "cream", "cap", mirror=m, closed=True)
    # the upper arm: a pale sleeve, broad above, with a seam down its front
    prof = ((-.06, .185), (-.10, .215), (-.22, .230), (-.36, .220), (-.48, .195), (-.55, .16), (-.55, .13))
    line = lambda u, v: "sleeve"
    at = lambda u, v: Vector((table(v, *prof) * 1.0 * math.cos(D(u)), table(v, *prof) * 1.0 * math.sin(D(u)), v))
    rows = [z for z, _ in prof[:-1]]
    fine = sorted({round(z, 4) for a, b in zip(rows, rows[1:]) for z in span(a, b, 4)}, reverse=True)
    k.sheet("uarm" + t, at, us, fine, "cream", "sleeve", mirror=m, closed=True)
    add("uarm", tube((-.50, .16), (-.64, .15), n=24), "black", "sleeveend")
    for z0, z1 in ((-.10, -.30), (-.33, -.47)):
        k.mark("uarm" + t, at(38, z0), at(34, z1), at(36, z0 * .5 + z1 * .5) - Vector((0, 0, (z0 + z1) / 2)), .015, "sleeve", mirror=m)
    # the elbow and the second plate over it
    add("elbow", im.ellipsoid((0, 0, 0), (.165, .165, .165), 24, 14), "joint", "joint")
    add("elbow", tube((-.035, .175), (.035, .175), n=24, sx=.98), "joint", "jointring")
    add("elbow", im.loft([[(x * q * (1 if m else .84) + (.035 if m else .012), y * w * (1 if m else .92), z) for x, y in ((1, -.75), (1, .75), (.55, 1), (-.15, 1.05), (-.15, -1.05), (.55, -1))] for q, w, z in ((.13, .13, .20), (.19, .185, .13), (.205, .20, -.02), (.18, .18, -.12))]), "cream", "guard")
    # the barrel, and the wrist that comes out of it
    barrel(k, "farm" + t, m, t == "N")
    add("farm", im.ellipsoid((0, 0, -FARM), (.17, .17, .17), 24, 14), "dark", "wrist")
    add("farm", tube((-.70, .265), (-.84, .245), (-FARM - .08, .16), n=20), "dark", "wrist")
    # the hand: a slab, and on it four fingers of three blocks and a thumb of two. x runs to the finger tips, z out of its back
    add("hand", im.loft([[(x, y0, z0), (x, y1, z0), (x, y1 - .03, z1), (x, y0 + .03, z1)] for x, y0, y1, z0, z1 in ((-.10, -.20, .20, -.08, .08), (.04, -.30, .28, -.10, .115), (.20, -.34, .31, -.10, .125), (.27, -.335, .305, -.085, .09))]), "dark", "palm")
    add("hand", im.ellipsoid((.02, 0, .02), (.19, .26, .155), 30, 16), "knuckle", "back")
    for j, (y, w, *l) in enumerate(FINGERS):
        for i, long in enumerate(l):
            q, r = w * (1 - .02 * i) / 2, .064 - .004 * i
            c = .020
            ring = lambda x, s: [(x, (-q + c) * s, -r * s), (x, (q - c) * s, -r * s), (x, q * s, (-r + c) * s), (x, q * s, (r - c) * s), (x, (q - c) * s, r * s), (x, (-q + c) * s, r * s), (x, -q * s, (r - c) * s), (x, -q * s, (-r + c) * s)]
            add(f"f{j}{i}", im.loft([ring(-.03, .80), ring(.0, .97), ring(.02, 1), ring(long - .016, 1), ring(long + .004, .90)]), "knuckle", f"f{j}{i}")
    for i, (long, w) in enumerate(((.26, .155), (.23, .165))):
        q, r = w / 2, .068
        ring = lambda x, s, f=1.0: [(x, -q * s * f, -r * s), (x, q * s * f, -r * s), (x, q * s * f, r * s * .7), (x, q * s * f * .75, r * s), (x, -q * s * f * .75, r * s), (x, -q * s * f, r * s * .7)]
        rs = [ring(-.03, .80), ring(.0, .95), ring(long * .55, 1.05), ring(long - .02, .95)] if i == 0 else [ring(-.02, .85), ring(.01, 1), ring(long * .55, 1.02), ring(long - .01, .62), ring(long, .5)]
        add(f"t{i}", im.loft(rs), "knuckle", f"t{i}")
    # the leg: dark, with stone-grey shells
    add("thigh", im.ellipsoid((0, 0, 0), (.165, .16, .165), 24, 14), "dark", "hipball")
    add("thigh", tube((-.02, .135), (-.12, .165), (-.32, .160), (-THIGH + .03, .12), n=20), "dark", "thighcore")
    add("thigh", im.loft([[(.02 + r * math.cos(D(a)), 1.02 * r * math.sin(D(a)), z) for a in span(-64, 64, 8)] + [(.02 + (r - .06) * math.cos(D(a)), (r - .06) * math.sin(D(a)), z) for a in span(64, -64, 8)] for r, z in ((.145, -.10), (.188, -.13), (.190, -.32), (.155, -.355))]), "grey", "thighplate")
    add("knee", im.ellipsoid((-.01, 0, 0), (.118, .112, .118), 24, 14), "dark", "kneeball")
    add("knee", tube((-.04, .098), (.04, .098), n=24), "dark", "kneering")
    add("shin", tube((-.06, .09), (-.10, .108), (-.27, .095), (-.30, .08), n=20), "grey", "shin")
    add("shin", tube((-.27, .105), (-.35, .105), n=20), "dark", "cuff")
    add("shin", im.ellipsoid((0, 0, -SHIN), (.09, .09, .09), 20, 12), "dark", "ankle")
    r = lambda z, x0, x1, y0, y1, c: [(x1 - c, y0, z), (x1, y0 + c, z), (x1, y1 - c, z), (x1 - c, y1, z), (x0 + c * .5, y1, z), (x0, y1 - c * .5, z), (x0, y0 + c * .5, z), (x0 + c * .5, y0, z)]
    add("foot", im.loft([r(.205, -.08, .09, -.085, .085, .03), r(.17, -.105, .12, -.11, .11, .03), r(.14, -.12, .14, -.12, .12, .03)]), "stone", "collar")
    add("foot", im.loft([r(.15, -.13, .18, -.135, .135, .03), r(.137, -.14, .205, -.147, .147, .03), r(.012, -.15, .23, -.165, .165, .03), r(0, -.14, .22, -.155, .155, .03)]), "stone", "foot")
    add("foot", im.box(.16, .236, .050, .062, .0, .142), "ink", "split")


KEPT = ("[!x]*",)                                # what is seen of him while he is whole
EYES = [f"eye_{a}_{b}" for a in ("open", "wide", "thin") for b in ("lamp", "hot", "dim")]
LIGHT = Vector((-.20, -.52, .83))
FAR = .55                                        # how far a shadow falls


def build():
    im.KEY_LIGHT = LIGHT.normalized()
    C["ironB"] = ("#54464A", "#3A2E30")
    m = {n: im.ink_material("b_" + n, *c, id_attr=True, bias=.06, shadow_len=FAR) for n, c in C.items()}
    m.update({n + "_": im.ink_material("b_" + n + "_", *c, id_attr=True, bias=.06, shadow_len=FAR, crease=False) for n, c in C.items()})
    m.update({n: im.ink_material("b_" + n, c, c, id_attr=True, emissive=True, crease=False) for n, c in PLAIN.items()})
    k = Kit(m)
    shell(k)
    head(k)
    crate(k)
    straps(k)
    wreck(k)
    belly(k)
    for t in "NF":
        limbs(k, t)
    o = k.done()
    for ob in o.values():
        ob.rotation_mode = "QUATERNION"
    return o


# ------------------------------------------------------------------ the pose
from clips_porter import CLIPS, STAND as REST  # noqa: E402,F401  (render_sprites.py reads CLIPS). The pose words are explained there.


def bend(a, c, l1, l2, pole):
    """Two bones from a to c: where the joint between them is, bent towards pole. What is too far away stretches them a little."""
    d = c - a
    r = max(d.length, .02)
    long = max(1.0, r / ((l1 + l2) * .998))
    l1, l2 = l1 * long, l2 * long
    u = d / r
    r = max(r, abs(l1 - l2) + .01)
    q = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    h = math.sqrt(max(l1 * l1 - q * q, 0))
    p = pole - u * pole.dot(u)
    return a + u * q + p.normalized() * h, long


def bone(a, b, front):
    """A frame at a whose -z runs to b, and whose x looks to `front` as far as it can."""
    z = (a - b).normalized()
    x = (front - z * front.dot(z)).normalized()
    return Matrix.Translation(a) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


# how a hand is held: the pitch of the palm is a word of its own, here only its fingers. Each block turns down by so much against the one before it;
# then how far they are spread; then the thumb: aside, down, its second block. On the floor it stands like a tent; the other ways are mixed in by their share
TENT = (5, 24, 9, 10, 52, 26, 14)
GRIPS = dict(side=(5, 24, 9, 4, 18, 14, 10), flat=(1, 2, 1, 13, 62, 4, 3), open=(-14, -8, 10, 13, 58, -6, 8), claw=(-24, 46, 38, 12, 50, 14, 38), limp=(24, 34, 24, 3, 38, 34, 20), fist=(58, 82, 62, 1, 30, 40, 50))


def hand(p, l, s, wrist_at):
    """All blocks of one hand. wrist_at: Vector, z is how high its lowest block hangs over the floor. Gives matrices and the place of the wrist."""
    g = [t + sum(p[l + n] * (q[i] - t) for n, q in GRIPS.items()) for i, t in enumerate(TENT)]
    curl, apart, thumb = g[:3], g[3], g[4:]
    H = rot(-p[l + "yaw"], "Z") @ rot(p[l + "pitch"], "Y") @ rot(p[l + "roll"], "X")
    M = {"hand": H}
    low = []
    for j, (y, w, *long) in enumerate(FINGERS):
        extra = p[l + "beat"] * (j - 1.2)                    # the fingers come down one after the other
        F = H @ move(.23, s * y, .025) @ rot(s * apart * (y * 6.0), "Z") @ rot(curl[0] * (1 + .10 * (j == 3)) + extra, "Y")
        for i in range(3):
            if i:
                F = F @ move(long[i - 1], 0, 0) @ rot(curl[i] + extra * .6, "Y")
            M[f"f{j}{i}"] = F
        low += [(F @ Vector((long[2] - .01, 0, z))).z for z in (-.056, .05)]
    T = H @ move(.05, -s * .26, -.02) @ rot(-s * thumb[0], "Z") @ rot(thumb[1], "Y")
    M["t0"] = T
    T = T @ move(.255, 0, 0) @ rot(s * 16, "Z") @ rot(thumb[2], "Y")
    M["t1"] = T
    low += [(T @ Vector((.22, 0, -.05))).z, (H @ Vector((.24, 0, -.09))).z, (H @ Vector((-.08, 0, -.08))).z]
    W = Vector((wrist_at.x, wrist_at.y, wrist_at.z - min(low)))
    return {n: move(W) @ q for n, q in M.items()}, W


def places(**given):
    p = dict(REST, **given)
    M = {}
    S = move(p["x"], 0, p["z"] + RAISE) @ rot(ABOVE, "X") @ Matrix.Diagonal((p["sx"], 1, p["sz"], 1))
    H = move(p["hx"], p["hy"], p["hz"]) @ rot(-p["hyaw"], "Z") @ rot(p["hpitch"], "Y") @ rot(p["hroll"], "X")
    B = move(p["cx"], p["cy"], p["cz"]) @ rot(-p["cyaw"], "Z") @ rot(p["cpitch"], "Y") @ rot(p["croll"], "X")
    M["hips"], M["chest"] = H, B
    M["head"] = B @ move(.235, 0, -.435) @ rot(-p["look"], "Z") @ rot(p["nod"], "Y")
    M["box"] = B @ move(p["bx"], 0, p["bz"]) @ move(-.34, 0, .28) @ rot(p["bpitch"], "Y") @ rot(p["broll"], "X") @ move(.34, 0, -.28) @ box_rest()
    # the belly runs from the hips into the shell, in a bow
    a, d = H @ Vector((-.01, 0, .14)), B @ Vector((-.06, 0, -.34))
    long = (d - a).length
    b, c = a + (H.to_3x3() @ Vector((0, 0, 1))) * long * .36, d + (B.to_3x3() @ Vector((-.15, 0, -1))) * long * .36
    front = (H.to_3x3() @ Vector((1, 0, 0)), B.to_3x3() @ Vector((1, 0, 0)))
    for j in range(RINGS):
        t = j / (RINGS - 1)
        t = .02 + .93 * t
        q = a * (1 - t) ** 3 + b * 3 * t * (1 - t) ** 2 + c * 3 * t * t * (1 - t) + d * t ** 3
        g = (b - a) * (1 - t) ** 2 + (c - b) * 2 * t * (1 - t) + (d - c) * t * t
        M[f"belly{j}"] = bone(q, q - g, front[0].lerp(front[1], t)) @ rot(p["wobble"] * math.sin(t * 5.5), "X")
    for t, s in (("N", -1), ("F", 1)):
        l = t.lower()
        # the leg
        fo = move(p[l + "fx"], p[l + "fy"], p[l + "fz"]) @ rot(-p[l + "fw"], "Z")
        at = Vector((.27 if p[l + "fa"] > 0 else -.18, 0, 0))
        fo = fo @ move(at) @ rot(p[l + "fa"], "Y") @ move(-at)
        hip, ank = H @ Vector((0, s * HIP, -.03)), fo @ Vector((0, 0, ANKLE + .05))
        pole = ((H.to_3x3() @ Vector((1, 0, 0))) + (fo.to_3x3() @ Vector((1, 0, 0)))).normalized() + H.to_3x3() @ Vector((0, s * p[l + "k"], 0)) + Vector((0, 0, .25))
        kn, long = bend(hip, ank, THIGH, SHIN, pole)
        M["thigh" + t] = bone(hip, kn, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["shin" + t] = bone(kn, ank, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["knee" + t] = bone(kn, kn + ((kn - hip).normalized() + (ank - kn).normalized()), pole)
        M["foot" + t] = fo
        p["leg" + t] = long
        # the hand, then the arm that reaches for it
        G, wr = hand(p, l, s, Vector((p[l + "x"], p[l + "y"], p[l + "z"])))
        for n, q in G.items():
            M[n + t] = q
        sh = B @ Vector((SHOULDER.x + p[l + "sx"], s * (SHOULDER.y - .3 * abs(p[l + "sz"])), SHOULDER.z + p[l + "sz"]))
        pole = Vector((p[l + "ex"], p[l + "ey"], p[l + "ez"]))
        el, long = bend(sh, wr, UARM, FARM, pole)
        p["reach" + t] = long
        ahead = B.to_3x3() @ Vector((1, 0, 0))
        out = B.to_3x3() @ Vector((0, s, 0))
        M["uarm" + t] = bone(sh, el, ahead + out * .3) @ Matrix.Diagonal((1, 1, long, 1))
        M["elbow" + t] = bone(el, el + ((el - sh).normalized() + (wr - el).normalized()) * .5 + Vector((0, 0, -.001)), (el - (sh + wr) * .5) + ahead * .05)
        face = Vector((0, -1, 0)) + G["hand"].to_3x3() @ Vector((.6, 0, 0))                    # the barrel shows its good side to us
        M["farm" + t] = bone(el, wr, face) @ Matrix.Diagonal((1, 1, long, 1)) @ move(0, 0, p[l + "slip"]) @ rot(s * p[l + "twist"], "Z")
        # the cap of the shoulder goes half of the way with the arm
        up = (B.to_3x3() @ Vector((.10, s * .62, .78))).normalized()
        way = -(el - sh).normalized()
        z = (up + way * .55).normalized()
        x = (ahead - z * ahead.dot(z)).normalized()
        M["cap" + t] = Matrix.Translation(sh) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()
    for e in EYES:
        M[e] = M["head"]
    a, b, _ = BOX                                                  # the pieces of the crate and what was in it (wreck): seen in the clip "parts" only
    M["x_wallA"], M["x_wallB"], M["x_lid"] = move(-.62, -.3, 2.0) @ rot(-14, "Z") @ rot(-7, "Y"), move(.55, -.3, 2.0) @ rot(16, "Z") @ rot(6, "Y"), move(0, -.3, 2.3) @ rot(8, "Z") @ rot(-16, "X")
    M["x_plank"], M["x_slat"] = move(-.35, -.3, 1.9) @ rot(9, "Z") @ rot(18, "Y"), move(.35, -.3, 2.0) @ rot(-12, "Z") @ rot(-24, "Y")
    M["x_jar"], M["x_coat"], M["x_lamp"] = move(-.25, -.3, 2.0) @ rot(-14, "Y") @ rot(18, "X"), move(.05, -.3, 1.9) @ rot(6, "Y"), move(.25, -.3, 2.0) @ rot(10, "Y") @ rot(12, "X")
    if p["mirror"]:
        S = Matrix.Diagonal((-1, 1, 1, 1)) @ S
    M = {n: S @ q for n, q in M.items()}
    at = lambda b, *v: M[b] @ Vector(v)
    pts = dict(hips=at("hips", 0, 0, 0), chest=at("chest", 0, 0, 0), eye=at("head", .32, 0, .018), top=at("box", 0, 0, BOX[2]), box=at("box", 0, 0, 0),
               handN=at("handN", .18, 0, 0), handF=at("handF", .18, 0, 0), wristN=at("handN", 0, 0, 0), wristF=at("handF", 0, 0, 0), elbowN=at("elbowN", 0, 0, 0), elbowF=at("elbowF", 0, 0, 0),
               footN=at("footN", 0, 0, 0), footF=at("footF", 0, 0, 0), belly=at("belly2", .3, 0, 0),
               dripA=at("box", -BOX[0], -BOX[1], -BOX[2]), dripB=at("box", BOX[0], -BOX[1], -BOX[2]), dripC=at("box", BOX[0], BOX[1], -BOX[2]), chin=at("chest", .5, 0, -.47))
    pts["glint"] = (pts["handN"] + pts["handF"]) / 2
    joints = dict(chest=pts["chest"], waist=pts["hips"], neck=at("chest", 0, 0, .4), box=pts["box"])
    for t in "NF":
        joints.update({"shoulder" + t: at("uarm" + t, 0, 0, 0), "elbow" + t: at("elbow" + t, 0, 0, 0), "wrist" + t: at("hand" + t, 0, 0, 0), "tip" + t: at("f12" + t, .1, 0, 0), "hip" + t: at("thigh" + t, 0, 0, 0), "knee" + t: at("knee" + t, 0, 0, 0),
                       "ankle" + t: at("foot" + t, 0, 0, ANKLE), "toe" + t: at("foot" + t, .28, 0, .05), "barrel" + t: at("farm" + t, 0, 0, -.35)})
    out = {n: [round(v[0], 4), round(v[2], 4)] for n, v in pts.items()}
    out["joints"] = {n: [round(v[0], 3), round(v[2], 3)] for n, v in joints.items()}
    return p, M, out


def split(M):
    """A matrix that also stretches or mirrors: place, turn, size. (Slant is left out where it is tiny.)"""
    a = np.array(M.to_3x3())
    u, s, v = np.linalg.svd(a)
    r, f = u @ v, 1
    if np.linalg.det(r) < 0:
        r, f = -r, -1
    size = [f * float(np.linalg.norm(a[:, i])) for i in range(3)]
    return M.to_translation(), Matrix([[float(x) for x in q] for q in r]).to_quaternion(), Vector(size)


def pose(o, f=None, **k):
    p, M, pts = places(**k)
    for name, ob in o.items():
        ob.matrix_parent_inverse = Matrix()
        ob.location, ob.rotation_quaternion, ob.scale = split(M[name])
        ob.hide_render = name.startswith("eye_") and name != f"eye_{p['eye']}_{p['lamp']}" or not any(fnmatch(name, q) for q in p.get("only", KEPT))
        if f is not None:
            for path in ("location", "rotation_quaternion", "scale", "hide_render"):
                ob.keyframe_insert(path, frame=f)
    way = LIGHT.normalized()
    if p["mirror"]:
        way.x = -way.x
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.node_tree else ():
            q = n.inputs[1] if n.type == "VECT_MATH" and n.operation == "DOT_PRODUCT" else n.inputs["Direction"] if n.bl_idname == "ShaderNodeRaycast" else None
            if q is not None:
                q.default_value = way
                if f is not None:
                    q.keyframe_insert("default_value", frame=f)
    return pts


def points(**k):
    return places(**k)[2]
