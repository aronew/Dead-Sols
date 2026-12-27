"""Socket Thug: a big street fighter whose right arm is a machine: a shoulder joint, an amber piston, cream plates and a fist as large as his
chest. The flesh is a rough model that gets drawn over; the steel arm is exact and goes into the finished drawing as it is (`steel` in
art/redraw/thug.json), so it has the same size in every drawing.

Lengths are cells. What his poses know besides the usual (rig.DEFAULT), in degrees if nothing else is said:
  ext   how far the piston has shot out, in cells: the upper arm gets longer by it
  sb su the steel shoulder pulled back and up, in cells
  fr fw the steel fist turned round the arm, and bent at the wrist
  jb jc the back of the jacket swings back, and its lower half once more; jn jf the same for its near and its far front
  hb    the hair swings back
  bt    the loose end of the belt swings back
  cr cw the open left hand turned round the arm, and bent at the wrist
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

UP, LAT, DOWN = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, 0, -1))
MORE = dict(ext=0.0, js=0.0, sb=0.0, su=0.0, fr=0.0, fw=0.0, jb=0.0, jc=0.0, jn=0.0, jf=0.0, hb=0.0, bt=0.0, cr=0.0, cw=0.0)
SH_UP = 0.34
OUT = 0.52                                             # the steel shoulder stands this far out from the middle of the chest
HEM = 0.10                                             # the jacket hangs free below this height of the chest


def _slide(P, D, T):
    """The piston: solves the steel arm once more with a longer upper arm. The bone lies at the elbow and looks back at the shoulder.
    Whichever way he turns, the arm keeps its flat side to the viewer: that is how it was designed, and how it stays easy to read."""
    sh = T["joint"].translation.copy()
    mid = T["chest"] @ Vector((0, D["sh_up"], 0))
    want = mid + Vector((P["nhx"], P["nhy"], P["nhz"])) * D["scale"]
    el = math.radians(P["nel"])
    e, w = rig.ik(sh, want, D["uarmN"] + P.get("ext", 0.0), D["farmN"], Vector((math.cos(el), -0.45, math.sin(el))))
    T["uarmN"], T["farmN"], T["handN"] = rig.frame(sh, e - sh, LAT), rig.frame(e, w - e, LAT), rig.frame(w, w - e, LAT)
    T["weapon"] = rig.frame(w, w - e, LAT)
    return rig.frame(e, sh - e, LAT)


def _joint(P, D, T):
    c = T["chest"]
    return rig.frame(c @ Vector((-OUT, D["sh_up"] + P.get("su", 0.0), -P.get("sb", 0.0))), c.col[1].xyz, LAT)


def _stump(P, D, T):
    """What is left of his own shoulder: from the chest to the joint."""
    c = T["chest"]
    p = c @ Vector((-.26, D["sh_up"] - .01, 0))
    return rig.frame(p, T["joint"].translation - p, c.col[1].xyz)


def _hand(tag, roll, bend):
    def place(P, D, T):
        return T["hand" + tag] @ (Matrix.Rotation(math.radians(P.get(roll, 0)), 4, "Y") @ Matrix.Rotation(math.radians(P.get(bend, 0)), 4, "X"))
    return place


def _hem(x, y, *turns):
    """Cloth that hangs from the chest and swings back: every angle one more fold below the last. `js`: wind pulls it longer."""
    def place(P, D, T):
        m = T["chest"] @ Vector((y, HEM, x))
        d, back = -(T["chest"].col[1].xyz), T["chest"].col[0].xyz
        long = P.get("js", 0)
        for k, t in enumerate(turns):
            if k:
                m = m + d * (0.13 + long)
            d = Matrix.Rotation(math.radians(P.get(t, 0)), 3, back) @ d
        m = m + d * long
        return rig.frame(m, d, back)
    return place


def _hair(P, D, T):
    h = T["head"]
    return rig.frame(h @ Vector((0, 0.24, 0)), Matrix.Rotation(math.radians(-P.get("hb", 0)), 3, h.col[0].xyz) @ h.col[1].xyz, h.col[0].xyz)


def _belt(P, D, T):
    h = T["hips"]
    d = Matrix.Rotation(math.radians(P.get("bt", 0)), 3, h.col[0].xyz) @ DOWN
    return rig.frame(h @ Vector((-0.10, 0.17, 0.235)), d, h.col[0].xyz)


BACK, NEAR, FAR = (-0.20, 0.0), (0.05, -0.27), (0.05, 0.27)
MORES = dict(joint=_joint, stump=_stump, slide=_slide, fist=_hand("N", "fr", "fw"), claw=_hand("F", "cr", "cw"), hemB=_hem(*BACK, "jb"), hemC=_hem(*BACK, "jb", "jc"), hemN=_hem(*NEAR, "jn"), hemF=_hem(*FAR, "jf"),
             hair=_hair, belt=_belt)
_still = {**rig.DEFAULT, **MORE}
LAY = {k: (lambda T, f=f: f(_still, None, T)) for k, f in MORES.items() if k not in ("slide", "joint", "stump")}
LAY["slide"] = lambda T: rig.frame(T["farmN"].translation, UP, LAT)
LAY["stump"] = lambda T: rig.frame(T["chest"] @ Vector((-.26, SH_UP - .01, 0)), Vector((0, -1, 0)), UP)
LAY["joint"] = lambda T: rig.frame(T["uarmN"].translation, UP, LAT)

D = fg.body(dict(spine0=0.15, spine=0.20, chest=0.40, neck=0.10, head=0.42, sh_w=0.30, sh_up=SH_UP, uarm=0.36, farm=0.33, uarmN=0.40, farmN=0.36, hand=0.10, hip_w=0.14,
                 thigh=0.575, shin=0.555, foot=0.30, blade=0.45, apart=(), exact=(), more=MORES, lay=LAY,
                 points=dict(elbow=("farmN", 0.0, 0.0, 0.0), rod=("uarmN", 0.0, 0.20, 0.0), vent=("farmN", 0.0, 0.05, 0.16), fist=("fist", 0.0, 0.20, 0.0))), 1.28, 1.0)
D["ankle"] = 0.125

C = dict(jacket=("#8C4740", "#46262A"), skin=("#CB9270", "#7E5444"), hair=("#503C47", "#271F25"), shirt=("#CFB094", "#8E7462"), cloth=("#544649", "#292225"), boot=("#54474A", "#292326"),
         glove=("#4E4246", "#282226"), strap=("#A8866E", "#6C5446"), eye=("#17130F", "#17130F"), white=("#EFE6D8", "#EFE6D8"),
         cream=("#DBBDA1", "#8F7463"), hole=("#A3806A", "#6B5245"), dark=("#4A3E43", "#231E22"), amber=("#EFA040", "#A9713A"))
STEEL = ("cream", "hole", "dark", "amber")             # the materials of the exact arm


# ------------------------------------------------------------------ the arm

def block(c, s, r=0.03, taper=(0, 0), skew=0.0, n=3):
    """A plate with rounded edges and flat faces. taper: how much narrower its lower end is along x and y, as a part of its size.
    skew: how far its lower end is moved along x."""
    bm = bmesh.new()
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz in (-1, 1):
                k = (1 - sz) / 2
                m = Vector((sx * (s[0] / 2 * (1 - taper[0] * k) - r) + skew * k, sy * (s[1] / 2 * (1 - taper[1] * k) - r), sz * (s[2] / 2 - r)))
                for i in range(n + 1):
                    for j in range(n + 1):
                        a, b = math.pi / 2 * i / n, math.pi / 2 * j / n
                        bm.verts.new(m + r * Vector((sx * math.cos(a) * math.cos(b), sy * math.cos(a) * math.sin(b), sz * math.sin(a))))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    out = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in set(out["geom_interior"] + out["geom_unused"]) if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    v, f = [tuple(q.co + Vector(c)) for q in bm.verts], [tuple(q.index for q in p.verts) for p in bm.faces]
    bm.free()
    return v, f


def steel_arm(arm, plate, y, sh, ez, wz):
    """Hangs straight down from the shoulder: the thumb in front, the back of the hand towards the viewer. plate(name): a cream material that
    gets ink lines of its own."""
    m = {k: im.ink_material("t_" + k, *C[k], part="t_" + k) for k in ("hole", "dark", "amber")}
    P = lambda name, geo, mat, bone, turn=None, smooth=False: fg.put(name, geo, mat, arm, bone, turn, smooth)
    Y = lambda y0, y1, x, z, r, n=36: im.cylinder((x, y0, z), (x, y1, z), r, r, n)
    # the joint: a cream collar that sits in the torn sleeve, a dark housing, a cream disc with a hole
    P("collar", Y(-.445, -.29, 0, sh - .01, .148), plate("collar"), "stump", smooth=True)
    P("housing", Y(y - .10, y + .02, 0, sh, .160), m["dark"], "uarmN", smooth=True)
    P("disc", Y(y - .135, y - .09, 0, sh, .128), plate("disc"), "uarmN", smooth=True)
    P("bore", Y(y - .142, y - .12, 0, sh, .058, 28), m["hole"], "uarmN", smooth=True)
    # the upper arm: two dark rails with the amber rod between them. A second piece hangs on the elbow and slides over the first
    for k, (z0, z1, bone) in enumerate(((sh - .06, ez - .03, "uarmN"), (ez + .26, ez - .06, "slide"))):
        P(f"rail{k}", block((0, y + .01, (z0 + z1) / 2), (.200 - .016 * k, .170 - .016 * k, z0 - z1), .03), m["dark"], bone)
        P(f"rod{k}", im.cylinder((0, y - .085, z0 - (.09 if k == 0 else 0)), (0, y - .085, z1), .044 - .008 * k, .044 - .008 * k, 20), m["amber"], bone, smooth=True)
    # the lower arm: a small cuff that the rod runs into, a big guard over the elbow, a dark gap
    P("cuff", block((.020, y - .02, ez - .005), (.235, .270, .150), .035), plate("cuff"), "farmN")
    P("guard", block((-.045, y, ez - .125), (.330, .340, .290), .060, (.10, .06), .025), plate("guard"), "farmN")
    P("gap", im.cylinder((0, y, ez - .20), (0, y, wz - .10), .120, .120, 24), m["dark"], "farmN", smooth=True)
    P("inner", block((.115, y - .02, ez - .170), (.120, .270, .180), .030, (.0, .1)), plate("inner"), "farmN")
    # the fist, on a bone of its own
    P("wrist", block((-.018, y, wz - .015), (.395, .370, .165), .055, (-.06, -.04)), plate("wrist"), "fist")
    P("thumbroot", block((.165, y - .05, wz - .055), (.120, .200, .120), .035), plate("thumbroot"), "fist")
    P("palm", block((0, y + .03, wz - .255), (.400, .270, .330), .05), m["dark"], "fist")
    P("back", block((-.022, y - .035, wz - .175), (.455, .370, .190), .050, (-.03, .05)), plate("back"), "fist")
    for i in range(4):                                  # from the little finger to the index finger, each a little longer than the last
        x, long = -.186 + .118 * i, (.150, .165, .175, .170)[i]
        P(f"finger{i}", block((x, y - .085, wz - .275 - long / 2), (.110, .230, long), .026, (.05, .0)), plate(f"finger{i}"), "fist",
          fg.turn(x=-16, at=(x, y - .085, wz - .275)))
        P(f"tip{i}", block((x, y - .035, wz - .262 - long), (.106, .130, .200), .026), plate(f"tip{i}"), "fist", fg.turn(x=50, at=(x, y - .035, wz - .262 - long)))
    P("thumb0", block((.232, y - .055, wz - .195), (.120, .190, .170), .034), plate("thumb0"), "fist", fg.turn(y=-14, at=(.22, y, wz - .19)))
    P("thumb1", block((.248, y - .060, wz - .335), (.105, .175, .175), .034, (.18, .1)), plate("thumb1"), "fist", fg.turn(y=10, at=(.24, y, wz - .30)))


# ------------------------------------------------------------------ the flesh

def _jacket_weights(top):
    """The chest carries it down to `top`; below that every side hangs on its own bone, the back on two."""
    def weights(ob):
        w = {k: [] for k in ("chest", "hemB", "hemC", "hemN", "hemF")}
        ease = lambda u: (lambda t: t * t * (3 - 2 * t))(min(max(u, 0), 1))
        for v in ob.data.vertices:
            low = ease((top + .05 - v.co.z) / .14)
            deep = ease((top - .10 - v.co.z) / .12)
            a = math.degrees(math.atan2(v.co.y, v.co.x)) % 360                       # 180 is the back, 270 towards the viewer
            near, far = ease((a - 215) / 45), ease((145 - a) / 45)
            back = max(1 - near - far, 0)
            w["chest"].append(1 - low); w["hemB"].append(low * back * (1 - deep)); w["hemC"].append(low * back * deep)
            w["hemN"].append(low * near); w["hemF"].append(low * far)
        return w
    return weights


def build():
    m = fg.colours("t_", {k: v for k, v in C.items() if k not in STEEL}, far=("jacket", "skin", "cloth", "boot"))
    for k, like in dict(collar="jacket", yoke="jacket", stand="jacket", patch="strap", patch2="strap", tail="strap", spike="hair", ear="skin", nose="skin", fingers="skin").items():
        m[k] = im.ink_material("t_" + k, *C[like], part="t_" + k)
    arm, rest, parent = rig.build_armature("ThugRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    steel_arm(arm, lambda name: im.ink_material("t_cream_" + name, *C["cream"], part="t_cream_" + name, crease=False), -D["sh_w"] - .01, sh, q["eN"], q["wN"])
    # legs: wide trousers, tied above the ankle, heavy boots
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .70, hz + .10, .165, .115), (0, y * .95, hz - .08, .235, .165), (0, y * 1.08, hz - .30, .245, .185), (.01, y * 1.1, kz + .06, .250, .190),
                                                      (.01, y * 1.1, kz - .10, .260, .200), (-.01, y * 1.1, kz - .25, .265, .200), (-.01, y * 1.06, kz - .355, .190, .160), (0, y, az + .165, .080, .076)],
                [("thigh" + tag, kz), ("shin" + tag, -9)], .12, 34)
        fg.limb("ankle" + tag, m["skin" + F], arm, [(0, y, az + .24, .062, .060), (0, y, az + .10, .056, .054)], [("shin" + tag, -9)])
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .165, .090, .084), (0, y, az + .155, .124, .110), (0, y, az + .06, .122, .108), (0, y, az - .02, .112, .100)], [("shin" + tag, az + .02), ("foot" + tag, -9)], .05)
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, 0.48, 0.165, 0.112)
    fg.put("seat", fg.lump((0, 0, hz - .02), (.390, .440, .320), .8), m["cloth"], arm, "hips")
    fg.put("patch2", fg.lump((-.02, -D["hip_w"] * 1.05 - .180, hz - .30), (.200, .030, .230), .25), m["patch2"], arm, "thighN")
    fg.shell("belt", m["cloth"], arm, "hips", 0, 360, [(hz + .160, .160, .205), (hz + .075, .175, .222)], n=40, thick=.02)
    b = rest["belt"]
    fg.put("tail", im.prism([(b.translation.x + x, b.translation.z + z) for x, z in ((-.034, .05), (.034, .05), (.046, -.36), (-.040, -.33))], b.translation.y - .012, b.translation.y + .012), m["tail"], arm, "belt", smooth=False)
    # vest and jacket
    fg.limb("shirt", m["shirt"], arm, [(0, 0, hz + .08, .140, .185), (0, 0, chest - .02, .150, .195), (.01, 0, chest + .16, .175, .215), (.01, 0, sh - .02, .150, .180), (0, 0, neck - .02, .085, .10)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .08, 40)
    top = chest + HEM
    ob = fg.shell("jacket", m["jacket"], arm, _jacket_weights(top), 26, 334,
                  [(neck + .015, .095, .125), (sh + .060, .155, .250), (sh - .02, .205, .310), (sh - .12, .230, .315), (top + .06, .232, .300), (top - .04, .230, .288), (top - .13, .238, .290), (chest - .13, .255, .300), (chest - .21, .270, .310)],
                  n=44, thick=.018)
    fg.put("patch", fg.lump((0, 0, 0), (.095, .030, .160), .25), m["patch"], arm, "chest", Matrix.Translation((.120, -.285, sh - .115)) @ Matrix.Rotation(math.radians(22), 4, "Z"))
    fg.shell("stand", m["stand"], arm, lambda ob: rig.chain_weights(ob, [("neck", neck - .02), ("chest", 0)], .04), 30, 330, [(neck + .135, .190, .195), (neck + .060, .145, .155), (neck - .055, .135, .185)], n=32, thick=.018)
    # the right sleeve is torn off; its mouth stands round the stump
    n, rings = 40, []
    for y0, rr, dz, dx in ((-.08, .13, -.05, 0), (-.18, .185, -.035, 0), (-.27, .200, -.02, 0), (-.345, .196, -.012, 0), (-.35, .180, -.012, 0), (-.30, .165, -.012, 0)):
        rings.append([(dx + rr * math.cos(t), y0 - (.022 * math.cos(5 * t + 1) if y0 < -.32 else 0), sh + dz + rr * math.sin(t)) for t in (math.tau * j / n for j in range(n))])
    ob = im.mesh_object("yokeN", *im.loft(rings, cap=False), m["yoke"])
    near = [min(max((-.12 - v.co.y) / .14, 0), 1) for v in ob.data.vertices]
    rig.bind(ob, arm, dict(stump=near, chest=[1 - u for u in near]))
    # the left arm: sleeve rolled to the elbow, half a glove, a hand like a claw
    y, ez, wz = D["sh_w"], q["eF"], q["wF"]
    fg.limb("sleeveF", m["jacketF"], arm, [(0, y * .72, sh + .06, .100, .080), (0, y, sh, .142, .125), (0, y, sh - .15, .132, .122), (-.004, y, ez + .10, .128, .120), (0, y, ez + .01, .122, .115), (0, y, ez - .05, .118, .112)],
            [("uarmF", ez), ("farmF", -9)], .06)
    fg.limb("forearmF", m["skinF"], arm, [(0, y, ez + .04, .068, .066), (0, y, ez - .12, .076, .070), (0, y, wz + .02, .050, .046)], [("farmF", -9)])
    fg.limb("gloveF", m["glove"], arm, [(0, y, wz + .055, .058, .054), (0, y, wz + .045, .068, .062), (0, y, wz - .02, .062, .058)], [("farmF", -9)])
    fg.put("palmF", fg.lump((.0, y, wz - .075), (.150, .085, .150), .6), m["glove"], arm, "claw")
    for i in range(4):
        x, k = -.055 + .037 * i, (.85, 1, 1.05, .95)[i]
        w = Vector((x, y - .012, wz - .135))
        pts = [w, w + Vector((x * .8, -.030, -.075)) * k, w + Vector((x * 1.5, -.095, -.125)) * k, w + Vector((x * 1.4, -.155, -.105)) * k]
        fg.put(f"finger{i}F", im.sweep(pts, [.026, .028, .025, .019], 10), m["fingers"], arm, "claw")
    w = Vector((.070, y - .015, wz - .055))
    fg.put("thumbF", im.sweep([w, w + Vector((.050, -.040, -.025)), w + Vector((.070, -.085, -.050))], [.030, .027, .018], 10), m["fingers"], arm, "claw")
    # head
    h = head
    fg.limb("neckskin", m["skin"], arm, [(-.01, 0, h - .20, .085, .090), (.0, 0, h - .06, .074, .078), (.012, 0, h + .06, .070, .074)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.112, 0, h - .012, .024, .030), (.094, 0, h + .006, .058, .056), (.062, 0, h + .050, .098, .086), (.034, 0, h + .110, .130, .108), (.018, 0, h + .180, .140, .118),
                                     (.0, 0, h + .270, .142, .120), (0, 0, h + .37, .07, .06)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.150, -.015, h + .118), (.150, .015, h + .118), (.148, 0, h + .195)], [(.188, -.004, h + .120), (.188, .004, h + .120), (.172, 0, h + .150)]]), m["nose"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(33 * sd)
        p = Vector((.018 + .141 * math.cos(a), .120 * math.sin(a), h + .178))
        t = Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z")
        fg.put(f"white{sd}", im.ellipsoid((0, 0, 0), (.007, .034, .024), 16, 8), m["white"], arm, "head", t)
        fg.put(f"eye{sd}", im.ellipsoid((.006, -.008 * sd, .001), (.007, .012, .020), 14, 8), m["eye"], arm, "head", t)
        fg.put(f"brow{sd}", im.ellipsoid((0, 0, 0), (.010, .044, .011), 14, 8), m["eye"], arm, "head", Matrix.Translation(p + Vector((.006, 0, .034))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(24 * sd), 4, "X"))
        fg.put(f"ear{sd}", im.ellipsoid((-.030, .122 * sd, h + .150), (.030, .016, .046), 14, 8), m["ear"], arm, "head")
    a = math.radians(-24)
    fg.put("teeth", im.ellipsoid((0, 0, 0), (.012, .050, .024), 16, 8), m["white"], arm, "head", Matrix.Translation((.052 + .098 * math.cos(a), .088 * math.sin(a), h + .058)) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(-10), 4, "X"))
    fg.put("cap", im.ellipsoid((-.030, 0, h + .265), (.168, .150, .142), 30, 18), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.112, 0, h + .165), (.066, .110, .110), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r, bone="hair"):
        p, d = Vector(p) + Vector((0, 0, h)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .72, r * .36, .003], 10), m["spike"], arm, bone)
    for y in (-.075, 0, .075):
        spike((.055, y, .360), (.070, y * .4, .085), .058)
        spike((-.035, y, .385), (-.012, y * .5, .110), .060)
        spike((-.120, y, .345), (-.095, y * .5, .085), .058)
        spike((-.165, y, .265), (-.125, y * .5, .020), .054)
        spike((-.160, y * .9, .175), (-.105, y * .4, -.050), .046)
        spike((.110, y, .325), (.095, y * .5, .010), .054)
        spike((.130, y * 1.15, .290), (.060, y * .5, -.085), .044, "head")
    spike((-.02, -.125, .260), (.030, -.030, -.100), .036, "head")
    return arm, rest, parent, D


def solve_joint(P):
    """Where the steel shoulder is, seen from the middle of the shoulders: x and z."""
    T = rig.solve(P, D)
    v = T["joint"].translation - T["chest"] @ Vector((0, D["sh_up"], 0))
    return v.x, v.z
