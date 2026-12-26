"""The round hall of the harbour: floor and quay wall, the doll, the ramp, the landing, the second half of the spiral, the paper crane under its beam,
the glass drum, the lit offices, the gallery and the bridge past her face. Everything stands where plan.md says."""
import json
import math
import os
import random

from place_kit import ROOT, arc, bend, circle, rect, rounded
from harbour_parts import Flat, Room, bar, evenly, pane, post, seam, wall

H, F = "harbour_", -1.5
CX, CY, RX, RY = 49.5, 3.0, 11.0, 10.0                                     # the glass drum
WAY = [(35, 0), (41, 0), (56, 5), (60, 5)]                                 # from the deck up to the landing
OVER = [(25, 7), (41, 7), (45, 8), (53, 8)]                                # bridge, slope, gallery


def oval(a, k=0.0):
    """A point of the drum, k cells inside it."""
    return CX + (RX - k) * math.cos(math.radians(a)), CY + (RY - k) * math.sin(math.radians(a))


class Near:
    """A part of the place that the tools for walls can draw on."""

    def __init__(self, p):
        self.p = p

    def poly(self, ps, mat):
        self.p.poly(ps, mat)

    def ink(self, ps, w=1.0):
        self.p.wire(ps, w)


def ring(p, a0, a1, k0, k1, z0, z1, mat, step=6.0, **own):
    """A piece of a flat ring along the drum: from the angle a0 to a1, k0 to k1 cells inside the glass, z0 to z1 high (numbers, or functions of the angle).
    own: another material for the inner face, the top, the bottom, "" leaves a face out."""
    n = max(1, round(abs(a1 - a0) / step))
    h = lambda z, a: z(a) if callable(z) else z
    q = lambda a, k, z: (*oval(a, k), h(z, a))
    for i in range(n):
        a, b = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
        for name, ps in (("inner", [q(b, k1, z0), q(a, k1, z0), q(a, k1, z1), q(b, k1, z1)]), ("top", [q(a, k0, z1), q(b, k0, z1), q(b, k1, z1), q(a, k1, z1)]), ("bottom", [q(b, k0, z0), q(a, k0, z0), q(a, k1, z0), q(b, k1, z0)])):
            m = own.get(name, mat)
            if m:
                p.poly(ps, m)


def line_on(p, a0, a1, k, z, w=0.6, step=6.0):
    n = max(1, round(abs(a1 - a0) / step))
    p.wire([(*oval(a0 + (a1 - a0) * i / n, k), z(a0 + (a1 - a0) * i / n) if callable(z) else z) for i in range(n + 1)], w)


# ================================================================== small things used again
def crane_solid():
    f = json.load(open(f"{ROOT}/art/source/holo/crane_still.json"))
    return f["points"], [q["at"] if isinstance(q, dict) else q for q in f["faces"]]


CRANE = crane_solid()


def crane_flat(p, x, y, z, high, way=1, rows=("mark_a", "mark_b", "mark_c")):
    """The paper crane as a small drawing: only the faces that look at us, the far ones first."""
    P, faces = CRANE
    some = []
    for q in faces:
        v = [P[i] for i in q]
        nx = sum((v[i][1] - v[(i + 1) % len(v)][1]) * (v[i][2] + v[(i + 1) % len(v)][2]) for i in range(len(v)))
        nz = sum((v[i][0] - v[(i + 1) % len(v)][0]) * (v[i][1] + v[(i + 1) % len(v)][1]) for i in range(len(v)))
        flat = [(a[0] * way * high, a[2] * high) for a in v]
        size = sum(flat[i][0] * flat[(i + 1) % len(flat)][1] - flat[(i + 1) % len(flat)][0] * flat[i][1] for i in range(len(flat)))
        if abs(size) < 1e-5 * high * high:
            continue
        s = 1 if size > 0 else -1
        light = -(nx * -0.45 + nz * 0.75) * 0  + abs(nz) / (abs(nx) + abs(nz) + 1e-6)
        some.append((sum(a[1] for a in v) / len(v), flat if s > 0 else flat[::-1], light))
    some.sort(key=lambda q: -q[0])
    for i, (_, flat, light) in enumerate(some):
        tone = rows[0] if light > 0.55 else rows[1] if light > 0.25 else rows[2]
        p.poly([(x + a, y - 0.0012 * i, z + b) for a, b in flat], H + tone)


def sign(S, name, x, y, z, way, when, post_to=None, size=0.56, hang=None):
    """The one mark of the way: a dark plate with a small crane of light. Its beak shows where to go. way: 1 to the right, as one builds it."""
    with S.part(name, when=when, cast=0) as p:
        w, h = 1.0, 0.8
        p.extrude([rounded(x - w / 2, x + w / 2, z, z + h, 0.05, 3)], "xz", y, y + 0.07, H + "mark_board", front=H + "mark_board", side=H + "mark_side")
        p.wire([(x - w / 2 + 0.05, y - 0.004, z + 0.05), (x + w / 2 - 0.05, y - 0.004, z + 0.05), (x + w / 2 - 0.05, y - 0.004, z + h - 0.05), (x - w / 2 + 0.05, y - 0.004, z + h - 0.05), (x - w / 2 + 0.05, y - 0.004, z + 0.05)], 0.35)
        if post_to is not None:
            p.box(x - 0.045, x + 0.045, y + 0.02, y + 0.10, post_to, z, H + "steel")
            p.box(x - 0.16, x + 0.16, y - 0.06, y + 0.18, post_to, post_to + 0.05, H + "steel")
        if hang is not None:
            for d in (-0.35, 0.35):
                p.box(x + d - 0.02, x + d + 0.02, y + 0.02, y + 0.06, z + h, hang, H + "steel")
    with S.part(name + ", light", when=when, line=0.35, sun=0, cast=0) as p:
        crane_flat(p, x - 0.02 * way, y - 0.012, z + 0.12, size, way)


def palm_tree(p, x, y, z, h, seed=1, n=11, leaf="leaf", dark="leaf_b"):
    """A palm in a tub, close: every leaf is a bent rib with narrow blades on both sides, the upper side lighter."""
    r = random.Random(seed)
    crown = z + h * 0.52
    path = [(x, y, z), (x + 0.03 * h * r.uniform(-1, 1), y, z + h * 0.28), (x, y, crown)]
    p.tube(bend(path, h * 0.12, 4), 0.045 + 0.012 * h, H + "bark", 8, r2=0.035 + 0.006 * h)
    for t in (0.12, 0.2, 0.28, 0.37, 0.45):
        p.wire([(x - 0.06, y - 0.09, z + h * t), (x + 0.05, y - 0.09, z + h * t + 0.02)], 0.4)
    order = sorted(range(n), key=lambda i: -abs(math.sin(math.radians(-28 + 236 * i / (n - 1)) * 1.0 + 0.4)))
    for k, i in enumerate(order):
        a = math.radians(-28 + 236 * i / (n - 1)) + r.uniform(-0.08, 0.08)
        L, d = h * r.uniform(0.50, 0.62), 0.05 - 0.028 * k
        yy = y + d * h * 0.5
        rib = lambda t: (x + math.cos(a) * L * t, crown + math.sin(a) * L * t - L * (0.40 + 0.22 * abs(math.cos(a))) * t * t)
        m, wide = 9, 0.15 * h
        for j in range(m):
            t0, t1 = 0.10 + 0.86 * j / m, 0.10 + 0.86 * (j + 0.62) / m
            (ax, az), (bx, bz) = rib(t0), rib(t1)
            ux, uz = bx - ax, bz - az
            q = math.hypot(ux, uz) or 1
            ux, uz = ux / q, uz / q
            w = wide * math.sin(math.pi * min(1.0, 0.18 + 0.86 * t0)) ** 0.7
            for s, mat in ((1, leaf), (-1, dark)):
                tip = (ax + ux * w * 0.9 - uz * w * s * 0.72, az + uz * w * 0.9 + ux * w * s * 0.72 - w * 0.25)
                tri = [(ax, yy, az), (bx, yy, bz), (tip[0], yy - 0.01, tip[1])]
                size = (tri[1][0] - tri[0][0]) * (tri[2][2] - tri[0][2]) - (tri[1][2] - tri[0][2]) * (tri[2][0] - tri[0][0])
                if abs(size) > 1e-6:
                    p.poly(tri if size > 0 else tri[::-1], H + mat)
        p.wire([(rib(t)[0], yy - 0.015, rib(t)[1]) for t in (0, 0.25, 0.5, 0.75, 1.0)], 0.5)


def tub(p, x, y, z, r=0.8, h=0.7):
    p.lathe(x, y, [(r * 0.86, z), (r, z + 0.10), (r, z + h - 0.10), (r * 0.94, z + h)], H + "tub", 20)
    p.poly([(x + r * 0.84 * math.cos(math.tau * i / 16), y + r * 0.84 * math.sin(math.tau * i / 16), z + h + 0.004) for i in range(16)], H + "soil")


def slab_light(p, line, x0, x1, deep, y=F + 0.10, w=0.055):
    """The warm line of light under the front edge of a slab."""
    h = lambda x: next(za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(line, line[1:]) if xa <= x <= xb + 1e-6)
    xs = [x0] + [x for x, _ in line if x0 < x < x1] + [x1]
    for a, b in zip(xs, xs[1:]):
        za, zb = h(a) - deep, h(b) - deep
        p.poly([(a, y - 0.03, za - w), (b, y - 0.03, zb - w), (b, y - 0.03, zb), (a, y - 0.03, za)], H + "lamp_near")
        p.poly([(b, y + 0.05, zb - w), (b, y - 0.03, zb - w), (a, y - 0.03, za - w), (a, y + 0.05, za - w)][::-1], H + "lamp_near")


# ================================================================== the floor and what it stands on
def floor(S):
    look = dict(side=H + "front", top=H + "hall", ramp=H + "ramp", bevel=0.05)
    with S.part("hall floor", floor=1) as p:
        p.ground(WAY[:2], F, 1.6, deep=0.65, **look)
        p.ground([(41, 0), (60, 0)], F, 1.6, deep=0.65, lip=H + "front", **look)
        out = [(35, 1.6), (60, 1.6)] + [oval(a) for a in range(6, 172, 6)] + [(38.6, 4.4), (35, 4.4)]
        p.extrude([out], "xy", -0.6, 0.0, H + "hall")
    with S.part("lines in the hall floor", floor=1, cast=0) as p:
        z = 0.006
        for k in (1.3, 1.55):
            line_on(p, 4, 166, k, z, 0.4)
        for a in range(12, 160, 12):
            p.wire([(*oval(a, 1.55), z), (*oval(a, 6.2), z)], 0.32)
        line_on(p, 0, 180, 6.2, z, 0.35)
        for x in (37.6, 40.6, 43.6, 46.6, 49.6, 52.6, 55.6, 58.6):
            p.wire([(x, F + 0.05, z), (x, 1.6, z)], 0.35)
        p.wire([(35, 1.05, z), (60, 1.05, z)], 0.35)
        p.poly([(35, 1.7, -0.3), (35.1, 1.7, -0.3), (35, 1.7, -0.29)], H + "hall")
    with S.part("mat at the entrance", floor=1, cast=0) as p:                 # an iron grate that takes the rain off the shoes
        p.box(35.25, 36.75, F + 0.12, 2.6, 0.0, 0.012, H + "grate", skip="b")
        for i in range(1, 12):
            x = 35.25 + 1.5 * i / 12
            p.wire([(x, F + 0.12, 0.016), (x, 2.6, 0.016)], 0.4)
    with S.part("quay wall under the hall") as p:
        p.box(35, 60.5, -1.24, 1.4, -9.8, -0.6, H + "front_low", front=H + "quay_wall")
        p.box(35, 60.5, -1.34, -1.24, -1.62, -1.34, H + "front_low"); p.box(35, 60.5, -1.38, -1.24, -9.8, -6.9, H + "front_low")
        r = random.Random(9)
        for j in range(4):
            z = -1.62 - 1.4 * j
            p.wire([(35, -1.246, z - 1.4), (60.5, -1.246, z - 1.4)], 0.6)
            x = 35.0 + (1.2 if j % 2 else 2.6)
            while x < 60.3:
                p.wire([(x, -1.246, z - (0.0 if j else 0.0)), (x, -1.246, z - 1.4)], 0.5); x += r.choice((2.4, 2.9, 3.3))
        for x in (36.6, 42.7, 48.9, 55.2):                                    # old fenders of wood, iron rings
            p.box(x - 0.17, x + 0.17, -1.46, -1.26, -7.2, -1.5, H + "fender")
            for z in (-2.0, -3.9, -5.8):
                p.box(x - 0.2, x + 0.2, -1.5, -1.44, z - 0.07, z + 0.07, H + "front_dark")
        for x in (39.8, 52.0):
            p.box(x - 0.14, x + 0.14, -1.30, -1.24, -2.25, -1.97, H + "plate")
            c = circle(x, -2.42, 0.22, 16)
            p.wire([(a, -1.33, b) for a, b in c + c[:1]], 1.6)
        for x, z, h, w in ((38.1, -1.62, 1.6, 0.06), (44.2, -1.62, 0.9, 0.05), (45.0, -1.62, 2.1, 0.05), (50.6, -1.62, 1.3, 0.06), (57.4, -1.62, 1.8, 0.05), (41.0, -1.62, 0.7, 0.04)):
            p.drip(x, z, -1.245, h, H + "front_stain", w)
        # a drain with a lamp in it: the hall stands on something old
        for k, m in ((0.62, "front_dark"), (0.50, "drain")):
            p.mark([(46.75 - k, -4.4), (46.75 + k, -4.4)] + circle(46.75, -2.9, k, 14, 0, 180), -1.25 - 0.004 * (k < 0.6), H + m)
        for d in (-0.3, -0.1, 0.1, 0.3):
            p.box(46.75 + d - 0.022, 46.75 + d + 0.022, -1.31, -1.27, -4.4, -2.9 + math.sqrt(0.25 - d * d), H + "front_dark")
        # beside lift 2 the wall fills half the picture: an old painted crane, faint, no lamp over it (it was taken for a way out); its beak points at the lift
        crane_flat(p, 58.0, -1.2445, -5.75, 2.1, 1, ("wall_paint", "wall_paint_b", "wall_paint_c"))
        for x, z, w, h in ((57.3, -4.9, 0.30, 0.07), (58.5, -5.2, 0.22, 0.05), (58.1, -4.35, 0.16, 0.06), (57.7, -5.45, 0.24, 0.05), (58.9, -4.6, 0.12, 0.05), (58.25, -4.95, 0.10, 0.10)):
            p.mark([(x - w, z), (x + w * 0.8, z - h * 0.4), (x + w, z + h * 0.7), (x - w * 0.7, z + h)], -1.2475, H + "wall_off")           # here the paint has come off
    N = -12.0                                                             # the hall lies open to us: no rain between her and the viewer either
    S.dry(38.5, 60.5, 16.45, 2.6, 13); S.dry(30, 45, 15.4, N, 2.6); S.dry(45, 53.5, 16.4, N, 2.6); S.dry(53.5, 60, 13.9, N, 2.6); S.dry(60, 65, 12.4, F, 2.6)
    S.dry(25, 41, 6.4, F, 2.4, leaks=6); S.dry(25, 30, 21.4, F, 2.6)
    S.says["still"] = [[35.4, 61, -3, 15.2], [30.4, 45.5, 14.5, 17.2]]          # and no strings of water before her face, as one sees it from the bridge


def doll(S):
    """The small thing the giant is a picture of: a greeting doll of porcelain in a ring of coral light, a lens behind her."""
    X, Y = 39.45, 3.2
    e = lambda k, z, a: (X + 1.55 * k * math.cos(a), Y + 1.25 * k * math.sin(a), z)
    with S.part("basin of the doll") as p:
        n = 32
        A = [math.tau * (i + 0.5) / n for i in range(n)]
        for z0, z1, k0, k1, m in ((0.0, 0.10, 1.06, 1.06, "plate"), (0.10, 0.60, 1.0, 1.0, "basin"), (0.60, 0.72, 1.04, 1.04, "basin_b")):
            for i in range(n):
                a, b = A[i], A[(i + 1) % n]
                p.face(p.pts([e(k0, z0, a), e(k0, z0, b), e(k1, z1, b), e(k1, z1, a)]), H + m, True)
            p.poly([e(k1, z1, a) for a in A], H + m); p.wire([e(k1 + 0.004, z1, a) for a in A[n // 2:] + A[:1]], 0.8)
        for a in (214, 246, 294, 326):                                         # a plate with small letters, seams
            p.wire([e(1.003, 0.10, math.radians(a)), e(1.003, 0.60, math.radians(a))], 0.4)
        p.tube([(X + 1.18, 4.1, 0.6), (X + 1.14, 4.35, 1.3), (X + 0.98, 4.38, 2.0)], 0.06, H + "brass", 8)
        p.cyl((X + 1.18, 4.1, 0.6), (X + 1.18, 4.1, 0.78), 0.13, H + "brass", 10)
    with S.part("ring of light", line=0.5, sun=0, cast=0) as p:
        n = 40
        A = [math.tau * i / n for i in range(n)]
        for a, b in zip(A, A[1:] + A[:1]):
            p.poly([e(0.92, 0.724, a), e(0.92, 0.724, b), e(0.68, 0.724, b), e(0.68, 0.724, a)], H + "ring_light")
        p.poly([e(0.68, 0.726, a) for a in A], H + "ring_dark")
        L, z = (X - 0.1, 4.36), 1.95                                           # the lens in its brass ring
        disc = lambda k, y, m, dx=0.0, dz=0.0, sq=1.0: p.poly([(L[0] + dx + k * math.cos(t), y, z + dz + k * sq * math.sin(t)) for t in A], H + m)
        disc(1.18, 4.36, "brass_lit"); disc(1.12, 4.355, "brass_dark"); disc(1.04, 4.35, "lens_dark"); disc(1.04, 4.345, "lens"); disc(0.80, 4.34, "lens", 0.05, -0.05)
        p.poly([(L[0] - 0.42 + 0.42 * math.cos(t) * math.cos(0.5) - 0.17 * math.sin(t) * math.sin(0.5), 4.335, z + 0.46 + 0.42 * math.cos(t) * math.sin(0.5) + 0.17 * math.sin(t) * math.cos(0.5)) for t in A], H + "lens_glint")
    rows = lambda n: {t: H + f"doll_{n}_{t}" for t in ("deep", "mid", "light", "line")}
    for i, n in enumerate(("cloth", "skin", "hair")):
        S.figure(f"doll {n}", f"doll_{n}", X, Y - 0.003 * i, 0.735, 1.72, rows(n))
    with S.part("key in her back", cast=0, line=0.6) as p:
        p.cyl((X - 0.30, Y - 0.02, 1.42), (X - 0.46, Y - 0.02, 1.42), 0.022, H + "brass", 8)
        for d in (-0.075, 0.075):
            p.mark(circle(X - 0.50, 1.42 + d, 0.065, 12), Y - 0.03, H + "brass_lit")
    with S.part("light of the ring", line=0, sun=0, cast=0, floor=1) as p:        # it lies on the floor round the basin, with a hard edge
        for k, m in ((1.62, "coral_pool"), (1.34, "coral_pool")):
            p.poly([(X + 1.55 * k * math.cos(a), max(F + 0.06, Y - 0.35 + 1.75 * k * math.sin(a)), 0.012 + 0.002 * k) for a in A], H + m)
        r = random.Random(3)
        for i in range(15):                                                     # torn strokes of it towards us, as on the wet deck
            y = 1.75 - 0.21 * i
            if y < F + 0.1:
                break
            w = 1.25 * r.choice((0.55, 0.75, 0.9, 1.0, 1.15)) * (1 - 0.02 * i)
            x = X + r.uniform(-0.12, 0.12)
            p.poly([(x - w, y - 0.055, 0.018), (x + w, y - 0.055, 0.018), (x + w * 0.93, y + 0.05, 0.018), (x - w * 0.95, y + 0.05, 0.018)], H + "deck_coral")
    with S.part("cone of the lens", line=0, sun=0, cast=0) as p:                  # her picture leaves through the glass, towards the giant
        for (r0, r1, m) in ((1.0, 1.75, "coral_cone"), (0.62, 1.15, "coral_cone")):
            q = lambda s, y, k, up: (L[0] + s * k + (0.10 * (y - 4.4) if s else 0), y, z + up * k)
            for up in (1, -1):
                ps = [(L[0] - r0, 4.45, z), (L[0] + r0, 4.45, z), (L[0] + r1 * 0.96, 9.0, z + 1.5 + up * r1), (L[0] - r1 * 0.96, 9.0, z + 1.5 + up * r1)]


def paper_crane(S):
    X, Y = 49.9, 6.0
    with S.part("column of the paper crane") as p:
        p.box(X - 0.62, X + 0.62, Y - 0.55, Y + 0.55, 0, 0.14, H + "plate"); p.box(X - 0.42, X + 0.42, Y - 0.38, Y + 0.38, 0.14, 2.78, H + "basin")
        p.box(X - 0.70, X + 0.70, Y - 0.62, Y + 0.62, 2.78, 2.86, H + "plate")
        for x in (-0.14, 0.14):
            p.wire([(X + x, Y - 0.388, 0.3), (X + x, Y - 0.388, 2.6)], 0.4)
        p.mark(rect(X - 0.24, X + 0.24, 2.1, 2.42), Y - 0.385, H + "brass")
        p.tube([(X + 0.42, Y, 0.3), (X + 0.60, Y, 0.3), (X + 0.60, Y, 0.03)], 0.03, H + "steel", 6)
    with S.part("light in the glass box", line=0.5, sun=0, cast=0) as p:
        p.box(X - 0.66, X + 0.66, Y - 0.58, Y + 0.58, 2.86, 2.985, H + "cyan_lit", skip="b")
        x0, x1, y0, y1 = X - 0.55, X + 0.55, Y - 0.5, Y + 0.5
        p.poly([(x0, y1, 3.0), (x1, y1, 3.0), (x1, y1, 4.0), (x0, y1, 4.0)], H + "glass_box"); p.poly([(x0, y0, 3.0), (x1, y0, 3.0), (x1, y0, 4.0), (x0, y0, 4.0)], H + "glass_box")
        t = 0.022
        for x in (x0, x1):
            for y in (y0, y1):
                p.box(x - t, x + t, y - t, y + t, 2.985, 4.0, H + "cyan_line", skip="tb")
        for y in (y0, y1):
            p.box(x0, x1, y - t, y + t, 4.0 - t, 4.0 + t, H + "cyan_line")
        for x in (x0, x1):
            p.box(x - t, x + t, y0, y1, 4.0 - t, 4.0 + t, H + "cyan_line")
    S.figure("paper crane", "crane_still", X - 0.04, Y, 3.06, 0.72, {"deep": H + "paper_deep", "mid": H + "paper_mid", "light": H + "paper_light", "line": H + "paper_line"})
    with S.part("beam of the crane", line=0, sun=0, cast=0) as p:                  # two cones in each other, up through the ring in the glass roof
        for r0, r1, top, y in ((0.42, 1.62, 16.6, 6.06), (0.22, 1.05, 16.6, 6.04)):
            p.poly([(X - r0, y, 3.05), (X + r0, y, 3.05), (X + r1, y, top), (X - r1, y, top)], H + "beam")
        r = random.Random(8)
        for i in range(9):                                                         # threads of light in it
            t = r.uniform(-0.85, 0.85); a = r.uniform(3.4, 9.0); b = a + r.uniform(2.5, 7.0)
            w = lambda z: 0.42 + 1.2 * (z - 3.05) / 13.5
            p.poly([(X + t * w(a) - 0.012, 6.03, a), (X + t * w(a) + 0.012, 6.03, a), (X + t * w(min(b, 16.4)) + 0.02, 6.03, min(b, 16.4)), (X + t * w(min(b, 16.4)) - 0.02, 6.03, min(b, 16.4))], H + "beam_thread")
    for i, (z, h) in enumerate(((4.75, 0.55), (6.35, 0.75), (8.7, 1.0), (11.0, 1.25))):
        S.hologram(f"small crane {i}", "crane_still", X - 0.1 * h, 5.95 - 0.004 * i, z, h, "cyan", rings=False)
    with S.part("light of the crane on the floor", line=0, sun=0, cast=0, floor=1) as p:
        r = random.Random(4)
        for i in range(17):
            y = 5.2 - 0.27 * i
            w = 0.62 * r.choice((0.5, 0.7, 0.85, 1.0, 1.25))
            x = X + r.uniform(-0.10, 0.10)
            p.poly([(x - w, y - 0.07, 0.014), (x + w, y - 0.07, 0.014), (x + w * 0.9, y + 0.06, 0.014), (x - w * 0.9, y + 0.06, 0.014)], H + "deck_pale")


def boards(p, line, x0, x1, y0, y1, n, lift=0.008):
    """Long boards on a slope: lines along it, and short ones where a board ends."""
    h = lambda x: next(za + (zb - za) * (x - xa) / (xb - xa) for (xa, za), (xb, zb) in zip(line, line[1:]) if xa <= x <= xb + 1e-6) + lift
    r = random.Random(int(x0 * 7 + n))
    ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    for y in ys[1:-1]:
        p.wire([(x0, y, h(x0)), (x1, y, h(x1))], 0.3)
    for a, b in zip(ys, ys[1:]):
        x = x0 + r.uniform(0.8, 2.6)
        while x < x1 - 0.4:
            p.wire([(x, a, h(x)), (x, b, h(x))], 0.3); x += r.uniform(2.2, 3.6)


def ramp(S):
    look = dict(top=H + "ramp", ramp=H + "ramp", side=H + "front", bevel=0.05)
    with S.part("ramp and landing", floor=1) as p:
        p.ground(WAY[1:], F, 1.6, deep=0.65, **look)
        p.ground([(56, 5), (60, 5)], 1.6, 5.0, deep=0.65, lip=H + "front", **look)
    with S.part("light under the ramp", line=0, sun=0, cast=0) as p:
        slab_light(p, WAY, 43.4, 60, 0.65)
    with S.part("rail of the ramp") as p:
        p.rail(WAY[1:], 41.6, 59.9, 1.58, H + "steel", h=1.02, step=2.42, r=0.036, bars=(0.52,))
    with S.part("marks on the ramp", cast=0) as p:
        for i in range(1, 15):
            x = 41 + i * 15 / 15.0
            if i % 3 == 0:
                z = (x - 41) / 3
                p.wire([(x, F - 0.006, z - 0.06), (x, F - 0.006, z - 0.62)], 0.42)
        boards(p, WAY, 41, 56, F + 0.06, 1.55, 5); boards(p, WAY, 56, 60, F + 0.06, 1.55, 5)
        p.bolts([(x + d, (x - 41) / 3 - 0.36) for x in (44, 47, 50, 53) for d in (-0.14, 0.14)], F, r=0.03, w=0.4)
        p.poly([(41, 0, -0.5), (41.1, 0, -0.5), (41, 0, -0.49)], H + "ramp")
    with S.part("floor under the ramp, in its light", line=0, sun=0, cast=0, floor=1) as p:
        p.poly([(45.5, F + 0.02, 0.012), (59.95, F + 0.02, 0.012), (59.95, 0.5, 0.012), (47.5, 0.5, 0.012)], H + "warm_pool")
        p.poly([(49.5, F + 0.02, 0.014), (59.95, F + 0.02, 0.014), (59.95, -0.4, 0.014), (50.7, -0.4, 0.014)], H + "warm_pool")
    with S.part("bench round the palm", floor=1) as p:
        p.ground([(56, 6), (58, 6)], -1.35, 1.2, deep=1.0, ends="ab", side=H + "bench", top=H + "bench_top", ramp=H + "bench_top", bevel=0.05)
    with S.part("boards of the bench", cast=0) as p:
        for z in (5.24, 5.48, 5.72):
            p.wire([(56.02, -1.358, z), (57.98, -1.358, z)], 0.45)
        for x in (56.12, 57.88):
            p.bolts([(x, z) for z in (5.12, 5.36, 5.6, 5.82)], -1.35, r=0.022, w=0.4)
        p.box(56.35, 57.65, -0.55, 0.95, 6.0, 6.02, H + "soil", skip="b")
        p.box(56, 58, -1.30, 1.15, 5.0, 5.05, H + "front_dark", skip="tb")
    with S.part("palm in the bench", cast=0, line=0.75) as p:
        palm_tree(p, 57.0, 0.75, 6.02, 3.2, seed=5, n=13)
    with S.part("tubs") as p:
        for x, y in ((44.6, 8.5), (55.4, 5.4), (57.8, 4.6)):
            tub(p, x, y, 0)
    for i, (x, y, h) in enumerate(((44.6, 8.5, 3.0), (55.4, 5.4, 3.4), (57.8, 4.6, 2.8))):
        with S.part(f"palm {i}", cast=0, line=0.7) as p:
            palm_tree(p, x, y, 0.7, h, seed=20 + i)


def spiral(S):
    """The second half of the ramp, along the glass, up to the head of the bridge: this is how everybody else walks up."""
    up = lambda a: 5 + 2 * (a - 2) / 168.0
    with S.part("second half of the ramp") as p:
        ring(p, 2, 170, 0.35, 2.4, lambda a: up(a) - 0.42, up, H + "band_top", inner=H + "band", bottom=H + "band_low")
        line_on(p, 2, 170, 2.41, lambda a: up(a) - 0.12, 0.4)
        for a in range(8, 168, 6):
            p.wire([(*oval(a, 2.405), up(a) - 0.12), (*oval(a, 2.405), up(a) - 0.42)], 0.3)
    with S.part("light under it", line=0, sun=0, cast=0) as p:
        ring(p, 2, 170, 2.28, 2.36, lambda a: up(a) - 0.47, lambda a: up(a) - 0.42, H + "lamp_near", top="", inner=H + "lamp_near")
    with S.part("its rail", line=0.8) as p:
        for h, w in ((1.02, 0.045), (0.52, 0.025)):
            pts = [(*oval(a, 2.33), up(a) + h) for a in range(4, 171, 5)]
            p.tube(pts, w, H + "steel", 6)
        for a in range(4, 171, 7):
            x, y = oval(a, 2.33)
            p.box(x - 0.025, x + 0.025, y - 0.02, y + 0.02, up(a) - 0.05, up(a) + 1.0, H + "steel", skip="kb")
    with S.part("people on the ramp", line=0.7, sun=0, cast=0) as p:
        m = Near(p)
        from harbour_parts import person
        for a, h, way, mat in ((33, 1.95, -1, "folk_near"), (68, 2.0, 1, "folk_near"), (74, 1.85, 1, "folk_near_b")):
            x, y = oval(a, 1.5)
            person(m, Flat((x - 1, y), (x + 1, y)), 1.0, up(a), h, H + mat, 0.02 * way, 0.0, way, 1.12)


def drum(S):
    """The glass of the hall: a low wall, a post every 20 degrees, three rings, very little reflection."""
    with S.part("foot of the glass") as p:
        ring(p, 0, 164, -0.1, 0.22, 0.0, 0.9, H + "plinth", top=H + "plinth_top", bottom="")
        ring(p, 0, 164, 0.22, 0.28, 0.0, 0.12, H + "front_dark", bottom="")
        for a in range(10, 164, 20):
            x, y = oval(a, 0.235)
            p.wire([(x, y, 0.12), (x, y, 0.9)], 0.45)
    with S.part("posts and rings of the glass") as p:
        for a in range(0, 146, 20):
            x, y = oval(a, 0.05)
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            t, d = 0.085, 0.16
            q = lambda u, v, z: (x - s * u + c * v, y + c * u + s * v, z)      # u along the glass, v outwards
            for ps in (((t, -d), (-t, -d)), ((-t, -d), (-t, d)), ((t, d), (t, -d))):
                (u0, v0), (u1, v1) = ps
                p.poly([q(u0, v0, 0.9), q(u1, v1, 0.9), q(u1, v1, 16.4), q(u0, v0, 16.4)], H + "mast")
        for z, h, k in ((7.6, 0.24, 0.20), (12.0, 0.12, 0.12), (16.2, 0.30, 0.26)):
            ring(p, 0, 164, -0.06, k, z - h / 2, z + h / 2, H + "mast")
        for z in (3.6,):
            ring(p, 0, 164, -0.02, 0.05, z - 0.03, z + 0.03, H + "mast")
        for a in range(10, 146, 20):                                               # thin bars between the posts
            x, y = oval(a, 0.0)
            p.box(x - 0.025, x + 0.025, y - 0.02, y + 0.02, 0.9, 16.2, H + "mast", skip="ktb")
    with S.part("panes of the hall", line=0, sun=0, cast=0) as p:
        r = random.Random(17)
        for a in range(0, 160, 20):
            q = lambda t, z: (*oval(a + 20 * t, 0.02), z)
            for i in range(2):                                                     # long slanting glints, few
                t, z, w = r.uniform(0.1, 0.55), r.choice((0.9, 7.8, 12.1)), r.uniform(0.05, 0.14)
                h = {0.9: 6.5, 7.8: 4.1, 12.1: 3.9}[z]
                p.poly([q(t, z), q(t + w, z), q(t + w + 0.28, z + h), q(t + 0.28, z + h)][::-1], H + "glint")


def offices(S):
    """The wall between the hall and the quay: lit offices of the harbour behind tall windows, a shutter, the shut door to the boats."""
    r = random.Random(23)
    inside, outside = Flat((60.0, 10.6), (60.0, F + 0.1)), Flat((61.0, F + 0.1), (61.0, 10.6))
    s_ = lambda y: 10.6 - y                                                       # how far along the inner side a depth is
    with S.part("wall between hall and quay") as p:
        m = Near(p)
        holes = [[s_(10.0), s_(7.9), 1.0, 4.4]] + [[s_(y + 2.0), s_(y), 6.2, 11.4] for y in (5.0, 7.4)] + [[s_(2.3), s_(0.5), 6.2, 11.4]]
        wall(m, inside, -0.2, 13.9, H + "office", holes=holes)
        out = [[y - (F + 0.1), y + 1.9 - (F + 0.1), z0, z1] for y in (0.6, 3.0, 5.4, 7.8) for z0, z1 in ((-5.6, -2.4), (1.0, 4.4), (6.2, 11.4)) if not (z0 == -5.6 and y > 5.5)]
        wall(m, outside, -9.8, 13.9, H + "office_out", holes=out)
        p.poly([(60, F + 0.1, -9.8), (61, F + 0.1, -9.8), (61, F + 0.1, 13.9), (60, F + 0.1, 13.9)], H + "pier")
        for z in (-3.2, 0.0, 4.35, 5.0, 8.7, 11.8):
            p.wire([(60, F + 0.092, z), (61, F + 0.092, z)], 0.6)
        p.box(60.14, 60.86, F + 0.05, F + 0.1, 5.3, 8.4, H + "pier_b"); p.box(60.14, 60.86, F + 0.05, F + 0.1, 9.0, 11.5, H + "pier_b"); p.box(60.14, 60.86, F + 0.05, F + 0.1, 0.4, 4.0, H + "pier_b")
        p.bolts([(x, z) for x in (60.24, 60.76) for z in (0.54, 3.86, 5.44, 8.26, 9.14, 11.36)], F + 0.05, r=0.03, w=0.42)
        for z in (5.0, 11.9):
            seam(m, inside, 0, 12.0, z, 0.6)
        for s in (2.7, 5.2, 7.7):
            post(m, inside, s, 5.0, 13.8, 0.45)
    with S.part("lamp on the end of the wall", line=0.6, sun=0, cast=0) as p:
        p.box(60.42, 60.58, F + 0.0, F + 0.05, 6.4, 7.7, H + "lamp_near", skip="k")
    with S.part("her light on the end of the wall", line=0, sun=0, cast=0) as p:
        q = random.Random(31); z = 0.2
        while z < 13.4:
            h = q.uniform(0.4, 1.9)
            if q.random() > 0.35:
                p.poly([(60.0, F + 0.09, z), (60.05, F + 0.09, z), (60.05, F + 0.09, z + h - 0.06), (60.0, F + 0.09, z + h - 0.06)], H + "coral_edge")
            z += h
    with S.part("lit rooms in the wall", line=0.8, sun=0, cast=0) as p:
        m = Near(p)
        for w, some in ((inside, holes), (outside, out)):
            for a, b, z0, z1 in some:
                room = Room(m, w, a, b, z0, z1, r, deep=0.46, tones=("st_in", "st_hot", "st_in"), hot="lamp_near", dark="st_dim", shape="in_shape_near", bars="office_bar", wide=(0.5, 1.1), over=0.0)
                for _ in range(2):                                                 # shelves, a plant, a coat on a hook
                    s = r.uniform(a + 0.1, b - 0.7)
                    room.shelf(s, r.uniform(0.4, 0.7), z0, z0 + r.uniform(0.5, 1.3), back=0.40)
                if r.random() < 0.6:
                    room.palm(r.uniform(a + 0.5, b - 0.5), r.uniform(1.0, 1.4), 0.3, r.random())
                if r.random() < 0.55:
                    room.shelf(a, (b - a) * r.uniform(0.3, 0.9), z1 - r.uniform(0.7, 1.6), z1, mat=H + "st_dim", back=0.2)        # a blind, half down
                room.frame(evenly(a, b, 3), [z0 + (z1 - z0) * k for k in ((0.33, 0.66) if z1 - z0 < 4 else (0.25, 0.5, 0.75))], thick=0.09, thin=0.05)
    with S.part("frames of the windows", cast=0) as p:
        m = Near(p)
        for w, some in ((inside, holes), (outside, out)):
            for a, b, z0, z1 in some:
                for s0, s1, za, zb in ((a - 0.09, b + 0.09, z1, z1 + 0.10), (a - 0.09, b + 0.09, z0 - 0.14, z0), (a - 0.09, a, z0, z1), (b, b + 0.09, z0, z1)):
                    pane(m, w, s0, s1, za, zb, H + "office_bar", 0.05)
    with S.part("shut door to the boats") as p:                                   # dark glass, a grating down: closed for the night
        m = Near(p)
        for w, a, b in ((inside, s_(4.6), s_(2.6)), (outside, 2.6 - F - 0.1, 4.6 - F - 0.1)):
            z = 5.0
            pane(m, w, a - 0.14, b + 0.14, z, z + 3.34, H + "office_bar", 0.03); pane(m, w, a, b, z + 0.05, z + 3.2, H + "door_glass", 0.05)
            for i in range(1, 11):
                seam(m, w, a, b, z + 0.29 * i, 0.55, 0.07)
            post(m, w, (a + b) / 2, z, z + 3.2, 0.8, 0.075)
            pane(m, w, a + 0.2, a + 0.75, z + 1.45, z + 1.75, H + "shut_plate", 0.09)
        a, b = s_(7.6), s_(2.2)                                                    # the shutter of the store under the landing
        pane(m, inside, a, b, 0.0, 3.6, H + "shutter", 0.03)
        for i in range(1, 13):
            seam(m, inside, a, b, 0.28 * i, 0.5, 0.05)
        for s in (a, b):
            post(m, inside, s, 0, 3.6, 0.8, 0.05)
        pane(m, inside, a - 0.05, b + 0.05, 3.6, 3.86, H + "office_bar", 0.12)
        p.poly([(60.0, F + 0.1, 0), (59.99, F + 0.1, 0), (60, F + 0.1, 0.01)], H + "office")


# ================================================================== over the hall: gallery, bridge
MASTS = (30.2, 32.7)                                                      # after them comes the great window: one pane, 6 cells wide, for her face
GLASS_END = 38.75


def over(S):
    look = dict(top=H + "hall", ramp=H + "ramp", side=H + "front", bevel=0.05)
    with S.part("bridge and gallery", floor=1) as p:
        p.ground([(26, 7), *OVER[1:]], F, 2.4, deep=0.62, ends="b", **look)
        p.extrude([[(38.9, 2.4), (41.3, 2.4), oval(170, 2.4), oval(170, 0.35)]], "xy", 6.55, 7.0, H + "hall", side=H + "front")
    with S.part("light under the bridge", line=0, sun=0, cast=0) as p:
        slab_light(p, OVER, 26.0, 52.8, 0.62)
    with S.part("joints of bridge and gallery", floor=1, cast=0) as p:
        for x in (30.2, 32.7, 35.7, 38.75, 47.0, 49.0, 51.0):
            z = 7.006 if x < 41 else 8.006
            p.wire([(x, F + 0.05, z), (x, 2.4, z)], 0.35); p.wire([(x, F - 0.006, z - 0.06), (x, F - 0.006, z - 0.6)], 0.4)
        p.wire([(26, 1.75, 7.006), (39, 1.75, 7.006)], 0.35)
        p.poly([(40, 2.0, 6.7), (40.1, 2.0, 6.7), (40, 2.0, 6.71)], H + "hall")
    with S.part("boards of the slope", floor=1, cast=0, line=0.8) as p:
        boards(p, OVER, 41, 45, F + 0.06, 2.4, 5)
        p.poly([(42, 1, 6.8), (42.1, 1, 6.83), (42, 1, 6.79)], H + "ramp")
    with S.part("glass of the bridge") as p:                                  # a post at every joint, a low wall, one thin beam
        for x in MASTS:
            p.box(x - 0.065, x + 0.065, 2.32, 2.52, 7.0, 15.4, H + "mast", skip="ktb")
        p.box(30.1, 38.9, 2.36, 2.48, 7.0, 7.5, H + "plinth", top=H + "plinth_top", skip="kb")
        p.box(30.2, 32.7, 2.38, 2.46, 12.16, 12.24, H + "mast", skip="k")
        p.wire([(GLASS_END, 2.40, 7.5), (GLASS_END, 2.40, 15.35)], 0.45)
        for x in (31.45, 34.2, 35.7, 37.2):
            p.wire([(x, 2.355, 7.02), (x, 2.355, 7.48)], 0.4)
    with S.part("light at the foot of the glass", line=0.4, sun=0, cast=0) as p:
        for a, b in ((30.2, 32.7), (32.7, 38.85)):
            p.box(a + 0.1, b - 0.1, 2.30, 2.36, 7.53, 7.58, H + "lamp_near", skip="k")
        p.box(30.3, 40.8, 2.22, 2.30, 15.22, 15.28, H + "lamp_near", skip="k")
    with S.part("panes of the bridge", line=0, sun=0, cast=0) as p:
        for x, z, w, h, d in ((30.4, 7.6, 0.4, 4.5, 1.2), (30.7, 12.3, 0.2, 3.0, 0.8), (36.0, 7.6, 0.30, 7.7, 2.0), (36.5, 7.6, 0.10, 7.7, 2.0)):
            p.poly([(x, 2.41, z), (x + w, 2.41, z), (x + w + d, 2.41, z + h), (x + d, 2.41, z + h)], H + "glint")
    with S.part("her light on the posts", line=0, sun=0, cast=0) as p:
        r = random.Random(15)
        for x in MASTS:
            z = 7.6
            while z < 15.2:
                h = r.uniform(0.5, 2.2)
                if r.random() > 0.2:
                    p.poly([(x - 0.065, 2.315, z), (x - 0.028, 2.315, z), (x - 0.028, 2.315, min(15.3, z + h - 0.06)), (x - 0.065, 2.315, min(15.3, z + h - 0.06))], H + "coral_edge")
                z += h
    with S.part("her light on the bridge", line=0, sun=0, cast=0, floor=1) as p:   # it falls through the glass: one slanting patch per bay, hard edges
        for a, b in ((30.2, 32.7), (32.7, 35.7), (35.7, 38.75)):
            a, b = a + 0.16, b - 0.16
            p.poly([(a - 0.9, -0.55, 7.01), (b - 0.9, -0.55, 7.01), (b, 2.3, 7.01), (a, 2.3, 7.01)], H + "coral_patch")
    with S.part("bench on the bridge") as p:
        p.box(30.6, 32.6, 1.42, 1.98, 7.42, 7.5, H + "wood"); p.box(30.75, 30.87, 1.5, 1.9, 7.0, 7.42, H + "steel"); p.box(32.33, 32.45, 1.5, 1.9, 7.0, 7.42, H + "steel")
        p.wire([(30.6, 1.70, 7.504), (32.6, 1.70, 7.504)], 0.4)
    with S.part("two people at the glass", line=0.8, sun=0, cast=0) as p:
        from harbour_parts import person
        m = Near(p)
        person(m, Flat((32.3, 2.02), (34.3, 2.02)), 1.0, 7.0, 2.02, H + "folk_dark", 0.0, 0.0, 1, 1.15)
        person(m, Flat((33.2, 2.08), (35.2, 2.08)), 0.95, 7.0, 1.86, H + "folk_dark_b", 0.02, 0.0, -1, 1.1)
        p.poly([(33.13, 1.98, 7 + 1.52), (33.45, 1.98, 7 + 1.50), (33.46, 1.98, 7 + 1.62), (33.14, 1.98, 7 + 1.63)], H + "folk_scarf"); p.poly([(33.17, 1.98, 7 + 1.18), (33.25, 1.98, 7 + 1.18), (33.23, 1.98, 7 + 1.60), (33.16, 1.98, 7 + 1.60)], H + "folk_scarf")
        p.poly([(33.98, 2.0, 7 + 0.72), (34.26, 2.0, 7 + 0.72), (34.29, 2.0, 7 + 1.02), (33.96, 2.0, 7 + 1.02)], H + "folk_bag"); p.wire([(33.98, 1.99, 8.02), (34.2, 1.99, 8.5)], 1.0)
        for x, h in ((33.3, 2.02), (34.15, 1.86)):                             # her light on their shoulders
            p.poly([(x + 0.10 * h * 1.0, 2.0, 7 + 0.80 * h), (x + 0.135 * h * 1.05, 2.0, 7 + 0.62 * h), (x + 0.15 * h, 2.0, 7 + 0.62 * h), (x + 0.115 * h, 2.0, 7 + 0.81 * h)][::1], H + "coral_edge")
    with S.part("rail of the gallery") as p:
        p.railing(45.1, 52.86, 2.3, 8, H + "steel", h=1.08, step=1.95, r=0.036)
        for x in (46.4, 51.6):                                                  # what it hangs on: two thin rods up to the roof
            p.cyl((x, 2.34, 7.5), (x, 2.34, 16.45), 0.032, H + "mast", 8, caps=False); p.box(x - 0.12, x + 0.12, 2.24, 2.44, 7.34, 7.5, H + "plate")
        p.box(52.86, 52.94, 1.36, 1.44, 8.0, 9.0, H + "steel"); p.cyl((52.9, 1.4, 9.0), (52.9, 1.4, 9.06), 0.07, H + "steel", 8)
        p.wire([(52.9, 1.4, 8.95), (52.97, 1.42, 8.6), (53.02, 1.44, 8.2), (53.03, 1.45, 7.7), (53.02, 1.45, 7.35)], 1.3)       # its chain hangs down: here one gets off
    with S.part("name of the hall", reads=1, line=0.5, sun=0, cast=0) as p:      # HIKARI, light
        name(p, 25.5, 9.35, 12.85, F + 0.035)


def name(p, x, z0, z1, y):
    """Three katakana over each other, as lamps on a dark board."""
    p.mark(rounded(x - 0.37, x + 0.37, z0 - 0.12, z1 + 0.12, 0.06, 3), y + 0.012, H + "sign_board"); 
    e = (z1 - z0) / 3
    t = 0.085
    def stroke(z, *ps, w=t):
        for (ax, az), (bx, bz) in zip(ps, ps[1:]):
            l = math.hypot(bx - ax, bz - az)
            ux, uz = (bx - ax) / l * w / 2, (bz - az) / l * w / 2
            p.mark([(x + ax - ux - uz * -1 * 1, z + az - uz - ux), (x + bx + ux + uz, z + bz + uz - ux), (x + bx + ux - uz, z + bz + uz + ux), (x + ax - ux - uz, z + az - uz + ux)], y, H + "lamp_near")
    z = z1 - e                                                                  # HI
    stroke(z, (-0.16, 0.98), (-0.16, 0.32), (-0.10, 0.24), (0.20, 0.24)); stroke(z, (-0.16, 0.66), (0.17, 0.78))
    z = z1 - 2 * e                                                              # KA
    stroke(z, (-0.22, 0.74), (0.21, 0.74), (0.18, 0.28), (0.07, 0.24)); stroke(z, (-0.02, 0.98), (-0.05, 0.60), (-0.20, 0.24))
    z = z1 - 3 * e                                                              # RI
    stroke(z, (-0.14, 0.92), (-0.14, 0.50)); stroke(z, (0.15, 0.94), (0.15, 0.48), (0.08, 0.30), (-0.06, 0.18))


def build(S):
    floor(S)
    doll(S)
    paper_crane(S)
    ramp(S)
    spiral(S)
    drum(S)
    offices(S)
    over(S)
    sign(S, "sign at the hall", 36.2, 2.6, 2.1, 1, 1, post_to=0.0)
    sign(S, "sign at the gallery", 52.4, 2.52, 9.35, -1, 1, post_to=8.0)
