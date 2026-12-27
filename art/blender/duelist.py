"""Glass Duelist: a fencer in white plates over a dark suit, heels, silver hair blown back, a rapier. Rough model for posing.

She stands in profile. The rapier is always in the near hand, the near leg is always the back one; the far hand rests behind her back and comes
out only when she needs it. The rapier (blade, bell, pommel) is exact and goes into the finished drawing as it is, thin and straight; it bends only
where a pose says so. Lengths of the poses are cells, not shares of a smaller figure.

What her poses know besides the usual (rig.DEFAULT):
  bend     how far the blade is bent from the bell to the point, in degrees, up or down
  shut     1: the far hand is a fist, 0: it is open
  cr cw    the far hand turned round the arm, and bent at the wrist
  nt ft    the feet turned, each by itself: 0 forward, 90 at the viewer, 180 backwards
Everything loose (hair, the hem of the jacket, the two halves of the cape) is moved by clips_duelist.py, which works out where it lags behind and
writes it into the pose as points. Here they only become bones.
"""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

UP, LAT, FW = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((1, 0, 0))
MORE = dict(bend=0.0, shut=0.0, cr=0.0, cw=0.0, nt=0.0, ft=0.0)
BELL, POINT, LINKS_B = .115, 1.20, 6                    # the blade begins and ends so far from the middle of the grip, and bends in so many places

D = dict(rig.BASE_DIMS, hip=1.17, scale=1.0, ankle=.17, tails=(), tail_seg=.12, spine0=.12, spine=.20, chest=.30, neck=.085, head=.34, sh_w=.165, sh_up=.235, uarm=.325, farm=.315, hand=.09,
         hip_w=.085, thigh=.50, shin=.48, foot=.25, blade=POINT, apart=("blade", "edge", "bell", "bellshade", "nut", "pommel"), exact=("blade", "edge", "bell", "bellshade", "nut", "pommel"))
Q = fg.marks(D)
HZ, CHEST, SH, NECK, HEAD, KZ, AZ = (Q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))

# ------------------------------------------------------------------ what is loose, as it is when she stands straight
HEM = [(22, .055), (48, .030), (80, .000), (120, .010), (180, .020), (240, .010), (280, .000), (312, .030), (338, .060)]      # round the jacket: angle (0 forward, 270 at the viewer), how much deeper it hangs there
HEMZ, HEMR = CHEST - .085, (.165, .205)
MOUTH = 8                                               # points round the mouth of each half of the cape; 0 is the pointed corner in front
LOCKS = [((.030, -.02, .325), (-1.0, .02, .20), .43, .056), ((-.030, .05, .315), (-1.0, .05, .06), .47, .060), ((-.040, -.07, .290), (-1.0, -.06, -.02), .50, .064), ((-.070, .03, .250), (-1.0, .02, -.10), .47, .062),
         ((-.070, -.07, .220), (-1.0, -.05, -.20), .43, .060), ((-.075, .04, .170), (-1.0, .02, -.34), .34, .052), ((-.065, -.05, .130), (-.90, -.02, -.52), .25, .046)]
LINKS = 4                                               # points on a lock


def hem(k):
    a, deep = HEM[k]
    a = math.radians(a)
    return Vector((HEMR[0] * math.cos(a), HEMR[1] * math.sin(a), HEMZ - deep))


def mouth(tag):
    y, z = (-1 if tag == "N" else 1) * D["sh_w"], SH - .225
    drop = (.075, .035, .0, .0, .010, .0, .0, .035)
    return [Vector((.02 + .150 * math.cos(math.tau * i / MOUTH), y * 1.18 + .125 * math.sin(math.tau * i / MOUTH), z - drop[i])) for i in range(MOUTH)]


def lock(k):
    p, d, long, _ = LOCKS[k]
    p, d = Vector(p) + Vector((0, 0, HEAD)), Vector(d).normalized()
    return [p + d * long * i / (LINKS - 1) + Vector((0, 0, .035 * math.sin(i / (LINKS - 1) * math.pi))) for i in range(LINKS)]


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
    r = rig.frame(a, b - a, LAT).inverted()

    def place(P, D, T):
        n = [f"h{k}{j}" for j in (i, i + 1)]
        if n[0] + "x" not in P:
            return REST[f"h{k}{i}"]
        p, q = (Vector((P[m + "x"], P[m + "y"], P[m + "z"])) for m in n)
        return rig.frame(p, q - p, LAT) @ r @ REST[f"h{k}{i}"]
    return place


def _blade(i):
    """Link i of the blade. The bend is strongest near the bell, as steel does it."""
    share = [1.5, 1.35, 1.15, .9, .65, .45]

    def place(P, D, T):
        w = T["weapon"]
        p, d, side = w @ Vector((0, BELL, 0)), w.col[1].xyz.copy(), w.col[0].xyz.copy()
        for j in range(i + 1):
            if j:
                p = p + d * (POINT - BELL) / LINKS_B
            d = Matrix.Rotation(math.radians(-P.get("bend", 0) * share[j] / LINKS_B), 3, side) @ d
        return rig.frame(p, d, side)
    return place


def _hand(shut):
    """The far hand, open or as a fist: the one that is not wanted waits far outside the picture. The feet are turned here too."""
    def place(P, D, T):
        for tag, a, t in (("N", "nfa", "nt"), ("F", "ffa", "ft")):
            f, y = math.radians(P[a]), math.radians(P.get(t, 0))
            T["foot" + tag] = rig.frame(T["foot" + tag].translation, (math.cos(f) * math.cos(y), -math.cos(f) * math.sin(y), -math.sin(f)), (math.sin(y), math.cos(y), 0))
        away = 0 if (P.get("shut", 0) > .5) == shut else 40
        return Matrix.Translation((away, 0, 0)) @ T["handF"] @ Matrix.Rotation(math.radians(P.get("cr", 0)), 4, "Y") @ Matrix.Rotation(math.radians(P.get("cw", 0)), 4, "X")
    return place


D["more"] = {f"b{i}": _blade(i) for i in range(LINKS_B)} | dict(open=_hand(False), fist=_hand(True))
D["lay"] = {f"b{i}": (lambda T, i=i: rig.frame(T["weapon"] @ Vector((0, BELL + (POINT - BELL) * i / LINKS_B, 0)), FW, LAT)) for i in range(LINKS_B)}
D["lay"] |= {k: (lambda T: T["handF"].copy()) for k in ("open", "fist")}
D["points"] = dict(tip=(f"b{LINKS_B - 1}", 0, (POINT - BELL) / LINKS_B, 0))
for _k in range(len(HEM)):
    D["more"][f"j{_k}"] = _moved(f"j{_k}", hem(_k))
for _t in "NF":
    for _i, _p in enumerate(mouth(_t)):
        D["more"][f"s{_t}{_i}"] = _moved(f"s{_t}{_i}", _p)
for _k in range(len(LOCKS)):
    for _i in range(LINKS - 1):
        D["more"][f"h{_k}{_i}"] = _link(_k, _i)
REST = rig.rest_frames(D)

C = dict(suit=("#474752", "#292A35"), cream=("#DED0C2", "#8E8078"), jacket=("#DED0C2", "#8E8078"), skin=("#DDC9BB", "#A58F84"), hair=("#B9B6B9", "#77747F"), under=("#66636F", "#45434F"), glove=("#34343F", "#1F2029"),
         band=("#34343F", "#1F2029"), glass=("#E2A443", "#E2A443"), patch=("#B5874B", "#7A5A34"), sole=("#34343F", "#1F2029"), eye=("#1B1922", "#1B1922"), white=("#F1ECE6", "#F1ECE6"), inside=("#6F665F", "#4E4844"),
         blade=("#F2DDAE", "#F2DDAE"), edge=("#9A7440", "#9A7440"), bell=("#C8924A", "#C8924A"), bellshade=("#8A6232", "#8A6232"))


# ------------------------------------------------------------------ shapes
def cloth(name, mat, inner, arm, rows, weights, thick=.014, closed=False):
    """A sheet of cloth from rows of points; its other side has a colour of its own."""
    n, v = len(rows[0]), [p for r in rows for p in r]
    m = n if closed else n - 1
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(m)]
    ob = im.mesh_object(name, v, f, mat)
    ob.data.materials.append(inner)
    q = ob.data.polygons[n + n // 2]
    if q.normal.dot(Vector(v[n + n // 2]) - sum((Vector(p) for p in rows[1]), Vector()) / n) < 0:
        ob.data.flip_normals()
    rig.bind(ob, arm, weights)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset, sol.use_rim = thick, -1, 1, True
    return ob


def panel(name, mat, arm, bones, y, rows, n=10):
    """A plate that lies on a limb. rows: (height, middle x, half depth, half width, from which angle, to which)."""
    v = []
    for z, x, rx, ry, a0, a1 in rows:
        for j in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * j / n)
            v.append((x + rx * math.cos(a), y + ry * math.sin(a), z))
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(rows) - 1) for j in range(n)]
    ob = im.mesh_object(name, v, f, mat)
    if ob.data.polygons[0].normal.dot(Vector(v[0]) - Vector((rows[0][1], y, rows[0][0]))) < 0:
        ob.data.flip_normals()
    return rig.bind(ob, arm, bones(ob) if callable(bones) else bones)


def cape(m, tag, arm):
    """One half of the short cape: a wide bell over the shoulder, open below; its mouth hangs on its own points."""
    s = -1 if tag == "N" else 1
    y, k = s * D["sh_w"], 3 * MOUTH
    rows = []
    for z, x, rx, ry, dy in ((SH + .070, .0, .070, .055, .70), (SH + .052, .002, .100, .085, .84), (SH - .005, .006, .125, .108, 1.02), (SH - .10, .012, .136, .116, 1.10)):
        rows.append([(x + rx * math.cos(math.tau * j / k), y * dy + ry * math.sin(math.tau * j / k), z) for j in range(k)])
    tips = mouth(tag)
    rows.append([tuple(tips[j // 3].lerp(tips[(j // 3 + 1) % MOUTH], (j % 3) / 3)) for j in range(k)])
    up = {"uarm" + tag: [], "chest": [], **{f"s{tag}{i}": [] for i in range(MOUTH)}}
    for r in range(len(rows)):
        for j in range(k):
            on = (0.10, 0.35, 0.75, 1.0, 0.0)[r]                      # how much the arm carries it
            up["uarm" + tag].append(on)
            up["chest"].append(1 - on if r < 4 else 0)
            i, u = j // 3, (j % 3) / 3
            for q in range(MOUTH):
                up[f"s{tag}{q}"].append(((1 - u) * (q == i) + u * (q == (i + 1) % MOUTH)) if r == 4 else 0)
    return cloth("cape" + tag, m["cape"] if tag == "N" else m["capeF"], m["inside"], arm, rows, up, closed=True)


def tuft(mat, arm, k):
    """One lock of hair, flat and pointed."""
    p, r = lock(k), LOCKS[k][3]
    path, size = [p[0] - (p[1] - p[0]) * .35], [r * .7]
    for i in range(LINKS - 1):
        for u in (0, .34, .67):
            path.append(p[i].lerp(p[i + 1], u))
            size.append(r * (1 - ((i + u) / (LINKS - 1)) ** 1.6) + .004)
    path.append(p[-1])
    size.append(.002)
    v, f = im.sweep(path, size, 10)
    ob = im.mesh_object(f"lock{k}", v, f, mat)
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


def rapier(m, arm):
    """Thin and exact. A blade of two tones, a bell, a pommel. Seen from any side it is equally wide."""
    o = REST["weapon"].translation
    fg.put("grip", im.cylinder(o + Vector((-.095, 0, 0)), o + Vector((.05, 0, 0)), .021, .021, 10), m["sole"], arm, "weapon")
    fg.put("pommel", im.ellipsoid(o + Vector((-.112, 0, 0)), (.030, .027, .027), 14, 8), m["bell"], arm, "weapon")
    bowl = [(.040, .030), (.046, .092), (.060, .096), (.080, .084), (.098, .058), (.108, .030)]
    for name, a0, a1 in (("bell", 0, 360), ("bellshade", 180, 360)):
        rings = [[o + Vector((x + (.0006 if a0 else 0), r * math.cos(t), r * math.sin(t))) for t in (math.radians(a0 + (a1 - a0) * j / 24) for j in range(25))] for x, r in bowl]
        fg.put(name, im.loft(rings), m[name], arm, "weapon", smooth=False)
    fg.put("nut", im.cylinder(o + Vector((.100, 0, 0)), o + Vector((.140, 0, 0)), .031, .026, 12), m["bell"], arm, "weapon", smooth=False)
    n, long = 24, POINT - BELL
    for name, low, high in (("blade", -1.0, 1.0), ("edge", -1.0, -.12)):
        rings = []
        for i in range(n + 1):
            u = i / n
            r = (.0245 - .0165 * u) * (1 if u < .90 else math.sqrt(max((1 - u) / .10, .0004)))
            y = -.002 if name == "edge" else 0                             # the dark side lies a hair in front
            rings.append([o + Vector((BELL + long * u, y - r * .5, low * r)), o + Vector((BELL + long * u, y + r * .5, low * r)), o + Vector((BELL + long * u, y + r * .5, high * r)), o + Vector((BELL + long * u, y - r * .5, high * r))])
        ob = im.mesh_object(name, *im.loft(rings), m[name], smooth=False)
        w = {f"b{i}": [0.0] * len(ob.data.vertices) for i in range(LINKS_B)}
        for q in range(len(ob.data.vertices)):
            at = (q // 4) / n * LINKS_B
            i = min(int(at), LINKS_B - 1)
            u = at - i
            a = max(.5 - u, 0) if i else 0
            b = max(u - .5, 0) if i < LINKS_B - 1 else 0
            w[f"b{i}"][q] += 1 - a - b
            if a:
                w[f"b{i - 1}"][q] += a
            if b:
                w[f"b{i + 1}"][q] += b
        rig.bind(ob, arm, w)


def hands(m, arm):
    for tag, bone in (("N", "handN"), ("F", "fist")):                       # a fist round the grip
        y, wz = (-1 if tag == "N" else 1) * D["sh_w"], Q["w" + tag]
        fg.put("fist" + tag, fg.lump((.004, y, wz - .058), (.105, .078, .108), .62), m["glove"], arm, bone)
        fg.put("knuckles" + tag, fg.lump((.030, y - .004, wz - .072), (.066, .086, .072), .6), m["knuckle"], arm, bone)
    y, wz = D["sh_w"], Q["wF"]
    fg.put("palm", fg.lump((.004, y, wz - .050), (.082, .044, .095), .7), m["glove"], arm, "open")
    for i, (a, long, bend) in enumerate(((-24, .118, 16), (-6, .142, 12), (10, .146, 10), (27, .128, 6))):
        p, path = Vector((-.028 + .019 * i, y, wz - .085)), []
        for j, l in enumerate((0, .38, .34, .28)):
            t = math.radians(a - bend * max(j - 1, 0))
            p = p + Vector((math.sin(t), -.10, -math.cos(t))) * long * l
            path.append(p.copy())
        fg.put(f"finger{i}", im.sweep(path, [.019, .018, .0155, .009], 8), m["glove"], arm, "open")
    p = Vector((.034, y, wz - .032))
    fg.put("thumb", im.sweep([p, p + Vector((.040, -.02, -.020)), p + Vector((.068, -.03, -.055)), p + Vector((.074, -.035, -.088))], [.020, .0175, .014, .008], 8), m["glove"], arm, "open")


def head(m, arm):
    h = HEAD
    fg.limb("neckband", m["suit"], arm, [(-.012, 0, h - .16, .066, .070), (-.004, 0, h - .06, .055, .057), (.004, 0, h + .045, .053, .054)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.090, 0, h - .004, .018, .022), (.076, 0, h + .008, .042, .040), (.050, 0, h + .045, .072, .062), (.028, 0, h + .095, .096, .080), (.014, 0, h + .150, .107, .089), (.004, 0, h + .215, .113, .094), (-.004, 0, h + .29, .085, .075)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.112, -.012, h + .070), (.112, .012, h + .070), (.114, 0, h + .140)], [(.143, -.003, h + .073), (.143, .003, h + .073), (.127, 0, h + .108)]]), m["nose"], arm, "head")
    fg.put("lips", im.ellipsoid((.105, 0, h + .040), (.013, .024, .008), 12, 8), m["nose"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(36 * sd)
        p = Vector((.014 + .1075 * math.cos(a), .090 * math.sin(a), h + .120))
        t = Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z")
        fg.put(f"white{sd}", im.ellipsoid((0, 0, 0), (.006, .026, .013), 14, 8), m["white"], arm, "head", t)
        fg.put(f"eye{sd}", im.ellipsoid((.005, -.004 * sd, 0), (.006, .0095, .013), 12, 8), m["eye"], arm, "head", t)
        fg.put(f"lid{sd}", im.ellipsoid((.003, 0, .013), (.006, .031, .0045), 12, 8), m["eye"], arm, "head", t @ Matrix.Rotation(math.radians(8 * sd), 4, "X"))
        fg.put(f"brow{sd}", im.ellipsoid((0, 0, 0), (.006, .034, .0055), 12, 8), m["eye"], arm, "head", Matrix.Translation(p + Vector((.004, 0, .034))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(20 * sd), 4, "X"))
        fg.put(f"ear{sd}", im.ellipsoid((-.022, .092 * sd, h + .118), (.021, .013, .036), 12, 8), m["ear"], arm, "head")
    # swept back from a high forehead, dark and short below
    fg.put("cap", im.ellipsoid((-.030, 0, h + .228), (.138, .108, .108), 30, 18), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.066, 0, h + .130), (.064, .084, .096), 20, 12), m["under"], arm, "head")
    for sd in (-1, 1):
        fg.put(f"side{sd}", fg.lump((.010, .080 * sd, h + .178), (.075, .036, .090), .6), m["under"], arm, "head")
    # the visor, pushed up on to the forehead
    t = Matrix.Translation((0, 0, h + .228)) @ Matrix.Rotation(math.radians(6), 4, "Y")
    fg.put("strap", im.loft([[(-.012 + .131 * math.cos(a), .106 * math.sin(a), z) for a in (math.tau * j / 32 for j in range(32))] for z in (-.024, .024)]), m["band"], arm, "head", t)
    fg.put("visor", fg.lump((.072, 0, .002), (.150, .222, .074), .34), m["visor"], arm, "head", t)
    fg.put("glass", fg.lump((.0745, 0, .006), (.092, .228, .034), .22), m["glass"], arm, "head", t)
    fg.put("glassfront", fg.lump((.090, 0, .006), (.122, .150, .034), .30), m["glass"], arm, "head", t)
    for k in range(len(LOCKS)):
        tuft(m["hair"] if k < 5 else m["under"], arm, k)


def build():
    m = fg.colours("d_", C, far=("suit", "cream", "sole"))
    like = dict(cape="jacket", capeF="jacket", collar="jacket", tail="jacket", nose="skin", ear="skin", visor="band", knuckle="glove", arm="suit", armF="suit", cuff="cream", cuffF="cream", plate="cream", plateF="cream", knee="cream", kneeF="cream", shoe="cream", shoeF="cream", body="suit")
    for k, v in like.items():
        m[k] = im.ink_material("d_" + k, *C[v], part="d_" + k)
    arm, rest, parent = rig.build_armature("DuelistRig", D)
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        both = [("thigh" + tag, KZ), ("shin" + tag, -9)]
        fg.limb("leg" + tag, m["suit" + F], arm, [(0, y * .75, HZ + .06, .100, .085), (-.004, y * .95, HZ - .05, .116, .100), (0, y, HZ - .17, .108, .096), (.004, y, KZ + .14, .086, .080), (.006, y, KZ + .02, .070, .066), (-.004, y, KZ - .06, .066, .062),
                                                  (-.020, y, KZ - .15, .070, .062), (-.014, y, KZ - .27, .053, .049), (0, y, AZ + .02, .038, .037)], both, .055, 30)
        limb = lambda ob, both=both: rig.chain_weights(ob, both, .055)
        if tag == "N":                                                       # the outer side of the back leg is white
            panel("thighplateN", m["plate"], arm, limb, y, [(HZ - .035, -.004, .122, .108, -140, -58), (HZ - .075, -.004, .123, .108, -146, -28), (HZ - .17, 0, .114, .102, -150, -24), (KZ + .20, .003, .101, .092, -140, -26), (KZ + .12, .004, .090, .084, -118, -28), (KZ + .055, .005, .082, .077, -92, -30)])
            panel("shinplateN", m["plate"], arm, limb, y, [(KZ - .10, -.012, .075, .068, 10, 40), (KZ - .20, -.018, .068, .062, -48, 40), (AZ + .16, -.008, .054, .050, -62, 40), (AZ + .06, 0, .046, .045, -70, 40)])
        else:                                                                # the front leg only along its front edge
            panel("thighplateF", m["plateF"], arm, limb, y, [(HZ - .13, 0, .117, .104, -22, 40), (KZ + .20, .003, .102, .093, -34, 40), (KZ + .05, .005, .080, .076, -44, 40)])
            panel("shinplateF", m["plateF"], arm, limb, y, [(KZ - .075, -.006, .076, .070, -30, 40), (KZ - .16, -.018, .077, .069, -30, 40), (AZ + .06, 0, .046, .045, -46, 40)])
        fg.put("knee" + tag, fg.lump((.040, y - .010, KZ + .004), (.082, .125, .100), .55), m["knee" + F], arm, "shin" + tag)
        # a shoe with a heel
        secs = []
        for x, top, low, w in ((-.066, .150, .105, .022), (-.050, .186, .092, .036), (-.005, .200, .078, .041), (.045, .172, .060, .042), (.095, .118, .034, .043), (.145, .074, .012, .045), (.195, .050, .008, .040), (.235, .032, .007, .024), (.258, .020, .007, .008)):
            secs.append([(x, y + w * math.cos(t), (top + low) / 2 + (top - low) / 2 * math.copysign(abs(math.sin(t)) ** .8, math.sin(t))) for t in (math.tau * j / 20 for j in range(20))])
        fg.put("shoe" + tag, im.loft(secs), m["shoe" + F], arm, "foot" + tag)
        fg.put("collarshoe" + tag, im.loft([[(-.004 + rx * math.cos(t), y + ry * math.sin(t), z) for t in (math.tau * j / 20 for j in range(20))] for z, rx, ry in ((AZ + .075, .055, .050), (AZ + .055, .058, .052), (AZ - .005, .050, .043))]), m["shoe" + F], arm, "shin" + tag)
        k = [[(x, y + s * w, z) for x, s in ((x0, -1), (x1, -1), (x1, 1), (x0, 1))] for z, x0, x1, w in ((.128, -.072, .012, .032), (.085, -.068, -.012, .024), (0, -.058, -.030, .015))]
        fg.put("heel" + tag, im.loft(k), m["sole" + F], arm, "foot" + tag, smooth=False)
        fg.put("sole" + tag, im.loft([[(x, y + s * w, z) for s, z in ((-1, 0), (1, 0), (1, .014), (-1, .014))] for x, w in ((.095, .034), (.15, .047), (.20, .043), (.24, .026), (.262, .010))]), m["sole" + F], arm, "foot" + tag, smooth=False)
        # arm: dark, a white plate over the elbow, a wide white cuff
        y, ez, wz = sd * D["sh_w"], Q["e" + tag], Q["w" + tag]
        bend = [("uarm" + tag, ez), ("farm" + tag, -9)]
        fg.limb("arm" + tag, m["arm" + F], arm, [(0, y, SH + .03, .055, .050), (0, y, SH - .04, .066, .058), (0, y, SH - .20, .053, .048), (0, y, ez, .047, .044), (.002, y, ez - .08, .050, .046), (0, y, wz + .02, .033, .031)], bend, .05, 24)
        panel("elbow" + tag, m["plate" + F], arm, lambda ob, bend=bend: rig.chain_weights(ob, bend, .05), y, [(ez + .085, 0, .058, .054, 170, 262), (ez + .02, 0, .058, .056, 168, 285), (ez - .05, 0, .060, .056, 176, 280), (ez - .13, 0, .052, .049, 184, 258), (ez - .20, 0, .045, .043, 190, 250)])
        fg.limb("cuff" + tag, m["cuff" + F], arm, [(0, y, wz + .082, .035, .033), (0, y, wz + .080, .054, .050), (0, y, wz + .012, .057, .053), (0, y, wz + .010, .036, .034)], [("farm" + tag, -9)], n=18)
        cape(m, tag, arm)
    # the body: one dark suit, closed up to the throat
    trunk = lambda ob: rig.chain_weights(ob, [("chest", CHEST), ("spine", HZ + D["spine0"]), ("hips", 0)], .07)
    fg.limb("body", m["body"], arm, [(0, 0, HZ - .10, .070, .100), (0, 0, HZ - .05, .102, .136), (0, 0, HZ + .04, .102, .140), (0, 0, CHEST - .07, .086, .112), (.004, 0, CHEST + .03, .096, .124), (.012, 0, CHEST + .12, .114, .138), (.004, 0, SH - .03, .098, .146), (0, 0, SH + .03, .070, .105), (0, 0, NECK + .02, .050, .054)],
            [("chest", CHEST), ("spine", HZ + D["spine0"]), ("hips", 0)], .07, 34)
    # the jacket: open in front by a hand, its hem on points
    n, rows, ts = 48, [], []
    a0, a1 = HEM[0][0], HEM[-1][0]
    for z, rx, ry, dx in ((NECK + .005, .070, .085, 0), (SH + .030, .108, .150, 0), (SH - .040, .132, .184, .004), (CHEST + .10, .150, .196, .006), (CHEST + .02, .154, .198, .004)):
        rows.append([(dx + rx * math.cos(a), ry * math.sin(a), z) for a in (math.radians(a0 + (a1 - a0) * j / n) for j in range(n + 1))])
    last, on = [], []
    for j in range(n + 1):
        a = a0 + (a1 - a0) * j / n
        k = max(q for q in range(len(HEM) - 1) if HEM[q][0] <= a + 1e-6)
        u = (a - HEM[k][0]) / (HEM[k + 1][0] - HEM[k][0])
        last.append(tuple(hem(k).lerp(hem(k + 1), u)))
        on.append((k, u))
    rows.append(last)
    w = dict(chest=[1.0] * (n + 1) * 5 + [0.0] * (n + 1), **{f"j{k}": [0.0] * (n + 1) * 5 for k in range(len(HEM))})
    for k, u in on:
        for q in range(len(HEM)):
            w[f"j{q}"].append((1 - u) * (q == k) + u * (q == k + 1))
    cloth("jacket", m["jacket"], m["inside"], arm, rows, w)
    fg.shell("collar", m["collar"], arm, lambda ob: rig.chain_weights(ob, [("neck", NECK - .02), ("chest", 0)], .05), 38, 322, [(NECK + .100, .118, .130, -.006), (NECK + .030, .094, .108, -.002), (NECK - .035, .090, .118, 0)], n=30, thick=.014)
    y = -D["sh_w"] * 1.10
    fg.put("patch", im.prism([(-.040, .052), (.018, .052), (.004, -.062), (-.054, -.062)], y - .1225, y - .1100), m["patch"], arm, "uarmN", Matrix.Translation((.006, 0, SH - .070)), smooth=False)
    head(m, arm)
    hands(m, arm)
    rapier(m, arm)
    return arm, rest, parent, D
