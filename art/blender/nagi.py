"""Nagi, who keeps the bar on the train: tall, upright, very long blue hair, black waistcoat over a white shirt, long white gloves, high black boots. Rough figure for posing.

Measured from her picture: 2.5 cells high with her heels, drawn facing right; the game turns her round. The NEAR hand rests on her hip, the FAR hand carries
a small round tray. The tray is exact and always level: it has a place of its own in the pose (tx, tz), the far hand goes under it, and fit.py lays it on
again over the finished drawings. The glasses are in no drawing at all. The game puts them on the tray (points glass0, glass1, glass2) and into the
fingers of her near hand (point pinch).

Everything loose is moved by clips_nagi.py, which works out where it lags behind and writes it into the pose: the long hair hangs on strands round the back of
her head, and one lock in front of each ear. Here they only become bones. Lengths of the poses are cells.
"""
import math

import bpy
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

HIP, S0, S1, CH, NK = 1.40, .12, .20, .36, .11
CHEST, SHUP = HIP + S0 + S1, .285
SH, NECK, HEAD = CHEST + SHUP, CHEST + CH, CHEST + CH + NK
ANKLE = .288                                              # over the floor, on her heels
# the long hair: angle round the head where a strand begins (0 forward, 180 back, -90 at the viewer), its length from there
STRANDS = [-104, -124, -143, -162, -180, -198, -217, -236, -256]
ROWS = 8
CROWN, TIP = 2.430, 1.285                                 # where the strands begin and where they end, when she stands
LOCK = 4                                                  # points of the lock in front of an ear
FINGERS = [(.032, .096, .142), (.010, .103, .158), (-.012, .100, .148), (-.032, .090, .118)]      # index to little: beside the middle, where it begins, how long
JOINT = (.43, .32, .25)                                   # shares of a finger
BEND = (55, 75, 50)                                       # degrees its joints turn when it is closed
TRAY = .194                                               # half its width
UNDER = (-.139, -.076)                                    # from the middle of the tray's upper face to the wrist that carries it


# ------------------------------------------------------------------ the body: height, middle, half depth, half width
BODY = [(1.560, .014, .106, .134), (1.600, .018, .096, .120), (1.640, .022, .088, .106), (1.690, .024, .086, .100), (1.740, .026, .098, .112), (1.800, .030, .120, .134), (1.860, .036, .141, .152),
        (1.905, .036, .144, .160), (1.950, .024, .128, .164), (2.005, .006, .104, .162), (2.050, -.002, .080, .128), (2.085, -.004, .056, .074)]
SKIRT = [(1.608, .012, .106, .130), (1.590, .012, .111, .136), (1.540, .008, .130, .154), (1.470, .000, .156, .174), (1.400, -.006, .168, .184), (1.330, -.002, .165, .181), (1.250, .006, .156, .172), (1.197, .010, .150, .164)]


def at(table, z):
    """A row of one of these tables at any height, along a smooth curve."""
    t = table if table[0][0] < table[-1][0] else table[::-1]
    k = min(max(sum(z >= r[0] for r in t) - 1, 0), len(t) - 2)
    p0, p1, p2, p3 = t[max(k - 1, 0)], t[k], t[k + 1], t[min(k + 2, len(t) - 1)]
    u = min(max((z - p1[0]) / (p2[0] - p1[0]), 0), 1)
    out = []
    for a, b, c, d in zip(p0[1:], p1[1:], p2[1:], p3[1:]):
        out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out


def on(table, a, z, out=0.0):
    m, rx, ry = at(table, z)
    a = math.radians(a)
    return Vector((m + (rx + out) * math.cos(a), (ry + out) * math.sin(a), z))


def bones_of(z):
    """Which bones carry the body at a height."""
    s = lambda v, c, w: min(max((v - c + w) / (2 * w), 0), 1)
    s = (lambda f: lambda v, c, w: f(v, c, w) ** 2 * (3 - 2 * f(v, c, w)))(s)
    up = s(z, CHEST - .01, .07)
    low = s(z, HIP + S0 + .03, .06)
    return dict(chest=up, spine=(1 - up) * low, hips=(1 - up) * (1 - low))


# ------------------------------------------------------------------ bones for what hangs loose
def around(a):
    return Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))


#       how far the hair is behind the middle of her head: at the back, and at its two edges; and half its width
FALL = [(.135, .030, .115), (.198, .030, .142), (.232, .045, .140), (.262, .060, .150), (.312, .070, .165), (.372, .085, .182), (.418, .108, .196), (.434, .128, .200)]


def spread(i):
    """The hair at row i, seen from the middle of the head: half depth, half width, how far behind."""
    k = min(int(i), ROWS - 2)
    b, e, w = (p + (q - p) * (i - k) for p, q in zip(FALL[k], FALL[k + 1]))
    a = (b - e) / (1 + math.cos(math.radians(STRANDS[0])))
    return a, w, b - a


def strand(k):
    r, out = around(STRANDS[k]), []
    for i in range(ROWS):
        a, b, back = spread(i)
        out.append(Vector((a * r.x - back, b * r.y, CROWN + (TIP - CROWN) * i / (ROWS - 1))))
    return out


def lock(tag):
    y, long = (-1, .074) if tag == "N" else (1, .052)          # the far one ends at her chin, so that it never looks like something on her chin
    return [Vector((.034 + .003 * i - (.012 if y > 0 else 0), y * (.106 - .004 * i), 2.330 - long * i)) for i in range(LOCK)]


def _moved(name, rest):
    def place(P, D, T):
        p = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else rest
        return Matrix.Translation(p - rest) @ REST[name]
    return place


def _palm(tag):
    """A hand by itself. nba: which way the fingers point (0 forward, 90 up), nby: turned towards the viewer, nbr: how far the palm is turned from facing the body
    (near) or facing up (far)."""
    q = "n" if tag == "N" else "f"

    def place(P, D, T):
        a, y, r = (math.radians(P.get(q + k, 0)) for k in ("ba", "by", "br"))
        d = Vector((math.cos(a) * math.cos(y), -math.sin(y), math.sin(a) * math.cos(y)))
        n = Vector((0, 1, 0)) if tag == "N" else Vector((0, 0, 1))
        n = (n - d * n.dot(d)).normalized()
        n = Matrix.Rotation(r, 3, d) @ n
        return rig.frame(T["hand" + tag].translation, d, n.cross(d))
    return place


def fingers(W, P, tag):
    """Frames of all the links of a hand. n0 to n3 (far hand: f0 to f3): how far each finger is closed, from the index on, 1 a fist, below 0 bent back.
    nfan: how far they spread, in degrees. n4: the thumb."""
    q, sd = ("n", -1) if tag == "N" else ("f", 1)
    side, along, palm = W.col[0].xyz * sd, W.col[1].xyz, -W.col[2].xyz
    out = {}
    turned = lambda v, axis, deg: Matrix.Rotation(math.radians(deg), 3, axis) @ v
    for i, (o, start, long) in enumerate(FINGERS):
        a = P.get(q + "fan", 6) * (1.5 - i) / 1.5
        d = (along * math.cos(math.radians(a)) + side * math.sin(math.radians(a))).normalized()
        s = (side - d * d.dot(side)).normalized()
        p = W.translation + side * o + along * start
        sign = 1 if turned(d, s, 5).dot(palm) > d.dot(palm) else -1
        for j in range(3):
            d = turned(d, s, sign * BEND[j] * P.get(f"{q}{i}", .2))
            out[f"{q}{i}{j}"] = rig.frame(p, d, s)
            p = p + d * long * JOINT[j]
    c = P.get(q + "4", .3)
    d = (along * (.75 + .2 * c) + side * (.75 - .75 * c) + palm * (.15 + .75 * c)).normalized()
    p = W.translation + side * .026 + along * .032
    for j, l in enumerate((.056, .050)):
        s = (side - d * d.dot(side)).normalized()
        out[f"{q}4{j}"] = rig.frame(p, d, s)
        p = p + d * l
        d = (d + along * .25 + palm * .25 * c - side * .3 * c).normalized()
    return out


def _finger(name, tag):
    return lambda P, D, T: fingers(T["palm" + tag], P, tag)[name]


def _face(name, on_):
    """Eyes and mouth are drawn several times; the one that is not wanted waits outside the picture."""
    def place(P, D, T):
        return Matrix.Translation((0 if on_(P) else 40, 0, 0)) @ T["head"] @ REST["head"].inverted() @ REST[name]
    return place


def _tray(P, D, T):
    return rig.frame((P.get("tx", .576), P.get("ty", -.02), P.get("tz", 1.912)), (1, 0, 0), (0, 1, 0))


def _foot(tag):
    """The feet point nearly to the side the picture shows them from. nt, ft: how far they are turned to the viewer."""
    def place(P, D, T):
        a, t = ("nfa", "nt") if tag == "N" else ("ffa", "ft")
        f, y = math.radians(P[a]), math.radians(P.get(t, 8))
        return rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    return place


EXACT = ("tray", "rim")
D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=ANKLE, tails=(), tail_seg=.12, spine0=S0, spine=S1, chest=CH, neck=NK, head=.32, sh_w=.156, sh_up=SHUP, uarm=.350, farm=.315, hand=.08,
         hip_w=.070, thigh=.525, shin=.567, foot=.22, armed="F", blade=TRAY, apart=EXACT, exact=EXACT)
D["more"] = dict(shoeN=_foot("N"), shoeF=_foot("F"), palmN=_palm("N"), palmF=_palm("F"), plate=_tray,
                 open=_face("open", lambda P: P.get("lid", 0) < .5), shut=_face("shut", lambda P: P.get("lid", 0) >= .5),
                 calm=_face("calm", lambda P: P.get("smile", 0) < .5), smile=_face("smile", lambda P: P.get("smile", 0) >= .5))
_dn = lambda p: rig.frame(p, (0, 0, -1), (0, 1, 0))
D["lay"] = dict(shoeN=lambda T: T["footN"].copy(), shoeF=lambda T: T["footF"].copy(), palmN=lambda T: T["handN"].copy(), palmF=lambda T: T["handF"].copy(), plate=lambda T: rig.frame((0, -2.0, 1), (1, 0, 0), (0, 1, 0)),
                **{k: (lambda T: T["head"].copy()) for k in ("open", "shut", "calm", "smile")})
for _k in range(len(STRANDS)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"h{_k}{_i}"] = _moved(f"h{_k}{_i}", _p)
        D["lay"][f"h{_k}{_i}"] = lambda T, _p=_p: _dn(_p)
for _t in "NF":
    for _i, _p in enumerate(lock(_t)):
        D["more"][f"l{_t}{_i}"] = _moved(f"l{_t}{_i}", _p)
        D["lay"][f"l{_t}{_i}"] = lambda T, _p=_p: _dn(_p)
    _q = "n" if _t == "N" else "f"
    STRAIGHT = {f"{_q}{i}": 0 for i in range(5)}
    for _n in fingers(Matrix.Identity(4), STRAIGHT, _t):
        D["more"][_n] = _finger(_n, _t)
        D["lay"][_n] = lambda T, _n=_n, _t=_t, _s=STRAIGHT: fingers(T["hand" + _t], _s, _t)[_n]
REST = rig.rest_frames(D)
# places the game may ask for: the ends of the tray, where the three glasses stand on it, between the fingertips of her near hand
D["points"] = dict(trayA=("plate", 0, -TRAY, 0), trayB=("plate", 0, TRAY, 0), glass0=("plate", 0, .104, 0), glass1=("plate", 0, .0, 0), glass2=("plate", 0, -.104, 0),
                   pinch=("n12", 0, FINGERS[1][2] * JOINT[2] * .72, 0), palm=("palmN", 0, .09, 0))

C = dict(hair=("#5FB6F6", "#215D94"), fringe=("#61B7F5", "#235F96"), lock=("#5DB4F4", "#1F5B92"), skin=("#FDE2D3", "#CFA596"), shirt=("#ECEAF0", "#A5A7BC"), vest=("#2A282B", "#161518"), skirt=("#252426", "#121113"),
         belt=("#1E1D1F", "#0E0D0F"), buckle=("#77767A", "#4B4A4E"), button=("#7D7C80", "#4F4E52"), tights=("#735E5D", "#4E4141"), boot=("#39383D", "#19181B"), glove=("#EFEBEA", "#ACA8AA"), band=("#3FA5EE", "#256FA6"),
         eye=("#17141A", "#17141A"), white=("#F6EDEB", "#F6EDEB"), iris=("#3C92C8", "#3C92C8"), lip=("#D98F86", "#D98F86"), tray=("#17171A", "#17171A"), rim=("#3A3A40", "#3A3A40"))


# ------------------------------------------------------------------ shapes
def spline(v, n=ROWS):
    """How much each point of a strand counts at height v (0 top, 1 end): a smooth curve that ends in the last point."""
    d = 2
    knots = [0] * d + [i / (n - d) for i in range(n - d + 1)] + [1] * d
    v = min(max(v, 0), 1 - 1e-9)
    N = [1.0 if knots[i] <= v < knots[i + 1] else 0.0 for i in range(len(knots) - 1)]
    for p in range(1, d + 1):
        N = [((v - knots[i]) / (knots[i + p] - knots[i]) * N[i] if knots[i + p] > knots[i] else 0) +
             ((knots[i + p + 1] - v) / (knots[i + p + 1] - knots[i + 1]) * N[i + 1] if knots[i + p + 1] > knots[i + 1] else 0) for i in range(len(N) - 1)]
    return N


NAMES = [f"h{k}{i}" for k in range(len(STRANDS)) for i in range(ROWS)]


def on_hair(s, v, out=0.0):
    """A place on the sheet of hair: s counts the strands, v goes down. -> point, {bone: weight}. Between the strands it is round."""
    n = len(STRANDS) - 1
    s = min(max(s, 0), n - 1e-6)
    k = int(s)
    u, W, p, w = s - k, spline(v), Vector((0, 0, 0)), {}
    for kk, uu in ((k, 1 - u), (k + 1, u)):
        q = strand(kk)
        for i, t in enumerate(W):
            if t * uu > 1e-5:
                w[f"h{kk}{i}"] = t * uu
                p += q[i] * (t * uu)
    r = around(STRANDS[k] * (1 - u) + STRANDS[k + 1] * u)
    a, b, _ = spread(v * (ROWS - 1))
    turn = math.radians(abs(STRANDS[k + 1] - STRANDS[k]))
    bulge = (1 / math.cos(turn / 2 * (1 - abs(2 * u - 1))) - 1) * 1.0        # what the straight line between two strands cuts off
    return p + Vector((a * r.x, b * r.y, 0)) * (bulge + out / a), w


def bind(ob, arm, ws):
    got = {}
    for i, w in enumerate(ws):
        for b, x in w.items():
            got.setdefault(b, [0.0] * len(ws))[i] = x
    return rig.bind(ob, arm, got)


def hair(m, arm):
    """Eight broad flat locks side by side, cut off bluntly: only at the ends they part."""
    n, down, across = len(STRANDS) - 1, 44, 10
    ends = [.985, 1.0, .985, .995, .97, .96, .97, .97]
    cut = [.10, .045, .13, .06, .11, .07, .09, .06]          # how high the gap goes between this one and the next
    for k in range(n):
        co, ws = [], []
        for j in range(down + 1):
            v = j / down
            for i in range(across + 1):
                u = i / across
                last = ends[k] - .012 * u * (1 if k % 2 else .4)          # a slanting cut
                vv = v * last
                left, right = (max(0, 1 - (last - vv) / cut[(k + g) % n]) for g in (-1, 0))
                s = k + left ** 1.3 * .15 + u * (1 - left ** 1.3 * .15 - right ** 1.3 * .15)
                p, w = on_hair(s, vv, .002 if k % 2 else .0)
                co.append(p)
                ws.append(w)
        c = across + 1
        ob = im.mesh_object(f"hair{k}", co, [(j * c + i, j * c + i + 1, (j + 1) * c + i + 1, (j + 1) * c + i) for j in range(down) for i in range(across)], m["hair"])
        if ob.data.polygons[down * across // 2].normal.dot(around(STRANDS[k])) < 0:
            ob.data.flip_normals()
        bind(ob, arm, ws)
        ob.data.materials.append(m["inside"])
        sol = ob.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .010, -1, 1, 0, True
    # the long dark folds of her picture
    for q, (s, v0, v1, wide, lean) in enumerate(((.85, .26, .72, .30, -.10), (1.75, .08, .42, .28, -.18), (2.60, .34, .985, .36, -.10), (3.40, .12, .56, .30, -.14), (3.75, .62, .985, .34, -.05), (1.45, .62, .985, .36, .02))):
        co, ws = [], []
        for j in range(45):
            u = j / 44
            half = wide * math.sin(math.pi * min(u * .82 + .04, 1)) ** 1.2 * (1 if v1 < .9 else 1.0) * (.3 + .7 * u)
            for e in range(9):
                p, w = on_hair(s + lean * u + (e / 4 - 1) * half, v0 + (v1 - v0) * u, .0045)
                co.append(p)
                ws.append(w)
        bind(im.mesh_object(f"fold{q}", co, [(9 * i + e, 9 * i + e + 1, 9 * i + e + 10, 9 * i + e + 9) for i in range(44) for e in range(8)], m["fold"], smooth=False), arm, ws)


def patch(name, mat, arm, table, rows, out, n=20, bone=None):
    """A piece of cloth or skin that lies on the body. rows: [(height, from angle, to angle)], top to bottom; the edges are curves through them."""
    line = [(z, a0, a1, 0) for z, a0, a1 in rows]
    co, ws, fine = [], [], 24
    z0, z1 = rows[0][0], rows[-1][0]
    for j in range(fine + 1):
        z = z0 + (z1 - z0) * j / fine
        a0, a1, _ = at(line, z)
        for i in range(n + 1):
            co.append(on(table, a0 + (a1 - a0) * i / n, z, out))
            ws.append({bone: 1.0} if bone else bones_of(z))
    c = n + 1
    ob = im.mesh_object(name, co, [(j * c + i, (j + 1) * c + i, (j + 1) * c + i + 1, j * c + i + 1) for j in range(fine) for i in range(n)], mat)
    return bind(ob, arm, ws)


# her face: height over the head's joint, front, back, half width. The nose is put on (nose)
FACE = [(-.034, .098, .020, .020), (-.024, .118, -.010, .040), (-.008, .131, -.045, .057), (.012, .135, -.070, .070), (.030, .139, -.085, .080), (.060, .141, -.098, .091), (.085, .142, -.105, .097), (.104, .141, -.110, .100),
        (.130, .144, -.114, .102), (.170, .140, -.114, .101), (.215, .118, -.104, .090), (.250, .075, -.080, .065)]
NOSE = [(.040, 0), (.049, .006), (.058, .024), (.065, .030), (.075, .022), (.090, .010), (.104, .003), (.115, 0)]


def skin(t, z, out=0.0):
    f, b, w = at(FACE, z)
    a = math.radians(t)
    m = b + (f - b) * .42
    x = m + ((f - m) * math.cos(a) if math.cos(a) > 0 else (m - b) * math.cos(a))
    bump = 0.0
    for (z0, h0), (z1, h1) in zip(NOSE, NOSE[1:]):
        if z0 <= z <= z1:
            bump = h0 + (h1 - h0) * (z - z0) / (z1 - z0)
    lips = .005 * math.exp(-((z - .034) / .005) ** 2) + .004 * math.exp(-((z - .019) / .006) ** 2)
    x += bump * math.exp(-(t / 9.0) ** 2) + lips * math.exp(-(t / 17.0) ** 2)
    return (x + out * math.cos(a), (w + out) * math.copysign(abs(math.sin(a)) ** .90, math.sin(a)), HEAD + z)


def build():
    m = fg.colours("p_", {k: v for k, v in C.items() if k in ("tray", "rim", "lock", "shirt")})
    ink = lambda n, pair, part=None, **k: im.ink_material("p_" + n, *pair, part="p_" + (part or n), **k)
    for k in ("eye", "white", "iris", "lip"):
        m[k] = ink(k, C[k], "skin", weight=0.0, emissive=True)
    m["skin"] = ink("skin", C["skin"], emissive=True)                        # her face is always in the light
    for t in ("", "F"):
        m["glove" + t] = ink("glove" + t, C["glove"], crease=False, weight=.42)
        m["tights" + t] = ink("tights" + t, C["tights"])
    for k in ("belt", "buckle"):
        m[k] = ink(k, C[k], weight=.5)
    m["button"] = ink("button", C["button"], weight=.5, emissive=True)
    m["hair"], m["fringe"] = ink("hair", C["hair"], crease=False), ink("fringe", C["fringe"], "hair", crease=False)
    for t in ("", "F"):                                       # a band has no ink line: the glove only changes its colour there
        m["band" + t] = ink("band" + t, C["band"], "glove" + t, weight=.42)
    m["boot"], m["bootF"] = (ink("boot" + t, C["boot"], bias=.52) for t in ("", "F"))
    m["vest"], m["skirt"] = ink("vest", C["vest"], bias=.10), ink("skirt", C["skirt"], bias=.10)
    for k, like in dict(sleeve="shirt", sleeveF="shirt", cuff="shirt", cuffF="shirt", collar="shirt", neck="skin", ear="skin", belly="skin", breast="skin").items():
        m[k] = ink(k, C[like])
    dark = (C["hair"][1],) * 2
    m["inside"], m["fold"], m["brow"] = ink("inside", dark), ink("fold", dark, "hair", emissive=True, crease=False, weight=0.0), ink("brow", dark, "skin", weight=0.0, emissive=True)
    m["salver"] = ink("salver", C["tray"])
    m["slit"] = ink("slit", C["tights"], "slit")
    m["line"] = ink("line", ("#171316",) * 2, "line", emissive=True, weight=0.0)
    arm, rest, parent = rig.build_armature("NagiRig", D)
    q = fg.marks(D)
    sh, neck, head, kz, az = (q[k] for k in ("sh", "neck", "head", "kz", "az"))

    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        # a leg: tights, and a boot up over the knee
        y, z = sd * D["hip_w"], 1.053 + .004
        knees = [("thigh" + tag, kz), ("shin" + tag, 0)]
        fg.limb("tights" + tag, m["tights" + F], arm, [(-.006, y, HIP - .06, .108, .082), (-.004, y * 1.02, 1.20, .100, .080), (-.001, y * 1.02, 1.10, .092, .077), (.0, y * 1.02, 1.03, .080, .070)], knees, .06)
        fg.limb("boot" + tag, m["boot" + F], arm, [(.0, y * 1.02, z - .006, .080, .070), (.0, y * 1.02, z, .0885, .078), (.002, y * 1.02, 1.00, .086, .075), (.004, y, .93, .078, .070), (.008, y, .875, .074, .067), (.004, y, .845, .076, .067),
                                                   (-.010, y, .80, .078, .068), (-.024, y, .72, .084, .072), (-.030, y, .65, .083, .071), (-.027, y, .56, .075, .066), (-.019, y, .46, .065, .058), (-.010, y, .37, .055, .050), (-.002, y, .31, .054, .049), (-.002, y, .25, .062, .050)], knees, .05)
        shoe(m["boot" + F], arm, tag, y, az)
        # an arm: a wide white sleeve, rolled up over the elbow, and a long glove
        y, ez, wz = sd * D["sh_w"], q["e" + tag], q["w" + tag]
        bends = [("uarm" + tag, ez), ("farm" + tag, 0)]
        fg.limb("sleeve" + tag, m["sleeve" + F], arm, [(0, y * .80, sh + .044, .040, .024), (0, y * .90, sh + .026, .066, .048), (0, y, sh - .030, .070, .062), (0, y * 1.03, sh - .12, .069, .066), (0, y, sh - .22, .064, .063), (-.002, y, ez + .06, .069, .067), (0, y, ez + .02, .060, .058)], bends, .05)
        fg.limb("cuff" + tag, m["cuff" + F], arm, [(0, y, ez + .055, .060, .058), (0, y, ez + .050, .074, .071), (0, y, ez + .020, .079, .075), (0, y, ez - .030, .076, .073), (0, y, ez - .038, .064, .060), (0, y, ez - .02, .045, .045)], bends, .05)
        R = lambda z: .046 + (.027 - .046) * min(max((ez - .02 - z) / (ez - .02 - wz), 0), 1) ** .9
        fore = [(0, y, z, R(z), R(z) * .94) for z in [ez - .01 - (ez - .01 - wz - .0) * i / 10 for i in range(11)]]
        fg.limb("glove" + tag, m["glove" + F], arm, fore, [("farm" + tag, -9)])
        b = [(0, y, z, R(z) + .0012, R(z) * .94 + .0012) for z in (ez - .110, ez - .125, ez - .150, ez - .172)]
        fg.limb("band" + tag, m["band" + F], arm, b, [("farm" + tag, -9)])
        hand(m["glove" + F], arm, rest, tag)

    # ---------------------------------------------------------- what she wears
    n = 72
    hem = lambda a: 1.640 - .030 * math.exp(-((abs(a) - 15) / 13.0) ** 2) + .020 * math.exp(-(a / 6.5) ** 2) + .006 * math.cos(math.radians(a))      # two points in front, a gap between them
    co, ws, rows = [], [], 40
    for j in range(rows + 1):
        for i in range(n):
            a = 360 * i / n - 180
            z = 2.075 + (hem(a) - 2.075) * j / rows
            flare = .008 + .014 * max(0, 1 - (z - hem(a)) / .10) ** 2
            co.append(on(BODY, a, z, flare))
            ws.append(bones_of(z))
    ob = im.mesh_object("vest", co, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rows) for i in range(n)], m["vest"])
    bind(ob, arm, ws)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = .008, -1
    patch("belly", m["belly"], arm, BODY, [(1.70, -180, 180), (1.63, -180, 180), (1.565, -180, 180)], .0, 60)
    # the waistcoat is open in a deep V: the white shirt in it, the open collar above
    patch("shirt", m["shirt"], arm, BODY, [(2.060, -44, 44), (2.000, -46, 46), (1.930, -40, 40), (1.860, -23, 23), (1.800, -4, 4), (1.790, -1, 1)], .0125)
    patch("breast", m["breast"], arm, BODY, [(2.090, -52, 52), (2.050, -33, 33), (2.000, -29, 29), (1.950, -25, 25), (1.925, -19, 19)], .0160)
    for i, z in enumerate((1.752, 1.683)):
        p = on(BODY, -9, z, .012)
        fg.put(f"button{i}", im.ellipsoid(p, (.008, .013, .013), 16, 10), m["button"], arm, "chest" if i == 0 else "spine")
    co, ws = [], []
    for z in [1.785 - (1.785 - 1.628) * i / 12 for i in range(13)]:
        for a in (-1.0, .8):
            co.append(on(BODY, a, z, .0105 + .012 * max(0, 1 - (z - 1.625) / .10) ** 2))
            ws.append(bones_of(z))
    bind(im.mesh_object("edge", co, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)], m["line"], smooth=False), arm, ws)
    # the collar: two pointed wings that lie open
    for sd in (-1, 1):
        co, k = [], 10
        for i in range(k + 1):
            u = i / k
            a = sd * (168 - 122 * u)
            r = around(a)
            top = Vector((.052 * r.x - .006, .060 * r.y, NECK + .062 - .040 * u))
            low = on(BODY, a, min(2.052 - .010 * u - .052 * u ** 2.6, 2.08), .024)
            co += [top, top.lerp(low, .5) + r * .010, low]
        f = [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(k) for j in (0, 1)]
        ob = im.mesh_object(f"collar{sd}", co, f, m["collar"], smooth=False)
        sol = ob.modifiers.new("Solidify", "SOLIDIFY")
        sol.thickness, sol.offset = .008, 0
        rig.bind(ob, arm, "chest")
    # the skirt, its belt and buckle; it goes with the legs
    legs = fg.skirt(HIP + .02, .92, .10)
    co, rows = [], 30
    for j in range(rows + 1):
        z = SKIRT[0][0] + (SKIRT[-1][0] - SKIRT[0][0]) * j / rows
        co += [on(SKIRT, 360 * i / n - 180, z) for i in range(n)]
    ob = im.mesh_object("skirt", co, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rows) for i in range(n)], m["skirt"])
    rig.bind(ob, arm, legs(ob))
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = .008, -1
    co = [on(SKIRT, a, z, .003) for z, w in ((1.285, .25), (1.255, 1.9), (1.225, 3.6), (1.1968, 5.0)) for a in (-112 - w, -112 + w)]
    ob = im.mesh_object("slit", co, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(3)], m["slit"], smooth=False)
    rig.bind(ob, arm, legs(ob))
    fg.limb("belt", m["belt"], arm, [(.012, 0, 1.612, .106, .130), (.012, 0, 1.609, .113, .137), (.010, 0, 1.566, .127, .153), (.010, 0, 1.562, .116, .140)], [("hips", -9)], n=60)
    p = on(SKIRT, -13, 1.587, .008)
    for name, mat, w, h, d in (("buckle", "buckle", .027, .024, .008), ("hollow", "belt", .017, .014, .011)):
        c = [Vector((p.x + d * s, p.y + y, p.z + z)) for s in (-1, 1) for y, z in ((-w, -h), (w, -h), (w, h), (-w, h))]
        fg.put(name, (c, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), m[mat], arm, "hips", smooth=False)
    for i, a in enumerate((-46, 46, -120)):
        p, t = on(SKIRT, a, 1.587, .008), around(a + 90)
        c = [p + t * s + around(a) * d + Vector((0, 0, z)) for d in (-.01, .004) for s, z in ((-.009, -.030), (.009, -.030), (.009, .030), (-.009, .030))]
        fg.put(f"loop{i}", (c, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), m["skirt"], arm, "hips", smooth=False)

    # ---------------------------------------------------------- the tray
    o = rest["plate"].translation
    fg.put("salver", im.prism([(o.x + x, o.z + z) for x, z in ((-TRAY, 0), (-TRAY, -.006), (-TRAY + .024, -.021), (TRAY - .024, -.021), (TRAY, -.006), (TRAY, 0))], o.y - .068, o.y + .068), m["salver"], arm, "plate", smooth=False)      # the tray as it is seen on the sheets; the exact one covers it
    fg.put("tray", im.prism([(o.x + x, o.z + z) for x, z in ((-TRAY, 0), (-TRAY, -.006), (-TRAY + .024, -.021), (TRAY - .024, -.021), (TRAY, -.006), (TRAY, 0))], o.y - .070, o.y + .070), m["tray"], arm, "plate", smooth=False)
    fg.put("rim", im.prism([(o.x + x, o.z + z) for x, z in ((-TRAY + .006, -.0025), (-TRAY + .006, -.0070), (TRAY - .006, -.0070), (TRAY - .006, -.0025))], o.y - .0725, o.y + .0725), m["rim"], arm, "plate", smooth=False)

    # ---------------------------------------------------------- neck and head
    fg.limb("neck", m["neck"], arm, [(.0, 0, neck - .05, .052, .056), (.0, 0, neck + .02, .046, .047), (.0, 0, head - .02, .044, .044), (.006, 0, head + .05, .050, .052)], [("neck", head - .03), ("head", 0)], .04)
    ts = [k * 6 for k in range(60)]
    zs = sorted({round(FACE[0][0] + (FACE[-1][0] - FACE[0][0]) * i / 70, 5) for i in range(71)} | {z for z, _ in NOSE if z > .04})
    fg.put("face", im.loft([[skin(t if t <= 180 else t - 360, z) for t in ts] for z in zs]), m["skin"], arm, "head")
    h = head

    def draw(name, mat, poly, out, bone="head"):
        pts, k = [], 6
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / k, z0 + (z1 - z0) * i / k) for i in range(k)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        fg.put(name, ([skin(*p, out) for p in pts] + [skin(t, z, out)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, bone, smooth=False)
    for s in (-1, 1):
        S = lambda *p: [(s * a, z) for a, z in p]
        draw(f"white{s}", m["white"], S((20, .092), (34, .086), (56, .092), (60, .106), (40, .115), (22, .112)), .0022, "open")
        draw(f"iris{s}", m["iris"], S((24, .090), (36, .086), (43, .091), (43, .111), (34, .115), (25, .111)), .0036, "open")
        draw(f"pupil{s}", m["eye"], S((29, .099), (37, .099), (37, .110), (29, .110)), .0046, "open")
        draw(f"lid{s}", m["eye"], S((16, .112), (26, .1170), (42, .1185), (60, .113), (72, .118), (60, .1190), (42, .1235), (24, .1210)), .0060, "open")
        draw(f"low{s}", m["eye"], S((30, .0850), (40, .0840), (50, .0868), (40, .0854)), .0045, "open")
        draw(f"shut{s}", m["eye"], S((16, .103), (28, .0945), (46, .0935), (62, .100), (71, .099), (60, .1055), (46, .0995), (28, .1005)), .0060, "shut")
        draw(f"brow{s}", m["brow"], S((14, .131), (34, .141), (58, .138), (34, .1455), (12, .137)), .0050)
        draw(f"lipA{s}", m["lip"], S((0, .0265), (18, .0265), (30, .0315), (18, .0300), (0, .0295)), .0040, "calm")
        draw(f"lipB{s}", m["lip"], S((0, .0245), (20, .0250), (39, .0375), (20, .0300), (0, .0295)), .0040, "smile")
        fg.put(f"ear{s}", im.ellipsoid((-.018, .101 * s, h + .090), (.027, .013, .040), 18, 10), m["ear"], arm, "head")
        fg.put(f"shell{s}", im.sweep([(-.004, .1145 * s, h + .115), (-.022, .1155 * s, h + .118), (-.028, .1155 * s, h + .098), (-.016, .1150 * s, h + .078)], [.0012, .0032, .0032, .0012], 8), m["line"], arm, "head")
        t = "N" if s < 0 else "F"
        pts = lock(t)
        co, ws = [], []
        for j in range(25):
            u = j / 24
            W, p = spline(u, LOCK), Vector((0, 0, 0))
            for i, x in enumerate(W):
                p += pts[i] * x
            half = .0155 * (1 - u ** 3.2) + .0006
            for a in range(10):
                c = math.tau * a / 10
                co.append(p + Vector((half * math.cos(c), half * .5 * math.sin(c), 0)))
                ws.append({f"l{t}{i}": x for i, x in enumerate(W) if x > 1e-5})
        bind(im.mesh_object(f"lock{t}", co, [(j * 10 + a, j * 10 + (a + 1) % 10, (j + 1) * 10 + (a + 1) % 10, (j + 1) * 10 + a) for j in range(24) for a in range(10)], m["lock"]), arm, ws)
    # the hair on her head: a smooth cap; in front a straight fringe down to the brows, parted into five
    c, rx, ry, rz = Vector((-.002, 0, h + .148)), .180, .152, .165
    n, rows, vs = 120, 22, []
    for j in range(rows + 1):
        for i in range(n):
            a = 360 * i / n - 180
            b = abs(a)
            low = h + (.122 if b < 72 else .122 + .026 * min((b - 72) / 8, 1) if b < 96 else .148 - .046 * min((b - 96) / 16, 1) - .085 * min(max(b - 118, 0) / 22, 1))
            k = (b + 9) % 29
            low += .055 * max(0, 1 - min(k, 29 - k) / 2.2) * (b < 70) + .002 * math.sin(b * .9)
            z = c.z + rz - (c.z + rz - low) * (j / rows) ** 1.25
            t = max(-1, min(1, (z - c.z) / rz))
            r = math.sqrt(max(0, 1 - t * t)) if t > 0 else 1 - .10 * t * t - (min(1.6 * t * t - .25 * t, .20) if b > 92 else 0)
            ax = rx if b < 90 else rx * (1 - .07 * min((b - 90) / 40, 1))
            vs.append((c.x + ax * r * math.cos(math.radians(a)), ry * r * (1 if b < 80 else 1 - .06 * min((b - 80) / 30, 1)) * math.sin(math.radians(a)), z))
    ob = im.mesh_object("cap", vs, [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(rows) for i in range(n)] + [tuple(range(n))], m["fringe"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = .010, -1
    rig.bind(ob, arm, "head")
    hair(m, arm)
    fg.put("back", im.ellipsoid((-.040, 0, h + .125), (.092, .094, .125), 28, 16), m["inside"], arm, "head")
    return arm, rest, parent, D


def shoe(mat, arm, tag, y, az):
    """The foot of the boot on its high block heel."""
    bone, secs = "shoe" + tag, []
    #     x, middle and half height over the ankle, half width
    for x, zc, hh, ww in ((-.080, -.118, .018, .030), (-.086, -.102, .044, .040), (-.066, -.082, .076, .046), (-.034, -.062, .100, .049), (.004, -.080, .100, .050), (.044, -.118, .084, .050), (.086, -.178, .082, .051), (.130, -.217, .062, .052), (.175, -.240, .043, .051), (.212, -.253, .030, .042),
                          (.232, -.259, .018, .026)):
        secs.append([(x, y + ww * math.cos(t), az + max(zc + hh * math.sin(t), -ANKLE + .006 + max(0, .100 - x) * 1.05)) for t in (math.tau * j / 24 for j in range(24))])
    fg.put("shoe" + tag, im.loft(secs), mat, arm, bone)
    sole = [(.068, -.268), (.100, -ANKLE), (.226, -ANKLE), (.236, -.272), (.18, -.262), (.10, -.262)]
    fg.put("sole" + tag, im.prism([(x, az + z) for x, z in sole], y - .046, y + .046), mat, arm, bone, smooth=False)
    fg.put("heel" + tag, im.prism([(x, az + z) for x, z in ((-.086, -.115), (-.079, -ANKLE), (-.020, -ANKLE), (-.010, -.130), (-.03, -.10))], y - .036, y + .036), mat, arm, bone, smooth=False)
    fg.put("ankle" + tag, im.ellipsoid((0, y, az), (.056, .050, .060), 20, 12), mat, arm, bone)


def hand(mat, arm, rest, tag):
    """A slim gloved hand, every joint a bone."""
    bone, w = "palm" + tag, rest["palm" + tag].translation
    sd = 1
    palm = [(-.010, .026, .024), (.022, .031, .023), (.060, .039, .021), (.095, .041, .017), (.112, .036, .012)]
    fg.put(bone, im.loft([[(w.x + h * math.sin(t), w.y + sd * wd * math.cos(t), w.z - x) for t in (math.tau * j / 20 for j in range(20))] for x, wd, h in palm]), mat, arm, bone)
    q = "n" if tag == "N" else "f"
    straight = fingers(rest["hand" + tag], {f"{q}{i}": 0 for i in range(5)}, tag)
    for i, (_, _, long) in enumerate(FINGERS):
        for j in range(3):
            F0 = straight[f"{q}{i}{j}"]
            a, d, l = F0.translation, F0.col[1].xyz, long * JOINT[j]
            r0, r1 = (.0148, .0136, .0122)[j], (.0136, .0122, .0055)[j]
            fg.put(f"{q}{i}{j}", im.sweep([a - d * .006, a, a + d * l * .55, a + d * l], [r0 * .9, r0, (r0 + r1) / 2 + (.002 if j == 2 else 0), r1], 10), mat, arm, f"{q}{i}{j}")
    for j, l in enumerate((.056, .050)):
        F0 = straight[f"{q}4{j}"]
        a, d = F0.translation, F0.col[1].xyz
        fg.put(f"{q}4{j}", im.sweep([a - d * .01, a, a + d * l * .6, a + d * l], [.0150, .0158, .0132, (.0128, .0045)[j]], 10), mat, arm, f"{q}4{j}")
