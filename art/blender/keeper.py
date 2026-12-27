"""Lantern Keeper: a tall thin woman in a dark red robe that is closed down to the floor, wide sleeves, limbs of pale wood with ball joints. Rough model for posing.

She stands turned a little to the viewer. The FAR hand, the one in front of her, holds the carrying hook; the lantern on it is no part of this
figure, the game hangs it there (`hook`). The NEAR hand holds a pair of long wooden clappers; when she lets go of them they hang from
her wrist. Hook and clappers are exact and are laid on (art/redraw/fit.py). Lengths of the poses are cells.

Everything loose is moved by clips_keeper.py, which works out where it lags behind and writes it into the pose: the robe hangs on
strands round the waist, each sleeve on a row of points along the arm and one below it. Here they only become bones.
"""
import math

import bpy
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig
from after import decal

HIP, S0, S1, CH, NK = 1.42, .10, .24, .42, .17
CHEST, SHUP = HIP + S0 + S1, .355
SH, NECK, HEAD = CHEST + SHUP, CHEST + CH, CHEST + CH + NK
WAIST = (.092, .112, CHEST + .045)                       # half depth, half width, height: here the robe is narrowest, and its strands begin
# the robe: angle round the waist (0 forward, 90 the far side, -90 at the viewer), how high over the floor its hem hangs when she stands straight (below 0: it
# trails), and how far the fold stands out at the hem. It begins and ends in front, a little to the viewer's side: the last strand is the first one (clips_keeper.py)
ROBE = [(-30, .014, .026), (-50, .014, -.020), (-70, .013, .030), (-92, .012, -.026), (-116, .010, .030), (-142, .004, -.012), (-168, -.06, .034), (-194, -.06, -.012),
        (-220, .004, .030), (-248, .012, -.024), (-276, .013, .030), (-304, .014, -.020), (-342, .014, .016), (-390, .014, .026)]
BELL = .205                                               # how much wider it gets on its way down
ROWS = 7
STN = [(-.17, .100, .040), (-.06, .165, .092), (.32, .225, .098), (.70, .300, .104), (1.00, .410, .108), (1.28, .520, .082), (1.62, .640, .074)]      # sleeve: place on the arm (1 the elbow, 2 the wrist), how deep it hangs, half its width
TIER = [(-.19, .112, .050), (-.08, .185, .108), (.32, .260, .118), (.68, .350, .122), (.98, .450, .124)]                                             # the short one over it, near arm only
FINGERS = [(.034, .105, .160), (.011, .112, .178), (-.012, .108, .165), (-.034, .098, .130)]      # index to little: beside the middle, where it begins, how long
JOINT = (.42, .33, .25)                                   # shares of a finger
BEND = (50, 75, 55)                                       # degrees its joints turn when it is closed
ROD, DROP = .385, .165                                    # the carrying hook: from the fist to its knee, and from there down to where the lantern hangs
BOARD, WIDE = .50, .064                                   # one clapper
HOLD = .105                                               # from the wrist to where they are held


def around(a):
    return Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))


def _long(k):
    """The length of a strand, so that it ends at its height when she stands."""
    high = max(ROBE[k][1], .0)
    dz = WAIST[2] - high
    return math.hypot(dz, dz * BELL) + max(-ROBE[k][1], 0) + (.03 if ROBE[k][1] < 0 else 0)


LONG = [_long(k) for k in range(len(ROBE))]


def strand(k):
    r = around(ROBE[k][0])
    top, out = Vector((WAIST[0] * r.x, WAIST[1] * r.y, WAIST[2])), (r * BELL - Vector((0, 0, 1))).normalized()
    return [top + out * LONG[k] * i / (ROWS - 1) for i in range(ROWS)]


# ------------------------------------------------------------------ bones for it
def _moved(name, rest):
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


def sleeve_rest(tag, tier=False):
    """Where the points of a sleeve are in the straight figure: [(top, bottom)]"""
    y, out = (-1 if tag == "N" else 1) * D["sh_w"], []
    for u, deep, _ in (TIER if tier else STN):
        z = SH - (min(u, 1) * D["uarm"] + max(u - 1, 0) * D["farm"])
        out.append((Vector((.065, y, z)), Vector((.065 - deep * .8, y, z - deep * .3))))
    return out


def _hand(P, D, T):
    """The near hand by itself: nw bends it at the wrist, up when it points forward; nr turns it about its own axis. The feet are placed here too: nt, ft."""
    for tag, a, t in (("N", "nfa", "nt"), ("F", "ffa", "ft")):
        if t in P:
            f, y = math.radians(P[a]), math.radians(P[t])
            T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    h = T["handN"]
    d = Matrix.Rotation(math.radians(-P.get("nw", 0)), 3, "Y") @ h.col[1].xyz
    side = Vector((0, 1, 0))
    side = (side - d * side.dot(d)).normalized()
    side = Matrix.Rotation(math.radians(P.get("nr", 0)), 3, d) @ side
    return rig.frame(h.translation, d, side)


def _shoe(tag):
    """What is seen of her feet: the tip of one shoe, and only in the poses that say so (shoe). The other one is always under the robe, and is not drawn."""
    return lambda P, D, T: Matrix.Translation((0 if tag == "N" and P.get("shoe", 1) > .5 else 40, 0, 0)) @ T["foot" + tag]


def _away(name, on):
    """One of two hands: the one that is not wanted waits outside the picture."""
    def place(P, D, T):
        return Matrix.Translation((0 if (P.get("open", 0) > .5) == on else 40, 0, 0)) @ T["palm"] @ REST["palm"].inverted() @ REST[name]
    return place


def _board(which):
    """A clapper. Held: it goes on from the hand, turned by va, and the two stand cl degrees apart. Let go (open): both hang from the wrist and swing by vs."""
    def place(P, D, T):
        h = T["palm"]
        s = -1 if which == "A" else 1
        if P.get("open", 0) > .5:
            a = math.radians(-90 + P.get("vs", 0) + s * 3.5)
            at = h.translation + h.col[1].xyz * .015 + Vector((0, -.052 + .026 * (s > 0), -.02))
        else:
            d = h.col[1].xyz
            a = math.atan2(d.z, d.x) + math.radians(P.get("va", 0) + s * P.get("cl", 7) * .5)
            at = h.translation + h.col[1].xyz * (HOLD - .06) + Vector((0, -.012 + .024 * (s > 0), 0))
        return rig.frame(at, (math.cos(a), 0, math.sin(a)), (0, 1, 0))
    return place


def _loop(P, D, T):
    return Matrix.Translation((0 if P.get("open", 0) > .5 else 40, 0, 0)) @ rig.frame(T["palm"].translation + T["palm"].col[1].xyz * .015 + Vector((0, -.055, -.02)), (0, 0, -1), (0, 1, 0))


def _hook(P, D, T):
    """The thin hook at the end of the rod always hangs straight down. hs: it swings."""
    k = T["weapon"] @ Vector((0, ROD, 0))
    a = math.radians(-90 + P.get("hs", 0))
    return rig.frame(k, (math.cos(a), 0, math.sin(a)), (0, 1, 0))


def fingers(W, P):
    """Frames of all the links of the near hand when it is open. f0 to f3: how far each finger is closed, from the index on, 1 a fist, below 0 bent
    back. fan: how far they spread, in degrees. f4: the thumb."""
    side, along, palm = W.col[0].xyz, W.col[1].xyz, -W.col[2].xyz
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
            p = p + d * long * JOINT[j]
    c = P.get("f4", .3)
    d = (along * (.75 + .2 * c) + side * (.75 - .75 * c) + palm * (.15 + .75 * c)).normalized()
    p = W.translation + side * .030 + along * .035
    for j, l in enumerate((.062, .058)):
        s = (side - d * d.dot(side)).normalized()
        out[f"g4{j}"] = rig.frame(p, d, s)
        p = p + d * l
        d = (d + along * .25 + palm * .25 * c - side * .3 * c).normalized()
    return out


def _finger(name):
    return lambda P, D, T: Matrix.Translation((0 if P.get("open", 0) > .5 else 40, 0, 0)) @ fingers(T["palm"], P)[name]


EXACT = ("rod", "knee", "ring", "hook", "clapB", "clapA", "holeA", "holeB", "loop")
D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.13, tails=(), tail_seg=.12, spine0=S0, spine=S1, chest=CH, neck=NK, head=.32, sh_w=.176, sh_up=SHUP, uarm=.415, farm=.375, hand=.10,
         hip_w=.070, thigh=.68, shin=.60, foot=.22, armed="F", blade=ROD, apart=EXACT, exact=EXACT, free=("cl",))
D["more"] = dict(palm=_hand, shoeN=_shoe("N"), shoeF=_shoe("F"), grip=_away("grip", False), openN=_away("openN", True), boardA=_board("A"), boardB=_board("B"), strap=_loop, end=_hook)
_dn = lambda p: rig.frame(p, (0, 0, -1), (0, 1, 0))
D["lay"] = dict(palm=lambda T: T["handN"].copy(), shoeN=lambda T: T["footN"].copy(), shoeF=lambda T: T["footF"].copy(), grip=lambda T: T["handN"].copy(), openN=lambda T: T["handN"].copy(), boardA=lambda T: rig.frame((0, -2.0, 1), (1, 0, 0), (0, 1, 0)),
                boardB=lambda T: rig.frame((0, -2.2, 1), (1, 0, 0), (0, 1, 0)), strap=lambda T: rig.frame((0, -2.4, 1), (1, 0, 0), (0, 1, 0)), end=lambda T: rig.frame((0, -2.6, 1), (1, 0, 0), (0, 1, 0)))
for _k in range(len(ROBE)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k:x}{_i}"] = _moved(f"c{_k:x}{_i}", _p)
for _t, _tier in (("N", False), ("F", False), ("N", True)):
    for _i, _pair in enumerate(sleeve_rest(_t, _tier)):
        for _e, _p in zip("ab", _pair):
            _n = f"{'t' if _tier else 's'}{_t}{_i}{_e}"
            D["more"][_n] = _moved(_n, _p)
for _n in fingers(Matrix.Identity(4), {}):
    D["more"][_n] = _finger(_n)
    D["lay"][_n] = lambda T, _n=_n: fingers(T["handN"], dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))[_n]
REST = rig.rest_frames(D)
# places the game may ask for: where the lantern hangs, the knee of the hook, the middle and the end of the clappers
D["points"] = dict(hook=("end", 0, DROP - .012, 0), knee=("weapon", 0, ROD, 0), clapA=("boardA", 0, .16, 0), clap=("boardA", 0, BOARD, 0))

C = dict(robe=("#784449", "#292224"), belt=("#8F6B4B", "#564233"), wood=("#DDC9B4", "#8E7D70"), skin=("#E4D3C0", "#9A887B"), hair=("#3C3A40", "#201E22"), shoe=("#4A4240", "#262122"), pin=("#A98A6B", "#6A5545"),
         toggle=("#DDC9B4", "#8E7D70"), eye=("#17151A", "#17151A"), iris=("#E9A948", "#E9A948"), line=("#171316", "#171316"), iron=("#57494A", "#57494A"), board=("#DDCBB6", "#DDCBB6"), hole=("#2B2324", "#2B2324"))
MOSS = ("#7F7A45", "#3C3A26")


# ------------------------------------------------------------------ shapes
def moss(k):
    """How high the moss has climbed, at strand k: ragged tongues."""
    a = k * 1.0
    n = math.sin(a * 2.1 + .7) * .5 + math.sin(a * 5.3 + 2.0) * .32 + math.sin(a * 11.7) * .22 + math.sin(a * 23.1 + 1.1) * .10
    tongue = max(0, math.sin(a * 1.37 + .4)) ** 3
    return .125 + .060 * n + .170 * tongue


def spline(v):
    """How much each point of a strand counts at height v (0 top, 1 hem): a smooth curve that ends in the last point."""
    n, d = ROWS, 2
    knots = [0] * d + [i / (n - d) for i in range(n - d + 1)] + [1] * d
    v = min(max(v, 0), 1 - 1e-9)
    N = [1.0 if knots[i] <= v < knots[i + 1] else 0.0 for i in range(len(knots) - 1)]
    for p in range(1, d + 1):
        N = [((v - knots[i]) / (knots[i + p] - knots[i]) * N[i] if knots[i + p] > knots[i] else 0) +
             ((knots[i + p + 1] - v) / (knots[i + p + 1] - knots[i + 1]) * N[i + 1] if knots[i + p + 1] > knots[i + 1] else 0) for i in range(len(N) - 1)]
    return N


def robe(m, arm):
    """Straight folds from strand to strand, soft from top to bottom."""
    n, fine, down = len(ROBE) - 1, 14, 72
    pts = [strand(k) for k in range(n + 1)]
    co, w = [], {f"c{k:x}{i}": [] for k in range(n + 1) for i in range(ROWS)}
    for j in range(down + 1):
        v = (j / down) ** .62                                 # closer together at the hem, for the moss
        W = spline(v)
        for a in range(n * fine + 1):
            k = min(a // fine, n - 1)
            u = a / fine - k
            at = Vector((0, 0, 0))
            for kk, uu in ((k, 1 - u), (k + 1, u)):
                for q in range(ROWS):
                    at += pts[kk][q] * (uu * W[q])
                at += around(ROBE[kk][0]) * ROBE[kk][2] * v * uu
            co.append(at)
            for kk in range(n + 1):
                uu = (1 - u) if kk == k else u if kk == k + 1 else 0
                for q in range(ROWS):
                    w[f"c{kk:x}{q}"].append(uu * W[q])
    c = n * fine + 1
    faces = [(j * c + a, j * c + a + 1, (j + 1) * c + a + 1, (j + 1) * c + a) for j in range(down) for a in range(c - 1)]
    ob = im.mesh_object("robe", co, faces, m["robe"])
    ob.data.materials.append(m["inside"])
    ob.data.materials.append(m["moss"])
    for q, f in enumerate(ob.data.polygons):
        j, a = q // (c - 1), q % (c - 1)
        k = min(a // fine, n - 1)
        long = LONG[k] + (LONG[k + 1] - LONG[k]) * (a / fine - k)
        if long * (1 - ((j + .5) / down) ** .62) < moss((a + .5) / fine):
            f.material_index = 2
    if ob.data.polygons[0].normal.dot(co[0] - Vector((0, 0, co[0].z))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    ob.data.materials.append(m["inside"])                    # moss + 1
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .014, -1, 1, 0, True
    return ob


def on_robe(name, mat, arm, path, wide, out=.020, along=None):
    """A strip that lies on the robe and goes with it: a seam, the end of the sash. path: (strand, share of the way down). wide: half its width, one number or one for every point."""
    n = len(ROBE) - 1
    pts = [strand(k) for k in range(n + 1)]
    names = [f"c{k:x}{i}" for k in range(n + 1) for i in range(ROWS)]
    co, w = [], {b: [] for b in names}

    def add(s, v, side):
        k = min(int(s), n - 1)
        u, W = s - k, spline(v)
        at, r = Vector((0, 0, 0)), Vector((0, 0, 0))
        mine = {}
        for kk, uu in ((k, 1 - u), (k + 1, u)):
            for q, tt in enumerate(W):
                mine[f"c{kk:x}{q}"] = uu * tt
                at += pts[kk][q] * uu * tt
            r += around(ROBE[kk][0]) * uu
            at += around(ROBE[kk][0]) * ROBE[kk][2] * v * uu
        co.append(at + r * out + Vector((-r.y, r.x, 0)) * side)
        for b in names:
            w[b].append(mine.get(b, 0))
    fine, sizes = [], []
    ws = wide if isinstance(wide, (list, tuple)) else [wide] * len(path)
    for (s0, v0), (s1, v1), a0, a1 in zip(path, path[1:], ws, ws[1:]):
        fine += [(s0 + (s1 - s0) * i / 10, v0 + (v1 - v0) * i / 10) for i in range(10)]
        sizes += [a0 + (a1 - a0) * i / 10 for i in range(10)]
    fine.append(path[-1])
    sizes.append(ws[-1])
    for (s, v), a in zip(fine, sizes):
        add(s, v, -a)
        add(s, v, a)
    ob = im.mesh_object(name, co, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(fine) - 1)], mat, smooth=False)
    return rig.bind(ob, arm, w)


def sleeve(name, mat, inner, arm, tag, tier=False):
    """Wide and long, open below the elbow: every ring hangs between a point on the arm and one below it. A second, black one lies inside it."""
    rows, rest, m, letter = TIER if tier else STN, sleeve_rest(tag, tier), 24, "t" if tier else "s"
    obs = []
    for lining in (False, True):
        co, w = [], {f"{letter}{tag}{i}{e}": [] for i in range(len(rows)) for e in "ab"}
        fine = 5
        for q in range((len(rows) - 1) * fine + 1):
            i = min(q // fine, len(rows) - 2)
            t = q / fine - i
            if lining and q == (len(rows) - 1) * fine:
                t = .97
            wide = (rows[i][2] + (rows[i + 1][2] - rows[i][2]) * t) * (1 + .20 * math.exp(-((rows[i][0] + (rows[i + 1][0] - rows[i][0]) * t - .95) / .45) ** 2))      # round the elbow it is widest
            for j in range(m):
                a = math.tau * j / m
                v = (1 - math.cos(a)) / 2                     # 0 on the arm, 1 below
                side = math.copysign(abs(math.sin(a)) ** .5, math.sin(a)) * wide * (1 - .35 * v)
                if lining:
                    v, side = .05 + v * .92, side * .86
                at = Vector((0, side, 0))
                share = {(i, "a"): (1 - t) * (1 - v), (i, "b"): (1 - t) * v, (i + 1, "a"): t * (1 - v), (i + 1, "b"): t * v}
                for (k, e), s in share.items():
                    at += rest[k]["ab".index(e)] * s
                co.append(at)
                for b in w:
                    w[b].append(0.0)
                for (k, e), s in share.items():
                    w[f"{letter}{tag}{k}{e}"][-1] = s
        n = (len(rows) - 1) * fine
        faces = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)] + [tuple(range(m))]
        ob = im.mesh_object(name + ("in" if lining else ""), co, faces, inner if lining else mat)
        rig.bind(ob, arm, w)
        obs.append(ob)
    return obs


def skin(t, z, out=0.0):
    k = min(max(sum(z > r[0] for r in FACE[1:-1]), 0), len(FACE) - 2)
    u = (z - FACE[k][0]) / (FACE[k + 1][0] - FACE[k][0])
    f, b, w = (FACE[k][i] + (FACE[k + 1][i] - FACE[k][i]) * u for i in (1, 2, 3))
    a = math.radians(t)
    m = b + (f - b) * .42
    x = m + ((f - m) * math.cos(a) if math.cos(a) > 0 else (m - b) * math.cos(a))
    return (x + out * math.cos(a), (w + out) * math.copysign(abs(math.sin(a)) ** .88, math.sin(a)), HEAD + z)


FACE = [(-.030, .112, .030, .024), (-.020, .126, -.020, .042), (.000, .128, -.060, .058), (.024, .122, -.085, .069), (.040, .128, -.095, .075), (.052, .129, -.100, .079), (.066, .125, -.104, .083), (.100, .128, -.110, .090),
        (.130, .124, -.115, .095), (.152, .132, -.115, .097), (.190, .126, -.112, .096), (.225, .104, -.100, .085), (.250, .070, -.078, .062)]      # height, front, back, half width


def build():
    m = fg.colours("p_", C, far=("shoe", "wood"))
    more = dict(sleeve="robe", tier="robe", sleeveF="robe", collar="robe", chest="robe", ear="skin", neck="skin", bun="hair", inside="line", hand="wood", handF="wood", joint="wood", jointF="wood", sash="belt", knot="belt", brow="hair", mouth="line",
                rod="iron", knee="iron", ring="iron", hook="iron", clapA="board", clapB="board", loop="hole", stub="iron")
    for k, like in more.items():
        m[k] = im.ink_material("p_" + k, *C[like], part="p_" + k, emissive=C[like][0] == C[like][1])
    m["moss"] = im.ink_material("p_moss", *MOSS, part="p_robe")
    m["inside"] = im.ink_material("p_inside", "#1D181A", "#1D181A", part="p_inside")
    m["shade"] = im.ink_material("p_shade", "#292224", "#292224", part="p_shade")
    arm, rest, parent = rig.build_armature("KeeperRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        # she has no legs: whatever the hem might show, it shows only its own black lining
        shoe(m["shoe" + F], m["wood" + F], arm, tag, y, az)
        # an arm of pale wood: a ball at the elbow, a ball at the wrist, rings round them
        ez, wz = q["e" + tag], q["w" + tag]
        y = sd * D["sh_w"]
        A, J = m["wood" + F], m["joint" + F]
        fg.limb("uarm" + tag, A, arm, [(0, y, sh - .08, .030, .030), (0, y, sh - .14, .046, .042), (0, y, ez + .05, .038, .036), (0, y, ez + .045, .030, .030)], [("uarm" + tag, -9)], n=18)
        fg.put("elbow" + tag, im.ellipsoid((0, y, ez), (.041, .036, .041), 20, 12), J, arm, "farm" + tag)
        fg.limb("farm" + tag, A, arm, [(0, y, ez - .040, .030, .030), (0, y, ez - .046, .044, .041), (.003, y, ez - .13, .045, .041), (0, y, wz + .075, .031, .029), (0, y, wz + .045, .030, .028)], [("farm" + tag, -9)], n=18)
        fg.put("wrist" + tag, im.ellipsoid((0, y, wz + .020), (.031, .031, .031), 18, 10), J, arm, "farm" + tag)
        fg.limb("band" + tag, A, arm, [(0, y, wz + .062, .031, .029), (0, y, wz + .056, .038, .036), (0, y, wz + .036, .037, .035), (0, y, wz + .032, .028, .027)], [("farm" + tag, -9)], n=18)
        sleeve("sleeve" + tag, m["sleeve" + F], m["inside"], arm, tag)
    sleeve("tier", m["tier"], m["inside"], arm, "N", True)

    # the far hand: a fist round the rod, four fingers and a thumb; the back of the hand goes to the wrist
    g = rest["weapon"].translation
    for i, (x, r) in enumerate(((.046, .0190), (.016, .0200), (-.014, .0195), (-.043, .0175))):
        ring = [Vector((x, -.040 * math.sin(a) * 1.05 - .004, .040 * math.cos(a) - .004)) for a in (math.radians(v) for v in (-35, 5, 45, 90, 135, 180, 215))]
        fg.put(f"k{i}", im.sweep([g + p for p in ring], [r * .8, r, r * 1.05, r, r * .95, r * .85, r * .5], 10), m["handF"], arm, "weapon")
    fg.put("ball", fg.lump(tuple(g + Vector((0, .018, .004))), (.112, .060, .078), .7), m["handF"], arm, "weapon")
    fg.put("fthumb", im.sweep([g + Vector(p) for p in ((-.030, .010, .034), (.012, -.012, .046), (.046, -.030, .034), (.070, -.036, .014))], [.020, .021, .018, .008], 10), m["handF"], arm, "weapon")
    y, wz = D["sh_w"], q["wF"]
    fg.limb("backhand", m["handF"], arm, [(0, y, wz + .004, .026, .026), (0, y, wz - .02, .036, .030), (0, y, wz - .06, .046, .032), (0, y, wz - .075, .036, .026)], [("handF", -9)], n=16)
    # the short dark piece the fist holds. All that sticks out further is exact and laid on
    fg.put("stub", im.prism([(g.x + a, g.z + b) for a, b in ((-.080, -.0165), (.074, -.0165), (.074, .0165), (-.080, .0165))], g.y - .014, g.y + .014), m["stub"], arm, "weapon", smooth=False)
    add = fg.flat_parts(arm, rest)
    add("rod", [(-.105, -.0165), (ROD, -.0165), (ROD, .0165), (-.105, .0165)], m["rod"], .012)
    e = rest["end"].translation
    disc = lambda r, n=20, cx=0.0, cz=0.0: [(cx + r * math.cos(math.tau * i / n), cz + r * math.sin(math.tau * i / n)) for i in range(n)]
    flat = lambda name, bone, poly, mat, t: fg.put(name, im.prism([(rest[bone].translation.x + a, rest[bone].translation.z + b) for a, b in poly], rest[bone].translation.y - t, rest[bone].translation.y + t), m[mat], arm, bone, smooth=False)
    flat("knee", "end", disc(.034), "knee", .018)
    flat("ring", "end", [(.012, -.021), (.052, -.021), (.052, .021), (.012, .021)], "ring", .016)
    path = [(.04, 0)] + [(DROP - .034, 0)] + [(DROP - .034 + .030 * math.sin(a), .030 - .030 * math.cos(a)) for a in (math.radians(v) for v in range(20, 200, 20))] + [(DROP - .062, .058)]
    hw, left, right = .0088, [], []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = Vector((b[0] - a[0], b[1] - a[1])).normalized()
        left.append((p[0] - d.y * hw, p[1] + d.x * hw))
        right.append((p[0] + d.y * hw, p[1] - d.x * hw))
    flat("hook", "end", left + right[::-1], "hook", .006)
    # the clappers
    for k in "BA":
        o = "board" + k
        flat("clap" + k, o, [(0, -WIDE / 2 + .006), (.006, -WIDE / 2), (BOARD, -WIDE / 2), (BOARD, WIDE / 2), (.006, WIDE / 2), (0, WIDE / 2 - .006)], "clap" + k, .010)
        c = [(rest[o].translation.x + a, rest[o].translation.y - .0115, rest[o].translation.z + b) for a, b in disc(.0135, 16, BOARD - .055)]
        fg.put("hole" + k, (c, [tuple(range(16))]), m["hole"], arm, o, smooth=False)
    flat("loop", "strap", [(-.028, -.005), (.050, -.004), (.050, .004), (-.028, .005)], "loop", .002)

    # the near hand, closed: over the top of the clappers, four fingers on the viewer's side of them, the thumb behind
    w = rest["palm"].translation
    fg.put("grip", im.loft([[(w.x + rx * math.cos(t), w.y - .014 + ry * math.sin(t), w.z - z) for t in (math.tau * j / 20 for j in range(20))] for z, rx, ry in ((-.004, .026, .022), (.022, .036, .027), (.070, .046, .030), (.105, .047, .026), (.118, .042, .018))]), m["hand"], arm, "grip")
    for i, (x, l) in enumerate(((.036, .105), (.013, .122), (-.011, .118), (-.034, .096))):
        p = Vector((w.x + x, w.y - .036, w.z - .098))
        fg.put(f"n{i}", im.sweep([p, p + Vector((x * .10, -.016, -.036)), p + Vector((x * .16, -.013, -l * .62)), p + Vector((x * .14, .006, -l))], [.0155, .0155, .0135, .005], 10), m["hand"], arm, "grip")
    p = Vector((w.x + .036, w.y + .012, w.z - .045))
    fg.put("nthumb", im.sweep([p, p + Vector((.024, .026, -.045)), p + Vector((.022, .032, -.088))], [.017, .016, .007], 10), m["hand"], arm, "grip")
    # and open: every joint a bone
    palm = [((-.004, .024, .021), 0), ((.022, .034, .023), .022), ((.065, .042, .022), .065), ((.105, .043, .019), .105), ((.120, .038, .014), .120)]
    fg.put("palm", im.loft([[(w.x + x * 0 + h * math.sin(t), w.y + wd * math.cos(t), w.z - x) for t in (math.tau * j / 20 for j in range(20))] for (x, wd, h), _ in palm]), m["hand"], arm, "openN")
    straight = fingers(rest["handN"], dict(f0=0, f1=0, f2=0, f3=0, f4=0, fan=6))
    for i, (_, _, long) in enumerate(FINGERS):
        for j in range(3):
            F0 = straight[f"g{i}{j}"]
            a, d, l = F0.translation, F0.col[1].xyz, long * JOINT[j]
            r0, r1 = (.0152, .0138, .0120)[j], (.0138, .0120, .0040)[j]
            fg.put(f"g{i}{j}", im.sweep([a - d * .006, a, a + d * l * .55, a + d * l], [r0 * .9, r0, (r0 + r1) / 2 + (.002 if j == 2 else 0), r1], 10), m["hand"], arm, f"g{i}{j}")
    for j, l in enumerate((.062, .058)):
        F0 = straight[f"g4{j}"]
        a, d = F0.translation, F0.col[1].xyz
        fg.put(f"g4{j}", im.sweep([a - d * .01, a, a + d * l * .6, a + d * l], [.0165, .0175, .0145, (.014, .004)[j]], 10), m["hand"], arm, f"g4{j}")

    # the robe
    fg.limb("chest", m["chest"], arm, [(0, 0, chest + .0, .096, .114), (0, 0, chest + .045, .094, .112), (.004, 0, chest + .12, .112, .134), (.010, 0, chest + .22, .128, .166), (.004, 0, sh - .03, .120, .192), (-.004, 0, sh + .035, .088, .160), (-.004, 0, neck + .012, .058, .062)],
            [("chest", chest + .02), ("spine", 0)], .06, 40)
    robe(m, arm)
    on_robe("wrap", m["line"], arm, [(.03, .02), (.03, .55), (.03, .97)], .006, .012)
    on_robe("slit", m["inside"], arm, [(.03, .80), (.06, .90), (.12, .985)], [.002, .012, .034], .010)
    on_robe("fold1", m["line"], arm, [(2.45, .16), (2.75, .50), (2.60, .80)], [.002, .007, .002])
    on_robe("fold2", m["line"], arm, [(4.6, .30), (4.4, .62), (4.7, .93)], [.002, .007, .003])
    # the sash, its knot, its two ends
    fg.limb("sash", m["sash"], arm, [(0, 0, chest + .002, .100, .118), (0, 0, chest + .006, .108, .127), (0, 0, chest + .085, .106, .125), (0, 0, chest + .090, .098, .116)], [("chest", chest + .02), ("spine", 0)], .06, 40)
    decal("turn", m["line"], arm, "chest", [(-150, chest + .040), (30, chest + .052), (30, chest + .058), (-150, chest + .046)], .1095, .1285)
    k0 = around(-24)
    kc = Vector((k0.x * .112, k0.y * .132, chest + .044))
    fg.put("knot", fg.lump(tuple(kc), (.046, .062, .070), .7), m["knot"], arm, "chest")
    on_robe("end1", m["sash"], arm, [(.02, .012), (-.02 + .06, .16), (.16, .33)], [.014, .026, .030], .026)
    on_robe("end2", m["knot"], arm, [(.42, .012), (.62, .20), (.72, .42)], [.014, .026, .030], .022)
    # collar, closing, two toggles
    fg.limb("collar", m["collar"], arm, [(-.004, 0, neck - .025, .072, .080), (-.004, 0, neck + .02, .064, .066), (0, 0, neck + .098, .062, .062), (0, 0, neck + .099, .052, .052), (0, 0, neck + .05, .05, .05)], [("neck", neck + .02), ("chest", 0)], .04, 28)
    decal("closing", m["line"], arm, "chest", [(-23, neck - .03), (-19, neck - .03), (-21, sh - .08), (-25, chest + .095), (-28, chest + .095), (-25, sh - .08)], .1255, .172, .004)
    for i, z in enumerate((sh - .005, sh - .062)):
        a0 = around(-23)
        rx, ry = .122, .170
        c, t = Vector((a0.x * rx + .006, a0.y * ry, z)), Vector((-math.sin(math.radians(-23)) * rx, math.cos(math.radians(-23)) * ry, 0)).normalized()
        fg.put(f"toggle{i}", im.sweep([c - t * .050 - Vector((0, 0, -.004)), c - t * .034, c, c + t * .034, c + t * .050 + Vector((0, 0, .004))], [.013, .0085, .0095, .0085, .013], 10), m["toggle"], arm, "chest")

    # neck and head: a narrow calm face, the hair combed close, a low bun with two pins
    fg.limb("neck", m["neck"], arm, [(-.002, 0, neck + .02, .044, .044), (.0, 0, head - .02, .042, .042), (.004, 0, head + .06, .048, .050)], [("neck", head - .03), ("head", 0)], .04)
    ts = [k * 15 for k in range(24)]
    fg.put("face", im.loft([[skin(t if t <= 180 else t - 360, r[0]) for t in ts] for r in FACE]), m["skin"], arm, "head")
    h = head
    fg.put("nose", im.loft([[(.112, -.014, h + .076), (.112, .014, h + .076), (.116, 0, h + .150)], [(.154, -.003, h + .083), (.154, .003, h + .083), (.129, 0, h + .142)]]), m["skin"], arm, "head", smooth=False)

    def draw(name, mat, poly, out):
        pts, n = [], 6
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        fg.put(name, ([skin(*p, out) for p in pts] + [skin(t, z, out)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, "head", smooth=False)
    for s in (-1, 1):
        draw(f"iris{s}", m["iris"], [(s * 24, .121), (s * 47, .122), (s * 47, .133), (s * 24, .133)], .004)
        draw(f"lid{s}", m["eye"], [(s * 17, .124), (s * 30, .134), (s * 54, .133), (s * 63, .141), (s * 32, .144), (s * 16, .134)], .006)
        draw(f"low{s}", m["eye"], [(s * 24, .1165), (s * 48, .118), (s * 48, .121), (s * 24, .120)], .006)
        draw(f"brow{s}", m["brow"], [(s * 14, .162), (s * 34, .176), (s * 60, .170), (s * 34, .1815), (s * 12, .168)], .005)
        draw(f"mouth{s}", m["mouth"], [(s * 0, .0400), (s * 27, .0355), (s * 27, .0390), (s * 0, .0440)], .004)
        fg.put(f"ear{s}", im.ellipsoid((-.022, .088 * s, h + .092), (.024, .012, .037), 14, 8), m["ear"], arm, "head")
        # one smooth strand from the parting, in front of the ear, to below the jaw
        fg.put(f"side{s}", im.sweep([(.004, .030 * s, h + .262), (.020, .070 * s, h + .222), (.018, .094 * s, h + .150), (.014, .096 * s, h + .070), (.018, .088 * s, h + .000), (.026, .080 * s, h - .060)], [.022, .026, .022, .017, .011, .002], 10), m["hair"], arm, "head")
    tilt = Matrix.Translation((0, 0, h + .17)) @ Matrix.Rotation(math.radians(-17), 4, "Y") @ Matrix.Translation((0, 0, -h - .17))
    fg.put("cap", im.ellipsoid((-.036, 0, h + .170), (.120, .111, .104), 32, 18), m["hair"], arm, "head", tilt)
    fg.put("nape", im.ellipsoid((-.080, 0, h + .092), (.056, .080, .078), 20, 12), m["hair"], arm, "head")
    fg.put("bun", im.ellipsoid((-.142, 0, h + .030), (.066, .062, .064), 24, 14), m["bun"], arm, "head")
    for i, (a, b) in enumerate((((-.085, -.045, .070), (-.262, -.050, .128)), ((-.080, -.050, .066), (-.262, -.055, .040)))):
        a, b = Vector(a) + Vector((0, 0, h)), Vector(b) + Vector((0, 0, h))
        fg.put(f"pin{i}", im.sweep([a, a.lerp(b, .5), b - (b - a) * .08, b - (b - a) * .05, b], [.0060, .0060, .0062, .0100, .0085], 8), m["pin"], arm, "head")
    # her head is a little larger than it is written above
    big = Matrix.Translation((0, 0, h - .02)) @ Matrix.Diagonal((1.16, 1.10, 1.07, 1)) @ Matrix.Translation((0, 0, -h + .02))
    for ob in [o for o in bpy.context.scene.objects if o.type == "MESH" and [g.name for g in o.vertex_groups] == ["head"]]:
        ob.data.transform(big)
    return arm, rest, parent, D


def shoe(mat, wood, arm, tag, y, az):
    """A plain court shoe on a thick sole. Only its toe is ever seen."""
    k, bone = .118, "shoe" + tag
    secs = []
    for x, zc, hh, ww in ((-.080, -.030, .030, .70), (-.066, -.010, .055, .92), (.0, -.012, .058, 1.0), (.06, -.034, .046, 1.0), (.12, -.052, .036, 1.04), (.18, -.062, .028, .98), (.222, -.070, .018, .76), (.240, -.076, .010, .42)):
        secs.append([(x, y + ww * .044 * math.cos(t), az + zc + hh * math.sin(t)) for t in (math.tau * j / 20 for j in range(20))])
    fg.put("shoe" + tag, im.loft(secs), mat, arm, bone)
    sole = [(.040, -D["ankle"]), (.225, -D["ankle"]), (.243, -.085), (.225, -.070), (.10, -.060), (.05, -.045)]
    fg.put("sole" + tag, im.prism([(x, az + z) for x, z in sole], y - .042, y + .042), mat, arm, bone, smooth=False)
    fg.put("heel" + tag, im.prism([(x, az + z) for x, z in ((-.078, -.03), (-.066, -D["ankle"]), (-.020, -D["ankle"]), (-.012, -.03))], y - .034, y + .034), mat, arm, bone, smooth=False)
    fg.limb("ankle" + tag, wood, arm, [(0, y, az + .055, .034, .032), (0, y, az + .01, .036, .034), (.012, y, az - .03, .046, .036)], [(bone, -9)], n=14)
