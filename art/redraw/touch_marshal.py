"""What fit.py cannot know about the finished drawings of the Signal Marshal, put right in every one of them (marshal.json: "touch").

It works on the numbers of the colours, four times finer than the finished sprite: 0 ground, 1 ink, 2... the rows of the colour file.
"""
import cv2
import numpy as np

LINE = 0.0245                                          # width of an ink line, in cells
THIN = ("again", "stagger", "stunned", "rise")
FLIPS = {}                                             # drawings that look the other way: there the far side is on the left


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def islands(m):
    return cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=4)


def nearest(lb, bad, good):
    _, at = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(at.max() + 1, np.uint8)
    table[at[good]] = lb[good]
    out = lb.copy()
    out[bad] = table[at[bad]]
    return out


def touch(lb, name, k, rows):
    n = {c: 2 + j for j, c in enumerate(rows)}
    lb = lb.copy()
    # 0. the sheet with the broken one has a frayed outer edge: a calm one, except where hair and face are
    if name.rsplit("_", 1)[0] in THIN:
        full = (lb > 0).astype(np.float32)
        calm = cv2.GaussianBlur(full, (0, 0), 0.0125 * k) > 0.5
        fine = cv2.dilate(np.isin(lb, [n[c] for c in ("hair", "hair_shade", "skin", "skin_shade") if c in n]).astype(np.uint8), disc(round(0.02 * k))) > 0
        lb = nearest(lb, calm & (lb == 0) & ~fine, lb > 0)
        lb[~calm & ~fine] = 0
    # 1. ink is a line and never a surface: what lies deeper than a line beside another colour is the dark inside of the coat, as in the drawing beside it
    other = (~np.isin(lb, [1, n["dark"]])).astype(np.uint8)
    lb[(lb == 1) & (cv2.distanceTransform(1 - other, cv2.DIST_L2, 5) > LINE * k * 1.25)] = n["dark"]
    # 2. small crumbs of shadow and of cloth inside one another go
    for turn in range(2):
        bad = np.zeros(lb.shape, bool)
        for colour, least in (("dark", 0.0016), ("coat", 0.0022), ("cloth", 0.0022), ("boot", 0.0018), ("glove", 0.0010), ("lining", 0.0020), ("lining_shade", 0.0030), ("trim_shade", 0.0009), ("skin_shade", 0.0014), ("hair_shade", 0.0012)):
            c, comp, stat, _ = islands(lb == n[colour])
            small = stat[:, 4] < least * k * k
            small[0] = False
            bad |= small[comp]
        lb = nearest(lb, bad, ~bad & (lb > 1))
    # 2b. the line round the outside is whole and even everywhere, also on the sheet that was drawn thinner. Hair and face have their own fine ends
    edge = cv2.distanceTransform((lb > 0).astype(np.uint8), cv2.DIST_L2, 5)
    firm = np.isin(lb, [n[c] for c in ("coat", "cloth", "boot", "glove", "dark", "trim", "trim_shade", "lining", "lining_shade") if c in n])
    lb[(lb > 0) & (edge < LINE * k * 0.92) & firm] = 1
    # 3. the far corner of the coat lies in his own shadow, in every drawing: it would flicker otherwise. Lit is only the near one
    both = np.isin(lb, [n["lining"], n["lining_shade"]])
    c, comp, stat, mid = islands(cv2.morphologyEx(both.astype(np.uint8), cv2.MORPH_CLOSE, disc(2)))
    if c > 1:
        order = [j for j in range(1, c) if stat[j, 4] > 0.003 * k * k]
        if order:
            lead = min(order, key=lambda j: mid[j][0]) if name not in FLIPS else max(order, key=lambda j: mid[j][0])
            for j in range(1, c):
                lb[(comp == j) & both] = n["lining"] if j == lead else n["lining_shade"]
    return lb
