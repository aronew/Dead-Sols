"""The sign over a gate that leads to the rehearsal room of a band: an electric guitar. REBUILD=1 art/place.sh hint_band"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("band")

if __name__ == "__main__":
    S.save()
