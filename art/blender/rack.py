"""Rackmother: a mountain of a mechanic. Bare arms, dark overalls, a red apron down to her shins, and over her shoulders a rack with two posts.
The two porcelain hands that belong on the posts are NOT here: they are a layer of their own (rackhand.py), moved by the game. The flesh is a rough model that gets
drawn over; prybar and rack are exact and go into the finished drawing as they are (`steel` in art/redraw/rack.json).

Lengths are cells. What her poses know besides the usual (rig.DEFAULT):
  open   1: the far hand is spread, 0: it is a fist
  slip   how far the bar has slid through her hand, towards its claw
  hb     the hair swings back, rb the rack swings back on its straps, bw the bow of the sash swings back (degrees)
  a.., t..  the points the apron and the ends of the sash hang on: worked out by clips_rack.py, never written by hand
"""
import math

from mathutils import Matrix, Vector

import figure as fg
import inkmat as im
import rig

UP, LAT, DOWN = Vector((0, 0, 1)), Vector((0, 1, 0)), Vector((0, 0, -1))
MORE = dict(open=0.0, slip=0.0, hb=0.0, rb=0.0, rr=0.0, bw=0.0, cr=0.0, cw=0.0)
HIP, SH_UP = 1.56, 0.42
POST, BACK, TOP = 0.45, 0.31, 0.78                       # a post: so far out from the middle, so far behind it, its top so high over the lower end of the chest
SMALL = .87                                              # her head was built larger: all of it times this
AWAY = Matrix.Translation((40, 0, 0))

# ------------------------------------------------------------------ what hangs: points at rest
COLS, ROWS = [-66, -33, 0, 33, 66], 6                    # the apron: angles round the hips (0 forward, -90 at the viewer), points from the waist to the hem
HEM = [1.25, 1.31, 1.34, 1.31, 1.25]
TAILS, KNOTS = [(-26, .62), (-6, .80)], 4                # the two ends of the sash: angle, length
WAIST = (.275, .335, .27)


def strand(k):
    a, long = COLS[k], HEM[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    top = Vector((WAIST[0] * c, WAIST[1] * s, HIP + WAIST[2]))
    out = Vector((c * .10, s * .12, -1)).normalized()
    return [top + out * long * i / (ROWS - 1) for i in range(ROWS)]


def tail(k):
    a, long = TAILS[k]
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    top = Vector(((WAIST[0] + .07) * c, (WAIST[1] + .07) * s, HIP + WAIST[2] + .02))
    out = Vector((c * .12, s * .16, -1)).normalized()
    return [top + out * long * i / (KNOTS - 1) for i in range(KNOTS)]


LOOSE = {**{f"a{k}{i}": p for k in range(len(COLS)) for i, p in enumerate(strand(k))}, **{f"t{k}{i}": p for k in range(len(TAILS)) for i, p in enumerate(tail(k))}}


# ------------------------------------------------------------------ bones besides the body
def _moved(name, rest):
    def place(P, D, T):
        at = Vector((P[name + "x"], P[name + "y"], P[name + "z"])) if name + "x" in P else rest
        return Matrix.Translation(at - rest) @ REST[name]
    return place


def _bar(P, D, T):
    return T["weapon"] @ Matrix.Translation((0, P.get("slip", 0), 0))


def _hand(on):
    def place(P, D, T):
        m = T["handF"] @ Matrix.Rotation(math.radians(P.get("cr", 0)), 4, "Y") @ Matrix.Rotation(math.radians(P.get("cw", 0)), 4, "X")
        return m if (P.get("open", 0) > .5) == on else AWAY @ m
    return place


def _rack(P, D, T):
    c = T["chest"]
    return c @ Matrix.Translation((0, SH_UP, -.16)) @ Matrix.Rotation(math.radians(-P.get("rb", 0)), 4, "X") @ Matrix.Rotation(math.radians(P.get("rr", 0)), 4, "Z")


def _hair(P, D, T):
    h = T["head"]
    return rig.frame(h @ Vector((0, .235, 0)), Matrix.Rotation(math.radians(-P.get("hb", 0)), 3, h.col[0].xyz) @ h.col[1].xyz, h.col[0].xyz)


def _bow(P, D, T):
    h = T["hips"]
    return rig.frame(h @ Vector((-.11, WAIST[2] + .02, WAIST[0] + .06)), Matrix.Rotation(math.radians(P.get("bw", 0)), 3, h.col[0].xyz) @ DOWN, h.col[0].xyz)


D = dict(rig.BASE_DIMS, hip=HIP, scale=1.0, ankle=.13, tails=(), spine0=.15, spine=.24, chest=.46, neck=.155, head=.37, sh_w=.415, sh_up=SH_UP, uarm=.46, farm=.42, hand=.13,
         hip_w=.175, thigh=.73, shin=.68, foot=.36, blade=1.26, second=(-.185, 0.0), long=1.14, apart=(), exact=())
D["more"] = dict(bar=_bar, rack=_rack, clawF=_hand(True), fistF=_hand(False), hair=_hair, bow=_bow, **{k: _moved(k, p) for k, p in LOOSE.items()})
_still = {**rig.DEFAULT, **MORE}
D["lay"] = dict(bar=lambda T: _bar(_still, None, T), rack=lambda T: _rack(_still, None, T), clawF=lambda T: T["handF"].copy(), fistF=lambda T: T["handF"].copy(),
                hair=lambda T: _hair(_still, None, T), bow=lambda T: _bow(_still, None, T))
REST = rig.rest_frames(D)
_low = -SH_UP                                            # the rack hangs at the height of the shoulders: heights in it are counted from there
D["points"] = dict(postN=("rack", -POST, TOP + _low, -(BACK - .16)), postF=("rack", POST, TOP + _low, -(BACK - .16)),
                   lampN=("rack", -POST, TOP + _low - .155, .0), lampF=("rack", POST, TOP + _low - .155, .0),
                   claw=("bar", 0.0, 1.20, .15), butt=("bar", 0.0, -.30, 0.0), palmF=("handF", 0.0, .12, 0.0))

C = dict(skin=("#D79D80", "#8A5A4A"), hair=("#9F8684", "#493E3F"), cloth=("#584748", "#2C2829"), top=("#584748", "#2C2829"), apron=("#954C45", "#4E2A2A"), sash=("#954C45", "#4E2A2A"),
         patch=("#B08468", "#7A5B49"), sock=("#937866", "#5E4C42"), boot=("#584748", "#2C2829"), brass=("#98785E", "#5E4A3C"), eye=("#17130F", "#17130F"), white=("#EFE6D8", "#EFE6D8"),
         bar=("#80666A", "#4F3F42"), barside=("#3E3335", "#2A2325"), rust=("#94605C", "#5E3C3A"), post=("#6A5658", "#352C2E"), rail=("#4C3D40", "#2A2325"), lamp=("#E5A02D", "#E5A02D"), rim=("#241E20", "#241E20"))
STEEL = ("bar", "barside", "rust", "post", "rail", "lamp", "rim")


# ------------------------------------------------------------------ the exact things
def crate(c, s, r=.018):
    """A box with small bevels along every edge: flat faces, crisp lines."""
    import bmesh
    import bpy
    bm = bmesh.new()
    for i in range(3):
        k = [0 if j == i else r for j in range(3)]
        for sx in (-1, 1):
            for sy in (-1, 1):
                for sz in (-1, 1):
                    bm.verts.new(Vector(c) + Vector((sx * (s[0] / 2 - k[0]), sy * (s[1] / 2 - k[1]), sz * (s[2] / 2 - k[2]))))
    out = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in set(out["geom_interior"] + out["geom_unused"]) if isinstance(v, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.verts.index_update()
    v, f = [tuple(q.co) for q in bm.verts], [tuple(q.index for q in p.verts) for p in bm.faces]
    bm.free()
    return v, f


BEND, NECK = 30, .90                                     # the claw of the bar is bent down by so much, from here on


def bar_shape():
    """Outlines as (along, up), for a bar that points forward from the hand: the whole, its dark lower side, the rust."""
    t = math.radians(-BEND)
    turn = lambda u, v: (NECK + u * math.cos(t) - v * math.sin(t), u * math.sin(t) + v * math.cos(t))
    whole = [(-.30, -.040), (-.30, .040), (NECK + .01, .056)] + [turn(*p) for p in ((.13, .100), (.36, .118), (.355, .048), (.20, .040), (.165, 0), (.20, -.040), (.355, -.048), (.36, -.118), (.13, -.098))] + [(NECK - .02, -.052)]
    side = [(-.30, -.040), (-.30, -.004), (NECK - .02, -.008)] + [turn(*p) for p in ((.10, -.052), (.36, -.092), (.36, -.118), (.13, -.098))] + [(NECK - .02, -.052)]
    rust = [(.46, .0), (.52, .0475), (NECK + .01, .056), turn(.075, .080), turn(.055, .010), (NECK - .05, .012), (.66, -.002)]
    return whole, side, rust


def steel(m, arm, rest):
    add = fg.flat_parts(arm, rest, "bar")
    whole, side, rust = bar_shape()
    add("bar", whole, m["bar"], .050)
    add("barside", side, m["barside"], .054)
    add("rust", rust, m["rust"], .0525)
    o = rest["bar"].translation
    fg.put("knob", im.loft([[(o.x + x, o.y + r * math.cos(t), o.z + r * math.sin(t)) for t in (math.tau * (k + .5) / 6 for k in range(6))] for x, r in ((-.335, .040), (-.325, .056), (-.262, .056), (-.250, .044))]), m["bar"], arm, "bar", smooth=False)
    # the rack: two posts with a lamp, rails down her back, three bars across. Its top ends are empty sockets
    r0 = rest["rack"].translation
    low = r0.z - SH_UP
    P = lambda name, c, s, mat, r=.018: fg.put(name, crate((c[0], c[1], low + c[2]), s, r), mat, arm, "rack", smooth=False)
    for s, t in ((-1, "N"), (1, "F")):
        y = s * POST
        P("rail" + t, (-BACK - .02, y, .12), (.105, .115, .90), m["rail"])
        P("foot" + t, (-BACK, y, .36), (.200, .215, .20), m["post"], .022)
        P("post" + t, (-BACK, y, .60), (.185, .190, .32), m["post"], .022)
        P("rim" + t, (-BACK + .092, y, .625), (.008, .085, .190), m["rim"], .003)        # its window looks ahead
        P("lamp" + t, (-BACK + .096, y, .625), (.008, .056, .155), m["lamp"], .003)
        top = low + TOP
        fg.put("neck" + t, im.lathe([(0, top - .03), (.078, top - .03), (.078, top - .012), (.060, top), (0, top)], 28, (-BACK, y, 0)), m["rail"], arm, "rack")
    for z, h in ((.44, .085), (.10, .070), (-.24, .070)):
        P(f"cross{z}", (-BACK - .02, 0, z), (.080, 2 * POST, h), m["rail"])


# ------------------------------------------------------------------ cloth
def _across(u):
    """Weights of the columns at u (0..1), smooth from one to the next."""
    n = len(COLS) - 1
    x = min(max(u, 0), 1) * n
    k = min(int(x), n - 1)
    return {k: 1 - (x - k), k + 1: x - k}


def _along(v, n, d=2):
    """Weights of the points of a strand at v: a smooth curve that ends in the last one."""
    knots = [0] * d + [i / (n - d) for i in range(n - d + 1)] + [1] * d
    v = min(max(v, 0), 1 - 1e-9)
    N = [1.0 if knots[i] <= v < knots[i + 1] else 0.0 for i in range(len(knots) - 1)]
    for p in range(1, d + 1):
        N = [((v - knots[i]) / (knots[i + p] - knots[i]) * N[i] if knots[i + p] > knots[i] else 0) + ((knots[i + p + 1] - v) / (knots[i + p + 1] - knots[i + 1]) * N[i + 1] if knots[i + p + 1] > knots[i + 1] else 0) for i in range(len(N) - 1)]
    return N


def sheet(name, mat, arm, rows, nu=16, nv=14, lift=0.0, thick=.016):
    """A piece of the apron. rows: [(v, u0, u1)], from top to bottom: how far down, from which side to which."""
    rest = [strand(k) for k in range(len(COLS))]
    co, w = [], {f"a{k}{i}": [] for k in range(len(COLS)) for i in range(ROWS)}
    for j in range(nv + 1):
        t = j / nv * (len(rows) - 1)
        a, b, q = rows[min(int(t), len(rows) - 2)], rows[min(int(t), len(rows) - 2) + 1], t - min(int(t), len(rows) - 2)
        v, u0, u1 = (a[i] + (b[i] - a[i]) * q for i in range(3))
        N = _along(v, ROWS)
        for i in range(nu + 1):
            X, at = _across(u0 + (u1 - u0) * i / nu), Vector((0, 0, 0))
            for k in range(len(COLS)):
                for r in range(ROWS):
                    x = X.get(k, 0) * N[r]
                    w[f"a{k}{r}"].append(x)
                    at += rest[k][r] * x
            out = Vector((at.x, at.y * .8, 0)).normalized()
            co.append(at + out * lift)
    f = [(j * (nu + 1) + i, (j + 1) * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, j * (nu + 1) + i + 1) for j in range(nv) for i in range(nu)]
    ob = im.mesh_object(name, co, f, mat)
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = thick, 0
    return ob


def ribbon(name, mat, arm, k):
    """An end of the sash: flat, wider at its end."""
    p = tail(k)
    co, w = [], {f"t{k}{i}": [] for i in range(KNOTS)}
    n = 10
    for j in range(n + 1):
        N = _along(j / n, KNOTS)
        at = sum((p[i] * N[i] for i in range(KNOTS)), Vector((0, 0, 0)))
        half = .075 + .060 * j / n
        for s in (-1, 1):
            co.append(at + Vector((.45 * half * s, -.89 * half * s, -.05 * s * (j == n))))
            for i in range(KNOTS):
                w[f"t{k}{i}"].append(N[i])
    ob = im.mesh_object(name, co, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n)], mat)
    rig.bind(ob, arm, w)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = .02, 0
    return ob


# ------------------------------------------------------------------ the flesh
def build():
    m = fg.colours("r_", C, far=("skin", "cloth", "boot", "sock"))
    for k, like in dict(strap="top", bib="top", spike="hair", ear="skin", nose="skin", finger="skin", chest="skin", bowl="sash", knot="sash", end="sash", end2="sash", pocket="apron", lip="skin").items():
        m[k] = im.ink_material("r_" + k, *C[like], part="r_" + k)
    arm, rest, parent = rig.build_armature("RackRig", D)
    q = fg.marks(D)
    hz, chest, sh, neck, head, kz, az = (q[k] for k in ("hz", "chest", "sh", "neck", "head", "kz", "az"))
    trunk = lambda ob: rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .10)
    # legs: trousers like sails, gathered over the shin, short thick socks, heavy boots
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y = sd * D["hip_w"]
        fg.limb("trouser" + tag, m["cloth" + F], arm, [(0, y * .60, hz + .24, .20, .15), (0, y * .70, hz + .12, .25, .19), (0, y * .92, hz - .06, .285, .215), (0, y * 1.08, hz - .34, .285, .225), (.012, y * 1.12, kz + .10, .270, .230),
                                                      (.02, y * 1.12, kz - .08, .275, .240), (.0, y * 1.12, kz - .26, .285, .245), (-.01, y * 1.10, kz - .37, .235, .205), (0, y, az + .235, .100, .096)],
                [("thigh" + tag, kz), ("shin" + tag, -9)], .15, 36)
        fg.limb("sock" + tag, m["sock" + F], arm, [(0, y, az + .32, .098, .094), (0, y, az + .10, .092, .088)], [("shin" + tag, -9)])
        fg.limb("bootleg" + tag, m["boot" + F], arm, [(0, y, az + .185, .100, .096), (0, y, az + .175, .142, .130), (0, y, az + .06, .140, .126), (0, y, az - .02, .128, .114)], [("shin" + tag, az + .03), ("foot" + tag, -9)], .06)
        fg.shoe("boot" + tag, m["boot" + F], arm, "foot" + tag, y, az, D, .55, .185, .128)
    fg.put("seat", fg.lump((-.01, 0, hz - .02), (.50, .60, .40), .8), m["cloth"], arm, "hips")
    # trunk: skin, over it the bib of the overalls with a square neck, straps with buckles
    fg.limb("chest", m["chest"], arm, [(0, 0, hz + .10, .20, .27), (0, 0, chest - .04, .205, .285), (.015, 0, chest + .16, .245, .335), (.01, 0, sh - .05, .235, .360), (-.02, 0, sh + .04, .170, .275), (-.03, 0, neck + .02, .110, .135)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .10, 40)
    fg.limb("bib", m["bib"], arm, [(0, 0, hz + .08, .235, .300), (0, 0, hz + .22, .235, .300), (.0, 0, chest - .02, .240, .312), (.022, 0, chest + .12, .280, .352), (.028, 0, chest + .22, .288, .356), (.02, 0, chest + .285, .268, .350), (.02, 0, chest + .29, .230, .31)],
            [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], .10, 44)
    for s in (-1, 1):
        y = s * .205
        path = [(.255, y * 1.02, chest + .22), (.262, y, chest + .32), (.215, y * .98, sh - .01), (.120, y * .95, sh + .075), (-.02, y * .92, sh + .115), (-.15, y * .90, sh + .055), (-.235, y * .85, sh - .08), (-.262, y * .75, chest + .16)]
        rings = []
        for i, p in enumerate(path):
            p, a, b = Vector(p), Vector(path[max(i - 1, 0)]), Vector(path[min(i + 1, len(path) - 1)])
            n = (b - a).cross(LAT).normalized()
            rings.append([tuple(p + LAT * u * .066 + n * v * .016) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        ob = im.mesh_object(f"strap{s}", *im.loft(rings), m["strap"], smooth=False)
        rig.bind(ob, arm, "chest")
        ring = [[(u * a, v * b) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, b in ((.092, .082), (.060, .050))]
        at = Matrix.Translation((.288, y, chest + .255)) @ Matrix.Rotation(math.radians(6), 4, "Y")
        v = [(x, yy, z) for x in (-.012, .016) for r in ring for yy, z in r]
        f = [(a, (a + 1) % 4, 4 + (a + 1) % 4, 4 + a) for a in range(4)] + [(8 + a, 12 + a, 12 + (a + 1) % 4, 8 + (a + 1) % 4) for a in range(4)] + [(a, 8 + a, 8 + (a + 1) % 4, (a + 1) % 4) for a in range(4)] + [(4 + a, 4 + (a + 1) % 4, 12 + (a + 1) % 4, 12 + a) for a in range(4)]
        fg.put(f"buckle{s}", (v, f), m["brass"], arm, "chest", at, smooth=False)
    # the sash, its bow, the apron
    fg.shell("sash", m["sash"], arm, trunk, 0, 360, [(hz + .385, .248, .315), (hz + .30, .272, .340), (hz + .215, .270, .337)], n=44, thick=.022)
    b = rest["bow"].translation
    fg.put("knot", fg.lump((b.x + .01, b.y, b.z), (.10, .13, .12), .7), m["knot"], arm, "bow")
    for s in (-1, 1):
        w = Vector((b.x, b.y, b.z))
        fg.put(f"loop{s}", im.sweep([w, w + Vector((.015, s * .075, -.05)), w + Vector((.03, s * .150, -.17)), w + Vector((.03, s * .165, -.29))], [.040, .066, .078, .050], 12), m["bowl"], arm, "bow", None)
    for k in range(len(TAILS)):
        ribbon(f"end{k}", m["end" if k else "end2"], arm, k)
    sheet("apron", m["apron"], arm, [(0, .05, .95), (.35, .01, .99), (1, 0, 1)], 24, 18)
    sheet("pocket", m["pocket"], arm, [(.44, .18, .70), (.90, .16, .74)], 20, 16, .030, .010)
    sheet("patch", m["patch"], arm, [(.60, .47, .76), (.87, .48, .79)], 16, 12, .054, .010)
    # arms: a smith's
    for tag, sd, F in (("F", 1, "F"), ("N", -1, "")):
        y, ez, wz = sd * D["sh_w"], q["e" + tag], q["w" + tag]
        fg.limb("arm" + tag, m["skin" + F], arm, [(0, y * .58, sh + .100, .10, .07), (0, y * .92, sh + .055, .165, .135), (.0, y, sh - .05, .188, .165), (.002, y, sh - .17, .170, .150), (.014, y, sh - .29, .158, .140), (.004, y, ez + .06, .126, .118),
                                                 (-.004, y, ez - .03, .130, .122), (.006, y, ez - .13, .138, .126), (.0, y, ez - .26, .108, .100), (0, y, wz + .05, .078, .074), (0, y, wz - .02, .074, .072)],
                [("uarm" + tag, ez), ("farm" + tag, -9)], .09, 34)
    # hands: the near one a fist round the bar; the far one a fist or a spread hand
    for tag, sd in (("N", -1), ("F", 1)):
        y, wz, on = sd * D["sh_w"], q["w" + tag], "hand" + tag if tag == "N" else "fistF"
        fg.put("back" + tag, fg.lump((.004, y - .012, wz - .062), (.190, .135, .170), .65), m["skin" if tag == "N" else "skinF"], arm, on)
        for i in range(4):
            x = -.069 + .046 * i
            fg.put(f"grip{tag}{i}", im.sweep([(x, y - .066, wz - .085), (x, y - .074, wz - .128), (x, y - .030, wz - .158), (x, y + .035, wz - .148)], [.024, .029, .029, .024], 10), m["finger"], arm, on)
        fg.put("gripthumb" + tag, im.sweep([(.070, y - .050, wz - .030), (.108, y - .050, wz - .075), (.092, y - .068, wz - .118)], [.032, .032, .024], 10), m["finger"], arm, on)
    y, wz = D["sh_w"], q["wF"]
    fg.put("palm", fg.lump((.0, y, wz - .088), (.190, .095, .180), .6), m["skinF"], arm, "clawF")
    for i in range(4):
        x, k = -.072 + .048 * i, (.86, 1, 1.04, .94)[i]
        w = Vector((x, y - .012, wz - .165))
        fg.put(f"finger{i}", im.sweep([w, w + Vector((x * .7, -.028, -.090)) * k, w + Vector((x * 1.35, -.095, -.150)) * k, w + Vector((x * 1.4, -.165, -.135)) * k], [.032, .034, .031, .022], 10), m["finger"], arm, "clawF")
    w = Vector((.088, y - .015, wz - .062))
    fg.put("thumb", im.sweep([w, w + Vector((.066, -.040, -.030)), w + Vector((.098, -.095, -.062))], [.038, .034, .023], 10), m["finger"], arm, "clawF")
    # neck and head
    h = head
    fg.limb("neckskin", m["skin"], arm, [(-.05, 0, h - .26, .17, .24), (-.035, 0, h - .13, .130, .155), (-.01, 0, h - .02, .105, .112), (.002, 0, h + .06, .096, .100)], [("neck", -9)])
    fg.limb("face", m["skin"], arm, [(.108, 0, h - .012, .034, .044), (.086, 0, h + .004, .072, .074), (.056, 0, h + .050, .108, .100), (.032, 0, h + .110, .132, .114), (.018, 0, h + .180, .140, .120),
                                     (.0, 0, h + .270, .142, .122), (0, 0, h + .37, .07, .06)], [("head", -9)], n=36)
    fg.put("nose", im.loft([[(.140, -.024, h + .098), (.140, .024, h + .098), (.140, 0, h + .215)], [(.218, -.007, h + .108), (.218, .007, h + .108), (.186, 0, h + .165)]]), m["nose"], arm, "head")
    for sd in (-1, 1):
        a = math.radians(33 * sd)
        p = Vector((.018 + .141 * math.cos(a), .122 * math.sin(a), h + .178))
        t = Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z")
        fg.put(f"eye{sd}", im.ellipsoid((.004, 0, -.006), (.008, .024, .010), 14, 8), m["eye"], arm, "head", t)
        fg.put(f"brow{sd}", im.ellipsoid((0, 0, 0), (.010, .050, .009), 14, 8), m["eye"], arm, "head", Matrix.Translation(p + Vector((.006, 0, .046))) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Rotation(math.radians(20 * sd), 4, "X"))
        fg.put(f"ear{sd}", im.ellipsoid((-.030, .126 * sd, h + .150), (.032, .018, .050), 14, 8), m["ear"], arm, "head")
        fg.put(f"drop{sd}", fg.lump((-.028, .134 * sd, h + .048), (.030, .020, .105), .3), m["brass"], arm, "head")
    a = math.radians(-30)
    fg.put("mouth", im.ellipsoid((0, 0, 0), (.016, .050, .006), 16, 8), m["eye"], arm, "head", Matrix.Translation((.055 + .102 * math.cos(a), .095 * math.sin(a), h + .050)) @ Matrix.Rotation(a, 4, "Z"))
    fg.put("cap", im.ellipsoid((-.030, 0, h + .270), (.176, .160, .150), 30, 18), m["hair"], arm, "head")
    fg.put("nape", im.ellipsoid((-.112, 0, h + .175), (.082, .124, .125), 20, 12), m["hair"], arm, "head")

    def spike(p, d, r, bone="hair"):
        p, d = Vector(p) + Vector((0, 0, h)), Vector(d)
        fg.put("spike", im.sweep([p - d * .3, p, p + d * .45, p + d * .8, p + d], [r * .8, r, r * .74, r * .40, .003], 10), m["spike"], arm, bone)
    for y in (-.085, 0, .085):                           # it falls back from the brow, thick, to the nape
        spike((.050, y, .375), (.045, y * .5, .060), .062)
        spike((-.050, y, .390), (-.060, y * .5, .055), .064)
        spike((-.130, y, .340), (-.115, y * .4, .010), .062)
        spike((-.165, y, .250), (-.125, y * .5, -.045), .060)
        spike((-.165, y, .160), (-.105, y * .5, -.085), .054)
        spike((-.120, y * 1.1, .075), (-.075, y * .3, -.095), .046)
    for y in (-.10, .10):                                # a parted fringe
        spike((.110, y * .5, .355), (.075, y * .75, -.060), .046, "head")
        spike((.118, y * 1.0, .300), (.035, y * .30, -.105), .036, "head")
    spike((-.010, -.128, .285), (-.055, -.012, -.105), .034, "head")
    import bpy
    for ob in bpy.data.objects:                          # a small head on a mountain
        if ob.type == "MESH" and {g.name for g in ob.vertex_groups} <= {"head", "hair"}:
            for v in ob.data.vertices:
                v.co = Vector((v.co.x * SMALL, v.co.y * SMALL, h + (v.co.z - h) * SMALL))
    for ob in bpy.data.objects:                          # and hands to lift engines with
        on = {g.name for g in ob.vertex_groups} if ob.type == "MESH" else set()
        if len(on) == 1 and on <= {"handN", "clawF", "fistF"}:
            y, z = (-D["sh_w"], q["wN"]) if on == {"handN"} else (D["sh_w"], q["wF"])
            for v in ob.data.vertices:
                v.co = Vector((v.co.x * 1.22, y + (v.co.y - y) * 1.15, z + (v.co.z - z) * (1.22 if on == {"clawF"} else 1.10) - (0 if on == {"clawF"} else .004)))
    steel(m, arm, rest)
    return arm, rest, parent, D
