"""Press Walker: a headless machine as wide as a door, one small claw and one arm that ends in a press. Rough model for posing."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

K = 1.33
D = fg.body(dict(spine0=0.10, spine=0.10, chest=0.80, neck=0.02, head=0.10, sh_w=0.70, sh_up=0.60, uarm=0.52, farm=0.70, uarmF=0.44, farmF=0.46, hand=0.10, hip_w=0.21,
                 thigh=0.585, shin=0.555, foot=0.36, blade=0.50, points=dict(fist=["handN", 0, 0.44, 0], knot=["chest", -0.62, 0.72, 0.16])), 1.30, K)

C = dict(shell=("#DFCBB0", "#A2917A"), dark=("#46404F", "#2A2631"), cup=("#B0734C", "#76492F"), block=("#8C7B72", "#5F524C"), red=("#A94437", "#6E2D27"), light=("#7CE39A", "#7CE39A"),
         frame=("#22202A", "#16151C"))


def build():
    m = fg.colours("p_", C, far=("shell", "dark", "cup"))
    for k in ("pad", "fore", "knee"):
        m[k] = im.ink_material("p_" + k, *C["shell"], part="p_" + k)
        m[k + "F"] = im.ink_material("p_" + k + "F", *C["shell"], part="p_" + k + "F")
    m["pelvis"] = im.ink_material("p_pelvis", *C["dark"], part="p_pelvis")
    m["shin"] = im.ink_material("p_shin", *C["dark"], part="p_shin")
    m["shinF"] = im.ink_material("p_shinF", *C["dark"], part="p_shinF")
    m["foot"] = im.ink_material("p_foot", *C["dark"], part="p_foot")
    m["footF"] = im.ink_material("p_footF", *C["dark"], part="p_footF")
    arm, rest, parent = rig.build_armature("PressRig", D)
    q = fg.marks(D)
    hz, chest, sh, kz, az = (q[k] for k in ("hz", "chest", "sh", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.put("hipball" + tag, im.ellipsoid((0, y * 1.1, hz - .05), (.20, .16, .20), 26, 16), m["dark" + F], arm, "thigh" + tag)
        for k, x in enumerate((-.065, .075)):
            fg.put(f"rod{tag}{k}", im.cylinder((x, y * 1.05, hz - .14), (x * .8, y * 1.05, kz + .06), .050, .050, 16), m["cup" + F], arm, "thigh" + tag)
        fg.put("knee" + tag, im.ellipsoid((0, y * 1.05, kz), (.13, .13, .13), 22, 14), m["dark" + F], arm, "shin" + tag)
        fg.put("kneeplate" + tag, fg.lump((.125, y * 1.05, kz + .03), (.15, .26, .32), .5), m["knee" + F], arm, "shin" + tag)
        fg.put("calf" + tag, fg.lump((-.02, y * 1.05, kz - .24), (.24, .24, .42), .5), m["shin" + F], arm, "shin" + tag)
        fg.put("rodlow" + tag, im.cylinder((.02, y * 1.05, kz - .40), (0, y * 1.05, az), .060, .055, 16), m["cup" + F], arm, "shin" + tag)
        fg.shoe("foot" + tag, m["foot" + F], arm, "foot" + tag, y * 1.05, az, D, 0.62, 0.20, 0.155)
    fg.put("pelvis", fg.lump((0, 0, hz + .02), (.34, .50, .32), .6), m["pelvis"], arm, "hips")
    fg.limb("waist", m["dark"], arm, [(0, 0, hz + .06, .17, .20), (0, 0, chest - .02, .19, .23), (0, 0, chest + .14, .24, .30)], [("chest", chest), ("spine", hz + D["spine0"]), ("hips", -9)], .06)
    # one great shell, wider than high, with a slit of light instead of a face
    body = fg.lump((.05, 0, chest + .46), (1.10, 1.44, .96), .70, 60, 32)
    body = ([(x - .12 * max(0, chest + .32 - z), y * (1 - .10 * max(0, chest + .40 - z) / .4), z) for x, y, z in body[0]], body[1])
    fg.put("shell", body, m["shell"], arm, "chest")
    v = min(body[0], key=lambda q: abs(q[2] - chest - .40) * 3 + abs(math.atan2(q[1], q[0] - .05) - math.radians(-20)))
    at = Matrix.Translation(v) @ Matrix.Rotation(math.radians(-16), 4, "Z") @ Matrix.Rotation(math.radians(-6), 4, "Y")
    fg.put("slitframe", fg.lump((0, 0, 0), (.06, .15, .40), .3), m["frame"], arm, "chest", at)
    fg.put("slit", fg.lump((.028, 0, 0), (.02, .060, .30), .3), m["light"], arm, "chest", at)
    # the heavy arm
    y = -D["sh_w"]
    ez, wz = q["eN"], q["wN"]
    fg.put("padN", im.ellipsoid((0, y - .02, sh + .02), (.33, .27, .31), 32, 20), m["pad"], arm, "uarmN")
    fg.put("uarmN", im.cylinder((0, y, sh - .10), (0, y, ez), .130, .130, 20), m["dark"], arm, "uarmN")
    fg.put("elbowN", im.ellipsoid((0, y, ez), (.15, .15, .15), 20, 12), m["block"], arm, "farmN")
    fg.put("boxN", fg.lump((0, y - .02, wz + .24), (.78, .62, .74), .30), m["fore"], arm, "farmN")
    for k in range(3):
        fg.put(f"knuckle{k}", fg.lump((-.250 + .250 * k, y - .02, wz - .27), (.246, .56, .36), .22), m["block"], arm, "handN")
    # the small one
    y = D["sh_w"]
    ez, wz = q["eF"], q["wF"]
    fg.put("padF", im.ellipsoid((.02, y, sh + .02), (.21, .18, .21), 28, 18), m["padF"], arm, "uarmF")
    fg.put("uarmF", im.cylinder((0, y, sh - .08), (0, y, ez), .080, .080, 18), m["darkF"], arm, "uarmF")
    fg.put("elbowF", im.ellipsoid((0, y, ez), (.085, .085, .085), 18, 12), m["block"], arm, "farmF")
    fg.put("foreF", fg.lump((0, y, ez - .24), (.21, .20, .30), .5), m["foreF"], arm, "farmF")
    fg.put("wristF", im.cylinder((0, y, wz + .08), (0, y, wz - .04), .050, .050, 14), m["block"], arm, "farmF")
    for k, (dx, dy) in enumerate(((.075, -.05), (.075, .05), (-.07, 0))):
        b = Vector((dx * .5, y + dy * .6, wz - .04))
        j = Vector((dx * 1.5, y + dy, wz - .14))
        fg.put(f"claw{k}", im.sweep([b, j, j + Vector((-dx * .5, 0, -.13))], [.034, .032, .014], 10), m["block"], arm, "handF")
    # red cloth tied round the near shoulder; the game hangs its two ends on the knot
    rows = []
    for i in range(29):
        a = math.radians(-60 + 300 * i / 28)
        c = Vector((.02 + .40 * math.cos(a), -.50 + .06 * math.cos(a), chest + .60 + .40 * math.sin(a)))
        rows.append([c + Vector((.05 * math.cos(a) * s, w, .05 * math.sin(a) * s)) for s, w in ((1, -.10), (1.4, 0), (1, .10), (-.4, .10), (-.4, -.10))])
    fg.put("cloth", im.loft(rows), m["red"], arm, "chest")
    fg.put("clothknot", fg.lump((.16, -.62, chest + .74), (.24, .18, .22), .7), m["red"], arm, "chest")
    return arm, rest, parent, D
