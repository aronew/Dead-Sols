"""The parking tower, a storey with a door on either side, and a walkway to each. See park.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import Place

S = Place("park_both", seed=45, palette="station")
S.wide(22)
T.rails(S); T.cables(S); T.back_wall(S); T.daylight(S); T.noses(S)
T.gallery(S, 0); T.bicycle(S, 0)
T.gallery(S, 1); T.tyres(S, 1)

if __name__ == "__main__":
    S.save()
