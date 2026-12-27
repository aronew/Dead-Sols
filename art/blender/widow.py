"""Eave Widow: a machine spider under three old roof shells, with one pale eye and six thin jointed legs. She hangs under beams and drops.
An exact model: its drawings are inked straight from it (art/ink/exact.py), nothing is painted over.

(0, 0) of every drawing is the floor under her when she lies there; when she hangs, the underside of the beam is BEAM cells above it.
x is where she looks, y goes away from the viewer, z is up. How she stands in a drawing is a plain table of numbers (a "stance", clips_widow.py):
  at, yaw, pitch, roll     the body. yaw: minus turns her eye to the viewer. pitch: plus dips it. roll: plus tips her roof to the viewer
  look, slit, hot          where the eye looks beside the way of the body (degrees), how wide its light is, and whether it burns
  lift                     how far each of the three shells stands off
  N1 N2 N3 F1 F2 F3        the legs, near and far, from the front to the back:
                           T the point its claw holds, d the way the claw points, b where the knee goes, c where the claw curls to
"""
import math

import bpy
from mathutils import Matrix, Vector
from mathutils.geometry import tessellate_polygon

import inkmat as im

BEAM = 1.80
R = math.radians
C = dict(bone=("#D0BAA3", "#8E7C6C"), joint=("#C9B29B", "#857364"), strut=("#66594C", "#40372F"), seam=("#7D6B5A", "#5B4E43"), pit=("#4A3F36", "#352D28"),
         shell=("#614B46", "#3C2E2E"), edge=("#7A6150", "#4A3A34"), groove=("#3B2C2A", "#2A2020"), rust=("#7C634D", "#4B3B33"), moss=("#786B43", "#464028"),
         hull=("#2A2422", "#1C1817"), flank=("#5A4541", "#372A2A"), iris=("#221B1A", "#1B1615"), slit=("#FFC56B", "#FFC56B"), hot=("#FFD35C", "#FFD35C"))
GLOW = ("slit", "hot")

# where every leg leaves the body, how long its two tubes are, and its claw
LEGS = dict(N1=(Vector((.13, -.335, -.125)), .35, .29, "hook"), N2=(Vector((-.21, -.31, -.13)), .33, .31, "blade"), N3=(Vector((-.38, -.22, -.07)), .33, .33, "blade"),
            F1=(Vector((.25, .23, -.17)), .35, .29, "hook"), F2=(Vector((.10, .29, -.08)), .37, .36, "strap"), F3=(Vector((-.32, .27, -.07)), .37, .36, "strap"))
# the claws, seen from the side: x along the claw, z against the way it curls; half its width at every point; how flat it is; and the point that holds
CLAWS = dict(
    hook=([(0, 0), (.06, .004), (.17, .006), (.285, .000), (.325, -.018), (.368, -.075), (.375, -.100), (.362, -.128), (.325, -.150), (.275, -.146)], [.040, .050, .054, .051, .047, .036, .029, .022, .014, .003], (.375, -.10)),
    strap=([(0, 0), (.05, .003), (.18, .004), (.295, .000), (.335, -.018), (.355, -.055), (.350, -.110), (.325, -.160)], [.038, .046, .049, .047, .045, .037, .024, .003], (.30, -.03)),
    blade=([(0, 0), (.05, .010), (.13, .012), (.22, -.006), (.31, -.042), (.385, -.085)], [.036, .040, .039, .032, .020, .003], (.385, -.085)))
EYE = Vector((.40, 0, -.150))
# across the back: y and z of one shell, from the near eave to the far one
ARCH = [(-.415, .035), (-.392, .058), (-.290, .140), (-.160, .216), (0, .250), (.175, .212), (.300, .118), (.385, .005), (.430, -.080)]
# every shell: from its front edge to its back one, how wide it is there, how high it sits, and how far it is turned
SHELLS = [dict(x=(.470, .080), wide=(.86, 1.08), up=(-.030, .060), skew=7), dict(x=(.105, -.215), wide=(.95, 1.06), up=(-.012, .046), skew=0), dict(x=(-.185, -.530), wide=(.93, .97), up=(-.030, .004), skew=-7)]
# stains: shell, along it from (0 front, 1 back) to, what, and how high it climbs from the eave at even steps
STAINS = [(0, .16, .60, "rust", (0, .10, .07, .22, .16, .34, .20, .40, .30, .18, .24, .05, 0)), (0, .55, 1.0, "rust", (0, .24, .40, .30, .62, .48, .74, .52, .58, .30, .10)),
          (1, .04, .40, "rust", (0, .16, .08, .30, .16, .24, .10, .14, 0)), (1, .30, 1.0, "moss", (0, .14, .32, .22, .52, .40, .60, .50, .84, .66, .90, .58, .62, .30, .16)), (1, .62, .90, "rust", (0, .10, .30, .18, .36, .14, 0)),
          (2, .02, .52, "rust", (.10, .20, .10, .32, .24, .40, .18, .26, .10, .14, 0)), (2, .42, .97, "moss", (0, .18, .38, .28, .66, .48, .70, .40, .46, .22, .10, 0))]


def arch(sh, u, v, out=0.0):
    """A point on a shell. u: 0 front edge, 1 back edge. v: 0 near eave, 1 far one."""
    q = v * (len(ARCH) - 1)
    k = min(int(q), len(ARCH) - 2)
    a, b = Vector((0, *ARCH[k])), Vector((0, *ARCH[k + 1]))
    p, n = a.lerp(b, q - k), Vector((0, a.z - b.z, b.y - a.y)).normalized()
    w = sh["wide"][0] + (sh["wide"][1] - sh["wide"][0]) * u
    x = sh["x"][0] + (sh["x"][1] - sh["x"][0]) * u
    return Vector((x + math.tan(R(sh["skew"])) * p.y, p.y * w, p.z * (.5 + .5 * w) + sh["up"][0] + (sh["up"][1] - sh["up"][0]) * u)) + n * out


def shell(b, m, k):
    sh, pid = SHELLS[k], b.group()
    n, T = len(ARCH) - 1, .030
    at = lambda u, j, o=0.0: arch(sh, u, j / n, o)
    top = [at(u, j) for u in (0, 1) for j in range(n + 1)]
    low = [at(u, j, -T) for u in (0, 1) for j in range(n + 1)]
    N = n + 1
    b.add((top, [(j, j + 1, N + j + 1, N + j) for j in range(n)]), m["shell"], pid=pid)
    b.add((low, [(j + 1, j, N + j, N + j + 1) for j in range(n)]), m["hull"], pid=pid)
    rim = top + low
    s = 2 * N
    b.add((rim, [(j + 1, j, s + j, s + j + 1) for j in range(n)] + [(N + j, N + j + 1, s + N + j + 1, s + N + j) for j in range(n)] + [(0, N, s + N, s), (N + n, n, s + n, s + N + n)]), m["edge"], pid=pid)
    # the joints between its boards, and what grows on it
    for u, v0, v1 in {0: ((.47, .02, .46),), 1: ((.70, .30, .47), (.30, .06, .22)), 2: ((.62, .20, .46), (.26, .05, .18))}[k]:
        for a, c in ((v0, v1), (1 - v1, 1 - v0)):
            strip(b, m["groove"], pid, lambda v, o: arch(sh, u + o, v, .0035), a, c, .010)
    if k:                                                   # the dark slot under the shell before it
        n_ = 24
        b.add(([arch(sh, u, v / n_, .004) for u in (0, .46 if k == 1 else .40) for v in range(n_ + 1)], [(j, j + 1, n_ + j + 2, n_ + j + 1) for j in range(n_)]), m["hull"], pid=pid)
    for who, u0, u1, what, high in STAINS:
        if who != k:
            continue
        pts = [(u0 + (u1 - u0) * i / (len(high) - 1), h * .36) for i, h in enumerate(high)]
        for far in (0, 1):                                  # the same on either side: when she turns round the game mirrors her
            stain(b, m[what], pid, sh, pts, .0022 if what == "rust" else .0032, far)


def strip(b, mat, pid, at, v0, v1, wide):
    vs = [v0 + (v1 - v0) * i / 8 for i in range(9)]
    pts = [at(v, s * wide) for v in vs for s in (-1, 1)]
    b.add((pts, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(8)]), mat, pid=pid)


def stain(b, mat, pid, sh, pts, out, far=0):
    """A flat patch that climbs from the eave; cut at every fold of the shell so that it lies on it."""
    n = len(ARCH) - 1
    for k in range(n // 2):
        lo, hi = k / n, (k + 1) / n
        for (u0, h0), (u1, h1) in zip(pts, pts[1:]):
            S = 6                                           # small upright slices
            for i in range(S):
                a, c = u0 + (u1 - u0) * i / S, u0 + (u1 - u0) * (i + 1) / S
                ha, hc = h0 + (h1 - h0) * i / S, h0 + (h1 - h0) * (i + 1) / S
                ha, hc = min(ha, hi), min(hc, hi)
                if max(ha, hc) <= lo:
                    continue
                q = [arch(sh, u, 1 - v if far else v, out) for u, v in ((a, lo), (c, lo), (c, max(hc, lo)), (a, max(ha, lo)))]
                b.add((q, [(0, 1, 2, 3)]), mat, pid=pid)


def tube(path, wide, flat=.72, n=14):
    """A limb along a path in the x-z plane: rings with corners, a little flatter than wide."""
    rings, P = [], [Vector((x, 0, z)) for x, z in path]
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u, r = Vector((-t.z, 0, t.x)), wide[i]
        ring = []
        for k in range(n):
            a = math.tau * k / n
            c, s = math.cos(a), math.sin(a)
            c, s = (abs(v) ** .75 * (1 if v > 0 else -1) for v in (c, s))
            ring.append(p + u * r * c + Vector((0, 1, 0)) * r * flat * s)
        rings.append(ring)
    return im.loft(rings)


def ball(b, m, x, r, pid, z=0.0, notch=True):
    b.add(im.ellipsoid((x, 0, z), (r, r * .95, r), 28, 14), m["joint"], pid=pid)
    if notch:                                               # the pin it turns on, on either side
        for s in (-1, 1):
            y = s * r * .97
            ring = [(x + q * math.cos(math.tau * k / 20), y, z + q * math.sin(math.tau * k / 20)) for q in (r * .56, r * .30) for k in range(20)]
            b.add((ring, [(k, (k + 1) % 20, 20 + (k + 1) % 20, 20 + k) for k in range(20)]), m["seam"], pid=pid)


def build():
    m = {k: im.ink_material("w_" + k, *v, id_attr=True, crease=False, emissive=k in GLOW, bias=.02) for k, v in C.items()}
    o, n = {}, [0]

    def make(name, draw, sharp=35):
        b = im.Builder()
        n[0] += 1
        b.pid = 100 * n[0]
        draw(b)
        ob = o[name] = b.build(name, smooth_angle=sharp)
        ob.rotation_mode = "QUATERNION"

    def hull(b):
        pid = b.group()
        ring = lambda x, y, z, up: [(x, y * math.cos(math.tau * k / 20), up + z * math.sin(math.tau * k / 20)) for k in range(20)]
        b.add(im.loft([ring(-.47, .10, .05, -.03), ring(-.42, .24, .12, -.03), ring(-.25, .33, .185, -.035), ring(0, .345, .205, -.045), ring(.20, .31, .20, -.06), ring(.31, .24, .175, -.085), ring(.35, .19, .15, -.10)]), m["hull"], pid=pid)
        for s in (-1, 1):                                   # the board on each flank that holds the front leg
            pid = b.group()
            face = [(.325, -.01), (.345, -.10), (.30, -.225), (.12, -.285), (-.055, -.270), (-.10, -.13), (-.07, .00)]
            put = lambda y0, slope: [(x, s * (y0 + slope * (z + .05)), z) for x, z in face]
            outer, inner = put(.335, .20), put(.297, .20)
            k = len(face)
            f = [tuple(range(k))[::s], ]
            b.add((outer, f), m["flank"], pid=pid)
            b.add((outer + inner, [(i, (i + 1) % k, k + (i + 1) % k, k + i)[::-s] for i in range(k)]), m["edge"], pid=pid)
            spots = [((-.03, -.272), (.06, -.278), (.10, -.245), (.07, -.215), (.03, -.225), (.01, -.18), (-.03, -.205), (-.055, -.17), (-.075, -.20)), ((.18, -.262), (.27, -.236), (.29, -.19), (.255, -.20), (.235, -.165), (.21, -.215))]
            for q in spots:
                pts = [(x, s * (.338 + .20 * (z + .05)), z) for x, z in q]
                b.add((pts, [tuple(t) for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in q]])]), m["rust"], pid=pid)
        # the dark ring the eye sits in
        pid = b.group()
        e = lambda x, r: [(x, r * math.cos(math.tau * k / 36), EYE.z + r * 1.03 * math.sin(math.tau * k / 36)) for k in range(36)]
        b.add(im.loft([e(.27, .175), e(.335, .196), e(.372, .196), e(.372, .165)]), m["strut"], pid=pid)
    make("hull", hull)
    for k in range(3):
        make(f"shell{k}", lambda b, k=k: shell(b, m, k), 12)

    def eye(b):                                             # it looks along x
        pid = b.group()
        X, Y = .205, .178
        prof = lambda x: Y * math.sqrt(max(1 - (x / X) ** 2, 0))
        xs = [-X * .98, -.18, -.14, -.09, -.04, 0, .04, .08, .115, .145]
        ring = lambda x, r, n=48: [(x, r * .97 * math.cos(math.tau * k / n), r * 1.03 * math.sin(math.tau * k / n)) for k in range(n)]
        b.add(im.loft([ring(x, prof(x)) for x in xs] + [ring(.150, .112)]), m["bone"], pid=pid)
        for a in (38, 142, 218, 322):                       # its seams
            strip(b, m["seam"], pid, lambda v, w: Vector((v, (prof(v) + .0025) * .97 * math.cos(R(a) + w / .178), (prof(v) + .0025) * 1.03 * math.sin(R(a) + w / .178))), -.07, .128, .0055)
        for x in (.045,):
            ringed = [ring(x + d, prof(x + d) + .0025, 48) for d in (-.005, .005)]
            b.add(im.loft(ringed, cap=False), m["seam"], pid=pid)
        pid = b.group()
        b.add(im.loft([ring(.146, .100), ring(.154, .098), ring(.155, .004)]), m["iris"], pid=pid)
    make("eye", eye)
    for name in GLOW:                                       # a lying slit of light; stands upright
        def light(b, name=name):
            w, h = (.0215, .070) if name == "slit" else (.029, .078)
            pts = [(.158, w * math.copysign(abs(math.cos(a)) ** .6, math.cos(a)), h * math.copysign(abs(math.sin(a)) ** .8, math.sin(a))) for a in (math.tau * k / 28 for k in range(28))]
            b.add((pts, [tuple(range(28))]), m[name], pid=100 * n[0] + 90)
        make(name, light)
    for leg, (_r, la, lb, kind) in LEGS.items():
        def femur(b):
            p = b.group()
            b.add(tube([(-.02, 0), (la * .30, 0), (la * .36, 0)], [.034, .033, .033]), m["strut"], pid=p)
            b.add(tube([(la * .30, 0), (la * .34, 0), (la, 0)], [.036, .043, .038]), m["bone"], pid=b.group())
        make(leg + "a", femur)

        def tibia(b):
            b.add(tube([(0, 0), (lb * .5, 0), (lb, 0)], [.036, .040, .037]), m["bone"], pid=b.group())
            ball(b, m, 0, .058, b.group())
        make(leg + "b", tibia)

        def claw(b):
            path, wide, _k = CLAWS[kind]
            p = b.group()
            b.add(tube(path, wide), m["bone"], pid=p)
            if kind == "hook":                              # and a barb beside it
                b.add(tube([(.055, -.02), (.105, -.075), (.115, -.105), (.100, -.140)], [.030, .024, .017, .002]), m["bone"], pid=p)
            ball(b, m, 0, .050, b.group())
        make(leg + "c", claw)

        def hip(b):
            ball(b, m, 0, .062, b.group())
        make(leg + "h", hip)
    # the beam she hangs from is not drawn, but what goes into it is cut off
    hold = bpy.data.materials.new("beam")
    hold.use_nodes = True
    hold.node_tree.nodes.clear()
    q, w = hold.node_tree.nodes.new("ShaderNodeOutputMaterial"), hold.node_tree.nodes.new("ShaderNodeHoldout")
    hold.node_tree.links.new(w.outputs[0], q.inputs[0])
    im._write_passes(hold.node_tree, "beam", "#000000", "#000000", emissive=True)
    o["beam"] = im.mesh_object("beam", *im.box(-4, 4, .0, 1.2, BEAM, BEAM + 1.0), hold, smooth=False)
    o["beam"].rotation_mode = "QUATERNION"
    return o


def frame(x, z):
    """A turn whose x goes along x, and whose z is as near to z as it can."""
    x = x.normalized()
    z = z - x * z.dot(x)
    if z.length < 1e-4:
        z = Vector((0, 0, 1)) - x * x.z if abs(x.z) < .9 else Vector((1, 0, 0)) - x * x.x
    z.normalize()
    return Matrix((x, z.cross(x), z)).transposed()


def body(S):
    return Matrix.Translation(S["at"]) @ (Matrix.Rotation(R(S["yaw"]), 4, "Z") @ Matrix.Rotation(R(S["pitch"]), 4, "Y") @ Matrix.Rotation(R(S["roll"]), 4, "X"))


def limb(root, la, lb, kind, T, d, b, c):
    """Hip, knee and ankle of a leg whose claw holds T. Tells also by how much it is too short: the tubes slide out a little, then the claw lets go."""
    kx, kz = CLAWS[kind][2]
    M = frame(Vector(d), -Vector(c))
    ankle = Vector(T) - M @ Vector((kx, 0, kz))
    way = ankle - root
    far = way.length
    k = min(max(far / ((la + lb) * .998), 1), 1.10)
    miss = max(far - (la + lb) * 1.10, 0)
    if miss:
        ankle = root + way.normalized() * (la + lb) * 1.098
        way = ankle - root
        far = way.length
    la, lb = la * k, lb * k
    far = max(far, abs(la - lb) + .02)
    x = way.normalized()
    side = Vector(b) - x * Vector(b).dot(x)
    side = side.normalized() if side.length > 1e-4 else Vector((0, 0, 1))
    t = (la * la - lb * lb + far * far) / (2 * far)
    knee = root + x * t + side * math.sqrt(max(la * la - t * t, 0))
    return knee, ankle, M, k, miss


def solve(S):
    B = body(S)
    out = dict(body=B, legs={}, miss={})
    for name, (root, la, lb, kind) in LEGS.items():
        L = S[name]
        r = B @ root
        knee, ankle, M, k, miss = limb(r, la, lb, kind, L["T"], L["d"], L["b"], L["c"])
        up = Vector(L["b"])
        A = Matrix.Translation(r) @ frame(knee - r, up).to_4x4() @ Matrix.Diagonal((k, 1, 1, 1))
        T = Matrix.Translation(knee) @ frame(ankle - knee, up).to_4x4()
        out["legs"][name] = (A, T, Matrix.Translation(ankle) @ M.to_4x4(), Matrix.Translation(r) @ frame(knee - r, up).to_4x4(), k)
        if miss > .004:
            out["miss"][name] = miss
    az, el = S["look"]
    out["eye"] = B @ Matrix.Translation(EYE) @ Matrix.Rotation(R(az), 4, "Z") @ Matrix.Rotation(R(-el), 4, "Y")
    out["shells"] = []
    for k, sh in enumerate(SHELLS):                         # each turns about its front edge, high on the back
        h = Vector((sh["x"][0], 0, .20))
        out["shells"].append(B @ Matrix.Translation(h) @ Matrix.Rotation(R(S["lift"][k]), 4, "Y") @ Matrix.Translation(-h))
    return out


GROUPS = dict(body=("hull",), eye=("eye", "slit", "hot"), shell0=("shell0",), shell1=("shell1",), shell2=("shell2",), **{k: tuple(k + q for q in "abch") for k in LEGS})


def pose(o, f, only=None, **S):
    P = solve(S)

    def put(name, M, scale=None, hide=False):
        ob = o[name]
        if only:                                            # one part by itself, for the pieces she bursts into
            hide = name not in GROUPS[only]
        ob.location, ob.rotation_quaternion = M.translation, M.to_3x3().normalized().to_quaternion()
        ob.scale = scale or (1, 1, 1)
        ob.hide_render = hide
        for path in ("location", "rotation_quaternion", "scale", "hide_render"):
            ob.keyframe_insert(path, frame=f)
    put("hull", P["body"])
    for k in range(3):
        put(f"shell{k}", P["shells"][k])
    put("eye", P["eye"])
    wide = S.get("slit", 1.0)
    for name in GLOW:
        put(name, P["eye"], (1, 1 + max(wide - 1, 0) * .9, max(wide, .12) if wide < 1 else 1 + (wide - 1) * .22), hide=(name == "hot") != (S.get("hot", 0) > .5))
    for leg, (A, T, K, H, k) in P["legs"].items():
        put(leg + "a", A, (k, 1, 1))
        put(leg + "b", T, (k, 1, 1))
        put(leg + "c", K)
        put(leg + "h", H)
    put("beam", Matrix(), hide=not S.get("beam", 0))


def points(only=None, **S):
    """Places the game wants to know, in cells."""
    P = solve(S)
    e = P["eye"] @ Vector((.158, 0, 0))
    a = P["eye"].to_3x3() @ Vector((1, 0, 0))
    out = dict(eye=(e.x, e.z), ahead=(e.x + a.x * .5, e.z + a.z * .5), body=(P["body"].translation.x, P["body"].translation.z), back=tuple((P["body"] @ Vector((0, 0, .25))).xz))
    for k in LEGS:
        kx, kz = CLAWS[LEGS[k][3]][2]
        t = P["legs"][k][2] @ Vector((kx, 0, kz))
        out["claw" + k] = (t.x, t.z)
        if k in ("N1", "F1"):                               # the glint sits on the hooks
            out["tip" + k[0]] = tuple((P["legs"][k][2] @ Vector((.36, 0, -.12))).xz)
    return {n: [round(x, 4), round(z, 4)] for n, (x, z) in out.items()}


from clips_widow import CLIPS  # noqa: E402,F401
