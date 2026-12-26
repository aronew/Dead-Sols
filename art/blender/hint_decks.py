"""The sign over a gate that leads to the car park: a car under a P. REBUILD=1 art/place.sh hint_decks"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("decks")

if __name__ == "__main__":
    S.save()
