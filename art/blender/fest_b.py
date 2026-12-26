"""The store for festival floats, a storey between two others: an octopus that pours tea, and the great drum. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place

S = Place("fest_b", seed=62, palette="station")
S.wide(22)
T.posts(S); T.ropes(S); T.back_wall(S)
T.shelves(S, (("box", 9.1), ("lantern", 10.9), ("rope", 12.7)), (("umbrella", 9.1), ("rope", 10.4), ("lantern", 12.0), ("small", 12.9)))
T.bay(S, 0, light=True); T.octopus(S, 0)
T.bay(S, 1); T.drum(S, 1, -1)

if __name__ == "__main__":
    S.save()
