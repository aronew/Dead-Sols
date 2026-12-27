"""Tidies the finished drawings of the Backstreet Ronin and lays the exact katana over them again.

  python3 art/redraw/mend_ronin.py walk_03 idle_00       no names: all of them. Needs build/redraw/ronin/labels, which fit.py leaves behind

What it does by rule, for every drawing: all feet stand on one floor, loose crumbs go, the broken dots of a pocket go, the face is lit in one
tone, the pale torn cloth only shows at the hem, the drawn end of the hilt makes way for the exact one, black puddles in the lining become shade.
What only one drawing needs stands in ronin.json: "mends" (as in fit.py), "under" (here the drawing covers the katana), "body" (all but this
outline comes from another drawing) and "same" (one drawing that stands in two moves).
"""
import json
import os
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fit  # noqa: E402

WHO, FLOOR = "ronin", 2.5                              # the soles reach so many finished pixels below the line he stands on
AIR = ["cut_00", "cut_01"]
LABELS, OUT = f"{fit.ROOT}/build/redraw/{WHO}/labels", f"{fit.ROOT}/art/paintover/{WHO}"
F = fit.FINE


def spread(out, bad, good):
    """What is bad takes the colour of the nearest good place."""
    if not bad.any() or not good.any():
        return
    _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    to = np.zeros(near.max() + 1, np.uint8)
    to[near[good]] = out[good]
    out[bad] = to[near[bad]]


def ring(points, shape):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(points, np.float64) * F * 16).astype(np.int32)], 1, shift=4)
    return m > 0


def tidy(out, name, at, win, px, spec):
    n = {c: 2 + j for j, c in enumerate(spec["colours"])}
    of = lambda *c: np.isin(out, [n[x] for x in c])
    k = px * F
    H, W = out.shape
    pt = lambda p: np.array([(p[0] - win[0]) * k, (win[3] - p[1]) * k])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    if name not in AIR:                                # one floor for all of them
        low = np.nonzero((of("cloth", "cloth_shade") | (out == 1)).any(1))[0][-1] + 1
        d = round(win[3] * k + FLOOR * F - low)
        out = cv2.warpAffine(out, np.float32([[1, 0, 0], [0, 1, d]]), (W, H), flags=cv2.INTER_NEAREST)
        of = lambda *c: np.isin(out, [n[x] for x in c])
    # crumbs in the air
    q, comp, stat, _ = cv2.connectedComponentsWithStats((out > 0).astype(np.uint8), connectivity=8)
    big = 1 + np.argmax(stat[1:, 4])
    for j in range(1, q):
        x, y, w, h, size = stat[j]
        here, m = out[y:y + h, x:x + w], comp[y:y + h, x:x + w] == j
        if j != big and size < 0.05 * stat[big, 4] and not (np.isin(here[m], [n["skin"], n["cream"], n["blade"], n["saya"]]).mean() > 0.2):
            here[m] = 0
    q, comp, stat, _ = cv2.connectedComponentsWithStats((out == 0).astype(np.uint8), connectivity=4)      # pinholes between two folds
    out[(stat[:, 4] < 50 * F * F)[comp] & (out == 0)] = 1
    # the face
    head, neck = pt(at["joints"]["top"]), pt(at["joints"]["neck"])
    up = (head - neck) / max(np.linalg.norm(head - neck), 1)
    way = (xx - neck[0]) * up[0] + (yy - neck[1]) * up[1]
    face = (np.hypot(xx - (head[0] + neck[0]) / 2, yy - (head[1] + neck[1]) / 2) < 0.42 * k) & (way > -0.10 * k)
    q, comp, stat, _ = cv2.connectedComponentsWithStats((face & of("cream", "cream_shade") & (way > 0.1 * k)).astype(np.uint8), connectivity=8)
    for j in range(1, q):                              # one plate at the temple; the other pale dabs are the ear or the cheek
        x, y, w, h, size = stat[j]
        s = (slice(max(y - 9, 0), y + h + 9), slice(max(x - 9, 0), x + w + 9))
        m = comp[s] == j
        near = (cv2.dilate(m.astype(np.uint8), fit.disc(8)) > 0) & ~m & (out[s] != 1)
        if size < 60 * F * F and near.any() and np.isin(out[s][near], [n["skin"], n["skin_shade"], n["cream"]]).mean() > 0.3:
            out[s][m] = n["skin"]
    bad = face & of("skin_shade", "rag")
    skin = of("skin")
    # only what lies in the face, not a lit edge of the hair
    q, comp, stat, _ = cv2.connectedComponentsWithStats(bad.astype(np.uint8), connectivity=8)
    hair = of("hair", "hair_shade")
    for j in range(1, q):
        x, y, w, h, _ = stat[j]
        s = (slice(max(y - 13, 0), y + h + 13), slice(max(x - 13, 0), x + w + 13))
        m = comp[s] == j
        near = cv2.dilate(m.astype(np.uint8), fit.disc(12)) > 0
        out[s][m] = n["skin"] if (near & skin[s]).sum() > 0.5 * (near & hair[s]).sum() else n["hair"]
    # dabs of skin on the red lining
    q, comp, stat, _ = cv2.connectedComponentsWithStats(of("skin", "skin_shade").astype(np.uint8), connectivity=8)
    for j in range(1, q):
        x, y, w, h, size = stat[j]
        if size < 160 * F * F:
            s = (slice(max(y - 4, 0), y + h + 4), slice(max(x - 4, 0), x + w + 4))
            m = comp[s] == j
            edge = (cv2.dilate(m.astype(np.uint8), fit.disc(4)) > 0) & ~m
            if np.isin(out[s][edge], [n["lining"], n["lining_shade"]]).mean() > 0.35:
                out[s][m] = n["lining"]
            elif size < 40 * F * F and np.isin(out[s][edge], [n["hair"], n["hair_shade"]]).mean() > 0.5:
                out[s][m] = n["hair"]
    # the torn hem is the only pale place
    waist = pt(at["joints"]["waist"])[1]
    spread(out, of("rag") & (yy < waist), ~of("rag") & (out > 1))
    spread(out, of("blade", "white") & (yy > waist), ~of("blade", "white") & (out > 1))
    low = yy > waist                                   # the trousers are of one cloth
    out[low & of("shirt", "hair")] = n["cloth"]
    out[low & of("shirt_shade", "hair_shade")] = n["cloth_shade"]
    # the drawn end of the hilt
    if name[:4] in ("walk", "idle"):
        g, c = pt(at["guard"]), pt(at["cap"])
        a = (g - c) / np.linalg.norm(g - c)
        t, s = (xx - g[0]) * a[0] + (yy - g[1]) * a[1], np.abs((xx - g[0]) * a[1] - (yy - g[1]) * a[0])
        out[(t > 0.28 * k) & (t < 0.66 * k) & (s < 0.085 * k) & of("coat", "coat_shade", "rag", "skin_shade", "skin", "shirt", "hair", "lining_shade")] = n["saya"]
    # puddles of black below the belt
    hole = cv2.morphologyEx((out == 1).astype(np.uint8), cv2.MORPH_OPEN, fit.disc(7)) > 0
    hole = (cv2.dilate(hole.astype(np.uint8), fit.disc(2)) > 0) & (out == 1) & (yy > waist) & (yy < pt([0, 0.32])[1])
    hole &= cv2.dilate(of("cream", "cream_shade", "skin", "blade", "saya").astype(np.uint8), fit.disc(20)) == 0
    spread(out, hole, of("coat_shade", "cloth_shade"))
    return out


def dots(out, name, spec):
    """Dots and dashes of the line on the coat, the shirt and the trousers go."""
    n = {c: 2 + j for j, c in enumerate(spec["colours"])}
    q, comp, stat, _ = cv2.connectedComponentsWithStats((out == 1).astype(np.uint8), connectivity=8)
    small = np.zeros(q, bool)
    boxes = spec.get("tidy", {}).get(name.rsplit("_", 1)[0], [])
    for j in range(1, q):
        x, y, w, h, size = stat[j]
        inside = any(x > b[0] * F and y > b[1] * F and x + w < b[2] * F and y + h < b[3] * F for b in boxes)
        if (size < 34 * F * F or inside):
            m = comp[y:y + h, x:x + w] == j
            s = (slice(max(y - 5, 0), y + h + 5), slice(max(x - 5, 0), x + w + 5))
            edge = (cv2.dilate((comp[s] == j).astype(np.uint8), fit.disc(4)) > 0) & (out[s] != 1)
            small[j] = np.isin(out[s][edge], [n[c] for c in ("coat", "coat_shade", "shirt", "shirt_shade", "cloth", "cloth_shade")]).mean() > 0.97
    spread(out, small[comp], out > 1)
    return out


def lay(names):
    spec = fit.spec_of(WHO)
    poses = json.load(open(f"{OUT}/poses.json"))
    table = np.stack([np.zeros(3), fit.rgb(spec["ink"][1])] + [fit.rgb(r[1]) for r in spec["colours"].values()]).astype(np.float32)
    done = {}

    def tidied(name):
        if name not in done:
            clip, i = name.rsplit("_", 1)
            at, win, px = poses[clip]["anchors"][int(i)], poses[clip]["window"], poses[clip]["px"]
            out = tidy(np.load(f"{LABELS}/{name}.npz")["out"].copy(), name, at, win, px, spec)
            if name in spec.get("body", {}):
                other, points = spec["body"][name]
                out = np.where(ring(points, out.shape), out, tidied(other))
            done[name] = dots(fit.mend(out, spec, name, px), name, spec)
        return done[name].copy()

    for name in names:
        kept, out = np.load(f"{LABELS}/{name}.npz"), tidied(name)
        counts, pic = kept["counts"].copy(), kept["pic"].astype(np.float32)
        for points in spec.get("under", {}).get(name, []):
            hide = cv2.resize(ring(points, out.shape).astype(np.uint8), counts.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
            counts &= ~hide
        done_ = fit.lay_steel(out, table, pic, counts, kept["beside"], spec["steel"], spec, poses[name.rsplit("_", 1)[0]]["px"])
        q, comp, stat, _ = cv2.connectedComponentsWithStats((done_[..., 3] > 0.02).astype(np.uint8), connectivity=8)      # crumbs beside the scabbard
        done_[(stat[:, 4] < 60)[comp] & (comp > 0)] = 0
        fit.ink.save(f"{OUT}/{name}.png", done_)
        for twin, first in spec.get("same", {}).items():
            if first == name:
                shutil.copyfile(f"{OUT}/{name}.png", f"{OUT}/{twin}.png")


if __name__ == "__main__":
    every = sorted(f[:-4] for f in os.listdir(LABELS))
    wanted = [n for n in every if not sys.argv[1:] or n in sys.argv[1:] or n.rsplit("_", 1)[0] in sys.argv[1:]]
    with ProcessPoolExecutor(3) as ex:
        list(ex.map(lay, [wanted[k::3] for k in range(3)]))
