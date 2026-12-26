"""The wall between two rooms of a district, where the road to the train goes through, in a house of plaster. REBUILD=1 art/place.sh gate_on_c"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import gate_on

S = gate_on("gate_on_c", 37, "plaster")

if __name__ == "__main__":
    S.save()
