"""The wall between two rooms of a district, where a way leads aside: no red line. Its round sign is a piece of its own, hints.py, in a house of plaster. REBUILD=1 art/place.sh gate_side_c"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import gate_side

S = gate_side("gate_side_c", 42, "plaster")

if __name__ == "__main__":
    S.save()
