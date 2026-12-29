"""Momo, engineer of the train: wide stance, wild pink hair, goggles, and instead of her left arm a huge machine of worn iron with two fingers and a
thumb. Rough model for posing: the woman is drawn over, the machine is exact. It is in no sheet (`apart`, `lone`): the game's drawings get it inked from
here, so it never changes its form, and it moves on its own while a drawing of her is held.

Her shapes are written in the pixels of the design picture: 512 to a cell, her place on the floor is (392, 1192). `px` turns them into cells. What
belongs to one bone is built where it stands in that picture (REF is the pose in it) and moved back to the straight figure from there.

What her poses know besides the usual (rig.DEFAULT); angles in degrees:
  the machine, each angle seen from the design picture, plus lifts, whatever the part above it does:
    mu mf mh   upper arm, forearm, hand       mc   the shoulder plate, as far as it does not follow the upper arm
    ms mq      its shoulder up and forward, in cells       my   further into the picture
    a0 a1 a2   the upper finger, joint by joint, b0 b1 b2 the lower one, t0 t1 the thumb: plus closes the hand
  her:
    nt ft      each foot turned to the viewer          kn kf      the same for each knee
    nw nr f0 f1 f2 f3 f4 fan   her own hand: bent at the wrist, turned about itself, each finger closed (1 a fist), spread
    hb hc ht hf   hair: the mane at the back up, its ends once more, the tuft on top back, the curl on the forehead forward
    ka kb      the two hanging sleeves swing forward       pn pf   her pouches
    eye        0 open, 1 shut and laughing      ix iz   where she looks      br bt   brows up, brows tilted
    mouth      0 broad grin, 1 laughing, 2 shut, 3 small and round
"""
import math

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, tessellate_polygon

import figure as fg
import inkmat as im
import rig
from rig import rx, ry, rz  # noqa: F401

LAT, UP, AHEAD = Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0))


def px(x, y):
    return (x - 392) / 512, (1192 - y) / 512


HIP, S0, S1, CH, NK, SHUP = 1.09, .12, .24, .42, .115, .375
CHEST = HIP + S0 + S1
SH, NECK, HEAD = CHEST + SHUP, CHEST + CH, CHEST + CH + NK
PLANE = .17                                             # how much deeper than her far shoulder the middle of the machine arm hangs: behind her breast

# ------------------------------------------------------------------ the machine: where its joints are in the picture
JOINTS = dict(S=(479, 299), E=(616, 470), W=(915, 505), A=(1004, 402), A1=(1073, 356), A2=(1150, 318), B=(1036, 482), B1=(1092, 468), B2=(1175, 448), T=(962, 580), T1=(1013, 640))
J = {k: Vector((px(*v)[0], 0, px(*v)[1])) for k, v in JOINTS.items()}
HOLD = Vector((px(1112, 520)[0], 0, px(1112, 520)[1]))    # between the two fingers and the thumb
MORE = dict(mu=0, mf=0, mh=0, mc=0, ms=0, mq=0, my=0, a0=0, a1=0, a2=0, b0=0, b1=0, b2=0, t0=0, t1=0)
HERS = dict(nt=80, ft=8, kn=112, kf=98, nw=0, nr=0, f0=.3, f1=.3, f2=.3, f3=.3, f4=.3, fan=8, hb=0, hc=0, ht=0, hf=0, ka=0, kb=0, pn=0, pf=0, eye=0, ix=0, iz=0, br=0, bt=0, mouth=0)
FREE = tuple(MORE)                                      # they move nothing that is drawn over


def chain(P, T):
    """Every joint of the machine and how far each part is turned: {part: (where its joint is, angle)}"""
    c = T["chest"]
    s = c @ Vector((D["sh_w"] - .01, SOCKET[1] + P.get("ms", 0), SOCKET[0] + P.get("mq", 0)))
    s.y += PLANE + P.get("my", 0)
    turn = lambda a, v: Matrix.Rotation(math.radians(-a), 3, "Y") @ v
    u, f, h = (P.get(k, 0) for k in ("mu", "mf", "mh"))
    e = s + turn(u, J["E"] - J["S"])
    w = e + turn(f, J["W"] - J["E"])
    out = dict(cap=(s, u * .86 + P.get("mc", 0)), up=(s, u), fore=(e, f), palm=(w, h))
    for d, way, joints in (("A", -1, ("A", "A1", "A2")), ("B", -1, ("B", "B1", "B2")), ("T", 1, ("T", "T1"))):
        at, a, before = w + turn(h, J[d] - J["W"]), h, None
        for i, j in enumerate(joints):
            if before:
                at = at + turn(a, J[j] - J[before])
            a += way * P.get(d.lower() + str(i), 0)
            out[f"{d}{i}"] = (at, a)
            before = j
    out["hold"] = (w + turn(h, HOLD - J["W"]), h)
    return out


PIVOT = dict(cap="S", up="S", fore="E", palm="W", A0="A", A1="A1", A2="A2", B0="B", B1="B1", B2="B2", T0="T", T1="T1")


def _mech(name):
    def place(P, D, T):
        at, a = chain(P, T)[name]
        r = math.radians(a)
        return rig.frame(at, (math.cos(r), 0, math.sin(r)), LAT)
    return place


def _joints(P, D, T):
    """The rig believes in a far arm: its joints are those of the machine. What the hand would hold lies between fingers and thumb, and points along the hand."""
    q = chain(P, T)
    s, e, w = q["cap"][0], q["fore"][0], q["palm"][0]
    T["uarmF"], T["farmF"], T["handF"] = rig.frame(s, e - s, LAT), rig.frame(e, w - e, LAT), rig.frame(w, q["hold"][0] - w, LAT)
    r = math.radians(q["hold"][1])
    T["weapon"] = rig.frame(q["hold"][0], (math.cos(r), 0, math.sin(r)), LAT)
    H = T["hips"]
    for tag, sd, foot, a, t, k in (("N", -1, "nf", "nfa", "nt", "kn"), ("F", 1, "ff", "ffa", "ft", "kf")):
        hip, g = H @ Vector((sd * D["hip_w"], -.02, 0)), math.radians(P.get(k, 0))
        knee, ankle = rig.ik(hip, (P[foot + "x"], P[foot + "y"], P[foot + "z"]), D["thigh"], D["shin"], (math.cos(g), -math.sin(g), .1))
        T["thigh" + tag], T["shin" + tag] = rig.frame(hip, knee - hip, LAT), rig.frame(knee, ankle - knee, LAT)
        T["foot" + tag].translation = ankle
        f, y = math.radians(P[a]), math.radians(P.get(t, 0))
        T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    return T["cap"] if "cap" in T else _mech("cap")(P, D, T)


# ------------------------------------------------------------------ her own hand, her hair, her face
FINGERS = [(.036, .088, .112), (.012, .094, .124), (-.012, .092, .116), (-.034, .084, .096)]      # index to little: beside the middle, where it begins, how long
SHARE, BEND = (.44, .32, .24), (62, 80, 55)


def _hand(P, D, T):
    h = T["handN"]
    d = Matrix.Rotation(math.radians(-P.get("nw", 0)), 3, "Y") @ h.col[1].xyz
    side = Vector((0, 1, 0))
    side = (side - d * side.dot(d)).normalized()
    side = Matrix.Rotation(math.radians(P.get("nr", 0)), 3, d) @ side
    return rig.frame(h.translation, d, side)


def fingers(W, P):
    side, along, palm = W.col[0].xyz, W.col[1].xyz, W.col[2].xyz       # a right hand: seen from the back with the fingers up, the thumb is on the left
    out = {}
    for i, (o, start, long) in enumerate(FINGERS):
        a = Matrix.Rotation(math.radians(P.get("fan", 6) * (1.5 - i) / 1.5), 3, -palm)
        d, s = a @ along, a @ side
        p = W.translation + side * o + along * start
        for j in range(3):
            turn = BEND[j] * P.get(f"f{i}", .2)
            q = Matrix.Rotation(math.radians(turn), 3, s) @ d
            d = q if (Matrix.Rotation(.1, 3, s) @ d).dot(palm) > d.dot(palm) else Matrix.Rotation(math.radians(-turn), 3, s) @ d
            out[f"g{i}{j}"] = rig.frame(p, d, s)
            p = p + d * long * SHARE[j]
    c = P.get("f4", .3)
    d = (along * (.75 + .2 * c) + side * (.75 - .75 * c) + palm * (.15 + .75 * c)).normalized()
    p = W.translation + side * .030 + along * .030
    for j, l in enumerate((.058, .052)):
        s = (side - d * d.dot(side)).normalized()
        out[f"g4{j}"] = rig.frame(p, d, s)
        p = p + d * l
        d = (d + along * .25 + palm * .25 * c - side * .3 * c).normalized()
    return out


def _on(bone, at, *turns):
    """Something that hangs on a bone and swings: at: its joint in the picture (x, depth, y). turns: ((angle, axis), ...), plus is forward or up."""
    def place(P, D, T):
        m = T[bone] @ REF[bone].inverted() @ _spot(at)
        a = sum(P.get(k, 0) * s for k, s in turns)
        r = Matrix.Rotation(math.radians(-a), 4, "Y")
        t = m.translation.copy()
        return Matrix.Translation(t) @ r @ Matrix.Translation(-t) @ m
    return place


def _spot(at):
    x, z = px(at[0], at[2])
    return rig.frame((x, at[1], z), UP, LAT)


SWING = dict(maneB=("head", (330, 0, 130), ("hb", -1)), maneC=("head", (290, 0, 130), ("hb", -1), ("hc", -1)), tuft=("head", (372, 0, 70), ("ht", 1)), curl=("head", (432, 0, 96), ("hf", 1)),
             slA=("hips", (428, -.20, 545), ("ka", 1)), slB=("hips", (452, -.20, 545), ("kb", 1)), bagN=("hips", (262, -.12, 596), ("pn", 1)), bagF=("hips", (512, -.02, 600), ("pf", 1)))


def _face(test):
    """One of several faces: those that are not wanted wait outside the picture."""
    return lambda P, D, T: Matrix.Translation((0 if test(P) else 40, 0, 0)) @ T["head"]


def _iris(P, D, T):
    h = T["head"]
    return Matrix.Translation(h.col[2].xyz * P.get("ix", 0) + h.col[1].xyz * P.get("iz", 0) + Vector((0 if P.get("eye", 0) < .5 else 40, 0, 0))) @ h


def _brow(P, D, T):
    m = T["head"] @ Matrix.Translation((0, HB + P.get("br", 0), .10))
    return m @ Matrix.Rotation(math.radians(P.get("bt", 0)), 4, "X") @ Matrix.Translation((0, -HB, -.10))


HB = .19
FACES = dict(eyeO=lambda P: P.get("eye", 0) < .5, eyeS=lambda P: P.get("eye", 0) > .5, mouth0=lambda P: round(P.get("mouth", 0)) == 0, mouth1=lambda P: round(P.get("mouth", 0)) == 1,
             mouth2=lambda P: round(P.get("mouth", 0)) == 2, mouth3=lambda P: round(P.get("mouth", 0)) == 3)

D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.12, tails=(), spine0=S0, spine=S1, chest=CH, neck=NK, head=.36, sh_w=.195, sh_up=SHUP, uarm=.355, farm=.325, hand=.08,
         hip_w=.115, thigh=.485, shin=.480, foot=.30, armed="N", blade=.30, lone=1, free=FREE)
_REF = {**rig.DEFAULT, **MORE, **HERS, **dict(hx=-.005, hz=1.015, hyaw=46, hpitch=0, spitch=-5, syaw=1, kyaw=10, kpitch=0, nfx=-.480, nfz=.12, nfy=-.12, ffx=.195, ffz=.12, ffy=.10, nk=8, fk=8,
                                             nhx=-.155, nhz=-.385, nhy=-.235, nel=172, nw=34, nr=78, f0=.35, f1=.4, f2=.45, f3=.5, fan=14)}
REF = {k: v for k, v in rig.solve(_REF, {**D, "more": {}}).items()}


def _socket():
    """How far forward and up on the chest the machine's shoulder sits, so that in REF it is where the design has it."""
    c = REF["chest"]
    p = c @ Vector((D["sh_w"] - .01, 0, 0))
    a, b = c.col[2].xyz, c.col[1].xyz
    m = Matrix(((a.x, b.x), (a.z, b.z))).inverted()
    v = m @ Vector((J["S"].x - p.x, J["S"].z - p.z))
    return v.x, v.y


SOCKET = _socket()

D["more"] = {"cap": _joints, **{k: _mech(k) for k in PIVOT if k != "cap"}, "palmN": _hand, **{f"g{i}{j}": (lambda P, D, T, n=f"g{i}{j}": fingers(T["palmN"], P)[n]) for i in range(5) for j in range(3 if i < 4 else 2)},
             **{k: _on(v[0], v[1], *v[2:]) for k, v in SWING.items()}, **{k: _face(v) for k, v in FACES.items()}, "iris": _iris, "brow": _brow}
REST = rig.rest_frames({**D, "more": {}})
_home = lambda name: (lambda T: T["head"].copy())
D["lay"] = {**{k: (lambda T, v=v: rig.frame(J[v], AHEAD, LAT)) for k, v in PIVOT.items()}, "palmN": lambda T: T["handN"].copy(),
            **{f"g{i}{j}": (lambda T, n=f"g{i}{j}": fingers(T["handN"], dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))[n]) for i in range(5) for j in range(3 if i < 4 else 2)},
            **{k: (lambda T, v=v: T[v[0]] @ REF[v[0]].inverted() @ _spot(v[1])) for k, v in SWING.items()}, **{k: _home(k) for k in (*FACES, "iris", "brow")}}
EYE = (.085, .14)                                                          # before her head joint, and over it: the middle of all drawings
_on_it = lambda bone, joint, x, y: (bone, 0, px(x, y)[0] - J[joint].x, J[joint].z - px(x, y)[1])      # a place of the drawing on a part of the machine: along it, and down
D["points"] = dict(window=_on_it("fore", "E", 742, 450), elbow=("fore", 0, 0, 0), fingerA=_on_it("A2", "A2", 1255, 312), fingerB=_on_it("B2", "B2", 1282, 455), thumb=_on_it("T1", "T1", 1150, 605),
                   knock=_on_it("palm", "W", 1052, 470), own=("palmN", 0, .09, 0), eye=("head", 0, EYE[1], EYE[0]))

C = dict(skin=("#EF9871", "#864B3B"), hair=("#E7486B", "#872844"), top=("#2E292B", "#1B191A"), cloth=("#423B3E", "#1F1C1D"), leather=("#60514B", "#3A312E"), boot=("#35302F", "#1C1A1A"), sole=("#3C3534", "#1F1C1D"),
         brass=("#C6934E", "#896349"), glass=("#2B2A33", "#2B2A33"), strap=("#613C32", "#3A241F"), white=("#E9E4E1", "#E9E4E1"), dark=("#1B1819", "#1B1819"), brow=("#A13E52", "#A13E52"), smudge=("#7A5644", "#5C4234"),
         red=("#8C3A3A", "#8C3A3A"), socket=("#5B5252", "#2E2A2B"))
STEEL = dict(iron=("#4E4747", "#262324"), worn=("#8A766B", "#5E5049"), gap=("#1D1A1B", "#1D1A1B"), pink=("#E5496B", "#982646"), gold=("#E2A54D", "#E2A54D"), copper=("#8D604A", "#5E3F31"))


# ------------------------------------------------------------------ building the machine

def inset(o, e):
    """The outline drawn in by e pixels. o runs clockwise in the picture (y down) or not: it is found out."""
    n, area = len(o), sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(o, o[1:] + o[:1]))
    s, out = math.copysign(1, area), []
    for i in range(n):
        a, b, c = (Vector((*o[k % n], 0)) for k in (i - 1, i, i + 1))
        u, v = (b - a).normalized(), (c - b).normalized()
        m = Vector((-(u + v).y, (u + v).x, 0)) * s
        m = m.normalized() if m.length > 1e-6 else Vector((-u.y, u.x, 0)) * s
        k = max(m.dot(Vector((-v.y, v.x, 0)) * s), .45)
        q = b + m * e / k
        out.append((q.x, q.y))
    return out


def slab(o, e=8, face=None, y=0.0, d=.10, k=.45):
    """A plate: a flat face towards the viewer, slanting edges, the outline a little behind it. o: outline in pixels. e: how wide the slanting edge is.
    face: {corner: where it is on the face instead}. y: its middle, d: half as thick as it is, k: how much of that is the straight side."""
    f = inset(o, e)
    for i, p in (face or {}).items():
        f[i] = p
    n = len(o)
    ring = lambda pts, yy: [(*px(*p)[:1], yy, px(*p)[1]) for p in pts]
    v = ring(f, y - d) + ring(o, y - d * k) + ring(o, y + d * k) + ring(f, y + d)
    cap = tessellate_polygon([[Vector((*px(*p), 0)) for p in f]])
    q = [tuple(t) for t in cap] + [tuple(3 * n + i for i in t) for t in cap]
    for r in range(3):
        q += [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for i in range(n)]
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in v]
    for t in q:
        try:
            bm.faces.new([vs[i] for i in t])
        except ValueError:
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    out = [tuple(p.co) for p in bm.verts], [tuple(p.index for p in g.verts) for g in bm.faces]
    bm.free()
    return out


def drum(c, r, y0, y1, n=40, edge=0.0):
    """A disc that looks at the viewer. c, r in pixels."""
    x, z = px(*c)
    r /= 512
    ring = lambda y, r: [(x + r * math.cos(t), y, z + r * math.sin(t)) for t in (math.tau * i / n for i in range(n))]
    return im.loft(([ring(y0, r - edge), ring(y0 + edge * .8, r)] if edge else [ring(y0, r)]) + [ring(y1, r)])


def on_face(geo, poly, out=.003, rounds=3):
    """A flat piece (pixels) laid onto what the viewer sees of a body."""
    tree = BVHTree.FromPolygons([Vector(p) for p in geo[0]], geo[1])
    pts = [Vector(px(*p)) for p in poly]
    got = delaunay_2d_cdt(pts, [], [list(range(len(pts)))], 1, 1e-6)
    v, f = [tuple(p) for p in got[0]], [tuple(q) for q in got[2]]
    for _ in range(rounds):
        mid, nf = {}, []

        def half(a, b):
            key = (min(a, b), max(a, b))
            if key not in mid:
                mid[key] = len(v)
                v.append(((v[a][0] + v[b][0]) / 2, (v[a][1] + v[b][1]) / 2))
            return mid[key]
        for a, b, c in f:
            x, y, z = half(a, b), half(b, c), half(c, a)
            nf += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        f = nf
    co = []
    for x, z in v:
        hit = tree.ray_cast(Vector((x, -5, z)), LAT)[0] or tree.find_nearest(Vector((x, -1, z)))[0]
        co.append((x, hit.y - out, z))
    bad = [q for q in f if (Vector(co[q[1]]) - Vector(co[q[0]])).cross(Vector(co[q[2]]) - Vector(co[q[0]])).y > 0]
    bad = set(bad)
    return co, [q[::-1] if q in bad else q for q in f]


def machine(arm):
    names = []
    THIN = dict(worn=.42, copper=.55, pink=.6, gold=.6)
    M = lambda kind, name, **k: im.ink_material(f"m_{kind}_{name}", *STEEL[kind], part=f"m_{kind}_{name}", crease=False, shadow_len=.10, emissive=STEEL[kind][0] == STEEL[kind][1], weight=.5 if "nut" in name or "hinge" in name else .8 if name in ("disc", "elbow") else THIN.get(kind, 1.0), **k)

    def P(name, geo, kind, bone, smooth=False, **k):
        ob = fg.put("steel_" + name, geo, M(kind, name, **k), arm, bone, None, smooth)
        names.append(ob.name)
        return geo

    def worn(name, geo, bone, *polys):
        for i, p in enumerate(polys):
            P(f"{name}w{i}", on_face(geo, p), "worn", bone)
    # shoulder plate, its mouth, the disc it turns on
    g = P("cap", slab([(388, 255), (440, 216), (480, 198), (520, 191), (550, 200), (585, 240), (607, 280), (616, 312), (603, 345), (560, 340), (518, 380), (498, 425), (480, 420), (457, 385), (430, 350), (400, 300)], 9,
                      {0: (420, 243), 1: (446, 224), 7: (606, 305), 8: (578, 313), 9: (548, 324), 10: (508, 366), 11: (486, 402), 12: (483, 404), 13: (483, 380), 14: (478, 345), 15: (440, 300)}, d=.19), "iron", "cap")
    worn("cap", g, "cap", [(426, 238), (452, 218), (476, 203), (509, 193), (503, 203), (488, 209), (486, 219), (478, 224), (471, 220), (468, 212), (455, 216), (444, 232)],
         [(552, 214), (585, 252), (605, 285), (614, 315), (600, 306), (583, 306), (590, 297), (587, 285), (592, 272), (588, 264), (571, 262), (561, 257), (555, 247), (541, 249), (538, 243), (543, 236), (554, 235), (556, 226)])
    P("mouth", slab([(616, 312), (612, 340), (600, 350), (560, 345), (520, 385), (512, 425), (498, 428), (492, 410), (512, 368), (550, 326), (585, 310)], 2, d=.135), "gap", "cap")
    P("discrim", drum((479, 299), 37, -.205, 0), "gap", "cap", True)
    P("disc", drum((479, 299), 33, -.215, 0), "iron", "cap")
    P("nut", drum((479, 299), 13, -.224, 0, 28), "iron", "cap")
    # upper arm: a square tube
    g = P("up", slab([(470, 330), (540, 290), (585, 318), (612, 355), (660, 416), (640, 470), (590, 492), (560, 482), (505, 402), (485, 370)], 5, {5: (640, 440), 6: (590, 455), 7: (577, 441), 8: (516, 372), 9: (500, 350)}, d=.125), "iron", "up")
    worn("up", g, "up", [(530, 390), (541, 394), (548, 392), (554, 400), (553, 408), (561, 421), (561, 424), (552, 416), (546, 406)])
    # elbow
    P("lug", drum((668, 393), 32, .02, .18), "iron", "fore")
    P("ball", drum((616, 470), 62, -.14, .14), "gap", "fore", True)
    P("elbow", drum((616, 470), 44, -.165, 0), "iron", "fore")
    P("elbownut", drum((616, 470), 19, -.174, 0, 28), "iron", "fore")
    # forearm: a barrel
    g = P("fore", slab([(627, 520), (629, 552), (640, 570), (700, 590), (790, 607), (860, 612), (897, 607), (894, 565), (893, 540), (905, 470), (937, 411), (900, 393), (850, 377), (780, 361), (712, 352), (700, 356), (668, 392), (645, 432), (634, 475)], 6,
                       {0: (632, 517), 1: (629, 531), 2: (640, 536), 3: (700, 551), 4: (790, 563), 5: (860, 565), 6: (890, 565), 7: (890, 560), 8: (889, 540)}, d=.24), "iron", "fore")
    P("wrist", slab([(937, 405), (962, 412), (946, 470), (928, 540), (925, 612), (905, 612), (893, 600), (889, 545), (902, 470)], 2, d=.15), "gap", "fore")
    worn("fore", g, "fore", [(712, 352), (734, 355), (729, 364), (735, 370), (728, 376), (717, 374), (712, 369), (694, 377), (684, 380), (679, 388), (690, 391), (697, 394), (688, 401), (676, 401), (663, 404), (660, 412), (656, 420), (661, 428), (660, 440), (652, 443),
                                (643, 451), (639, 452), (645, 432), (668, 392), (700, 356)],
         [(655, 542), (663, 531), (674, 527), (670, 515), (675, 511), (683, 515), (688, 530), (697, 544), (712, 542), (720, 549), (722, 558), (733, 565), (731, 569), (722, 567), (715, 558), (690, 550), (670, 546)])
    band = [(845, 381), (873, 389), (898, 398), (876, 440), (860, 490), (851, 530), (850, 565), (852, 590), (854, 606), (825, 605), (795, 601), (790, 585), (789, 545), (795, 505), (806, 465), (823, 420)]
    P("band", on_face(g, band, .010, 5), "pink", "fore")
    P("rim", drum((742, 450), 46, -.254, -.1), "copper", "fore")
    P("bead", drum((742, 450), 34, -.260, -.1), "gap", "fore")
    P("window", drum((742, 450), 31, -.266, -.1), "gold", "fore")
    for i in range(8):
        a = math.radians(5 + 45 * i)
        P(f"rivet{i}", drum((742 + 38.5 * math.cos(a), 450 + 38.5 * math.sin(a)), 4.2, -.262, -.1, 12), "copper", "fore")
    # hand
    P("hub", drum((915, 505), 64, -.13, .13), "gap", "palm", True)
    g = P("palm", slab([(937, 414), (955, 389), (985, 382), (1005, 392), (1044, 437), (1052, 455), (1050, 500), (1036, 540), (1010, 562), (975, 590), (950, 620), (905, 600), (896, 570), (897, 540), (910, 470)], 6,
                       {3: (985, 412), 4: (1018, 440), 5: (1027, 452), 6: (1026, 483), 7: (1003, 497), 8: (994, 545), 9: (970, 585)}, d=.17), "iron", "palm")
    worn("palm", g, "palm", [(955, 390), (971, 386), (967, 398), (968, 412), (977, 424), (968, 426), (961, 437), (962, 424), (956, 408)], [(918, 552), (934, 545), (930, 556), (919, 571), (912, 565)])
    P("collar", drum((962, 582), 44, -.192, -.05), "gap", "palm", True)
    P("socket", drum((990, 412), 30, -.172, .10), "gap", "palm", True)
    # two fingers, a thumb. y: how deep each lies
    a, b, t = -.105, .085, -.12
    P("A0", slab([(972, 412), (1000, 362), (1035, 318), (1052, 313), (1064, 330), (1082, 362), (1096, 392), (1085, 420), (1045, 446), (1018, 437)], 4, {5: (1074, 366), 6: (1078, 384), 7: (1064, 392), 8: (1024, 418), 9: (1008, 430)}, a, .080), "iron", "A0")
    P("Ahinge", drum((1061, 398), 21, a - .086, a, 28), "iron", "A0")
    P("A1", slab([(1057, 312), (1100, 293), (1137, 276), (1146, 288), (1154, 310), (1166, 340), (1160, 357), (1100, 388), (1082, 372), (1068, 345)], 4, {5: (1156, 324), 6: (1150, 332), 7: (1096, 358), 8: (1080, 366)}, a + .004, .076), "iron", "A1")
    g = P("A2", slab([(1142, 274), (1180, 274), (1215, 276), (1250, 287), (1258, 300), (1263, 322), (1250, 337), (1215, 348), (1167, 356), (1155, 335), (1145, 305)], 4, {5: (1259, 317), 6: (1246, 319), 7: (1215, 322), 8: (1158, 327), 9: (1152, 322)}, a, .074), "iron", "A2")
    worn("A2", g, "A2", [(1207, 277), (1228, 279), (1250, 287), (1258, 300), (1263, 322), (1255, 321), (1243, 317), (1232, 320), (1234, 308), (1228, 293), (1213, 288)])
    P("B0", slab([(1028, 456), (1050, 449), (1092, 431), (1099, 445), (1100, 470), (1098, 502), (1088, 506), (1040, 516), (1020, 510)], 4, {5: (1094, 477), 6: (1086, 480), 7: (1040, 490)}, b, .074), "iron", "B0")
    P("B1", slab([(1094, 430), (1100, 425), (1178, 407), (1186, 414), (1186, 440), (1184, 465), (1178, 486), (1100, 504), (1090, 500), (1087, 470)], 4, {5: (1180, 462), 6: (1172, 464), 7: (1100, 480), 8: (1092, 480)}, b - .004, .072), "iron", "B1")
    g = P("B2", slab([(1183, 409), (1190, 406), (1222, 413), (1262, 422), (1290, 448), (1284, 480), (1277, 492), (1240, 496), (1205, 494), (1178, 485), (1168, 462), (1172, 436)], 4, {5: (1281, 476), 6: (1272, 484), 7: (1240, 479), 8: (1205, 472), 9: (1178, 465)}, b, .070), "iron", "B2")
    worn("B2", g, "B2", [(1221, 413), (1262, 422), (1290, 448), (1284, 480), (1282, 486), (1258, 480), (1253, 474), (1262, 455), (1258, 440), (1245, 437), (1236, 428), (1225, 424)])
    P("T0", slab([(938, 600), (945, 580), (960, 560), (975, 550), (997, 545), (1010, 558), (1046, 597), (1044, 625), (1030, 655), (1003, 671), (980, 660), (945, 622)], 5, {4: (980, 556), 5: (988, 566), 6: (1020, 606)}, t, .085), "iron", "T0")
    g = P("T1", slab([(1022, 604), (1045, 607), (1070, 609), (1080, 601), (1100, 597), (1143, 592), (1151, 598), (1158, 618), (1098, 677), (1085, 680), (1040, 682), (1012, 680), (1003, 668), (1010, 630)], 4,
                     {0: (1026, 618), 1: (1045, 622), 2: (1068, 625), 3: (1090, 619), 4: (1108, 615)}, t - .022, .078), "iron", "T1")
    worn("T1", g, "T1", [(1143, 592), (1151, 598), (1158, 618), (1098, 677), (1085, 680), (1063, 681), (1070, 670), (1078, 664), (1088, 667), (1100, 660), (1100, 648), (1110, 641), (1115, 632), (1109, 625), (1109, 616), (1130, 608)])
    return names


# ------------------------------------------------------------------ building her
# height over the chin, front, back, half width of the head
FACE = [(-.014, .100, .020, .026), (-.004, .118, -.015, .040), (.014, .124, -.060, .058), (.036, .122, -.088, .074), (.060, .124, -.102, .083), (.085, .126, -.110, .090), (.115, .122, -.118, .096), (.145, .118, -.124, .099), (.175, .132, -.130, .100),
        (.205, .134, -.132, .099), (.240, .122, -.128, .093), (.280, .096, -.112, .080), (.315, .056, -.080, .056)]


def skin(t, z, out=0.0):
    k = min(max(sum(z > r[0] for r in FACE[1:-1]), 0), len(FACE) - 2)
    u = (z - FACE[k][0]) / (FACE[k + 1][0] - FACE[k][0])
    f, b, w = (FACE[k][i] + (FACE[k + 1][i] - FACE[k][i]) * u for i in (1, 2, 3))
    a = math.radians(t)
    m = b + (f - b) * .42
    x = m + ((f - m) * math.cos(a) if math.cos(a) > 0 else (m - b) * math.cos(a))
    return (x + out * math.cos(a), (w + out) * math.copysign(abs(math.sin(a)) ** .88, math.sin(a)), HEAD + z)


def bent(rows, path):
    """Rows of (share, half width, half depth) along a path of (x, depth, y) in pixels -> rings for a loft, for cloth and hair."""
    pts = [Vector((px(x, y)[0], d, px(x, y)[1])) for x, d, y in path]
    out = []
    for u, w, h in rows:
        s = u * (len(pts) - 1)
        i = min(int(s), len(pts) - 2)
        p = pts[i].lerp(pts[i + 1], s - i)
        d = (pts[min(i + 2, len(pts) - 1)] - pts[max(i, 0)]).normalized() if s - i > .5 else (pts[i + 1] - pts[max(i - 1, 0)]).normalized()
        side = d.cross(LAT).normalized()
        n = side.cross(d).normalized()
        out.append([p + side * w * math.cos(t) + n * h * math.sin(t) for t in (math.tau * k / 16 for k in range(16))])
    return im.loft(out)


def build():
    m = fg.colours("p_", C, far=("cloth", "boot", "sole"))
    for k in ("white", "dark", "brow", "red"):         # what is drawn on her face has no outline of its own
        bpy.data.materials.remove(m[k])
        m[k] = im.ink_material("p_" + k, *C[k], part="p_" + k, emissive=True, weight=.35)
    bpy.data.materials.remove(m["smudge"])
    for k, like in dict(arm="skin", ear="skin", nose="skin", hand="skin", neck="skin", spike="hair", lock="hair", tied="cloth", knot="cloth", slA="cloth", slB="cloth", belt="leather", bag="leather", flap="leather", bagF="leather", stud="leather",
                        teeth="white", iris="dark", lash="dark", lens="glass", toe="boot", cap="socket").items():
        m[k] = im.ink_material("p_" + k, *C[like], part="p_" + k, emissive=C[like][0] == C[like][1], weight=.35 if k in ("teeth", "iris", "lash") else .75 if k in ("hand", "lock", "stud", "ear", "nose") else 1.0)
    m["smudge"] = im.ink_material("p_smudge", *C["smudge"], part="p_skin")                 # soot has no line round it
    arm, rest, parent = rig.build_armature("MomoRig", D)
    D["apart"] = tuple(machine(arm))
    D["exact"] = ()
    ref = {**REF, **{k: _spot(v[1]) for k, v in SWING.items()}}

    def here(name, geo, mat, bone, smooth=True):
        """A piece built where it is in the design picture."""
        home = next((v[0] for k, v in SWING.items() if k == bone), bone)
        return fg.put(name, geo, m[mat], arm, bone, rest[home] @ REF[home].inverted(), smooth)
    at = lambda x, d, y: Vector((px(x, y)[0], d, px(x, y)[1]))
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))

    # ---- legs: wide trousers that hang over heavy boots
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y, o = sd * D["hip_w"], .034 if sd > 0 else -.030
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .6, hz + .06, .170, .130), (0, y * .95, hz - .06, .160, .140), (o * .3, y * 1.05, hz - .20, .128, .126), (o * .8, y * 1.05, kz + .10, .128, .124), (o, y * 1.05, kz - .03, .136, .130),
                                                      (-.004, y * 1.05, kz - .15, .138, .132), (-.004, y, az + .285, .148, .140), (-.002, y, az + .225, .138, .130), (0, y, az + .170, .098, .092), (0, y, az + .165, .06, .06)],
                [("thigh" + tag, kz), ("shin" + tag, -9)], .11, 34)
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .20, .070, .068), (0, y, az + .19, .094, .090), (0, y, az + .10, .090, .086), (-.004, y, az + .02, .094, .088), (0, y, az - .03, .09, .085)], [("shin" + tag, az + .06), ("foot" + tag, -9)], .04)
        boot(m["boot" + F], m["sole" + F], m["toe"], arm, "foot" + tag, y, az)
    fg.put("seat", fg.lump((-.01, 0, hz + .01), (.340, .380, .250), .8), m["cloth"], arm, "hips")

    # ---- the overalls, tied round her hips, belt and pouches
    fg.limb("tied", m["tied"], arm, [(-.02, 0, hz + .285, .120, .150), (-.02, 0, hz + .275, .150, .185), (-.024, -.005, hz + .215, .205, .245), (-.024, -.005, hz + .175, .200, .236), (-.020, -.005, hz + .120, .226, .262), (-.016, 0, hz + .065, .206, .242), (0, 0, hz + .055, .15, .18)],
            [("spine", hz + .28), ("hips", 0)], .10, 44)
    fg.limb("belt", m["belt"], arm, [(0, 0, hz + .085, .15, .18), (0, 0, hz + .080, .200, .232), (0, 0, hz + .000, .204, .236), (0, 0, hz - .005, .15, .18)], [("hips", 0)], n=44)
    here("knot", fg.lump(tuple(at(438, -.215, 542)), (.092, .080, .130), .75), "knot", "hips")
    fold = [(0, .030, .025), (.12, .052, .034), (.45, .066, .036), (.80, .070, .036), (.97, .072, .034), (1, .060, .028)]
    here("slA", bent(fold, [(430, -.215, 545), (412, -.232, 590), (394, -.235, 650), (384, -.225, 712)]), "slA", "slA")
    here("slB", bent(fold, [(448, -.210, 545), (462, -.225, 590), (471, -.225, 650), (475, -.215, 716)]), "slB", "slB")
    here("bagN", fg.lump(tuple(at(254, -.150, 655)), (.205, .120, .240), .35), "bag", "bagN")
    here("flapN", fg.lump(tuple(at(262, -.166, 616)), (.215, .120, .100), .35), "flap", "bagN")
    here("studN", drum((264, 633), 7, -.232, -.10, 16), "stud", "bagN")
    here("bagF", fg.lump(tuple(at(516, .0, 645)), (.080, .150, .170), .4), "bagF", "bagF")
    here("flapF", fg.lump(tuple(at(520, -.006, 622)), (.088, .160, .090), .4), "flap", "bagF")

    # ---- her body: a black top with broad straps, the skin above it
    secs = fg.resample([(0, 0, hz + .16, .150, .175), (-.002, 0, hz + .27, .108, .140), (.0, 0, chest + .04, .104, .138), (.014, 0, chest + .13, .128, .158), (.030, 0, chest + .215, .152, .178), (.026, 0, chest + .27, .148, .182), (.004, 0, sh - .015, .122, .176),
                        (-.020, 0, sh + .030, .100, .142), (-.030, 0, neck + .004, .074, .080)], 22)
    n, rings = 220, []
    for cx, cy, z, a, b in secs:
        rings.append([(cx + a * math.cos(t), cy + b * math.sin(t), z) for t in (math.tau * i / n for i in range(n))])
    ob = im.mesh_object("body", *im.loft(rings), m["top"])
    ob.data.materials.append(m["skin"])
    line = lambda y: sh + .010 + max(abs(y) - .045, 0) ** 1.0 * .95                          # the neckline, by how far beside the middle
    for f in ob.data.polygons:
        x, y, z = f.center
        bare = (z > line(y) - (.0 if x > 0 else -.065)) if abs(y) < .100 else False
        if bare or z > neck - .012:
            f.material_index = 1
    rig.bind(ob, arm, rig.chain_weights(ob, [("neck", neck + .01), ("chest", chest + .01), ("spine", hz + S0), ("hips", 0)], .07))
    fg.put("cap", im.ellipsoid((.03, D["sh_w"] + .030, sh - .005), (.072, .045, .072), 24, 14), m["cap"], arm, "chest")

    # ---- her own arm
    y, ez, wz = -D["sh_w"], q["eN"], q["wN"]
    fg.limb("arm", m["arm"], arm, [(.0, y + .055, sh + .050, .050, .035), (.0, y + .015, sh + .040, .085, .070), (.0, y - .004, sh - .02, .094, .080), (.0, y, sh - .10, .080, .072), (.0, y, sh - .20, .068, .064), (0, y, ez + .03, .058, .056), (0, y, ez - .04, .060, .056),
                                   (.0, y, ez - .11, .060, .054), (0, y, wz + .08, .044, .040), (0, y, wz + .01, .035, .031), (0, y, wz - .02, .034, .029)], [("uarmN", ez), ("farmN", -9)], .05, 26)
    w = rest["palmN"].translation
    palm = [(-.010, .029, .026), (.018, .036, .026), (.055, .046, .025), (.088, .047, .021), (.100, .040, .015)]
    fg.put("palmN", im.loft([[(w.x + h * math.sin(t), w.y + wd * math.cos(t), w.z - x) for t in (math.tau * j / 20 for j in range(20))] for x, wd, h in palm]), m["hand"], arm, "palmN")
    straight = fingers(rest["handN"], dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))
    for i in range(5):
        for j in range(3 if i < 4 else 2):
            F0 = straight[f"g{i}{j}"]
            a, d = F0.translation, F0.col[1].xyz
            l = FINGERS[i][2] * SHARE[j] if i < 4 else (.058, .052)[j]
            r0, r1 = ((.0158, .0145, .0128)[j], (.0145, .0128, .0050)[j]) if i < 4 else ((.0185, .0155)[j], (.0155, .0060)[j])
            fg.put(f"g{i}{j}", im.sweep([a - d * .006, a, a + d * l * .55, a + d * l], [r0 * .9, r0, (r0 + r1) / 2 + (.002 if r1 < .007 else 0), r1], 10), m["hand"], arm, f"g{i}{j}")

    # ---- neck and head
    fg.limb("neck", m["neck"], arm, [(-.040, 0, neck - .05, .092, .100), (-.030, 0, neck + .00, .074, .076), (-.012, 0, head - .02, .058, .058), (-.004, 0, head + .06, .060, .062)], [("neck", head - .03), ("head", 0)], .04)
    ts = [k * 15 for k in range(24)]
    fg.put("face", im.loft([[skin(t if t <= 180 else t - 360, r[0]) for t in ts] for r in FACE]), m["skin"], arm, "head")
    fg.put("nose", im.loft([[(x + w * 1.2 * math.cos(t), w * math.sin(t), head + z) for t in (math.tau * k / 14 for k in range(14))] for x, w, z in ((.108, .010, .078), (.124, .020, .083), (.140, .015, .094), (.128, .012, .115), (.114, .010, .145), (.108, .004, .160))]), m["skin"], arm, "head")

    def draw(name, mat, poly, out, bone="head"):
        pts, k = [], 5
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / k, z0 + (z1 - z0) * i / k) for i in range(k)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        co = [skin(*p, out) for p in pts] + [skin(t, z, out)]
        co, f = co[:-1], [tuple(g) for g in tessellate_polygon([[Vector((p[0] * .0018, p[1], 0)) for p in pts]])]
        for _ in range(2):                                   # finer, so that it follows the round cheek
            nf, mid = [], {}
            for g in f:
                h = []
                for a, b in ((0, 1), (1, 2), (2, 0)):
                    key = tuple(sorted((g[a], g[b])))
                    if key not in mid:
                        mid[key] = len(pts)
                        pts.append(tuple((pts[g[a]][i] + pts[g[b]][i]) / 2 for i in (0, 1)))
                        co.append(skin(*pts[-1], out))
                    h.append(mid[key])
                nf += [(g[0], h[0], h[2]), (g[1], h[1], h[0]), (g[2], h[2], h[1]), tuple(h)]
            f = nf
        fg.put(name, (co, f), m[mat], arm, bone, smooth=False)
    for s in (-1, 1):
        draw(f"white{s}", "white", [(s * 23, .106), (s * 38, .106), (s * 50, .134), (s * 47, .152), (s * 24, .152), (s * 17, .132)], .003, "eyeO")
        draw(f"iris{s}", "iris", [(s * 17, .110), (s * 26, .108), (s * 31, .126), (s * 29, .150), (s * 18, .150)], .005, "iris")
        draw(f"lash{s}", "lash", [(s * 14, .149), (s * 30, .154), (s * 47, .152), (s * 60, .144), (s * 48, .160), (s * 30, .162), (s * 14, .155)], .007, "eyeO")
        draw(f"shut{s}", "lash", [(s * 17, .122), (s * 27, .138), (s * 41, .140), (s * 56, .124), (s * 54, .136), (s * 41, .150), (s * 25, .148), (s * 15, .131)], .006, "eyeS")
        draw(f"brow{s}", "brow", [(s * 12, .163), (s * 32, .188), (s * 60, .194), (s * 34, .202), (s * 11, .175)], .006, "brow")
        draw(f"grin{s}", "dark", [(s * 0, .038), (s * 22, .037), (s * 40, .054), (s * 54, .084), (s * 38, .073), (s * 18, .067), (s * 0, .066)], .003, "mouth0")
        draw(f"teeth{s}", "teeth", [(s * 0, .042), (s * 21, .041), (s * 37, .056), (s * 47, .074), (s * 36, .069), (s * 18, .063), (s * 0, .062)], .005, "mouth0")
        draw(f"laugh{s}", "red", [(s * 0, .014), (s * 24, .015), (s * 42, .036), (s * 55, .086), (s * 36, .076), (s * 0, .070)], .003, "mouth1")
        draw(f"upper{s}", "teeth", [(s * 0, .054), (s * 32, .056), (s * 50, .076), (s * 36, .072), (s * 0, .066)], .005, "mouth1")
        draw(f"shutm{s}", "dark", [(s * 0, .050), (s * 30, .052), (s * 50, .066), (s * 30, .058), (s * 0, .055)], .004, "mouth2")
        draw(f"oh{s}", "red", [(s * 0, .034), (s * 16, .034), (s * 23, .048), (s * 16, .063), (s * 0, .064)], .004, "mouth3")
        fg.put(f"ear{s}", im.ellipsoid((-.020, .100 * s, head + .118), (.032, .015, .046), 16, 10), m["ear"], arm, "head")
    draw("smudge", "smudge", [(-78, .070), (-72, .078), (-62, .108), (-52, .113), (-60, .094), (-68, .066)], .004)

    # ---- hair: a mane that is blown back, wild on top. Each spike: from, to, how thick, how much it bends
    here("scalp", im.ellipsoid(tuple(at(334, 0, 92)), (.125, .116, .122), 32, 18), "hair", "head")
    here("top", im.ellipsoid(tuple(at(372, 0, 66)), (.095, .090, .058), 32, 18), "hair", "head")
    here("mass", im.ellipsoid(tuple(at(292, 0, 122)), (.108, .108, .122), 32, 18), "hair", "maneB")
    here("nape", im.ellipsoid(tuple(at(300, 0, 170)), (.050, .085, .060), 24, 14), "hair", "maneB")

    def spike(a, b, r, bow=0.0, bone="maneB", d=0.0, mat="hair"):
        a, b = at(a[0], d * .8, a[1]), at(b[0], d, b[1])
        way = b - a
        side = Vector((way.z, 0, -way.x)) * bow
        c = a + way * .55 + side * 1.6
        pts = [a - way * .25] + [a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t for t in (k / 9 for k in range(10))]
        here("spike", im.sweep(pts, [r * .8 / 512] + [r / 512 * (1 - (k / 9) ** 1.6) + .0012 for k in range(10)], 14), mat, bone)
    for a, b, r, bow, bone in (((372, 58), (322, 9), 30, -.20, "tuft"), ((340, 58), (279, 38), 30, -.22, "maneB"), ((292, 88), (234, 37), 44, .26, "maneC"), ((282, 118), (213, 96), 32, .16, "maneC"), ((275, 140), (200, 149), 26, -.14, "maneC"),
                               ((285, 156), (219, 164), 22, -.12, "maneC"), ((300, 158), (222, 201), 36, -.24, "maneC"), ((312, 172), (264, 219), 28, -.20, "maneB"), ((320, 182), (291, 222), 20, -.16, "maneB"), ((330, 186), (316, 222), 15, -.12, "maneB"),
                               ((388, 62), (385, 9), 15, .22, "tuft"), ((402, 62), (418, 21), 17, .20, "tuft")):
        spike(a, b, r, bow, bone)
    for a, b, r, bow, bone, d in (((345, 80), (265, 62), 26, -.10, "maneB", -.085), ((330, 118), (238, 128), 26, .10, "maneC", -.095), ((305, 150), (238, 184), 24, -.14, "maneC", -.085), ((318, 160), (290, 212), 18, -.14, "maneB", -.090),
                                  ((360, 122), (365, 162), 9, -.10, "head", -.105), ((345, 90), (270, 80), 26, -.10, "maneB", .085), ((330, 140), (245, 160), 26, .10, "maneC", .090)):
        spike(a, b, r, bow, bone, d, "lock")
    here("curl", im.sweep([at(425, -.02, 100), at(436, -.02, 92), at(449, -.02, 93), at(458, -.02, 106), at(456, -.02, 120), at(449, -.02, 134)], [.010, .014, .015, .013, .009, .002], 12), "lock", "curl")

    # ---- goggles, pushed up
    here("strap", im.sweep([at(312, -.104, 146), at(330, -.112, 124), at(352, -.116, 102), at(378, -.105, 84)], [.016, .019, .020, .018], 12), "strap", "head")
    here("strapF", im.sweep([at(312, .104, 146), at(330, .112, 124), at(352, .116, 102), at(378, .105, 84)], [.016, .019, .020, .018], 12), "strap", "head")
    for s, (x, d, y) in enumerate(((400, -.062, 80), (421, .058, 78))):
        c = at(x, d, y)
        way = Vector((.86, -.36 if s == 0 else .06, .36)).normalized()
        side = (LAT - way * way.y).normalized()
        up = way.cross(side)
        ring = lambda o, r: [c + way * o + (side * math.cos(t) + up * math.sin(t)) * r for t in (math.tau * k / 28 for k in range(28))]
        here(f"cup{s}", im.loft([ring(-.070, .046), ring(-.020, .060), ring(.012, .062)]), "strap", "head")
        here(f"brass{s}", im.loft([ring(.000, .066), ring(.030, .064), ring(.034, .058)]), "brass", "head")
        here(f"lens{s}", im.loft([ring(.030, .046), ring(.038, .046)]), "lens", "head")
    return arm, rest, parent, D


def boot(mat, sole, toe, arm, bone, y, az):
    """A heavy work boot: a round cap, a thick sole."""
    secs = []
    for x, zc, hh, ww in ((-.105, -.01, .05, .70), (-.092, .0, .080, .92), (-.02, .012, .092, 1.0), (.05, .004, .080, 1.0), (.11, -.012, .062, 1.04), (.17, -.012, .058, 1.08), (.23, -.020, .046, 1.0), (.262, -.034, .028, .78)):
        secs.append([(x, y + ww * .104 * math.cos(t), max(az + zc + hh * math.sin(t), .055)) for t in (math.tau * j / 28 for j in range(28))])
    fg.put("boot" + bone, im.loft(secs), mat, arm, bone)
    secs = []
    for x, w in ((-.118, .072), (-.108, .098), (-.03, .108), (.08, .110), (.17, .114), (.235, .100), (.266, .070)):
        secs.append([(x, y + sx * w, z) for sx, z in ((-1, .004), (1, .004), (1, .066), (-1, .066))])
    fg.put("sole" + bone, im.loft(secs), sole, arm, bone, smooth=False)
