"""Her with the twin blades: one in each hand, tied together by a red cord. The game draws the cord, from ring to ring."""
import math

from mathutils import Vector

import hero
import rig

_hand = rig.held_by("F")


def blade_b(P, D, T):
    """The blade of the far hand. With `loose` it has left the hand and flies on the cord: lx, lz, ly say where, va and vy where it points."""
    if not P.get("loose"):
        return _hand(P, D, T)
    a, y = math.radians(P["va"]), math.radians(P["vy"])
    d = Vector((math.cos(a) * math.cos(y), -math.sin(y), math.sin(a) * math.cos(y)))
    side = Vector((0, 1, 0))
    return rig.frame(Vector((P["lx"], P["ly"], P["lz"])), d, (side - d * side.dot(d)).normalized() * (-1 if P["vr"] > 90 else 1))


D = dict(hero.D, blade=0.684, apart=(), exact=(), more={"second": blade_b, "rodF": _hand},
         points={"ring": ["weapon", 0, -0.162, 0], "tip2": ["second", 0, 0.684, 0], "ring2": ["second", 0, -0.162, 0], "fist2": ["rodF", 0, 0, 0]},
         plates={"twin": ["weapon", "N"], "twin#2": ["second", "F"]})


def build():
    return hero.build_with(D, [["weapon", (-0.12, 0), (0.12, 0)], ["rodF", (-0.12, 0), (0.12, 0)]])
