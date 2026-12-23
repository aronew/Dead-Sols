"""Reed Archer: straw hat, green poncho, a long bow in the front hand. The string, the arrow and the loose ends of the ribbons are drawn by the game.
Rough model for posing."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

K = 1.12
LIMB = [(0, 0), (.022, .10), (.072, .27), (.092, .42), (.068, .56), (.012, .68), (-.035, .76), (-.052, .82), (-.030, .865)]     # half of the bow: along the arrow, up
D = fg.body(dict(spine0=0.11, spine=0.18, chest=0.28, neck=0.08, head=0.36, sh_w=0.175, sh_up=0.205, uarm=0.315, farm=0.300, hand=0.08, hip_w=0.095,
                 thigh=0.500, shin=0.485, foot=0.24, blade=0.80, armed="F", apart=("bow", "bowgrip"), exact=("bow", "bowgrip"),
                 points=dict(top=["weapon", 0, -.052, -.80], low=["weapon", 0, -.052, .80], draw=["handN", 0, .05, 0], knot=["head", 0, .430, .04], sash=["hips", -.13, .06, -.13])), 1.105, K)

C = dict(straw=("#D9AC74", "#9C7748"), red=("#B04A40", "#752F2A"), poncho=("#6D8A67", "#475D48"), cream=("#E0CBAF", "#A3927A"), cloth=("#4A4351", "#2D2833"), skin=("#E2B08C", "#A87B5E"),
         hair=("#2A2933", "#191820"), wrap=("#DCC8AC", "#A08F77"), shoe=("#2B2932", "#1B1A20"), sole=("#C98F62", "#8E6243"), band=("#3A3540", "#252129"), bow=("#8A5A40", "#5E3C2B"),
         grip=("#5A3B2E", "#3C271F"), eye=("#101114", "#101114"))


def build():
    m = fg.colours("a_", C, far=("cream", "cloth", "skin", "wrap", "shoe", "band"))
    arm, rest, parent = rig.build_armature("ArcherRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .75, hz + .08, .115, .085), (0, y * .95, hz - .07, .150, .122), (0, y * 1.08, kz + .20, .150, .134), (0, y * 1.08, kz + .02, .158, .144),
                                                      (-.005, y * 1.05, kz - .10, .120, .112)], [("thigh" + tag, kz), ("shin" + tag, -9)], .10, 32)
        fg.limb("wrap" + tag, m["wrap" + F], arm, [(0, y, kz - .04, .066, .064), (-.014, y, kz - .18, .074, .066), (0, y, az + .05, .046, .045), (0, y, az, .046, .045)], [("shin" + tag, -9)])
        fg.shoe("shoe" + tag, m["shoe" + F], arm, "foot" + tag, y, az, D, 0.32, 0.100, 0.060)
        y = sd * D["sh_w"]
        ez, wz = q["e" + tag], q["w" + tag]
        # wide sleeves that open towards the wrist
        fg.limb("sleeve" + tag, m["cream" + F], arm, [(0, y, sh - .02, .080, .074), (0, y, ez + .05, .092, .084), (-.012, y, ez - .10, .118, .098), (-.026, y, wz + .115, .152, .110)], [("uarm" + tag, ez), ("farm" + tag, -9)], .05)
        fg.limb("forearm" + tag, m["skin" + F], arm, [(0, y, ez, .038, .036), (0, y, wz + .01, .031, .029)], [("farm" + tag, -9)])
        fg.limb("band" + tag, m["band" + F], arm, [(0, y, wz + .11, .041, .039), (0, y, wz + .015, .038, .036)], [("farm" + tag, -9)])
        fg.put("hand" + tag, fg.lump((.004, y, wz - .05), (.080, .060, .110), .8), m["skin" + F], arm, "hand" + tag)
    fg.limb("shirt", m["cream"], arm, [(0, 0, hz + .02, .110, .135), (0, 0, chest, .108, .140), (0, 0, sh, .110, .150), (0, 0, neck + .02, .055, .060)], [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .06, 36)
    fg.put("seat", fg.lump((0, 0, hz - .02), (.280, .320, .230), .8), m["cloth"], arm, "hips")
    fg.shell("poncho", m["poncho"], arm, lambda ob: rig.chain_weights(ob, [("chest", chest - .10), ("spine", -9)], .08), 0, 360,
             [(neck + .035, .070, .076), (neck - .01, .110, .125), (sh + .02, .155, .225), (sh - .10, .195, .270), (sh - .22, .215, .280), (sh - .34, .222, .262)], n=48, thick=.014)
    fg.shell("sash", m["red"], arm, "hips", 0, 360, [(hz + .135, .124, .150), (hz + .080, .132, .160), (hz + .030, .130, .158)], n=36, thick=.018)
    fg.put("sashknot", fg.lump((.135, -.055, hz + .085), (.075, .095, .085), .7), m["red"], arm, "hips")
    fg.limb("neckskin", m["skin"], arm, [(0, 0, head - .10, .045, .048), (.010, 0, head + .04, .043, .046)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.082, 0, head + .010, .017, .020), (.070, 0, head + .026, .042, .040), (.046, 0, head + .060, .076, .068), (.024, 0, head + .110, .104, .090), (.010, 0, head + .170, .114, .100),
                                     (0, 0, head + .240, .114, .100), (0, 0, head + .31, .05, .05)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.118, -.010, head + .118), (.118, .010, head + .118), (.118, 0, head + .160)], [(.143, -.003, head + .119), (.143, .003, head + .119), (.137, 0, head + .128)]]), m["skin"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(31 * sd)
        p = Vector((.010 + .117 * math.cos(a), .101 * math.sin(a), head + .150))
        fg.put(f"eye{sd}", im.ellipsoid((0, 0, 0), (.008, .014, .018), 14, 8), m["eye"], arm, "head", Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z"))
    fg.put("hair", im.ellipsoid((-.022, 0, head + .185), (.128, .122, .130), 28, 16), m["hair"], arm, "head")
    for x, y, r in ((-.110, -.06, .038), (-.120, .02, .040), (-.095, .08, .036), (-.040, -.112, .034), (.030, -.108, .028), (.100, -.055, .026), (.110, .040, .026)):
        p, d = Vector((x, y, head + .150)), Vector((x * .22, y * .1, -.125 if x < .05 else -.070))
        fg.put("strand", im.sweep([p - d * .3, p, p + d * .5, p + d], [r, r, r * .7, .003], 10), m["hair"], arm, "head")
    # the hat: a wide flat cone, tied with a red ribbon
    brim, top = head + .185, head + .430
    fg.put("hat", im.lathe([(0, .245), (.030, .238), (.17, .135), (.30, .050), (.415, -.012), (.412, -.026), (.30, .022), (.15, .085), (0, .100)], 48), m["straw"], arm, "head",
           Matrix.Translation((-.010, 0, brim)) @ Matrix.Rotation(math.radians(5), 4, "Y"))
    fg.put("ribbon", im.lathe([(0, .030), (.050, .026), (.070, -.004), (.058, -.030), (0, -.03)], 26), m["red"], arm, "head", Matrix.Translation((-.006, 0, top - .012)))
    # the bow, one flat piece bent as an archer would draw it from the side
    curve = [(x, -z) for x, z in reversed(LIMB[1:])] + LIMB
    left, right = [], []
    for i, (x, z) in enumerate(curve):
        (x0, z0), (x1, z1) = curve[max(i - 1, 0)], curve[min(i + 1, len(curve) - 1)]
        n = math.hypot(x1 - x0, z1 - z0)
        w = .012 + .020 * (1 - (abs(i - len(LIMB) + 1) / (len(LIMB) - 1)) ** 1.6)
        left.append((x - (z1 - z0) / n * w, z + (x1 - x0) / n * w))
        right.append((x + (z1 - z0) / n * w, z - (x1 - x0) / n * w))
    o = rest["weapon"].translation
    k = len(curve)
    v = [(o.x + x, o.y + s * .016, o.z + z) for s in (-1, 1) for x, z in left + right]
    faces = []
    for i in range(k - 1):
        faces += [(i, i + 1, k + i + 1, k + i), (2 * k + i, 3 * k + i, 3 * k + i + 1, 2 * k + i + 1), (i, 2 * k + i, 2 * k + i + 1, i + 1), (k + i, k + i + 1, 3 * k + i + 1, 3 * k + i)]
    ob = im.mesh_object("bow", v, faces, m["bow"], smooth=False)
    rig.bind(ob, arm, "weapon")
    add = fg.flat_parts(arm, rest)
    add("bowgrip", [(-.034, -.10), (.040, -.10), (.034, 0), (.040, .10), (-.026, .10), (-.034, 0)], m["grip"], .024)
    return arm, rest, parent, D
