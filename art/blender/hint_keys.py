"""The sign over a gate that leads to the key room of the parking tower: a key. REBUILD=1 art/place.sh hint_keys"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hints import hint

S = hint("keys")

if __name__ == "__main__":
    S.save()
