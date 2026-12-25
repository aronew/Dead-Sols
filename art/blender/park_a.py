"""The parking tower, a storey between two others: racks with cars on both sides. This one has the brick-red car. See park.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import park as T
from place_kit import Place

S = Place("park_a", seed=41, palette="station")
S.wide(22)
T.rails(S); T.cables(S); T.back_wall(S); T.daylight(S); T.noses(S)
T.rack(S, 0, dict(body="saloon", paint="park_cream", way=1), dict(body="estate", paint="park_teal", way=-1), lamp_on=True)
T.rack(S, 1, dict(body="kei", paint="park_red", way=-1), dict(body="saloon", paint="park_grey", way=1))
T.second_row(S, 0, ("kei", -1, 4.2), ("saloon", 1, 5.6)); T.second_row(S, 1, ("saloon", 1, 4.6), ("van", -1, 5.4))

if __name__ == "__main__":
    S.save()
