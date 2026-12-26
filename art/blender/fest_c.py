"""The store for festival floats, a storey between two others: a whale asleep, and the cat on its cushion. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place

S = Place("fest_c", seed=63, palette="station")
S.wide(22)
T.posts(S); T.ropes(S); T.back_wall(S)
T.shelves(S, (("lantern", 9.0), ("small", 9.9), ("umbrella", 11.4), ("rolls", 12.8)), (("rope", 9.4), ("box", 11.0), ("lantern", 12.8)))
T.bay(S, 0); T.whale(S, 0)
T.bay(S, 1, light=True); T.cat(S, 1, -1)

if __name__ == "__main__":
    S.save()
