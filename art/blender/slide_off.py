"""The round sign of the knee slide, dark, as a piece the game can hang anywhere. REBUILD=1 art/place.sh slide_off"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from place_kit import Place
from sign_slide import sign_slide

S = Place("slide_off", seed=3, palette="station")
S.wide(0)
sign_slide(S, 0.0, -0.95, 0.0, lit=False, way=-1)

if __name__ == "__main__":
    S.save()
