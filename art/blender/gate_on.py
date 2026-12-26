"""The wall between two rooms of a district, where the road to the train goes through. REBUILD=1 art/place.sh gate_on"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import gate_on

S = gate_on("gate_on", 4)

if __name__ == "__main__":
    S.save()
