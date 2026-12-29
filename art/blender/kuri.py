"""Kuri, the smith on the train: big, soft and gentle, kneeling on his heels. A shell of worn iron on his back with five handles in it, a short hammer.
Rough model for posing.

Every outline here was measured on his picture and is written in the place it has there: cells, x forward from his mark on the floor, z up. IDLE is
that picture. What bends is bound in that pose (`fix`), so the pose IDLE gives the picture back exactly.

His knees, shins and boots never move. The hips can only turn about the knees (`up`, 24 is sitting on the heels), so whatever he does he has his weight on
the mat. The hammer, the five handles and the lid for a blink are exact shapes and laid on afterwards (art/redraw/fit.py): they may move in a drawing that
is held. The weapon he works on is no part of him: `lay` is where its middle lies, `lay1` half a cell further along it.
"""
import math

import bpy
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

V = Vector
KNEE = V((.50, 0, .17))
THIGH = .568                                             # from the knee to the hip
SP0, SP1, SHUP, NECK, HEADUP = .10, .21, .470, .600, .115                  # hips to spine, spine to chest; from there up to the shoulders and to the neck, and from the neck to the head
SHX = .012                                               # the shoulders lie so far behind the line of the back
UARM, FARM = .460, .345
HIPY, SHY = .165, .300
GRIP = (.105, .040)                                      # from the wrist to the middle of what the fist holds: along the hand, out of its palm
LIFT, BUTT, FACE = .285, .158, .098                      # hammer: from the fist to the middle of its head, to the end of its handle, and half the length of the head
FINGERS = [(.052, .118, .118), (.018, .128, .130), (-.017, .124, .124), (-.049, .110, .104)]      # index to little: beside the middle, where it begins, how long
JOINT = (.42, .32, .26)
BEND = (72, 88, 58)
# the handles: where each comes out of the shell in the picture, which way it points, what it is
HANDLES = [((-.082, 1.405), 111.0, "sword", 1.0), ((-.238, 1.330), 129.5, "sword", .93), ((-.372, 1.208), 137.0, "gun", 1.0), ((-.432, 1.072), 155.0, "sword", .82), ((-.466, .878), 158.6, "gun", .88)]
SHELL = V((-.12, 0, .92))                                 # what the shell turns about
EYES, BROWS, MOUTHS = 7, 6, 6 

# ------------------------------------------------------------------ the pose
IDLE = dict(rig.DEFAULT, up=24, hyaw=0, hpitch=3, hroll=0, spitch=6, syaw=0, sroll=0, nout=.30, fout=.30, sx=0, sz=0, breath=0,
            kpitch=0, kyaw=0, kroll=0, kx=0, kz=0, nsx=0, nsz=0, fsx=0, fsz=0,
            nx=.290, ny=-.330, nz=.476, nel=-100, na=-21, nb=0, nr=48, n0=.12, n1=.10, n2=.10, n3=.12, n4=.55, nfan=5,
            fx=.692, fy=.075, fz=1.029, fel=-105, hold=1, wa=90, wy=0, fa=0, fb=0, fr=0, f0=.2, f1=.2, f2=.2, f3=.2, f4=.3, ffan=4,
            sh=0, shx=0, shz=0, fan=0, q0=0, q1=0, q2=0, q3=0, q4=0, lid=0, eye=0, brow=0, mouth=0, lx=1.70, lz=.80, la=0)


def turn(a, b=0.0, c=0.0):
    return rig.ry(a) @ rig.rz(-b) @ rig.rx(c)


def hand(at, a, b, r, near):
    """The hand by itself. a: where the fingers point, 0 forward, -90 down; b: how far they turn to the viewer; r: 0 the palm looks down, 180 up."""
    a, b = math.radians(a), math.radians(b)
    d = V((math.cos(a) * math.cos(b), -math.sin(b), math.sin(a) * math.cos(b)))
    p = V((math.sin(a), 0, -math.cos(a)))
    p = Matrix.Rotation(math.radians(r), 3, d) @ (p - d * p.dot(d)).normalized()
    return rig.frame(at, d, d.cross(p if near else -p))


def palm(M, near):
    return M.col[2].xyz * (1 if near else -1)


def _all(P, D, T):
    """Where everything is. The usual solver has already run; he sits differently, so nearly all of it is set anew here."""
    lat, up = V((0, 1, 0)), V((0, 0, 1))
    a = math.radians(P["up"])
    H = KNEE + V((-math.cos(a), 0, math.sin(a))) * THIGH
    k = P["spitch"]
    Rh, Rs, Rc = turn(P["hpitch"], P["hyaw"], P["hroll"]), turn(P["hpitch"] + k * .5, P["hyaw"] + P["syaw"] * .5, P["sroll"] * .5), turn(P["hpitch"] + k, P["hyaw"] + P["syaw"], P["sroll"])
    T["root"] = rig.frame((0, 0, 0), up, lat)
    T["hips"] = rig.frame(H, Rh @ up, Rh @ lat)
    p = H + Rh @ up * SP0
    T["spine"] = rig.frame(p, Rs @ up, Rs @ lat)
    p = p + Rs @ up * SP1 + Rc @ V((P["sx"], 0, P["sz"] + P["breath"] * .012))
    T["chest"] = C0 = rig.frame(p, Rc @ up, Rc @ lat)
    n = p + Rc @ V((.060, 0, NECK))
    Rk = turn(P["kpitch"], P["kyaw"], P["kroll"])
    Rn = turn((P["hpitch"] + k + P["kpitch"]) * .5, (P["hyaw"] + P["syaw"] + P["kyaw"]) * .5, P["kroll"] * .5)
    T["neck"] = rig.frame(n, Rn @ up, Rn @ lat)
    h = n + Rn @ V((.035 + P["kx"], 0, HEADUP + P["kz"]))
    T["head"] = rig.frame(h, Rk @ up, Rk @ lat)
    # the shell rides on his back: it opens like a lid with his breath, and comes late
    q = rig.frame(p, Rc @ up, Rc @ lat) @ REL
    B = P["breath"]
    M = Matrix.Translation(q.translation + Rc @ V((P["shx"] - .010 * B, 0, P["shz"] + .010 * B))) @ turn(P["hpitch"] + k + P["sh"] - 1.6 * B, P["hyaw"] + P["syaw"], P["sroll"]).to_4x4()
    T["_shell"] = M
    # the arms
    for tag, sd, x in (("N", -1, "n"), ("F", 1, "f")):
        near = tag == "N"
        s = p + Rc @ V((SHX + P[x + "sx"], sd * SHY, SHUP + P[x + "sz"]))
        e = math.radians(P[x + "el"])
        pole = V((math.cos(e), sd * P[x + "out"], math.sin(e)))
        goal = V((P[x + "x"], P[x + "y"], P[x + "z"]))
        if near or P["hold"] < .5:
            el, w = rig.ik(s, goal, UARM, FARM, pole)
            G = hand(w, P[x + "a"], P[x + "b"], P[x + "r"], near)
        else:                                            # the fist closes round the hammer, and the arm goes there
            t, y = math.radians(P["wa"]), math.radians(P["wy"])
            wd = V((math.cos(t) * math.cos(y), -math.sin(y), math.sin(t) * math.cos(y)))
            w = goal - V((.1, 0, 0))
            for _ in range(8):
                el, w = rig.ik(s, w, UARM, FARM, pole)
                d = w - el
                d = d - wd * d.dot(wd)
                d = (d.normalized() if d.length > 1e-4 else wd.orthogonal())
                G = rig.frame(w, d, wd)
                w = goal - G.col[1].xyz * GRIP[0] - palm(G, False) * GRIP[1]
            G = rig.frame(rig.ik(s, w, UARM, FARM, pole)[1], d, wd)
        hinge = (el - s).cross(w - el)
        hinge = hinge.normalized() if hinge.length > 1e-5 else Rc @ lat
        if hinge.dot(Rc @ lat) < 0:
            hinge = -hinge
        T["uarm" + tag], T["farm" + tag], T["hand" + tag] = rig.frame(s, el - s, hinge), rig.frame(el, w - el, hinge), G
        _all.miss[tag] = (goal - (w if near or P["hold"] < .5 else G @ V((0, GRIP[0], -GRIP[1])))).length
    # the hammer: in his fist, or in the sash behind him, on the side we do not see
    F = T["handF"]
    if P["hold"] > .5:
        T["weapon"] = rig.frame(F @ V((0, GRIP[0], -GRIP[1])), F.col[0].xyz, F.col[2].xyz)
        T["weapon"] = rig.frame(T["weapon"].translation, F.col[0].xyz, V((0, 1, 0)) if abs(F.col[0].y) < .9 else V((1, 0, 0)))
    else:
        b = H + Rh @ V((.02, .33, .14))
        T["weapon"] = rig.frame(b, Rh @ V((-.12, 0, 1)), lat)
    for tag, sd in (("N", -1), ("F", 1)):
        y = sd * HIPY
        T["thigh" + tag] = rig.frame(H + V((0, y, 0)), KNEE - H, lat)
        T["shin" + tag] = rig.frame(KNEE + V((0, y, -.05)), (-1, 0, 0), lat)
        T["foot" + tag] = rig.frame((-.28, y, .12), (0, 0, -1), lat)
    return M


_all.miss = {}


def _handle(i):
    def place(P, D, T):
        (x, z), a, _, _ = HANDLES[i]
        a = math.radians(a + P[f"q{i}"] + (P["fan"] + 1.6 * P["breath"]) * (i - 2.2) * .8)                    # they spread like spines
        return T["_shell"] @ rig.frame(SHELL0 @ V((x, 0, z)), SHELL0.to_3x3() @ V((math.cos(a), 0, math.sin(a))), (0, 1, 0))
    return place


def _pick(kind, i, name):
    """One of several eyes, brows or mouths: those that are not wanted wait outside the picture."""
    return lambda P, D, T: Matrix.Translation((0 if round(P[kind]) == i else 40, 0, 0)) @ T["head"]


def _lid(P, D, T):
    return Matrix.Translation((0 if P["lid"] > .5 else 40, 0, 0)) @ T["head"]


def fingers(W, P, x, near):
    """Frames of all the links of a hand. x0 to x3: how far each finger is closed, from the index on, 1 a fist; x4 the thumb; fan: how far they spread."""
    side, along, p0 = W.col[0].xyz, W.col[1].xyz, palm(W, near)
    out = {}
    for i, (o, start, long) in enumerate(FINGERS):
        a = Matrix.Rotation(math.radians(P[x + "fan"] * (1.5 - i) / 1.5) * (1 if near else -1), 3, p0)
        d, s = a @ along, a @ side
        p = W.translation + side * o + along * start
        for j in range(3):
            t = math.radians(BEND[j] * P[f"{x}{i}"])
            pp = (p0 - d * p0.dot(d)).normalized() if abs(p0.dot(d)) < .99 else None
            axis = s.normalized()
            q = Matrix.Rotation(t, 3, axis) @ d
            r = Matrix.Rotation(-t, 3, axis) @ d
            nrm = _turned(d, axis, p0)
            d = q if nrm > 0 else r
            out[f"{x}g{i}{j}"] = rig.frame(p, d, s)
            p = p + d * long * JOINT[j]
    c = P[x + "4"]
    d = (along * (.80 + .1 * c) + side * (.62 - .50 * c) + p0 * (.12 + .70 * c)).normalized()
    p = W.translation + side * .050 + along * .040 + p0 * .010
    for j, l in enumerate((.075, .070)):
        s = (side - d * d.dot(side)).normalized()
        out[f"{x}g4{j}"] = rig.frame(p, d, s)
        p = p + d * l
        d = (d + along * .20 - side * .75 * c + p0 * .10 * c).normalized()
    return out


def _turned(d, axis, p0):
    """Which way a finger closes: about its axis, so that the straight one goes to the palm."""
    return (Matrix.Rotation(.1, 3, axis) @ _turned.straight).dot(p0) if _turned.straight else 1


_turned.straight = None


def _finger(name):
    x = name[0]

    def place(P, D, T):
        W = T["handN" if x == "n" else "handF"]
        _turned.straight = W.col[1].xyz.copy()
        if fingers.kept[0] is not T or fingers.kept[1] != x:
            Q = P
            if x == "f" and P["hold"] > .5:
                Q = {**P, "f0": .93, "f1": .96, "f2": 1.0, "f3": 1.04, "f4": .95, "ffan": 0}
            fingers.kept = (T, x, fingers(W, Q, x, x == "n"))
        return fingers.kept[2][name]
    return place


fingers.kept = (None, None, None)


def _lay(which):
    def place(P, D, T):
        a = math.radians(P["la"])
        return rig.frame(V((P["lx"], 0, P["lz"])) + V((math.cos(a), 0, math.sin(a))) * which, (math.cos(a), 0, math.sin(a)), (0, 1, 0))
    return place


NAMES = [f"{x}g{i}{j}" for x in "nf" for i in range(4) for j in range(3)] + [f"{x}g4{j}" for x in "nf" for j in range(2)]
EXACT = ["butt", "hammer", "hammerlow", "hammerrust", "lid", "lash"]
for _i, (_, _, _k, _) in enumerate(HANDLES):
    EXACT = [f"{p}{_i}" for p in (("tang", "tanglow", "guard", "wrap", "wraplow", "turns", "knob", "glint") if _k == "sword" else ("tang", "tanglow", "stock", "wrap", "wraplow", "turns", "pin", "glint"))] + EXACT
D = dict(rig.BASE_DIMS, hip=.98, armed="F", tails=(), blade=LIFT + .046, apart=EXACT, exact=EXACT, free=("fan", "q0", "q1", "q2", "q3", "q4", "lid", "lx", "lz", "la"))
D["more"] = dict(shell=_all, **{f"k{i}": _handle(i) for i in range(5)}, **{f"eye{i}": _pick("eye", i, "eye") for i in range(EYES)}, **{f"brow{i}": _pick("brow", i, "brow") for i in range(BROWS)},
                 **{f"mouth{i}": _pick("mouth", i, "mouth") for i in range(MOUTHS)}, lidb=_lid, lay=_lay(0), layb=_lay(.5), **{n: _finger(n) for n in NAMES})
D["points"] = dict(lay=("lay", 0, 0, 0), lay1=("layb", 0, 0, 0), hammer=("weapon", 0, LIFT, 0), face=("weapon", 0, LIFT, FACE), palmN=("handN", 0, .115, 0), palmF=("handF", 0, .115, 0), mouth=("head", 0, .02, .17))
_c = turn(IDLE["hpitch"] + IDLE["spitch"])
_h = KNEE + V((-math.cos(math.radians(24)), 0, math.sin(math.radians(24)))) * THIGH
_p = _h + turn(IDLE["hpitch"]) @ V((0, 0, SP0)) + turn(IDLE["hpitch"] + IDLE["spitch"] / 2) @ V((0, 0, SP1))
REL = rig.frame(_p, _c @ V((0, 0, 1)), _c @ V((0, 1, 0))).inverted() @ Matrix.Translation(SHELL)
SHELL0 = (Matrix.Translation(SHELL) @ _c.to_4x4()).inverted()
T0 = rig.solve(IDLE, D)
for _b in D["more"]:                                     # whatever waits outside the picture is modelled where it will be wanted
    if _b[:-1] in ("eye", "brow", "mouth") or _b == "lidb":
        T0[_b] = T0["head"].copy()
REST = rig.rest_frames(D)

C = dict(skin=("#E2A474", "#936045"), cloth=("#4A413F", "#282423"), shell=("#534C4C", "#332E2E"), rust=("#8A7264", "#5E4C42"), boot=("#49403E", "#262221"), iron=("#5E5352", "#322C2B"), handle=("#564B48", "#332D2B"),
         yellow=("#F4C71E", "#B4921F"), eye=("#1D1718", "#1D1718"), white=("#E8DED4", "#E8DED4"), brow=("#3D3531", "#3D3531"), inner=("#936045", "#936045"), low=("#322C2B", "#322C2B"), ylow=("#C49C1C", "#C49C1C"),
         line=("#171316", "#171316"), teeth=("#EFE6DC", "#EFE6DC"), lidskin=("#E2A474", "#E2A474"))


# ------------------------------------------------------------------ shapes, all in the place they have in the picture
def soft(s, w):
    u = min(max((s + w) / (2 * w), 0), 1)
    return u * u * (3 - 2 * u)


def fix(ob, arm, weights):
    """Binds a part that is modelled in the pose IDLE. weights: a bone, or a function from a place to {bone: share}."""
    M = {b: T0[b] @ REST[b].inverted() for b in REST}
    n = len(ob.data.vertices)
    if isinstance(weights, str):
        ob.data.transform(M[weights].inverted())
        return rig.bind(ob, arm, weights)
    w = {}
    for i, v in enumerate(ob.data.vertices):
        share = weights(v.co.copy())
        total = sum(share.values())
        S = Matrix(((0,) * 4,) * 4)
        for b, q in share.items():
            q /= total
            w.setdefault(b, [0.0] * n)[i] = q
            S = S + M[b] * q
        v.co = S.inverted() @ v.co
    return rig.bind(ob, arm, w)


def hull(rows, n=32, k=5, e=1.0):
    """A body between its two outlines. rows: (one side x, z, the other side x, z, half its depth, middle of its depth), from one end to the other."""
    rows = im_resample(rows, k)
    rings = []
    for ax, az, bx, bz, hw, cy in rows:
        rings.append([((ax + bx) / 2 + (bx - ax) / 2 * math.cos(t), cy + hw * math.copysign(abs(math.sin(t)) ** e, math.sin(t)), (az + bz) / 2 + (bz - az) / 2 * math.cos(t)) for t in (math.tau * j / n for j in range(n))])
    return im.loft(rings)


im_resample = fg.resample


def part(name, geo, mat, arm, weights, smooth=True):
    ob = im.mesh_object(name, *geo, mat, smooth=smooth)
    bpy.context.view_layer.objects.active = ob
    return fix(ob, arm, weights)


def chain(*steps):
    """Weights along a chain. steps: (bone, joint after which the next one begins, direction there, how soft), and the last bone alone."""
    def w(v):
        out, rest = {}, 1.0
        for q in steps[:-1]:
            b, j, d, s = q
            u = soft((v - V(j)).dot(V(d).normalized()), s)
            out[b] = out.get(b, 0) + rest * (1 - u)
            rest *= u
            if rest < 1e-4:
                break
        if rest > 1e-4:
            out[steps[-1]] = out.get(steps[-1], 0) + rest
        return out
    return w


def arm_weights(tag, wide=.07):
    s, e, w = (T0[b + tag].translation for b in ("uarm", "farm", "hand"))
    d = ((e - s).normalized() + (w - e).normalized()).normalized()
    return chain(("uarm" + tag, e, d, wide), "farm" + tag)


HEAD = [(1.379, .372, .290, .030), (1.390, .400, .255, .062), (1.415, .410, .200, .094), (1.450, .413, .155, .118), (1.480, .418, .125, .136), (1.510, .420, .105, .150), (1.540, .414, .097, .157), (1.570, .410, .091, .161),
        (1.600, .416, .093, .163), (1.630, .411, .102, .160), (1.660, .396, .117, .150), (1.690, .372, .143, .128), (1.712, .340, .176, .098), (1.726, .300, .215, .052)]      # height, front, back, half width


HEAD = fg.resample(HEAD, 3)
NOSE = [(1.482, 0), (1.490, .004), (1.500, .016), (1.510, .0225), (1.520, .0215), (1.532, .017), (1.546, .010), (1.560, .004), (1.572, 0)]                  # height, how far it stands out


def skin(t, z, out=0.0):
    k = min(max(sum(z > r[0] for r in HEAD[1:-1]), 0), len(HEAD) - 2)
    u = (z - HEAD[k][0]) / (HEAD[k + 1][0] - HEAD[k][0])
    f, b, w = (HEAD[k][i] + (HEAD[k + 1][i] - HEAD[k][i]) * u for i in (1, 2, 3))
    a = math.radians(t)
    m = b + (f - b) * .50
    c = math.cos(a)
    n = 0.0
    for (z0, d0), (z1, d1) in zip(NOSE, NOSE[1:]):
        if z0 <= z <= z1:
            n = (d0 + (d1 - d0) * (z - z0) / (z1 - z0)) * math.exp(-(t / 9.5) ** 2)
    return V((m + ((f - m) * math.copysign(abs(c) ** .92, c)) + n + out * c, (w + out) * math.copysign(abs(math.sin(a)) ** .92, math.sin(a)), z))


def spot(x, z, s):
    """The angle at which the head has this x in the picture. s: which side."""
    lo, hi = 0.0, 180.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if skin(mid, z).x > x else (lo, mid)
    return s * (lo + hi) / 2


# the shell: its outline and its near rim, from the neck to the tip
OUT = [(600, 262), (560, 264), (520, 272), (480, 287), (440, 310), (400, 338), (360, 375), (320, 415), (290, 460), (262, 520), (245, 580), (236, 640), (233, 690), (238, 745), (250, 800), (270, 860), (295, 915), (330, 965), (372, 1010)]
RIM = [(598, 300), (575, 322), (550, 340), (520, 362), (495, 390), (472, 420), (453, 452), (437, 486), (426, 520), (418, 555), (413, 595), (410, 635), (407, 675), (403, 715), (400, 755), (396, 800), (391, 850), (385, 910), (378, 1006)]
WIDE = [.13, .17, .21, .25, .285, .31, .33, .345, .355, .36, .362, .36, .355, .345, .33, .30, .26, .20, .10]


def cell(p):
    return (p[0] - 560) / 698, (1268 - p[1]) / 698


def on_shell(t, u, out=0.0):
    """A place on the shell. t: 0 at the neck to 1 at its tip, u: 0 the near rim, 1 its back, 2 the far rim."""
    k = min(max(t, 0), 1) * (len(OUT) - 1)
    i = min(int(k), len(OUT) - 2)
    f = k - i
    mix = lambda a: tuple(p + (q - p) * f for p, q in zip(a[i], a[i + 1]))
    (ox, oz), (rx, rz) = cell(mix(OUT)), cell(mix(RIM))
    w = WIDE[i] + (WIDE[i + 1] - WIDE[i]) * f
    a = math.radians(-90 + 90 * u)
    d = V((ox - rx, 0, oz - rz)).normalized()
    return V((rx + (ox - rx) * math.cos(a), w * math.sin(a), rz + (oz - rz) * math.cos(a))) + (d * math.cos(a) + V((0, 1, 0)) * math.sin(a)) * out


def patch(name, mat, arm, poly, bone="shell", place=None, out=.004, n=8):
    """A flat piece that lies on something round. poly: its corners as (t, u) on the shell, or whatever `place` takes."""
    from mathutils.geometry import delaunay_2d_cdt
    pts = []
    for (a0, b0), (a1, b1) in zip(poly, poly[1:] + poly[:1]):
        pts += [V((a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * i / n)) for i in range(n)]
    q = delaunay_2d_cdt(pts, [], [list(range(len(pts)))], 1, 1e-7)
    v, f = [tuple(p) for p in q[0]], [tuple(t) for t in q[2]]
    for _ in range(2):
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
    place = place or on_shell
    return part(name, ([place(a, b, out) for a, b in v], f), mat, arm, bone, smooth=False)


def flat(name, mat, arm, at, polys, y0, y1, bone):
    """Plates in the plane of the picture on a bone of their own. polys: outlines in (along, up) of that bone, or a list of them."""
    polys = polys if isinstance(polys[0], list) else [polys]
    v, f = [], []
    M = T0[at]
    for p in polys:
        a, b = im.prism([(0 + x, z) for x, z in p], y0, y1)
        f += [tuple(i + len(v) for i in q) for q in b]
        v += a
    # along the bone is its y, up is minus its z; in the prism x is along and z is up
    v = [M @ V((y, x, -z)) for x, y, z in v]
    return part(name, (v, f), mat, arm, bone, smooth=False)


def disc(r, n=22, cx=0.0, cz=0.0, e=1.0):
    return [(cx + r * math.cos(math.tau * i / n), cz + r * e * math.sin(math.tau * i / n)) for i in range(n)]


def build():
    m = fg.colours("ku_", C, far=("skin", "cloth", "boot"))
    for k, like in dict(sleeve="cloth", cuff="cloth", cuffF="cloth", pad="cloth", sash="cloth", torso="cloth", collar="cloth", calf="cloth", calfF="cloth", band="cloth", bandF="cloth", thumb="skin", thumbF="skin",
                        sole="boot", soleF="boot", hammer="iron", guard="iron", knob="iron", tang="handle", stock="iron").items():
        m[k] = im.ink_material("ku_" + k, *C[like], part="ku_" + k)
    for k in ("eye", "white", "brow", "inner", "low", "ylow", "line", "turns", "mark0", "mark1", "rust", "lidskin"):           # small flat marks have no line of their own
        m[k] = im.ink_material("ku_" + k, *C[{"mark0": "rust", "mark1": "rust", "turns": "line"}.get(k, k)], part={"turns": "ku_yellow", "low": "ku_hammer", "line": "ku_sash", "white": "ku_skin", "eye": "ku_skin", "brow": "ku_skin", "lidskin": "ku_skin", "inner": "ku_ear", "rust": "ku_shell", "ylow": "ku_yellow", "mark0": "ku_sleeve", "mark1": "ku_cloth"}.get(k, "ku_" + k),
                               emissive=k not in ("rust", "mark0", "mark1"), weight=0.0)
    m["head"] = im.ink_material("ku_head", *C["skin"], part="ku_skin", bias=-.62)
    m["neck"] = im.ink_material("ku_neck", *C["skin"], part="ku_skin")
    m["hand"], m["handF"], m["stub"] = m["skin"], m["skinF"], m["tang"]
    m["skin"] = m["hand"] = im.ink_material("ku_arm", *C["skin"], part="ku_arm")
    m["ear"] = im.ink_material("ku_ear", *C["skin"], part="ku_ear", bias=-.62)
    arm, rest, parent = rig.build_armature("KuriRig", D)
    up = lambda b: T0[b].col[1].xyz

    # legs: the shins and boots lie still, the thigh turns about the knee
    for tag, sd, F, dx in (("F", 1, "F", .010), ("N", -1, "", 0)):
        y = sd * HIPY
        H, K = T0["thigh" + tag].translation, KNEE + V((0, y, 0))
        d = (K - H).normalized()
        thigh = [(-.268, .345, -.235, .50, .08, y), (-.268, .285, -.10, .575, .150, y), (-.18, .215, .10, .585, .172, y), (-.02, .180, .28, .555, .180, y), (.14, .160, .420, .485, .180, y), (.30, .145, .525, .415, .176, y), (.43, .115, .604, .350, .166, y),
                 (.535, .070, .650, .268, .142, y), (.600, .070, .664, .200, .080, y)]
        part("thigh" + tag, hull([(a + dx, b, c + dx, e_, h, q) for a, b, c, e_, h, q in thigh]), m["cloth" + F], arm, chain(("hips", H - d * .02, d, .24), "thigh" + tag))
        calf = [(.585, .012, .640, .110, .070, y), (.50, .002, .575, .170, .135, y), (.30, .002, .30, .225, .150, y), (.10, .003, .08, .232, .148, y), (-.05, .008, -.075, .228, .132, y), (-.075, .010, -.105, .222, .122, y)]
        part("calf" + tag, hull([(a + dx, b, c + dx, e_, h, q) for a, b, c, e_, h, q in calf]), m["calf" + F], arm, "shin" + tag)
        part("band" + tag, hull([(-.065, .004, -.085, .226, .124, y), (-.075, .002, -.100, .232, .128, y), (-.120, .004, -.150, .226, .122, y), (-.128, .010, -.160, .215, .110, y)]), m["band" + F], arm, "shin" + tag)
        part("boot" + tag, hull([(-.110, .012, -.130, .205, .095, y), (-.19, .006, -.205, .232, .102, y), (-.265, .004, -.270, .256, .106, y), (-.330, .003, -.330, .216, .106, y), (-.385, .003, -.385, .160, .102, y), (-.390, .008, -.390, .150, .094, y)]), m["boot" + F], arm, "foot" + tag)
        part("sole" + tag, hull([(-.378, .001, -.374, .172, .104, y), (-.385, .000, -.380, .172, .110, y), (-.418, .004, -.412, .110, .108, y), (-.424, .016, -.420, .080, .098, y)]), m["sole" + F], arm, "foot" + tag)

    # the body: from the seat to the neck
    H, S, P, N = (T0[b].translation for b in ("hips", "spine", "chest", "neck"))
    trunk = chain(("hips", S + V((0, 0, .04)), (0, 0, 1), .10), ("spine", P + V((0, 0, .06)), (0, 0, 1), .14), "chest")
    body = [(-.250, .400, .290, .400, .22, 0), (-.262, .480, .322, .470, .245, 0), (-.255, .600, .312, .590, .250, 0), (-.245, .690, .312, .672, .255, 0), (-.235, .790, .362, .745, .270, 0), (-.225, .910, .400, .870, .285, 0), (-.20, 1.040, .419, .990, .290, 0),
            (-.150, 1.160, .410, 1.090, .280, 0), (-.085, 1.275, .378, 1.180, .245, 0), (-.025, 1.360, .338, 1.245, .165, 0), (.010, 1.385, .320, 1.275, .125, 0)]
    part("torso", hull(body, 40), m["torso"], arm, trunk)
    part("sash", hull([(-.252, .535, .318, .518, .250, 0), (-.262, .545, .326, .524, .262, 0), (-.262, .600, .324, .585, .266, 0), (-.258, .660, .326, .645, .264, 0), (-.246, .672, .316, .656, .250, 0)], 40), m["sash"], arm, trunk)
    ring = lambda z0, z1, w: [(-.264, z0 + .012, .328, z0, w, 0), (-.262, z1 + .012, .327, z1, w, 0)]
    part("fold", hull(ring(.578, .584, .268), 40, 1), m["line"], arm, trunk)

    # the shell, one bowl of iron, and the rust along its edges
    nt, nu = 54, 36
    co = [tuple(on_shell(i / nt, 2 * j / nu)) for i in range(nt + 1) for j in range(nu + 1)]
    fc = [(i * (nu + 1) + j, i * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j + 1, (i + 1) * (nu + 1) + j) for i in range(nt) for j in range(nu)]
    a, b, c = (V(co[k]) for k in fc[(nt // 2) * nu + nu // 2][:3])
    if (b - a).cross(c - a).x > 0:
        fc = [q[::-1] for q in fc]
    ob = part("shell", (co, fc), m["shell"], arm, "shell")
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = .024, -1                    # inwards
    # what is under it: a quilted pad, so that nothing gapes between his back and the iron
    co = []
    for i in range(nt + 1):
        r = [on_shell(i / nt, u, -.018) for u in (0, 1, 2)]
        for j in range(nu + 1):
            a = math.pi * j / nu
            co.append(tuple(r[0].lerp(r[2], (1 - math.cos(a)) / 2) + V((.125 * math.sin(a) * math.sin(math.pi * min(i / nt * 1.05, 1)), 0, 0))))
    part("pad", (co, fc[:]), m["pad"], arm, "shell")
    patch("rust0", m["rust"], arm, [(.10, .06), (.18, .10), (.21, .20), (.30, .12), (.33, .22), (.40, .07), (.44, .05), (.36, .02), (.22, .015), (.12, .02)], out=.006)
    patch("rust1", m["rust"], arm, [(.17, .80), (.22, .70), (.27, .78), (.31, .74), (.35, .90), (.30, .97), (.20, .96)], out=.006)
    patch("rust2", m["rust"], arm, [(.55, .86), (.60, .78), (.64, .82), (.69, .74), (.72, .86), (.66, .95), (.57, .95)], out=.006)
    patch("rust3", m["rust"], arm, [(.77, .78), (.80, .60), (.84, .74), (.90, .55), (.92, .72), (.95, .66), (.95, .88), (.80, .93)], out=.006)

    # the arms
    near = [(.035, 1.312, .150, 1.300, .055, -.285), (-.045, 1.255, .235, 1.225, .125, -.300), (-.105, 1.150, .285, 1.120, .152, -.315), (-.116, 1.050, .282, 1.040, .158, -.325), (-.105, .940, .250, .940, .152, -.335), (-.085, .850, .228, .870, .146, -.345), (-.062, .770, .215, .800, .128, -.350)]
    part("sleeveN", hull(near), m["sleeve"], arm, arm_weights("N"))
    part("cuffN", hull([(-.060, .790, .214, .815, .128, -.350), (-.075, .800, .226, .826, .152, -.350), (-.062, .725, .232, .786, .158, -.355), (-.034, .658, .226, .744, .148, -.352), (-.018, .668, .206, .748, .120, -.350)]), m["cuff"], arm, arm_weights("N", .05))
    part("foreN", hull([(-.018, .690, .195, .765, .098, -.350), (.022, .598, .238, .695, .104, -.340), (.092, .528, .268, .618, .094, -.330), (.170, .470, .290, .555, .078, -.315), (.238, .428, .318, .520, .056, -.300), (.290, .425, .345, .500, .038, -.320)]), m["skin"], arm, arm_weights("N", .05))
    far = [(.030, 1.300, .190, 1.270, .070, .285), (-.060, 1.150, .265, 1.215, .135, .310), (.040, .960, .325, 1.080, .148, .335), (.160, .820, .375, .985, .146, .350), (.270, .730, .410, .960, .135, .345)]
    part("sleeveF", hull(far), m["clothF"], arm, arm_weights("F"))
    part("cuffF", hull([(.255, .745, .395, .955, .128, .350), (.270, .705, .402, .975, .150, .348), (.360, .690, .440, .985, .150, .335), (.462, .700, .456, .974, .140, .310), (.462, .725, .448, .950, .112, .310)]), m["cuffF"], arm, arm_weights("F", .05))
    part("foreF", hull([(.440, .740, .420, .945, .096, .310), (.530, .738, .490, .966, .100, .265), (.596, .800, .548, .990, .084, .215), (.612, .900, .575, 1.000, .050, .180), (.640, .955, .612, 1.022, .030, .160)]), m["skinF"], arm, arm_weights("F", .05))
    for x, tag, F in (("n", "N", ""), ("f", "F", "F")):
        W = T0["hand" + tag]
        sg = 1 if x == "n" else -1
        q = lambda s, a, p, W=W, sg=sg: W @ V((s, a, p * sg))          # beside the middle to the thumb, along the hand, out of the palm
        secs = [((-.008, .048, .040), 0), ((.030, .060, .044), 0), ((.075, .072, .043), .004), ((.115, .072, .037), .004), ((.140, .062, .026), .002)]
        rings = [[q(c + hw * math.cos(t), a, hh * math.sin(t)) for t in (math.tau * j / 24 for j in range(24))] for (a, hw, hh), c in [((-.050, .044, .038), 0)] + secs]
        part("hand" + tag, im.loft(rings), m["hand" + F], arm, "hand" + tag)
        part("ball" + tag, im.ellipsoid(tuple(q(.040, .050, .018)), (.040, .040, .040), 20, 12), m["hand" + F], arm, "hand" + tag)
        for i, (_, _, long) in enumerate(FINGERS):
            for j in range(3):
                G = T0[f"{x}g{i}{j}"]
                a, d, l = G.translation, G.col[1].xyz, long * JOINT[j]
                r0, r1 = (.0215, .0200, .0180)[j], (.0200, .0180, .0080)[j]
                mat = im.ink_material(f"ku_f{x}{i}", *C["skin"], part=f"ku_f{x}{i}") if j == 0 else mat
                part(f"{x}g{i}{j}", im.sweep([a - d * .010, a, a + d * l * .55, a + d * (l - .004), a + d * (l + .004)], [r0 * .9, r0, (r0 + r1) / 2 + (.004 if j == 2 else 0), r1 + (.005 if j == 2 else 0), r1], 12), mat, arm, f"{x}g{i}{j}")
        for j, l in enumerate((.075, .070)):
            G = T0[f"{x}g4{j}"]
            a, d = G.translation, G.col[1].xyz
            part(f"{x}g4{j}", im.sweep([a - d * .015, a, a + d * l * .6, a + d * (l - .006), a + d * l], [.024, .0255, .0225, (.021, .015)[j], (.018, .006)[j]], 12), m["thumb" + F], arm, f"{x}g4{j}")

    # collar, neck, head
    part("collar", hull([(-.020, 1.352, .345, 1.225, .150, 0), (-.012, 1.375, .342, 1.240, .158, 0), (.012, 1.415, .330, 1.272, .146, 0), (.032, 1.425, .324, 1.278, .138, 0), (.045, 1.410, .312, 1.270, .125, 0)], 36, 3), m["collar"], arm, chain(("chest", (.15, 0, 1.30), (.3, 0, 1), .06), "neck"))
    part("neckskin", hull([(.050, 1.330, .285, 1.230, .105, 0), (.074, 1.420, .298, 1.310, .104, 0), (.100, 1.500, .330, 1.385, .100, 0), (.130, 1.560, .340, 1.450, .090, 0)], 30), m["neck"], arm, chain(("neck", (.20, 0, 1.42), (.3, 0, 1), .05), "head"))
    ts = [0, 3, 6, 9, 13, 18, 25, 33, 42, 52, 62, 72, 82, 92, 104, 116, 128, 140, 152, 166]
    ts = ts + [180] + [-t for t in ts[:0:-1]]
    rows = sorted({round(r[0], 4) for r in HEAD} | {z for z, _ in NOSE})
    part("headskin", im.loft([[skin(t, z) for t in ts] for z in rows]), m["head"], arm, "head")

    def draw(name, mat, bone, poly, s, out=.005):
        """poly: its corners as they stand in the picture, x and z. s: the side of the head."""
        q = [(spot(x, z, s), z) for x, z in poly]
        patch(name, mat, arm, q, bone, lambda t, z, o: skin(t, z, o), out, 5)
    for s in (-1, 1):
        t = "ab"[s > 0]
        part("ear" + t, im.ellipsoid((.210, .158 * s, 1.518), (.050, .020, .082), 22, 12), m["ear"], arm, "head")
        part("concha" + t, im.ellipsoid((.219, .172 * s, 1.522), (.024, .012, .044), 16, 10), m["inner"], arm, "head")
        # 0 open and calm, 1 looking down, 2 closed, 3 closed and glad, 4 wide open
        draw("eyw0" + t, m["white"], "eye0", [(.352, 1.556), (.366, 1.576), (.392, 1.586), (.388, 1.545), (.370, 1.548)], s)
        draw("eyi0" + t, m["eye"], "eye0", [(.374, 1.582), (.391, 1.586), (.389, 1.546), (.376, 1.547)], s, .007)
        draw("eyl0" + t, m["eye"], "eye0", [(.346, 1.553), (.362, 1.580), (.388, 1.594), (.398, 1.590), (.394, 1.582), (.368, 1.572), (.352, 1.555)], s, .008)
        draw("eyw1" + t, m["white"], "eye1", [(.356, 1.551), (.372, 1.563), (.390, 1.565), (.388, 1.545), (.372, 1.545)], s)
        draw("eyi1" + t, m["eye"], "eye1", [(.374, 1.563), (.390, 1.565), (.389, 1.544), (.376, 1.545)], s, .007)
        draw("eyl1" + t, m["eye"], "eye1", [(.346, 1.548), (.366, 1.567), (.392, 1.572), (.397, 1.565), (.370, 1.558), (.350, 1.543)], s, .008)
        draw("eyl2" + t, m["eye"], "eye2", [(.346, 1.560), (.366, 1.548), (.392, 1.547), (.392, 1.555), (.368, 1.558), (.349, 1.567)], s, .008)
        draw("eyl3" + t, m["eye"], "eye3", [(.344, 1.548), (.358, 1.566), (.376, 1.571), (.394, 1.558), (.390, 1.551), (.375, 1.561), (.360, 1.556), (.350, 1.543)], s, .008)
        draw("eyw4" + t, m["white"], "eye4", [(.349, 1.556), (.364, 1.584), (.393, 1.594), (.389, 1.541), (.368, 1.543)], s)
        draw("eyi4" + t, m["eye"], "eye4", [(.374, 1.588), (.391, 1.591), (.389, 1.546), (.376, 1.547)], s, .007)
        draw("eyl4" + t, m["eye"], "eye4", [(.343, 1.553), (.359, 1.587), (.388, 1.602), (.398, 1.597), (.394, 1.590), (.366, 1.579), (.349, 1.555)], s, .008)
        # 0 calm, 1 up, 2 sorry: the inner end up, 3 firm: the inner end down
        for i, pts in enumerate(([(.332, 1.607), (.350, 1.628), (.378, 1.638), (.403, 1.632), (.402, 1.621), (.372, 1.622), (.350, 1.612)], [(.330, 1.622), (.348, 1.645), (.376, 1.655), (.401, 1.648), (.400, 1.638), (.370, 1.640), (.348, 1.629)],
                                 [(.330, 1.598), (.352, 1.612), (.380, 1.638), (.401, 1.652), (.403, 1.640), (.384, 1.622), (.354, 1.600)], [(.334, 1.622), (.352, 1.633), (.380, 1.622), (.406, 1.602), (.402, 1.593), (.374, 1.609), (.352, 1.618)])):
            draw(f"brow{i}{t}", m["brow"], f"brow{i}", pts, s, .007)
        # 0 a small smile, 1 a broad shy one, 2 sorry, 3 pressed together
        for i, pts in enumerate(([(.362, 1.476), (.380, 1.466), (.412, 1.464), (.420, 1.4655), (.420, 1.4605), (.380, 1.461), (.358, 1.473)], [(.346, 1.484), (.366, 1.466), (.400, 1.460), (.420, 1.462), (.420, 1.456), (.396, 1.452), (.362, 1.459), (.342, 1.481)],
                                 [(.364, 1.452), (.384, 1.463), (.420, 1.4655), (.420, 1.4605), (.386, 1.457), (.367, 1.448)], [(.368, 1.462), (.390, 1.4655), (.420, 1.4650), (.420, 1.4585), (.390, 1.4590), (.368, 1.4575)])):
            draw(f"mouth{i}{t}", m["eye"], f"mouth{i}", pts, s, .006)
    # the face when it is turned to us. The marks above are right from the side only; here both eyes are seen
    def full(name, mat, bone, poly, s=1, out=.006):
        """poly: its corners as (angle from the middle of the face, height). s: which half."""
        patch(name, mat, arm, [(s * a, z) for a, z in poly], bone, lambda t, z, o: skin(t, z, o), out, 5)
    for s in (-1, 1):
        t = "ab"[s > 0]
        full("fyw5" + t, m["white"], "eye5", [(14, 1.560), (22, 1.577), (32, 1.578), (41, 1.558), (32, 1.547), (20, 1.547)], s)      # 5 open
        full("fyi5" + t, m["eye"], "eye5", [(21, 1.580), (33, 1.581), (32, 1.547), (22, 1.547)], s, .008)
        full("fyl5" + t, m["eye"], "eye5", [(11, 1.557), (21, 1.583), (33, 1.585), (45, 1.556), (43, 1.550), (32, 1.574), (22, 1.573), (13, 1.553)], s, .009)
        full("fyl6" + t, m["eye"], "eye6", [(11, 1.547), (19, 1.568), (29, 1.573), (39, 1.565), (46, 1.545), (43, 1.541), (36, 1.556), (28, 1.563), (20, 1.558), (13, 1.543)], s, .009)      # 6 closed and glad
        full("frow4" + t, m["brow"], "brow4", [(9, 1.632), (22, 1.647), (38, 1.642), (50, 1.622), (37, 1.631), (22, 1.635), (10, 1.622)], s, .008)      # 4 calm
        full("frow5" + t, m["brow"], "brow5", [(8, 1.655), (12, 1.657), (26, 1.632), (48, 1.606), (46, 1.601), (25, 1.620), (9, 1.644)], s, .008)      # 5 sorry
        for b in ("eye5", "eye6"):
            full(f"fnose{b}{t}", m["eye"], b, [(2, 1.5015), (8, 1.5035), (11, 1.511), (13, 1.510), (9, 1.499), (2, 1.4975)], s, .007)
    full("fmouth4", m["eye"], "mouth4", [(-33, 1.483), (-20, 1.466), (0, 1.460), (20, 1.466), (33, 1.483), (35, 1.480), (21, 1.459), (0, 1.453), (-21, 1.459), (-35, 1.480)])      # 4 smile
    full("fmouth5", m["eye"], "mouth5", [(-26, 1.450), (-13, 1.462), (0, 1.465), (13, 1.462), (26, 1.450), (24, 1.447), (12, 1.456), (0, 1.459), (-12, 1.456), (-24, 1.447)])      # 5 sorry
    # the lid that comes down for a blink, in the pose of the picture only: exact, laid on
    patch("lid", m["lidskin"], arm, [(spot(x, z, -1), z) for x, z in [(.340, 1.546), (.347, 1.572), (.362, 1.590), (.378, 1.596), (.391, 1.592), (.390, 1.542), (.372, 1.534), (.350, 1.538)]], "lidb", lambda t, z, o: skin(t, z, o), .012, 3)
    patch("lash", m["eye"], arm, [(spot(x, z, -1), z) for x, z in [(.341, 1.566), (.362, 1.549), (.390, 1.547), (.390, 1.557), (.366, 1.560), (.345, 1.573)]], "lidb", lambda t, z, o: skin(t, z, o), .014, 3)

    # small worn places on his clothes
    def on_part(name, mat, x, z, y, bone, pts):
        part(name, ([(x + a, y, z + b) for a, b in pts], [tuple(range(len(pts)))]), mat, arm, bone, smooth=False)
    on_part("tear0", m["mark0"], .200, 1.075, -.478, "uarmN", [(-.036, .040), (-.010, .020), (.004, .024), (.010, .004), (.036, -.036), (.004, -.012), (-.004, .004)])
    on_part("tear1", m["mark1"], .255, .320, -.352, "thighN", [(-.036, -.022), (-.002, .010), (.000, -.004), (.050, .018), (.012, -.014), (.008, -.002)])

    # the hammer
    A = "weapon"
    flat("stub", m["stub"], arm, A, [(-.095, -.0250), (.115, -.0250), (.115, .0250), (-.095, .0250)], -.020, .020, A)
    flat("butt", m["tang"], arm, A, [(-BUTT, -.020), (-BUTT + .008, -.0265), (LIFT - .02, -.0250), (LIFT - .02, .0250), (-BUTT + .008, .0265), (-BUTT, .020)], -.018, .018, A)
    h, w = .046, FACE
    flat("hammer", m["hammer"], arm, A, [(LIFT + a, b) for a, b in ((-h + .004, -w + .010), (-h, -w + .022), (-h, w - .022), (-h + .004, w - .010), (h - .010, w - .002), (h - .002, w - .016), (h, 0), (h - .002, -w + .016), (h - .010, -w + .002))], -.040, .040, A)
    flat("hammerlow", m["low"], arm, A, [(LIFT + a, b) for a, b in ((-h + .003, -w + .014), (-h + .002, w - .014), (-h + .014, w - .020), (-h + .012, 0), (-h + .015, -w + .012))], -.044, -.041, A)
    flat("hammerrust", m["rust"], arm, A, [[(LIFT + a, b) for a, b in ((h - .008, -w + .010), (h - .008, w * .15), (h - .020, w * -.10), (h - .018, -w * .45), (h - .040, -w * .62), (-h + .020, -w * .78), (-h + .016, -w + .008))],
                                                [(LIFT + a, b) for a, b in ((h - .010, w - .008), (h - .010, w * .72), (h - .026, w * .78), (h - .034, w - .008))]], -.044, -.041, A)

    # five handles, never a blade: a guard, yellow cloth wound round, an iron end
    for i, (_, _, kind, k) in enumerate(HANDLES):
        A = f"k{i}"
        q = lambda pts: [(a * k, b * k) for a, b in pts]
        if kind == "sword":
            flat(f"tang{i}", m["tang"], arm, A, q([(-.090, -.036), (.080, -.034), (.080, .034), (-.090, .036)]), -.014, .014, A)
            flat(f"guard{i}", m["guard"], arm, A, q([(.066, -.088), (.072, -.097), (.090, -.097), (.097, -.088), (.099, 0), (.097, .088), (.090, .097), (.072, .097), (.066, .088), (.064, 0)]), -.030, .030, A)
            wrap = [(.099, -.031), (.180, -.027), (.262, -.023), (.262, .023), (.180, .027), (.099, .031)]
            flat(f"knob{i}", m["knob"], arm, A, q(disc(.043, 24, .300)), -.032, .032, A)
            long, r = (.099, .262), lambda a: .031 - (a - .099) * .049
        else:
            flat(f"tang{i}", m["tang"], arm, A, q([(-.080, -.040), (.070, -.040), (.070, .040), (-.080, .040)]), -.014, .014, A)
            wrap = [(.048, -.047), (.110, -.052), (.164, -.049), (.205, -.038), (.168, .030), (.097, .033), (.047, .030)]
            flat(f"stock{i}", m["stock"], arm, A, q([(.203, -.038), (.230, -.026), (.253, -.009), (.264, .012), (.262, .036), (.241, .086), (.219, .096), (.203, .080), (.209, .048), (.166, .030)]), -.016, .016, A)
            flat(f"pin{i}", m["low"], arm, A, q(disc(.0085, 14, .222, .014)), -.024, -.017, A)
            long, r = (.052, .180), lambda a: .046 - (a - .055) * .06
        flat(f"wrap{i}", m["yellow"], arm, A, q(wrap), -.024, .024, A)
        a = math.radians(HANDLES[i][1])
        lo = -1 if .45 * math.sin(a) + .80 * math.cos(a) > 0 else 1              # the side away from the light lies in shade
        flat(f"wraplow{i}", m["ylow"], arm, A, q([(long[0], lo * r(long[0])), (long[1], lo * r(long[1])), (long[1], lo * r(long[1]) * .55), ((long[0] + long[1]) / 2, lo * r((long[0] + long[1]) / 2) * .45), (long[0], lo * r(long[0]) * .55)]), -.027, -.025, A)
        # the turns of the cloth: thin, a little bowed, none quite like the next
        n, lines, w = 4, [], .0036 / k
        for j in range(n):
            a = long[0] + (long[1] - long[0]) * (j + .35) / n
            t = (.012, .026, .010, .022)[j]
            row = lambda e: [(a + t * u + .006 * (1 - (2 * u - 1) ** 2) + e, r(a) * (2 * u - 1) * .985) for u in (0, .25, .5, .75, 1)]
            lines.append(q(row(-w) + row(w)[::-1]))
        flat(f"turns{i}", m["turns"], arm, A, lines, -.030, -.028, A)
        # light on the iron, from above and from the back, and the shadow under the guard
        g = math.radians(HANDLES[i][1])
        la, lb = -.45 * math.cos(g) + .80 * math.sin(g), .45 * math.sin(g) + .80 * math.cos(g)
        turned = math.atan2(lb, la)
        flat(f"tanglow{i}", m["low"], arm, A, q([(.012, -.034), (.075, -.034), (.075, .034), (.034, .034), (.030, .0), (.018, -.012)] if lo < 0 else [(.012, .034), (.075, .034), (.075, -.034), (.034, -.034), (.030, .0), (.018, .012)]), -.027, -.025, A)
        if kind == "sword":
            arc = [math.radians(v) for v in range(-80, 81, 10)]
            flat(f"glint{i}", m["rust"], arm, A, [q([(.300 + .0425 * math.cos(turned + v), .0425 * math.sin(turned + v)) for v in arc] + [(.300 + .0425 * (1 - .26 * math.cos(v)) * math.cos(turned + v), .0425 * (1 - .26 * math.cos(v)) * math.sin(turned + v)) for v in arc[::-1]]),
                                                  q([(.087, -.086), (.0965, -.086), (.0985, 0), (.0965, .086), (.087, .086), (.089, 0)])], -.036, -.034, A)
        else:
            flat(f"glint{i}", m["rust"], arm, A, q([(.205, -.038), (.230, -.026), (.253, -.009), (.264, .012), (.262, .036), (.254, .034), (.255, .014), (.246, -.003), (.226, -.018), (.205, -.029)] if lo > 0 else
                                                  [(.264, .012), (.262, .036), (.241, .086), (.219, .096), (.219, .087), (.235, .080), (.253, .034), (.255, .012)]), -.027, -.025, A)
    return arm, rest, parent, D
