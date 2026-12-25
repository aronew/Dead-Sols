"""The wall between two rooms of a district, where the road to the train goes through. REBUILD=1 art/place.sh gate_on

Its arrow points to the right. Where the road goes to the left the game takes the turned one, gate_on_flip.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import F, HIGH, front, passage, threshold
from place_kit import Place
from road_parts import way_sign

S = Place("gate_on", seed=4, palette="station")
S.wide(0)
threshold(S)
passage(S)
front(S, lambda p: way_sign(p, -0.14, HIGH + 0.98, F, "right", 1.18, 0.4))

if __name__ == "__main__":
    S.save()
