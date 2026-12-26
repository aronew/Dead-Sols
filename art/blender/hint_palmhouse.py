"""The sign over a gate that leads to the palm house: a palm. REBUILD=1 art/place.sh hint_palmhouse"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("palmhouse")

if __name__ == "__main__":
    S.save()
