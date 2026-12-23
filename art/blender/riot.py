"""Riot Shell: a broad guard behind a tall curved shield, with a square baton. Rough model for posing."""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

K = 1.07


def _shield(P, D, T):
    """The shield stands in front of the far hand. P["sa"]: how far it tips back, P["sy"]: how far it turns its face to the viewer."""
    h = T["handF"].translation
    a, y = math.radians(P.get("sa", 0)), math.radians(P.get("sy", 18))
    up = Vector((-math.sin(a), 0, math.cos(a)))
    return rig.frame(h + Vector((0.09, -0.02, P.get("sz", 0.0))), up, Vector((math.sin(y), math.cos(y), 0)))


D = fg.body(dict(spine0=0.13, spine=0.21, chest=0.36, neck=0.07, head=0.36, sh_w=0.275, sh_up=0.26, uarm=0.34, farm=0.31, hand=0.09, hip_w=0.125,
                 thigh=0.475, shin=0.455, foot=0.25, blade=0.80, apart=("blade", "cap"), exact=("blade", "cap"), more=dict(shield=_shield)), 1.05, K)

C = dict(shell=("#E2CDAF", "#A39179"), suit=("#4C4452", "#2F2A35"), pad=("#75917C", "#4C6556"), red=("#B0493E", "#75302B"), belt=("#4A3D3A", "#2C2424"),
         strap=("#8A5A3C", "#5A3A28"), skin=("#D99B72", "#A06B4C"), visor=("#16181E", "#16181E"), boot=("#403A47", "#26222C"), glove=("#4A414E", "#2C2731"),
         steel=("#DCC9AD", "#97866F"), grip=("#5A5560", "#38343D"))


def build():
    m = fg.colours("r_", C, far=("suit", "boot", "skin", "glove"))
    m["sleeve"] = im.ink_material("r_sleeve", *C["suit"], part="r_sleeve")
    m["peak"] = im.ink_material("r_peak", *C["shell"], part="r_peak")
    m["plate"] = im.ink_material("r_plate", *C["shell"], part="r_plate")
    m["bib"] = im.ink_material("r_bib", *C["shell"], part="r_bib")
    arm, rest, parent = rig.build_armature("RiotRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["suit" + F], arm, [(0, y * .75, hz + .09, .150, .115), (0, y * .95, hz - .08, .185, .150), (0, y * 1.05, kz + .10, .170, .150), (.01, y * 1.05, kz - .06, .165, .148),
                                                     (-.01, y * 1.05, kz - .20, .150, .138), (0, y, az + .16, .085, .082)], [("thigh" + tag, kz), ("shin" + tag, -9)], .11, 32)
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .235, .100, .096), (0, y, az + .22, .112, .106), (0, y, az + .02, .086, .084)], [("shin" + tag, -9)])
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, 0.38, 0.150, 0.088)
        y = sd * D["sh_w"]
        ez, wz = q["e" + tag], q["w" + tag]
        s = m["suitF"] if F else m["sleeve"]
        fg.limb("sleeve" + tag, s, arm, [(0, y * .82, sh + .07, .10, .08), (0, y, sh - .01, .150, .132), (0, y, sh - .16, .148, .134), (-.01, y, ez + .02, .146, .134), (0, y, ez - .10, .142, .132), (0, y, wz + .11, .076, .072)],
                [("uarm" + tag, ez), ("farm" + tag, -9)], .08, 30)
        fg.limb("wristskin" + tag, m["skin" + F], arm, [(0, y, wz + .15, .050, .048), (0, y, wz + .02, .046, .044)], [("farm" + tag, -9)])
        fg.limb("glove" + tag, m["glove" + F], arm, [(0, y, wz + .055, .056, .052), (0, y, wz - .02, .060, .056)], [("farm" + tag, -9)])
        fg.put("hand" + tag, fg.lump((.006, y, wz - .055), (.130, .110, .135), .7), m["glove" + F], arm, "hand" + tag)
    fg.limb("torso", m["suit"], arm, [(0, 0, hz - .02, .180, .215), (0, 0, hz + .10, .172, .205), (.01, 0, chest, .210, .245), (.01, 0, chest + .16, .232, .285), (0, 0, sh + .02, .190, .255), (0, 0, neck + .03, .095, .110)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .09, 40)
    fg.limb("collar", m["sleeve"], arm, [(0, 0, neck - .05, .130, .150), (.01, 0, neck + .05, .115, .125), (.015, 0, neck + .10, .112, .118)], [("neck", neck), ("chest", 0)], .04)
    fg.shell("chestplate", m["bib"], arm, "chest", -78, 78, [(sh - .01, .200, .205), (sh - .10, .250, .285), (chest + .08, .260, .296), (chest + .015, .225, .262)], thick=.04)
    fg.shell("belt", m["belt"], arm, "hips", 0, 360, [(hz + .115, .186, .220), (hz + .045, .194, .228)], n=40, thick=.02)
    fg.put("pouch", fg.lump((-.01, -.268, hz + .035), (.260, .125, .185), .35), m["red"], arm, "hips")
    fg.put("cargo", fg.lump((-.02, -.262, hz - .235), (.180, .06, .190), .35), m["sleeve"], arm, "thighN")
    fg.put("padN", im.ellipsoid((-.005, -.312, sh + .015), (.205, .140, .180), 30, 18), m["pad"], arm, "uarmN")
    # helmet with a short peak, ear plates and a black visor
    fg.put("face", fg.lump((.040, 0, head + .115), (.215, .190, .240), .75), m["skin"], arm, "head")
    fg.put("nose", im.ellipsoid((.160, 0, head + .105), (.022, .016, .026), 12, 8), m["skin"], arm, "head")
    fg.put("helmet", im.lathe([(0, .190), (.080, .180), (.140, .135), (.170, .060), (.176, .0), (.176, -.045), (.0, -.045)], 40), m["shell"], arm, "head",
           Matrix.Translation((.0, 0, head + .225)) @ Matrix.Diagonal((1.10, .98, 1.0, 1)))
    fg.shell("peak", m["peak"], arm, "head", -64, 64, [(head + .215, .185, .165), (head + .180, .255, .175)], thick=.018)
    fg.shell("visor", m["visor"], arm, "head", -72, 72, [(head + .188, .172, .150), (head + .115, .168, .146)], thick=.03)
    for sd in (-1, 1):
        fg.put(f"earplate{sd}", fg.lump((-.050, .165 * sd, head + .110), (.150, .045, .175), .45), m["plate"], arm, "head")
    # shield: a tall slab, bent round the bearer, stiff on a bone of its own
    b = rest["shield"]
    n, k = 14, 26
    rows = []
    for i in range(k + 1):
        u = i / k * 2 - 1                                            # -1 bottom, 1 top
        w = .335 * (1 - abs(u) ** 5 * .42)
        for j in range(n + 1):
            a = (j / n * 2 - 1)
            rows.append(Vector((a * w, u * .84 - .02, .075 * a * a + .030 * u * u)))
    v = [b @ p for p in rows]
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(k) for j in range(n)]
    ob = im.mesh_object("shield", v, f, m["shell"])
    ob.data.materials.append(m["steel"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset, sol.material_offset = .045, 0, 0
    rig.bind(ob, arm, "shield")
    for s in (-1, 1):
        for z in (-.46, .44):
            fg.put(f"clamp{s}{z}", fg.lump((0, 0, 0), (.075, .085, .110), .3), m["grip"], arm, "shield", b @ Matrix.Translation((s * .335, z, .055)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    add = fg.flat_parts(arm, rest)
    add("blade", [(.12, -.042), (.12, .042), (.72, .042), (.72, -.042)], m["steel"], .042)
    add("cap", [(.72, -.046), (.72, .046), (.80, .046), (.80, -.046)], m["grip"], .046)
    fg.put("grip", im.cylinder(rest["weapon"].translation + Vector((-.10, 0, 0)), rest["weapon"].translation + Vector((.13, 0, 0)), .030, .030, 12), m["grip"], arm, "weapon")
    return arm, rest, parent, D
