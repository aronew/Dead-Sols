"""A quick look at poses, straight from the scripts: small renders, with the weapon in her hands and the way of its tip in red.

  python3 art/preview.py hero_giant atk1,atk2 look.png            8 drawings in a row
  python3 art/preview.py hero_giant run look.png --cols 5 --window=-3,-0.4,2,2.8
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f"{ROOT}/art/weapons")
import lay  # noqa: E402

GROUND = np.array([0xAA, 0xB8, 0xAF], np.float32) / 255


def one(job):
    out, clip, i, tips = job
    m = json.load(open(f"{out}/{clip}.json"))
    a = lay.rough(f"{out}/{clip}_{i:02d}.exr", m, i)
    im = ((a[..., :3] * a[..., 3:] + GROUND * (1 - a[..., 3:]))[..., ::-1] * 255).clip(0, 255).astype(np.uint8).copy()
    x0, _, _, z1 = m["window"]
    px, at = m["px"], m["anchors"][i]
    spot = lambda q: (int((q[0] - x0) * px), int((z1 - q[1]) * px))
    cv2.line(im, (0, int(z1 * px)), (im.shape[1], int(z1 * px)), (120, 140, 130), 1)
    way = [spot(t) for t in tips[:i + 1]]
    for p, q in zip(way, way[1:]):
        cv2.line(im, p, q, (60, 60, 220), 1, cv2.LINE_AA)
    miss = f" MISS {at['miss']:.2f}" if at.get("miss", 0) > 0.03 else ""
    cv2.putText(im, f"{clip} {i}  t{at['t']:.0f} +{at['dur']}{miss}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (30, 30, 30), 1, cv2.LINE_AA)
    return im


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("who"); ap.add_argument("clips"); ap.add_argument("picture")
    ap.add_argument("--cols", type=int, default=8)
    ap.add_argument("--px", type=int, default=72)
    ap.add_argument("--window", default="-3.2,-0.4,3.2,3.6")
    ap.add_argument("--keep", action="store_true", help="only lay the weapons in again")
    a = ap.parse_args()
    out = f"{ROOT}/build/raw/_look_{a.who}"
    os.makedirs(out, exist_ok=True)
    tool = subprocess.run(["bash", "-c", f". {ROOT}/art/find_tools.sh; echo $BLENDER"], capture_output=True, text=True).stdout.strip()

    def render(k):
        r = subprocess.run([tool, "-b", "--factory-startup", "-P", f"{ROOT}/art/blender/render_sprites.py", "--", a.who, "--quick", "--out", out, "--clips", a.clips,
                            "--share", f"{k}/{n}", "--px", str(a.px), "--ss", "2", "--threads", "1", f"--window={a.window}"], capture_output=True, text=True)
        if f"clip {clips[-1]} " not in r.stdout:
            print("failed:", *(r.stdout + r.stderr).splitlines()[-12:], sep="\n")
    clips, n = a.clips.split(","), os.cpu_count() or 4
    if not a.keep:
        with ThreadPoolExecutor(n) as ex:
            list(ex.map(render, range(n)))
    jobs, rows = [], []
    for c in clips:
        m = json.load(open(f"{out}/{c}.json"))
        jobs.append([(out, c, i, [q.get("tip", [0, 0]) for q in m["anchors"]]) for i in range(m["count"])])
    with ProcessPoolExecutor(4) as ex:
        ims = list(ex.map(one, [j for row in jobs for j in row]))
    for row in jobs:
        line, ims = ims[:len(row)], ims[len(row):]
        while len(line) % a.cols:
            line.append((np.ones_like(line[0]) * (GROUND[::-1] * 255)).astype(np.uint8))
        rows += [np.hstack(line[k:k + a.cols]) for k in range(0, len(line), a.cols)]
    cv2.imwrite(a.picture, np.vstack(rows))
    print(a.picture, np.vstack(rows).shape)


if __name__ == "__main__":
    main()
