"""The block of flats: a lit sign on the wall behind the hole, between two of the tall windows, on a storey where a way leads aside. Whoever comes
back from there sees that the road goes on down. See tank_kit.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tank_kit as T
from place_kit import Place, rounded
from road_parts import way_sign

S = Place("tank_on", seed=17, palette="station")
S.wide(22)
Y, FOOT, K = T.WELL - 0.02, 4.68, 1.46                                    # its back, its foot over the arch of the window, and how large it is
with S.part("glow round the sign", sun=0, cast=0) as p:
    p.mark(rounded(11 - 1.12 * K - 0.42, 11 + 1.12 * K + 0.42, FOOT - 0.36, FOOT + 0.86 * K + 0.36, 0.36, 5), T.WELL - 0.012, "tank_glow", 0.0)
with S.part("sign", sun=0, cast=0) as p:
    way_sign(p, 11.0, FOOT, Y, "down", K)

if __name__ == "__main__":
    S.save()
