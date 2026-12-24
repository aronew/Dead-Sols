#!/usr/bin/env python3
"""sheet.py FILE.json OUT.png [--colours cyan] [--on "#123a50"] [--high 300] [--turns 0,30,…] [--cols 6] [--near] [--below 0]: a solid from many sides on one sheet."""
import argparse, json, cv2, numpy as np
from figure import draw, turned
ap = argparse.ArgumentParser(); ap.add_argument("file"); ap.add_argument("out"); ap.add_argument("--colours", default="cyan"); ap.add_argument("--on", default="#123a50"); ap.add_argument("--high", type=int, default=300)
ap.add_argument("--turns", default=",".join(str(a) for a in range(0, 360, 30))); ap.add_argument("--cols", type=int, default=6); ap.add_argument("--near", action="store_true"); ap.add_argument("--below", type=float, default=0); ap.add_argument("--thick", type=float, default=.005)
a = ap.parse_args(); f = json.load(open(a.file)); P = np.array(f["points"], float); r = np.hypot(P[:, 0], P[:, 1]).max() + .03
z = [turned(f, 0, a.below)[:, 2], turned(f, 90, a.below)[:, 2], turned(f, 180, a.below)[:, 2], turned(f, 270, a.below)[:, 2]]; lo, hi = min(v.min() for v in z) - .04, max(v.max() for v in z) + .04
tiles = []
for t in map(float, a.turns.split(",")):
    img, _ = draw(f, a.colours, a.on, a.high, t, near=a.near, below=a.below, box=(-r, r, lo, hi), check=False, thick=a.thick); img = img.astype(np.uint8).copy()
    cv2.putText(img, f"{t:.0f}", (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); tiles.append(cv2.copyMakeBorder(img, 1, 1, 1, 1, cv2.BORDER_CONSTANT))
while len(tiles) % a.cols: tiles.append(np.zeros_like(tiles[0]))
out = np.vstack([np.hstack(tiles[i:i + a.cols]) for i in range(0, len(tiles), a.cols)]); cv2.imwrite(a.out, cv2.cvtColor(out, cv2.COLOR_RGB2BGR)); print(a.out, out.shape)
