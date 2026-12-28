"""The sign over a gate that leads to the hall where the trams are washed: a tram between two brushes. REBUILD=1 art/place.sh hint_tramwash"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("tramwash")

if __name__ == "__main__":
    S.save()
