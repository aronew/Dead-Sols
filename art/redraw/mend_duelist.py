"""What fit.py cannot know about the finished drawings of the Glass Duelist, put right in every one of them (duelist.json: "mend").

It works on the numbers of the colours, four times finer than the finished sprite: 0 ground, 1 ink, 2... the rows of the colour file.
fit.py leaves the untouched numbers in build/redraw/duelist/labels, so that the mends can be laid on again without cutting anything out anew:

  python3 art/redraw/mend_duelist.py idle_00 walk_03        no names: all of them
"""
import glob
import os
import shutil
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEPT = f"{ROOT}/build/redraw/duelist/labels"
SPECK = dict(cream=0.0012, cream_shade=0.0014, cream_deep=0.0014, suit=0.0010, suit_shade=0.0016, skin=0.0006, skin_shade=0.0006, hair=0.0014,
             hair_shade=0.0022, gold=0.0008, gold_shade=0.0010, glass=0.0004, white=0.00002)      # smaller islands of a colour are slips, in square cells
CREAMS = ("cream", "cream_shade", "cream_deep", "skin", "skin_shade")


def islands(m, by=4):
    return cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=by)


def near_of(lb, bad, good):
    """Every pixel of bad gets the colour of the nearest one that is good."""
    if not bad.any() or not good.any():
        return lb
    _, at = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(at.max() + 1, np.uint8)
    table[at[good]] = lb[good]
    out = lb.copy()
    out[bad] = table[at[bad]]
    return out


def beside(p, a, b):
    """How far a point is from the line between two others, and where along it: 0 at a, 1 at b."""
    d = b - a
    u = float(np.dot(p - a, d) / max(np.dot(d, d), 1e-9))
    return float(np.hypot(*(p - a - d * min(max(u, 0.0), 1.0)))), u


def hair(lb, rows, k, head, low):
    """Her hair is nearly as pale as the ground of the sheets: what was taken for a hole in it is hair, also where its outline has a small break."""
    own = [2 + rows.index("hair"), 2 + rows.index("hair_shade")]
    wide = np.pad(lb, 60)                                 # so that the ground goes all the way round
    for r in (0, round(0.012 * k), round(0.024 * k)):
        ball = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
        shut = cv2.morphologyEx((wide > 0).astype(np.uint8), cv2.MORPH_CLOSE, ball)
        n, comp, _, _ = islands(shut == 0)
        out = cv2.dilate((comp == comp[0, 0]).astype(np.uint8), ball) > 0
        n, comp, stat, mid = islands((wide == 0) & ~out)
        far, near = cv2.distanceTransformWithLabels((wide <= 1).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        table = np.zeros(near.max() + 1, np.uint8)
        table[near[wide > 1]] = wide[wide > 1]
        deep = cv2.distanceTransform((wide == 0).astype(np.uint8), cv2.DIST_L2, 5)
        for j in range(1, n):
            if mid[j][1] - 60 > low[1] or np.hypot(*(mid[j] - 60 - head)) > 1.15 * k:
                continue
            m = comp == j
            if np.isin(table[near[m]], own).mean() > 0.6 and (r == 0 or deep[m].max() > r):      # not the narrow end between two locks
                wide[m] = own[0]
    return wide[60:-60, 60:-60].copy()


def temple(lb, rows, k, head):
    """The short hair in front of her ear is one small patch in its shade in every drawing."""
    n, comp, stat, mid = islands(np.isin(lb, [0, 2 + rows.index("hair"), 2 + rows.index("hair_shade")]))
    near = np.hypot(*(mid - head).T) < 0.075 * k
    near &= (stat[:, 4] > 0.0002 * k * k) & (stat[:, 4] < 0.0036 * k * k)
    near[0] = False
    lb[near[comp]] = 2 + rows.index("hair_shade")
    return lb


def specks(lb, rows, k, head):
    for turn in range(2):
        bad = np.zeros(lb.shape, bool)
        for j, name in enumerate(rows):
            n, comp, stat, mid = islands(lb == j + 2)
            small = stat[:, 4] < SPECK[name] * k * k
            if name == "hair_shade":                       # see temple
                small &= np.hypot(*(mid - head).T) > 0.09 * k
            small[0] = False
            bad |= small[comp]
        n, comp, stat, _ = islands(lb == 1, 8)         # a crumb of ink that hangs on no line
        small = stat[:, 4] < 0.0004 * k * k
        small[0] = False
        bad |= small[comp]
        lb = near_of(lb, bad, ~bad & (lb > 0))
    return lb


def sleeves(lb, rows, k, bones, but):
    """Her sleeves and gloves are dark in all drawings. On two sheets the image model has put a pale stripe on them, and brown knuckles."""
    out = lb.copy()
    n, comp, stat, mid = islands(np.isin(lb, [2 + rows.index(c) for c in CREAMS]))
    for j in range(1, n):
        big = stat[j, 4] / (k * k)
        if not 0.0002 < big < 0.024 or j in [comp[round(p[1]), round(p[0])] for p in but]:
            continue
        m = comp == j
        for far, (elbow, wrist) in reversed(list(enumerate(bones))):
            d, u = beside(mid[j], elbow, wrist)
            off = np.hypot(*(mid[j] - wrist)) / k
            if d > 0.085 * k or (lb[m] == 2 + rows.index("cream_deep")).mean() > 0.8:      # the inside of her cape
                continue
            if -0.35 < u < 0.70 and off > 0.105 and (big < 0.0045 or not far) or u > 0.87 and big < 0.0040 and off < 0.16:
                out[m] = 2 + rows.index("suit")
                break
            if far and 0.70 <= u < 0.88 and big > 0.0045:                 # the cuff behind her back is lit in all drawings
                out[m & (lb == 2 + rows.index("cream_shade"))] = 2 + rows.index("cream")
                break
    return out


def gaps(lb, k):
    """Holes so small that nothing shows through them but a pale dot."""
    n, comp, stat, _ = islands(lb == 0)
    small = stat[:, 4] < 0.0022 * k * k
    small[0] = False
    return near_of(lb, small[comp], lb > 0)


STAYS = {}                                             # name: points of pale islands beside an arm that are no part of it
BY_HAND = {
    "stunned_01": [(CREAMS, "none", [(0.27, 1.03), (0.385, 1.03), (0.385, 0.812), (0.27, 0.800)])],      # a ghost of the jacket below her arm
}                                           # name: [(colours or *, colour, points of an outline in cells from her feet)]


def by_hand(lb, rows, name, px):
    number = {"none": 0, "ink": 1} | {c: 2 + j for j, c in enumerate(rows)}
    for was, to, points in BY_HAND.get(name, []):
        m = np.zeros(lb.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array([px(p) for p in points]) * 16).astype(np.int32)], 1, shift=4)
        every = list(number.values()) if was == "*" else [number[c] for c in ([was] if isinstance(was, str) else was)]
        lb[(m > 0) & np.isin(lb, every)] = number[to]
    return lb


def mend(whole, clip, i, mark, win, k, rows, keep=True):
    """whole: the drawing. mark: the named points of the pose. win, k: its window and how many pixels a cell has."""
    if keep:
        os.makedirs(KEPT, exist_ok=True)
        np.savez_compressed(f"{KEPT}/{clip}_{i:02d}.npz", out=whole)
    yy, xx = np.nonzero(whole.any(1))[0], np.nonzero(whole.any(0))[0]
    y0, y1, x0, x1 = max(yy[0] - 9, 0), yy[-1] + 10, max(xx[0] - 9, 0), xx[-1] + 10
    lb = whole[y0:y1, x0:x1]                              # only the part with the figure on it
    px = lambda p: np.array([(p[0] - win[0]) * k - x0, (win[3] - p[1]) * k - y0])
    j = mark["joints"]
    lb = hair(lb, rows, k, px(mark["head"]), px(mark["neck"]))
    name = f"{clip}_{i:02d}"
    if name[:4] in ("idle", "walk", "wind", "lung") or name in ("stuck_00", "stuck_01", "stuck_02", "stuck_03"):
        lb = sleeves(lb, rows, k, [(px(j["elbow" + s]), px(j["wrist" + s])) for s in ("NF" if name[:4] in ("idle", "walk") else "N")], [px(p) for p in STAYS.get(name, [])])
    if clip != "turn":
        lb = temple(lb, rows, k, px(mark["head"]))
    lb = specks(lb, rows, k, px(mark["head"]))
    lb = gaps(lb, k)
    lb = by_hand(lb.copy(), rows, name, px)
    out = whole.copy()
    out[y0:y1, x0:x1] = lb
    return out


SAME = {"guard_00": "step_04", "rise_00": "up_01", "rise_01": "up_02", "stagger_01": "stunned_00"}       # drawn once, used twice


def main():
    import fit
    spec = fit.spec_of("duelist")
    rows = list(spec["colours"])
    table = np.stack([np.zeros(3), fit.rgb(spec["ink"][1])] + [fit.rgb(r[1]) for r in spec["colours"].values()]).astype(np.float32)
    for f in sorted(glob.glob(KEPT + "/*.npz")):
        name = os.path.basename(f)[:-4]
        if sys.argv[1:] and name not in sys.argv[1:]:
            continue
        clip, i = name[:-3], int(name[-2:])
        mt = fit.clip_meta("duelist", clip)
        win, px = mt["window"], mt["px"]
        out = mend(np.load(f)["out"], clip, i, mt["anchors"][i], win, px * fit.FINE, rows, False)
        done = fit.ink.down(table[out], (out > 0).astype(np.float32), fit.FINE)
        parts = mt["anchors"][i].get("exact")
        if parts:
            done = fit.draw_exact(done, parts, spec, win, px, fit.ink.read_passes(f"{ROOT}/build/raw/duelist/{name}.body.exr"), px * mt["ss"],
                                  low=0.0 if clip in spec.get("stuck", []) else None)
        fit.ink.save(f"{ROOT}/art/paintover/duelist/{name}.png", done)
    for to, of in SAME.items():
        shutil.copyfile(f"{ROOT}/art/paintover/duelist/{of}.png", f"{ROOT}/art/paintover/duelist/{to}.png")


if __name__ == "__main__":
    main()
