#!/usr/bin/env python3
"""crop.py PICTURE OUT x0 x1 y0 y1 (pixels) TIMES : enlarges a part of the reference picture (Lanczos)."""
import sys, cv2
p, out, x0, x1, y0, y1, t = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:8])
im = cv2.imread(p); x0, x1, y0, y1 = map(int, (x0, x1, y0, y1)); c = im[y0:y1, x0:x1]
cv2.imwrite(out, cv2.resize(c, None, fx=t, fy=t, interpolation=cv2.INTER_LANCZOS4)); print(out, c.shape, "x", t)
