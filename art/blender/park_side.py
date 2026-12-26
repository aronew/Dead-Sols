"""The parking tower, a storey with a door on the left: on that side a pallet has been taken out, and there is a walkway instead.
The capsule stands on it, at x 5 under the lamp. See park.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import Place

S = Place("park_side", seed=44, palette="station")
S.wide(22)
T.rails(S); T.cables(S); T.back_wall(S); T.daylight(S); T.noses(S)
T.gallery(S, 0, lamp=4.22, wide=2.15); T.chair_and_coat(S, 0)
T.rack(S, 1, dict(body="estate", paint="park_cream", way=1), dict(body="kei", paint="park_grey", way=-1))
T.second_row(S, 1, ("kei", -1, 4.4), ("saloon", 1, 5.4))

if __name__ == "__main__":
    S.save()
