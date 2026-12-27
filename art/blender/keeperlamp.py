"""The Lantern Keeper's lantern: six sides of warm paper, a narrow bright flame behind each, dark wood above and below, a ring. An exact thing of its own: it is in
no drawing of her, the game hangs it on her hook and moves it (game/src/lamp.gd). The origin is where it hangs, the top of its ring inside.

Clips: lit, out. Drawing k is turned k * 10 degrees about its long axis; after six of them the next side is where the first one was.
"""
import math

import bpy
from mathutils import Matrix

import inkmat as im

TURNS = 6
BODY = [(-.145, .112), (-.225, .208), (-.700, .208), (-.765, .118)]       # height, how far out its corners are
SLIT = (-.350, -.575, .017)


def six(r, z):
    return [(r * math.cos(math.radians(60 * k)), r * math.sin(math.radians(60 * k)), z) for k in range(6)]


def build():
    out = {}
    wood = im.ink_material("l_wood", "#5A4A48", "#352C2E", id_attr=True)
    iron = im.ink_material("l_iron", "#4A4143", "#2C2628", id_attr=True)
    for state, paper, under, flame in (("lit", ("#EFB062", "#D8934A"), ("#D8934A", "#C47F3C"), "#FFE9AE"), ("out", ("#8B7566", "#5F5049"), ("#6E5C52", "#4B403C"), "#5A4B45")):
        b = im.Builder()
        front = im.ink_material("l_paper_" + state, *paper, id_attr=True, bias=.30)
        slope = im.ink_material("l_slope_" + state, *under, id_attr=True, bias=.30)
        slit = im.ink_material("l_flame_" + state, flame, flame, id_attr=True, emissive=True, weight=.6)
        for i, ((z0, r0), (z1, r1)) in enumerate(zip(BODY, BODY[1:])):
            a, c = six(r0, z0), six(r1, z1)
            for k in range(6):
                n = (k + 1) % 6
                b.add(([a[k], a[n], c[n], c[k]], [(3, 2, 1, 0)]), front if i == 1 else slope)
        flat = BODY[1][1] * math.cos(math.radians(30)) + .003     # how far out a side is
        for k in range(6):
            M = Matrix.Rotation(math.radians(60 * k + 30), 4, "Z")
            own = im.Builder()
            own.pid = 200 + k
            own.add(([(flat, -SLIT[2], SLIT[0]), (flat, SLIT[2], SLIT[0]), (flat, SLIT[2], SLIT[1]), (flat, -SLIT[2], SLIT[1])], [(3, 2, 1, 0)]), slit, M)
            out[state, 60 * k + 30] = own.build(f"flame_{state}{k}", smooth_angle=0)
        for z0, z1, r in ((-.098, -.112, .100), (-.112, -.150, .122), (-.760, -.822, .124)):
            b.add(im.loft([six(r, z1), six(r, z0)]), wood)
        b.add(im.loft([six(.045, -.100), six(.045, -.075), six(.022, -.062)]), wood)
        b.add(im.annulus(0, -.030, .024, .037, -.007, .007, n=28), iron)
        ob = b.build("lantern_" + state, smooth_angle=0)
        out[state, None] = ob
    return out


def pose(o, f, state="lit", turn=0):
    for (k, side), ob in o.items():
        seen = side is None or -math.sin(math.radians(side + turn)) > .42       # a flame seen from its edge would only be a dark stroke
        ob.hide_render = k != state or not seen
        ob.keyframe_insert("hide_render", frame=f)
        ob.rotation_mode = "XYZ"
        ob.rotation_euler = (0, 0, math.radians(turn))
        ob.keyframe_insert("rotation_euler", frame=f)


def _clip(state):
    return dict(n=TURNS, dur=1, loop=True, f=lambda i: dict(state=state, turn=60 / TURNS * i))


CLIPS = dict(
    lit=_clip("lit"),
    out=_clip("out"),
)
