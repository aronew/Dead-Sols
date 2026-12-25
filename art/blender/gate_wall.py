"""The wall of a crossing on the side where no door is. REBUILD=1 art/place.sh gate_wall"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import plain
from place_kit import Place

S = Place("gate_wall", seed=12, palette="station")
plain(S, -70.0, 70.0)

if __name__ == "__main__":
    S.save()
