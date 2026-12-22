"""Dusk Zealot: tall, hunched, slow to turn, hits like a door. Plum and bone, crimson only where it glows."""
import math
from mathutils import Matrix, Vector

import inkmat as im
import rig
from hero import ring, tube, resample

TAILS = (("tailB", (-0.12, 0.0, 0.04), (-1.0, 0.0), 1.5),
         ("tailN", (0.04, -0.16, 0.04), (0.35, -1.0), 1.7),
         ("tailF", (0.04, 0.16, 0.04), (0.35, 1.0), 1.7))
D = dict(rig.BASE_DIMS, hip=1.06, spine0=0.13, spine=0.24, chest=0.31, neck=0.09, sh_w=0.24, sh_up=0.23, uarm=0.37,
         farm=0.36, hand=0.08, hip_w=0.11, thigh=0.49, shin=0.47, tail_seg=0.285, blade=1.95, tails=TAILS)

C = dict(robe=("#7A4468", "#4A2750"), robe2=("#5E3258", "#392045"), cowl=("#8E5273", "#573056"), bone=("#F1E3CC", "#B196AE"),
         boneF=("#B79FAE", "#836A88"), brass=("#C99A5B", "#86563F"), brassD=("#9A7247", "#643F38"), iron=("#5A5470", "#363049"),
         dark=("#2A1D38", "#1B1328"), glow=("#FF3B4E", "#FF3B4E"))


def build():
    d = D
    M = lambda k, **kw: im.ink_material("z_" + k, *C[k], part="z_" + k, **kw)
    m = {k: M(k) for k in ("robe", "robe2", "cowl", "bone", "boneF", "brass", "brassD", "iron", "dark")}
    m["glow"] = M("glow", emissive=True, weight=0.6)
    arm, rest, parent = rig.build_armature("ZealotRig", d)
    hz = d["hip"]
    chest = hz + d["spine0"] + d["spine"]
    neck = chest + d["chest"]
    head = neck + d["neck"]
    sh = chest + d["sh_up"]

    for tag, sd, F in (("F", 1, True), ("N", -1, False)):
        y = sd * d["hip_w"]
        kz = hz - 0.02 - d["thigh"]
        az = kz - d["shin"]
        ob = tube("leg" + tag, m["dark"], resample([
            (0, y, hz, 0.11, 0.10), (0, y, kz, 0.085, 0.08), (0, y, az + 0.02, 0.055, 0.052)]))
        rig.bind(ob, arm, rig.chain_weights(ob, [("thigh" + tag, kz), ("shin" + tag, 0)], 0.09))
        secs = []
        for x, zc, hh, ww in ((-0.09, -0.05, 0.03, 0.04), (-0.05, -0.03, 0.06, 0.055), (0.04, -0.04, 0.055, 0.062),
                              (0.15, -0.062, 0.036, 0.058), (0.25, -0.066, 0.026, 0.030)):
            secs.append([(x, y + ww * math.cos(t), az + zc + max(hh * math.sin(t), -0.1 - zc + 0.004))
                         for t in [2 * math.pi * k / 18 for k in range(18)]])
        v, f = im.loft(secs)
        rig.bind(im.mesh_object("shoe" + tag, v, f, m["boneF" if F else "bone"]), arm, "foot" + tag)

    ob = tube("torso", m["robe"], resample([
        (0, 0, hz - 0.05, 0.17, 0.19), (0, 0, hz + 0.10, 0.155, 0.175), (0.02, 0, chest + 0.02, 0.18, 0.21),
        (0.02, 0, chest + 0.16, 0.19, 0.24), (0, 0, sh + 0.02, 0.15, 0.22), (0, 0, neck + 0.03, 0.08, 0.09)]))
    rig.bind(ob, arm, rig.chain_weights(ob, [("chest", chest), ("spine", hz + d["spine0"]), ("hips", 0)], 0.09))
    ob = tube("rope", m["brass"], [(0, 0, hz + 0.09, 0.155, 0.175), (0, 0, hz + 0.085, 0.185, 0.205),
                                    (0, 0, hz + 0.045, 0.185, 0.205), (0, 0, hz + 0.04, 0.155, 0.175)])
    rig.bind(ob, arm, "hips")

    def panel(name, mat, tail, a0, a1, r0, r1, z0, z1, n=15, rows=26, seed=0):
        verts, faces = [], []
        for i in range(rows + 1):
            u = i / rows
            for j in range(n):
                w = j / (n - 1)
                a = math.radians(a0 + (a1 - a0) * w)
                rag = 0.07 * abs(((j + seed) % 4) - 2) / 2 + 0.05 * math.sin(j * 2.4 + seed)
                z = z0 + (z1 + rag - z0) * u
                fold = 1 + 0.05 * u * math.sin(j * 1.9 + seed)
                r = (r0 + (r1 - r0) * u ** 0.85) * fold
                verts.append((r * math.cos(a), r * 1.08 * math.sin(a), z))
        for i in range(rows):
            for j in range(n - 1):
                a = i * n + j
                faces.append((a, a + n, a + n + 1, a + 1))
        ob = im.mesh_object(name, verts, faces, mat)
        ob.data.materials.append(m["dark"])
        s = ob.modifiers.new("Solidify", "SOLIDIFY")
        s.thickness, s.offset, s.material_offset = 0.015, -1, 1
        seg = d["tail_seg"]
        w = rig.chain_weights(ob, [(tail + "0", z0 - seg), (tail + "1", z0 - 2 * seg), (tail + "2", 0)], 0.12)
        hips = []
        for i, v in enumerate(ob.data.vertices):
            k = min(max((v.co.z - (z0 - 0.06)) / 0.06, 0), 1)
            hips.append(k)
            for b in w:
                w[b][i] *= 1 - k
        w["hips"] = hips
        rig.bind(ob, arm, w)
    panel("skirtF", m["robe2"], "tailF", 20, 120, 0.165, 0.34, hz + 0.05, 0.22, seed=1)
    panel("skirtB", m["robe"], "tailB", 108, 252, 0.168, 0.40, hz + 0.05, 0.16, n=21, seed=2)
    panel("skirtN", m["robe"], "tailN", 236, 345, 0.172, 0.36, hz + 0.05, 0.20, n=17, seed=3)

    for tag, sd, F in (("F", 1, True), ("N", -1, False)):
        y = sd * d["sh_w"]
        ez, wz = sh - d["uarm"], sh - d["uarm"] - d["farm"]
        ob = tube("sleeve" + tag, m["robe2" if F else "robe"], resample([
            (0, y * 0.9, sh + 0.05, 0.06, 0.055), (0, y, sh - 0.02, 0.095, 0.088), (0, y, ez + 0.05, 0.080, 0.076),
            (0, y, ez - 0.10, 0.100, 0.094), (0, y, wz + 0.10, 0.150, 0.125)]))
        rig.bind(ob, arm, rig.chain_weights(ob, [("uarm" + tag, ez), ("farm" + tag, 0)], 0.08))
        ob = tube("wrist" + tag, m["boneF" if F else "bone"], [(0, y, wz + 0.18, 0.040, 0.038), (0, y, wz - 0.01, 0.036, 0.034)])
        rig.bind(ob, arm, "farm" + tag)
        v, f = im.ellipsoid((0, y, wz - 0.05), (0.060, 0.056, 0.075), 18, 12)
        rig.bind(im.mesh_object("fist" + tag, v, f, m["boneF" if F else "bone"]), arm, "hand" + tag)

    # Cowl over the shoulders, torn hem
    n = 44
    rings = []
    for z, a, b in ((neck + 0.07, 0.10, 0.11), (neck + 0.01, 0.17, 0.21), (sh + 0.05, 0.225, 0.32), (sh - 0.08, 0.255, 0.375),
                    (sh - 0.20, 0.275, 0.395)):
        last = z == sh - 0.20
        rings.append([(a * math.cos(2 * math.pi * j / n), b * math.sin(2 * math.pi * j / n),
                       z - (0.10 * abs((j % 6) - 3) / 3 if last else 0)) for j in range(n)])
    v, f = im.loft(rings)
    ob = im.mesh_object("cowl", v, f, m["cowl"])
    g = dict(chest=[], uarmN=[], uarmF=[])
    for vv in ob.data.vertices:
        w = 0.6 * min(max((abs(vv.co.y) - 0.16) / 0.2, 0), 1) * min(max((sh + 0.08 - vv.co.z) / 0.2, 0), 1)
        g["uarmN"].append(w if vv.co.y < 0 else 0)
        g["uarmF"].append(w if vv.co.y > 0 else 0)
        g["chest"].append(1 - w)
    rig.bind(ob, arm, g)

    # Hood, sun mask with broken rays
    c = Vector((0.03, 0, head + 0.15))
    v, f = im.ellipsoid(c + Vector((-0.05, 0, 0.0)), (0.19, 0.18, 0.21))
    rig.bind(im.mesh_object("hood", v, f, m["cowl"]), arm, "head")
    face = Matrix.Translation(c + Vector((0.115, 0, 0))) @ Matrix.Rotation(math.radians(-8), 4, "Y")
    rays = []
    N = 14
    for k in range(N):
        a0 = 2 * math.pi * (k - 0.42) / N
        a1 = 2 * math.pi * k / N
        a2 = 2 * math.pi * (k + 0.42) / N
        L = 0.375 if k % 2 == 0 else 0.29
        if k in (4, 11):
            L = 0.235   # snapped off
        rays += [(0.20 * math.sin(a0), 0.20 * math.cos(a0)), (L * math.sin(a1), L * math.cos(a1)),
                 (0.20 * math.sin(a2), 0.20 * math.cos(a2))]
    v, f = im.prism(rays, -0.014, 0.014)
    ob = im.mesh_object("rays", v, f, m["brass"], smooth=False)
    ob.data.transform(face @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    rig.bind(ob, arm, "head")
    v, f = im.lathe([(0.0, 0.085), (0.07, 0.078), (0.135, 0.055), (0.180, 0.018), (0.190, 0.0), (0.0, -0.01)], 40)
    ob = im.mesh_object("mask", v, f, m["bone"])
    ob.data.transform(face @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    rig.bind(ob, arm, "head")
    for sd in (-1, 1):
        v, f = im.ellipsoid((0, 0, 0), (0.014, 0.046, 0.016), 18, 12)
        ob = im.mesh_object("eye", v, f, m["glow"])
        ob.data.transform(face @ Matrix.Translation((0.072, 0.070 * sd, 0.030)) @ Matrix.Rotation(math.radians(20 * sd), 4, "Z")
                          @ Matrix.Rotation(math.radians(20 * sd), 4, "X"))
        rig.bind(ob, arm, "head")
    v, f = im.prism([(-0.008, -0.10), (0.008, -0.10), (0.006, -0.02), (-0.006, -0.02)], -0.004, 0.004)
    ob = im.mesh_object("seam", v, f, m["dark"], smooth=False)
    ob.data.transform(face @ Matrix.Translation((0.078, 0, -0.01)) @ Matrix.Rotation(math.pi / 2, 4, "Z"))
    rig.bind(ob, arm, "head")

    # Noon-axe: pole, sun disc, one great crescent
    o = rest["weapon"].translation

    def add(name, poly, mat, t):
        v, f = im.prism([(o.x + x, o.z + z) for x, z in poly], o.y - t, o.y + t)
        rig.bind(im.mesh_object(name, v, f, mat, smooth=False), arm, "weapon")

    def disc(cx, r, inner=0, k=36):
        o_ = [(cx + r * math.cos(2 * math.pi * i / k), r * math.sin(2 * math.pi * i / k)) for i in range(k)]
        return o_
    add("pole", [(-0.75, -0.022), (1.42, -0.022), (1.42, 0.022), (-0.75, 0.022)], m["dark"], 0.02)
    add("cap", [(-0.80, -0.035), (-0.70, -0.035), (-0.70, 0.035), (-0.80, 0.035)], m["brassD"], 0.03)
    # crescent: outer arc minus shifted inner arc, opening back towards the hand
    out, inn = [], []
    for i in range(29):
        a = math.radians(-128 + 256 * i / 28) - math.pi / 2
        out.append((1.52 + 0.50 * math.cos(a), 0.04 + 0.50 * math.sin(a)))
        inn.append((1.52 + 0.44 * math.cos(a), 0.17 + 0.46 * math.sin(a)))
    add("crescent", out + inn[::-1], m["bone"], 0.018)
    add("sun", disc(1.52, 0.185), m["brass"], 0.035)
    add("core", disc(1.52, 0.095), m["glow"], 0.045)
    add("spike", [(1.68, -0.035), (1.98, 0.0), (1.68, 0.035)], m["bone"], 0.016)
    return arm, rest, parent, d
