"""The sign over a gate that leads to the old theatre: a paper moon between curtains. REBUILD=1 art/place.sh hint_theatre"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("theatre")

if __name__ == "__main__":
    S.save()
