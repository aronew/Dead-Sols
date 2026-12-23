"""Her with the long katana. The sword is one picture, its scabbard another, and both together a third: she wears it at her far hip,
one hand on its mouth, and every cut starts there and ends there."""
from mathutils import Matrix, Vector

import hero
import rig

GRIP = 0.225                                           # from the front fist to the back one
HIP = (0.175, 0.085, 0.10)                             # where the scabbard sits in her sash: to the far side, up, forward
_hand = rig.held_by("F")
AWAY = Matrix.Translation((0, 60, -40))


def sheath(P, D, T):
    """Her far hand holds the scabbard. With both hands on the sword, or with `sash`, it stays in the sash by itself."""
    m = _hand(P, D, T)
    if P["grip"] > 0.5 or P.get("sash"):
        m.translation = T["hips"] @ Vector(HIP)
    return m


def rod(tag):
    """What a fist closes round while she is drawn. An empty hand (free, or the far one off the scabbard) has none. Where her arm is
    stretched along the sword the rod sticks out ahead (stick=1), so that whoever draws her sees the fist."""
    def place(P, D, T):
        if tag != "F":
            return AWAY @ T["weapon"] if P.get("free") or (tag == "L") != bool(P.get("stick")) else T["weapon"].copy()
        return AWAY @ T["weapon"] if P["grip"] > 0.5 or P.get("sash") else sheath(P, D, T)
    return place


D = dict(hero.D, blade=2.07, apart=(), exact=(), second=(-GRIP, 0.0), more={"second": sheath, "rodN": rod("N"), "rodL": rod("L"), "rodF": rod("F")},
         points={"mouth": ["second", 0, -0.15, 0]}, plates={"long|long_closed|long_half|long_last|-": ["weapon", "NF?"], "long_sheath|long_closed|-": ["second", "F"]})


def build():
    return hero.build_with(D, [["rodN", (-0.33, 0), (0.10, 0)], ["rodL", (-0.14, 0), (0.42, 0)], ["rodF", (-0.12, 0), (0.12, 0)]])
