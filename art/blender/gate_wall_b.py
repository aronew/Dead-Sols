"""The wall of a crossing on the side where no door is, in a house of brick. REBUILD=1 art/place.sh gate_wall_b"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import gate_wall

S = gate_wall("gate_wall_b", 33, "brick")

if __name__ == "__main__":
    S.save()
