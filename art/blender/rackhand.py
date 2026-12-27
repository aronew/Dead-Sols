"""The two hands on the Rackmother's back: large porcelain ones, the hand of hand.py, exact. They are a layer of their own that the game moves
(game/src/rack.gd), so what is made here is only what a hand looks like: a few shapes, each turned to twelve directions, so that the light always
comes from the upper left. The game picks the nearest one and turns it the last few degrees.

Clips: SHAPE_p, whose fingers bend to the right of where the hand points (down, when it points ahead), SHAPE_m, whose fingers bend to the left (up);
drawing k points k * 30 degrees up from straight ahead. sleeve: what sits on a post, from its joint (the origin) outwards. The origin of a hand is its wrist.
"""
import math

import bpy
from mathutils import Matrix, Vector

import inkmat as im
from hand import Hand, materials, ringed

SIZE, TURNS, ROLL = 1.32, 12, 48                         # ROLL: how far the palm is turned to the viewer
SLEEVE = .35                                             # from the joint on the post to where the hand's cuff begins
OWN = dict(a=dict(tip="cream", way=16, wide=.054), b=dict(tip="cream", way=2, wide=.054), c=dict(tip="cream", way=-15, wide=.052), t=dict(tip="cream", way=58, wide=.053))      # thicker fingers than its smaller sister's
# every digit: how far it is spread, and its three bends towards the palm
SHAPES = dict(
    rest=dict(a=(4, 10, 40, 44), b=(0, -2, 38, 42), c=(-6, -8, 36, 44), t=(6, 6, 34, 40)),
    half=dict(a=(8, -4, 26, 30), b=(0, -12, 24, 28), c=(-10, -16, 22, 30), t=(14, -8, 24, 28)),
    open=dict(a=(14, -22, 12, 18), b=(0, -26, 10, 16), c=(-16, -28, 10, 18), t=(22, -26, 12, 18)),
    clutch=dict(a=(0, 40, 48, 40), b=(0, 34, 50, 42), c=(0, 30, 50, 44), t=(-10, 30, 46, 40)),
    dig=dict(a=(6, 62, 22, 8), b=(0, 58, 24, 10), c=(-8, 54, 26, 10), t=(4, 50, 20, 8)),
)


def build():
    m = materials("h_")
    hands = {s: Hand("p" if s > 0 else "m", m, s, size=SIZE, digits="abct", own=OWN).build() for s in (1, -1)}
    b = im.Builder()
    b.pid = 10
    b.add(ringed([(-.095, .045), (-.080, .100), (-.035, .134), (.030, .140), (.080, .130), (.095, .100)], 40), m["dark"])
    b.add(ringed([(.065, .115), (.078, .160), (.105, .178), (SLEEVE - .055, .184), (SLEEVE - .028, .174), (SLEEVE - .012, .150)], 48), m["cream"])
    b.add(ringed([(SLEEVE - .040, .146), (SLEEVE, .144), (SLEEVE + .014, .125)], 40), m["dark"])
    arm = b.build("sleeve", smooth_angle=0)
    arm.rotation_mode = "QUATERNION"
    at = {}
    for k in ("palm", "tip"):
        at[k] = bpy.data.objects.new("at_" + k, None)
        bpy.context.scene.collection.objects.link(at[k])
    return dict(hands=hands, sleeve=arm, at=at)


def pose(o, f, shape="rest", sense=1, turn=0):
    show = lambda ob, on: (setattr(ob, "hide_render", not on), ob.keyframe_insert("hide_render", frame=f))
    way = Matrix.Rotation(math.radians(-turn), 4, "Y")
    for s, H in o["hands"].items():
        for ob in H.parts.values():
            show(ob, shape != "sleeve" and s == sense)
    show(o["sleeve"], shape == "sleeve")
    ends = dict(palm=way @ Vector((SLEEVE, 0, 0)), tip=way @ Vector((SLEEVE, 0, 0)))
    if shape == "sleeve":
        put(o["sleeve"], way, f)
    else:
        H, r = o["hands"][sense], math.radians(ROLL)
        z = Vector((0, math.sin(r), sense * math.cos(r)))
        M = way @ Matrix((Vector((1, 0, 0)), z.cross(Vector((1, 0, 0))), z)).transposed().to_4x4()
        parts, tips = H.places(M, {k: H.bent(k, *v) for k, v in SHAPES[shape].items()}, M)
        for name, W in parts.items():
            put(H.parts[name], W, f)
        ends = dict(palm=M @ Vector((.26 * SIZE, 0, -.16)), tip=tips["b"])
    for k, p in ends.items():
        o["at"][k].location = p
        o["at"][k].keyframe_insert("location", frame=f)


def put(ob, M, f):
    ob.location, ob.rotation_quaternion = M.translation, M.to_quaternion()
    ob.keyframe_insert("location", frame=f)
    ob.keyframe_insert("rotation_quaternion", frame=f)


def _clip(shape, sense=1):
    return dict(n=TURNS, dur=1, loop=True, f=lambda i: dict(shape=shape, sense=sense, turn=360 / TURNS * i))


CLIPS = dict(
    rest_p=_clip("rest"),
    rest_m=_clip("rest", -1),
    half_p=_clip("half"),
    half_m=_clip("half", -1),
    open_p=_clip("open"),
    open_m=_clip("open", -1),
    clutch_p=_clip("clutch"),
    clutch_m=_clip("clutch", -1),
    dig_p=_clip("dig"),
    dig_m=_clip("dig", -1),
    sleeve=_clip("sleeve"),
)
