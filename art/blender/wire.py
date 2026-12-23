"""Wire Jack: quick and slim, one mechanical arm with a wire reel at the wrist. The wire and its hook are drawn by the game. Rough model for posing."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

K = 1.15
D = fg.body(dict(spine0=0.10, spine=0.17, chest=0.29, neck=0.10, head=0.38, sh_w=0.185, sh_up=0.215, uarm=0.315, farm=0.295, hand=0.08, hip_w=0.095,
                 thigh=0.515, shin=0.490, foot=0.25, blade=0.16), 1.135, K)

C = dict(jacket=("#A84B3A", "#6F302A"), skin=("#E2A883", "#A87357"), hair=("#2F2C3E", "#1A1924"), shirt=("#23222B", "#15141B"), belt=("#6B4632", "#452D21"),
         cloth=("#4B4453", "#2E2935"), boot=("#3A3541", "#221F28"), bone=("#E3CFB3", "#A6957D"), reel=("#6A4A3E", "#432E27"), eye=("#101114", "#101114"))


def build():
    m = fg.colours("w_", C, far=("jacket", "skin", "cloth", "boot"))
    m["cuff"] = im.ink_material("w_cuff", *C["jacket"], part="w_cuff")
    m["sleeve"] = im.ink_material("w_sleeve", *C["jacket"], part="w_sleeve")
    m["collar"] = im.ink_material("w_collar", *C["jacket"], part="w_collar")
    m["pocket"] = im.ink_material("w_pocket", *C["cloth"], part="w_pocket")
    m["palm"] = im.ink_material("w_palm", *C["bone"], part="w_palm")
    arm, rest, parent = rig.build_armature("WireRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .75, hz + .07, .115, .085), (0, y * .95, hz - .07, .145, .118), (0, y * 1.05, kz + .16, .138, .124), (0, y * 1.05, kz - .04, .142, .130),
                                                      (-.01, y * 1.05, kz - .20, .140, .130), (0, y, az + .20, .078, .075)], [("thigh" + tag, kz), ("shin" + tag, -9)], .10, 32)
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .25, .072, .070), (0, y, az + .24, .084, .080), (0, y, az + .02, .068, .066)], [("shin" + tag, -9)])
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, 0.36, 0.125, 0.068)
        y = sd * D["sh_w"]
        ez, wz = q["e" + tag], q["w" + tag]
        fg.limb("sleeve" + tag, m["jacketF"] if F else m["sleeve"], arm, [(0, y * .80, sh + .05, .060, .050), (0, y, sh, .098, .088), (0, y, sh - .14, .098, .090), (-.004, y, ez + .05, .104, .096)],
                [("uarm" + tag, ez), ("farm" + tag, -9)], .05)
        fg.limb("cuff" + tag, m["jacketF"] if F else m["cuff"], arm, [(0, y, ez + .075, .090, .084), (0, y, ez + .065, .112, .104), (0, y, ez - .015, .110, .102), (0, y, ez - .025, .070, .066)],
                [("uarm" + tag, ez), ("farm" + tag, -9)], .06)
        if F:
            fg.limb("forearmF", m["skinF"], arm, [(0, y, ez + .03, .046, .045), (0, y, ez - .10, .050, .048), (0, y, wz + .01, .033, .031)], [("farmF", -9)])
            fg.put("handF", fg.lump((.004, y, wz - .055), (.085, .060, .120), .8), m["skinF"], arm, "handF")
        else:
            fg.limb("forearmN", m["bone"], arm, [(0, y, ez + .02, .058, .056), (0, y, ez - .04, .060, .058), (0, y, ez - .16, .058, .054), (0, y, wz + .07, .044, .042)], [("farmN", -9)])
            fg.put("reel", im.cylinder((0, y, wz + .075), (0, y, wz + .005), .058, .058, 18), m["reel"], arm, "farmN")
            fg.put("spool", im.cylinder((0, y - .075, wz + .040), (0, y - .035, wz + .040), .040, .040, 18), m["belt"], arm, "farmN")
            fg.put("handN", fg.lump((.004, y, wz - .055), (.088, .062, .125), .8), m["palm"], arm, "handN")
    fg.limb("shirt", m["shirt"], arm, [(0, 0, hz + .04, .108, .140), (0, 0, chest - .02, .110, .145), (0, 0, chest + .10, .120, .160)], [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .06, 36)
    fg.limb("jacket", m["jacket"], arm, [(0, 0, chest - .03, .155, .195), (0, 0, chest + .03, .165, .205), (.004, 0, chest + .14, .158, .202), (0, 0, sh + .01, .130, .180), (0, 0, sh + .06, .085, .115), (0, 0, neck + .02, .058, .066)],
            [("chest", -9)], n=40)
    fg.shell("collar", m["collar"], arm, "neck", 30, 330, [(neck + .085, .112, .112), (neck + .01, .092, .100), (neck - .04, .100, .115)], thick=.012)
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .115, .120, .152), (hz + .060, .126, .158)], n=36, thick=.016)
    fg.put("seat", fg.lump((0, 0, hz - .02), (.270, .310, .230), .8), m["cloth"], arm, "hips")
    fg.put("pocketN", fg.lump((-.01, -.232, hz - .28), (.150, .045, .170), .35), m["pocket"], arm, "thighN")
    fg.limb("neckskin", m["skin"], arm, [(0, 0, head - .14, .052, .054), (.012, 0, head + .04, .048, .050)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.090, 0, head + .010, .018, .022), (.076, 0, head + .026, .046, .044), (.050, 0, head + .060, .082, .072), (.026, 0, head + .110, .112, .096), (.012, 0, head + .170, .122, .106),
                                     (0, 0, head + .240, .124, .108), (0, 0, head + .33, .06, .05)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.126, -.012, head + .118), (.126, .012, head + .118), (.126, 0, head + .168)], [(.156, -.003, head + .119), (.156, .003, head + .119), (.148, 0, head + .130)]]), m["skin"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(31 * sd)
        p = Vector((.012 + .125 * math.cos(a), .107 * math.sin(a), head + .160))
        fg.put(f"eye{sd}", im.ellipsoid((0, 0, 0), (.008, .015, .018), 14, 8), m["eye"], arm, "head", Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z"))
        fg.put(f"brow{sd}", im.ellipsoid((0, 0, 0), (.008, .030, .006), 14, 8), m["eye"], arm, "head", Matrix.Translation(p + Vector((.004, 0, .032))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(18 * sd), 4, "X"))
        fg.put(f"ear{sd}", im.ellipsoid((-.016, .106 * sd, head + .135), (.022, .014, .034), 12, 8), m["skin"], arm, "head")
    # short choppy hair: longer over the brow, spiky at the back
    fg.put("hair", im.ellipsoid((-.024, 0, head + .245), (.148, .130, .134), 30, 18), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.098, 0, head + .155), (.060, .095, .100), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r):
        p, d = Vector(p), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .003], 10), m["hair"], arm, "head")
    h = head
    for y in (-.065, 0, .065):
        spike((.03, y, h + .335), (.055, y * .4, .060), .052)
        spike((-.05, y, h + .345), (-.030, y * .5, .072), .052)
        spike((-.115, y, h + .300), (-.080, y * .5, .050), .050)
        spike((-.140, y, h + .220), (-.085, y * .5, .000), .046)
        spike((-.125, y * .9, h + .130), (-.070, y * .4, -.045), .038)
        spike((.090, y, h + .305), (.075, y * .5, -.045), .050)
        spike((.105, y * 1.1, h + .270), (.045, y * .5, -.100), .042)
    return arm, rest, parent, D
