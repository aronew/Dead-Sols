"""Her with the laser cannon: one fist on the grip, the other on the handle under its rails. Its battery hangs at her near hip from a
strap across her chest. The game draws the cable between the two, the light between the rails, and the beam."""
import math

from mathutils import Matrix, Vector

import hero
import rig

AT = (-0.275, 0.085, 0.015)                           # where the box hangs from: to the near side of her hips, up, forward


def pack(P, D, T):
    """Straight down, however she leans; `swing` is how far it lags behind a movement, in degrees, `short` how much of its strap she pulls in so that
    it clears the floor, in cells."""
    a = math.radians(P.get("swing", 0))
    return rig.frame(T["hips"] @ Vector(AT) + Vector((0, 0, P.get("short", 0))), Vector((math.cos(a), 0, math.sin(a))), Vector((0, 1, 0)))


def far_rod(P, D, T):
    """What her far fist closes round while she is drawn: nothing where that hand is off the cannon."""
    return T["weapon"].copy() if P["grip"] > 0.5 else Matrix.Translation((0, 60, -40)) @ T["weapon"]


D = dict(hero.D, blade=1.173, apart=("strap",), exact=(), second=(0.708, -0.03), long=1.42, more={"pack": pack, "rodF": far_rod},
         points={"muzzle": ["weapon", 0, 1.173, -0.199], "lens": ["weapon", 0, 0.603, -0.199], "plug": ["weapon", 0, -0.025, 0.118], "box": ["pack", 0, 0.148, 0.216]},
         plates={"battery": ["pack", ""], "laser": ["weapon", "NF?"]})


def build():
    return hero.build_with(D, [["weapon", (0.05, 0.16), (-0.06, -0.18)], ["rodF", (0.708, 0.13), (0.708, -0.19)]], wears=[hero.strap])
