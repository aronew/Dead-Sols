"""The Gnomon: the last sundial-bearer. Wide dial hat with a gold fin, pale mask,
split coat, and a blade shaped like a clock hand.

Colour rule for the whole game: marigold and gold belong to the hero, crimson belongs
to danger, everything else stays in the teal / indigo / cream family.
"""
import math
from mathutils import Matrix, Vector

import inkmat as im
import rig

D = dict(rig.BASE_DIMS, blade=1.50)

C = dict(
    jacket=("#33407A", "#1C2048"), mantle=("#46579A", "#272E63"),
    trousers=("#2A2550", "#19153A"), trousersF=("#211C41", "#15112F"),
    wrap=("#F0E4CD", "#A698BC"), wrapF=("#A99DB4", "#746A90"),
    boot=("#2B2344", "#191330"), bootF=("#211A37", "#150F29"),
    gold=("#F7BE4B", "#C0713A"), goldF=("#C48A45", "#8E5238"),
    sun=("#FFA92E", "#DB6428"), mask=("#FFF8EA", "#BDB0D2"),
    hood=("#232046", "#15122F"), hat=("#3A4788", "#20244F"),
    skin=("#F0E4CD", "#A698BC"), blade=("#FBF9F0", "#A9BBD2"),
    eye=("#15101F", "#15101F"), sleeveF=("#262C5A", "#171A3C"),
)


def mats(prefix="h_", colors=C):
    m = {}

    def mk(key, part=None, **kw):
        a, b = colors[key.split("|")[0]]
        m[key] = im.ink_material(prefix + key, a, b, part=prefix + (part or key), **kw)
    mk("jacket"); mk("mantle"); mk("trousers"); mk("trousersF"); mk("wrap"); mk("wrapF")
    mk("boot"); mk("bootF"); mk("gold", weight=0.75); mk("goldF", weight=0.75)
    mk("sun"); mk("mask", weight=0.9); mk("hood"); mk("hat"); mk("skin", weight=0.8)
    mk("blade", weight=0.95, bias=-0.2, shadow_len=0.0)
    mk("eye", weight=0.0, emissive=True); mk("sleeveF")
    a, b = colors["trousersF"]
    m["skinF"] = im.ink_material(prefix + "skinF", *colors["wrapF"], part=prefix + "skinF", weight=0.8)
    m["lining"] = im.ink_material(prefix + "lining", *colors["sun"], part=prefix + "lining")
    return m


def ring(cx, cy, z, rx_, ry_, n=28, a0=0.0, a1=2 * math.pi, closed=True):
    m = n if closed else n - 1
    return [(cx + rx_ * math.cos(a0 + (a1 - a0) * j / m), cy + ry_ * math.sin(a0 + (a1 - a0) * j / m), z)
            for j in range(n)]


def tube(name, mat, sections, n=24):
    """sections: [(cx, cy, z, rx, ry)] top to bottom or bottom to top."""
    v, f = im.loft([ring(*s, n=n) for s in sections])
    return im.mesh_object(name, v, f, mat)


def resample(sections, k=5):
    """Smooth a short list of cross-sections into a longer one."""
    out = []
    n = len(sections)
    for i in range(n - 1):
        p0, p1 = sections[max(i - 1, 0)], sections[i]
        p2, p3 = sections[i + 1], sections[min(i + 2, n - 1)]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t
                                    + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    out.append(tuple(sections[-1]))
    return out


def coat_panel(name, arm, mat, trim, lining, tail, a0, a1, r_top, r_bot, z_top, z_bot, tip, d,
               n=13, rows=22, thickness=0.014):
    """Curved cloth strip hanging from the belt, with a trimmed, pointed hem."""
    verts, faces = [], []
    for i in range(rows + 1):
        u = i / rows
        for j in range(n):
            w = j / (n - 1)
            a = a0 + (a1 - a0) * w
            z_end = z_bot + tip(w)
            z = z_top + (z_end - z_top) * u
            r = r_top + (r_bot - r_top) * (u ** 0.8)
            verts.append((r * math.cos(a), r * 1.05 * math.sin(a), z))
    for i in range(rows):
        for j in range(n - 1):
            a = i * n + j
            faces.append((a, a + n, a + n + 1, a + 1))
    ob = im.mesh_object(name, verts, faces, mat)
    for m in (trim, lining):
        ob.data.materials.append(m)
    for p in ob.data.polygons:
        i, j = divmod(p.index, n - 1)
        if i >= rows - 2 or j == 0 or j == n - 2:
            p.material_index = 1
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = thickness
    sol.offset = -1
    sol.material_offset = 2
    seg = d["tail_seg"]
    zs = z_top
    joints = [(f"{tail}0", zs - seg), (f"{tail}1", zs - 2 * seg), (f"{tail}2", 0)]
    w = rig.chain_weights(ob, joints, 0.09)
    hips = []
    for i, v in enumerate(ob.data.vertices):
        k = min(max((v.co.z - (z_top - 0.05)) / 0.05, 0), 1)
        hips.append(k)
        for b in w:
            w[b][i] *= 1 - k
    w["hips"] = hips
    rig.bind(ob, arm, w)
    return ob


def leg(tag, sd, arm, m, d, far=False):
    F = "F" if far else ""
    y = sd * d["hip_w"]
    hz = d["hip"]
    kz = hz - 0.02 - d["thigh"]
    az = kz - d["shin"]
    ob = tube(f"trouser{tag}", m["trousers" + F], resample([
        (0, y * 0.75, hz + 0.05, 0.10, 0.09), (0.0, y, hz - 0.10, 0.112, 0.098), (0.0, y, kz + 0.08, 0.098, 0.088),
        (0.0, y, kz - 0.05, 0.098, 0.088), (0, y, kz - 0.15, 0.090, 0.082), (0, y, kz - 0.215, 0.056, 0.054)]))
    w = rig.chain_weights(ob, [("thigh" + tag, kz), ("shin" + tag, 0)], 0.085)
    rig.bind(ob, arm, w)
    ob = tube(f"wrap{tag}", m["wrap" + F], resample([
        (0, y, kz - 0.18, 0.050, 0.048), (-0.006, y, kz - 0.25, 0.054, 0.050), (0, y, az + 0.09, 0.043, 0.041)]))
    rig.bind(ob, arm, "shin" + tag)
    # Boot: cuff rides the shin, foot rides the foot bone.
    ob = tube(f"cuff{tag}", m["boot" + F], [
        (0, y, az + 0.13, 0.056, 0.054), (0, y, az + 0.10, 0.054, 0.052), (0, y, az - 0.01, 0.050, 0.048)])
    rig.bind(ob, arm, "shin" + tag)
    secs = []
    for x, zc, hh, ww in ((-0.075, -0.045, 0.030, 0.034), (-0.055, -0.030, 0.062, 0.046), (0.0, -0.022, 0.074, 0.052),
                          (0.06, -0.042, 0.054, 0.053), (0.13, -0.058, 0.038, 0.050), (0.19, -0.062, 0.030, 0.040),
                          (0.235, -0.050, 0.018, 0.020)):
        secs.append([(x, y + ww * math.cos(t), az + zc + max(hh * math.sin(t), -0.1 - zc + 0.004))
                     for t in [2 * math.pi * k / 20 for k in range(20)]])
    v, f = im.loft(secs)
    rig.bind(im.mesh_object(f"boot{tag}", v, f, m["boot" + F]), arm, "foot" + tag)


def arm_mesh(tag, sd, arm, m, d, far=False):
    y = sd * d["sh_w"]
    sh = d["hip"] + d["spine0"] + d["spine"] + d["sh_up"]
    ez = sh - d["uarm"]
    wz = ez - d["farm"]
    jac = m["sleeveF"] if far else m["jacket"]
    gold = m["goldF"] if far else m["gold"]
    skin = m["skinF"] if far else m["skin"]
    ob = tube(f"sleeve{tag}", jac, resample([
        (0, y * 0.94, sh + 0.05, 0.050, 0.045), (0, y, sh - 0.02, 0.078, 0.070), (0, y, ez + 0.06, 0.066, 0.062),
        (0, y, ez - 0.05, 0.070, 0.066), (0, y, wz + 0.13, 0.090, 0.082), (0, y, wz + 0.055, 0.112, 0.100)]))
    rig.bind(ob, arm, rig.chain_weights(ob, [("uarm" + tag, ez), ("farm" + tag, 0)], 0.07))
    ob = tube(f"cuffband{tag}", gold, [
        (0, y, wz + 0.075, 0.110, 0.098), (0, y, wz + 0.070, 0.118, 0.106), (0, y, wz + 0.035, 0.121, 0.109),
        (0, y, wz + 0.030, 0.100, 0.090)])
    rig.bind(ob, arm, "farm" + tag)
    ob = tube(f"wrist{tag}", skin, [(0, y, wz + 0.10, 0.038, 0.036), (0, y, wz - 0.01, 0.036, 0.034)])
    rig.bind(ob, arm, "farm" + tag)
    v, f = im.ellipsoid((0, y, wz - 0.045), (0.052, 0.048, 0.062), 20, 12)
    rig.bind(im.mesh_object(f"fist{tag}", v, f, skin), arm, "hand" + tag)


def mantle_weights(ob, sh):
    """Chest-bound cape whose sides lift with the upper arms."""
    g = dict(chest=[], uarmN=[], uarmF=[])
    for v in ob.data.vertices:
        side = min(max((abs(v.co.y) - 0.13) / 0.17, 0), 1)
        low = min(max((sh + 0.05 - v.co.z) / 0.16, 0), 1)
        w = 0.72 * side * low
        g["uarmN"].append(w if v.co.y < 0 else 0.0)
        g["uarmF"].append(w if v.co.y > 0 else 0.0)
        g["chest"].append(1 - w)
    return g


def sword(arm, m, rest):
    """Clock-hand blade: long taper, open ring, leaf tip. Modelled along +x at the hand."""
    o = rest["weapon"].translation
    th = 0.012

    def add(name, poly, mat, t=th):
        v, f = im.prism([(o.x + x, o.z + z) for x, z in poly], o.y - t, o.y + t)
        rig.bind(im.mesh_object(name, v, f, mat, smooth=False), arm, "weapon")

    def add_ring(name, cx, r_out, r_in, mat, t=th, n=40):
        rings = []
        for k in range(n + 1):
            a = 2 * math.pi * k / n
            c, s = math.cos(a), math.sin(a)
            rings.append([(o.x + cx + r_out * c, o.y - t, o.z + r_out * s), (o.x + cx + r_out * c, o.y + t, o.z + r_out * s),
                          (o.x + cx + r_in * c, o.y + t, o.z + r_in * s), (o.x + cx + r_in * c, o.y - t, o.z + r_in * s)])
        v, f = im.loft(rings, cap=False)
        rig.bind(im.mesh_object(name, v, f, mat, smooth=False), arm, "weapon")

    bl = m["blade"]
    add("blade_a", [(0.10, -0.026), (0.55, -0.034), (0.99, -0.024), (0.99, 0.022), (0.55, 0.026), (0.10, 0.022)], bl)
    add_ring("blade_ring", 1.055, 0.098, 0.056, bl)
    add("blade_b", [(1.13, -0.030), (1.22, -0.050), (1.32, -0.036), (1.50, 0.004), (1.32, 0.030), (1.22, 0.040),
                    (1.13, 0.026)], bl)
    # Crescent guard opening towards the tip.
    out, inn = [], []
    for k in range(15):
        a = math.radians(-118 + 236 * k / 14) + math.pi
        out.append((0.150 + 0.105 * math.cos(a), 0.105 * math.sin(a) * 1.18))
        inn.append((0.185 + 0.092 * math.cos(a), 0.092 * math.sin(a) * 1.10))
    add("guard", out + inn[::-1], m["gold"], 0.022)
    add("grip", [(-0.20, -0.017), (0.06, -0.019), (0.06, 0.019), (-0.20, 0.017)], m["hood"], 0.016)
    add_ring("pommel", -0.235, 0.040, 0.016, m["gold"], 0.016, 20)


def build():
    m = mats()
    d = D
    arm, rest, parent = rig.build_armature("GnomonRig", d)
    hz = d["hip"]
    chest = hz + d["spine0"] + d["spine"]
    neck = chest + d["chest"]
    head = neck + d["neck"]
    sh = chest + d["sh_up"]

    leg("F", 1, arm, m, d, far=True)
    leg("N", -1, arm, m, d)

    # Torso
    ob = tube("jacket", m["jacket"], resample([
        (0, 0, hz - 0.03, 0.128, 0.150), (0, 0, hz + 0.08, 0.112, 0.135), (0.01, 0, chest - 0.02, 0.128, 0.152),
        (0.015, 0, chest + 0.12, 0.138, 0.172), (0.0, 0, sh + 0.01, 0.110, 0.165), (0, 0, neck + 0.02, 0.066, 0.07)]))
    rig.bind(ob, arm, rig.chain_weights(ob, [("chest", chest), ("spine", hz + d["spine0"]), ("hips", 0)], 0.07))
    ob = tube("belt", m["gold"], [
        (0, 0, hz + 0.085, 0.112, 0.136), (0, 0, hz + 0.082, 0.126, 0.150), (0, 0, hz + 0.028, 0.133, 0.157),
        (0, 0, hz + 0.022, 0.118, 0.140)])
    rig.bind(ob, arm, "hips")
    v, f = im.lathe([(0.0, 0.034), (0.050, 0.030), (0.066, 0.012), (0.066, -0.01), (0.0, -0.012)], 28)
    ob = im.mesh_object("buckle", v, f, m["sun"])
    ob.data.transform(Matrix.Translation((0.128, 0, hz + 0.052)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))
    rig.bind(ob, arm, "hips")

    dg = math.radians
    coat_panel("coatF", arm, m["jacket"], m["goldF"], m["lining"], "tailF", dg(28), dg(118), 0.137, 0.27,
               hz + 0.04, hz - 0.46, lambda w: -0.10 * w, d)
    coat_panel("coatB", arm, m["jacket"], m["gold"], m["lining"], "tailB", dg(112), dg(248), 0.137, 0.30,
               hz + 0.04, hz - 0.50, lambda w: -0.12 * abs(2 * w - 1) ** 1.3, d, n=17)
    coat_panel("coatN", arm, m["jacket"], m["gold"], m["lining"], "tailN", dg(242), dg(332), 0.141, 0.28,
               hz + 0.04, hz - 0.46, lambda w: -0.10 * (1 - w), d)

    arm_mesh("F", 1, arm, m, d, far=True)
    arm_mesh("N", -1, arm, m, d)
    sword(arm, m, rest)

    # Mantle over the shoulders
    ob = tube("mantle", m["mantle"], resample([
        (0, 0, neck + 0.045, 0.072, 0.080), (0, 0, neck - 0.005, 0.130, 0.170), (0, 0, sh + 0.02, 0.182, 0.272),
        (0, 0, sh - 0.06, 0.205, 0.306), (0, 0, sh - 0.13, 0.226, 0.322)]), n=40)
    rig.bind(ob, arm, mantle_weights(ob, sh))
    ob = tube("mantle_trim", m["gold"], [
        (0, 0, sh - 0.115, 0.223, 0.318), (0, 0, sh - 0.118, 0.234, 0.330), (0, 0, sh - 0.150, 0.239, 0.335),
        (0, 0, sh - 0.154, 0.220, 0.314)], n=40)
    rig.bind(ob, arm, mantle_weights(ob, sh))

    # Scarf wrap (the tails are simulated in the game)
    ob = tube("scarf", m["sun"], resample([
        (0.0, 0, neck - 0.005, 0.10, 0.11), (0.0, 0, neck + 0.03, 0.150, 0.150), (0.012, 0, neck + 0.085, 0.158, 0.155),
        (0.020, 0, neck + 0.135, 0.148, 0.146), (0.02, 0, neck + 0.165, 0.110, 0.110)]), n=32)
    rig.bind(ob, arm, "neck")

    # Head
    c = Vector((0.0, 0, head + 0.17))
    v, f = im.ellipsoid(c + Vector((-0.020, 0, 0.008)), (0.188, 0.176, 0.202))
    rig.bind(im.mesh_object("hood", v, f, m["hood"]), arm, "head")
    mc, mr = c + Vector((0.040, 0, -0.012)), (0.170, 0.154, 0.186)
    v, f = im.ellipsoid(mc, mr, 40, 24)
    rig.bind(im.mesh_object("mask", v, f, m["mask"]), arm, "head")
    for sd in (-1, 1):
        az, el = math.radians(27 * sd), math.radians(-1)
        p = mc + Vector((mr[0] * math.cos(az) * math.cos(el), mr[1] * math.sin(az) * math.cos(el), mr[2] * math.sin(el)))
        v, f = im.ellipsoid((0, 0, 0), (0.012, 0.027, 0.056), 20, 14)
        ob = im.mesh_object(f"eye{sd}", v, f, m["eye"])
        ob.data.transform(Matrix.Translation(p) @ Matrix.Rotation(az, 4, "Z") @ Matrix.Rotation(math.radians(-14 * sd), 4, "X"))
        rig.bind(ob, arm, "head")

    # Dial hat
    hat = Matrix.Translation(c + Vector((-0.015, 0, 0.132))) @ Matrix.Rotation(math.radians(5), 4, "Y") @ Matrix.Rotation(math.radians(8), 4, "X")
    v, f = im.lathe([(0.0, 0.115), (0.06, 0.110), (0.14, 0.086), (0.22, 0.052), (0.36, 0.020), (0.49, 0.0), (0.49, -0.016),
                     (0.30, 0.004), (0.16, 0.02), (0.0, 0.03)], 64)
    ob = im.mesh_object("hat", v, f, m["hat"])
    ob.data.transform(hat)
    rig.bind(ob, arm, "head")
    v, f = im.lathe([(0.482, 0.012), (0.505, 0.010), (0.514, -0.006), (0.505, -0.024), (0.482, -0.022)], 64)
    ob = im.mesh_object("hat_rim", v, f, m["gold"])
    ob.data.transform(hat)
    rig.bind(ob, arm, "head")
    fin = []
    for k in range(12):
        u = k / 11
        fin.append((0.36 - 0.58 * u, 0.024 + 0.30 * u ** 1.35))
    fin += [(-0.205, 0.22), (-0.165, 0.13), (-0.150, 0.045)]
    v, f = im.prism(fin, -0.013, 0.013)
    ob = im.mesh_object("hat_fin", v, f, m["gold"], smooth=False)
    ob.data.transform(hat)
    rig.bind(ob, arm, "head")
    return arm, rest, parent, d
