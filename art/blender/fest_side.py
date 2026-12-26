"""The store for festival floats, a storey with a door on the left: the corner where the floats are made, and a pole of umbrellas.
The capsule stands in that corner, at x 5 under the paper lamp. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place

S = Place("fest_side", seed=64, palette="station")
S.wide(22)
T.posts(S); T.ropes(S); T.back_wall(S)
T.shelves(S, (("rolls", 9.1), ("rope", 10.6), ("lantern", 12.5)), (("small", 9.0), ("lantern", 9.8), ("small", 11.3), ("box", 12.8)))
T.walkway(S, 0, boards=4.05); T.maker(S, 0)
T.bay(S, 1, light=True); T.umbrellas(S, 1)

if __name__ == "__main__":
    S.save()
