"""Sparehand: three spare hands on one middle piece with an amber lamp. Two stand on the floor, the third feels the air in front.
An exact model: its drawings are inked straight from it (art/ink/machine.py), nothing is painted over.

R the rear hand, F the front one, U the one that is held up. How it stands in a drawing is a plain table of numbers (a "stance", clips_spare.py):
  at, yaw, pitch, roll     the middle piece, in cells and degrees. pitch: plus lifts its front
  R, F, U                  each hand, seen from the middle piece: az (0 forward, plus away from the viewer), el (up), ro (rolled about itself), ext (its sleeve slides out)
  Rd, Fd, Ud               its digits: ("t", x, y, z) the tip stands on this point of the world; ("a", spread, bend, bend, bend) by its joints
"""
import math

import bpy
from mathutils import Matrix, Quaternion, Vector

import inkmat as im
from hand import Hand, materials, ringed

TILT = math.radians(14)                         # it is looked at a little from above: farther feet stand higher
SIZE = dict(R=1.12, F=1.12, U=1.03)              # its hands against the plain one: three spare ones, not a set
SLEEVE = 0.158                                  # from the joint in the middle piece to the wrist
# where each arm leaves the middle piece, and which way
ARMS = dict(R=(Vector((-.210, -.005, -.027)), Vector((-1, -.15, -.20))), F=(Vector((.262, -.055, -.005)), Vector((.80, -.35, -.50))), U=(Vector((.232, .020, .063)), Vector((.80, .10, .60))))
LAMP, PALM = (-.030, -.215, .073), (.17, 0, -.10)
SPECIAL = dict(R=dict(b=dict(long=(.110, .165, .150, .172), share=(.55, .22, .50)), c=dict(long=(.135, .155, .140, .170), share=(1.0, .12, .55)), t=dict(tip="worn")),
               F=dict(a=dict(tip="worn"), b=dict(tip="worn", long=(.176, .186, .200)), c=dict(tip="worn"), t=dict(tip="cream", root=(.150, .120, -.040), long=(.140, .176, .172))), U=dict(a=dict(pad=False), b=dict(pad=False), c=dict(tip="cream", pad=False), t=dict(tip="cream", pad=False)))
KINDS = (("R", 1, "abctu"), ("F", -1, "abctu"), ("U", 1, "abct"))


def build():
    m = materials("s_")
    for k, pair in dict(lamp=("#FFAE2E",) * 2, core=("#FFDF8C",) * 2, ring=("#A2480F",) * 2, flare=("#FFF6DC",) * 2).items():
        m[k] = im.ink_material("s_" + k, *pair, id_attr=True, crease=False, emissive=True)
    hands = {k: Hand(k, m, side, size=SIZE[k], digits=d, own=SPECIAL[k]).build() for k, side, d in KINDS}
    b = im.Builder()
    b.pid = 10
    hull = b.group()
    # a barrel with a flat front and back, cut off slantwise at both ends
    shape = [(-.062, .186), (-.118, .172), (-.154, .138), (-.170, .090), (-.172, -.074), (-.100, -.180), (.100, -.180), (.172, -.074), (.170, .090), (.154, .138), (.118, .172), (.062, .186)]
    ends = [(-.262, .52, -.020), (-.240, .70, -.014), (-.205, .84, -.008), (-.160, .95, -.002), (-.105, 1.0, 0), (.190, .985, 0), (.226, .90, .004), (.250, .66, .006)]
    ring = lambda x, k, up: [(x, y * k, z * k * .95 + up) for y, z in shape]
    for q in range(len(ends) - 1):
        v, f = im.loft([ring(*ends[q]), ring(*ends[q + 1])], cap=False)
        roof = [t for i, t in enumerate(f) if i in (0, 1, 2, 9, 10, 11)]
        b.add((v, roof), m["joint"], pid=hull)
        b.add((v, [t for t in f if t not in roof]), m["dark"], pid=hull)
    b.add((ring(*ends[0]), [tuple(range(11, -1, -1))]), m["dark"], pid=hull)
    b.add((ring(*ends[-1]), [tuple(range(12))]), m["dark"], pid=hull)
    # the plate with the lamp, the same in front and behind
    plate = [(-.158, .080), (-.096, .116), (.070, .124), (.212, .120), (.216, .030), (.216, -.045), (.166, -.104), (-.056, -.122), (-.128, -.030)]
    disc = lambda x, z, r, n=40: [(x + r * math.cos(math.tau * k / n), z + r * math.sin(math.tau * k / n)) for k in range(n)]
    UP = .042
    for s in (-1, 1):
        face = lambda pts, y, mat: b.add(([(x, s * y, z + UP) for x, z in pts], [tuple(range(len(pts)))]), m[mat], pid=hull)
        b.add(im.prism([(x, z + UP) for x, z in plate], s * .150, s * .184), m["joint"], pid=hull)
        face([(-.150, .080), (-.094, .112), (.010, .121), (.120, .121), (.010, .116), (-.092, .106), (-.143, .074)], .1855, "black")
        face([(.03, .052), (.205, .058), (.205, .046), (.03, .040)], .1855, "black")
        face([(.068, .046), (.196, .052), (.196, .000), (.068, -.006)], .1860, "black")
        face([(.090, .034), (.176, .038), (.176, .012), (.090, .008)], .1880, "lamp")
        x, z = LAMP[0], LAMP[2] - UP
        b.add(im.loft([[(px, s * .180, pz + UP) for px, pz in disc(x, z, .082)], [(px, s * .200, pz + UP) for px, pz in disc(x, z, .080)]]), m["black"], pid=hull)
        face(disc(x, z, .065), .2015, "ring")
        face(disc(x, z, .047), .2030, "lamp")
        face(disc(x + .001, z - .001, .024), .2045, "core")
    # the joints its arms turn in
    for a, way in ARMS.values():
        turn = Matrix.Translation(a) @ way.to_track_quat("X", "Z").to_matrix().to_4x4()
        b.add(ringed([(-.03, .118), (.018, .114), (.030, .100), (.052, .092)], 40), m["dark"], turn)
    body = b.build("body", smooth_angle=0)
    body.rotation_mode = "QUATERNION"
    o = dict(hands=hands, body=body, at={})
    f = im.Builder()                                # the lamp flares while it is about to leap
    f.pid = 20
    for s in (-1, 1):
        for r, y, mat in ((.066, .2060, "core"), (.050, .2075, "flare")):
            f.add(([(LAMP[0] + r * math.cos(math.tau * k / 40), s * y, LAMP[2] + r * math.sin(math.tau * k / 40)) for k in range(40)], [tuple(range(40))]), m[mat], pid=hull)
    o["flare"] = f.build("flare", smooth_angle=0)
    o["flare"].rotation_mode = "QUATERNION"
    for k in ("lamp", "palm", "tip"):               # the places the game asks for: art/blender/render_sprites.py reads every at_NAME
        e = o["at"][k] = bpy.data.objects.new("at_" + k, None)
        bpy.context.scene.collection.objects.link(e)
    return o


SHAPES = {}


def shapes():
    """The hands without a scene, only to calculate with."""
    if not SHAPES:
        for k, side, d in KINDS:
            SHAPES[k] = Hand(k, None, side, size=SIZE[k], digits=d, own=SPECIAL[k])
    return SHAPES


def solve(S):
    """A stance -> the matrix of the middle piece, of every hand and its sleeve, and every digit as directions in its hand."""
    r = math.radians
    B = Matrix.Translation(S["at"]) @ (Quaternion((0, 0, 1), r(S.get("yaw", 0))) @ Quaternion((0, 1, 0), r(-S.get("pitch", 0))) @ Quaternion((1, 0, 0), r(S.get("roll", 0)))).to_matrix().to_4x4()
    out = dict(body=B, hands={})
    for k, H in shapes().items():
        h = S[k]
        x = Vector((math.cos(r(h["el"])) * math.cos(r(h["az"])), math.cos(r(h["el"])) * math.sin(r(h["az"])), math.sin(r(h["el"]))))
        z = Vector((0, 0, 1))
        z = (z - x * z.dot(x)).normalized()
        R = Matrix((x, z.cross(x), z)).transposed() @ Matrix.Rotation(r(h.get("ro", 0)), 3, "X")
        root, way = ARMS[k]
        c = (way.normalized() * .55 + x * .45).normalized()
        wrist = root + c * (SLEEVE + h.get("ext", 0))
        M = B @ Matrix.Translation(wrist) @ R.to_4x4()
        cz = R.col[2] - c * R.col[2].dot(c)
        cz.normalize()
        C = B @ Matrix.Translation(wrist + c * .004) @ Matrix((c, cz.cross(c), cz)).transposed().to_4x4()
        held = {d: digit(M, H, d, how, S.get("floor")) for d, how in S[k + "d"].items()}
        out["hands"][k] = (M, C, held)
    return out


def digit(M, H, d, how, floor=False):
    held = H.bent(d, *how[1:]) if how[0] == "a" else how[1] if how[0] == "d" else None
    if held and not (floor and end(M, H, d, held).z < 0):
        return held
    p = Vector(how[1:4]) if how[0] == "t" else end(M, H, d, held)
    p.z = max(p.z, 0)
    root, mid = M @ H.root(d), M @ Vector((.10 * H.size, 0, 0))
    bow = Vector((root.x - mid.x, root.y - mid.y, 0))
    bow = (bow.normalized() if bow.length > .01 else Vector((0, 0, 0))) * .8 + Vector((p.x - root.x, p.y - root.y, 0)) * 1.2 + Vector((0, 0, 1.0))
    if how[0] == "t" and len(how) > 4:
        bow = Vector(how[4])
    I = M.inverted()
    return H.to(d, I @ p, I.to_3x3() @ bow)


def end(M, H, d, segs):
    """Where the tip of a digit is."""
    p = H.root(d)
    for (x, _z), L in zip(segs, H.digits[d]["long"]):
        p = p + x * L * H.size
    return M @ p


def pose(o, f, **S):
    P = solve(S)
    V = Matrix.Rotation(TILT, 4, "X")

    def put(ob, M):
        ob.location, ob.rotation_quaternion = (V @ M).translation, (V @ M).to_quaternion()
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("rotation_quaternion", frame=f)
    put(o["body"], P["body"])
    put(o["flare"], P["body"])
    o["flare"].hide_render = S.get("flare", 0) < .5
    o["flare"].keyframe_insert("hide_render", frame=f)
    for k, (M, C, held) in P["hands"].items():
        parts, ends = o["hands"][k].places(M, held, C)
        for name, W in parts.items():
            put(o["hands"][k].parts[name], W)
    for k, p in (("lamp", P["body"] @ Vector(LAMP)), ("palm", P["hands"]["U"][0] @ Vector(PALM)), ("tip", ends["b"])):
        o["at"][k].location = V @ p
        o["at"][k].keyframe_insert("location", frame=f)


from clips_spare import CLIPS  # noqa: E402,F401
