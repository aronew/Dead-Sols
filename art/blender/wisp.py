"""Orrery Wisp: a small armillary sphere with something awake inside. Rings turn in 3D, which is what
sells it: hand-drawing gyroscopes is miserable, rendering them is free."""
import math
import bpy
from mathutils import Matrix, Vector

import inkmat as im

C = dict(brass=("#D9A862", "#8F5E45"), brassD=("#A87A52", "#6E4540"), bone=("#F1E3CC", "#B196AE"), dark=("#33244A", "#201633"),
         glow=("#FF3B4E", "#FF3B4E"), white=("#FFF4E6", "#FFF4E6"))


def band(name, r, w, t, mat, n=72, teeth=0):
    rings = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        ro = r + t + (0.03 if teeth and (k * teeth // n) % 2 == 0 else 0)
        rings.append([(ro * c, -w, ro * s), (ro * c, w, ro * s), ((r - t) * c, w, (r - t) * s), ((r - t) * c, -w, (r - t) * s)])
    v, f = im.loft(rings, cap=False)
    return im.mesh_object(name, v, f, mat, smooth=False)


def build():
    m = {k: im.ink_material("w_" + k, *C[k], part="w_" + k, emissive=k in ("glow", "white"), weight=0.4 if k in ("glow", "white") else 0.62)
         for k in C}
    o = {}
    o["ring1"] = band("ring1", 0.41, 0.075, 0.026, m["brass"])
    o["ring2"] = band("ring2", 0.335, 0.055, 0.022, m["bone"])
    o["ring3"] = band("ring3", 0.265, 0.045, 0.018, m["brassD"], teeth=24)
    v, f = im.ellipsoid((0, 0, 0), (0.20, 0.20, 0.20), 36, 22)
    o["body"] = im.mesh_object("body", v, f, m["dark"])
    v, f = im.lathe([(0.0, 0.222), (0.065, 0.212), (0.118, 0.182), (0.124, 0.158), (0.0, 0.140)], 32)
    o["iris"] = im.mesh_object("iris", v, f, m["glow"])
    v, f = im.lathe([(0.0, 0.238), (0.026, 0.234), (0.048, 0.220), (0.0, 0.200)], 24)
    o["pupil"] = im.mesh_object("pupil", v, f, m["white"])
    for k, sd in (("finU", 1), ("finD", -1)):
        v, f = im.prism([(-0.05, 0.42 * sd), (0.05, 0.42 * sd), (0.0, (0.66 if sd > 0 else 0.86) * sd)], -0.018, 0.018)
        o[k] = im.mesh_object(k, v, f, m["brass"], smooth=False)
    for b in o.values():
        b.rotation_mode = "QUATERNION"
    return o


def pose(o, f, spin, tilt, look, sq=1.0, open_=1.0):
    def key(ob, M, s=(1, 1, 1)):
        ob.rotation_quaternion = M.to_quaternion()
        ob.scale = s
        ob.keyframe_insert("rotation_quaternion", frame=f)
        ob.keyframe_insert("scale", frame=f)
    R = Matrix.Rotation
    r = math.radians
    base = R(r(tilt), 4, "Y")
    key(o["ring1"], base @ R(r(spin), 4, "Z"), (1, 1, 1))
    key(o["ring2"], base @ R(r(-spin * 1.0 + 40), 4, "X") @ R(r(30), 4, "Z"))
    key(o["ring3"], base @ R(r(spin * 1.0 + 80), 4, "Z") @ R(r(62), 4, "X"))
    eye = R(r(-look), 4, "Z") @ R(r(90), 4, "Y")
    key(o["body"], R(0, 4, "Z"))
    key(o["iris"], eye, (open_, open_, 1))
    key(o["pupil"], eye, (open_, open_, 1))
    key(o["finU"], base, (1, 1, sq))
    key(o["finD"], base, (1, 1, sq))


CLIPS = dict(
    idle=dict(n=12, dur=5, loop=True, f=lambda i: dict(spin=i * 15, tilt=6 * math.sin(2 * math.pi * i / 12), look=38)),
    charge=dict(n=6, dur=4, loop=False, f=lambda i: dict(spin=40 * i + 6 * i * i, tilt=-8 - 5 * i, look=30, sq=1 + 0.05 * i, open_=1 + 0.10 * i)),
    dash=dict(n=4, dur=2, loop=True, f=lambda i: dict(spin=45 * i, tilt=70, look=15, sq=1.35, open_=1.5)),
    hurt=dict(n=2, dur=5, loop=False, f=lambda i: dict(spin=70 + 60 * i, tilt=-40 + 20 * i, look=60, sq=0.8, open_=0.55)),
)
