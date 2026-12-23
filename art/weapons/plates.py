"""Turns the approved drawing of a weapon into a plate: the one clean picture of it that is laid into every drawing of the hero.

  python3 art/weapons/plates.py            every plate in plates.json
  python3 art/weapons/plates.py giant      one of them

A plate shows the weapon from the side, flat colours and inner lines only. The line around it is added when it is laid in (lay.py),
so it is equally thick however the weapon is turned. 576 pixels per cell: four times finer than the game's drawings. The plain long
shapes of a sword or a scabbard are redrawn exactly (traced.py), everything else is cut out of the approved drawing.
"""
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image

import guns
import traced

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PX = 576
EXACT = {**traced.SHAPES, **guns.SHAPES}


def rgb(h):
    return np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def lab(im):
    return cv2.cvtColor(im.astype(np.float32), cv2.COLOR_RGB2Lab)


def disc(r):
    n = int(np.ceil(r))
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return (x * x + y * y <= r * r + 0.3).astype(np.uint8)


def label(im, rows, small):
    """0 nothing, 1 ink, 2... the rows of colours."""
    L = lab(im[..., :3].astype(np.float32) / 255)
    lb = np.stack([np.linalg.norm(L - lab(rgb(seen)[None, None])[0, 0], axis=2) for seen, _ in rows]).argmin(0).astype(np.uint8) + 1
    lb[im[..., 3] < 128] = 0
    # islands of a few pixels are only the soft edge of something else
    sure = np.zeros(lb.shape, bool)
    for k in range(len(rows) + 1):
        n, comp, stat, _ = cv2.connectedComponentsWithStats((lb == k).astype(np.uint8), connectivity=8 if k == 1 else 4)
        big = stat[:, 4] >= (small if k else 60)
        big[0] = False
        body = big[comp]
        if k > 1:                                              # and so is a seam one pixel wide between two others
            body &= cv2.morphologyEx((lb == k).astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
        sure |= body
    _, near = cv2.distanceTransformWithLabels((~sure).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(near.max() + 1, np.uint8)
    table[near[sure]] = lb[sure]
    return table[near]


def bare(solid, ink, rim):
    """Its own outline, which goes: lay.py draws a new one, always equally thick."""
    pad = cv2.copyMakeBorder(solid.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=0)
    near = cv2.distanceTransform(pad, cv2.DIST_L2, 5)[1:-1, 1:-1] <= rim
    n, comp = cv2.connectedComponents((ink & near).astype(np.uint8), connectivity=8)
    beside = cv2.dilate((pad == 0).astype(np.uint8), np.ones((3, 3), np.uint8))[1:-1, 1:-1] > 0
    edge = np.unique(comp[ink & beside])
    return np.isin(comp, edge[edge > 0])


def exact(name, spec):
    """A plate made of exact shapes (traced.py): nothing is read from the pixels of the drawing."""
    shapes, k, m = EXACT[name](), PX / spec["cell"], 6
    every = np.concatenate([np.array(p, float) for c, p in shapes if c])
    lo, hi = every.min(0), every.max(0)
    w, h = (np.ceil((hi - lo) * k).astype(int) + 2 * m).tolist()
    pic = np.zeros((h, w, 4), np.uint8)
    for colour, p in shapes:                                   # None: a hole
        r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5)) if colour else (0, 0, 0)
        cv2.fillPoly(pic, [np.round(((np.array(p, float) - lo) * k + m) * 16).astype(np.int32)], (b, g, r, 255 if colour else 0), shift=4)
    if "rim" in spec:
        black = np.array([int(traced.INK[i:i + 2], 16) for i in (5, 3, 1)])
        pic[bare(pic[..., 3] > 0, (pic[..., 3] > 0) & (np.abs(pic[..., :3].astype(int) - black).max(-1) < 3), spec["rim"])] = 0
    cv2.imwrite(f"{HERE}/{name}.png", pic, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    at = lambda p: [round(float((p[i] - lo[i]) * k + m), 1) for i in (0, 1)]
    return dict(size=[w, h], grip=at(spec["grip"]), **{q: at(v) for q, v in spec.get("points", {}).items()})


def make(name, spec):
    if name in EXACT:
        return exact(name, spec)
    im = np.array(Image.open(f"{ROOT}/{spec['from']}").convert("RGBA"))
    if "wider" in spec:                                        # room on the right and below for what lies under it
        im = cv2.copyMakeBorder(im, *spec["wider"], cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    for poly in spec.get("without", []):                       # something that belongs to another plate or is drawn by the game
        cv2.fillPoly(im, [np.array(poly, np.int32)], (0, 0, 0, 0))
    if "taller" in spec:                                       # from x on it is drawn taller about its axis, so that a thin blade still reads in the game
        x, by, axis = spec["taller"]
        M = np.float32([[1, 0, 0], [0, by, axis * (1 - by)]])
        soft = im.astype(np.float32); soft[..., :3] *= soft[..., 3:] / 255
        soft = cv2.warpAffine(soft, M, (im.shape[1], im.shape[0]), flags=cv2.INTER_CUBIC)
        soft[..., :3] /= np.maximum(soft[..., 3:] / 255, 1e-3)
        im = im.copy(); im[:, x:] = np.clip(soft, 0, 255)[:, x:].astype(np.uint8)
    x0, y0, x1, y1 = spec.get("box", [0, 0, im.shape[1], im.shape[0]])
    im = cv2.copyMakeBorder(im[y0:y1, x0:x1], 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))
    rows = [spec.get("ink", ["#171517", "#0c1016"])] + spec["colours"]
    lb = label(im, rows, spec.get("small", 14))
    for poly, to in spec.get("paint", []):                     # a spot that is to have one colour
        cv2.fillPoly(lb, [np.array(poly, np.int32) - (x0 - 4, y0 - 4)], to)
    k = PX / spec["cell"]
    w, h = round(lb.shape[1] * k), round(lb.shape[0] * k)
    score, out = np.full((h, w), -1, np.float32), np.zeros((h, w), np.uint8)
    M = np.float32([[k, 0, 0], [0, k, 0]])
    for j in range(len(rows) + 1):
        m = cv2.GaussianBlur((lb == j).astype(np.float32), (0, 0), 0.9)
        m = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_CUBIC, borderValue=1.0 if j == 0 else 0.0) + (0.04 if j == 1 else 0)
        t = m > score
        out[t], score[t] = j, m[t]
    if spec.get("bolder"):
        out[(cv2.dilate((out == 1).astype(np.uint8), disc(spec["bolder"])) > 0) & (out > 0)] = 1
    under = None
    if "below" in spec:                                        # exact shapes that lie under what was cut out: they run on where the cut-out ends
        under = np.zeros((h, w, 4), np.uint8)
        for colour, p in EXACT[spec["below"]]():
            r, g, b = (int(colour[i:i + 2], 16) for i in (1, 3, 5))
            cv2.fillPoly(under, [np.round((np.array(p, float) - (x0 - 4, y0 - 4)) * k * 16).astype(np.int32)], (r, g, b, 255), shift=4)
    out[bare((out > 0) | (under is not None and under[..., 3] > 0), out == 1, spec.get("rim", 9) + spec.get("bolder", 0))] = 0
    table = np.vstack([[0, 0, 0]] + [rgb(r[1]) for r in rows])
    pic = np.dstack([table[out], out > 0])
    if under is not None:
        pic = np.where((out == 0)[..., None], under.astype(np.float32) / 255, pic)
    cv2.imwrite(f"{HERE}/{name}.png", (pic[..., [2, 1, 0, 3]] * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    at = lambda p: [round((p[0] - x0 + 4) * k, 1), round((p[1] - y0 + 4) * k, 1)]
    return dict(size=[w, h], grip=at(spec["grip"]), **{q: at(v) for q, v in spec.get("points", {}).items()})


if __name__ == "__main__":
    f = f"{HERE}/plates.json"
    specs = json.load(open(f))
    for n in sys.argv[1:] or [k for k in specs if isinstance(specs[k], dict)]:
        specs[n]["plate"] = make(n, specs[n])
        print(n, specs[n]["plate"])
    with open(f, "w") as out:
        out.write("{\n" + ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in specs.items()) + "\n}\n")
