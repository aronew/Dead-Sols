"""The sign over a gate that leads to the shrine on a roof: a red gate. REBUILD=1 art/place.sh hint_shrine"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("shrine")

if __name__ == "__main__":
    S.save()
