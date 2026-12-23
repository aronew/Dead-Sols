"""Lens Drone: a cream egg with one great lens, two engine pods and a folding claw. Rough model for posing: the game turns, tilts and shakes it live."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im

C = dict(shell=("#E9E1CF", "#A9A494"), rim=("#3A3D43", "#24262B"), lens=("#101216", "#101216"), hot=("#F0303A", "#F0303A"), red=("#C23A35", "#7E2826"), pod=("#8B9095", "#555A60"),
         mouth=("#2A2C31", "#191B1F"), under=("#3C3F46", "#24262B"), claw=("#4A4D55", "#2D2F35"))
A, B, H, SIZE = 0.56, 0.31, 0.30, 1.18                         # half length, half width, half height, and all of it larger


def build():
    m = fg.colours("d_", C, far=("pod",))
    o = {}

    def part(name, geo, mat, turn=None, smooth=True):
        o[name] = im.mesh_object(name, *geo, m[mat], smooth=smooth)
        if turn is not None:
            o[name].data.transform(turn)
        o[name].rotation_mode = "QUATERNION"
        return o[name]
    # an egg, blunt in front
    rings = []
    for i in range(31):
        t = math.pi * min(max(i / 30, .006), .994)
        x, r = math.cos(t), math.sin(t) ** (.62 if i < 15 else .92)
        rings.append([(A * x, B * r * math.cos(a), H * r * math.sin(a) + .02 * (1 - x)) for a in (math.tau * j / 44 for j in range(44))])
    part("shell", im.loft(rings), "shell")
    front = Matrix.Translation((A - .055, 0, .0)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
    part("rim", im.lathe([(0, .03), (.150, .03), (.178, .050), (.196, .040), (.204, .0), (.19, -.06), (0, -.06)], 44), "rim", front)
    for name in ("lens", "hot"):
        part(name, im.lathe([(0, .082), (.060, .078), (.112, .062), (.146, .034), (.150, .02), (0, .02)], 40), name, front)
    # a red band over the tail
    band = []
    for a in (math.radians(8 + 164 * j / 40) for j in range(41)):
        ring = []
        for x, s in ((-.300, 1.012), (-.355, 1.012), (-.355, .97), (-.300, .97)):
            r = math.sqrt(max(1 - (x / A) ** 2, 0)) ** .92 * s
            ring.append((x, B * r * math.cos(a), H * r * math.sin(a) + .02 * (1 - x / A)))
        band.append(ring)
    part("band", im.loft(band), "red")
    for tag, y, mat in (("N", -.385, "pod"), ("F", .385, "podF")):
        turn = Matrix.Translation((-.06, y, -.045)) @ Matrix.Rotation(math.pi / 2, 4, "Y")
        part("pod" + tag, im.lathe([(0, .19), (.075, .19), (.092, .165), (.098, .08), (.098, -.13), (.080, -.21), (0, -.21)], 28), mat, turn)
        part("mouth" + tag, im.lathe([(0, .200), (.062, .200), (.066, .185), (0, .180)], 26), "mouth", turn)
        part("strut" + tag, im.cylinder((-.06, y * .55, -.03), (-.06, y * .9, -.04), .045, .045, 14), "under")
    part("under", fg.lump((-.02, 0, -.270), (.34, .20, .13), .5), "under")
    part("knuckle", im.ellipsoid((.02, 0, -.345), (.062, .075, .055), 18, 12), "claw")
    # the claw, folded and open
    for name, bend, tips in (("fold", ((.02, -.35), (.13, -.375), (.04, -.400)), ((-.06, -.395), (-.10, -.36))), ("open", ((.02, -.35), (.075, -.47), (.17, -.56)), ((.30, -.55), (.28, -.66)))):
        pts = [Vector((x, 0, z)) for x, z in bend]
        part(name + "arm", im.sweep(pts, [.036, .034, .030], 12), "claw")
        for k, (x, z) in enumerate(tips):
            e = Vector((x, (-.05, .05)[k], z))
            mid = pts[-1].lerp(e, .55) + Vector((0, 0, (.035, -.035)[k]))
            part(f"{name}tip{k}", im.sweep([pts[-1], mid, e], [.026, .024, .008], 10), "claw")
    return o


def pose(o, f, yaw=34, pitch=0, roll=0, hot=False, open_=False, sx=1.0):
    r = math.radians
    M = Matrix.Rotation(r(pitch), 4, "Y") @ Matrix.Rotation(r(-yaw), 4, "Z") @ Matrix.Rotation(r(roll), 4, "X")
    for name, ob in o.items():
        ob.rotation_quaternion = M.to_quaternion()
        ob.scale = (SIZE * sx, SIZE, SIZE)
        ob.hide_render = name == ("lens" if hot else "hot") or name.startswith("fold" if open_ else "open")
        for path in ("rotation_quaternion", "scale", "hide_render"):
            ob.keyframe_insert(path, frame=f)


one = lambda dur, **k: dict(n=1, dur=dur, loop=True, f=lambda i: k)
CLIPS = dict(
    idle=one(60),
    move=one(60, pitch=15, yaw=28),
    back=one(60, pitch=-15, yaw=40),
    charge=dict(n=2, dur=12, loop=False, f=lambda i: (dict(pitch=-18, yaw=44, hot=True), dict(pitch=0, yaw=30, hot=True, open_=True))[i]),
    dash=one(60, yaw=16, hot=True, open_=True, sx=1.12),
    hurt=one(60, pitch=-26, yaw=62, roll=22),
    stagger=one(60, pitch=30, yaw=50, roll=-24, open_=True),
)
