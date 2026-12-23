"""Her with the double-barrel: short, heavy, in one hand. Two shells wait between the fingers of the other one, three more in her sash.
Whether it is broken open is up to the game (art/weapons/plates.json, "turns"). In the last move she takes her sword again: whichever
one she carries lies in her near fist (`pick2`).
"""
import math

from mathutils import Matrix, Vector

import hero
import rig

SWORDS = ("katana", "giant", "twin", "long", "whip_shut", "motor")
_far, _near = rig.held_by("F"), rig.held_by("N")
_away = Matrix.Translation((0, 60, -40))


def shells(P, D, T):
    """In her far fist, upright at va=0. Away while that hand is empty."""
    m = _far(P, D, T)
    return m if P["pick2"] == 2 else _away @ m


def sword(P, D, T):
    """In her near fist, from pick2=3 on."""
    m = _near(P, D, T)
    return m if P["pick2"] > 2 else _away @ m


def belt(way):
    """One shell in her sash, so many degrees from the front to her near side. It is round: always the same seen from any side."""
    a = math.radians(way)
    spot = Vector((-math.sin(a) * 0.168, 0.088, math.cos(a) * 0.136))

    def place(P, D, T):
        up = (T["hips"].to_3x3() @ Vector((0, 1, 0))).normalized()
        back = Vector((0, 1, 0)) - up * up.y                 # away from us, across the shell
        return rig.frame(T["hips"] @ spot, back.cross(up), back)
    return place


D = dict(hero.D, blade=0.563, apart=(), exact=(), more={"second": shells, "third": sword, "round0": belt(30), "round1": belt(58), "round2": belt(86)},
         points={"muzzle": ["weapon", 0, 0.575, -0.147], "breech": ["weapon", 0, 0.36, -0.16]},
         plates={"round#1": ["round0", ""], "round#2": ["round1", ""], "round#3": ["round2", ""], "double": ["weapon", "N"],
                 "-|-|shells" + "|-" * len(SWORDS): ["second", "F"], "|".join(("-", "-", "-") + SWORDS): ["third", "n"]})


def build():
    return hero.build_with(D, [["weapon", (0.03, 0.115), (-0.05, -0.155)], ["second", (0.0, 0.15), (0.0, -0.09)], ["third", (-0.13, 0.0), (0.16, 0.0)]])
