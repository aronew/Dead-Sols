"""Inks an exact model straight into finished drawings: the way for machines, whose render needs nobody to draw it again.

  art/render.sh runner; python3 art/ink/exact.py runner; python3 art/ink/pack.py runner        [clip,clip after the name: only these]

The drawings go to art/paintover/<name>/, where pack.py and chunks.py look for them, with the line of the painted figures: an even,
nearly black outline, thinner lines inside. Whatever was painted there by hand is replaced.
"""
import glob
import json
import os
import re
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ink  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINE = dict(ink_rgb=(0x0c, 0x10, 0x16), w_out=1.60, w_form=1.05, w_crease=0.72, color_lines=0.0, noise=0.0, crease_deg=24, depth_jump=0.09)
# where a machine has its own: more and smaller parts want a finer line inside
OWN = dict(runner=dict(ink_rgb=(0x0c, 0x0e, 0x15), w_out=1.50, w_form=.88, w_crease=.62, crease_deg=20, depth_jump=.07),
           porter=dict(w_out=1.45, w_form=.88, w_crease=.62))
SPECK = 14                                               # crumbs of colour smaller than this, in pixels, fall away


def one(job):
    who, src, out, ss = job
    if os.path.exists(src) and (not os.path.exists(out) or os.path.getmtime(out) < max(os.path.getmtime(src), os.path.getmtime(__file__), os.path.getmtime(ink.__file__))):
        q = ink.ink(ink.read_passes(src), ss, **dict(LINE, **OWN.get(who, {})))
        n, spots, size, _ = cv2.connectedComponentsWithStats((q[..., 3] > .02).astype(np.uint8), connectivity=8)
        for k in range(1, n):
            if size[k, cv2.CC_STAT_AREA] < SPECK:
                q[spots == k] = 0
        ink.save(out, q)
        return 1
    return 0


def main():
    who, only = sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None
    raw, to = f"{ROOT}/build/raw/{who}", f"{ROOT}/art/paintover/{who}"
    os.makedirs(to, exist_ok=True)
    jobs, keep = [], set()
    for f in sorted(glob.glob(f"{raw}/*.json")):
        c = json.load(open(f))
        for i in range(c["count"]):
            keep.add(f"{c['name']}_{i:02d}.png")
            if not only or c["name"] in only:
                jobs.append((who, f"{raw}/{c['name']}_{i:02d}.exr", f"{to}/{c['name']}_{i:02d}.png", c["ss"]))
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as ex:
        n = sum(ex.map(one, jobs, chunksize=4))
    if not only:                                         # drawings a shorter clip no longer has
        for f in os.listdir(to):
            if re.fullmatch(r"\w+_\d\d\.png", f) and f not in keep:
                os.remove(f"{to}/{f}")
    print(who, n, "drawings inked")


if __name__ == "__main__":
    main()
