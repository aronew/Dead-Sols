"""Continuity Clerk: very tall and thin, a long dark robe with a pale half cape, black steel arms, a bronze seal. Rough model for posing.

He stands turned a little to the viewer. The NEAR hand always holds the rim of the seal, behind him; it never lets go. The FAR hand, in
front of him, does everything else: it calls up the wall. Lengths of the poses are cells.

Everything loose is moved by clips_clerk.py, which works out where it lags behind and writes it into the pose: the robe hangs on strands
round the waist, a pale panel shows in its slit, the hair has a few locks, the cape and the seal swing. Here they only become bones.
"""
import math

import numpy as np  # noqa: F401
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig
from after import decal

HIP, S0, S1, CH, NK = 1.40, .12, .24, .46, .20
CHEST, SHUP = HIP + S0 + S1, .40
SH, NECK, HEAD = CHEST + SHUP, CHEST + CH, CHEST + CH + NK
WAIST = (.125, .150, CHEST + .03)                        # half depth, half width, height: here the robe is narrowest, and its strands begin
# the robe: angle round the waist (0 forward, 90 the far side, -90 at the viewer), length, and how far the fold stands out at the hem
ROBE = [(-24, 1.55, .02), (-44, 1.54, -.02), (-66, 1.52, .03), (-88, 1.51, -.03), (-112, 1.52, .03), (-138, 1.53, -.02), (-166, 1.56, .04), (-194, 1.56, -.02),
        (-222, 1.53, .03), (-250, 1.51, -.03), (-278, 1.50, .03), (-306, 1.52, -.02), (-340, 1.55, .02), (-368, 1.56, .02)]
PANEL = [(-46, 1.60, -.02), (-16, 1.61, -.01), (12, 1.60, -.02)]              # the pale one in the slit
ROWS = 6
LOCKS = [((-.070, -.02, .228), (-.95, -.02, .10), .150, .038), ((-.100, -.05, .180), (-1.0, -.04, -.10), .165, .042), ((-.110, .04, .135), (-1.0, .02, -.25), .160, .042),
         ((-.105, -.05, .090), (-.95, -.04, -.50), .140, .038), ((-.075, -.03, .040), (-.50, -.02, -.90), .110, .030)]
LINKS = 4
FINGERS = [(.040, .135, .205), (.013, .145, .225), (-.014, .140, .208), (-.040, .125, .168)]      # index to little: beside the middle, where it begins, how long
JOINT = (.42, .33, .25)                                   # shares of a finger
BEND = (50, 75, 55)                                       # degrees its joints turn when it is closed
SEAL = .405                                               # its half width
DROP = .135 + SEAL                                        # from the wrist to its middle


def around(a):
    return Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))


def strand(k, of=ROBE, slope=.25):
    a, long, _ = of[k]
    r = around(a)
    inner = 0 if of is ROBE else -.02
    top, out = Vector(((WAIST[0] + inner) * r.x, (WAIST[1] + inner) * r.y, WAIST[2])), (r * slope - Vector((0, 0, 1))).normalized()
    return [top + out * long * i / (ROWS - 1) for i in range(ROWS)]


def lock(k):
    p, d, long, _ = LOCKS[k]
    p, d = Vector(p) + Vector((0, 0, HEAD)), Vector(d).normalized()
    return [p + d * long * i / (LINKS - 1) + Vector((0, 0, .060 * (i / (LINKS - 1)) ** 2)) for i in range(LINKS)]


# ------------------------------------------------------------------ bones for it
def _moved(name, rest):
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


def _link(k, i):
    a, b = lock(k)[i], lock(k)[i + 1]
    r = rig.frame(a, b - a, (0, 1, 0)).inverted()

    def place(P, D, T):
        n = [f"h{k}{j}" for j in (i, i + 1)]
        if n[0] + "x" not in P:
            return T["head"] @ REST["head"].inverted() @ REST[f"h{k}{i}"]
        p, q = (Vector((P[m + "x"], P[m + "y"], P[m + "z"])) for m in n)
        return rig.frame(p, q - p, (0, 1, 0)) @ r @ REST[f"h{k}{i}"]
    return place


def _seal(P, D, T):
    """The seal hangs from the near wrist, hand and all. da: how far it swings ahead, dy: how far it is turned (0 flat to the viewer), dt: its lower
    edge comes to the viewer. The feet are turned here too, each by itself: nt, ft, 0 forward, 90 at the viewer."""
    for tag, a, t in (("N", "nfa", "nt"), ("F", "ffa", "ft")):
        if t in P:
            f, y = math.radians(P[a]), math.radians(P[t])
            T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    y, a, t = (math.radians(P.get(k, 0)) for k in ("dy", "da", "dt"))
    along, face = Vector((math.cos(y), -math.sin(y), 0)), Vector((math.sin(y), math.cos(y), 0))
    down = (Vector((0, 0, -math.cos(a))) + along * math.sin(a) - face * math.tan(t)).normalized()
    return rig.frame(T["handN"].translation, down, face)


def _cape(P, D, T):
    """It lies on the near shoulder and turns about it: cp back and up, cr away from the body."""
    M = T["chest"] @ REST["chest"].inverted()
    at = Vector((0, -.04, SH + .05))
    return M @ Matrix.Translation(at) @ rig.ry(P.get("cp", 0)).to_4x4() @ rig.rx(-P.get("cr", 0)).to_4x4() @ Matrix.Translation(-at) @ REST["cape"]


def fingers(W, P):
    """Frames of all the links of the far hand. f0 to f3: how far each finger is closed, from the index on, 1 a fist, below 0 bent back. fan: how
    far they spread, in degrees. f4: the thumb."""
    side, along, palm = W.col[0].xyz, W.col[1].xyz, -W.col[2].xyz
    out = {}
    for i, (o, start, long) in enumerate(FINGERS):
        a = Matrix.Rotation(math.radians(P.get("fan", 6) * (1.5 - i) / 1.5), 3, -palm)
        d, s = a @ along, a @ side
        p = W.translation + side * o + along * start
        for j in range(3):
            d = Matrix.Rotation(math.radians(BEND[j] * P.get(f"f{i}", .2)), 3, s) @ d if (Matrix.Rotation(.1, 3, s) @ d).dot(palm) > d.dot(palm) else Matrix.Rotation(math.radians(-BEND[j] * P.get(f"f{i}", .2)), 3, s) @ d
            out[f"g{i}{j}"] = rig.frame(p, d, s)
            p = p + d * long * JOINT[j]
    c = P.get("f4", .3)                                    # the thumb: it stands off to the side and closes across the palm
    d = (along * (.75 + .2 * c) + side * (.75 - .75 * c) + palm * (.15 + .75 * c)).normalized()
    p = W.translation + side * .035 + along * .045
    for j, l in enumerate((.075, .070)):
        s = (side - d * d.dot(side)).normalized()
        out[f"g4{j}"] = rig.frame(p, d, s)
        p = p + d * l
        d = (d + along * .25 + palm * .25 * c - side * .3 * c).normalized()
    return out


def _finger(name):
    return lambda P, D, T: fingers(T["weapon"], P)[name]


D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.12, tails=(), tail_seg=.12, spine0=S0, spine=S1, chest=CH, neck=NK, head=.34, sh_w=.222, sh_up=SHUP, uarm=.50, farm=.445, hand=.02,
         hip_w=.085, thigh=.66, shin=.60, foot=.24, armed="F", blade=.30, apart=("seal", "rim", "face", "ring", "disc", "stamp", "core"),
         exact=("seal", "rim", "face", "ring", "disc", "stamp", "core"))
D["more"] = dict(seal=_seal, cape=_cape)
D["lay"] = dict(seal=lambda T: T["handN"].copy(), cape=lambda T: rig.frame((0, -.04, SH + .05), (0, 0, -1), (0, 1, 0)))
for _k in range(len(ROBE)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k:x}{_i}"] = _moved(f"c{_k:x}{_i}", _p)
for _k in range(len(PANEL)):
    for _i, _p in enumerate(strand(_k, PANEL, .23)):
        D["more"][f"p{_k}{_i}"] = _moved(f"p{_k}{_i}", _p)
for _k in range(len(LOCKS)):
    for _i in range(LINKS - 1):
        D["more"][f"h{_k}{_i}"] = _link(_k, _i)
for _n in fingers(Matrix.Identity(4), {}):
    D["more"][_n] = _finger(_n)
    D["lay"][_n] = lambda T, _n=_n: fingers(T["weapon"], dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))[_n]
REST = rig.rest_frames(D)
# places the game may ask for: over the open palm, the middle of the seal
D["points"] = dict(palm=("weapon", 0, .19, -.05), ring=("weapon", 0, .19, -.20), seal=("seal", 0, DROP, 0))

C = dict(robe=("#3A3745", "#1A181F"), cape=("#DCCEC0", "#A59788"), pale=("#D8CABB", "#A29486"), glove=("#403F4A", "#201F26"), trouser=("#2B2933", "#17151B"), shoe=("#36353F", "#1A191F"),
         skin=("#E2CBBB", "#A0887A"), hair=("#3C3A45", "#1D1B22"), bronze=("#97744F", "#5E4835"), plate=("#A8855A", "#6D543A"), eye=("#17151A", "#17151A"), white=("#EFE9E2", "#EFE9E2"),
         line=("#15131A", "#15131A"), seal=("#6E543A", "#6E543A"), rim=("#A98253", "#A98253"), face=("#8F6D47", "#8F6D47"), stamp=("#B8925F", "#B8925F"))


# ------------------------------------------------------------------ shapes
def cloth(name, m, inner, arm, of, letter, fold, slope):
    """Straight folds from strand to strand, soft from top to bottom."""
    n, fine, down = len(of) - 1, 4, 20
    pts = [strand(k, of, slope) for k in range(n + 1)]
    co, w, faces = [], {f"{letter}{k:x}{i}": [] for k in range(n + 1) for i in range(ROWS)}, []
    for j in range(down + 1):
        v = j / down
        x = v * (ROWS - 1)
        i = min(int(x), ROWS - 2)
        t = x - i
        # Catmull-Rom down the strand
        cr = [((-t + 2 * t * t - t ** 3) / 2, i - 1), ((2 - 5 * t * t + 3 * t ** 3) / 2, i), ((t + 4 * t * t - 3 * t ** 3) / 2, i + 1), ((-t * t + t ** 3) / 2, i + 2)]
        W = [0.0] * ROWS
        for q, at in cr:
            W[min(max(at, 0), ROWS - 1)] += q
        for a in range(n * fine + 1):
            k = min(a // fine, n - 1)
            u = a / fine - k
            at = Vector((0, 0, 0))
            for kk, uu in ((k, 1 - u), (k + 1, u)):
                for q in range(ROWS):
                    at += pts[kk][q] * (uu * W[q])
                out = of[kk][2] * fold * v * uu
                at += around(of[kk][0]) * out
            co.append(at)
            for kk in range(n + 1):
                uu = (1 - u) if kk == k else u if kk == k + 1 else 0
                for q in range(ROWS):
                    w[f"{letter}{kk:x}{q}"].append(uu * W[q])
    c = n * fine + 1
    faces = [(j * c + a, j * c + a + 1, (j + 1) * c + a + 1, (j + 1) * c + a) for j in range(down) for a in range(c - 1)]
    ob = im.mesh_object(name, co, faces, m)
    ob.data.materials.append(inner)
    if ob.data.polygons[0].normal.dot(co[0] - Vector((0, 0, co[0].z))) < 0:
        ob.data.flip_normals()
    # a negative weight cannot be given to a bone: share it out
    names = list(w)
    for q in range(len(co)):
        s = {b: max(w[b][q], 0) for b in names if w[b][q]}
        t = sum(s.values())
        for b in s:
            w[b][q] = s[b] / t
    for b in names:
        w[b] = [max(x, 0) for x in w[b]]
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .014, -1, 1, 0, True
    return ob


def seam(name, mat, arm, of, letter, fold, slope, path, wide=.007):
    """A line sewn on the cloth. path: (strand, share of the way down)."""
    n = len(of) - 1
    pts = [strand(k, of, slope) for k in range(n + 1)]
    names = [f"{letter}{k:x}{i}" for k in range(n + 1) for i in range(ROWS)]
    co, w = [], {b: [] for b in names}

    def add(s, v, side):
        k = min(int(s), n - 1)
        u, x = s - k, v * (ROWS - 1)
        i = min(int(x), ROWS - 2)
        t, at, r = x - i, Vector((0, 0, 0)), Vector((0, 0, 0))
        mine = {}
        for kk, uu in ((k, 1 - u), (k + 1, u)):
            for q, tt in ((i, 1 - t), (i + 1, t)):
                mine[f"{letter}{kk:x}{q}"] = uu * tt
                at += pts[kk][q] * uu * tt
            r += around(of[kk][0]) * uu
            at += around(of[kk][0]) * of[kk][2] * fold * v * uu
        co.append(at + r * .018 + Vector((-r.y, r.x, 0)) * side)
        for b in names:
            w[b].append(mine.get(b, 0))
    fine = []
    for (s0, v0), (s1, v1) in zip(path, path[1:]):
        fine += [(s0 + (s1 - s0) * i / 14, v0 + (v1 - v0) * i / 14) for i in range(14)]
    fine.append(path[-1])
    for s, v in fine:
        add(s, v, -wide)
        add(s, v, wide)
    ob = im.mesh_object(name, co, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(fine) - 1)], mat, smooth=False)
    return rig.bind(ob, arm, w)


def tuft(name, mat, arm, k):
    p, r = lock(k), LOCKS[k][3]
    path, size = [p[0] - (p[1] - p[0]) * .3], [r * .8]
    for i in range(LINKS - 1):
        for u in (0, .34, .67):
            path.append(p[i].lerp(p[i + 1], u))
            size.append(r * (1 - ((i + u) / (LINKS - 1)) ** 1.6) + .003)
    path.append(p[-1])
    size.append(.002)
    v, f = im.sweep(path, size, 10)
    ob = im.mesh_object(name, v, f, mat)
    w = {f"h{k}{i}": [0.0] * len(v) for i in range(LINKS - 1)}
    for q, _ in enumerate(v):
        w[f"h{k}{min(max(q // 10 - 1, 0) // 3, LINKS - 2)}"][q] = 1.0
    return rig.bind(ob, arm, w)


FACE = [(-.034, .118, .020, .030), (-.022, .136, -.030, .052), (.000, .140, -.070, .068), (.024, .131, -.095, .078), (.040, .137, -.105, .083), (.052, .139, -.110, .086), (.066, .134, -.115, .088), (.100, .137, -.120, .094),
        (.130, .134, -.125, .098), (.152, .143, -.125, .100), (.190, .136, -.122, .099), (.225, .112, -.110, .088), (.250, .075, -.085, .064)]      # height, front, back, half width


def skin(t, z, out=0.0):
    k = min(max(sum(z > r[0] for r in FACE[1:-1]), 0), len(FACE) - 2)
    u = (z - FACE[k][0]) / (FACE[k + 1][0] - FACE[k][0])
    f, b, w = (FACE[k][i] + (FACE[k + 1][i] - FACE[k][i]) * u for i in (1, 2, 3))
    a = math.radians(t)
    m = b + (f - b) * .42
    x = m + ((f - m) * math.cos(a) if math.cos(a) > 0 else (m - b) * math.cos(a))
    return (x + out * math.cos(a), (w + out) * math.copysign(abs(math.sin(a)) ** .85, math.sin(a)), HEAD + z)


def build():
    m = fg.colours("k_", C, far=("glove", "shoe", "trouser", "bronze"))
    for k, like in dict(skirt="robe", placket="robe", collar="robe", capeline="line", ear="skin", jaw="line", neck="skin", joint="glove", hand="glove", handN="glove", armN="glove", inside="line", lock="hair", ring="rim", disc="face", core="face", barN="bronze").items():
        m[k] = im.ink_material("k_" + k, *C[like], part="k_" + k, emissive=C[like][0] == C[like][1])
    m["skirt"] = im.ink_material("k_skirt", "#393644", "#1A181F", part="k_robe")
    m["inside"] = im.ink_material("k_inside", "#18161C", "#18161C", part="k_inside")
    arm, rest, parent = rig.build_armature("ClerkRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["trouser" + F], arm, [(0, y * .8, hz - .02, .075, .070), (0, y, hz - .20, .088, .080), (0, y, kz + .05, .064, .062), (-.012, y, kz - .20, .058, .055), (0, y, az + .03, .046, .045)],
                [("thigh" + tag, kz), ("shin" + tag, -9)], .08, 20)
        fg.limb("ankle" + tag, m["shoe" + F], arm, [(0, y, az + .075, .044, .044), (0, y, az + .07, .056, .054), (0, y, az - .02, .058, .056)], [("shin" + tag, -9)], n=16)
        fg.shoe("shoe" + tag, m["shoe" + F], arm, "foot" + tag, y, az, D, .345, .118, .056)
        # an arm of black steel: round joint with a bronze pin, a band at the wrist
        ez, wz = q["e" + tag], q["w" + tag]
        y = sd * D["sh_w"]
        A = m["armN"] if tag == "N" else m["gloveF"]
        fg.limb("uarm" + tag, A, arm, [(0, y, sh + .045, .040, .040), (0, y, sh + .02, .070, .066), (0, y, sh - .12, .070, .064), (0, y, ez + .10, .056, .052), (0, y, ez + .02, .050, .046)], [("uarm" + tag, -9)], n=20)
        fg.limb("farm" + tag, A, arm, [(0, y, ez - .03, .046, .044), (.004, y, ez - .10, .060, .054), (.002, y, ez - .26, .050, .046), (0, y, wz + .03, .036, .034)], [("farm" + tag, -9)], n=20)
        jm = m["joint"]
        for s_ in (-1, 1):
            fg.put(f"joint{tag}{s_}", im.cylinder((0, y, ez), (0, y + s_ * .062, ez), .068, .062, 28), jm if tag == "N" else m["gloveF"], arm, "farm" + tag, smooth=False)
            fg.put(f"pin{tag}{s_}", im.cylinder((0, y + s_ * .055, ez), (0, y + s_ * .070, ez), .036, .034, 24), m["bronze" + F], arm, "farm" + tag, smooth=False)
        fg.limb("band" + tag, m["bronze" + F], arm, [(0, y, wz + .050, .040, .038), (0, y, wz + .042, .050, .048), (0, y, wz + .005, .052, .050), (0, y, wz - .003, .040, .038)], [("farm" + tag, -9)], n=18)

    # the far hand: long fingers, every joint a bone
    W = rest["weapon"]
    o = W.translation
    palm = [((-.005, .030, .024), 0), ((.030, .040, .026), .035), ((.085, .050, .026), .085), ((.135, .050, .022), .135), ((.152, .046, .016), .152)]
    rings = [[(o.x + x, o.y + w * math.cos(t), o.z + h * math.sin(t)) for t in (math.tau * j / 20 for j in range(20))] for (x, w, h), _ in palm]
    fg.put("palm", im.loft(rings), m["hand"], arm, "weapon")
    straight = fingers(W, dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))
    for i, (_, _, long) in enumerate(FINGERS):
        for j in range(3):
            F0 = straight[f"g{i}{j}"]
            a, d, l = F0.translation, F0.col[1].xyz, long * JOINT[j]
            r0, r1 = (.0175, .0155, .0135)[j], (.0155, .0135, .004)[j]
            fg.put(f"g{i}{j}", im.sweep([a - d * .006, a, a + d * l * .55, a + d * l], [r0 * .9, r0, (r0 + r1) / 2 + (.002 if j == 2 else 0), r1], 10), m["hand"], arm, f"g{i}{j}")
    for j, l in enumerate((.075, .070)):
        F0 = straight[f"g4{j}"]
        a, d = F0.translation, F0.col[1].xyz
        fg.put(f"g4{j}", im.sweep([a - d * .01, a, a + d * l * .6, a + d * l], [.018, .020, .016, (.015, .004)[j]], 10), m["hand"], arm, f"g4{j}")
    # the near hand: closed over the rim of the seal, four fingers on the viewer's side of it, the thumb behind
    w = rest["seal"].translation
    fg.put("fist", im.loft([[(w.x + rx * math.cos(t), w.y - .022 + ry * math.sin(t), w.z - z) for t in (math.tau * j / 20 for j in range(20))] for z, rx, ry in ((-.005, .030, .026), (.03, .042, .030), (.09, .056, .032), (.135, .056, .026), (.150, .050, .018))]), m["handN"], arm, "seal")
    for i, (x, l) in enumerate(((.045, .135), (.016, .160), (-.014, .155), (-.042, .125))):
        p = Vector((w.x + x, w.y - .040, w.z - .125))
        fg.put(f"n{i}", im.sweep([p, p + Vector((x * .12, -.016, -.045)), p + Vector((x * .20, -.012, -l * .62)), p + Vector((x * .22, .008, -l))], [.019, .0185, .016, .006], 10), m["handN"], arm, "seal")
    p = Vector((w.x + .045, w.y + .015, w.z - .06))
    fg.put("nthumb", im.sweep([p, p + Vector((.03, .035, -.05)), p + Vector((.03, .045, -.10))], [.020, .018, .008], 10), m["handN"], arm, "seal")

    # the seal: rings, one inside the other, and one square, like a stamp. Nothing in it points anywhere
    cz = w.z - DROP
    flat = lambda r, n=72: im.circle(w.x, cz, r, n)

    def plate(name, mat, outer, holes, y0, y1):
        fg.put(name, im.holed(outer, holes, w.y + y0, w.y + y1), m[mat], arm, "seal", smooth=False)

    def leaf(name, mat, outer, y, hole=None):
        """A flat piece without any thickness, so that its outline is only its edge."""
        if hole:
            n = len(outer)
            fg.put(name, ([(x, w.y + y, z) for x, z in outer + hole], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]), m[mat], arm, "seal", smooth=False)
        else:
            fg.put(name, ([(x, w.y + y, z) for x, z in outer], [tuple(range(len(outer)))]), m[mat], arm, "seal", smooth=False)
    square = lambda s: [(w.x + a * s, cz + b * s) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    plate("seal", "seal", flat(SEAL), [], -.010, .030)
    leaf("rim", "rim", flat(SEAL), -.014, flat(SEAL * .865))
    leaf("face", "face", flat(SEAL * .855), -.0135)
    leaf("ring", "ring", flat(SEAL * .635), -.0145, flat(SEAL * .525))
    leaf("disc", "disc", flat(SEAL * .525), -.0142)
    leaf("stamp", "stamp", square(SEAL * .27), -.0155)
    leaf("core", "core", square(SEAL * .13), -.0165)

    # the robe
    trunk = lambda ob: rig.chain_weights(ob, [("chest", chest + .02), ("spine", hz + S0), ("hips", 0)], .08)
    fg.limb("robe", m["robe"], arm, [(0, 0, chest - .02, .118, .142), (0, 0, chest + .03, .120, .145), (.002, 0, chest + .13, .142, .175), (.004, 0, chest + .25, .152, .212), (0, 0, sh - .05, .138, .230), (0, 0, sh + .035, .100, .185), (0, 0, neck + .02, .066, .074)],
            [("chest", chest + .02), ("spine", 0)], .06, 40)
    cloth("skirt", m["skirt"], m["inside"], arm, ROBE, "c", 1.0, .25)
    cloth("panel", m["pale"], m["inside"], arm, PANEL, "p", 1.0, .23)
    seam("fold1", m["capeline"], arm, ROBE, "c", 1.0, .25, [(.1, .05), (2.5, .40)], .011)
    seam("fold2", m["capeline"], arm, ROBE, "c", 1.0, .25, [(2.5, .40), (2.2, .72), (2.7, .985)])
    seam("fold3", m["capeline"], arm, ROBE, "c", 1.0, .25, [(.42, .02), (.46, .5), (.48, .985)])
    fg.limb("collar", m["collar"], arm, [(0, 0, neck - .02, .098, .108), (0, 0, neck + .05, .084, .088), (.002, 0, neck + .120, .080, .082), (.002, 0, neck + .121, .068, .070), (.002, 0, neck + .07, .06, .06)], [("neck", neck + .02), ("chest", 0)], .04, 28)
    front = lambda z: 1.0
    decal("placket", m["line"], arm, trunk, [(-20, neck - .05), (-17.8, neck - .05), (-8.5, chest + .15), (-6.5, chest - .02), (-9, chest - .02), (-11, chest + .15)], .1555, .200)
    decal("throat", m["plate"], arm, "chest", [(-12, neck + .02), (6, neck + .005), (14, neck - .055), (0, neck - .06)], .118, .165)
    for z, s, bone in ((chest + .27, .040, "chest"), (chest - .045, .036, "spine")):
        w_ = math.degrees(s / .15)
        decal(f"clasp{bone}", m["plate"], arm, bone, [(-w_ + 2, z - s), (w_ + 2, z - s), (w_ + 2, z + s), (-w_ + 2, z + s)], .162 if bone == "chest" else .150, .208 if bone == "chest" else .175)

    # half a cape: over the near shoulder, straight cuts
    n, rows = 32, [(neck + .035, -.03, .085, .080, 0), (sh + .075, -.10, .150, .165, .1), (sh - .06, -.13, .205, .195, .45), (sh - .27, -.15, .265, .240, 1.0)]

    def on(a, z, cy, rx, ry, low, more=0.0):
        """A point of it. The hem is cut slanting: long behind, short over the breast."""
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        p = .82                                            # a little square, so that it has corners
        return ((rx + more) * math.copysign(abs(c) ** p, c), cy + (ry + more) * math.copysign(abs(s_) ** p, s_), z + (.10 * c - .02) * low)
    ANG = (-224, -4)
    v = [on(ANG[0] + (ANG[1] - ANG[0]) * j / n, *row) for row in rows for j in range(n + 1)]
    ob = im.mesh_object("cape", v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(3) for j in range(n)], m["cape"])
    ob.data.materials.append(m["inside"])
    if ob.data.polygons[-n // 2].normal.y > 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, "cape")
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .016, -1, 1, 0, True

    def on_cape(name, mat, poly):                          # (angle, how far down from the shoulder to the hem)
        pts, k = [], 10
        for (a0, u0), (a1, u1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(a0 + (a1 - a0) * i / k, u0 + (u1 - u0) * i / k) for i in range(k)]

        def at(a, u):
            i = min(int(u * 2), 1)
            t = u * 2 - i
            return on(a, *(rows[i + 1][q] + (rows[i + 2][q] - rows[i + 1][q]) * t for q in range(5)), .006)
        c = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
        fg.put(name, ([at(*p) for p in pts] + [at(*c)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, "cape", smooth=False)
    on_cape("bar", m["plate"], [(-108, .16), (-62, .12), (-62, .33), (-108, .38)])
    for i in range(6):                                     # one long seam
        a0, a1 = -185 + i * 32, -185 + (i + 1) * 32
        u = lambda a: .82 - .30 * (a + 185) / 192
        on_cape(f"seam{i}", m["capeline"], [(a0, u(a0)), (a1, u(a1)), (a1, u(a1) + .028), (a0, u(a0) + .028)])

    # neck and head: a narrow proud face, one thin seam from the ear to the jaw, the hair combed back
    fg.limb("neck", m["neck"], arm, [(0, 0, neck - .02, .056, .058), (.004, 0, head - .02, .054, .056), (.012, 0, head + .06, .058, .060)], [("neck", head - .03), ("head", 0)], .04)
    ts = [k * 15 for k in range(24)]
    fg.put("face", im.loft([[skin(t if t <= 180 else t - 360, r[0]) for t in ts] for r in FACE]), m["skin"], arm, "head")
    h = head
    fg.put("nose", im.loft([[(.120, -.020, h + .074), (.120, .020, h + .074), (.126, 0, h + .160)], [(.171, -.004, h + .082), (.171, .004, h + .082), (.140, 0, h + .150)]]), m["skin"], arm, "head", smooth=False)

    def draw(name, mat, poly, out):
        pts, n = [], 6
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        fg.put(name, ([skin(*p, out) for p in pts] + [skin(t, z, out)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, "head", smooth=False)
    for s in (-1, 1):
        draw(f"white{s}", m["white"], [(s * 20, .126), (s * 46, .126), (s * 50, .134), (s * 30, .138)], .003)
        draw(f"eye{s}", m["eye"], [(s * 26, .127), (s * 36, .127), (s * 36, .138), (s * 26, .138)], .005)
        draw(f"lid{s}", m["eye"], [(s * 18, .132), (s * 30, .139), (s * 54, .136), (s * 56, .142), (s * 30, .146), (s * 17, .139)], .006)
        draw(f"brow{s}", m["hair"], [(s * 14, .155), (s * 34, .172), (s * 58, .166), (s * 34, .180), (s * 12, .164)], .006)
        draw(f"mouth{s}", m["eye"], [(s * 0, .0445), (s * 30, .040), (s * 30, .044), (s * 0, .0485)], .004)
        for i, seg in enumerate((((74, .060), (96, .064)), ((71, .061), (62, -.018)))):
            (t0, z0), (t1, z1) = seg
            draw(f"seam_{s}{i}", m["jaw"], [(s * t0, z0), (s * t1, z1), (s * (t1 + (0 if i == 0 else 3)), z1 + (.006 if i == 0 else 0)), (s * (t0 + (0 if i == 0 else 3)), z0 + (.006 if i == 0 else 0))], .004)
        fg.put(f"ear{s}", im.ellipsoid((-.012, .092 * s, h + .088), (.026, .014, .040), 14, 8), m["ear"], arm, "head")
    fg.put("cap", im.ellipsoid((-.034, 0, h + .182), (.128, .110, .096), 30, 18), m["hair"], arm, "head", Matrix.Translation((0, 0, h + .18)) @ Matrix.Rotation(math.radians(-20), 4, "Y") @ Matrix.Translation((0, 0, -h - .18)))
    fg.put("nape", im.ellipsoid((-.078, 0, h + .098), (.062, .086, .088), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r):
        p, d = Vector(p) + Vector((0, 0, h)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .002], 8), m["hair"], arm, "head")
    spike((.070, -.02, .245), (-.085, -.02, .040), .034)
    spike((.050, -.080, .215), (-.130, -.026, -.010), .032)
    spike((.015, -.095, .165), (-.105, -.018, -.055), .028)
    for k in range(len(LOCKS)):
        tuft(f"lock{k}", m["lock"], arm, k)
    return arm, rest, parent, D
