"""Inks a folder of raw passes and packs them into sprite pages plus one JSON the game reads.

  python3 art/ink/pack.py build/raw/hero game/art/hero --name hero

Each frame stores where it sits relative to the character's feet, how many ticks it is
held, and anchor points (scarf, hand, blade tip) so effects can attach to the drawing.
If art/paintover/<name>/<clip>_<nn>.png exists it replaces the rendered frame, which is
how hand-painted fixes from Krita get into the game.
"""
import argparse
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ink  # noqa: E402


def one(job):
    """One finished drawing, cropped. Kept in build/ink so a repack only inks what changed."""
    path, ss, opts, over, keep = job
    painted = bool(over) and os.path.exists(over)
    src = over if painted else path
    key = json.dumps([src, os.path.getmtime(src), os.path.getmtime(ink.__file__), os.path.getmtime(__file__), ss, opts], sort_keys=True)
    if os.path.exists(keep):
        z = np.load(keep)
        if str(z["key"]) == key:
            return z["crop"], int(z["x"]), int(z["y"])
    if painted:
        import cv2
        im = cv2.imread(over, cv2.IMREAD_UNCHANGED)
        rgba = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    else:
        rgba = ink.ink(ink.read_passes(path), ss, **opts)
    a = rgba[..., 3] > 1 / 255
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    if len(ys) == 0:
        raise SystemExit(f"{path}: empty frame")
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    if y0 == 0 or x0 == 0 or y1 == rgba.shape[0] or x1 == rgba.shape[1]:
        print("warning: drawing touches the image edge:", path)
    crop = rgba[y0:y1, x0:x1]
    # Bleed colour under transparent pixels so bilinear sampling never pulls in black.
    import cv2
    rgb, al = crop[..., :3].copy(), crop[..., 3]
    blur = cv2.blur(np.dstack([rgb * al[..., None], al]), (5, 5))
    rgb = np.where(al[..., None] > 0.004, rgb, blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
    crop = (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + 0.5).astype(np.uint8)
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    np.savez_compressed(keep, key=key, crop=crop, x=x0, y=y0)
    return crop, int(x0), int(y0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out")
    ap.add_argument("--name", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--page", type=int, default=2048)
    ap.add_argument("--opts", default="{}")
    a = ap.parse_args()
    opts = json.loads(a.opts)
    clips = [json.load(open(f)) for f in sorted(glob.glob(f"{a.raw}/*.json"))]
    if not clips:
        raise SystemExit(f"no clips in {a.raw}")
    jobs, where = [], []
    for c in clips:
        for i in range(c["count"]):
            over = f"art/paintover/{a.name}/{c['name']}_{i:02d}.png"
            jobs.append((f"{a.raw}/{c['name']}_{i:02d}.exr", c["ss"], opts, over, f"build/ink/{a.name}/{c['name']}_{i:02d}.npz"))
            where.append((c, i))
    with ProcessPoolExecutor(a.workers) as ex:
        ims = list(ex.map(one, jobs, chunksize=2))

    # Shelf packing, tallest first.
    pad, P = 2, a.page
    order = sorted(range(len(ims)), key=lambda k: -ims[k][0].shape[0])
    pages, spots = [], {}
    x = y = shelf = 0
    page = -1
    for k in order:
        h, w = ims[k][0].shape[:2]
        if w + pad > P or h + pad > P:
            raise SystemExit(f"frame {jobs[k][0]} is {w}x{h}, larger than a {P} page")
        if page < 0 or x + w + pad > P:
            x, y = 0, y + shelf
            shelf = 0
        if page < 0 or y + h + pad > P:
            pages.append(np.zeros((P, P, 4), np.uint8))
            page += 1
            x = y = shelf = 0
        pages[page][y:y + h, x:x + w] = ims[k][0]
        spots[k] = (page, x, y, w, h)
        x += w + pad
        shelf = max(shelf, h + pad)

    os.makedirs(a.out, exist_ok=True)
    import cv2
    names = []
    for i, pg in enumerate(pages):
        used = max(s[2] + s[4] for s in spots.values() if s[0] == i)
        pg = pg[:min(P, (used + 7) // 4 * 4)]
        fn = f"{a.name}_{i}.png"
        names.append(fn)
        # Godot may be open and watching: never leave a gap where the picture is missing, and leave equal pictures alone.
        old = cv2.imread(f"{a.out}/{fn}", cv2.IMREAD_UNCHANGED)
        new = cv2.cvtColor(pg, cv2.COLOR_RGBA2BGRA)
        if old is None or old.shape != new.shape or (old != new).any():
            cv2.imwrite(f"{a.out}/.{fn}", new, [cv2.IMWRITE_PNG_COMPRESSION, 9])
            os.replace(f"{a.out}/.{fn}", f"{a.out}/{fn}")
    for f in glob.glob(f"{a.out}/{a.name}_*.png"):
        if os.path.basename(f) not in names:
            os.remove(f)                             # a page left over from a bigger sheet
    out = dict(px=clips[0]["px"], pages=names, clips={})
    for k, (c, i) in enumerate(where):
        cl = out["clips"].setdefault(c["name"], dict(loop=c["loop"], events=c["events"], frames=[]))
        pg, sx, sy, w, h = spots[k]
        x0, z0, x1, z1 = c["window"]
        fr = dict(p=pg, r=[sx, sy, w, h], o=[round(ims[k][1] + x0 * c["px"], 2), round(ims[k][2] - z1 * c["px"], 2)],
                  d=c["anchors"][i]["dur"])
        for key, v in c["anchors"][i].items():
            if isinstance(v, list):
                fr[key] = [round(v[0], 3), round(-v[1], 3)]   # cells, y down
        cl["frames"].append(fr)
    json.dump(out, open(f"{a.out}/.{a.name}.json", "w"), separators=(",", ":"))
    os.replace(f"{a.out}/.{a.name}.json", f"{a.out}/{a.name}.json")
    print(a.name, len(ims), "frames on", len(pages), "pages")


if __name__ == "__main__":
    main()
