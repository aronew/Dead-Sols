"""The board on posts that points down: the road goes on further below. REBUILD=1 art/place.sh sign_down"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from signs import sign

S = sign("down")

if __name__ == "__main__":
    S.save()
