"""Gate Bailiff: a wall that walks. A headless trunk with a slit of light, arms like cranes and two tower shields, one before him and one over
him. An exact model: its render is inked straight into finished drawings (art/ink/exact.py), nobody paints over it. How he moves: clips_bailiff.py.

Every stiff piece hangs on one plain 4x4 matrix. x is to the right in the picture, y into it, z up; he stands on z = 0 and looks to the right.
The two sides are exact mirror images, N the near one and F the far one: so he can turn round, let the shields change places, and the last
drawing of the turn is the mirror image of the first drawing of what follows.
"""
import math

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import inkmat as im

D = math.radians
rot = lambda a, axis: Matrix.Rotation(D(a), 4, axis)
move = lambda *v: Matrix.Translation(v[0] if len(v) == 1 else v)

# lit, shadow
C = dict(cream=("#DFD2C4", "#978A83"), navy=("#353341", "#19171A"), plate=("#353341", "#19171A"), fist=("#423F4D", "#232129"), dark=("#24222B", "#161518"), gold=("#9E774E", "#6A4C33"),
         under=("#2E2C38", "#19171A"))
PLAIN = dict(black="#161518", sole="#38363D", frame="#7A4B22", lamp="#FCC766", hot="#FFF0C0", dim="#4C3422")       # the same in light and shadow

# the lengths of him, in cells
HIP = .37                                       # from the middle to where a leg begins
THIGH, SHIN, ANKLE = .60, .56, .26
WAIST = .23                                     # from the hips up to where he bends
SHOULDER = Vector((-.02, .68, .73))             # from there
UARM, FARM = .67, 1.06
WRIST = Vector((-.185, 0, .065))                # where the fist hangs on the arm, seen from the middle of the shield's upper edge
TALL, WIDE = 1.95, .52                          # a shield: from its upper edge down, half its width


# ------------------------------------------------------------------ shapes
def inset(poly, d):
    """The outline moved inwards by d, corner by corner."""
    n, out = len(poly), []
    s = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))
    s = 1 if s > 0 else -1
    for i in range(n):
        a, b, c = (Vector(poly[j % n]) for j in (i - 1, i, i + 1))
        u, v = (b - a).normalized(), (c - b).normalized()
        p, q = Vector((-u.y, u.x)) * s, Vector((-v.y, v.x)) * s
        out.append(tuple(b + (p + q) * (d / max(1 + p.dot(q), .2))))
    return out


def slab(poly, layers, at=lambda x, a, b: (x, a, b)):
    """A plate in any outline, hollow corners too. poly: (y, z). layers: [(x, how far its edge is drawn in there)]. Where the edge is drawn in, that
    is a bevel: it only changes the tone, it has no line. The two flat sides are drawn with a line round them."""
    rings = [[at(x, y, z) for y, z in inset(poly, d)] for x, d in layers]
    n, m = len(poly), len(rings)
    v = [p for r in rings for p in r]
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    tri = tessellate_polygon([[Vector((y, z, 0)) for y, z in poly]])
    soft = {i * n + j for i in range(m - 1) if layers[i][1] != layers[i + 1][1] for j in range(n)}
    return v, f + [tuple(t) for t in tri] + [tuple((m - 1) * n + i for i in t) for t in tri], soft, set(range(len(f), len(f) + 2 * len(tri)))


def soft(geo, *segments):
    """Rings with bevels: the faces between ring k and k + 1 have no line, only a tone. No numbers: none of them has."""
    v, f = geo[:2]
    n = f[0][1] - f[0][0] if f[0][1] > f[0][0] else 1
    n = next(i for i, q in enumerate(f) if 0 in q and i > 0) + 1 if len(f[0]) == 4 else len(f)
    n = len(f[-1])                                     # the last face closes the end: as many corners as every ring has
    return v, f, {k * n + j for k in segments for j in range(n)} if segments else set(range(len(f))), set()


def rings(*r):
    return im.loft(r)


def box(x0, x1, y0, y1, z0, z1, c=.0):
    """A crate; c cuts its long edges."""
    if not c:
        return im.box(x0, x1, y0, y1, z0, z1)
    p = lambda k, z: [(x0 + c + k, y0 + k, z), (x1 - c - k, y0 + k, z), (x1 - k, y0 + c + k, z), (x1 - k, y1 - c - k, z), (x1 - c - k, y1 - k, z), (x0 + c + k, y1 - k, z), (x0 + k, y1 - c - k, z), (x0 + k, y0 + c + k, z)]
    return soft(rings(p(c * .6, z0), p(0, z0 + c * .6), p(0, z1 - c * .6), p(c * .6, z1)), 0, 2)


def outward(geo):
    """Turns every face so that it looks out of the body."""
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


def flipped(geo):
    return ([(x, -y, z) for x, y, z in geo[0]], [tuple(reversed(f)) for f in geo[1]], *geo[2:])


class Kit:
    """Collects the pieces of every bone. Pieces with the same line number have no line between them."""

    def __init__(self, mats):
        self.m, self.b, self.ids = mats, {}, {}

    def add(self, bone, geo, paint, line, open_=False, mirror=False):
        b = self.b.setdefault(bone, im.Builder())
        no_line, caps = geo[2:] if len(geo) > 2 else (set(), set())
        geo = geo if open_ else outward(geo)
        v, f = (flipped(geo) if mirror else geo)[:2]
        key = (bone[-1] if bone[-1] in "NF" else "") + line
        pid = lambda q: self.ids.setdefault(q, 100 + 7 * len(self.ids))
        kinds = {}
        for i, q in enumerate(f):
            kinds.setdefault((i in no_line, i in caps), []).append(q)
        for (quiet, cap), q in kinds.items():
            b.add((v, q), self.m[paint + "_" if quiet and paint in C else paint], pid=pid(key + "|" if cap else key))

    def done(self):
        return {k: b.build(k, smooth_angle=0) for k, b in self.b.items()}


# ------------------------------------------------------------------ the trunk
# its outline from above, at some heights: how far the front is out, the corner beside it (x, y), the side at the back (x, y), the back (x, y)
CHEST = ((.03, .445, (.275, .515), (-.22, .54), (-.40, .29)), (.17, .455, (.285, .53), (-.24, .56), (-.42, .30)), (.90, .455, (.285, .53), (-.24, .56), (-.42, .30)),
         (1.10, .315, (.19, .455), (-.21, .47), (-.37, .26)), (1.21, .13, (.05, .34), (-.17, .34), (-.27, .20)))
MID = .235                                      # half as wide as its middle front


def chest_at(z):
    for a, b in zip(CHEST, CHEST[1:]):
        if z <= b[0]:
            t = (z - a[0]) / (b[0] - a[0])
            mix = lambda p, q: tuple(u + (v - u) * t for u, v in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
            return tuple(mix(p, q) for p, q in zip(a, b))
    return CHEST[-1]


def corner(z, s, off=0.0):
    """A place on the slanting front corner of the trunk: s from 0 at its middle front to 1 at its side."""
    _, f, c, *_ = chest_at(z)
    a, b = Vector((f, MID, z)), Vector((c[0], c[1], z))
    n = Vector((b.y - a.y, a.x - b.x, 0)).normalized()
    slope = Vector((0, 0, .9 if z > 1.15 else .55 if z > .95 else 0))
    return tuple(a.lerp(b, s) + (n + slope).normalized() * off)


def trunk(k):
    def ring(z):
        _, f, c, s, b = chest_at(z)
        half = [(f, MID), c, s, b]
        return [(x, y, z) for x, y in half] + [(x, -y, z) for x, y in reversed(half)]
    lo, hi = .665, .865                         # the slit
    zs = (.03, .17, lo, hi, .90, 1.10, 1.21)
    v, f = rings(*[ring(z) for z in zs])
    f = [q for q in f if not (7 in [i - 16 for i in q] and 0 in [i - 16 for i in q] and 24 in q)]      # the front stays open there
    f = [q for q in f if set(q) != {16, 23, 24, 31}]
    n = len(v)
    v = list(v) + [(.455 - .10, s * MID * .97, z) for z, s in ((lo, 1), (lo, -1), (hi, -1), (hi, 1))]
    k.add("chest", (v, f, set(range(len(f))), set()), "navy", "trunk")
    e = [(.455, MID, lo), (.455, -MID, lo), (.455, -MID, hi), (.455, MID, hi)]
    g = v[n:]
    k.add("chest", (e + g, [(4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]), "black", "pit", open_=True)
    # the lamp in it, open, narrow or nearly shut
    q = lambda x, a, b, z0, z1: ([(x, -b, z0), (x, b, z0), (x, a, z1), (x, -a, z1)], [(0, 1, 2, 3)])
    k.add("chest", q(.372, .195, .180, lo + .022, hi - .022), "frame", "frame", open_=True)
    mid = (lo + hi) / 2
    for name, w, h in (("open", .96, .050), ("wide", 1.06, .066), ("thin", .94, .024)):
        for paint in ("lamp", "hot", "dim"):
            k.add(f"eye_{name}_{paint}", q(.385, .150 * w, .128 * w, mid - h, mid + h), paint, "eye", open_=True)
    # the two pale stripes: over the corners, up the slope, across the top and down the back
    for m in (False, True):
        side = "R" if m else "L"
        rows = [(.03, 0, .20), (.40, 0, .20), (.52, 0, .52), (.90, 0, .52)]
        top = [(.90, 0, .52), (1.10, 0, .56), (1.21, 0, .62)]
        for part, tag in ((rows, "a"), (top, "b")):
            o = [[corner(z, a, .012), corner(z, b, .012)] for z, a, b in part]
            i = [[corner(z, a, -.02), corner(z, b, -.02)] for z, a, b in part]
            k.add("chest", rings(*[p + q[::-1] for p, q in zip(o, i)]), "cream", "stripe" + side, mirror=m)
        y0, y1 = MID, MID + (.34 - MID) * .62
        k.add("chest", box(-.255, .10, y0 - .01, y1 + .02, 1.19, 1.212), "cream", "stripe" + side, mirror=m)
        # the sides: a sunk panel with two slots
        k.add("chest", soft(rings([(.14, .54, .20), (.19, .54, .60), (-.20, .54, .60), (-.20, .54, .20)], [(.12, .568, .22), (.17, .568, .58), (-.18, .568, .58), (-.18, .568, .22)]), 0), "plate", "side" + side, mirror=m)
        for z in (.29, .42):
            k.add("chest", box(-.12, .08, .55, .572, z, z + .055), "black", "vent" + side, mirror=m)
    # what he carries on his back: the pumps
    pack = lambda x, dy, dz: [(x, -.33 + dy, .20 + dz), (x, .33 - dy, .20 + dz), (x, .36 - dy, .46), (x, .36 - dy, .86 - dz), (x, .24 - dy, .98 - dz), (x, -.24 + dy, .98 - dz), (x, -.36 + dy, .86 - dz), (x, -.36 + dy, .46)]
    k.add("chest", soft(rings(pack(-.36, 0, 0), pack(-.58, 0, 0), pack(-.64, .06, .06)), 1), "navy", "pack")
    for m in (False, True):
        k.add("chest", rings([(-.42, .352, .54), (-.57, .352, .54), (-.57, .352, .84), (-.42, .352, .84)], [(-.42, .374, .56), (-.56, .374, .56), (-.56, .374, .82), (-.42, .374, .82)]), "cream", "packplate", mirror=m)
        k.add("chest", box(-.655, -.63, .07, .25, .36, .80), "dark", "packslot", mirror=m)
        k.add("chest", im.cylinder((-.50, .20, .93), (-.53, .21, 1.10), .062, .055, 14), "dark", "pipe" + str(m), mirror=m)
    # the waist: three dark rings that slide into each other
    for j, (r, h) in enumerate(((.30, .13), (.33, .13), (.31, .12))):
        e = lambda z, d: [(x * (r - d) / .30, y * (r - d) / .30, z) for x, y in ((.24, .16), (.12, .32), (-.14, .33), (-.25, .18), (-.25, -.18), (-.14, -.33), (.12, -.32), (.24, -.16))]
        k.add(f"belly{j}", soft(rings(e(-h / 2, .03), e(-h / 2 + .025, 0), e(h / 2 - .025, 0), e(h / 2, .03))), "dark", f"belly{j}")
    # the hips
    e = lambda z, x0, x1, y0, c: [(x1, y0 - c, z), (x1 - c, y0, z), (x0 + c, y0, z), (x0, y0 - c, z), (x0, -y0 + c, z), (x0 + c, -y0, z), (x1 - c, -y0, z), (x1, -y0 + c, z)]
    k.add("hips", soft(rings(e(-.24, -.13, .15, .13, .04), e(-.08, -.26, .27, .30, .08), e(.10, -.30, .30, .40, .10), e(.17, -.27, .27, .36, .10)), 0, 2), "under", "hips")
    # the long plate that hangs down before him, in two pieces that slide over each other
    for bone, top, low, back, cut in (("apronA", .05, -.47, 0.0, 0.0), ("apronB", .12, -.52, -.022, .09)):
        def ring(z, t=1.0, y1=.425):
            f = .012 + back
            out = [(f, MID), (f - (y1 - MID) * .60, y1)]
            i = [(x - .075, y * .97) for x, y in out]
            half = out + i[::-1]
            return [(x, y, z) for x, y in out] + [(x, y, z) for x, y in i[::-1]] + [(x, -y, z) for x, y in i] + [(x, -y, z) for x, y in out[::-1]]
        rs = [ring(low, y1=.425 - cut), ring(low + cut * 1.25, y1=.425), ring(top)] if cut else [ring(low), ring(top)]
        g = rings(*rs)
        k.add(bone, (*g, {len(g[1]) - 1}, set()), "navy", "trunk")
        for m in (False, True):
            f = .012 + back
            p = lambda s, z, off: (f - s * .19 * .60 + off, MID + s * .19 + off * .5, z)
            k.add(bone, rings([p(0, low + .004, .010), p(.36, low + .004, .010), p(.36, low + .004, -.02), p(0, low + .004, -.02)], [p(0, top, .010), p(.36, top, .010), p(.36, top, -.02), p(0, top, -.02)]), "cream", "stripe" + ("R" if m else "L"), mirror=m)


# ------------------------------------------------------------------ arms and legs, built for the far side (y > 0)
def limbs(k, t):
    m = t == "N"
    add = lambda bone, geo, paint, line, **q: k.add(bone + t, geo, paint, line, mirror=m, **q)
    # the pale cuff round the shoulder: open to the outside, dark in it. Its own axis is y
    def oct_(y, rx, rz, x=0.0, z=0.0):
        return [(x + rx * c, y, z + rz * s) for c, s in ((1, .40), (.50, 1), (-.50, 1), (-1, .40), (-1, -.40), (-.50, -1), (.50, -1), (1, -.40))]
    add("pad", soft(rings(oct_(-.19, .30, .31), oct_(-.05, .40, .435), oct_(.19, .39, .425), oct_(.215, .370, .405), oct_(.216, .318, .353), oct_(.02, .27, .31)), 0, 2), "cream", "pad")
    add("pad", soft(rings(oct_(.05, .285, .32), oct_(.06, .285, .32))), "black", "padpit")
    # the upper arm, out of the cuff; the drum of the elbow
    six = lambda z, a, b, x=0.0: [(x + a, 0, z), (x + a * .72, b, z), (x - a * .72, b, z), (x - a, 0, z), (x - a * .72, -b, z), (x + a * .72, -b, z)]
    add("uarm", soft(im.ellipsoid((0, 0, 0), (.20, .20, .20), 20, 12)), "dark", "ball")
    add("uarm", soft(rings(six(-.04, .155, .150), six(-.12, .195, .185), six(-.50, .215, .205), six(-.56, .175, .170)), 0, 2), "navy", "uarm")
    for y in (-.10, .10):
        add("uarm", soft(im.cylinder((0, y, -.50), (0, y, -.70), .052, .052, 12)), "dark", "rod")
    add("elbow", soft(im.cylinder((0, -.17, 0), (0, .17, 0), .150, .150, 18)), "dark", "drum")
    add("elbow", slab([(-.13, .14), (.13, .14), (.18, .04), (.18, -.10), (.08, -.19), (-.10, -.16), (-.18, -.03)], [(-.205, .035), (-.175, 0), (.175, 0), (.205, .035)], lambda x, a, b: (a + .06, x, b)), "navy", "elbow")
    # the forearm, broad behind the wrist, with a pale cuff
    F = FARM
    add("farm", soft(rings(six(.02, .13, .13), six(-.08, .180, .170), six(-.36, .225, .205), six(-F + .18, .165, .155), six(-F + .13, .135, .125)), 0, 3), "navy", "farm")
    add("farm", soft(rings(six(-F + .27, .185, .175), six(-F + .25, .205, .195), six(-F + .13, .185, .175), six(-F + .115, .155, .145)), 0, 2), "cream", "cuff")
    add("farm", soft(im.ellipsoid((0, 0, -F), (.12, .12, .12), 18, 12)), "dark", "wrist")
    # the thigh: a pale shell with a ridge down its front, dark where the knee goes into it
    def shell(z, s, x=.02, q=1.0):
        return [(x + .30 * s, 0, z - .03 * q), (x + .20 * s, .27 * s, z), (x - .12 * s, .30 * s, z + .04 * q), (x - .27 * s, .18 * s, z + .05 * q), (x - .27 * s, -.18 * s, z + .05 * q), (x - .12 * s, -.30 * s, z + .04 * q), (x + .20 * s, -.27 * s, z)]
    add("thigh", soft(im.ellipsoid((0, 0, 0), (.22, .22, .22), 20, 12)), "dark", "hipball")
    add("thigh", soft(rings(shell(.08, .70, q=0), shell(-.03, .94, q=0), shell(-.50, 1.10), shell(-.525, 1.06), shell(-.525, .96), shell(-.36, .86)), 0, 2, 3, 4), "cream", "thigh")
    add("thigh", soft(rings(shell(-.40, .90), shell(-.42, .90))), "black", "thighpit")
    # the knee: a block that turns half as far as the leg bends
    add("knee", soft(im.cylinder((0, -.16, 0), (0, .16, 0), .160, .160, 18)), "dark", "kneedrum")
    add("knee", soft(rings([(.13, -.14, .22), (.13, .14, .22), (.02, .16, .22), (.02, -.16, .22)], [(.255, -.180, .05), (.255, .180, .05), (.02, .205, .07), (.02, -.205, .07)], [(.225, -.14, -.19), (.225, .14, -.19), (.04, .16, -.19), (.04, -.16, -.19)]), 0), "navy", "kneeplate")
    # the shin
    leg = lambda z, a, b, c, x=0.0: [(x + a, 0, z), (x + a * .55, b, z), (x - c, b * .85, z), (x - c, -b * .85, z), (x + a * .55, -b, z)]
    add("shin", soft(rings(leg(-.02, .13, .13, .12), leg(-.13, .235, .215, .165), leg(-.24, .245, .220, .18), leg(-.47, .155, .145, .12), leg(-.52, .11, .11, .09)), 0, 3), "navy", "shin")
    add("shin", soft(im.cylinder((0, 0, -.44), (0, 0, -SHIN), .09, .09, 14)), "dark", "ankle")
    # the foot: a collar, two broad toes and a dark gap between them
    r = lambda z, x0, x1, y: [(x1 - .13, -y, z), (x1, -y + .11, z), (x1, y - .11, z), (x1 - .13, y, z), (x0 + .04, y, z), (x0, y - .04, z), (x0, -y + .04, z), (x0 + .04, -y, z)]
    a = ANKLE
    add("foot", soft(im.ellipsoid((0, 0, a), (.12, .12, .12), 16, 10)), "dark", "anklebone")
    add("foot", soft(rings(r(a + .06, -.13, .12, .13), r(a + .01, -.17, .17, .17), r(.145, -.23, .24, .22), r(.12, -.22, .23, .21)), 0, 2), "navy", "collar")
    toe = lambda z, x0, x1, y0, y1, c: [(x0, y0, z), (x1, y0, z), (x1, y1 - c, z), (x1 - c, y1, z), (x0 + c * .5, y1, z), (x0, y1 - c * .5, z)]
    for s in (1, -1):
        g = soft(rings(toe(.155, -.235, .255, .035, .225, .09), toe(.125, -.255, .295, .030, .245, .10), toe(0, -.285, .35, .026, .275, .11)), 0)
        add("foot", g if s > 0 else flipped(g), "navy", "toe" + str(s))
    add("foot", box(-.22, .26, -.05, .05, .0, .14), "black", "gap")
    # the plate over the hip, hung on the outside of the hips
    out = [(-.30, .33), (.06, .43), (.36, .20), (.38, -.12), (.16, .00), (-.10, .03), (-.33, -.03)]
    add("skirt", slab(out, [(0, .02), (.02, 0), (.065, 0), (.085, .025)], lambda x, a, b: (a, x, b)), "navy", "skirt")
    shield(add)


def shield(add):
    """Seen from the middle of its upper edge: x out of its front, y along the edge, z up. The fist is part of it."""
    W, H = WIDE, TALL
    # front view; -y is the side that is nearer in front of him
    full = [(-W + .14, 0), (W - .03, 0), (W, -.03), (W, -.76), (W - .04, -.80), (W - .04, -H), (.35, -H), (.18, -H + .30), (-.17, -H + .30), (-.34, -H), (-W, -H), (-W, -.14)]
    add("shield", slab(full, [(-.165, .13), (-.050, 0), (.105, 0), (.125, .018)]), "cream", "body")
    # a border down one side of its front, wider above, and the gold stripe
    lay = lambda *p: slab(list(p), [(.10, 0), (.128, 0)])
    add("shield", lay((-W + .142, -.022), (-.355, -.022), (-.355, -.90), (-W + .02, -1.06), (-W + .02, -.145)), "cream", "border")
    add("shield", lay((-W + .02, -1.06), (-.385, -.928), (-.385, -H + .012), (-W + .02, -H + .012)), "cream", "border2")
    add("shield", slab([(-.32, -1.105), (.34, -.335), (.34, -.225), (-.32, -.985)], [(.10, 0), (.131, 0)]), "gold", "slash")
    # the hollow at its foot: dark, with a grey floor and a pale edge
    add("shield", slab([(.31, -H + .005), (.20, -H + .19), (-.19, -H + .19), (-.30, -H + .005)], [(-.03, 0), (.0, 0)]), "sole", "hollow")
    add("shield", slab([(.37, -H + .01), (.20, -H + .34), (-.19, -H + .34), (-.36, -H + .01)], [(-.08, 0), (-.035, 0)]), "black", "hollowback")
    # behind: a dark spine with the rail his arm lies in, and a gold catch on one edge
    add("shield", slab([(-.19, -.05), (.19, -.05), (.19, -1.42), (.10, -1.58), (-.10, -1.58), (-.19, -1.42)], [(-.225, .03), (-.195, 0), (-.13, 0)]), "under", "spine")
    for s in (1, -1):
        add("shield", slab([(.36 * s, -.24), (.25 * s, -.24), (.25 * s, -1.34), (.36 * s, -1.22)], [(-.190, .02), (-.17, 0), (-.14, 0)]), "cream", "rib")
    g = lambda z0, z1, x0, x1, d: ([(x, -W + q, z) for q in (.02, -d) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    add("shield", g(-1.26, -1.00, -.046, .055, .010), "gold", "catch")
    add("shield", g(-1.34, -1.27, -.040, .035, .016), "cream", "hinge")
    # the fist: the palm on the edge, four square fingers over the front, the thumb behind
    add("shield", soft(rings(*[[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for x0, x1, y0, y1, z in ((-.23, .13, -.23, .23, -.01), (-.24, .15, -.245, .245, .08), (-.19, .10, -.22, .22, .185), (-.14, .06, -.19, .19, .21))]), 2), "fist", "palm")
    for j in range(4):
        y, w, drop = -.186 + .124 * j, .0615, (.0, .025, .015, -.03)[j]
        prof = [(.0, .222), (.125, .212 + drop * .3), (.245, .105), (.250, -.11 - drop), (.205, -.175 - drop), (.150, -.15 - drop), (.140, .02), (.0, .06)]
        add("shield", slab(prof, [(y - w, 0), (y + w, 0)], lambda x, a, b: (a, x, b)), "fist", f"finger{j}")
    thumb = [(-.13, .16), (-.235, .11), (-.29, -.02), (-.265, -.17), (-.20, -.19), (-.185, -.02), (-.13, .04)]
    add("shield", slab(thumb, [(-.23, 0), (-.10, 0)], lambda x, a, b: (a, x, b)), "fist", "thumb")
    add("shield", soft(im.ellipsoid(tuple(WRIST), (.13, .13, .13), 18, 12)), "dark", "wristball")


EYES = [f"eye_{a}_{b}" for a in ("open", "wide", "thin") for b in ("lamp", "hot", "dim")]
LIGHT = Vector((.36, -.46, .81))
FAR = .28                                       # how far a shadow falls


def build():
    im.KEY_LIGHT = LIGHT.normalized()
    m = {n: im.ink_material("b_" + n, *c, id_attr=True, bias=.03 if n in ("cream", "gold") else .16, shadow_len=FAR) for n, c in C.items()}
    m.update({n + "_": im.ink_material("b_" + n + "_", *c, id_attr=True, bias=.03 if n in ("cream", "gold") else .16, shadow_len=FAR, crease=False) for n, c in C.items()})
    m.update({n: im.ink_material("b_" + n, c, c, id_attr=True, emissive=True, crease=False) for n, c in PLAIN.items()})
    k = Kit(m)
    trunk(k)
    for t in "NF":
        limbs(k, t)
    o = k.done()
    # below the floor nothing is seen: a shield that has gone into it ends there
    hole = bpy.data.materials.new("floor")
    hole.use_nodes = True
    hole.node_tree.nodes.clear()
    out, h = hole.node_tree.nodes.new("ShaderNodeOutputMaterial"), hole.node_tree.nodes.new("ShaderNodeHoldout")
    hole.node_tree.links.new(h.outputs[0], out.inputs["Surface"])
    im.mesh_object("under_the_floor", [(-9, -8, -.012), (9, -8, -.012), (9, -8, -4), (-9, -8, -4)], [(0, 1, 2, 3)], hole)
    for ob in o.values():
        ob.rotation_mode = "QUATERNION"
    return o


# ------------------------------------------------------------------ the pose
from clips_bailiff import CLIPS, GUARD as REST  # noqa: E402,F401  (render_sprites.py reads CLIPS). The pose words: h hips (yaw: 0 looks right, 90 at us),
# s chest on them, nf ff the feet (a: heel up, w: which way they point), n f the shields (the middle of the upper edge; rot: turned in the picture, yaw: where the
# front looks), nel fel where the elbows point, pad apr sk what hangs loose, x z sx sz slant the whole picture


def bend(a, c, l1, l2, pole):
    """Two bones from a to c: where the joint between them is, bent towards pole. What is too far away stretches them a little."""
    d = c - a
    r = d.length
    long = max(1.0, r / ((l1 + l2) * .998))
    l1, l2 = l1 * long, l2 * long
    u = d / r
    q = (l1 * l1 - l2 * l2 + r * r) / (2 * r)
    h = math.sqrt(max(l1 * l1 - q * q, 0))
    p = pole - u * pole.dot(u)
    return a + u * q + p.normalized() * h, long


def bone(a, b, front):
    """A frame at a whose -z runs to b, and whose x looks to `front` as far as it can."""
    z = (a - b).normalized()
    x = (front - z * front.dot(z)).normalized()
    return Matrix.Translation(a) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


def places(**given):
    p = dict(REST, **given)
    M = {}
    S = Matrix(((p["sx"], 0, p["slant"], p["x"]), (0, 1, 0, 0), (0, 0, p["sz"], p["z"]), (0, 0, 0, 1)))
    H = move(p["hx"], p["hy"], p["hz"]) @ rot(-p["hyaw"], "Z") @ rot(p["hpitch"], "Y") @ rot(p["hroll"], "X")
    turn = lambda q: rot(-p["syaw"] * q, "Z") @ rot(p["spitch"] * q, "Y") @ rot(p["sroll"] * q, "X")
    B = H @ move(0, 0, WAIST) @ turn(1)
    M["hips"], M["chest"] = H, B
    for j, (z, q) in enumerate(((.19, .15), (.24, .5), (.30, .85))):
        M[f"belly{j}"] = H @ move(0, 0, WAIST) @ turn(q) @ move(.02 * (j - 1), 0, z - WAIST)
    lean = math.degrees(math.asin(max(-1, min(1, (B.to_3x3() @ Vector((0, 0, 1))).dot(Vector((B[0][0], B[1][0], 0)).normalized())))))      # how far the chest hangs forward
    hang = max(0.0, lean - 6)                            # ... and so far the plates before him swing away from it, for they hang straight down
    M["apronA"] = B @ move(.448, 0, .10) @ rot(-hang * .78 + min(p["aprA"], 3), "Y")
    M["apronB"] = M["apronA"] @ move(0, 0, -.36) @ rot(-hang * .16 + min(p["aprB"], 4), "Y")
    for t, s in (("N", -1), ("F", 1)):
        l = t.lower()
        # the leg
        fo = move(p[l + "fx"], p[l + "fy"], p[l + "fz"]) @ rot(-p[l + "fw"], "Z")
        lift = p[l + "fa"]
        at = Vector((.34 if lift > 0 else -.27, 0, 0))
        fo = fo @ move(at) @ rot(lift, "Y") @ move(-at)
        hip = H @ Vector((0, s * HIP, -.02))
        ank = fo @ Vector((0, 0, ANKLE))
        ahead = (H.to_3x3() @ Vector((1, 0, 0)))
        toe = fo.to_3x3() @ Vector((1, 0, 0))
        side = H.to_3x3() @ Vector((0, s, 0))
        pole = (ahead + toe).normalized() + side * (.30 + p[l + "k"])
        kn, long = bend(hip, ank, THIGH, SHIN, pole)
        M["thigh" + t] = bone(hip, kn, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["shin" + t] = bone(kn, ank, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["knee" + t] = bone(kn, kn + ((kn - hip).normalized() + (ank - kn).normalized()), pole)
        M["foot" + t] = fo
        # the plate over the hip: the thigh pushes it out
        th = H.inverted().to_3x3() @ (kn - hip)
        out = math.degrees(math.atan2(s * th.y, -th.z))
        fwd = math.degrees(math.atan2(th.x, -th.z))
        M["skirt" + t] = H @ move(.02, s * .50, .13) @ rot(-fwd * .28 + p["sk" + l] * .5, "Y") @ rot(s * (max(out, 4) * .40 + p["sk" + l]), "X")
        # the shield and the fist on it
        G = move(p[l + "x"], p[l + "y"], p[l + "z"]) @ rot(p[l + "rot"], "Y") @ rot(-p[l + "yaw"], "Z") @ rot(p[l + "tilt"], "Y")
        M["shield" + t] = G @ Matrix.Diagonal((1, 1, p[l + "long"] if l == "n" else 1, 1))
        # the arm
        sh = B @ Vector((SHOULDER.x, s * SHOULDER.y, SHOULDER.z))
        wr = G @ Vector((WRIST.x, s * WRIST.y, WRIST.z))
        pole = Vector((math.cos(D(p[l + "el"])), p[l + "ely"], math.sin(D(p[l + "el"]))))
        el, long = bend(sh, wr, UARM, FARM, pole)
        M["uarm" + t] = bone(sh, el, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["farm" + t] = bone(el, wr, pole) @ Matrix.Diagonal((1, 1, long, 1))
        M["elbow" + t] = bone(el, el + ((el - sh).normalized() + (wr - el).normalized()), pole)
        p["reach" + t] = long
        # the cuff of the shoulder follows the arm half of the way
        R = B.to_3x3()
        way = R.inverted() @ (el - sh).normalized()
        axis = Vector((0, s, -.10)).normalized().lerp(way, .42).normalized()
        axis.x = max(-.62, min(.62, axis.x))
        y = (axis * s).normalized()
        z = Vector((0, 0, 1))
        z = (z - y * z.dot(y)).normalized()
        P = Matrix((y.cross(z), y, z)).transposed().to_4x4()
        M["pad" + t] = B @ move(SHOULDER.x, s * (SHOULDER.y + .0), SHOULDER.z) @ P @ rot(-s * p["pad" + l], "X") @ rot(p["pad" + l + "x"], "Y")
    for e in EYES:
        M[e] = B
    M = {n: S @ q for n, q in M.items()}
    at = lambda b, *v: M[b] @ Vector(v)
    pts = dict(hips=at("hips", 0, 0, 0), chest=at("chest", 0, 0, .6), visor=at("chest", .46, 0, .765), pack=at("chest", -.60, 0, .6), top=at("chest", -.05, 0, 1.21),
               tip=at("shieldN", 0, 0, -TALL), roof=at("shieldN", .1, 0, -.9), wall=at("shieldF", .1, 0, -.9), foot=at("shieldF", 0, 0, -TALL), hand=at("shieldN", 0, 0, 0), fistN=at("shieldN", 0, 0, .05), fistF=at("shieldF", 0, 0, .05),
               footN=at("footN", 0, 0, 0), footF=at("footF", 0, 0, 0))
    joints = dict(neck=at("chest", 0, 0, 1.1), waist=at("hips", 0, 0, .23), chest=pts["chest"])
    for t in "NF":
        joints.update({"shoulder" + t: at("uarm" + t, 0, 0, 0), "elbow" + t: at("elbow" + t, 0, 0, 0), "wrist" + t: at("farm" + t, 0, 0, -FARM), "hip" + t: at("thigh" + t, 0, 0, 0), "knee" + t: at("knee" + t, 0, 0, 0),
                       "ankle" + t: at("foot" + t, 0, 0, ANKLE), "toe" + t: at("foot" + t, .3, 0, .05), "shieldtop" + t: at("shield" + t, 0, 0, 0), "shieldlow" + t: at("shield" + t, 0, 0, -TALL)})
    out = {n: [round(v[0], 4), round(v[2], 4)] for n, v in pts.items()}
    out["joints"] = {n: [round(v[0], 3), round(v[2], 3)] for n, v in joints.items()}
    return p, M, out


def light(p):
    """The light comes from where he looks to, so that front and top are always lit. When he turns round it changes sides with him."""
    side = max(-1.0, min(1.0, (90 - p["hyaw"]) / 14))
    return Vector((LIGHT.x * side, LIGHT.y, LIGHT.z)).normalized()


def split(M):
    """A matrix that also stretches: place, turn, size. (Slant is left out where it is tiny.)"""
    a = np.array(M.to_3x3())
    u, s, v = np.linalg.svd(a)
    r = u @ v
    if np.linalg.det(r) < 0:
        r = -r
    size = [float(np.linalg.norm(a[:, i])) for i in range(3)]
    return M.to_translation(), Matrix([[float(x) for x in q] for q in r]).to_quaternion(), Vector(size)


def pose(o, f=None, **k):
    p, M, pts = places(**k)
    for name, ob in o.items():
        ob.location, ob.rotation_quaternion, ob.scale = split(M[name])
        ob.hide_render = name.startswith("eye_") and name != f"eye_{p['eye']}_{p['lamp']}" or bool(p.get("only")) and not name.startswith(p["only"])
        if f is not None:
            for path in ("location", "rotation_quaternion", "scale", "hide_render"):
                ob.keyframe_insert(path, frame=f)
    way = light(p)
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

