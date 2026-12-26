"""The sign over a gate that leads to the games arcade: a joystick. REBUILD=1 art/place.sh hint_arcade"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("arcade")

if __name__ == "__main__":
    S.save()
