"""The store for festival floats, a storey between two others: a crane asleep, and the full moon with its rabbit. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place

S = Place("fest_a", seed=61, palette="station")
S.wide(22)
T.posts(S); T.ropes(S); T.back_wall(S)
T.shelves(S, (("rope", 9.0), ("lantern", 10.2), ("lantern", 11.1), ("box", 12.6)), (("rolls", 9.2), ("small", 10.6), ("rope", 12.4)))
T.bay(S, 0); T.crane(S, 0)
T.bay(S, 1, light=True); T.moon(S, 1, -1)

if __name__ == "__main__":
    S.save()
