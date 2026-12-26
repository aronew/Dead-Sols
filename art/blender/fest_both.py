"""The store for festival floats, a storey with a door on either side: paper on the left, umbrellas on the right. See fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from place_kit import Place

S = Place("fest_both", seed=65, palette="station")
S.wide(22)
T.posts(S); T.ropes(S); T.back_wall(S)
T.shelves(S, (("lantern", 9.1), ("box", 10.7), ("rolls", 12.7)), (("rope", 9.3), ("small", 10.9), ("small", 11.6), ("lantern", 12.8)))
T.walkway(S, 0); T.paper_rack(S, 0)
T.walkway(S, 1); T.umbrella_stand(S, 1)

if __name__ == "__main__":
    S.save()
