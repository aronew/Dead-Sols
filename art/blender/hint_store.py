"""The sign over a gate that leads to the department store: a shopping bag with a ribbon. REBUILD=1 art/place.sh hint_store"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("store")

if __name__ == "__main__":
    S.save()
