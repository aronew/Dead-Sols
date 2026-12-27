"""Sweep Runner: a low wedge of copper hung between two great hubless rings, with a projector for a head. An exact model: its
drawings are inked straight from it (art/ink/exact.py), nobody paints over them.

Everything is placed by plain 4x4 matrices, one for each part and drawing, so that a part may also be stretched and slanted.
x is ahead, -y is the side one sees, z is up; the machine stands on z = 0. How it moves: clips_runner.py.
"""
import fnmatch
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import inkmat as im

LINE = "#12131A"
C = dict(navy=("#3F3B52", "#221E2A"), copper=("#A66247", "#734836"), coral=("#FA976B", "#A66247"), cream=("#DBC3AB", "#DBC3AB"))
PLAIN = dict(bare="#A66247", lit="#3F3B52", dark="#221E2A", glow="#FE7A5B", hot="#FFE9CF", dim="#8A4338", brown="#4A2A28", pale="#FA976B", rust="#734836")       # these have no shadow side
THIN = dict(bare="#3A1D18", copper="#3A1D18", coral="#5A2C20", cream="#5B473B")       # the ink inside of the pale parts is brown

R, RI, H = .74, .54, .74                 # a ring: outer and inner radius, and how high its middle is
W, WI = .108, .074                       # half as wide as it is outside, and inside
SLANT = .55                              # the seams of a ring run across it at an angle
T = .90                                  # from the middle of the machine to a ring
NECK = Vector((.50, 0, .53))             # what the head turns about
HEAD = 30.0                              # it looks down by so much when nothing moves

D = math.radians
rot = lambda a, axis: Matrix.Rotation(D(a), 4, axis)
move = lambda *v: Matrix.Translation(v)


def about(p, M):
    return move(*p) @ M @ move(*(-Vector(p)))


# ------------------------------------------------------------------ shapes
def slab(pts, thick):
    """A flat plate: the outline, and the same again a little deeper. thick: a vector."""
    n, d = len(pts), Vector(thick)
    v = [Vector(p) for p in pts] + [Vector(p) + d for p in pts]
    return v, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]


def sheet(rows, thick):
    """A folded plate: some rows of points one behind the other, a face between any two."""
    n, m, d = len(rows[0]), len(rows), Vector(thick)
    v = [Vector(p) for r in rows for p in r]
    f = [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(m - 1) for j in range(n - 1)]
    k = len(v)
    rim = [j for j in range(n)] + [i * n + n - 1 for i in range(1, m)] + [(m - 1) * n + j for j in range(n - 2, -1, -1)] + [i * n for i in range(m - 2, 0, -1)]
    return v + [p + d for p in v], f + [tuple(q + k for q in reversed(a)) for a in f] + [(a, a + k, b + k, b) for a, b in zip(rim, rim[1:] + rim[:1])]


def ring_piece(a0, a1, r0, r1, w0, w1, n=None):
    """A piece of a ring. r0, w0: radius and half width inside, r1, w1: outside. r1 may be a function of 0 to 1 along it."""
    full = a1 - a0 >= 359.9
    n = n or max(2, int((a1 - a0) / 3))
    rows = []
    for k in range(n + 1):
        u = k / n
        a, o = D(a0 + (a1 - a0) * u), r1(u) if callable(r1) else r1
        c, s = math.cos(a), math.sin(a)
        q = lambda r, y: (r * math.cos(a - y * SLANT), y, r * math.sin(a - y * SLANT))
        rows.append([q(o, -w1), q(o, w1), q(r0, w0), q(r0, -w0)])
    return im.loft(rows, cap=not full)


def band(a0, a1, r, w, side=1, n=None, taper=None, slant=None):
    """A strip that lies on the tread (side 1) or on the inside (side -1) of a ring. taper(u): how wide it is there, 0 to 1. w: from, to"""
    n, slant = n or max(2, int(abs(a1 - a0) / 3)), SLANT if slant is None else slant
    v, f = [], []
    for k in range(n + 1):
        a, q = D(a0 + (a1 - a0) * k / n), 1.0 if taper is None else max(taper(k / n), .02)
        m, h = (w[0] + w[1]) / 2, (w[1] - w[0]) / 2 * q
        o = r(k / n) if callable(r) else r
        v += [(o * math.cos(a - y * slant), y, o * math.sin(a - y * slant)) for y in (m - h, m + h)]
        if k:
            i = 2 * k
            f.append((i - 2, i - 1, i + 1, i) if side > 0 else (i, i + 1, i - 1, i - 2))
    return v, f


def face_piece(y, out0, out1, in0, in1, n=48):
    """A piece of the flat side of a ring, with slanted ends: the light that lies on it. y: which side (-1 or 1)."""
    v, f = [], []
    for k in range(n + 1):
        u = k / n
        a, b = D(out0 + (out1 - out0) * u), D(in0 + (in1 - in0) * u)
        v += [((R - .004) * math.cos(a), y * (W + .002), (R - .004) * math.sin(a)), ((RI + .002) * math.cos(b), y * (WI + .003), (RI + .002) * math.sin(b))]
        if k:
            i = 2 * k
            f.append((i - 2, i - 1, i + 1, i) if y > 0 else (i, i + 1, i - 1, i - 2))
    return v, f


def arc(y, a0, a1, r0, r1):
    """A stroke on the flat side of a ring that runs out at both ends."""
    v, f, n = [], [], 40
    for k in range(n + 1):
        u, a = k / n, D(a0 + (a1 - a0) * k / n)
        q, m = min(1.0, u / .2) ** .7 * (1 - u) ** .6, (r0 + r1) / 2
        for r in (m - (r1 - r0) / 2 * q, m + (r1 - r0) / 2 * q):
            v.append((r * math.cos(a), y * (WI + .008 + (W - WI) * (r - RI) / (R - RI)), r * math.sin(a)))
        if k:
            i = 2 * k
            f.append((i - 2, i - 1, i + 1, i) if y > 0 else (i, i + 1, i - 1, i - 2))
    return v, f


def beam(w, h, w2=None, h2=None):
    """A bar from x = 0 to x = 1, to be stretched between two points."""
    w2, h2 = w if w2 is None else w2, h if h2 is None else h2
    return im.loft([[(x, -a, -b * .55), (x, -a, b * .45), (x, -a * .5, b), (x, a * .5, b), (x, a, b * .45), (x, a, -b * .55), (x, a * .5, -b), (x, -a * .5, -b)] for x, a, b in ((0, w, h), (1, w2, h2))])


def box(x0, x1, y0, y1, z0, z1):
    return im.box(x0, x1, y0, y1, z0, z1)


# ------------------------------------------------------------------ the model
def build():
    im.KEY_LIGHT = light_at(42)
    mats = {}

    def ink(name, part):
        """The same paint in another line group is another material."""
        key = f"r_{name}_{part}"
        if key not in mats:
            if name in PLAIN:
                mats[key] = im.ink_material(key, PLAIN[name], PLAIN[name], part=part, emissive=True, crease=False, line=THIN.get(name))
            else:
                mats[key] = im.ink_material(key, *C[name], part=part, bias=.03, shadow_len=.0005, line=THIN.get(name))
        return mats[key]
    o = {}

    def part(name, geo, paint, group, smooth=False):
        v, f = geo
        o[name] = im.mesh_object(name, v, f, ink(paint, group), smooth=False)
        if smooth:
            o[name].data.polygons.foreach_set("use_smooth", [True] * len(o[name].data.polygons))
            o[name].data.set_sharp_from_angle(angle=D(32))
        up = bpy.data.objects.new("hold_" + name, None)
        bpy.context.scene.collection.objects.link(up)
        o[name].parent = up
        for e in (up, o[name]):
            e.rotation_mode = "QUATERNION"
        return o[name]
    # the two rings. "turn" parts go round with it, the others only lean with it
    for t, s in (("N", -1), ("F", 1)):
        g = "ring" + t
        half = lambda u: R + .013 * (1 - u) ** 2                                # each half begins with a small step
        for k in (0, 180):
            part(f"turn_tyre{k}{t}", ring_piece(k + 6, k + 184, RI, half, WI, W), "navy", g, True)
            part(f"turn_gap{k}{t}", ring_piece(k + 184, k + 186, RI, R - .012, WI, W - .004, 1), "dark", g)
            part(f"turn_skin{k}{t}", band(k + 6, k + 97, lambda u: half(u * 91 / 178) + .0015, (-W, W)), "copper", g, True)
            part(f"turn_mark{k}{t}", band(k + 37.5, k + 45.5, lambda u: half((31.5 + 8 * u) / 178) + .003, (-W, W), slant=.05), "pale", g)
            part(f"turn_well{k}{t}", ring_piece(k, k + 180, RI - .003, RI + .02, WI, WI + .0035), "dark", g, True)
            part(f"turn_lay{k}{t}", band(k + 25, k + 76, RI - .006, (-WI, WI), -1, slant=-1.6), "copper", g, True)
            part(f"turn_layend{k}{t}", band(k + 76, k + 90, RI - .006, (-WI, WI), -1, slant=.0), "pale", g, True)
            # when it races, the paint runs into long strokes
            for q, (a, long, r0, r1, paint) in enumerate(((4, 158, -.98, -.36, "copper"), (30, 150, -.30, .30, "rust"), (-8, 150, .36, .98, "copper"), (40, 62, -.86, -.55, "pale"), (92, 70, .10, .42, "pale"), (12, 50, .62, .86, "pale"))):
                lick = lambda u: min(1.0, u / .16) ** .7 * (1 - u) ** .55 * 1.05
                part(f"race_{k}_{q}{t}", band(k + a, k + a + long, R + .004 + .002 * q, (r0 * W, r1 * W), taper=lick), paint, g, True)
            for q, (a, long, r0, r1, paint) in enumerate(((10, 96, .600, .612, "lit"), (52, 80, .655, .676, "bare"), (96, 74, .640, .650, "dark"), (128, 90, .700, .712, "dark"), (0, 60, .690, .698, "lit"))):
                for y in (-1, 1):
                    part(f"race_side{k}_{q}{y}{t}", arc(y, k + a, k + a + long, r0, r1), paint, g, True)
        # and its back edge is torn out into licks: three sets that take turns
        top, low = ((118, 7, .50), (141, 7, .30)), ((214, 7, .36), (237, 6, .66))
        for n, licks in enumerate((top + low, ((127, 7, .66), (152, 6, .34)) + ((204, 6, .28), (227, 7, .48)), ((112, 6, .36), (136, 7, .50)) + ((193, 6, .24), (221, 7, .74)))):
            for q, (a, h, long) in enumerate(licks[:2] if t == "F" else licks):
                edge = [Vector((math.cos(D(a - h + 2 * h * k / 8)), 0, math.sin(D(a - h + 2 * h * k / 8)))) * (R - .008) for k in range(9)]
                up, side = edge[0].z > edge[-1].z, abs(edge[0].z - edge[-1].z) / 2
                tip = Vector((edge[4].x - long, 0, (edge[0] if up else edge[-1]).z - .02))
                bow = lambda e, k: [e.lerp(tip, u) + Vector((0, 0, k * side * .30 * math.sin(math.pi * u))) for u in (.2, .4, .6, .8)]
                pts = [Vector((v.x, -W, v.z)) for v in edge[::-1] + bow(edge[0], .3) + [tip] + bow(edge[-1], .3)[::-1]]
                part(f"rest_trail{n}{q}{t}", slab(pts, (0, W * 1.6, 0)), "bare" if (n + q) % 3 == 1 else "lit", g)
        part(f"rest_race{t}", ring_piece(0, 360, RI, R + .001, WI, W, 120), "navy", g, True)
        part(f"rest_racewell{t}", ring_piece(0, 360, RI - .003, RI + .02, WI, WI + .0035, 120), "dark", g, True)
        for y in (-1, 1):
            part(f"rest_dark{y}{t}", face_piece(y, -99, 100, -48, 80), "dark", g, True)
            part(f"rest_lit{y}{t}", face_piece(y, 100, 261, 80, 312), "lit", g, True)
            # the rollers it is held with. The one that is seen is always there, the other side's only when the machine has turned round
            at = Vector((.505, y * (W + .026), -.315))
            c = f"grip{t}"
            part(f"rest_roll{y}{t}", im.cylinder(at - Vector((0, .032, 0)), at + Vector((0, .032, 0)), .108, n=36), "copper", c, True)
            part(f"rest_hub{y}{t}", im.cylinder(at + Vector((0, -.036, 0)), at + Vector((0, .036, 0)), .070, n=30), "dark", c, True)
            part(f"rest_eye{y}{t}", im.cylinder(at + Vector((-.014, -.040, 0)), at + Vector((-.014, .040, 0)), .034, n=24), "lit", c, True)
        # the block that comes out through the ring
        c = f"block{t}"
        q = lambda x0, x1, y0, y1, z0, z1: box(x0, x1, min(s * y0, s * y1), max(s * y0, s * y1), z0, z1)
        part(f"rest_axle{t}", q(.32, .46, -.34, .15, -.14, .03), "dark", c)
        part(f"rest_guard{t}", im.loft([[(.25, s * .02, .115), (.50, s * .02, .07), (.50, s * .02, -.05), (.27, s * .02, .0)], [(.30, s * .17, .055), (.52, s * .17, .02), (.52, s * .17, -.05), (.34, s * .17, -.04)]]), "lit", c)
        part(f"rest_block{t}", im.loft([[(.60, y, .00), (.64, y, -.06), (.62, y, -.17), (.52, y, -.25), (.36, y, -.22), (.33, y, -.02)] for y in (s * .08, s * .20)]), "lit", c)
        part(f"rest_cap{t}", im.loft([[(.60, y, .055), (.66, y, -.035), (.47, y, -.04), (.35, y, .05)] for y in (s * .07, s * .21)]), "bare", "cap" + t)
        part(f"rest_fork{t}", im.loft([[(.50, y, -.17), (.63, y, -.09), (.63, y, -.25), (.53, y, -.29)] for y in (s * .20, s * .215)]), "lit", "fork" + t)
        part(f"rest_elbow{t}", im.loft([[(.50, y, .035), (.57, y, -.05), (.55, y, -.16), (.45, y, -.20), (.31, y, -.15), (.30, y, .03)] for y in (-s * .50, -s * .34)]), "lit", "elbow" + t)
        part(f"rest_elbowcap{t}", im.loft([[(.51, y, .045), (.585, y, -.045), (.565, y, -.165), (.48, y, -.17)] for y in (-s * .34, -s * .30)]), "bare", "elbow" + t)
        # what holds it: a thick arm above with light on its upper side, a strut below
        part(f"arm{t}", beam(.13, .15, .10, .12), "dark", "hull")
        part(f"armlit{t}", im.loft([[(x, y * w, z * h + .012) for y, z in ((1, .35), (.5, .98), (-.6, .98), (-1, .40), (-.9, .3), (.9, .3))] for x, w, h in ((.10, .131, .151), (.55, .118, .137), (.97, .103, .124))]), "lit", "hull")
        part(f"strut{t}", beam(.085, .085, .07, .07), "dark", "hull")
        part(f"strutlit{t}", im.loft([[(x, y * w, z * h + .006) for y, z in ((1, -.35), (1, .46), (.5, .98), (-.5, .98), (-1, .46), (-1, -.35))] for x, w, h in ((.27, .086, .084), (.96, .073, .072))]), "lit", "hull")
        part(f"rail{t}", box(.42, .93, -.060, .060, .04, .092), "bare", "strut" + t)
    # the body: a dark hull,
    halves = lambda x, *yz: [(x, -y, z) for y, z in yz] + [(x, y, z) for y, z in reversed(yz)]
    part("hull", im.loft([halves(-.27, (.08, 1.00), (.15, .94), (.15, .66), (.07, .56)), halves(-.13, (.17, 1.165), (.205, 1.08), (.205, .60), (.10, .45)),
                          halves(.28, (.18, .905), (.225, .84), (.215, .46), (.12, .335)), halves(.505, (.11, .72), (.20, .64), (.18, .36), (.11, .235))]), "dark", "hull")
    # its copper back in one piece, folded down at the two front corners,
    top = [((.585, y * .045, .705), (.24, y * .206, .960), (-.125, y * .205, 1.195)) for y in (-1, 1)]
    part("plate", sheet([top[0], top[1]], (.002, 0, -.012)), "copper", "plate")
    for t, y in (("N", -1), ("F", 1)):
        f = [(.585, y * .045, .705), (.77, y * .245, .610), (.42, y * .262, .865), (.24, y * .206, .960)]
        if y > 0:
            f = f[::-1]
        part(f"fold_far{t}", slab(f, (.002, 0, -.014)), "pale", "plate")
        f[1 if y < 0 else 2] = (.705, y * .247, .655)                             # clear of the hatch
        part(f"fold_near{t}", slab(f, (.002, 0, -.014)), "copper", "fold")
        # a fin,
        fin = [(.41, y * .205, .845), (.37, y * .58, .775), (.455, y * .575, .715), (.60, y * .20, .705)]
        part(f"fin{t}", slab(fin if y > 0 else fin[::-1], (-.004, 0, -.022)), "copper", "fin" + t)
        # and what is light on its side
        e = .006
        for k, pts in enumerate(([(.37, .665), (.19, .675), (.315, .53), (.325, .435), (.475, .415), (.485, .54)], [(.105, .675), (.035, .68), (.145, .51), (.215, .505)], [(.02, 1.01), (-.10, 1.04), (-.17, .86), (-.07, .80)])):
            at = lambda x, z: y * (.222 + e if z < .8 else .213 + e)
            q = [(x, at(x, z), z) for x, z in pts]
            part(f"panel{k}{t}", slab(q if y < 0 else q[::-1], (0, -y * .02, 0)), "lit", "hull")
    # the head
    part("neck", im.loft([[(x, -y, z0), (x, y, z0), (x, y, z1), (x, -y, z1)] for x, y, z0, z1 in ((-.16, .10, -.13, -.02), (.10, .12, -.13, -.03))]), "dark", "hull")
    X0, X1, up, low = -.065, .53, .062, -.128                                     # in the head's own frame: ahead is x
    part("skull", im.loft([[(X0, -.125, up), (X0, .125, up), (X0, .125, up - .05), (X0, -.125, up - .05)], [(X0 + .10, -.215, up), (X0 + .10, .215, up), (X0 + .10, .222, up - .05), (X0 + .10, -.222, up - .05)],
                           [(X1, -.215, up), (X1, .215, up), (X1, .238, low), (X1, -.238, low)]]), "cream", "skull")
    part("jaw", im.loft([[(x, -y, z0), (x, y, z0), (x, y * 1.05, z1), (x, -y * 1.05, z1)] for x, y, z0, z1 in ((-.02, .185, -.15, .005), (.045, .212, -.185, .005), (.24, .216, -.215, -.050), (.475, .220, -.155, -.118))]), "lit", "jaw")
    h = [(X0 + .015, -.075, up + .003), (X0 + .185, -.115, up + .003), (X0 + .185, .085, up + .003), (X0 + .015, .06, up + .003)]
    part("hatch", slab([h[0], h[1], h[2], h[3]], (0, 0, -.006)), "cream", "hatch")
    # its mouth: a frame, a dark pit, and the lamp at the back of it
    m = lambda x, a, b, c, d: [(x, -a, b), (x, a, b), (x, c, d), (x, -c, d)]
    part("pit", (m(X1 + .003, .198, up - .020, .219, low + .018), [(0, 1, 2, 3)]), "dark", "mouth")
    part("brown", (m(X1 + .005, .150, up - .055, .160, low + .024), [(0, 1, 2, 3)]), "brown", "mouth")
    for k, paint in (("glow", "glow"), ("hot", "hot"), ("dim", "dim")):
        part("lamp_" + k, (m(X1 + .008, .140, up - .055, .146, up - .118), [(0, 1, 2, 3)]), paint, "mouth")
    part("lamp_halo", (m(X1 + .0065, .172, up - .036, .186, low + .022), [(0, 1, 2, 3)]), "glow", "mouth")
    return o


LAMP = (Vector((.538, -.143, -.024)), Vector((.538, .143, -.024)))      # its two ends, in the head's frame


def light_at(yaw):
    """Where the light comes from. It goes round with the machine, so that front and top are always the lit sides, as in the
    drawing it was made after; in the middle of a turn it changes sides."""
    side = .16 * max(-1.0, min(1.0, (90 - yaw) / 12))
    v = Matrix.Rotation(D(-yaw), 4, "Z") @ Vector((.65, side, .75))
    return v.normalized()


# ------------------------------------------------------------------ the pose
REST = dict(yaw=46, x=0, z=0, hop=0,                   # the whole: which way it looks, where it is in the picture, how high it has jumped
            bank=0, tip=0,                                     # how far it leans in the picture; how far it has fallen over towards the viewer
            sx=1, sz=1, slant=0,                               # stretched, squashed and slanted in the picture, from the floor up
            bx=0, bz=0, by=0, pitch=0, roll=0, byaw=0,         # the body between the rings. pitch: nose down
            head=0, hyaw=0, hroll=0, reach=0,                  # the head. head: further down, hyaw: away from the viewer
            spin=0, spinN=0, spinF=0,                          # the rings: how far they have rolled ahead,
            camber=0, camberN=0, camberF=0, toe=0, toeN=0, toeF=0, wide=0, wideN=0, wideF=0,      # tops outwards, fronts inwards, further apart,
            ringx=0, ringxN=0, ringxF=0, liftN=0, liftF=0, flapN=0, flapF=0,                      # ahead, off the floor, folded about the hub's foot,
            lean=0, leanN=0, leanF=0, squash=0,                                                   # slanted ahead, pressed flat
            lamp="glow", race=False, trail=0, up=5.0,
            only="")                                           # just one of its pieces (PIECE), for what it bursts into


def places(**k):
    """Every part's matrix in this pose, and the points the game wants to know."""
    p = dict(REST, **k)
    look = rot(p["up"], "X")                                                       # seen from a little above
    picture = Matrix(((p["sx"], 0, p["slant"], p["x"]), (0, 1, 0, 0), (0, 0, p["sz"], p["z"]), (0, 0, 0, 1))) @ look
    stand = rot(p["bank"], "Y") @ rot(-p["yaw"], "Z") @ rot(p["tip"], "X")
    ring = {}
    for t, s in (("N", -1), ("F", 1)):
        lean = p["lean"] + p["lean" + t]
        slant = Matrix(((1 + p["squash"] * .5, 0, lean, 0), (0, 1, 0, 0), (0, 0, 1 - p["squash"], 0), (0, 0, 0, 1)))
        ring[t] = move(p["ringx"] + p["ringx" + t], s * (T + p["wide"] + p["wide" + t]), p["lift" + t]) @ rot(s * (p["toe"] + p["toe" + t]), "Z") @ slant @ rot(s * (p["camber"] + p["camber" + t]), "X") @ rot(p["flap" + t], "X") @ move(0, 0, H)
    # whatever it does, one of the rings touches the floor
    low = min((stand @ ring[t] @ Vector((R * math.cos(a), y, R * math.sin(a))))[2] for t in "NF" for y in (-W, W) for a in (math.tau * i / 60 for i in range(60)))
    low = min(low, *((stand @ ring[t] @ Vector((x, s * (W + .055), z)))[2] for t, s in (("N", -1), ("F", 1)) for x in (.33, .61) for z in (.05, -.42)))      # or what sticks out of it
    whole = picture @ move(0, 0, p["hop"] - low) @ stand
    body = move(p["bx"], p["by"], p["bz"]) @ about((0, 0, .74), rot(p["byaw"], "Z") @ rot(p["pitch"], "Y") @ rot(p["roll"], "X"))
    B = whole @ body
    M, pts = {}, {}
    for t, s in (("N", -1), ("F", 1)):
        G = whole @ ring[t]
        M["rest" + t], M["turn" + t] = G, G @ rot(p["spin"] + p["spin" + t], "Y")
        pts["foot" + t] = G @ Vector((0, 0, -R))
        pts["hub" + t] = G @ Vector((0, 0, 0))
        for name, a, b in (("arm", B @ Vector((.17, s * .15, .785)), G @ Vector((.42, -s * .32, .035))), ("strut", B @ Vector((.14, s * .17, .645)), G @ Vector((.48, -s * .15, -.295)))):
            d = b - a
            x = d.normalized()
            z = (B.to_3x3() @ Vector((0, 0, 1))).normalized()
            y = z.cross(x).normalized()
            z = x.cross(y)
            thick = min(1.0, max(.35, d.length / (.62 if name == "arm" else .72)))                 # pushed together it gets thinner, or it would come out through the back
            y, z = y * thick, z * thick
            a = a - z.normalized() * (1 - thick) * .26
            d = b - a
            long = 1.0 if name == "strut" else 1.02
            M[name + t] = Matrix(((x[0] * d.length * long, y[0], z[0], a[0]), (x[1] * d.length * long, y[1], z[1], a[1]), (x[2] * d.length * long, y[2], z[2], a[2]), (0, 0, 0, 1)))
        M["rail" + t] = M["strut" + t]
    down = p["head"]                                                               # it lays its chin on the floor, but never goes through it
    for _ in range(90):
        N = body @ move(*NECK) @ move(p["reach"], 0, 0) @ rot(p["hyaw"], "Z") @ rot(HEAD + down, "Y") @ rot(p["hroll"], "X")
        if p["tip"] > 25 or min((stand @ N @ Vector((x, y, z)))[2] for x, z in ((.53, -.135), (.48, -.16), (.24, -.215)) for y in (-.235, .235)) - low + p["hop"] > .012:
            break
        down -= 1.0
    N = whole @ N
    M["body"], M["head"] = B, N
    a, b = N @ LAMP[0], N @ LAMP[1]
    pts.update(lens=(a + b) / 2, lampN=a, lampF=b, tip=N @ Vector((.55, 0, .02)), nose=N @ Vector((.55, 0, -.03)), back=B @ Vector((-.12, 0, 1.19)), hips=B @ Vector((.1, 0, .74)))
    return p, M, {n: [round(v[0], 4), round(v[2], 4)] for n, v in pts.items()}


BODY_HEAD = ("skull", "jaw", "hatch", "pit", "brown", "neck")


def where(name):
    """Which of the matrices a part hangs on."""
    if name[:5] in ("turn_", "race_"):
        return "turn" + name[-1]
    if name.startswith("rest_"):
        return "rest" + name[-1]
    if name[:-1] in ("arm", "strut", "rail", "armlit", "strutlit"):
        return name.replace("lit", "")
    return "head" if name in BODY_HEAD or name.startswith("lamp_") else "body"


PIECE = dict(ringN=("turn_*N", "rest_dark*N", "rest_lit*N"), ringF=("turn_*F", "rest_dark*F", "rest_lit*F"),
             armN=("arm*N", "strut*N", "rail*N", "rest_elbow*N", "rest_axleN", "rest_guardN", "rest_blockN", "rest_capN", "rest_forkN", "rest_roll-1N", "rest_hub-1N", "rest_eye-1N"),
             armF=("arm*F", "strut*F", "rail*F", "rest_elbow*F", "rest_axleF", "rest_roll-1F", "rest_hub-1F", "rest_eye-1F"),
             hull=("hull", "panel*"), plate=("plate", "fold_*", "fin*"), head=("skull", "jaw", "hatch", "pit", "brown", "lamp_*", "neck"))


def shown(name, p):
    if p["only"] and not any(fnmatch.fnmatchcase(name, q) for q in PIECE[p["only"]]):
        return False
    race, far = p["race"], p["yaw"] < 90
    if name.startswith("rest_trail"):
        return race and p["trail"] > 0 and int(name[10]) == (p["trail"] - 1) % 3
    if name.startswith("race_") or name.startswith("rest_race"):
        return race
    if name.startswith("turn_"):
        return not race
    if name.startswith("fold_"):                                    # the bright one is always the one further off
        side = (name[-1] == "F") == far or abs(p["yaw"] - 90) < 8
        return side == name.startswith("fold_far")
    # what one could only see from its other side is left out, as in the drawing
    if name[:-1] in ("rest_elbow", "rest_elbowcap", "rail"):
        return (name[-1] == "F") == far or abs(p["yaw"] - 90) < 25
    if name[:8] in ("rest_rol", "rest_hub", "rest_eye"):
        return ("-1" in name) == far
    if name[:-1] in ("rest_block", "rest_cap", "rest_fork", "rest_guard", "rest_axle"):
        return (name[-1] == "N") == far or abs(p["yaw"] - 90) < 25
    if name.startswith("fin"):
        return (name[-1] == "N") == far or abs(p["yaw"] - 90) < 20
    if name.startswith("lamp_"):
        return name[5:] == p["lamp"] or (name == "lamp_halo" and p["lamp"] == "hot")
    return True


def split(M):
    """A matrix that also slants, as a turn, a stretch and another turn: (place, first turn, stretch, second turn)."""
    a = np.array(M.to_3x3())
    u, s, v = np.linalg.svd(a)
    if np.linalg.det(u) < 0:
        u[:, 2] *= -1
        v[2, :] *= -1
    q = lambda m: Matrix([[float(x) for x in r] for r in m]).to_quaternion()
    return M.to_translation(), q(u), Vector([float(x) for x in s]), q(v)


def pose(o, f=None, **k):
    """Puts the model into a pose; with a frame number it is also kept there."""
    p, M, pts = places(**k)
    parts = {n: split(m) for n, m in M.items()}
    for name, ob in o.items():
        at, turn, size, inner = parts[where(name)]
        up = ob.parent
        up.location, up.rotation_quaternion, up.scale = at, turn, size
        ob.rotation_quaternion = inner
        ob.hide_render = not shown(name, p)
        if f is not None:
            for path in ("location", "rotation_quaternion", "scale"):
                up.keyframe_insert(path, frame=f)
            ob.keyframe_insert("rotation_quaternion", frame=f)
            ob.keyframe_insert("hide_render", frame=f)
    light = light_at(p["yaw"])
    for m in {ob.data.materials[0] for ob in o.values()}:
        for n in m.node_tree.nodes:
            s = n.inputs[1] if n.type == "VECT_MATH" and n.operation == "DOT_PRODUCT" else n.inputs["Direction"] if n.bl_idname == "ShaderNodeRaycast" else None
            if s is not None:
                s.default_value = light
                if f is not None:
                    s.keyframe_insert("default_value", frame=f)
    return pts


def points(**k):
    return places(**k)[2]


from clips_runner import CLIPS  # noqa: E402,F401  (the moves; they need nothing from here)
