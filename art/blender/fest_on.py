"""The store for festival floats: the lit sign over the platform on a storey where a way leads aside. See park_on.py and fest.py."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fest as T
from park_on import sign_on

if __name__ == "__main__":
    sign_on("fest_on", 68, T.BEAM).save()
