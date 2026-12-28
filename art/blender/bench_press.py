"""The press over the vice of the workbench (bench.py). REBUILD=1 art/place.sh bench_press
A place of its own: x = 0 is the spot for the gun, z = 0 the floor. The game hangs it there and lets it come down bench.STROKE."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bench import GRIP, IRON, RAM, WORN, falls


def head(p):
    p.box(-0.27, 0.27, 1.74, 2.10, RAM + 0.17, RAM + 0.32, IRON)
    p.cyl((0, 1.92, RAM + 0.06), (0, 1.92, RAM + 0.17), 0.10, WORN, 14)
    p.cyl((0, 1.92, RAM), (0, 1.92, RAM + 0.06), 0.17, GRIP, 16)


if __name__ == "__main__":
    falls("bench_press", head)
