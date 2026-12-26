"""The wall of a crossing on the side where no door is, in a house of plaster. REBUILD=1 art/place.sh gate_wall_c"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import gate_wall

S = gate_wall("gate_wall_c", 45, "plaster")

if __name__ == "__main__":
    S.save()
