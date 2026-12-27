"""Signal Marshal: old, broad, calm. A long coat, a lamp in the chest, a fan of plates on the back, a blade as long as he is tall.
Rough model for posing; blade, fan and lamp are exact and never drawn over.

The blade is always in the FAR hand, the near one joins it for the blow. The fan is always on his back. Its plates turn round one pin,
each by itself: P["fo"] opens it (0 folded down along the back, 1 open), P["fa"] turns it as a whole, P["fw"] lets the last plates lag behind,
P["fs"] shakes them. None of that needs a new drawing of him (D["free"]).

Everything loose is moved by clips_marshal.py and written into the pose as points; here it only becomes bones.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import figure as fg
import inkmat as im
import rig

# ------------------------------------------------------------------ what is loose, as it hangs when he stands straight
HIP = 1.44
SKIRT = [(46, 1.06), (70, 1.02), (100, 1.10), (140, .98), (180, 1.14), (220, .98), (258, 1.12), (288, 1.00), (314, 1.10)]       # round the hips: angle (0 forward, 90 far side), length
ROWS = 5                                                # points on a strand; the first one sits on the hips
WAIST = (.205, .250, .10)                               # half depth, half width, height over the hips
MOUTH = 8                                               # points round the mouth of a sleeve
LOCKS = [((-.030, .03, .345), (-1.0, .02, .20), .30, .050), ((-.075, -.05, .315), (-1.0, -.05, .06), .36, .058), ((-.110, .05, .265), (-1.0, .02, -.02), .34, .060),
         ((-.120, -.05, .205), (-1.0, -.06, -.14), .33, .056), ((-.120, .04, .140), (-.95, .02, -.30), .27, .050), ((-.070, -.105, .165), (-.86, -.10, -.42), .22, .042)]
LINKS = 4                                               # points on a lock


def strand(k):
    """Where the points of a strand of the coat are at rest."""
    a, long = SKIRT[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rx, ry, z = WAIST
    top, out = Vector((rx * c, ry * s, HIP + z)), Vector((c * .30, s * .30, -1)).normalized()
    return [top + out * long * i / (ROWS - 1) for i in range(ROWS)]


def lock(k):
    p, d, long, _ = LOCKS[k]
    p, d = Vector(p) + Vector((0, 0, HEAD)), Vector(d).normalized()
    return [p + d * long * i / (LINKS - 1) + Vector((0, 0, .025 * math.sin(i / (LINKS - 1) * math.pi))) for i in range(LINKS)]


def mouth(tag):
    y, z = (-1 if tag == "N" else 1) * D["sh_w"], SH - D["uarm"] - .150
    return [Vector((.200 * math.cos(math.tau * i / MOUTH), y * 1.04 + .185 * math.sin(math.tau * i / MOUTH), z)) for i in range(MOUTH)]


# ------------------------------------------------------------------ bones for it
def _moved(name, rest):
    """A bone that only carries its own point from where it is at rest to where the pose has it."""
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


def _link(k, i):
    """One link of a lock of hair: turned from the way it runs at rest to the way it runs now."""
    a, b = lock(k)[i], lock(k)[i + 1]
    r = rig.frame(a, b - a, (0, 1, 0)).inverted()

    def place(P, D, T):
        n = [f"h{k}{j}" for j in (i, i + 1)]
        if n[0] + "x" not in P:
            return REST[f"h{k}{i}"]
        p, q = (Vector((P[m + "x"], P[m + "y"], P[m + "z"])) for m in n)
        return rig.frame(p, q - p, (0, 1, 0)) @ r @ REST[f"h{k}{i}"]
    return place


def _lamp(P, D, T):
    """The lamp sits in the chest. The feet are turned here too, each by itself: P["nt"], P["ft"], 0 forward, 90 at the viewer, 180 backwards."""
    for tag, a, t in (("N", "nfa", "nt"), ("F", "ffa", "ft")):
        if t in P:
            f, y = math.radians(P[a]), math.radians(P[t])
            T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    if P.get("swap", 0) > .5:                              # while he turns, the other hand takes the blade over: from then on it is the far one
        h = T["handN"]
        T["weapon"] = rig.frame(h @ Vector((0, D["hand"] * .6, 0)), T["weapon"].col[1].xyz, T["weapon"].col[0].xyz)
    return T["chest"] @ REST["chest"].inverted() @ REST["lamp"]


# ------------------------------------------------------------------ the fan
PLATES = 7
APART = 26.0                                            # degrees from plate to plate when it is open, and when it is folded
SHUT = 2.2
DOWN = 256.0                                            # where the first plate points: down along the back. 90 is up, 180 behind him
HUB = Vector((-.42, 0, 0))                              # the pin, from the shoulders: behind, and up
HUB_UP = .22
TURNED = 20.0                                           # the fan never looks straight at the viewer: a thick thing, seen a little from the front


def hub(T):
    """Where the pin is. It goes with the chest, but it is always behind him in the picture, and never edge on."""
    p = T["chest"] @ Vector((0, D["sh_up"] + HUB_UP, HUB.x))
    return Vector((p.x, .46 + .25 * p.y, p.z))


def plate_angle(P, k):
    o = P.get("fo", 1.0)
    full = (PLATES - 1) * APART
    a = min(k * APART, max(o, 0) * full) if o <= 1 else k * APART * o        # the last one runs ahead and leaves the others where they belong
    a = max(a, k * SHUT * (1 - .5 * max(o, 0)))
    return a + (k / (PLATES - 1)) ** 2 * P.get("fw", 0.0) + math.sin(k * 2.2 + 1) * P.get("fs", 0.0)


def _plate(k):
    def place(P, D, T):
        c = T["chest"].col[1].xyz                         # it leans with his back
        lean = math.degrees(math.atan2(c.x, c.z))
        a = math.radians(DOWN - lean * .8 + P.get("fa", 0.0) - plate_angle(P, k))
        t = math.radians(TURNED)
        d = Vector((math.cos(a) * math.cos(t), math.cos(a) * math.sin(t), math.sin(a)))
        return rig.frame(hub(T) + Vector((0, .016 * k, 0)), d, (-math.sin(t), math.cos(t), 0))
    return place


def _pin(P, D, T):
    t = math.radians(TURNED)
    return rig.frame(hub(T), (0, 0, 1), (-math.sin(t), math.cos(t), 0))


def _arm(P, D, T):
    """The strut from his back to the pin."""
    a = T["chest"] @ Vector((.02, D["sh_up"] - .06, -.12))
    return rig.frame(a, hub(T) + Vector((0, .03, 0)) - a, (0, 1, 0))


HEAD = HIP + .11 + .22 + .40 + .07
SH = HIP + .33 + .31
D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.13, tails=(), tail_seg=.12, spine0=.11, spine=.22, chest=.40, neck=.07, head=.39, sh_w=.370, sh_up=.31, uarm=.43, farm=.41, hand=.12,
         hip_w=.130, thigh=.67, shin=.62, foot=.27, armed="F", blade=2.15)
BLADE = ("steel", "spine", "shine", "edge", "groove", "cheek", "guard", "notch", "grip", "pommel")
FAN = tuple(f"{n}{k}" for k in range(PLATES) for n in ("plate", "rim")) + ("side0", "side1", "cap0", "cap1", "pin", "collar_", "strut")
LAMP_ = ("ring", "bezel", "lamp")
D["apart"] = D["exact"] = BLADE + FAN + LAMP_
D["lone"] = 1
D["free"] = ("fo", "fa", "fw", "fs")                    # two poses that differ only in these are one drawing
LAMP = Vector((.236, 0, HIP + .33 + .175))
STRUT = (Vector((-.12, .02, SH - .06)), Vector((HUB.x, .49, SH + HUB_UP)))
_hub0 = Vector((HUB.x, .46, SH + HUB_UP))
D["more"] = dict(lamp=_lamp, pin=_pin, strut=_arm, **{f"plate{k}": _plate(k) for k in range(PLATES)})
for _k in range(len(SKIRT)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k}{_i}"] = _moved(f"c{_k}{_i}", _p)
for _t in "NF":
    for _i, _p in enumerate(mouth(_t)):
        D["more"][f"s{_t}{_i}"] = _moved(f"s{_t}{_i}", _p)
for _k in range(len(LOCKS)):
    for _i in range(LINKS - 1):
        D["more"][f"h{_k}{_i}"] = _link(_k, _i)
_up, _lat = Vector((0, 0, 1)), Vector((0, 1, 0))
D["lay"] = dict(lamp=lambda T: rig.frame(LAMP, _up, _lat), pin=lambda T: rig.frame(_hub0, _up, _lat), strut=lambda T: rig.frame(STRUT[0], STRUT[1] - STRUT[0], _lat),
                **{f"plate{k}": (lambda T, k=k: rig.frame(_hub0 + Vector((0, .016 * k, 0)), _up, _lat)) for k in range(PLATES)})
REST = rig.rest_frames(D)
D["points"] = dict(lamp=("lamp", 0, 0, 0), fan=("pin", 0, 0, 0), foot=("weapon", 0, D["blade"] - .08, 0), guard=("weapon", 0, .24, 0))

NIGHT = "#201E29"
C = dict(coat=("#46435F", NIGHT), trim=("#B06C4C", "#6B4335"), lining=("#DD6954", "#A34A42"), cloth=("#4A4351", NIGHT), boot=("#57505C", "#2A2731"), wrap=("#544D5A", "#2A2731"), suit=("#26232E", "#1B1922"),
         skin=("#DBC1AA", "#A38574"), hair=("#8C8486", "#4A4550"), glove=("#4A4451", "#26232D"), eye=("#1B1922", "#1B1922"), seam=("#7A6358", "#7A6358"), shade=("#4A4048", "#4A4048"), socket=("#17151C", "#17151C"),
         # exact
         steel=("#46414F", "#46414F"), spine=("#B06C4C", "#B06C4C"), shine=("#E09A6C", "#E09A6C"), edge=("#5E5868", "#5E5868"), groove=("#FA7856", "#FA7856"), cheek=("#7A4B39", "#7A4B39"), guard=("#C07C55", "#7A4B39"),
         notch=("#3A2A2A", "#3A2A2A"), grip=("#3B3541", "#24212B"), plateA=("#4B4869", "#4B4869"), plateB=("#403C52", "#403C52"), rim=("#B06C4C", "#B06C4C"), side=("#24212B", "#24212B"), cap=("#C07C55", "#7A4B39"),
         ring=("#3A3541", "#24212B"), bezel=("#17151C", "#17151C"), lamp=("#FA7856", "#FA7856"))


# ------------------------------------------------------------------ shapes
def decal(name, mat, arm, bones, poly, rx, ry, dx=0.0):
    """A flat piece laid round the body. poly: (angle, height)."""
    pts = [Vector(p) for p in poly]
    out = delaunay_2d_cdt(pts, [], [list(range(len(pts)))], 1, 1e-6)
    v, f = [tuple(p) for p in out[0]], [tuple(q) for q in out[2]]
    for _ in range(3):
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
    ob = im.mesh_object(name, [(rx * math.cos(math.radians(a)) + dx, ry * math.sin(math.radians(a)), z) for a, z in v], f, mat)
    return rig.bind(ob, arm, bones(ob) if callable(bones) else bones)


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


LAST = len(SKIRT) - 1
# where the front edges of the coat turn over and show the lining: (strand, height); and the bronze band along them
FOLDS = [[(0, .38), (1.0, 1.0), (0, 1.0)], [(LAST, .38), (LAST - 1.0, 1.0), (LAST, 1.0)]]
BANDS = [[(0, .0), (.55, .0), (.50, .30), (.26, .46), (0, .36)], [(LAST, .0), (LAST - .55, .0), (LAST - .50, .30), (LAST - .26, .46), (LAST, .36)]]


def skirt(m, arm):
    """The coat below the waist: straight folds from strand to strand, soft from top to bottom."""
    n = LAST
    pts = [Vector((i / 4, j / 16)) for i in range(4 * n + 1) for j in range(17)]
    edges = []
    for f in FOLDS + BANDS:
        a = len(pts)
        for p, q in zip(f, f[1:] + f[:1]):
            pts += [Vector((p[0] + (q[0] - p[0]) * i / 12, p[1] + (q[1] - p[1]) * i / 12)) for i in range(12)]
        edges += [(a + i, a + (i + 1) % (12 * len(f))) for i in range(12 * len(f))]
    b = len(pts)
    pts += [Vector((0, 0)), Vector((n, 0)), Vector((n, 1)), Vector((0, 1))]
    edges += [(b, b + 1), (b + 1, b + 2), (b + 2, b + 3), (b + 3, b)]
    v, _, faces, *_ = delaunay_2d_cdt(pts, edges, [], 1, 1e-6)

    def inside(p, poly):
        hit = False
        for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
            if (y0 > p[1]) != (y1 > p[1]) and p[0] < (x1 - x0) * (p[1] - y0) / (y1 - y0) + x0:
                hit = not hit
        return hit
    rest = [strand(k) for k in range(n + 1)]
    co, w = [], {f"c{k}{i}": [0.0] * len(v) for k in range(n + 1) for i in range(ROWS)}
    for q, p in enumerate(v):
        k = min(int(p.x), n - 1)
        u, N, at = p.x - k, spline(p.y), Vector((0, 0, 0))
        for i in range(ROWS):
            for kk, uu in ((k, 1 - u), (k + 1, u)):
                w[f"c{kk}{i}"][q] += uu * N[i]
                at += rest[kk][i] * (uu * N[i])
        co.append(at)
    ob = im.mesh_object("skirt", co, faces, m["coat"], smooth=False)
    for k in ("fold", "band", "inside", "lining", "inside"):          # outside, then what is behind it
        ob.data.materials.append(m[k])
    for f in ob.data.polygons:
        c = sum((v[i] for i in f.vertices), Vector((0, 0))) / len(f.vertices)
        f.material_index = 1 if any(inside(c, q) for q in FOLDS) else 2 if any(inside(c, q) for q in BANDS) else 0
    if ob.data.polygons[0].normal.dot(co[faces[0][0]] - Vector((0, 0, co[faces[0][0]].z))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .020, -1, 3, 0, True
    return ob


def sleeve(name, mat, inner, trim, arm, tag, sh):
    """Wide, open below the elbow, with a bronze edge: the mouth hangs on its own points."""
    y = (-1 if tag == "N" else 1) * D["sh_w"]
    rows, m = [(sh + .130, .085, .080, .78), (sh + .100, .170, .155, .97), (sh - .02, .198, .180, 1.06), (sh - .17, .178, .165, 1.05), (sh - .36, .172, .160, 1.03)], 3 * MOUTH
    v = [(rx * math.cos(math.tau * j / m), y * k + ry * math.sin(math.tau * j / m), z) for z, rx, ry, k in rows for j in range(m)]
    tips = mouth(tag)
    w = {"uarm" + tag: [1.0] * len(v), **{f"s{tag}{i}": [0.0] * len(v) for i in range(MOUTH)}}
    top = v[-m:]
    for part in (.70, 1.0):                                  # where the bronze begins, and the mouth
        for j in range(m):
            i, u = j // 3, (j % 3) / 3
            v.append(tuple(Vector(top[j]).lerp(tips[i].lerp(tips[(i + 1) % MOUTH], u), part)))
            w["uarm" + tag].append(1 - part)
            for q in range(MOUTH):
                w[f"s{tag}{q}"].append(part * ((1 - u) * (q == i) + u * (q == (i + 1) % MOUTH)))
    n = len(rows) + 1
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]
    f.append(tuple(range(m)))
    ob = im.mesh_object(name, v, f, mat)
    for k in (trim, inner, inner):
        ob.data.materials.append(k)
    for k, p in enumerate(ob.data.polygons):
        p.material_index = 1 if (n - 1) * m <= k < n * m else 0
    if ob.data.polygons[m].normal.dot(Vector(v[m]) - Vector((0, y, v[m][2]))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.use_rim = .018, -1, 2, True
    return ob


def tuft(name, mat, arm, k):
    """One lock of hair, flat and pointed."""
    p, r = lock(k), LOCKS[k][3]
    path, size = [], []
    for i in range(LINKS - 1):
        for u in (0, .34, .67):
            path.append(p[i].lerp(p[i + 1], u))
            size.append(r * (1 - ((i + u) / (LINKS - 1)) ** 1.7) + .004)
    path.append(p[-1])
    size.append(.002)
    path.insert(0, p[0] - (p[1] - p[0]) * .12)
    size.insert(0, r * .75)
    v, f = im.sweep(path, size, 10)
    ob = im.mesh_object(name, v, f, mat)
    w = {f"h{k}{i}": [0.0] * len(v) for i in range(LINKS - 1)}
    for q, _ in enumerate(v):
        at = max((q // 10 - 1) / 3, 0)
        i = min(int(at), LINKS - 2)
        u = at - i
        a = min(max(.5 - u, 0), 1) if i else 0                       # shared with the link before, near its joint
        w[f"h{k}{i}"][q] += 1 - a
        if a:
            w[f"h{k}{i - 1}"][q] += a
    return rig.bind(ob, arm, w)


def fan(m, arm):
    """Seven plates like scales, each with a bronze lip. No ribs that run together in the middle: it is armour, not a wheel."""
    o = _hub0
    pol = lambda a, r: (o.x + r * math.sin(math.radians(a)), o.z + r * math.cos(math.radians(a)))
    out = lambda a: .80 - .0032 * (a + 15)                   # each lip runs a step further out than the end of the one before it
    for k in range(PLATES):
        y, b = o.y + .016 * k, f"plate{k}"
        put = lambda name, poly, mat, a, c: fg.put(name, im.prism(poly, y + a, y + c), mat, arm, b, smooth=False)
        rim = [pol(a, out(a)) for a in (-15, -5, 5, 15)]
        put(f"plate{k}", [pol(-9, .17), pol(-15, .30)] + rim + [pol(15, .30), pol(9, .17)], m["plateA" if k % 2 == 0 else "plateB"], -.006, .006)
        put(f"rim{k}", rim + [pol(a, out(a) - .062) for a in (15, 5, -5, -15)], m["rim"], -.010, .004)
    for n, k, s in ((0, 0, -1), (1, PLATES - 1, 1)):         # the first and the last one carry a thick guard
        y, b = o.y + .016 * k, f"plate{k}"
        q = [pol(s * 9, .13), pol(s * 13.5, .775), pol(s * 19.5, .775), pol(s * 24, .13)]
        fg.put(f"side{n}", im.prism(q, y - .075, y + .035), m["side"], arm, b, smooth=False)
        q = [pol(s * 12.5, .74), pol(s * 13.2, .845), pol(s * 20.5, .845), pol(s * 21, .74)]
        fg.put(f"cap{n}", im.prism(q, y - .090, y + .045), m["cap"], arm, b, smooth=False)
    ring = lambda r, y0, y1: im.prism([(o.x + r * math.cos(math.tau * i / 28), o.z + r * math.sin(math.tau * i / 28)) for i in range(28)], y0, y1)
    fg.put("collar_", ring(.165, o.y - .10, o.y + .12), m["side"], arm, "pin", smooth=False)
    fg.put("pin", ring(.105, o.y - .15, o.y - .09), m["cap"], arm, "pin", smooth=False)
    fg.put("strut", im.cylinder(STRUT[0], STRUT[1], .055, .055, 12), m["side"], arm, "strut")


def blade(m, arm, rest):
    add = fg.flat_parts(arm, rest)
    a, b = .30, D["blade"]
    top = lambda u: .160 + .062 * (u - a) / (b - a)
    low = lambda u: -.165 - .075 * (u - a) / (b - a)
    e = b - .15                                               # the back is shorter: the corner of the edge goes first
    add("steel", [(a, low(a)), (b, low(b)), (e, top(e)), (a, top(a))], m["steel"], .030)
    add("spine", [(a, .068), (e + .055, .100), (e, top(e)), (a, top(a))], m["spine"], .040)
    add("shine", [(a, top(a) - .034), (e + .012, top(e) - .034), (e, top(e)), (a, top(a))], m["shine"], .041)
    add("edge", [(a, low(a)), (b, low(b)), (b - .022, low(b) + .058), (a, low(a) + .046)], m["edge"], .031)
    add("groove", [(.56, -.050), (.68, .026), (1.56, .040), (1.70, .095), (1.84, .098), (1.66, -.030), (.70, -.050)], m["groove"], .036)
    add("cheek", [(a, -.030), (.50, -.030), (.60, .062), (a, .068)], m["cheek"], .038)
    add("guard", [(.165, -.200), (.330, -.215), (.330, -.100), (.360, -.060), (.360, .060), (.330, .100), (.330, .215), (.165, .200), (.140, .100), (.140, -.100)], m["guard"], .085)
    add("notch", [(.205, .060), (.285, .060), (.285, .150), (.205, .150)], m["notch"], .087)
    o = rest["weapon"].translation
    fg.put("grip", im.cylinder(o + Vector((-.50, 0, 0)), o + Vector((.15, 0, 0)), .034, .034, 12), m["grip"], arm, "weapon")
    add("pommel", [(-.500, -.048), (-.480, -.070), (-.590, -.078), (-.635, -.044), (-.635, .044), (-.590, .078), (-.480, .070), (-.500, .048)][::-1], m["guard"], .066)
    # nothing of it is ever seen below the floor: where it is stuck, the floor closes round it in a jagged line
    n = 120
    pts = [(-3 + 8 * i / n, .012 + .020 * math.sin(i * 2.4) * (1 if i % 2 else .5)) for i in range(n + 1)]
    floor = im.mesh_object("floor_", *im.prism([(-3, -4)] + [(5, -4)] + pts[::-1], -2, 2), m["side"], smooth=False)
    floor.hide_render = True
    floor.display_type = "WIRE"
    for name in BLADE + ("floor_",):                       # (the cut wants every face to look outwards)
        me, bm = bpy.data.objects[name].data, bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me)
        bm.free()
    for name in BLADE:
        q = bpy.data.objects[name].modifiers.new("Floor", "BOOLEAN")
        q.operation, q.object, q.solver = "DIFFERENCE", floor, "MANIFOLD"


def hands(m, arm, tag, y, wz):
    """A closed fist, and for the near one an open hand as well: P["nopen"] says which."""
    fg.put("fist" + tag, fg.lump((.012, y, wz - .070), (.150, .112, .150), .6), m["glove"], arm, "handN" if tag == "N" else "handF")
    for i in range(4):                                     # four fingers round the grip
        fg.put(f"knuckle{tag}{i}", im.ellipsoid((.062, y + (-1 if tag == "N" else -1) * .012, wz - .018 - .036 * i), (.036, .062, .021), 14, 8), m["finger"], arm, "hand" + tag)


def build():
    m = fg.colours("m_", C, far=("cloth", "boot", "wrap", "coat", "glove"))
    same = lambda n, c: im.ink_material("m_" + n, *C[c], part="m_" + n)
    for n, c in dict(sleeve="coat", collar="coat", fold="lining", band="trim", cuff="trim", cuffF="trim", edgeN="trim", edgeC="trim", spike="hair", finger="glove", plate="skin", belt="cloth", ear="skin", nose="skin", knee="cloth").items():
        m[n] = same(n, c)
    m["inside"] = im.ink_material("m_inside", NIGHT, NIGHT, part="m_inside")
    arm, rest, parent = rig.build_armature("MarshalRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        # wide trousers gathered under the knee, wrapped shins, shoes with a heel
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .75, hz + .06, .165, .130), (0, y * .97, hz - .12, .190, .158), (0, y * 1.05, kz + .22, .172, .158), (.008, y * 1.05, kz + .02, .172, .160),
                                                      (.004, y * 1.05, kz - .10, .170, .156), (0, y * 1.05, kz - .150, .140, .13), (0, y, kz - .16, .08, .076)], [("thigh" + tag, kz), ("shin" + tag, -9)], .10, 9)
        fg.limb("wrap" + tag, m["wrap" + F], arm, [(0, y, kz - .08, .112, .106), (-.008, y, kz - .235, .116, .106), (0, y, kz - .250, .088, .082), (0, y, az + .12, .074, .070)], [("shin" + tag, -9)], n=10)
        fg.limb("bootcuff" + tag, m["boot" + F], arm, [(0, y, az + .150, .080, .078), (0, y, az + .135, .108, .100), (0, y, az + .060, .112, .102), (0, y, az + .05, .07, .07)], [("shin" + tag, -9)], n=10)
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .10, .085, .082), (0, y, az - .02, .092, .086)], [("shin" + tag, -9)], n=14)
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, .44, .150, .092)
        fg.put("heel" + tag, im.box(-.118, .010, y - .066, y + .066, az - .130, az - .050), m["boot" + F], arm, "foot" + tag, smooth=False)
        ez, wz = q["e" + tag], q["w" + tag]
        y = sd * D["sh_w"]
        sleeve("sleeve" + tag, m["sleeve"] if tag == "N" else m["coatF"], m["inside"], m["cuff" + F], arm, tag, sh)
        fg.limb("arm" + tag, m["glove" + F], arm, [(0, y, sh - .16, .068, .064), (0, y, ez + .04, .076, .072), (.004, y, ez - .10, .080, .072), (0, y, wz + .05, .056, .052), (0, y, wz + .0, .058, .054)], [("uarm" + tag, ez), ("farm" + tag, -9)], .05, 14)
        fg.limb("glovecuff" + tag, m["glove" + F], arm, [(0, y, wz + .135, .058, .056), (0, y, wz + .125, .078, .072), (0, y, wz + .040, .068, .064), (0, y, wz + .030, .050, .048)], [("farm" + tag, -9)], n=8)
        hands(m, arm, tag, y, wz)
    blade(m, arm, rest)
    fan(m, arm)

    # body: a dark suit, on it plates of porcelain
    fg.limb("suit", m["suit"], arm, [(0, 0, hz - .06, .150, .185), (0, 0, hz + .10, .145, .190), (0, 0, chest - .02, .145, .195), (.004, 0, chest + .12, .180, .240), (0, 0, sh - .03, .172, .250), (0, 0, sh + .06, .11, .17), (0, 0, neck + .02, .075, .080)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .07, 28)
    trunk = lambda ob: rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .07)
    for s in (-1, 1):
        decal(f"breast{s}", m["plate"], arm, "chest", [(s * 2, sh + .01), (s * 20, sh + .01), (s * 40, sh - .06), (s * 44, chest + .13), (s * 33, chest + .045), (s * 8, chest + .055), (s * 2, chest + .09)], .204, .264)
        decal(f"bone{s}", m["plate"], arm, "chest", [(s * 3, neck - .005), (s * 26, sh + .055), (s * 17, sh + .025), (s * 2, sh + .03)], .172, .205)
        decal(f"belly{s}", m["plate"], arm, trunk, [(s * 3, chest + .015), (s * 36, chest + .005), (s * 34, chest - .10), (s * 24, chest - .20), (s * 3, chest - .20)], .182, .228)
    fg.put("seat", fg.lump((0, 0, hz + .0), (.330, .390, .230), .8), m["cloth"], arm, "hips")
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .185, .178, .215), (hz + .150, .186, .224), (hz + .060, .190, .228)], n=24, thick=.02)
    face = lambda z, r: [(LAMP.x + z, r * math.cos(math.tau * i / 32), LAMP.z + r * math.sin(math.tau * i / 32)) for i in range(32)]
    fg.put("socket", im.loft([face(-.060, .128), face(-.024, .128)]), m["socket"], arm, "chest", smooth=False)
    fg.put("ring", im.loft([face(-.05, .138), face(.012, .138)]), m["ring"], arm, "lamp", smooth=False)
    fg.put("bezel", im.loft([face(.0, .100), face(.016, .100)]), m["bezel"], arm, "lamp", smooth=False)
    fg.put("lamp", im.loft([face(.0, .086), face(.020, .086)]), m["lamp"], arm, "lamp", smooth=False)

    # the coat above the waist: open in front
    rows = [(sh + .085, .125, .185, 52, 308), (sh + .050, .200, .295, 50, 310), (sh - .06, .250, .345, 47, 313), (chest + .08, .256, .340, 44, 316), (chest - .05, .236, .305, 42, 318), (hz + .19, .220, .272, 42, 318), (hz + .10, .208, .253, 46, 314)]
    v = [(rx * math.cos(a), ry * math.sin(a), z) for z, rx, ry, a0, a1 in rows for a in (math.radians(a0 + (a1 - a0) * j / 30) for j in range(31))]
    ob = im.mesh_object("coat", v, [(i * 31 + j, (i + 1) * 31 + j, (i + 1) * 31 + j + 1, i * 31 + j + 1) for i in range(len(rows) - 1) for j in range(30)], m["coat"])
    rig.bind(ob, arm, trunk(ob))
    ob.data.materials.append(m["inside"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset = .02, 0, 0
    for s in (-1, 1):                                           # the bronze band along its edges, from the collar to the waist
        band = [(s * (r[3]), r[0]) for r in rows[1:]]
        wide = [(s * (r[3] + (9 if i < 2 else 10)), r[0]) for i, r in enumerate(rows[1:])]
        v, f = [], []
        for i, r in enumerate(rows[1:]):
            for a in (band[i][0], wide[i][0]):
                v.append(((r[1] + .017) * math.cos(math.radians(a)), (r[2] + .017) * math.sin(math.radians(a)), r[0]))
        for i in range(len(rows) - 2):
            f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        ob = im.mesh_object(f"border{s}", v, f, m["edgeN" if s < 0 else "edgeC"])
        rig.bind(ob, arm, trunk(ob))
    # a high collar that stands away from the jaw
    rows = [(neck + .150, .185, .200), (neck + .115, .188, .204), (neck + .02, .172, .205), (sh + .060, .150, .205)]
    hold = lambda ob: rig.chain_weights(ob, [("neck", neck - .02), ("chest", 0)], .05)
    fg.shell("collar", m["collar"], arm, hold, 46, 314, rows, n=16, thick=.020)
    fg.shell("collaredge", m["edgeC"], arm, hold, 46, 314, [(rows[0][0] + .006, .197, .212), (rows[1][0], .200, .216)], n=16, thick=.010)
    for s in (-1, 1):
        fg.shell(f"collarfront{s}", m["edgeN" if s < 0 else "edgeC"], arm, hold, s * 44, s * 56, [(z, rx + .010, ry + .010) for z, rx, ry in rows], n=2, thick=.008)
    skirt(m, arm)
    fg.limb("neck", m["skin"], arm, [(0, 0, neck - .05, .074, .078), (.012, 0, head + .08, .068, .070)], [("neck", -9)])
    # the head: a heavy jaw, a straight nose, deep eyes, seams of plates in brow and jaw
    rows = [(.118, -.045, .040, .10), (.140, -.022, .068, .165), (.142, .025, .094, .215), (.142, .075, .104, .240), (.140, .125, .108, .258), (.134, .180, .112, .268), (.148, .222, .114, .288), (.136, .285, .106, .270), (.090, .345, .086, .205)]

    def skin(t, z, out=0.0):
        k = min(max(sum(z > r[1] for r in rows[1:-1]), 0), len(rows) - 2)
        u = (z - rows[k][1]) / (rows[k + 1][1] - rows[k][1])
        x, w, d = (rows[k][i] + (rows[k + 1][i] - rows[k][i]) * u for i in (0, 2, 3))
        t = math.radians(t)
        return (x - d * (1 - math.cos(t)) * .5 + out * math.cos(t), (w * 1.02 + out) * math.sin(t), head + z)
    ts = [360 * i / 20 for i in range(20)]
    fg.put("skull", im.loft([[skin((t + 180) % 360 - 180, r[1]) for t in ts] for r in rows]), m["skin"], arm, "head")
    fg.put("nose", ([(.136, 0, head + .215), (.176, 0, head + .105), (.140, -.026, head + .096), (.140, .026, head + .096), (.128, -.016, head + .200), (.128, .016, head + .200)],
                    [(0, 4, 2, 1), (0, 1, 3, 5), (1, 2, 3)]), m["nose"], arm, "head", smooth=False)

    def draw(name, mat, poly, out):
        pts, n = [], 5
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        fg.put(name, ([skin(*p, out) for p in pts] + [skin(t, z, out)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, "head", smooth=False)
    for s in (-1, 1):
        draw(f"brow{s}", m["eye"], [(s * 9, .196), (s * 24, .200), (s * 50, .226), (s * 50, .212), (s * 26, .184), (s * 10, .182)], .008)
        draw(f"slit{s}", m["eye"], [(s * 16, .172), (s * 30, .182), (s * 44, .176), (s * 34, .160), (s * 22, .160)], .006)
        draw(f"seam{s}", m["seam"], [(s * 52, .110), (s * 56, .110), (s * 50, .020), (s * 34, -.010), (s * 32, -.002), (s * 46, .026)], .004)
        fg.put(f"ear{s}", im.ellipsoid((-.030, .114 * s, head + .135), (.034, .016, .050), 12, 8), m["ear"], arm, "head")
    draw("lip", m["shade"], [(-30, .078), (0, .092), (30, .078), (34, .056), (12, .066), (-12, .066), (-34, .056)], .008)
    draw("chin", m["shade"], [(-9, .018), (9, .018), (6, -.012), (-6, -.012)], .006)
    # hair: swept back
    fg.put("cap", im.ellipsoid((-.040, 0, head + .235), (.162, .134, .152), 26, 14), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.085, 0, head + .140), (.090, .100, .120), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r):
        p, d = Vector(p) + Vector((0, 0, head)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .003], 8), m["spike"], arm, "head")
    spike((.070, .02, .330), (-.12, .01, .085), .040)
    spike((.085, -.05, .305), (-.13, -.02, .070), .038)
    spike((.020, .00, .365), (-.15, .00, .060), .042)
    spike((.050, -.105, .255), (-.13, -.035, .010), .034)
    spike((.050, .100, .265), (-.13, .030, .020), .034)
    for k in range(len(LOCKS)):
        tuft(f"lock{k}", m["hair"], arm, k)
    coat = bpy.data.objects["skirt"]                       # no knee and no calf comes through the cloth
    for name in ("seat", "wrapN", "trouserN"):
        leg = bpy.data.objects[name].copy()                # a copy nobody sees, with every face looking outwards
        leg.data, leg.name, leg.hide_render = leg.data.copy(), "under_" + name, True
        coat.users_collection[0].objects.link(leg)
        bm = bmesh.new()
        bm.from_mesh(leg.data)
        bmesh.ops.holes_fill(bm, edges=bm.edges)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(leg.data)
        bm.free()
        leg.display_type = "WIRE"
        q = coat.modifiers.new("Off " + name, "SHRINKWRAP")
        q.target, q.wrap_method, q.wrap_mode, q.offset = leg, "NEAREST_SURFACEPOINT", "OUTSIDE", .050
        coat.modifiers.move(len(coat.modifiers) - 1, len(coat.modifiers) - 2)      # before it gets its thickness
    q = coat.modifiers.new("Even", "CORRECTIVE_SMOOTH")    # and no crumples where it was pushed
    q.factor, q.iterations, q.rest_source = .5, 8, "ORCO"
    coat.modifiers.move(len(coat.modifiers) - 1, len(coat.modifiers) - 2)
    for name in ("under_trouserN", "under_wrapN"):         # once more, where the smoothing let him through again
        q = coat.modifiers.new("Off again " + name, "SHRINKWRAP")
        q.target, q.wrap_method, q.wrap_mode, q.offset = bpy.data.objects[name], "NEAREST_SURFACEPOINT", "OUTSIDE", .030
        coat.modifiers.move(len(coat.modifiers) - 1, len(coat.modifiers) - 2)
    return arm, rest, parent, D


SNUG = ("strike", "stuck", "contract", "pulse", "again", "stagger", "stunned", "rise")      # deep lunges and on his knee: there the coat is pushed off the legs


def clipped(meta):
    for q in bpy.data.objects["skirt"].modifiers:
        if q.type in ("SHRINKWRAP", "CORRECTIVE_SMOOTH"):
            for n, c in meta.items():
                q.show_render = q.show_viewport = n in SNUG
                for what in ("show_render", "show_viewport"):
                    q.keyframe_insert(what, frame=c["start"])
