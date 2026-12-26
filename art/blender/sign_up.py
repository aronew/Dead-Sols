"""The board on posts that points up: the road goes on further above. REBUILD=1 art/place.sh sign_up"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from signs import sign

S = sign("up")

if __name__ == "__main__":
    S.save()
