"""Pole Ferryman: lean, carved out of pale wood, barefoot on hands instead of feet, an ochre short cape, wide dark trousers, a dark red sash and a
bamboo pole that is longer than he is high. Rough model for posing.

The near hand is always the rear one on the pole, the far hand the front one. Where they are on it is what he says next: both at the rear end, a long
thrust; both at the middle, a low sweep. The pole is exact and laid on afterwards (exact in art/redraw/ferryman.json); it bends like bamboo.

What his poses know besides the usual (rig.DEFAULT); clips_ferryman.pose() works most of it out:
  qx qy qz qa qw   the pole: where the near fist has it, the way it points (angle, towards the viewer)
  gn gf            how far from its rear end the near and the far fist are
  qb qc            how much it is bent before the far fist and behind the near one, in degrees: up is plus
  grab             1: the near hand is a fist round the pole, 0: it is open
  nfw ffw          a foot points somewhere else than the hips do
  nfc ffc          the fingers of a foot are curled, in degrees
  hb               the lock behind his ear swings back, in degrees
  c<k><i>x y z     the points of the cape, s<k><i>x y z those of the two ends of the sash
"""
import math

import bpy  # noqa: F401
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

HIP, S0, S1, CH, NK = 1.30, .11, .16, .34, .155
CHEST, SH_UP = HIP + S0 + S1, .275
SH, NECK, HEAD = CHEST + SH_UP, CHEST + CH, CHEST + CH + NK
ANKLE = .16
LONG = 3.4                                              # of the pole
THICK = .034                                            # half of it
NODES = (.02, .40, .86, 1.36, 1.88, 2.40, 2.90, 3.37)   # where the bamboo has its rings
PARTS = 10                                              # bones along the pole
SLEEVE = 1.0
AWAY = Matrix.Translation((40, 0, 0))
MORE = dict(qx=.2, qy=-.3, qz=1.2, qa=18, qw=0, gn=.85, gf=1.75, qb=0, qc=0, grab=1, nfw=0, ffw=0, nfc=0, ffc=0, hb=0)
KNUCKLE = (.125, .066)                                  # of a foot: ahead of the ankle, over the ground
BACK = .135                                             # its thumb behind the ankle

# the cape: angle round the neck (0 forward, 90 the far side), how long it hangs from the shoulder
CAPE = [(9, .40), (34, .46), (62, .48), (90, .48), (118, .52), (146, .58), (180, .61), (214, .58), (242, .52), (270, .48), (298, .48), (326, .47), (351, .42)]
ROWS = 5                                                # points on a strand: at the neck, on the shoulder, and three that hang
FREE = 2
# the two ends of the sash: where they begin, seen from the hips, how long, how wide above and below
SASH = [((.150, -.075, .045), .86, .058, .092), ((.160, -.005, .045), .60, .048, .074)]
LINKS = 6


def ridge(a):
    """Where the cape goes over the shoulder, at that angle."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return Vector((.155 * c - .012, .232 * s, SH + .040 - .030 * abs(c)))


def strand(k):
    a, long = CAPE[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    top = Vector((.082 * c - .006, .088 * s, NECK + .012))
    at, out = ridge(a), Vector((c * .52, s * .46, -1)).normalized()
    return [top, at] + [at + out * long * i / (ROWS - 2) for i in range(1, ROWS - 1)]


def tail(k):
    p, long, *_ = SASH[k]
    return [Vector((p[0] + .02 * i / (LINKS - 1), p[1], HIP + p[2] - long * i / (LINKS - 1))) for i in range(LINKS)]


def way(a, w):
    a, w = math.radians(a), math.radians(w)
    return Vector((math.cos(a) * math.cos(w), -math.sin(w), math.sin(a) * math.cos(w)))


# ------------------------------------------------------------------ bones
def pole_at(P, s):
    """Where the pole is, s from its rear end, and the way it goes there."""
    u, at = way(P["qa"], P["qw"]), Vector((P["qx"], P["qy"], P["qz"]))
    lo, hi = min(P["gn"], P["gf"]), max(P["gn"], P["gf"])
    if lo <= s <= hi:
        return at + u * (s - P["gn"]), u
    bend, from_, long, sign = (P["qb"], hi, LONG - hi, 1) if s > hi else (P["qc"], lo, lo, -1)
    p, n = at + u * (from_ - P["gn"]), 24
    d = abs(s - from_) / n
    for i in range(n):
        t = (i + .5) * d / max(long, 1e-6)
        v = way(P["qa"] + sign * bend * (2 * t - t * t), P["qw"])
        p = p + v * d * sign
    t = abs(s - from_) / max(long, 1e-6)
    return p, way(P["qa"] + sign * bend * (2 * t - t * t), P["qw"])


def _side(u):
    return Vector((0, 1 if u.x >= 0 else -1, 0))


def _piece(i):
    def place(P, D, T):
        p, u = pole_at(P, LONG * i / (PARTS - 1))
        return rig.frame(p, u, _side(u))
    return place


def _fist(tag):
    """A fist: y along the pole, z away from the arm."""
    def place(P, D, T):
        if tag == "N" and P["grab"] < .5:
            return AWAY @ REST["fistN"]
        h = T["hand" + tag]
        fd, d = h.col[1].xyz, way(P["qa"], P["qw"])
        z = fd - d * fd.dot(d)
        z = z.normalized() if z.length > .15 else (h.col[2].xyz - d * h.col[2].xyz.dot(d)).normalized()
        x = d.cross(z)
        m = Matrix((x, d, z)).transposed().to_4x4()
        m.translation = h.translation + fd * D["hand"] * .6
        return m
    return place


def _open(P, D, T):
    return T["handN"] if P["grab"] < .5 else AWAY @ T["handN"]


def _lock(P, D, T):
    h = T["head"]
    return rig.frame(h @ Vector((0, .13, 0)), Matrix.Rotation(math.radians(-P.get("hb", 0)), 3, h.col[0].xyz) @ h.col[1].xyz, h.col[0].xyz)


def _foot(tag):
    a, turn = ("nfa", "nfw") if tag == "N" else ("ffa", "ffw")

    def place(P, D, T):
        w, f = math.radians(P["hyaw"] * .7 + P[turn]), math.radians(P[a])
        return rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(w), -math.cos(f) * math.sin(w), -math.sin(f)), (math.sin(w), math.cos(w), 0))
    return place


def _toes(tag):
    """The fingers of a foot stay flat on the ground while the wrist lifts off it."""
    a, c = ("nfa", "nfc") if tag == "N" else ("ffa", "ffc")

    def place(P, D, T):
        f = T["foot" + tag]
        p = f @ Vector((0, KNUCKLE[0], ANKLE - KNUCKLE[1]))
        lift = min(max(P[a], 0), 80) - P[c]
        x = f.col[0].xyz
        d = Matrix.Rotation(math.radians(lift), 3, x) @ f.col[1].xyz
        e = Matrix.Rotation(math.radians(-lift), 3, x) @ f.col[1].xyz
        d = d if (d.z > e.z) == (lift > 0) else e
        return rig.frame(p, d, x)
    return place


def _moved(name, rest, on):
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else T[on] @ REST[on].inverted() @ rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


def _ribbon(k, i):
    """The sash is drawn flat: whichever way it goes, its broad side looks at us."""
    a, b = tail(k)[i], tail(k)[i + 1]

    def place(P, D, T):
        n = [f"s{k}{j}" for j in (i, i + 1)]
        if n[0] + "x" not in P:
            return T["hips"] @ REST["hips"].inverted() @ REST[f"s{k}{i}"]
        p, q = (Vector((P[m + "x"], P[m + "y"], P[m + "z"])) for m in n)
        return rig.frame(p, q - p, (0, 1, 0))
    return place


D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=ANKLE, tails=(), spine0=S0, spine=S1, chest=CH, neck=NK, head=.28, sh_w=.185, sh_up=SH_UP, uarm=.43, farm=.40, hand=.12,
         hip_w=.105, thigh=.575, shin=.565, foot=.26, blade=LONG)
POLE = ("pole", "dim", "rings", "hole")
D.update(apart=POLE, exact=POLE, free=("qb", "qc"))
D["more"] = dict(footN=_foot("N"), footF=_foot("F"), toesN=_toes("N"), toesF=_toes("F"), fistN=_fist("N"), fistF=_fist("F"), openN=_open, lock=_lock)
D["lay"] = dict(footN=lambda T: T["footN"], footF=lambda T: T["footF"], lock=lambda T: _lock({}, None, T))
for _t in "NF":
    D["lay"]["toes" + _t] = lambda T, _t=_t: rig.frame(T["foot" + _t] @ Vector((0, KNUCKLE[0], ANKLE - KNUCKLE[1])), (1, 0, 0), (0, 1, 0))
for _i in range(PARTS):
    D["more"][f"p{_i}"] = _piece(_i)
    D["lay"][f"p{_i}"] = lambda T, _i=_i: rig.frame((LONG * _i / (PARTS - 1), 0, 0), (1, 0, 0), (0, 1, 0))
for _k in range(len(CAPE)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k:x}{_i}"] = _moved(f"c{_k:x}{_i}", _p, "chest")
for _k in range(len(SASH)):
    for _i in range(LINKS - 1):
        D["more"][f"s{_k}{_i}"] = _ribbon(_k, _i)
        D["lay"][f"s{_k}{_i}"] = lambda T, _k=_k, _i=_i: rig.frame(tail(_k)[_i], tail(_k)[_i + 1] - tail(_k)[_i], (0, 1, 0))
D["points"] = dict(tip=(f"p{PARTS - 1}", 0, 0, 0), butt=("p0", 0, 0, 0), gripN=("fistN", 0, 0, 0), gripF=("fistF", 0, 0, 0), knot=("hips", .165, .045, -.05))
REST = rig.rest_frames(D)

C = dict(wood=("#d8c5b0", "#94887a"), joint=("#94887a", "#5f574e"), face=("#dbc8b4", "#a08f7e"), black=("#2b292b", "#1d1b1d"), metal=("#3d3a3d", "#262427"), hair=("#444044", "#29272b"), cape=("#b98d57", "#8a663d"),
         cloth=("#45414e", "#26242b"), sash=("#79464b", "#4f2e34"), moss=("#76703c", "#4c4a2b"), eye=("#e3b83f", "#e3b83f"), line=("#17130F", "#17130F"),
         pole=("#968759", "#5d5739"), dim=("#5d5739", "#5d5739"), rings=("#a3945f", "#6a6340"), hole=("#2a2720", "#2a2720"))


# ------------------------------------------------------------------ the pole
def bamboo(m, arm, rest):
    """Its own bones lie on the x axis of the straight figure."""
    def bend(ob):
        w = {f"p{i}": [0.0] * len(ob.data.vertices) for i in range(PARTS)}
        for v in ob.data.vertices:
            u = min(max(v.co.x / LONG * (PARTS - 1), 0), PARTS - 1 - 1e-6)
            i = int(u)
            w[f"p{i}"][v.index], w[f"p{i + 1}"][v.index] = 1 - u + i, u - i
        return rig.bind(ob, arm, w)

    def rod(name, mat, sections, n=14):
        return bend(im.mesh_object(name, *im.loft([[(x, r * math.cos(t), r * math.sin(t)) for t in (math.tau * j / n for j in range(n))] for x, r in sections]), mat))
    rod("pole", m["pole"], [(LONG * i / 36, THICK) for i in range(37)])
    v, f = [], []
    for i in range(37):
        v += [(LONG * i / 36, 0, -THICK), (LONG * i / 36, 0, -THICK * .25)]
    bend(im.mesh_object("dim", v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(36)], m["dim"]))
    rings = []
    for x in NODES:
        rings.append(im.loft([[(x + dx, r * math.cos(t), r * math.sin(t)) for t in (math.tau * j / 14 for j in range(14))] for dx, r in ((-.014, THICK + .001), (-.006, THICK + .006), (.006, THICK + .006), (.014, THICK + .001))]))
    v, f = [], []
    for a, b in rings:
        f += [tuple(q + len(v) for q in face) for face in b]
        v += a
    bend(im.mesh_object("rings", v, f, m["rings"]))
    bend(im.mesh_object("hole", [(LONG - .010 + .010 * math.cos(t), -.002, .024 * math.sin(t)) for t in (math.tau * j / 14 for j in range(14))], [tuple(range(14))], m["hole"]))


# ------------------------------------------------------------------ hands and feet
def hands(m, arm, rest):
    def put(name, geo, mat, bone):
        fg.put(name, geo, mat, arm, bone, rest[bone])
    for tag, F in (("N", ""), ("F", "F")):
        mat, fin = m["wood" + F], m["finger" + F]
        put("palm" + tag, fg.lump((0, 0, -.032), (.112, .165, .110), .55), mat, "fist" + tag)
        for i in range(4):                               # each one goes round the pole
            y, r = -.062 + .041 * i, .0225
            pts = [(-.052, y, -.034), (-.064, y, .015), (-.044, y, .056), (.0, y, .070), (.044, y, .056), (.063, y, .012), (.048, y, -.026)]
            put(f"finger{i}{tag}", im.sweep([Vector(p) for p in pts], [r] * 7, 8), fin, "fist" + tag)
        s = 1 if tag == "N" else -1
        put("thumb" + tag, im.sweep([Vector((-.045 * s, .050, -.055)), Vector((-.066 * s, .092, -.015)), Vector((-.045 * s, .110, .030))], [.028, .025, .019], 8), fin, "fist" + tag)
    o = lambda *p: Vector(p)
    put("openpalm", fg.lump((0, .070, 0), (.070, .150, .125), .55), m["wood"], "openN")
    for i, long in enumerate((.125, .140, .130, .105)):
        z = .048 - .032 * i
        pts = [o(0, .130, z), o(-.006, .130 + long * .45, z * 1.06), o(-.026, .130 + long * .80, z * 1.06), o(-.052, .130 + long * .98, z)]
        put(f"open{i}", im.sweep(pts, [.021, .021, .019, .013], 8), m["finger"], "openN")
    put("openthumb", im.sweep([o(-.010, .035, .055), o(-.022, .085, .088), o(-.040, .135, .086)], [.026, .024, .016], 8), m["finger"], "openN")


def feet(m, arm):
    """Hands of carved wood, on their finger tips and on the heel of the hand."""
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y, az = sd * D["hip_w"], ANKLE
        w, fin, foot, toes = m["footwood" + F], m["fingertip" + F], "foot" + tag, "toes" + tag
        fg.put("anklejoint" + tag, im.ellipsoid((0, y, az), (.052, .050, .040), 20, 12), m["black"], arm, foot)
        back = [[(x + 0, y + b * math.cos(t), zc + h * math.sin(t)) for t in (math.tau * j / 20 for j in range(20))]
                for x, zc, h, b in ((-.060, .062, .034, .046), (-.040, .072, .056, .062), (.0, .076, .066, .070), (.050, .072, .052, .082), (.100, .064, .036, .090), (.130, .060, .024, .086))]
        fg.put("footback" + tag, im.loft(back), w, arm, foot)
        for i in range(4):
            u = (i - 1.5) / 1.5
            long = (.115, .140, .138, .118)[i]
            r = Vector((KNUCKLE[0] - .012, y + u * .066, .062))
            j, e = r + Vector((long * .42, u * .012, .016)), r + Vector((long, u * .028, -.060))
            geo = []
            for c, wide, high, tilt in ((r, .0225, .026, .0), (j, .0235, .028, .012), (e + Vector((-.012, 0, .024)), .0225, .026, .020), (e, .0205, .003, .0)):
                geo.append([(c.x + tilt * math.sin(t), c.y + wide * math.copysign(abs(math.cos(t)) ** .6, math.cos(t)), max(c.z + high * math.copysign(abs(math.sin(t)) ** .6, math.sin(t)), .002)) for t in (math.tau * q / 16 for q in range(16))])
            fg.put(f"toe{i}{tag}", im.loft(geo), fin, arm, toes)
        s = -sd                                               # the thumb: behind, to the inner side
        pts = [Vector((-.030, y + s * .030, .070)), Vector((-.080, y + s * .058, .058)), Vector((-.128, y + s * .072, .022))]
        fg.put("bigtoe" + tag, im.sweep(pts, [.034, .031, .021], 10), fin, arm, foot)


# ------------------------------------------------------------------ cloth
def cape(m, arm):
    n, fine, down = len(CAPE) - 1, 4, 18
    rest = [strand(k) for k in range(n + 1)]
    names = [f"c{k:x}{i}" for k in range(n + 1) for i in range(ROWS)]
    co, w = [], {b: [] for b in names}
    for j in range(down + 1):
        x = j / down * (ROWS - 1)
        i = min(int(x), ROWS - 2)
        t = x - i
        W = [0.0] * ROWS
        for q, at in (((-t + 2 * t * t - t ** 3) / 2, i - 1), ((2 - 5 * t * t + 3 * t ** 3) / 2, i), ((t + 4 * t * t - 3 * t ** 3) / 2, i + 1), ((-t * t + t ** 3) / 2, i + 2)):
            W[min(max(at, 0), ROWS - 1)] += q
        for a in range(n * fine + 1):
            k = min(a // fine, n - 1)
            u = a / fine - k
            co.append(sum((rest[kk][q] * (uu * W[q]) for kk, uu in ((k, 1 - u), (k + 1, u)) for q in range(ROWS)), Vector((0, 0, 0))))
            row = {f"c{kk:x}{q}": max(uu * W[q], 0) for kk, uu in ((k, 1 - u), (k + 1, u)) for q in range(ROWS)}
            s = sum(row.values())
            for b in names:
                w[b].append(row.get(b, 0) / s)
    c = n * fine + 1
    ob = im.mesh_object("cape", co, [(j * c + a, j * c + a + 1, (j + 1) * c + a + 1, (j + 1) * c + a) for j in range(down) for a in range(c - 1)], m["cape"])
    ob.data.materials.append(m["inside"])
    f = ob.data.polygons[c * 8 + c // 2]
    if f.normal.x > 0:                                     # the outside of its back looks backwards
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .016, -1, 1, 0, True


def sash(m, arm):
    """Two flat ends, torn to a point."""
    for k, (_, long, w0, w1) in enumerate(SASH):
        n, pts = 24, tail(k)
        end = .10 + .03 * k                                  # how slanting it is cut off
        v, w = [], {f"s{k}{i}": [] for i in range(LINKS - 1)}
        for j in range(n + 1):
            u = j / n
            for side in (-1, 0, 1):
                s = u * long + (end * side * (.6 if k else -.6) if j == n else 0) * 1.0
                half = w0 + (w1 - w0) * u ** .7
                q = s / long
                v.append((pts[0].x + .02 * q + half * side, pts[0].y, pts[0].z - s))
                x = min(max(q * (LINKS - 1) - .5, 0), LINKS - 2 - 1e-6)
                i = int(x)
                for b in range(LINKS - 1):
                    w[f"s{k}{b}"].append((1 - x + i) if b == i else (x - i) if b == i + 1 else 0.0)
        ob = im.mesh_object(f"sash{k}", v, [(3 * j + a, 3 * j + a + 1, 3 * j + a + 4, 3 * j + a + 3) for j in range(n) for a in range(2)], m["sash" if k == 0 else "sashB"])
        rig.bind(ob, arm, w)
        sol = ob.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness, sol.offset = .014, 0


def build():
    m = fg.colours("f_", C, far=("wood", "cloth", "joint"))
    for k, like in dict(finger="wood", fingerF="wood", ear="face", nose="face", bun="hair", tie="metal", sashB="sash", belt="sash", knot="sash", collar="cape", collarB="cape", bow="cape", footwood="wood", footwoodF="wood", fingertip="wood", fingertipF="wood", rib="wood", belly="wood").items():
        m[k] = im.ink_material("f_" + k, *(("#dcc7ae", "#94887a") if k.startswith("finger") else C[like]), part="f_" + k)      # fit.py tells the hands from the arms by it
    m["inside"] = im.ink_material("f_inside", "#242225", "#1a181b", part="f_inside")
    arm, rest, parent = rig.build_armature("FerrymanRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, h, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    bamboo(m, arm, rest)
    hands(m, arm, rest)
    feet(m, arm)
    # legs: very wide trousers that end above the bare shin
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        rows = [(0, y * .55, hz + .10, .118, .095), (0, y * .9, hz + .0, .158, .135), (0, y * 1.05, hz - .16, .182, .160), (0, y * 1.1, hz - .34, .186, .165), (.004, y * 1.1, kz + .06, .192, .170),
                (.0, y * 1.1, kz - .08, .206, .182), (-.008, y * 1.1, kz - .20, .222, .195), (-.012, y * 1.1, kz - .31, .232, .202)]
        joints = [("thigh" + tag, kz), ("shin" + tag, -9)]
        fg.limb("trouser" + tag, m["cloth" + F], arm, rows + [(-.012, y * 1.1, kz - .318, .216, .186), (-.012, y * 1.1, kz - .300, .19, .16)], joints, .11, 36)
        fg.limb("hollow" + tag, m["inside"], arm, [(-.012, y * 1.1, kz - .29, .215, .185), (-.012, y * 1.1, kz - .3165, .213, .183)], joints, .11, 36)
        if not F:
            spots = [[(-150, .0), (-146, .10), (-138, .07), (-131, .15), (-122, .09), (-113, .13), (-104, .06), (-95, .085), (-86, .03), (-74, .06), (-66, .0)], [(-60, .0), (-56, .05), (-47, .03), (-40, .08), (-31, .02), (-26, .0)]]
            for i, s in enumerate(spots):
                low = kz - .312
                poly = [(a, low + u) for a, u in s]
                v, f = [], []
                for a, z in poly:                          # a band of moss along the hem
                    t = math.radians(a)
                    r = lambda z: (.2325 + .010 * (low - z) / .11 + .005, .2025 + .007 * (low - z) / .11 + .005)
                    for zz in (low, (low + z) / 2, z):
                        v.append((-.012 + r(zz)[0] * math.cos(t), y * 1.1 + r(zz)[1] * math.sin(t), zz))
                n = len(poly)
                f = [(3 * i_ + b, 3 * i_ + 3 + b, 3 * i_ + 4 + b, 3 * i_ + 1 + b) for i_ in range(n - 1) for b in range(2)]
                ob = im.mesh_object(f"moss{i}", v, f, m["moss"])
                if ob.data.polygons[len(f) // 2].normal.y > 0:
                    ob.data.flip_normals()
                rig.bind(ob, arm, rig.chain_weights(ob, joints, .11))
        fg.limb("shinwood" + tag, m["wood" + F], arm, [(0, y, kz - .10, .062, .058), (.0, y, kz - .24, .058, .054), (0, y, az + .20, .043, .041), (0, y, az + .115, .040, .038), (0, y, az + .10, .058, .056), (0, y, az + .055, .070, .066), (0, y, az + .012, .056, .054), (0, y, az + .008, .03, .03)],
                [("shin" + tag, -9)], n=24)
    fg.put("seat", fg.lump((-.01, 0, hz - .01), (.300, .370, .270), .8), m["cloth"], arm, "hips")
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .135, .122, .152), (hz + .080, .134, .166), (hz + .015, .148, .184)], n=40, thick=.022)
    fg.put("knot", fg.lump((.150, -.060, hz + .055), (.060, .085, .075), .7), m["knot"], arm, "hips")
    sash(m, arm)
    # the body: a carved chest and belly, one joint between them
    fg.limb("rib", m["rib"], arm, [(0, 0, chest - .01, .100, .128), (.004, 0, chest + .06, .118, .150), (.006, 0, chest + .18, .122, .165), (0, 0, sh - .01, .098, .150), (0, 0, neck - .01, .062, .070)], [("chest", -9)], n=36)
    fg.limb("belly", m["belly"], arm, [(0, 0, hz + .04, .100, .126), (0, 0, hz + .16, .092, .116), (0, 0, chest - .015, .094, .120)], [("chest", chest), ("spine", hz + S0), ("hips", 0)], .05, 36)
    cape(m, arm)
    # the rolled collar, and the bow that closes it
    for i, (z, r0, r1, t) in enumerate(((neck + .010, .108, .118, .034), (neck + .052, .088, .092, .028))):
        fg.put(f"collar{i}", im.sweep([Vector((r0 * math.cos(a) - .010, r1 * math.sin(a), z - .030 * math.cos(a) - .008)) for a in (math.radians(4 + 352 * j / 26) for j in range(27))], [t] * 27, 12), m["collar" if i == 0 else "collarB"], arm, "chest")
    fg.put("bow", fg.lump((.115, 0, neck - .040), (.050, .054, .050), .7), m["bow"], arm, "chest")
    for sd in (-1, 1):
        fg.put(f"loop{sd}", im.sweep([Vector((.116, sd * .02, neck - .040)), Vector((.126, sd * .062, neck - .026)), Vector((.118, sd * .092, neck - .046))], [.018, .028, .017], 8), m["bow"], arm, "chest")
        fg.put(f"end{sd}", im.sweep([Vector((.120, sd * .012, neck - .055)), Vector((.142, sd * .028, neck - .100)), Vector((.150, sd * .036, neck - .135))], [.014, .017, .010], 8), m["bow"], arm, "chest")
    # arms
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y, ez, wz = sd * D["sh_w"], q["e" + tag], q["w" + tag]
        fg.limb("upper" + tag, m["joint" + F], arm, [(0, y * .8, sh + .03, .050, .046), (0, y, sh - .02, .058, .054), (0, y, ez + .10, .046, .044), (0, y, ez + .05, .040, .038)], [("uarm" + tag, -9)], n=22)
        fg.put("elbow" + tag, im.ellipsoid((0, y, ez + .005), (.056, .054, .056), 20, 14), m["joint" + F], arm, "farm" + tag)
        fg.limb("fore" + tag, m["wood" + F], arm, [(0, y, ez - .02, .045, .043), (.002, y, ez - .05, .061, .057), (.002, y, ez - .14, .056, .052), (0, y, wz + .10, .040, .038), (0, y, wz + .02, .036, .035), (0, y, wz - .01, .036, .035)], [("farm" + tag, -9)], n=22)
    # head
    k = .70
    S = lambda *p: (p[0] * k, p[1] * k, h + p[2] * k)
    ring = lambda x, y, z, a, b: (x * k, y * k, h + z * k, a * k, b * k)
    fg.limb("neckwood", m["wood"], arm, [(-.010, 0, neck - .04, .056, .058), (-.004, 0, neck + .04, .049, .050), (.006, 0, h + .05, .047, .049)], [("neck", -9)], n=24)
    fg.limb("facewood", m["face"], arm, [ring(.118, 0, -.030, .020, .026), ring(.098, 0, -.012, .050, .050), ring(.062, 0, .040, .092, .080), ring(.034, 0, .108, .122, .100), ring(.018, 0, .180, .136, .112), ring(.0, 0, .270, .140, .115), ring(0, 0, .36, .07, .06)], [("head", -9)], n=36)
    at = lambda *p: Vector(S(*p))
    big = lambda geo: ([S(*p) for p in geo[0]], geo[1])
    head = lambda name, geo, mat, t=None: fg.put(name, geo, mat, arm, "head", t)
    head("nose", big(im.loft([[(.142, -.014, .108), (.142, .014, .108), (.142, 0, .196)], [(.192, -.004, .108), (.192, .004, .108), (.166, 0, .156)]])), m["nose"])
    for sd in (-1, 1):
        a = math.radians(34 * sd)
        p = at(.016 + .136 * math.cos(a), .114 * math.sin(a), .176)
        t = Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z")
        head(f"white{sd}", im.ellipsoid((0, 0, 0), (.006, .026, .0125), 16, 8), m["line"], t)
        head(f"eye{sd}", im.ellipsoid((.004, 0, -.002), (.005, .017, .0085), 14, 8), m["eye"], t)
        head(f"brow{sd}", im.ellipsoid((0, 0, 0), (.007, .030, .006), 14, 8), m["line"], Matrix.Translation(p + Vector((.005, 0, .024))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(20 * sd), 4, "X"))
        head(f"ear{sd}", im.ellipsoid(S(-.034, .116 * sd, .128), (.022, .013, .034), 14, 8), m["ear"])
    head("mouth", im.ellipsoid(S(.146, -.034, .058), (.012, .020, .0035), 14, 6), m["line"])
    head("jaw", fg.lump(S(.028, -.074, .046), (.075, .050, .090), .7), m["metal"], fg.turn(y=-10, at=S(.028, -.074, .046)))        # half of it is metal: the near side, and all of it from below
    head("chinplate", fg.lump(S(.062, 0, -.018), (.105, .098, .034), .8), m["metal"], fg.turn(y=16, at=S(.062, 0, -.018)))
    head("cap", im.ellipsoid(S(-.034, 0, .238), (.158 * k, .140 * k, .150 * k), 30, 18), m["hair"])
    head("nape", im.ellipsoid(S(-.100, 0, .135), (.078 * k, .106 * k, .128 * k), 20, 12), m["hair"])
    head("tie", im.ellipsoid(S(-.186, 0, .275), (.022, .030, .030), 14, 10), m["tie"])
    head("bun", fg.lump(S(-.256, 0, .298), (.092, .092, .086), .75), m["bun"], fg.turn(y=-24, at=S(-.256, 0, .298)))

    def wisp(p, d, r, bone="lock"):
        p, d = at(*p), Vector(d) * k
        fg.put("wisp", im.sweep([p - d * .15, p + d * .2, p + d * .55, p + d], [r * k, r * k, r * k * .7, .002], 8), m["bun"], arm, bone)
    wisp((-.110, -.070, .050), (-.045, -.01, -.150), .024)
    wisp((.105, -.052, .330), (.050, -.012, -.150), .017, "head")
    wisp((.110, .035, .320), (.066, .010, -.090), .015, "head")
    return arm, rest, parent, D
