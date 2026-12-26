#!/usr/bin/env python3
"""where.py X0 X1 Y0 Y1 DEPTH [FLOOR]

Where a thing of the reference picture has to stand in the room, so that the first picture of the room shows it in the same spot.
X0 X1 Y0 Y1: its box in the reference picture, as shares (x from the left, y from the top). DEPTH: how far behind the hero it is to
stand (0: where she runs, 60: far behind, -1.5: the front edge of the floor). FLOOR: the height of the floor she stands on (0).
Prints x from, x to, z from, z to in cells, and how large it is there.

The first picture of a room shows x 0 to 23.1. The reference's floor lies at 87 % of the picture's height, ours at 76 % (FEET in main.gd), so everything
above the floor is taken 0.87 as large, round its own middle."""
import sys
F = 0.76 / 0.87
def where(x0, x1, y0, y1, deep, floor=0.0, wide=23.1, high=13.0, cam=11.55):
    k = (16 + deep) / 16
    mid = (x0 + x1) / 2; half = (x1 - x0) / 2 * F * (1672 / 941) / (wide / high)
    X = [cam + (mid + s * half - 0.5) * wide * k for s in (-1, 1)]
    eye = floor + (0.76 - 0.5) * high
    Z = [eye + (0.5 - y * F) * high * k for y in (y1, y0)]
    return X[0], X[1], Z[0], Z[1]
if __name__ == "__main__":
    a = [float(v) for v in sys.argv[1:]]
    if len(a) < 5: sys.exit(__doc__)
    x0, x1, z0, z1 = where(*a[:6])
    print(f"x {x0:.1f} to {x1:.1f}   z {z0:.1f} to {z1:.1f}   ({x1 - x0:.1f} wide, {z1 - z0:.1f} high, drawn {16 / (16 + a[4]):.2f} as large)")
