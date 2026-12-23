"""Building blocks for the rough models of the enemies.

A rough model is an actor, not a drawing: it fixes the pose, the proportions, the reach of the weapon, and which colour is
where. The finished drawings are made over its renders (art/redraw/).
"""
import math

from mathutils import Matrix, Vector

import inkmat as im
import rig
from hero import resample, tube  # noqa: F401  (used by the models)


def colours(prefix, table, far=()):
    """{name: (lit, shade)} -> materials. Names in `far` also get a twin for the far limb, so that it has an ink line of its own."""
    m = {}
    for k, pair in table.items():
        m[k] = im.ink_material(prefix + k, *pair, part=prefix + k, emissive=pair[0] == pair[1])
    for k in far:
        m[k + "F"] = im.ink_material(prefix + k + "F", *table[k], part=prefix + k + "F")
    return m


def marks(D):
    """Heights of the joints while the model stands straight."""
    hz = D["hip"]
    chest = hz + D["spine0"] + D["spine"]
    kz = hz - 0.02 * D["scale"] - D["thigh"]
    out = dict(hz=hz, chest=chest, sh=chest + D["sh_up"], neck=chest + D["chest"], head=chest + D["chest"] + D["neck"], kz=kz, az=kz - D["shin"])
    for t in "NF":
        out["e" + t] = out["sh"] - rig.bone(D, "uarm", t)
        out["w" + t] = out["e" + t] - rig.bone(D, "farm", t)
    return out


def body(D, hip, k, **more):
    """The usual proportions around a hip height. k: how much larger than the figure the poses were written for."""
    return dict(rig.BASE_DIMS, hip=hip, scale=k, ankle=0.10 * k, tails=(), **D, **more)


def lump(c, s, e=0.4, nu=40, nv=20):
    """A box with round edges. c: its middle. s: its size along x, y, z. e: 1 is an egg, 0.2 nearly a crate."""
    f = lambda v: math.copysign(abs(v) ** e, v)
    rings = []
    for i in range(nv + 1):
        t = -math.pi / 2 + math.pi * min(max(i / nv, 0.004), 0.996)
        q = f(math.cos(t))
        rings.append([(c[0] + s[0] / 2 * q * f(math.cos(u)), c[1] + s[1] / 2 * q * f(math.sin(u)), c[2] + s[2] / 2 * f(math.sin(t)))
                      for u in (math.tau * j / nu for j in range(nu))])
    return im.loft(rings)


def put(name, geo, mat, arm, bone, turn=None, smooth=True):
    """One stiff part on one bone. turn: a matrix applied to it first."""
    ob = im.mesh_object(name, *geo, mat, smooth=smooth)
    if turn is not None:
        ob.data.transform(turn)
    return rig.bind(ob, arm, bone)


def limb(name, mat, arm, sections, joints, soft=0.06, n=28):
    """A tube over two bones. joints: [(bone, height where it hands over)], top to bottom."""
    ob = tube(name, mat, resample(sections), n)
    return rig.bind(ob, arm, rig.chain_weights(ob, joints, soft))


def shell(name, mat, arm, bones, a0, a1, rows, n=26, thick=0.012):
    """Cloth or plate round the body. a0, a1: from which angle to which, 0 looks forward, 90 into the picture, -90 at the viewer.
    rows: [(height, half depth, half width)], top to bottom."""
    v = []
    for z, rx, ry, *lift in rows:
        for j in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * j / n)
            v.append((rx * math.cos(a) + (lift[0] if lift else 0), ry * math.sin(a), z))
    f = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(len(rows) - 1) for j in range(n)]
    ob = im.mesh_object(name, v, f, mat)
    sol = ob.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness, sol.offset = thick, 0
    return rig.bind(ob, arm, bones(ob) if callable(bones) else bones)


def skirt(top, knee, width=0.10):
    """Weights for a skirt: the hips hold its waist, each leg carries its own side of it."""
    def weights(ob):
        w = dict(hips=[], thighN=[], thighF=[])
        for v in ob.data.vertices:
            low = min(max((top - v.co.z) / (top - knee), 0), 1) ** 0.6
            far = min(max((v.co.y + width) / (2 * width), 0), 1)
            far = far * far * (3 - 2 * far)
            w["hips"].append(1 - low)
            w["thighN"].append(low * (1 - far))
            w["thighF"].append(low * far)
        return w
    return weights


def shoe(name, mat, arm, bone, y, az, D, length=0.27, high=0.115, wide=0.060):
    """A foot in a shoe, from heel to toe, flat on the ground."""
    secs, k = [], length / 0.354
    for x, zc, hh, ww in ((-0.092, -0.045, 0.045, 0.66), (-0.075, -0.010, 0.095, 0.92), (0.0, 0.010, 0.115, 1.0), (0.05, -0.018, 0.085, 1.0),
                          (0.11, -0.045, 0.058, 1.03), (0.18, -0.055, 0.050, 1.0), (0.235, -0.062, 0.040, 0.82), (0.262, -0.070, 0.022, 0.46)):
        zc, hh = zc * high / 0.115, hh * high / 0.115
        secs.append([(x * k, y + ww * wide * math.cos(t), az + zc + max(hh * math.sin(t), -D["ankle"] - zc + 0.004)) for t in (math.tau * j / 24 for j in range(24))])
    return put(name, im.loft(secs), mat, arm, bone)


def flat_parts(arm, rest, at="weapon"):
    """Returns add(name, outline, material, half thickness): flat pieces of a weapon, drawn as (along the weapon, up)."""
    o = rest[at].translation

    def add(name, poly, mat, t):
        return put(name, im.prism([(o.x + x, o.z + z) for x, z in poly], o.y - t, o.y + t), mat, arm, at, smooth=False)
    return add


def turn(x=0.0, y=0.0, z=0.0, at=(0, 0, 0)):
    """A turn in degrees round a point."""
    a = Vector(at)
    r = Matrix.Rotation(math.radians(z), 4, "Z") @ Matrix.Rotation(math.radians(y), 4, "Y") @ Matrix.Rotation(math.radians(x), 4, "X")
    return Matrix.Translation(a) @ r @ Matrix.Translation(-a)
