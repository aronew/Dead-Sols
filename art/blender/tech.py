"""Hollow Tech: a tall, thin mannequin in a green apron with a cleaver. Rough model for posing."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

K = 1.388
D = fg.body(dict(spine0=0.12, spine=0.27, chest=0.40, neck=0.13, head=0.37, sh_w=0.215, sh_up=0.32, uarm=0.43, farm=0.42, hand=0.09, hip_w=0.105,
                 thigh=0.62, shin=0.605, foot=0.24, blade=1.02, apart=("blade",), exact=("blade",)), 1.36, K)

C = dict(bone=("#EDE6D3", "#B4AE9D"), joint=("#6C727A", "#3E434B"), dark=("#2B2E36", "#191B21"), apron=("#6F977F", "#4A6B5B"), skirt=("#27304A", "#171D2E"),
         eye=("#0E1013", "#0E1013"), steel=("#A3A7AE", "#6C7079"), hilt=("#4A3327", "#2E2019"))


def build():
    m = fg.colours("t_", C, far=("bone", "joint"))
    arm, rest, parent = rig.build_armature("TechRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("thigh" + tag, m["bone" + F], arm, [(0, y, hz, .075, .07), (0, y, kz + .30, .072, .066), (0, y, kz + .05, .055, .052)], [("thigh" + tag, -9)])
        fg.put("knee" + tag, im.ellipsoid((0.01, y, kz), (.058, .055, .062), 20, 12), m["joint" + F], arm, "shin" + tag)
        fg.limb("shin" + tag, m["bone" + F], arm, [(0, y, kz - .03, .050, .048), (-.012, y, kz - .17, .066, .058), (0, y, az + .06, .040, .038)], [("shin" + tag, -9)])
        fg.put("ankle" + tag, im.ellipsoid((0, y, az + .01), (.045, .043, .045), 16, 10), m["joint" + F], arm, "shin" + tag)
        fg.shoe("shoe" + tag, m["bone" + F], arm, "foot" + tag, y, az, D, 0.33, 0.125, 0.060)
        y = sd * D["sh_w"]
        ez, wz = q["e" + tag], q["w" + tag]
        fg.put("shoulder" + tag, im.ellipsoid((0, y, sh), (.092, .078, .092), 22, 14), m["bone" + F], arm, "uarm" + tag)
        fg.limb("uarm" + tag, m["bone" + F], arm, [(0, y, sh - .05, .050, .048), (0, y, sh - .16, .056, .052), (0, y, ez + .05, .043, .042)], [("uarm" + tag, -9)])
        fg.put("elbow" + tag, im.ellipsoid((0, y, ez), (.050, .048, .050), 18, 12), m["joint" + F], arm, "farm" + tag)
        fg.limb("farm" + tag, m["bone" + F], arm, [(0, y, ez - .04, .044, .042), (0, y, ez - .14, .052, .048), (0, y, wz + .05, .034, .033)], [("farm" + tag, -9)])
        fg.put("wrist" + tag, im.ellipsoid((0, y, wz + .015), (.032, .031, .034), 14, 10), m["joint" + F], arm, "farm" + tag)
        fg.put("hand" + tag, im.ellipsoid((.006, y, wz - .065), (.050, .034, .072), 18, 12), m["bone" + F], arm, "hand" + tag)
    # ribs, a thin dark waist, a bundle of cables for a neck
    fg.limb("ribs", m["bone"], arm, [(0, 0, chest - .02, .105, .145), (.006, 0, chest + .10, .140, .185), (.004, 0, sh - .05, .140, .195), (0, 0, sh + .04, .095, .150),
                                     (0, 0, neck + .01, .060, .070)], [("chest", -9)], n=36)
    fg.limb("waist", m["dark"], arm, [(0, 0, hz - .06, .115, .140), (0, 0, hz + .12, .085, .105), (0, 0, chest + .04, .095, .120)], [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .07)
    fg.limb("neck", m["dark"], arm, [(0, 0, neck - .02, .050, .055), (.006, 0, head + .06, .040, .044)], [("neck", -9)])
    # head: a long smooth egg, flat in front
    fg.put("skull", im.ellipsoid((0.0, 0, head + .195), (.142, .118, .190), 36, 22), m["bone"], arm, "head")
    fg.put("jaw", fg.lump((.052, 0, head + .085), (.150, .150, .170), .7), m["bone"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(34 * sd)
        p = Vector((.142 * math.cos(a) * .97, .118 * math.sin(a) * .97 * 1.05, head + .185))
        fg.put(f"eye{sd}", im.ellipsoid((0, 0, 0), (.012, .021, .030), 18, 12), m["eye"], arm, "head", Matrix.Translation(p) @ Matrix.Rotation(a * .8, 4, "Z"))
        fg.put(f"ear{sd}", im.lathe([(0, .022), (.052, .020), (.062, .0), (.0, -.01)], 26), m["joint"], arm, "head",
               Matrix.Translation((-.025, .112 * sd, head + .175)) @ Matrix.Rotation(math.radians(-90 * sd), 4, "X"))
    fg.put("mouth", fg.lump((.128, 0, head + .060), (.030, .060, .016), .5), m["eye"], arm, "head")
    # the apron hangs from the neck and wraps the front of a longer dark skirt
    low = kz + .02
    fg.shell("bib", m["apron"], arm, lambda ob: rig.chain_weights(ob, [("chest", chest + .02), ("spine", hz + D["spine0"]), ("hips", 0)], .08), -96, 96,
             [(sh + .02, .135, .110), (sh - .08, .158, .185), (chest + .10, .160, .205), (chest - .06, .135, .180), (hz + .06, .135, .165)], thick=.014)
    fg.shell("strap", m["apron"], arm, "chest", 20, 340, [(neck + .055, .085, .090), (neck + .005, .100, .108)], thick=.014)
    fg.shell("skirt", m["skirt"], arm, fg.skirt(hz + .06, kz + .12), 0, 360,
             [(hz + .10, .120, .150), (hz - .06, .150, .180), (hz - .30, .172, .195), (kz + .06, .188, .205), (kz - .10, .196, .212)], n=48)
    fg.shell("apron", m["apron"], arm, fg.skirt(hz + .06, kz + .12), -118, 118,
             [(hz + .10, .134, .164), (hz - .06, .166, .196), (hz - .30, .190, .212), (low + .04, .206, .222), (low, .208, .224)], n=40, thick=.014)
    fg.put("knot", im.ellipsoid((-.150, 0, hz + .075), (.035, .055, .040), 16, 10), m["apron"], arm, "hips")
    add = fg.flat_parts(arm, rest)
    tip = D["blade"]
    add("blade", [(.13, -.115), (.13, .030), (.80, .040), (tip, .005), (.90, -.085), (.78, -.120)], m["steel"], .008)
    fg.put("grip", im.cylinder(rest["weapon"].translation + Vector((-.13, 0, 0)), rest["weapon"].translation + Vector((.14, 0, 0)), .022, .022, 12), m["hilt"], arm, "weapon")
    return arm, rest, parent, D
