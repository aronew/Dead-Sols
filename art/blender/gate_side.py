"""The wall between two rooms of a district, where a way leads aside: no sign, no red line, a small lamp. REBUILD=1 art/place.sh gate_side"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pier import F, HIGH, front, passage, threshold
from place_kit import Place

S = Place("gate_side", seed=9, palette="station")


def lamp(p):                                                             # a bulkhead lamp in its cage
    z = HIGH + 0.92
    p.box(-0.42, 0.42, F - 0.10, F, z, z + 0.44, "frame")
    p.box(-0.33, 0.33, F - 0.24, F - 0.10, z + 0.07, z + 0.37, "lamp")
    for x in (-0.33, -0.11, 0.11, 0.33):
        p.wire([(x, F - 0.26, z + 0.05), (x, F - 0.26, z + 0.39)], 0.7)
    p.box(-0.48, 0.48, F - 0.34, F, z + 0.44, z + 0.52, "frame")


threshold(S)
passage(S, band=None, wide=0.6)
front(S, lamp, striped=False)

if __name__ == "__main__":
    S.save()
