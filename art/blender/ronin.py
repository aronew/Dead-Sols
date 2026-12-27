"""Backstreet Ronin: a worn long coat, a porcelain sword arm, a katana in a red scabbard. Rough model for posing.

The near arm is the porcelain one and draws, the far one is his own and never lets go of the scabbard. Katana, scabbard and the knot of the band
are exact and go into the finished drawings as they are (`steel` in art/redraw/ronin.json). The loose ends of the band belong to the game.

What his poses know besides the usual (rig.DEFAULT); clips_ronin.pose() works most of it out:
  sx sy sz sa sw sr   the scabbard: where its mouth is, the way it points (angle, towards the viewer), its roll (180: the curve turned round)
  kx ky kz ka kw kr   the katana: where its guard is, and the same
  fist                1: the near hand is a fist round the hilt, 0: it hangs open
  hb                  the hair swings back, in degrees
  c<k><i>x y z        the points of the coat below the waist
"""
import math

import bpy  # noqa: F401
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import figure as fg
import inkmat as im
import rig
from after import spline

HIP = 1.27
SH_UP = .30
COAT = [(30, .60), (66, .62), (104, .66), (142, .69), (180, .71), (218, .70), (254, .67), (290, .63), (326, .60)]      # strands round the hips: angle (0 forward, 90 far side), length
ROWS = 5                                                # points on a strand. The first one sits on the waist
WAIST = (.180, .225, .10)                               # half depth, half width, height over the hips
LONG = .98                                              # of the blade
SAYA = 1.02
HOLD = .115                                             # from the guard back to the middle of the fist
AWAY = Matrix.Translation((40, 0, 0))
MORE = dict(sx=.2, sy=.2, sz=1.35, sa=-95, sw=0, sr=180, kx=.2, ky=.2, kz=1.35, ka=-95, kw=0, kr=180, fist=0, hb=0, nfw=0, ffw=0)


def strand(k):
    a, long = COAT[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    top, out = Vector((WAIST[0] * c, WAIST[1] * s, HIP + WAIST[2])), Vector((c * .16, s * .16, -1)).normalized()
    return [top + out * long * i / (ROWS - 1) for i in range(ROWS)]


def way(a, w):
    a, w = math.radians(a), math.radians(w)
    return Vector((math.cos(a) * math.cos(w), -math.sin(w), math.sin(a) * math.cos(w)))


def _thing(k):
    """A thing in the world: its own y along it, its own -z towards its back."""
    def place(P, D, T):
        d = way(P[k + "a"], P[k + "w"])
        side = Vector((0, 1, 0))
        side = Matrix.Rotation(math.radians(P[k + "r"]), 3, d) @ (side - d * side.dot(d)).normalized()
        return rig.frame((P[k + "x"], P[k + "y"], P[k + "z"]), d, side)
    return place


def _fist(tag, k):
    """A fist: y along what it holds, z away from the arm."""
    def place(P, D, T):
        if tag == "N" and P["fist"] < .5:
            return AWAY @ REST["fistN"]
        h = T["hand" + tag]
        fd, d = h.col[1].xyz, way(P[k + "a"], P[k + "w"])
        z = fd - d * fd.dot(d)
        z = z.normalized() if z.length > .15 else (h.col[2].xyz - d * h.col[2].xyz.dot(d)).normalized()
        x = d.cross(z)
        m = Matrix((x, d, z)).transposed().to_4x4()
        m.translation = h.translation + fd * D["hand"] * .6
        return m
    return place


def _open(P, D, T):
    return T["handN"] if P["fist"] < .5 else AWAY @ T["handN"]


def _hair(P, D, T):
    h = T["head"]
    return rig.frame(h @ Vector((0, .24, 0)), Matrix.Rotation(math.radians(-P.get("hb", 0)), 3, h.col[0].xyz) @ h.col[1].xyz, h.col[0].xyz)


def _moved(name, rest):
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else T["hips"] @ REST["hips"].inverted() @ rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


D = fg.body(dict(spine0=.13, spine=.20, chest=.38, neck=.075, head=.42, sh_w=.285, sh_up=SH_UP, uarm=.37, farm=.35, hand=.10, hip_w=.125, thigh=.57, shin=.55, foot=.28, blade=LONG,
                 apart=(), exact=()), HIP, 1.0)
D["ankle"] = .13


def _foot(tag, turn):
    """A foot that points somewhere else than the hips do: he turns on the spot."""
    def place(P, D, T):
        if not P.get(turn):
            return T["foot" + tag]
        w, a = math.radians(P["hyaw"] * .7 + P[turn]), math.radians(P[turn[0] + "fa"])
        return rig.frame(T["foot" + tag].translation, (math.cos(a) * math.cos(w), -math.cos(a) * math.sin(w), -math.sin(a)), (math.sin(w), math.cos(w), 0))
    return place


D["more"] = dict(footN=_foot("N", "nfw"), footF=_foot("F", "ffw"), saya=_thing("s"), katana=_thing("k"), fistN=_fist("N", "k"), fistF=_fist("F", "s"), openN=_open, hair=_hair)
D["lay"] = dict(hair=lambda T: _hair({}, None, T), footN=lambda T: T["footN"], footF=lambda T: T["footF"])
D["points"] = dict(tip=("katana", 0, LONG, 0), guard=("katana", 0, 0, 0), mouth=("saya", 0, 0, 0), band=("saya", 0, .135, 0), cap=("saya", 0, SAYA, 0))
for _k in range(len(COAT)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k}{_i}"] = _moved(f"c{_k}{_i}", _p)
REST = rig.rest_frames(D)

C = dict(coat=("#765458", "#3a2b30"), lining=("#94483f", "#4c2826"), skin=("#cb9270", "#855640"), cream=("#d6bda4", "#a08c7a"), hair=("#443936", "#262121"), shirt=("#473f3d", "#272323"),
         cloth=("#4e4342", "#282424"), boot=("#4a3f3f", "#262222"), wrap=("#443a3b", "#242020"), rag=("#83645c", "#5a443f"), eye=("#17130F", "#17130F"), white=("#EFE6D8", "#EFE6D8"),
         # and what is exact
         blade=("#e6e2dc", "#e6e2dc"), flat=("#bdb8b6", "#bdb8b6"), guard=("#6a5148", "#3f3230"), hilt=("#4b4244", "#2b2628"), pommel=("#8a6a58", "#59443b"), saya=("#7c3a38", "#4e2628"),
         ring=("#7b6052", "#4f3e37"), knot=("#d6a65a", "#9c7440"))
STEEL = ("blade", "flat", "guard", "hilt", "pommel", "saya", "ring", "knot")


# ------------------------------------------------------------------ the sword
def bow(a):
    """How far the blade has risen from a straight line, a cells from the guard."""
    return .055 * max(a, 0) ** 2


def sword(m, arm, rest):
    def put(name, geo, mat, bone, smooth=False):
        fg.put(name, geo, mat, arm, bone, rest[bone], smooth)

    def plate(poly, t):
        """Flat, given as (along, towards its back)."""
        v, f = im.prism([(a, u) for a, u in poly], -t, t)
        return [(q[1], q[0], -q[2]) for q in v], f

    def rod(sections, n=16, sharp=.8):
        """Round, along it: (along, half as wide as seen from the side, half as thick)."""
        rings = []
        for a, w, t in sections:
            ring = []
            for j in range(n):
                u = math.tau * j / n
                c, s = math.cos(u), math.sin(u)
                ring.append((t * math.copysign(abs(c) ** sharp, c), a, -(bow(a) + w * math.copysign(abs(s) ** sharp, s))))
            rings.append(ring)
        return im.loft(rings)
    n = 14
    line = [LONG * i / n * .945 + .01 for i in range(n + 1)]
    put("blade", plate([(a, bow(a) - .028) for a in line] + [(LONG * .985, bow(LONG) + .000), (LONG, bow(LONG) + .024)] + [(a, bow(a) + .004) for a in reversed(line)], .009), m["blade"], "katana")
    put("flat", plate([(a, bow(a) + .004) for a in line] + [(LONG, bow(LONG) + .024)] + [(a, bow(a) + .027) for a in reversed(line)], .009), m["flat"], "katana")
    put("guard", rod([(-.018, .078, .070), (.014, .078, .070)], 20, 1), m["guard"], "katana")
    put("hilt", rod([(-.018, .034, .028), (-.10, .031, .027), (-.22, .032, .027), (-.335, .035, .029)]), m["hilt"], "katana", True)
    put("pommel", rod([(-.325, .040, .033), (-.375, .040, .033), (-.390, .030, .025)]), m["pommel"], "katana")
    put("saya", rod([(.045, .043, .035)] + [(.045 + (SAYA - .10) * i / 12, .043 - .004 * i / 12, .034) for i in range(1, 13)]), m["saya"], "saya", True)
    put("cap", rod([(SAYA - .075, .042, .036), (SAYA - .02, .041, .035), (SAYA + .012, .026, .024)]), m["ring"], "saya")
    put("ring", rod([(.004, .050, .040), (.055, .050, .040)]), m["ring"], "saya")
    put("knot", rod([(.105, .046, .038), (.118, .056, .050), (.152, .056, .050), (.165, .046, .038)]), m["knot"], "saya", True)


# ------------------------------------------------------------------ hands
def hands(m, arm, rest):
    def put(name, geo, mat, bone):
        fg.put(name, geo, mat, arm, bone, rest[bone])
    for tag, mat, fin in (("N", m["cream"], m["finger"]), ("F", m["skinF"], m["fingerF"])):
        put("palm" + tag, fg.lump((0, 0, -.030), (.115, .150, .125), .6), mat, "fist" + tag)
        for i in range(4):                               # each one goes round what the hand holds
            y, r = -.054 + .036 * i, .0205
            pts = [(-.052, y, -.030), (-.062, y, .015), (-.040, y, .058), (.0, y, .070), (.040, y, .056), (.060, y, .012), (.046, y, -.022)]
            put(f"finger{i}{tag}", im.sweep([Vector(p) for p in pts], [r] * 7, 8), fin, "fist" + tag)
        s = 1 if tag == "N" else -1
        put("thumb" + tag, im.sweep([Vector((-.045 * s, .045, -.055)), Vector((-.066 * s, .085, -.015)), Vector((-.045 * s, .100, .030))], [.028, .025, .019], 8), fin, "fist" + tag)
    # the near one, open: the bone lies at the wrist, y goes on along the arm
    o = lambda *p: Vector(p)
    put("openpalm", fg.lump((0, .070, 0), (.075, .150, .125), .6), m["cream"], "openN")
    for i, long in enumerate((.115, .125, .118, .098)):
        z = .046 - .031 * i
        pts = [o(0, .130, z), o(-.004, .130 + long * .45, z * 1.02), o(-.022, .130 + long * .80, z), o(-.045, .130 + long * .98, z * .96)]
        put(f"open{i}", im.sweep(pts, [.020, .020, .018, .013], 8), m["finger"], "openN")
    put("openthumb", im.sweep([o(-.010, .035, .055), o(-.022, .085, .085), o(-.036, .135, .082)], [.025, .023, .016], 8), m["finger"], "openN")


# ------------------------------------------------------------------ the coat below the waist
# points of the hem: (strand, height), torn. And where the cloth is worn through
TORN = [(0, .90), (.35, 1.0), (.9, .95), (1.3, 1.0), (2.2, .97), (2.6, 1.0), (3.05, .92), (3.25, .98), (4.2, 1.0), (4.5, .93), (4.8, .97), (5.6, .99), (5.85, .90), (6.1, .985), (6.9, 1.0), (7.1, .94), (7.35, .99), (8, .97)]
WORN = [[(6.95, 1.1), (6.98, .90), (7.25, .86), (7.5, .91), (7.8, .83), (8.2, .86), (8.2, 1.1)], [(4.1, 1.1), (4.2, .91), (4.45, .87), (4.7, .92), (5.0, .88), (5.15, 1.1)]]


def tail(m, arm):
    n = len(COAT) - 1
    rim = [(0, 0), (n, 0)] + TORN[::-1]
    pts, edges = [], []

    def inside(p, poly):
        hit = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
                hit = not hit
        return hit
    for poly in [rim] + WORN:                              # what is worn through reaches over the hem and is cut off there
        a, some = len(pts), []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            c = max(1, math.ceil(max(abs(q[0] - p[0]) * 4, abs(q[1] - p[1]) * 14)))
            some += [Vector((p[0] + (q[0] - p[0]) * i / c, p[1] + (q[1] - p[1]) * i / c)) for i in range(c)]
        pts += some
        edges += [(a + i, a + (i + 1) % len(some)) for i in range(len(some))]
    pts += [Vector((i / 4, j / 16)) for i in range(4 * n + 1) for j in range(1, 16)]
    v, _, faces, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-6)
    mid = lambda f: sum((v[i] for i in f), Vector((0, 0))) / len(f)
    faces = [f for f in faces if inside(mid(f), rim)]
    rest = [strand(k) for k in range(n + 1)]
    co, w = [], {f"c{k}{i}": [0.0] * len(v) for k in range(n + 1) for i in range(ROWS)}
    for q, p in enumerate(v):
        x = min(max(p.x, 0), n)
        k = min(int(x), n - 1)
        u, N, at = x - k, spline(p.y), Vector((0, 0, 0))
        for i in range(ROWS):
            for kk, uu in ((k, 1 - u), (k + 1, u)):
                w[f"c{kk}{i}"][q] += uu * N[i]
                at += rest[kk][i] * (uu * N[i])
        co.append(at)
    ob = im.mesh_object("tail", co, faces, m["tail"], smooth=False)
    for k in ("rag", "inside", "inside"):
        ob.data.materials.append(m[k])
    for f in ob.data.polygons:
        f.material_index = 1 if any(inside(mid(f.vertices), q) for q in WORN) else 0
    if ob.data.polygons[0].normal.dot(co[faces[0][0]] - Vector((0, 0, co[faces[0][0]].z))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .018, -1, 2, 0, True
    return ob


def lay_round(name, mat, arm, bones, poly, radius):
    """A flat piece laid round the body. poly: (angle, height), radius(height): half depth and half width there."""
    out = delaunay_2d_cdt([Vector(p) for p in poly], [], [list(range(len(poly)))], 1, 1e-6)
    v, f = [tuple(p) for p in out[0]], [tuple(q) for q in out[2]]
    for _ in range(3):
        half, nf = {}, []

        def at(a, b):
            key = (min(a, b), max(a, b))
            if key not in half:
                half[key] = len(v)
                v.append(((v[a][0] + v[b][0]) / 2, (v[a][1] + v[b][1]) / 2))
            return half[key]
        for a, b, c in f:
            x, y, z = at(a, b), at(b, c), at(c, a)
            nf += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = nf
    co = []
    for a, z in v:
        rx, ry = radius(z)
        co.append((rx * math.cos(math.radians(a)), ry * math.sin(math.radians(a)), z))
    ob = im.mesh_object(name, co, f, mat)
    return rig.bind(ob, arm, bones(ob) if callable(bones) else bones)


def evenly(pts, n):
    """Points at even steps of a line through pts, straight from one to the next."""
    pts, out = [Vector(p) for p in pts], []
    for i in range(n + 1):
        u = i / n * (len(pts) - 1)
        k = min(int(u), len(pts) - 2)
        out.append(pts[k].lerp(pts[k + 1], u - k))
    return out


def build():
    m = fg.colours("r_", {k: v for k, v in C.items()}, far=("coat", "skin", "cloth", "boot", "wrap"))
    for k, like in dict(sleeve="coat", collar="coat", tail="coat", finger="cream", fingerF="skin", ear="skin", nose="skin", spike="hair", temple="cream", cuff="wrap", cuffF="wrap", strap="wrap", belt="shirt", pocket="coat", lapel="lining").items():
        m[k] = im.ink_material("r_" + k, *C[like], part="r_" + k)
    m["flat"] = im.ink_material("r_flat2", *C["flat"], part="r_blade", emissive=True)
    m["inside"] = im.ink_material("r_inside", "#2f2627", "#241f20", part="r_inside")
    arm, rest, parent = rig.build_armature("RoninRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    sword(m, arm, rest)
    hands(m, arm, rest)
    # legs: wide trousers that are tied under the knee, wrapped shins, heavy boots
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .70, hz + .08, .142, .110), (0, y * .95, hz - .08, .182, .145), (0, y * 1.05, hz - .30, .180, .155), (0, y * 1.08, kz + .06, .182, .160),
                                                      (0, y * 1.08, kz - .08, .190, .165), (-.02, y * 1.08, kz - .20, .186, .162), (-.02, y * 1.05, kz - .285, .145, .130), (0, y, kz - .31, .080, .076)],
                [("thigh" + tag, kz), ("shin" + tag, -9)], .12, 34)
        fg.limb("wrap" + tag, m["wrap" + F], arm, [(0, y, kz - .24, .090, .084), (-.008, y, az + .20, .082, .078), (0, y, az + .06, .076, .072)], [("shin" + tag, -9)])
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .125, .080, .076), (0, y, az + .115, .112, .102), (0, y, az + .05, .108, .098), (0, y, az - .02, .100, .092)], [("shin" + tag, az + .02), ("foot" + tag, -9)], .05)
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, .43, .155, .098)
    fg.put("seat", fg.lump((0, 0, hz - .02), (.330, .400, .290), .8), m["cloth"], arm, "hips")
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .165, .142, .185), (hz + .085, .152, .198)], n=40, thick=.02)
    trunk = lambda ob: rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .08)
    ob = fg.limb("shirt", m["shirt"], arm, [(0, 0, hz + .06, .130, .172), (0, 0, chest - .02, .138, .182), (.01, 0, chest + .16, .165, .205), (.01, 0, sh - .02, .140, .170), (0, 0, neck - .015, .080, .092)],
                 [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .08, 40)
    lay_round("skinV", m["skin"], arm, "chest", [(-46, neck + .01), (46, neck + .01), (8, sh - .075), (-8, sh - .075)], lambda z: (.108 + .30 * max(neck - z, 0), .118 + .25 * max(neck - z, 0)))
    # the coat above the waist, open in front
    rows = [(neck - .005, .095, .125, 52, 308), (sh + .055, .150, .222, 47, 313), (sh - .02, .192, .268, 43, 317), (sh - .13, .208, .272, 38, 322), (chest + .06, .206, .260, 34, 326), (chest - .06, .194, .246, 31, 327),
            (hz + WAIST[2] + .03, .184, .232, 30, 326), (hz + WAIST[2] - .03, .186, .234, 30, 326)]
    v = [(rx * math.cos(a), ry * math.sin(a), z) for z, rx, ry, a0, a1 in rows for a in (math.radians(a0 + (a1 - a0) * j / 44) for j in range(45))]
    ob = im.mesh_object("coat", v, [(i * 45 + j, (i + 1) * 45 + j, (i + 1) * 45 + j + 1, i * 45 + j + 1) for i in range(len(rows) - 1) for j in range(44)], m["coat"])
    ob.data.materials.append(m["inside"])
    if ob.data.polygons[44 * 3 + 22].normal.x > 0:         # the outside of the back looks backwards
        ob.data.flip_normals()
    rig.bind(ob, arm, trunk(ob))
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset = .018, -1, 1
    tail(m, arm)
    # its high collar, and the red lining where the far side of it falls open
    ob = fg.shell("collar", m["collar"], arm, lambda ob: rig.chain_weights(ob, [("neck", neck + .02), ("chest", 0)], .06), 62, 304, [(neck + .185, .235, .225), (neck + .07, .180, .185), (neck - .03, .140, .172)], n=34, thick=.018)
    over = lambda out: lambda z: (.236 + out, .285 + out)
    near = [(.02, .15, neck + .07), (.11, .135, neck - .02), (.19, .095, sh - .10), (.232, .075, chest + .08), (.206, .09, chest - .10)]
    far = [(-.01, .245, neck + .185), (.180, .325, neck + .180), (.250, .265, sh - .04), (.248, .170, chest + .12), (.215, .095, chest - .105)]
    row = lambda pts: [tuple(p) for p in evenly(pts, 16)]
    n, v = 17, [tuple(Vector(a).lerp(Vector(b), u)) for u in (0, .33, .67, 1) for a, b in zip(row(near), row(far))]
    ob = im.mesh_object("lapelF", v, [(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(3) for j in range(n - 1)], m["lapel"], smooth=False)
    if ob.data.polygons[24].normal.x < 0:                 # the red side looks forward
        ob.data.flip_normals()
    ob.data.materials.append(m["coatF"])
    rig.bind(ob, arm, rig.chain_weights(ob, [("neck", neck + .06), ("chest", 0)], .10))
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset = .014, -1, 1
    lay_round("lapelN", m["collar"], arm, "chest", [(-60, neck + .02), (-36, sh + .02), (-29, sh - .14), (-40, sh - .20), (-62, sh - .05)], over(-.008))
    lay_round("pocket", m["pocket"], arm, "chest", [(-46, sh - .17), (-72, sh - .17), (-72, sh - .30), (-46, sh - .30)], lambda z: (.226, .286))
    # arms: sleeves pushed up to the elbow
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y, ez, wz = sd * D["sh_w"], q["e" + tag], q["w" + tag]
        slv = m["coatF"] if F else m["sleeve"]
        fg.limb("sleeve" + tag, slv, arm, [(0, y * .74, sh + .055, .090, .075), (0, y, sh + .01, .128, .112), (0, y, sh - .12, .122, .110), (-.004, y, ez + .11, .118, .108), (0, y, ez + .055, .124, .114), (0, y, ez + .01, .112, .102)],
                [("uarm" + tag, ez), ("farm" + tag, -9)], .06)
        fg.limb("cuff" + tag, m["cuff" + F], arm, [(0, y, ez + .04, .088, .082), (0, y, ez + .03, .102, .094), (0, y, ez - .035, .098, .090), (0, y, ez - .045, .07, .066)], [("uarm" + tag, ez), ("farm" + tag, -9)], .05)
        skin = m["skinF"] if F else m["cream"]
        fg.limb("forearm" + tag, skin, arm, [(0, y, ez + .03, .066, .062), (.004, y, ez - .10, .076, .068), (0, y, ez - .20, .064, .058), (0, y, wz + .02, .048, .044), (0, y, wz - .02, .046, .042)], [("uarm" + tag, ez), ("farm" + tag, -9)], .05)
        if not F:
            fg.limb("strap0", m["strap"], arm, [(.004, y, ez - .105, .070, .064), (.004, y, ez - .107, .082, .074), (.003, y, ez - .137, .080, .072), (.003, y, ez - .139, .06, .06)], [("farm" + tag, -9)])
            fg.limb("strap1", m["strap"], arm, [(0, y, wz + .055, .045, .042), (0, y, wz + .053, .062, .057), (0, y, wz - .005, .060, .055), (0, y, wz - .007, .04, .04)], [("farm" + tag, -9)])
    # head
    h = head
    fg.limb("neckskin", m["skin"], arm, [(-.01, 0, h - .16, .075, .080), (.0, 0, h - .04, .064, .068), (.010, 0, h + .06, .060, .064)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.108, 0, h - .018, .022, .026), (.092, 0, h + .000, .052, .048), (.062, 0, h + .046, .090, .078), (.034, 0, h + .108, .122, .100), (.018, 0, h + .180, .134, .112),
                                     (.0, 0, h + .270, .138, .115), (0, 0, h + .36, .07, .06)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.142, -.014, h + .112), (.142, .014, h + .112), (.142, 0, h + .192)], [(.186, -.004, h + .112), (.186, .004, h + .112), (.166, 0, h + .150)]]), m["nose"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(34 * sd)
        p = Vector((.016 + .136 * math.cos(a), .114 * math.sin(a), h + .172))
        t = Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z")
        fg.put(f"white{sd}", im.ellipsoid((0, 0, 0), (.006, .030, .015), 16, 8), m["white"], arm, "head", t)
        fg.put(f"eye{sd}", im.ellipsoid((.006, -.008 * sd, .001), (.006, .010, .014), 14, 8), m["eye"], arm, "head", t)
        fg.put(f"brow{sd}", im.ellipsoid((0, 0, 0), (.010, .044, .010), 14, 8), m["eye"], arm, "head", Matrix.Translation(p + Vector((.006, 0, .027))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(18 * sd), 4, "X"))
        fg.put(f"ear{sd}", im.ellipsoid((-.030, .114 * sd, h + .140), (.028, .016, .044), 14, 8), m["ear"], arm, "head")
    fg.put("mouth", im.ellipsoid((.150, -.020, h + .066), (.012, .030, .005), 14, 6), m["eye"], arm, "head")
    t = Matrix.Translation((.030, -.136, h + .262)) @ Matrix.Rotation(math.radians(-6), 4, "Z") @ Matrix.Rotation(math.radians(24), 4, "Y")
    fg.put("temple", fg.lump((0, 0, 0), (.120, .030, .070), .25), m["temple"], arm, "head", t)
    fg.put("plug", fg.lump((.070, .004, .0), (.030, .024, .034), .3), m["rag"], arm, "head", t)
    fg.put("cap", im.ellipsoid((-.030, 0, h + .262), (.160, .142, .138), 30, 18), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.108, 0, h + .165), (.064, .104, .110), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r, bone="hair"):
        p, d = Vector(p) + Vector((0, 0, h)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .003], 10), m["spike"], arm, bone)
    for y in (-.070, 0, .070):                          # swept back, like quills
        spike((.070, y, .345), (-.030, y * .4, .100), .046)
        spike((-.005, y, .370), (-.090, y * .5, .085), .052)
        spike((-.090, y, .345), (-.130, y * .5, .060), .052)
        spike((-.140, y, .275), (-.150, y * .5, .010), .050)
        spike((-.150, y * .9, .195), (-.135, y * .4, -.040), .046)
        spike((-.130, y * .8, .110), (-.090, y * .4, -.080), .040)
        spike((.105, y, .325), (.055, y * .5, .062), .038)
        spike((.118, y * 1.1, .300), (.052, y * .5, -.030), .028, "head")
    return arm, rest, parent, D
