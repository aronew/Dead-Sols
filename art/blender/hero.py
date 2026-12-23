"""The hero: short dark hair, cropped cream jacket with a red triangle on the back, red sash, wide trousers, katana.

This model is the actor, not the final drawing. It fixes the pose, the timing, the feet and the reach of the blade; the
finished drawings are painted over its renders (art/redraw/). Without a painting, the inked render itself is used.
"""
import math
import random

from mathutils import Matrix, Vector

import inkmat as im
import rig

K = 1.153                                             # the poses were written for a hero this much smaller
D = dict(rig.BASE_DIMS, hip=1.13, spine0=0.10, spine=0.17, chest=0.28, neck=0.10, head=0.40, sh_w=0.165, sh_up=0.205,
         uarm=0.30, farm=0.275, hand=0.075, hip_w=0.085, thigh=0.515, shin=0.495, ankle=0.115, foot=0.23, tail_seg=0.12,
         scale=K, blade=1.24, tails=(), apart=("blade",), exact=("blade", "guard"))

C = dict(
    cream=("#E0D0B6", "#A2977F"), red=("#B2473F", "#7C312E"), cloth=("#3C3E41", "#1E2124"), clothF=("#34363A", "#1B1E21"),
    under=("#1F2226", "#15171A"), skin=("#ECC1A2", "#B5896D"), hair=("#2A324A", "#171B2B"), boot=("#3A3B3F", "#212327"),
    sock=("#33353A", "#1E2024"), steel=("#F0EBE2", "#A9A6A4"), hilt=("#5C342E", "#3C211E"), guard=("#7E6644", "#54432C"),
    eye=("#14161B", "#14161B"), sole=("#26272B", "#17181B"), strap=("#70503F", "#503629"),
)


def mats(colors=C, prefix="h_"):
    m = {}
    for k, (a, b) in colors.items():
        m[k] = im.ink_material(prefix + k, a, b, part=prefix + k, emissive=k == "eye", weight=0.0 if k == "eye" else 1.0)
    for k in ("cream", "skin", "boot", "sock"):               # the far limb is a drawing group of its own, so it gets a line
        m[k + "F"] = im.ink_material(prefix + k + "F", *colors[k], part=prefix + k + "F")
    m["collar"] = im.ink_material(prefix + "collar", *colors["cream"], part=prefix + "collar")
    m["cuff"] = im.ink_material(prefix + "cuff", *colors["cream"], part=prefix + "cuff")
    m["sleeve"] = im.ink_material(prefix + "sleeve", *colors["cream"], part=prefix + "sleeve")
    m["band"] = im.ink_material(prefix + "band", *colors["cloth"], part=prefix + "band")
    return m


def ring(cx, cy, z, rx_, ry_, n=28):
    return [(cx + rx_ * math.cos(math.tau * j / n), cy + ry_ * math.sin(math.tau * j / n), z) for j in range(n)]


def tube(name, mat, sections, n=28):
    """sections: [(cx, cy, z, rx, ry)] from one end to the other."""
    v, f = im.loft([ring(*s, n=n) for s in sections])
    return im.mesh_object(name, v, f, mat)


def resample(sections, k=5):
    out, n = [], len(sections)
    for i in range(n - 1):
        p0, p1, p2, p3 = sections[max(i - 1, 0)], sections[i], sections[i + 1], sections[min(i + 2, n - 1)]
        for j in range(k):
            t = j / k
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)
                             for a, b, c, d in zip(p0, p1, p2, p3)))
    return out + [tuple(sections[-1])]


def leg(tag, sd, arm, m, far):
    y, hz = sd * D["hip_w"], D["hip"]
    kz = hz - 0.02 * K - D["thigh"]
    az = kz - D["shin"]
    ob = tube(f"trouser{tag}", m["clothF" if far else "cloth"], resample([
        (0, y * 0.70, hz + 0.09, 0.105, 0.075), (0, y * 0.9, hz - 0.06, 0.135, 0.105), (0, y * 1.1, kz + 0.20, 0.140, 0.125),
        (0, y * 1.15, kz + 0.02, 0.152, 0.140), (-0.005, y * 1.15, kz - 0.10, 0.158, 0.146), (0, y * 1.1, kz - 0.175, 0.128, 0.120),
        (0, y, kz - 0.215, 0.070, 0.068)]), 32)
    rig.bind(ob, arm, rig.chain_weights(ob, [("thigh" + tag, kz), ("shin" + tag, 0)], 0.13))
    ob = tube(f"band{tag}", m["band"], [(0, y, kz - 0.205, 0.070, 0.068), (0, y, kz - 0.21, 0.082, 0.078), (0, y, kz - 0.262, 0.080, 0.076),
                                       (0, y, kz - 0.267, 0.060, 0.058)])
    rig.bind(ob, arm, "shin" + tag)
    F = "F" if far else ""
    ob = tube(f"sock{tag}", m["sock" + F], [(0, y, kz - 0.25, 0.058, 0.056), (0, y, az + 0.12, 0.050, 0.048)])
    rig.bind(ob, arm, "shin" + tag)
    ob = tube(f"bootcuff{tag}", m["boot" + F], [(0, y, az + 0.175, 0.064, 0.062), (0, y, az + 0.172, 0.078, 0.074), (0, y, az + 0.105, 0.070, 0.067),
                                               (0, y, az + 0.10, 0.056, 0.054)])
    rig.bind(ob, arm, "shin" + tag)
    secs = []
    for x, zc, hh, ww in ((-0.092, -0.045, 0.045, 0.040), (-0.075, -0.010, 0.095, 0.056), (0.0, 0.010, 0.115, 0.062), (0.05, -0.018, 0.085, 0.063),
                          (0.11, -0.045, 0.058, 0.064), (0.18, -0.055, 0.050, 0.062), (0.235, -0.062, 0.040, 0.050), (0.262, -0.070, 0.022, 0.028)):
        secs.append([(x, y + ww * math.cos(t), az + zc + max(hh * math.sin(t), -D["ankle"] - zc + 0.004)) for t in [math.tau * k / 24 for k in range(24)]])
    v, f = im.loft(secs)
    rig.bind(im.mesh_object(f"boot{tag}", v, f, m["boot" + F]), arm, "foot" + tag)


def arm_mesh(tag, sd, arm, m, far):
    y = sd * D["sh_w"]
    sh = D["hip"] + D["spine0"] + D["spine"] + D["sh_up"]
    ez = sh - D["uarm"]
    wz = ez - D["farm"]
    F = "F" if far else ""
    ob = tube(f"sleeve{tag}", m["creamF" if far else "sleeve"], resample([
        (0, y * 0.80, sh + 0.045, 0.050, 0.045), (0, y * 0.98, sh, 0.084, 0.076), (0, y, sh - 0.12, 0.084, 0.078), (-0.004, y, ez + 0.10, 0.094, 0.088),
        (0, y, ez + 0.035, 0.100, 0.094), (0, y, ez - 0.01, 0.070, 0.066)]))
    rig.bind(ob, arm, rig.chain_weights(ob, [("uarm" + tag, ez), ("farm" + tag, 0)], 0.05))
    ob = tube(f"cuff{tag}", m["cuff"], [(0, y, ez + 0.032, 0.080, 0.076), (0, y, ez + 0.028, 0.098, 0.092), (0, y, ez - 0.045, 0.100, 0.094),
                                       (0, y, ez - 0.05, 0.050, 0.048)])
    rig.bind(ob, arm, rig.chain_weights(ob, [("uarm" + tag, ez), ("farm" + tag, 0)], 0.06))
    ob = tube(f"forearm{tag}", m["skin" + F], resample([(0, y, ez + 0.0, 0.040, 0.040), (0, y, ez - 0.10, 0.046, 0.044), (0, y, wz + 0.02, 0.031, 0.030),
                                                       (0, y, wz - 0.02, 0.031, 0.030)]))
    rig.bind(ob, arm, "farm" + tag)
    v, f = im.ellipsoid((0.004, y, wz - 0.050), (0.048, 0.040, 0.055), 20, 12)
    rig.bind(im.mesh_object(f"fist{tag}", v, f, m["skin" + F]), arm, "hand" + tag)


def torso(arm, m):
    hz = D["hip"]
    chest = hz + D["spine0"] + D["spine"]
    neck = chest + D["chest"]
    sh = chest + D["sh_up"]
    ob = tube("jacket", m["cream"], resample([
        (0, 0, chest - 0.005, 0.138, 0.178), (0.0, 0, chest + 0.06, 0.146, 0.186), (0.004, 0, chest + 0.16, 0.142, 0.186), (0, 0, sh, 0.120, 0.172),
        (-0.004, 0, sh + 0.055, 0.082, 0.110), (0, 0, neck + 0.02, 0.055, 0.062)]), 40)
    rig.bind(ob, arm, "chest")
    # the red triangle lies on the cloth of the back
    vs, fs, n = [], [], 9
    for i in range(n + 1):
        u = i / n
        for j in range(n + 1):
            w = (j / n * 2 - 1) * (1 - u)
            yy, z = 0.092 * w, sh + 0.018 - 0.165 * u
            t = min(1, max(0, (z - chest) / (sh - chest)))
            rx, ry = 0.146 - 0.026 * t ** 4, 0.186 - 0.014 * t ** 4
            vs.append((-rx * math.sqrt(max(0.0, 1 - (yy / ry) ** 2)) - 0.006, yy, z))
    for i in range(n):
        for j in range(n):
            a = i * (n + 1) + j
            fs.append((a, a + n + 1, a + n + 2, a + 1))
    ob = im.mesh_object("triangle", vs, fs, m["red"])
    rig.bind(ob, arm, "chest")
    # stand collar, open at the throat
    rows, a0, a1 = [], math.radians(26), math.radians(334)
    for k, (z, r1, r2, lean) in enumerate(((neck - 0.030, 0.092, 0.098, 0.0), (neck + 0.03, 0.094, 0.098, 0.004), (neck + 0.105, 0.108, 0.108, 0.012))):
        rows.append([(lean * 0 + r1 * math.cos(a0 + (a1 - a0) * j / 28), r2 * math.sin(a0 + (a1 - a0) * j / 28), z - 0.022 * math.cos(a0 + (a1 - a0) * j / 28) * -1)
                     for j in range(29)])
    v = [p for r in rows for p in r]
    f = [(i * 29 + j, i * 29 + j + 1, (i + 1) * 29 + j + 1, (i + 1) * 29 + j) for i in range(2) for j in range(28)]
    ob = im.mesh_object("collar", v, f, m["collar"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.012
    rig.bind(ob, arm, rig.chain_weights(ob, [("neck", neck + 0.02), ("chest", 0)], 0.05))
    ob = tube("undershirt", m["under"], resample([(0, 0, hz + 0.10, 0.100, 0.132), (0, 0, chest + 0.0, 0.106, 0.142), (0, 0, chest + 0.06, 0.106, 0.142)]))
    rig.bind(ob, arm, rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], 0.05))
    for k, (z, r) in enumerate(((0.128, 0.0), (0.090, 0.005), (0.052, 0.010))):        # three turns of the sash
        zz = hz + z
        ob = tube(f"sash{k}", im.ink_material(f"h_red{k}", *C["red"], part=f"h_red{k}"), resample([
            (0, 0, zz + 0.022, 0.105 + r, 0.138 + r), (0, 0, zz + 0.012, 0.118 + r, 0.151 + r), (0, 0, zz - 0.012, 0.119 + r, 0.152 + r), (0, 0, zz - 0.022, 0.105 + r, 0.138 + r)], 3))
        rig.bind(ob, arm, "hips")
    v, f = im.ellipsoid((-0.128, -0.045, hz + 0.075), (0.026, 0.034, 0.040), 16, 10)
    rig.bind(im.mesh_object("knot", v, f, m["red"]), arm, "hips")
    ob = tube("seat", m["cloth"], resample([(0, 0, hz + 0.045, 0.118, 0.150), (0, 0, hz - 0.02, 0.140, 0.168), (0, 0, hz - 0.12, 0.120, 0.150), (0, 0, hz - 0.17, 0.05, 0.07)]))
    rig.bind(ob, arm, "hips")


def head(arm, m):
    z0 = D["hip"] + D["spine0"] + D["spine"] + D["chest"] + D["neck"]
    ob = tube("neckskin", m["skin"], [(0.0, 0, z0 - 0.12, 0.048, 0.050), (0.012, 0, z0 + 0.05, 0.046, 0.048)])
    rig.bind(ob, arm, "neck")
    ob = tube("face", m["skin"], resample([
        (0.092, 0, z0 + 0.008, 0.018, 0.022), (0.078, 0, z0 + 0.022, 0.044, 0.042), (0.052, 0, z0 + 0.055, 0.080, 0.070), (0.026, 0, z0 + 0.105, 0.112, 0.095),
        (0.012, 0, z0 + 0.165, 0.124, 0.106), (0.0, 0, z0 + 0.235, 0.128, 0.108), (-0.004, 0, z0 + 0.31, 0.10, 0.085), (0, 0, z0 + 0.35, 0.04, 0.035)], 4), 40)
    rig.bind(ob, arm, "head")
    v, f = im.loft([[(0.128, -0.012, z0 + 0.118), (0.128, 0.012, z0 + 0.118), (0.128, 0.0, z0 + 0.170)], [(0.158, -0.003, z0 + 0.119), (0.158, 0.003, z0 + 0.119), (0.150, 0, z0 + 0.130)]])
    rig.bind(im.mesh_object("nose", v, f, m["skin"]), arm, "head")
    for sd in (-1, 1):
        az = math.radians(31 * sd)
        p = Vector((0.012 + 0.127 * math.cos(az), 0.108 * math.sin(az), z0 + 0.160))
        v, f = im.ellipsoid((0, 0, 0), (0.008, 0.013, 0.027), 16, 10)
        ob = im.mesh_object(f"eye{sd}", v, f, m["eye"])
        ob.data.transform(Matrix.Translation(p) @ Matrix.Rotation(az, 4, "Z"))
        rig.bind(ob, arm, "head")
        v, f = im.ellipsoid((0, 0, 0), (0.008, 0.026, 0.005), 16, 8)
        ob = im.mesh_object(f"brow{sd}", v, f, m["eye"])
        ob.data.transform(Matrix.Translation(p + Vector((0.002, 0, 0.044))) @ Matrix.Rotation(az, 4, "Z") @ Matrix.Rotation(math.radians(10 * sd), 4, "X"))
        rig.bind(ob, arm, "head")
        v, f = im.ellipsoid((-0.012, 0.108 * sd, z0 + 0.135), (0.022, 0.014, 0.034), 14, 10)
        rig.bind(im.mesh_object(f"ear{sd}", v, f, m["skin"]), arm, "head")
    # hair: a cap that ends in cut points; longer in front of the ears, flicking out at the nape
    r = random.Random(4)
    n, rows = 88, 14
    c = Vector((-0.014, 0, z0 + 0.225))
    hem = []
    for j in range(n):
        a = abs((j / n * 360 + 180) % 360 - 180)                          # 0 looks forward
        if a < 48:
            low = z0 + 0.205 - 0.010 * (a / 48)
        elif a < 74:
            low = z0 + 0.030 + 0.02 * abs(a - 61) / 13
        elif a < 98:
            low = z0 + 0.085
        else:
            low = z0 + 0.052 - 0.012 * math.cos(math.radians((a - 139) * 2.2))
        k = 4 if a < 48 else 5
        tip = abs((j % k) / k - 0.5) * 2
        hem.append((low + (0.030 if a < 48 else 0.022) * (tip - 0.5) + r.uniform(-0.004, 0.004), a))
    vs, fs = [], []
    for i in range(rows + 1):
        u = i / rows
        for j in range(n):
            low, a = hem[j]
            th = math.tau * j / n
            top = z0 + 0.418
            z = top - (top - low) * u ** 1.15
            q = max(-1.0, min(1.0, (z - c.z) / 0.196))
            round_ = math.sqrt(max(0.0, 1 - q * q)) if q > 0 else 1.0 + 0.05 * q
            rx = 0.158 if math.cos(th) < 0 else 0.156
            flick = max(0.0, (a - 100) / 80) * max(0.0, u - 0.62) * 0.26 + (0.02 * max(0, u - 0.7) if a < 48 else 0)
            rad = round_ + flick / 0.15
            vs.append((c.x + rx * rad * math.cos(th), 0.142 * rad * math.sin(th), z - flick * 0.10))
    for i in range(rows):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            fs.append((a, a + n, b + n, b))
    fs.append(tuple(range(n)))
    ob = im.mesh_object("hair", vs, fs, m["hair"])
    sol = ob.modifiers.new("Solidify", "SOLIDIFY"); sol.thickness = 0.014
    rig.bind(ob, arm, "head")
    for p, q, w in (((-0.15, 0.03, z0 + 0.12), (-0.245, 0.03, z0 + 0.135), 0.030), ((-0.15, -0.05, z0 + 0.10), (-0.235, -0.07, z0 + 0.095), 0.030),
                    ((-0.14, -0.02, z0 + 0.07), (-0.215, -0.02, z0 + 0.045), 0.028), ((0.10, -0.02, z0 + 0.375), (0.200, -0.03, z0 + 0.372), 0.020),
                    ((0.13, -0.05, z0 + 0.30), (0.172, -0.06, z0 + 0.215), 0.026), ((0.13, 0.05, z0 + 0.30), (0.176, 0.05, z0 + 0.22), 0.026)):
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        a, b = d.orthogonal().normalized(), None
        b = d.cross(a)
        rings = []
        for i in range(6):
            t = i / 5
            o = p.lerp(q, t) + Vector((0, 0, -0.018 * math.sin(math.pi * t)))
            k = w * (1 - t) ** 0.8 + 0.001
            rings.append([o + (a * math.cos(s) + b * math.sin(s)) * k for s in (math.tau * e / 10 for e in range(10))])
        v, f = im.loft(rings)
        rig.bind(im.mesh_object("lock", v, f, m["hair"]), arm, "head")


def sword(arm, m, rest):
    """A katana, a little longer than life, along +x at the hand with the edge down."""
    o = rest["weapon"].translation

    def add(name, poly, mat, t):
        v, f = im.prism([(o.x + x, o.z + z) for x, z in poly], o.y - t, o.y + t)
        rig.bind(im.mesh_object(name, v, f, mat, smooth=False), arm, "weapon")
    tip = D["blade"]
    bow = lambda x: 0.055 * ((x - 0.09) / (tip - 0.09)) ** 2                      # the curve of the back
    xs = [0.09 + (tip - 0.09) * i / 14 for i in range(15)]
    back = [(x, bow(x) + 0.016) for x in xs]
    edge = [(x, bow(x) - 0.036 + (0.046 * max(0, (x - tip + 0.12) / 0.12) ** 2)) for x in xs]
    add("blade", edge + back[::-1], m["steel"], 0.007)
    add("grip", [(-0.215, -0.018), (0.07, -0.017), (0.07, 0.015), (-0.215, 0.012)], m["hilt"], 0.014)
    add("pommel", [(-0.235, -0.020), (-0.210, -0.020), (-0.210, 0.015), (-0.235, 0.013)], m["guard"], 0.016)
    v, f = im.loft([[(o.x + x, o.y + r * math.cos(t), o.z + r * math.sin(t)) for t in (math.tau * k / 20 for k in range(20))]
                    for x, r in ((0.070, 0.036), (0.071, 0.048), (0.090, 0.048), (0.091, 0.036))])
    rig.bind(im.mesh_object("guard", v, f, m["guard"]), arm, "weapon")


def sticks(arm, m, rest, places):
    """What the fists close round when the weapon itself is laid in later (art/weapons): plain rods, [bone, (from x, z), (to x, z)]."""
    for k, (bone, p, q) in enumerate(places):
        o, R = rest[bone].translation, rest[bone].to_3x3()
        p, q = R @ Vector((0, p[0], -p[1])), R @ Vector((0, q[0], -q[1]))
        d, a = (q - p).normalized(), R @ Vector((1, 0, 0))
        b = d.cross(a)
        v, f = im.loft([[tuple(o + c + (a * math.cos(t) + b * math.sin(t)) * r) for t in (math.tau * j / 16 for j in range(16))]
                        for c, r in ((p, 0.012), (p, 0.019), (q, 0.019), (q, 0.012))])
        rig.bind(im.mesh_object(f"stick{k}", v, f, m["hilt"]), arm, bone)


def strap(arm, m, rest):
    """A leather strap from her far shoulder down to her near hip, once round her, lying on whatever is under it."""
    hz, chest = D["hip"], D["hip"] + D["spine0"] + D["spine"]
    girth = ((-1, 0.130, 0.163), (0.05, 0.130, 0.163), (0.13, 0.128, 0.160), (0.265, 0.142, 0.182), (0.33, 0.150, 0.190), (0.43, 0.146, 0.190), (0.475, 0.126, 0.178), (0.53, 0.090, 0.120), (0.58, 0.06, 0.07))

    def on(y, side):
        z = 0.525 + 1.77 * (y - 0.09)
        for (a, r0, s0), (b, r1, s1) in zip(girth, girth[1:]):
            if z <= b:
                t = (z - a) / (b - a)
                rx, ry = r0 + (r1 - r0) * t, s0 + (s1 - s0) * t
                break
        return Vector((side * rx * math.sqrt(max(0.0, 1 - (y / ry) ** 2)), y, hz + z)), Vector((side * math.sqrt(max(0.0, 1 - (y / ry) ** 2)) / rx, y / ry / ry, 0)).normalized(), 1 - abs(y) / ry
    ends = []
    for lo, hi in ((0.0, -0.17), (0.0, 0.13)):               # where the loop turns round to her back
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if on(mid, 1)[2] > 0 else (lo, mid)
        ends.append(lo)
    c, a, n, vs, fs = (ends[0] + ends[1]) / 2, (ends[1] - ends[0]) / 2, 64, [], []
    line = [on(c + a * math.cos(math.tau * i / n), 1 if i < n / 2 else -1) for i in range(n)]
    for i, (p, out, _) in enumerate(line):
        along = (line[(i + 1) % n][0] - line[i - 1][0]).normalized()
        wide = out.cross(along).normalized() * 0.030
        vs += [tuple(p + out * h + wide * k) for k, h in ((-1, 0.004), (-1, 0.013), (1, 0.013), (1, 0.004))]
        fs += [(4 * i + j, 4 * i + (j + 1) % 4, 4 * ((i + 1) % n) + (j + 1) % 4, 4 * ((i + 1) % n) + j) for j in range(4)]
    ob = im.mesh_object("strap", vs, fs, m["strap"])
    rig.bind(ob, arm, rig.chain_weights(ob, [("chest", chest), ("spine", hz + D["spine0"]), ("hips", 0)], 0.05))


def figure(arm, m):
    leg("F", 1, arm, m, True)
    leg("N", -1, arm, m, False)
    torso(arm, m)
    arm_mesh("F", 1, arm, m, True)
    arm_mesh("N", -1, arm, m, False)
    head(arm, m)


def build():
    m = mats()
    arm, rest, parent = rig.build_armature("HeroRig", D)
    figure(arm, m)
    sword(arm, m, rest)
    return arm, rest, parent, D


def build_with(D, rods, wears=()):
    """Her with one of the other weapons: the same figure, fists round a rod. wears: what else is on her, such as `strap`."""
    m = mats()
    arm, rest, parent = rig.build_armature("HeroRig", D)
    figure(arm, m)
    for put_on in wears:
        put_on(arm, m, rest)
    sticks(arm, m, rest, rods)
    return arm, rest, parent, D
