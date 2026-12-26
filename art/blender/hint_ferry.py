"""The sign over a gate that leads to the car ferry: an anchor. REBUILD=1 art/place.sh hint_ferry"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("ferry")

if __name__ == "__main__":
    S.save()
