"""The parking tower: the lit sign over the platform on a storey where a way leads aside. Whoever comes back from there sees that the road goes
on up. It hangs where the one at the foot of the tower hangs (park_foot.py). See park.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import Place, rounded
from road_parts import shaft_sign


def sign_on(name, seed, arm):
    S = Place(name, seed=seed, palette="station")
    S.wide(22)
    with S.part("glow round the sign", sun=0, cast=0) as p:
        p.mark(rounded(8.72, 13.28, 2.32, 4.62, 0.40, 5), 3.52, "hall_pool", 0.0)
    with S.part("sign", sun=0, cast=0) as p:
        shaft_sign(p, "up", arm)
    return S


if __name__ == "__main__":
    sign_on("park_on", 48, T.STEEL).save()
