"""Inks the drawings of a machine straight from its exact model, with the line of the finished drawings, and puts them where the finished ones live.

  python3 art/ink/machine.py spare            build/raw/spare/*.exr -> art/paintover/spare/*.png, then: python3 art/ink/pack.py spare

Machines have neither skin nor cloth: nobody has to draw over them. art/ink/chunks.py cuts their pieces out of the same drawings.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ink  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LINE = dict(ink_rgb=(0x0c, 0x10, 0x16), w_out=1.0, w_form=0.55, w_crease=0.3, color_lines=0.0, noise=0.1)      # half widths, at 144 pixels a cell: the outline comes out 2.6 wide, as on all the others


def one(job):
    src, dst, ss = job
    ink.save(dst, ink.ink(ink.read_passes(src), ss, **LINE))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name")
    ap.add_argument("--clips", default="", help="only these")
    ap.add_argument("--workers", type=int, default=min(8, max(1, (os.cpu_count() or 4) - 1)))
    a = ap.parse_args()
    raw, out = f"{ROOT}/build/raw/{a.name}", f"{ROOT}/art/paintover/{a.name}"
    os.makedirs(out, exist_ok=True)
    clips = [json.load(open(f"{raw}/{f}")) for f in sorted(os.listdir(raw)) if f.endswith(".json") and (not a.clips or f[:-5] in a.clips.split(","))]
    jobs = [(f"{raw}/{c['name']}_{i:02d}.exr", f"{out}/{c['name']}_{i:02d}.png", c["ss"]) for c in clips for i in range(c["count"])]
    with ProcessPoolExecutor(a.workers) as ex:
        list(ex.map(one, jobs, chunksize=2))
    print(a.name, len(jobs), "drawings inked")


if __name__ == "__main__":
    main()
