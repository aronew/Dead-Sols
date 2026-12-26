"""A lit board with a train and an arrow, as over the gates, but on two posts: it stands on the floor of a place where the road turns. sign_down.py
and sign_up.py make one each. The place says where it stands ("signs" in its file), and the game puts it there only when the road to the train comes
through that way. It is a place of its own, x = 0 its middle and z = 0 the floor; what it throws on the floor is drawn, as with the round signs (hints.py).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place, circle
from road_parts import way_sign

Y, FOOT, K = 1.35, 2.42, 1.12                                             # how deep it stands behind her, where the board begins, and how large it is


def sign(way):
    S = Place(f"sign_{way}", seed=4, palette="station")
    with S.part("sign shade on the floor", sun=0, cast=0, line=0, floor=1) as p:
        for x in (-0.72, 0.72):
            p.poly([(x + 0.34 * a - 0.10, Y + 0.17 * b, 0.012) for a, b in circle(0, 0, 1, 20)], "hint_shade")
    with S.part("sign light on the floor", sun=0, cast=0, line=0, floor=1) as p:
        p.poly([(1.5 * a, Y - 0.75 + 0.62 * b, 0.010) for a, b in circle(0, 0, 1, 40)], "hall_pool")
    with S.part("sign posts", cast=0) as p:
        for x in (-0.72, 0.72):
            p.cyl((x, Y, 0.0), (x, Y, 0.07), 0.16, "deck", 18)
            p.cyl((x, Y, 0.07), (x, Y, FOOT), 0.055, "deck", 14)
    with S.part("sign board", cast=0) as p:
        way_sign(p, 0.0, FOOT, Y + 0.13, way, K)
    return S
