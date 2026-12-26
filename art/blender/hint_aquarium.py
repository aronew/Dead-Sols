"""The sign over a gate that leads to the aquarium: a fish. REBUILD=1 art/place.sh hint_aquarium"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("aquarium")

if __name__ == "__main__":
    S.save()
