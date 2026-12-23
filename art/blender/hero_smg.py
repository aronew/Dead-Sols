"""Her with the red SMG: always in one hand, always pointing at something. Which hand depends on what is turned to us, her chest or
her back. The full magazine of the reload is in the other one. The game draws the shots, the brass and the magazine that falls out.
"""
from mathutils import Matrix

import hero
import rig

_far = rig.held_by("F")


def magazine(P, D, T):
    """In her far fist, upright at va=0. Away while that hand is empty (pick2)."""
    m = _far(P, D, T)
    return m if P["pick2"] == 2 else Matrix.Translation((0, 60, -40)) @ m


D = dict(hero.D, blade=0.347, apart=(), exact=(), more={"second": magazine},
         points={"muzzle": ["weapon", 0, 0.347, -0.087], "breech": ["weapon", 0, 0.059, -0.133], "well": ["weapon", 0, -0.127, -0.008]},
         plates={"smg": ["weapon", "N"], "magazine|-": ["second", "F"]})


def build():
    return hero.build_with(D, [["weapon", (0.022, 0.115), (-0.034, -0.155)], ["second", (0.025, 0.15), (0.0, -0.09)]])
