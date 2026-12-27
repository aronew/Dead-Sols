"""Afterimage: a long coat, a mask, a lamp in the chest, a broad knife. Rough model for posing.

He stands with his chest open to the viewer. The knife is always in the FAR hand, the one that goes in front of him (bare porcelain
forearm); the near hand, behind him, is a black claw. Lengths of the poses are cells, not shares of a smaller figure.

Everything loose is moved by clips_after.py, which works out where it lags behind and writes it into the pose: the skirt of the
coat hangs on strands, the mouth of each sleeve on a ring of points, the hair on locks. Here they only become bones.
"""
import math

import numpy as np
from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

import figure as fg
import inkmat as im
import rig

# ------------------------------------------------------------------ what is loose, as it hangs when he stands straight
HIP = 1.32
SKIRT = [(40, .88), (68, .84), (102, .94), (142, .76), (182, .94), (222, .72), (262, .88)]        # round the hips: angle (0 forward, 90 far side), length
ROWS = 5                                                # points on a strand; the first one sits on the hips
WAIST = (.185, .225, .05)                               # half depth, half width, height over the hips
MOUTH = 8                                               # points round the mouth of a sleeve
LOCKS = [((.030, .01, .285), (-1.0, .02, .26), .58, .062), ((-.040, -.07, .265), (-1.0, -.05, .08), .64, .070), ((-.085, .06, .215), (-1.0, .02, -.04), .58, .070),
         ((-.095, -.07, .150), (-1.0, -.04, -.20), .52, .062), ((-.105, .05, .080), (-.90, .02, -.40), .42, .054), ((-.045, -.125, .120), (-.62, -.08, -.72), .32, .046)]
LINKS = 4                                               # points on a lock


def strand(k):
    """Where the points of a strand of the coat are at rest."""
    a, long = SKIRT[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    rx, ry, z = WAIST
    top, out = Vector((rx * c, ry * s, HIP + z)), Vector((c * .24, s * .24, -1)).normalized()
    return [top + out * long * i / (ROWS - 1) for i in range(ROWS)]


def lock(k):
    p, d, long, _ = LOCKS[k]
    p, d = Vector(p) + Vector((0, 0, HEAD)), Vector(d).normalized()
    return [p + d * long * i / (LINKS - 1) + Vector((0, 0, .05 * math.sin(i / (LINKS - 1) * math.pi))) for i in range(LINKS)]


def mouth(tag):
    y, z = (-1 if tag == "N" else 1) * D["sh_w"], HIP + D["spine0"] + D["spine"] + D["sh_up"] - D["uarm"] - (.045 if tag == "N" else -.01)
    return [Vector((.190 * math.cos(math.tau * i / MOUTH), y + .170 * math.sin(math.tau * i / MOUTH), z)) for i in range(MOUTH)]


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
    """The lamp sits in the chest. P["lamp"] = 0 takes it out: that is how his picture of light is drawn. The feet are turned here
    too, each by itself: P["nt"], P["ft"], 0 forward, 90 at the viewer, 180 backwards."""
    for tag, a, t in (("N", "nfa", "nt"), ("F", "ffa", "ft")):
        if t in P:
            f, y = math.radians(P[a]), math.radians(P[t])
            T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
    return Matrix.Translation((0 if P.get("lamp", 1) > .5 else 40, 0, 0)) @ T["chest"] @ REST["chest"].inverted() @ REST["lamp"]


HEAD = HIP + .10 + .20 + .34 + .07
D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.12, tails=(), tail_seg=.12, spine0=.10, spine=.20, chest=.34, neck=.07, head=.38, sh_w=.285, sh_up=.275, uarm=.36, farm=.34, hand=.10,
         hip_w=.115, thigh=.60, shin=.58, foot=.25, armed="F", blade=.74, apart=("blade", "spine", "guard", "ring", "lamp"), exact=("blade", "spine", "guard", "ring", "lamp"))
LAMP = Vector((.212, 0, HIP + .30 + .165))
D["points"] = dict(lamp=("lamp", 0, 0, 0))              # placed below: every bone here rests in the hand
D["more"] = dict(lamp=_lamp)
for _k in range(len(SKIRT)):
    for _i, _p in enumerate(strand(_k)):
        D["more"][f"c{_k}{_i}"] = _moved(f"c{_k}{_i}", _p)
for _t in "NF":
    for _i, _p in enumerate(mouth(_t)):
        D["more"][f"s{_t}{_i}"] = _moved(f"s{_t}{_i}", _p)
for _k in range(len(LOCKS)):
    for _i in range(LINKS - 1):
        D["more"][f"h{_k}{_i}"] = _link(_k, _i)
REST = rig.rest_frames(D)
_q = REST["lamp"].inverted() @ LAMP
D["points"] = dict(lamp=("lamp", _q.x, _q.y, _q.z))

C = dict(coat=("#3F3E5F", "#201E29"), lining=("#DD6954", "#201E29"), cloth=("#3E3745", "#201E29"), boot=("#3E3745", "#201E29"), suit=("#26232E", "#1B1922"), skin=("#D8BEA7", "#A38574"),
         mask=("#D8BEA7", "#A38574"), hair=("#3B3441", "#1C1A24"), glove=("#2F2A37", "#1B1922"), bronze=("#A86648", "#5E4741"), belt=("#6B5047", "#4A3833"), eye=("#1B1922", "#1B1922"),
         red=("#C8503F", "#C8503F"), mark=("#E08468", "#E08468"), socket=("#17151C", "#17151C"), hot=("#FB8E65", "#FB8E65"), spine=("#9A5B42", "#9A5B42"), guard=("#BE7850", "#7A4E3A"),
         lamp=("#FA7856", "#FA7856"), ring=("#5E4741", "#5E4741"))


# ------------------------------------------------------------------ shapes
def decal(name, mat, arm, bones, poly, rx, ry, dx=0.0):
    """A flat piece laid round the body. poly: (angle, height)."""
    pts, tri = [Vector(p) for p in poly], None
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


# where the edge of the coat turns over and shows its lining: (strand, height), counted from the front edge on the far side
FOLDS = [[(0, .00), (.62, .30), (.40, .02)], [(0, .30), (1.18, .80), (.10, .97), (0, .90)], [(6, .0), (5.35, .28), (6, .52)]]


def skirt(m, arm):
    """The coat below the waist: straight folds from strand to strand, soft from top to bottom."""
    n = len(SKIRT) - 1
    pts = [Vector((i / 4, j / 16)) for i in range(4 * n + 1) for j in range(17)]
    edges = []
    for f in FOLDS:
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
    for k in ("coat", "fold", "inside", "lining", "fold"):          # outside, then what is behind it
        ob.data.materials.append(m[k])
    for f in ob.data.polygons:
        c = sum((v[i] for i in f.vertices), Vector((0, 0))) / len(f.vertices)
        f.material_index = 2 if any(inside(c, q) for q in FOLDS) else 1 if c.x < .75 or c.x > n - .5 else 0
    if ob.data.polygons[0].normal.dot(co[faces[0][0]] - Vector((0, 0, co[faces[0][0]].z))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.material_offset_rim, sol.use_rim = .018, -1, 3, 0, True
    return ob


def sleeve(name, mat, inner, arm, tag, sh, ez):
    """Wide and square, open at the elbow: the mouth hangs on its own points."""
    y = (-1 if tag == "N" else 1) * D["sh_w"]
    rows, m = [(sh + .105, .070, .070, .82), (sh + .075, .138, .125, .98), (sh - .02, .152, .140, 1.02), (sh - .15, .138, .130, 1.0), (sh - .25, .152, .142, 1.0)], 3 * MOUTH
    v = [(rx * math.cos(math.tau * j / m), y * k + ry * math.sin(math.tau * j / m), z) for z, rx, ry, k in rows for j in range(m)]
    tips = mouth(tag)
    w = {"uarm" + tag: [1.0] * len(v), **{f"s{tag}{i}": [0.0] * len(v) for i in range(MOUTH)}}
    for j in range(m):
        i, u = j // 3, (j % 3) / 3
        v.append(tuple(tips[i].lerp(tips[(i + 1) % MOUTH], u)))
        w["uarm" + tag].append(0.0)
        for q in range(MOUTH):
            w[f"s{tag}{q}"].append((1 - u) * (q == i) + u * (q == (i + 1) % MOUTH))
    n = len(rows)
    f = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n) for j in range(m)]
    f.append(tuple(range(m)))
    ob = im.mesh_object(name, v, f, mat)
    ob.data.materials.append(inner)
    if ob.data.polygons[m].normal.dot(Vector(v[m]) - Vector((0, y, v[m][2]))) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.use_rim = .016, -1, 1, True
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


def build():
    m = fg.colours("a_", C, far=("cloth", "boot", "coat"))
    m["fold"] = im.ink_material("a_fold", *C["lining"], part="a_fold")
    m["sleeve"] = im.ink_material("a_sleeve", *C["coat"], part="a_sleeve")
    m["collar"] = im.ink_material("a_collar", *C["coat"], part="a_collar")
    m["cuff"] = im.ink_material("a_cuff", *C["boot"], part="a_cuff")
    m["cuffF"] = im.ink_material("a_cuffF", *C["boot"], part="a_cuffF")
    m["shin"] = im.ink_material("a_shin", *C["cloth"], part="a_shin")
    m["shinF"] = im.ink_material("a_shinF", *C["cloth"], part="a_shinF")
    m["inside"] = im.ink_material("a_inside", "#201E29", "#201E29", part="a_inside")
    m["plate"] = im.ink_material("a_plate", *C["skin"], part="a_plate")
    m["scar"] = im.ink_material("a_scar", *C["mark"], part="a_mask")
    m["buckle"] = im.ink_material("a_buckle", *C["skin"], part="a_buckle")
    arm, rest, parent = rig.build_armature("AfterRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        # wide trousers that end under the knee, narrow shins, heavy boots with a turned top
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .72, hz + .05, .140, .115), (0, y * .95, hz - .10, .178, .150), (0, y * 1.05, kz + .20, .172, .158), (.012, y * 1.05, kz + .02, .182, .168),
                                                      (.004, y * 1.05, kz - .13, .180, .166), (0, y * 1.05, kz - .165, .150, .14), (0, y, kz - .17, .08, .076)], [("thigh" + tag, kz), ("shin" + tag, -9)], .10, 9)
        fg.limb("shin" + tag, m["shin" + F], arm, [(0, y, kz - .10, .098, .092), (-.012, y, kz - .24, .092, .086), (0, y, az + .10, .066, .064)], [("shin" + tag, -9)], n=10)
        fg.limb("bootcuff" + tag, m["cuff" + F], arm, [(0, y, az + .215, .085, .082), (0, y, az + .20, .116, .110), (0, y, az + .105, .108, .104), (0, y, az + .09, .07, .07)], [("shin" + tag, -9)], n=10)
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .13, .085, .082), (0, y, az - .02, .088, .084)], [("shin" + tag, -9)], n=14)
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, .40, .150, .094)
        ez, wz = q["e" + tag], q["w" + tag]
        y = sd * D["sh_w"]
        sleeve("sleeve" + tag, m["sleeve"] if tag == "N" else m["coatF"], m["inside"], arm, tag, sh, ez)
        skin = m["skin"] if F else m["glove"]
        fg.limb("arm" + tag, m["suit"] if tag == "N" else skin, arm, [(0, y, sh - .16, .060, .056), (0, y, ez + .04, .062, .058), (.004, y, ez - .08, .066, .060), (0, y, wz + .06, .042, .040)], [("uarm" + tag, ez), ("farm" + tag, -9)], .05, 14)
        fg.limb("band" + tag, skin if F else m["glove"], arm, [(0, y, wz + .075, .050, .048), (0, y, wz + .070, .062, .060), (0, y, wz + .010, .060, .058), (0, y, wz + .005, .044, .042)], [("farm" + tag, -9)], n=8)
    # the far hand: a closed fist round a short dark grip
    y, wz = D["sh_w"], q["wF"]
    fg.put("fist", fg.lump((.010, y, wz - .062), (.135, .105, .130), .6), m["glove"], arm, "handF")
    g = rest["weapon"].translation
    fg.put("grip", im.cylinder(g + Vector((-.105, 0, 0)), g + Vector((.075, 0, 0)), .030, .030, 10), m["belt"], arm, "weapon")
    add = fg.flat_parts(arm, rest)
    add("blade", [(.13, -.076), (.13, .076), (.47, .080), (D["blade"], .0), (.445, -.080)], m["hot"], .012)
    add("spine", [(.13, .074), (.465, .077), (.545, .030), (.420, .006), (.13, .006)], m["spine"], .014)
    fg.put("guard", im.prism([(g.x + a, g.z + b) for a, b in ((.060, -.062), (.085, -.100), (.135, -.100), (.160, -.062), (.160, .062), (.135, .100), (.085, .100), (.060, .062))], g.y - .05, g.y + .05), m["guard"], arm, "weapon", smooth=False)
    # the near hand: a claw
    y, wz = -D["sh_w"], q["wN"]
    fg.put("palm", fg.lump((.004, y, wz - .055), (.105, .070, .115), .7), m["glove"], arm, "handN")
    for i, (a, long, bend) in enumerate(((-34, .175, 26), (-8, .205, 22), (14, .200, 20), (36, .170, 14))):
        p, path = Vector((.040 * math.sin(math.radians(a)) * 1.4, y, wz - .095)), []
        for j, l in enumerate((0, .36, .34, .30)):
            t = math.radians(a - bend * max(j - 1, 0) * 1.0)
            p = p + Vector((math.sin(t), -.18, -math.cos(t))) * long * l
            path.append(p.copy())
        fg.put(f"finger{i}", im.sweep(path, [.023, .020, .017, .003], 8), m["glove"], arm, "handN")
    p = Vector((.045, y, wz - .03))
    fg.put("thumb", im.sweep([p, p + Vector((.050, -.03, -.030)), p + Vector((.085, -.05, -.085)), p + Vector((.082, -.06, -.140))], [.024, .021, .016, .003], 8), m["glove"], arm, "handN")

    # body: a dark suit, on it plates of porcelain
    fg.limb("suit", m["suit"], arm, [(0, 0, hz - .06, .135, .165), (0, 0, hz + .08, .125, .165), (0, 0, chest - .02, .122, .160), (.004, 0, chest + .10, .158, .205), (0, 0, sh - .03, .150, .215), (0, 0, sh + .05, .095, .15), (0, 0, neck + .02, .062, .066)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .07, 28)
    trunk = lambda ob: rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .07)
    for s in (-1, 1):
        decal(f"breast{s}", m["plate"], arm, "chest", [(s * 2, sh - .015), (s * 16, sh - .02), (s * 38, sh - .075), (s * 42, chest + .12), (s * 31, chest + .035), (s * 6, chest + .05), (s * 2, chest + .09)], .178, .226)
        decal(f"collarbone{s}", m["plate"], arm, "chest", [(s * 3, neck - .005), (s * 22, sh + .045), (s * 14, sh + .005), (s * 2, sh + .01)], .150, .175)
    decal("belly", m["plate"], arm, trunk, [(-26, chest + .015), (0, chest + .035), (26, chest + .015), (14, chest - .115), (-6, chest - .155)], .152, .19)
    fg.put("seat", fg.lump((0, 0, hz + .0), (.270, .330, .200), .8), m["cloth"], arm, "hips")
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .100, .150, .185), (hz + .035, .158, .192)], n=24, thick=.02)
    decal("buckle", m["buckle"], arm, "hips", [(-20, hz + .105), (20, hz + .105), (22, hz + .055), (2, hz + .015), (-22, hz + .055)], .178, .215)
    for z, r in ((LAMP.z, .064),):
        fg.put("socket", im.lathe([(0, .004), (r, .004), (r, -.03), (0, -.03)], 24), m["socket"], arm, "chest", Matrix.Translation((LAMP.x - .022, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), smooth=False)
    face = lambda z, r: [(LAMP.x + z, r * math.cos(math.tau * i / 28), LAMP.z + r * math.sin(math.tau * i / 28)) for i in range(28)]
    fg.put("ring", im.loft([face(-.014, .078), face(-.004, .078)]), m["ring"], arm, "lamp", smooth=False)
    fg.put("lamp", im.loft([face(-.006, .056), face(.0, .056)]), m["lamp"], arm, "lamp", smooth=False)
    fg.put("wire", im.sweep([(.196, 0, LAMP.z - .06), (.192, .002, LAMP.z - .115), (.180, .0, LAMP.z - .165)], [.013, .012, .010], 8), m["bronze"], arm, "chest")

    # the coat above the waist: open in front
    rows = [(sh + .075, .105, .165, 50, 310), (sh + .045, .165, .245, 49, 311), (sh - .06, .205, .275, 48, 310), (chest + .08, .208, .268, 48, 306), (chest - .05, .190, .240, 46, 296), (hz + .12, .182, .222, 42, 276), (hz + .05, .186, .226, 40, 262)]
    v = [(rx * math.cos(a), ry * math.sin(a), z) for z, rx, ry, a0, a1 in rows for a in (math.radians(a0 + (a1 - a0) * j / 24) for j in range(25))]
    ob = im.mesh_object("coat", v, [(i * 25 + j, (i + 1) * 25 + j, (i + 1) * 25 + j + 1, i * 25 + j + 1) for i in range(len(rows) - 1) for j in range(24)], m["coat"])
    rig.bind(ob, arm, trunk(ob))
    ob.data.materials.append(m["lining"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset = .02, 0, 0
    for s in (-1, 1):                                           # and its turned edges
        decal(f"lapel{s}", m["fold"] if s > 0 else m["fold"], arm, trunk, [(s * 48, chest + .02), (s * 74, chest - .06), (s * 66, hz + .05), (s * 48, hz + .06)], .222, .262)
        decal(f"revers{s}", m["collar"], arm, "chest", [(s * 40, sh + .045), (s * 76, sh + .055), (s * 80, sh - .10), (s * 52, chest + .03), (s * 45, chest + .08)], .222, .290)
    fg.shell("collar", m["collar"], arm, lambda ob: rig.chain_weights(ob, [("neck", neck + .0), ("chest", 0)], .05), 58, 302, [(neck + .105, .195, .225), (neck + .02, .178, .225), (sh + .055, .140, .215)], n=14, thick=.018)
    skirt(m, arm)
    # neck, and the wire that runs from behind the ear down to the lamp
    fg.limb("neck", m["suit"], arm, [(0, 0, neck - .03, .062, .066), (.010, 0, head + .06, .056, .058)], [("neck", -9)])
    wire = im.sweep([(.022, -.108, head + .055), (.050, -.100, head - .010), (.095, -.080, neck - .030), (.150, -.055, sh - .010), (.192, -.020, LAMP.z + .062)], [.012, .013, .014, .014, .013], 8)
    ob = im.mesh_object("cable", *wire, m["bronze"])
    rig.bind(ob, arm, rig.chain_weights(ob, [("head", head + .01), ("neck", neck - .03), ("chest", 0)], .03))
    # the mask: a ridge down the middle, a pointed chin, slits for the eyes, a line that splits the brow, a burnt mark on the cheek
    rows = [(.153, -.097, .018, .055), (.166, -.067, .046, .099), (.173, -.012, .082, .143), (.175, .049, .105, .176), (.177, .110, .119, .193), (.170, .183, .121, .198), (.153, .250, .114, .187), (.126, .293, .097, .154)]

    def skin(t, z, out=0.0):
        k = min(max(sum(z > r[1] for r in rows[1:-1]), 0), len(rows) - 2)
        u = (z - rows[k][1]) / (rows[k + 1][1] - rows[k][1])
        x, w, d = (rows[k][i] + (rows[k + 1][i] - rows[k][i]) * u for i in (0, 2, 3))
        t = math.radians(t)
        return (x - d * (1 - math.cos(t)) * .5 - .034 * min(abs(math.degrees(t)) / 24, 1) * (z > -.09) + out * math.cos(t), (w * 1.02 + out) * math.sin(t), head + z)
    ts = (0, 24, 48, 72, 95, 120, 150, 180, 210, 240, 265, 288, 312, 336)
    fg.put("mask", im.loft([[skin((t + 180) % 360 - 180, r[1]) for t in ts] for r in rows]), m["mask"], arm, "head", smooth=False)
    fg.put("jaw", im.ellipsoid((.018, 0, head + .055), (.092, .098, .120), 20, 12), m["suit"], arm, "head")

    def draw(name, mat, poly, out):
        pts, n = [], 5
        for (t0, z0), (t1, z1) in zip(poly, poly[1:] + poly[:1]):
            pts += [(t0 + (t1 - t0) * i / n, z0 + (z1 - z0) * i / n) for i in range(n)]
        t, z = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
        fg.put(name, ([skin(*p, out) for p in pts] + [skin(t, z, out)], [(i, (i + 1) % len(pts), len(pts)) for i in range(len(pts))]), mat, arm, "head", smooth=False)
    for s in (-1, 1):
        draw(f"slit{s}", m["eye"], [(s * 9, .092), (s * 30, .128), (s * 62, .160), (s * 54, .112), (s * 30, .086)], .005)
        draw(f"eye{s}", m["red"], [(s * 22, .104), (s * 34, .124), (s * 47, .128), (s * 44, .106), (s * 30, .094)], .010)
        fg.put(f"ear{s}", im.ellipsoid((.006, .118 * s, head + .080), (.026, .014, .044), 12, 8), m["bronze"], arm, "head")
    draw("split", m["eye"], [(-1.6, .130), (1.6, .130), (1.2, .292), (-1.2, .292)], .004)
    draw("scar", m["scar"], [(-34, .066), (-60, .078), (-60, .064), (-44, .056), (-42, .000), (-34, .004)], .005)
    # hair: a cap, short points over the brow, and the locks that blow behind him
    fg.put("cap", im.ellipsoid((-.030, 0, head + .185), (.170, .148, .150), 26, 14), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.070, 0, head + .095), (.082, .108, .110), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r):
        p, d = Vector(p) + Vector((0, 0, head)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .003], 8), m["hair"], arm, "head")
    spike((.095, .02, .275), (.060, .02, .110), .046)
    spike((.110, .07, .240), (.080, .03, .030), .044)
    spike((.120, .00, .262), (.062, .00, .050), .040)
    spike((.100, .105, .190), (.045, .02, -.085), .040)
    spike((.060, -.125, .215), (-.020, -.02, -.120), .050)
    for k in range(len(LOCKS)):
        tuft(f"lock{k}", m["hair"], arm, k)
    return arm, rest, parent, D
