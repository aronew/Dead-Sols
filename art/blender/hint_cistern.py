"""The sign over a gate that leads to the storm drain: three waves under an arch. REBUILD=1 art/place.sh hint_cistern"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("cistern")

if __name__ == "__main__":
    S.save()
