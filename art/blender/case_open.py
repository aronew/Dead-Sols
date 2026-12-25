"""The case of a find, open: red cloth inside, the lid leans back. REBUILD=1 art/place.sh case_open"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from case import case

if __name__ == "__main__":
    case("case_open", 104.0)
