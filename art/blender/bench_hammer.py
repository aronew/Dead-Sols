"""The hammer that falls on the anvil of the workbench (bench.py). REBUILD=1 art/place.sh bench_hammer
A place of its own: x = 0 is the spot for the sword, z = 0 the floor. The game hangs it there and lets it come down bench.STROKE."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import IRON, RAM, WORN, falls


def head(p):
    p.box(-0.29, 0.29, 1.72, 2.10, RAM + 0.09, RAM + 0.32, IRON)
    p.box(-0.21, 0.21, 1.76, 2.06, RAM, RAM + 0.09, WORN)
    p.mark([(-0.29, RAM + 0.265), (0.29, RAM + 0.265), (0.29, RAM + 0.295), (-0.29, RAM + 0.295)], 1.72, WORN)


if __name__ == "__main__":
    falls("bench_hammer", head)
