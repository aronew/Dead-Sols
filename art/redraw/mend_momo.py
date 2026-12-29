"""What fit.py cannot know about the finished drawings of Momo (momo.json: "mend"), and every picture of her that is made of them.

fit.py lays each of the twenty-four drawings on its pose once. mend() keeps what it found: the numbers of the colours, four times finer than the
finished sprite (0 ground, 1 ink, 2... the rows of the colour file). From there on:

  python3 art/redraw/mend_momo.py keys                    mends the drawings by hand -> art/paintover/momo/keys/*.png
  python3 art/redraw/mend_momo.py arm [clips]             inks the machine arm out of the renders (build/raw/momo/*.exr) -> build/redraw/momo/arm
  python3 art/redraw/mend_momo.py [clips or pictures]     bends each drawing into its pictures, lays the arm over and behind it -> art/paintover/momo

momo_bends.json (art/blender/bends_momo.py) says which drawing a picture is bent out of, and where her bones and her hair are in both. The arm is never
bent, it is an exact shape. Then: python3 art/ink/pack.py momo
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FOUND = f"{ROOT}/build/redraw/momo"
KEPT = f"{ROOT}/art/paintover/momo/keys"
OUT = f"{ROOT}/art/paintover/momo"
FINE, PX = 4, 144
WIN = (-2.0, -0.3055555555555556, 2.3055555555555554, 3.75)
K = PX * FINE
SPEC = json.load(open(f"{ROOT}/art/redraw/momo.json"))
ROWS = list(SPEC["colours"])
N = {c: 2 + j for j, c in enumerate(ROWS)} | {"none": 0, "ink": 1}
# the picture each drawing was made for, when nothing was bent yet (HELD=1 art/render.sh momo)
KEYS = dict(idle_00="out", idle_04="mid", idle_06="full", greet_00="up", greet_03="coil", greet_08="swing", greet_12="over", greet_15="offer", offer_07="offer2", take_00="catch", take_06="draw", take_10="look", take_19="glad",
            knock_00="back", knock_04="hit", knock_06="half", knock_14="ear", knock_20="ear2", knock_26="proud", feed_03="wind", feed_09="drive", feed_11="let", feed_15="high", feed_21="land")
LINES = dict(w_out=.62, w_form=.40, w_crease=.30)          # the lines of the arm beside a line of the game: as fine as those she is drawn with
HAIR = (14, 15, 16, 17)                                   # the hair at the back up, down, the tuft on top, the curl on the forehead
SWINGS = {14: 1.0, 15: 1.0, 16: 1.0, 17: 1.0, 18: .8, 19: .8, 20: .9, 21: .9}


# her face and the goggles never bend, whatever her hair does: the outline of both in the drawing `out`, in finished pixels
FACE = [(284, 266), (281.5, 240), (287, 224), (283, 214), (295, 206), (304, 211), (309, 226), (305.5, 232), (305, 239), (313, 242), (313, 253), (308, 262), (305, 274), (290, 272)]


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def mend(out, clip, i, mark, win, k, rows):
    """fit.py calls this for every drawing."""
    to = f"{FOUND}/{os.environ.get('KEEP', 'keys')}"
    os.makedirs(to, exist_ok=True)
    cv2.imwrite(f"{to}/{KEYS[f'{clip}_{i:02d}']}.png", out)
    return out


# ---------------------------------------------------------------- the drawings
def at(x, z):
    return (x - WIN[0]) * K, (WIN[3] - z) * K


def filled(lb, bad, good=None):
    """The bad places take the number of the nearest good one."""
    good = ~bad if good is None else good & ~bad
    _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    to = np.zeros(near.max() + 1, np.uint8)
    to[near[good]] = lb[good]
    out = lb.copy()
    out[bad] = to[near[bad]]
    return out


def parts(m, connectivity=8):
    return cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=connectivity)


SPECKS = {"white": 0, "mouth": 0, "brow": 1.2, "lens": 2, "hair": 5, "hair_shade": 5, "skin": 2.5, "skin_shade": 4.5, "smudge": 3, "strap": 4, "brass": 2.5, "brass_shade": 3, "leather": 1, "cap": 2}


def tidy(name, bones):
    lb = cv2.imread(f"{FOUND}/keys/{name}.png", 0)
    more = f"{FOUND}/hands/{name}.png"                     # the same drawing, read with a wide reach for the skin: fingers go further than those of the model
    if os.path.exists(more):
        q = bones[7]
        x, y = at(*((np.array(q[:2]) * .35 + np.array(q[2:]) * .65)))
        m = np.zeros(lb.shape, np.uint8)
        cv2.circle(m, (round(x), round(y)), round(.17 * K), 1, -1)
        big = cv2.imread(more, 0)
        lb = np.where((m > 0) & np.isin(big, [0, 1, N["skin"], N["skin_shade"]]) & ~np.isin(lb, [N["hair"], N["hair_shade"], N["leather"]]), big, lb).astype(np.uint8)
    for was, to, points in MENDS.get(name, []):
        m = np.zeros(lb.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array(points, np.float64) * FINE * 16).astype(np.int32)], 1, shift=4)
        pick = (m > 0) if was == "*" else (m > 0) & np.isin(lb, [N[c] for c in was.split()])
        if to == "near":
            lb = filled(lb, pick, lb > 1)
        else:
            lb[pick] = N[to]
    # a sliver of colour on the outer side of the outline
    air = cv2.dilate((lb == 0).astype(np.uint8), disc(7)) > 0
    fill = lb > 1
    core = cv2.morphologyEx(fill.astype(np.uint8), cv2.MORPH_OPEN, disc(4)) > 0
    n, comp, stat, _ = parts(fill)
    whole = np.zeros(n, bool)
    whole[np.unique(comp[core])] = True
    lb[fill & ~whole[comp] & air] = 0
    lb[fill & ~core & (cv2.dilate((lb == 0).astype(np.uint8), disc(3)) > 0) & whole[comp]] = 1
    lb[(lb == 1) & (cv2.dilate((lb > 1).astype(np.uint8), disc(14)) == 0)] = 0
    n, comp, stat, _ = parts(lb > 0)                       # what flies alone
    small = stat[:, 4] < 40 * FINE * FINE
    small[0] = False
    lb[small[comp]] = 0
    n, comp, stat, _ = parts(lb == 0, 4)                   # pinholes in the lines
    hole = stat[:, 4] < 12 * FINE * FINE
    hole[0] = False
    lb[hole[comp]] = 1
    # the glass of her goggles is dark: no bits of brown in it
    if name not in ("ear", "ear2"):
        q = bones[4]
        x, y = at(q[2], q[3])
        near = np.zeros(lb.shape, np.uint8)
        cv2.circle(near, (round(x + .06 * K), round(y - .02 * K)), round(.24 * K), 1, -1)
        ring = np.isin(lb, [N["brass"]]) & (near > 0)
        inside = cv2.morphologyEx((np.isin(lb, [N["lens"]]) & (near > 0)).astype(np.uint8), cv2.MORPH_CLOSE, disc(9)) > 0
        lb[inside & ~ring & (lb != 1)] = N["lens"]
    # crumbs
    bad = (lb == N["brow"]) if not name.startswith("ear") else np.zeros(lb.shape, bool)
    for k in np.unique(lb[lb > 1]):
        n, comp, stat, _ = parts(lb == k, 4)
        s = stat[:, 4] < SPECKS.get(ROWS[k - 2], 6) * FINE * FINE
        s[0] = False
        bad |= s[comp]
    lb = filled(lb, bad)
    return brows(lb, name)


# slips of single drawings: [colours or *, colour ("near": of the nearest surface), points of an outline in finished pixels]
MENDS = {
    "out": [["skin", "skin_shade", [(267.4, 303.6), (270.6, 303.8), (270.6, 308), (267, 308)]]],
    "ear": [["*", "none", [(300, 270.6), (305.5, 268.8), (306.6, 276), (306.8, 284), (301, 284)]], ["skin_shade", "hair_shade", [(326, 286), (341, 286), (341, 295), (326, 295)]], ["skin", "brass", [(341, 249), (349, 249), (349, 258), (341, 258)]],
            ["none lens brass_shade", "cap", [(369, 243), (374.4, 243), (374.4, 250.5), (369, 250.5)]], ["strap brass_shade", "cap", [(349.5, 243), (353.6, 243), (353.6, 248), (349.5, 248)]]],
    "ear2": [["*", "none", [(309, 274.6), (313.8, 274.2), (315, 282), (309, 282)]], ["skin_shade", "hair_shade", [(335, 291), (349, 291), (349, 296), (335, 296)]], ["skin", "brass", [(353, 253), (357.4, 253), (357.4, 260), (353, 260)]],
             ["strap brass_shade", "cap", [(358.6, 246.4), (362.8, 246.4), (362.8, 250.8), (358.6, 250.8)]], ["strap brass_shade", "cap", [(379.4, 245), (384, 245), (384, 249.6), (379.4, 249.6)]]],
    "hit": [["skin_shade strap leather brass_shade", "hair_shade", [(296, 260), (306, 260), (306, 270), (296, 270)]]],
    "land": [["skin_shade strap leather brass_shade", "hair_shade", [(284, 268), (300, 268), (300, 277), (284, 277)]]],
    "high": [["*", "none", [(236, 239.8), (239.4, 238.8), (243.2, 240.6), (240.6, 245.2), (236, 245)]], ["*", "none", [(240, 251.6), (247.2, 252), (247.6, 258.6), (240, 258.6)]]],
    "proud": [["*", "none", [(204, 245.4), (208.8, 246.6), (208.4, 249), (204, 250.4)]]],
}


# her brows, crimson like her hair: the line along each, in finished pixels
BROWS = {
    "out": [[(291.5, 234.9), (294.8, 233.6), (298.6, 236.0), (302.2, 238.2)]],
    "mid": [[(283.5, 235.1), (287.1, 233.6), (290.8, 235.9), (294.3, 238.4)]],
    "full": [[(276.5, 234.7), (280.0, 233.2), (283.6, 235.5), (286.9, 237.8)]],
    "up": [[(266.1, 230.5), (269.8, 228.7), (273.3, 230.8), (277.3, 232.7)]],
    "coil": [[(299.6, 251.3), (302.9, 250.2), (305.7, 252.8), (306.8, 255.2)]],
    "swing": [[(316.1, 241.8), (319.6, 240.3), (322.8, 242.7), (326.1, 245.6)]],
    "over": [[(269.8, 235.9), (273.7, 233.6), (277.4, 235.9), (280.3, 237.4)]],
    "offer": [[(273.1, 240.0), (276.8, 238.6), (280.0, 241.1), (283.8, 243.0)]],
    "offer2": [[(262.3, 240.8), (265.3, 239.2), (268.7, 241.2), (272.0, 242.5)]],
    "catch": [[(334.5, 253.1), (336.8, 252.9), (338.7, 255.2), (338.9, 257.7)]],
    "draw": [[(311.5, 240.2), (314.6, 239.2), (318.3, 241.2), (322.5, 243.8)]],
    "look": [[(335.8, 252.3), (338.5, 252.1), (341.2, 254.6), (342.9, 256.7)]],
    "glad": [[(272.8, 234.8), (276.5, 232.8), (279.5, 235.0), (284.2, 236.5)]],
    "back": [[(260.4, 245.5), (263.2, 244.5), (266.9, 247.0), (270.4, 250.2)]],
    "hit": [[(357.8, 253.3), (361.0, 252.2), (363.8, 255.0), (367.3, 258.5)]],
    "half": [[(307.7, 244.5), (311.2, 243.5), (314.7, 246.5), (318.2, 249.5)]],
    "ear": [[(350.8, 264.8), (355.0, 261.1), (359.0, 262.1), (362.0, 264.1)], [(368.5, 264.2), (372.0, 261.1), (374.7, 260.4)]],
    "ear2": [[(361.1, 267.6), (363.9, 263.8), (367.9, 264.1), (372.2, 266.6)], [(378.6, 267.2), (380.9, 263.8), (383.8, 262.9)]],
    "proud": [[(263.1, 238.1), (266.3, 236.4), (269.3, 237.8), (272.3, 239.9)]],
    "wind": [[(292.0, 255.4), (295.0, 254.1), (297.7, 256.6), (300.7, 260.1)]],
    "drive": [[(354.3, 269.7), (357.2, 268.7), (360.0, 271.4), (362.5, 274.2)]],
    "let": [[(325.9, 243.0), (329.6, 240.7), (332.9, 243.0), (336.6, 246.0)]],
    "high": [[(298.1, 230.9), (301.8, 228.2), (305.3, 230.2), (308.8, 232.2)]],
    "land": [[(338.2, 256.4), (341.4, 255.4), (344.0, 258.0), (347.0, 261.0)]],
}
# the drawings she blinks in: the outline of the eye, the lid half down, the lid down
EYES = {
    "out": ([(291.5, 238.8), (295.7, 238.6), (298.8, 238.8), (300.8, 239.2), (300.8, 245.5), (298.8, 245.5), (295.3, 243.7), (292.2, 240.7)], [(292.2, 239.5), (294.7, 241.0), (297.5, 241.7), (300.2, 241.0)], [(292.3, 240.5), (294.7, 242.5), (297.5, 243.2), (300.2, 242.7)]),
    "offer": ([(272.7, 243.5), (276.7, 243.5), (280.0, 243.5), (282.3, 243.5), (282.3, 249.8), (280.2, 249.8), (276.8, 248.3), (273.5, 245.3)], [(273.5, 244.0), (276.0, 245.7), (278.8, 246.3), (281.5, 245.7)], [(273.7, 245.2), (276.0, 247.1), (278.8, 247.8), (281.5, 247.2)]),
}
BLINKS = {"idle": (75, 8.1), "offer": (51.5, 8.6)}           # clip: (tick the eye is shut, how long before and after it is half shut)


def line(points, r0, r1, shape):
    """A soft stroke through the points: half as wide at its ends (r0) as in its middle (r1), in finished pixels. How far inside it every place is."""
    from scipy.interpolate import CubicSpline
    p = np.array(points, np.float64)
    u = np.linspace(0, len(p) - 1, 90)
    q = CubicSpline(np.arange(len(p)), p)(u) * FINE
    r = (r0 + (r1 - r0) * np.sin(np.linspace(0, np.pi, 90)) ** .6) * FINE
    y, x = np.mgrid[:shape[0], :shape[1]]
    x0, y0, x1, y1 = q[:, 0].min() - 20, q[:, 1].min() - 20, q[:, 0].max() + 20, q[:, 1].max() + 20
    on = np.zeros(shape, bool)
    j = (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1)
    on[j] = (np.hypot(x[j][:, None] - q[:, 0], y[j][:, None] - q[:, 1]) < r).any(1)
    return on, q


def brows(lb, name):
    lb = lb.copy()
    for p in BROWS[name]:
        lb[line(p, 1.3, 1.9, lb.shape)[0] & (lb == 1)] = N["brow"]
        lb[line(p, .6, 1.15, lb.shape)[0] & np.isin(lb, [1, N["skin"]])] = N["brow"]
    return lb


def lid(lb, who, name, t):
    """A blink, in the clips in which she only stands and grins."""
    clip = name.rsplit("_", 1)[0]
    if clip not in BLINKS or who not in EYES or abs(t - BLINKS[clip][0]) > BLINKS[clip][1]:
        return lb
    shut = abs(t - BLINKS[clip][0]) <= 3
    eye, half, down = EYES[who]
    m = np.zeros(lb.shape, np.uint8)
    cv2.fillPoly(m, [np.round(np.array(eye) * FINE).astype(np.int32)], 1)
    on, q = line(down if shut else half, .55, 1.15, lb.shape)
    x = np.arange(lb.shape[1])
    edge = np.interp(x, q[:, 0], q[:, 1])
    y = np.arange(lb.shape[0])[:, None]
    lb = lb.copy()
    lb[(m > 0) & (lb != N["brow"]) & (shut | (y < edge[None]))] = N["skin"]
    lb[on] = 1
    return lb


def table():
    import fit
    return np.stack([np.zeros(3), fit.rgb(SPEC["ink"][1])] + [fit.rgb(r[1]) for r in SPEC["colours"].values()]).astype(np.float32)


def keys():
    bones = json.load(open(f"{ROOT}/art/redraw/momo_bends.json"))["keys"]
    os.makedirs(KEPT, exist_ok=True)
    for name in KEYS.values():
        cv2.imwrite(f"{KEPT}/{name}.png", tidy(name, bones[name]), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    print("drawings mended:", len(KEYS))


# ---------------------------------------------------------------- bending
def moves(now, was):
    """For every bone the turn and the shift from where it is now to where it was in the drawing: (middle now, middle then, cos, sin)."""
    r = []
    for a, b in zip(now, was):
        p, q, u, v = np.array(a[:2]), np.array(a[2:]), np.array(b[:2]), np.array(b[2:])
        t = np.arctan2(*(v - u)[::-1]) - np.arctan2(*(q - p)[::-1])
        r.append(((p + q) / 2, (u + v) / 2, np.cos(t), np.sin(t)))
    return r


def face():
    """That outline, soft at its edge, as a picture in the frame of her head: 400 pixels a cell, the root of the head at (200, 300), its top upwards."""
    if not FACE_AT:
        q = np.array(json.load(open(f"{ROOT}/art/redraw/momo_bends.json"))["keys"]["out"][4])
        up = (q[2:] - q[:2]) / np.linalg.norm(q[2:] - q[:2])
        fore = np.array([up[1], -up[0]])
        p = np.array([(x / PX + WIN[0], WIN[3] - y / PX) for x, y in FACE]) - q[:2]
        im = np.zeros((400, 400), np.float32)
        cv2.fillPoly(im, [np.round(np.stack([200 + p @ fore * 400, 300 - p @ up * 400], -1)).astype(np.int32)], 1.0)
        FACE_AT.append(cv2.GaussianBlur(im, (0, 0), 4))
    return FACE_AT[0]


FACE_AT = []


def away(P, bones):
    """How far every place is from the nearest of these bones."""
    r = []
    for b in bones:
        p, d = np.array(b[:2]), np.array(b[2:]) - np.array(b[:2])
        t = np.clip(((P - p) @ d) / max(d @ d, 1e-9), 0, 1)
        r.append(np.hypot(*np.moveaxis(P - p - t[..., None] * d, -1, 0)))
    return np.min(r, 0)


def field(now, was, box, step=8, hair=True):
    """Where every place of the picture comes from in the drawing, in pixels of the drawing, and by how much farther it is from her body than there.
    Near a bone that bone alone decides."""
    x0, y0, x1, y1 = box
    W, H = x1 - x0, y1 - y0
    y, x = np.mgrid[0:H + 2 * step:step, 0:W + 2 * step:step].astype(np.float64)
    P = np.stack([(x + x0) / K + WIN[0], WIN[3] - (y + y0) / K], -1)
    top, low = np.zeros(P.shape), np.zeros(P.shape[:2])
    for j, (bone, (mid, old, c, s)) in enumerate(zip(now, moves(now, was))):
        if not hair and j in HAIR:
            continue
        p, q = np.array(bone[:2]), np.array(bone[2:])
        d = q - p
        t = np.clip(((P - p) @ d) / max(d @ d, 1e-9), 0, 1)
        far = ((P - p - t[..., None] * d) ** 2).sum(-1)
        w = SWINGS.get(j, 1.0) / (far + .0012) ** 2
        if j in SWINGS:                                   # what hangs is held at its joint and free at its end
            w = w * np.clip(t * 1.6, .02, 1)
        if j == 4:
            u = d / np.linalg.norm(d)
            f = np.stack([200 + ((P - p) @ np.array([u[1], -u[0]])) * 400, 300 - ((P - p) @ u) * 400], -1).astype(np.float32)
            w = w * (1 + 400 * cv2.remap(face(), f[..., 0], f[..., 1], cv2.INTER_LINEAR)) + 3e4 * cv2.remap(face(), f[..., 0], f[..., 1], cv2.INTER_LINEAR)
        e = P - mid
        top += w[..., None] * (np.stack([c * e[..., 0] - s * e[..., 1], s * e[..., 0] + c * e[..., 1]], -1) + old)
        low += w
    S = top / low[..., None]
    body = [j for j in range(len(now)) if j not in HAIR]
    S = np.dstack([S, away(P, [now[j] for j in body]) - away(S, [was[j] for j in body])]).astype(np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    S = cv2.remap(S, xx / step, yy / step, cv2.INTER_LINEAR)
    return ((S[..., 0] - WIN[0]) * K).astype(np.float32), ((WIN[3] - S[..., 1]) * K).astype(np.float32), S[..., 2]


def bent(lb, now, was, who=""):
    ys, xs = np.nonzero(lb)
    pad = round(.22 * K)
    H, W = lb.shape
    box = max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, W), min(ys.max() + pad, H)
    mx, my, off = field(now, was, box)
    _, near = cv2.distanceTransformWithLabels((lb <= 1).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    skin = np.zeros(near.max() + 1, np.uint8)
    skin[near[lb > 1]] = ~np.isin(lb[lb > 1], [N["hair"], N["hair_shade"]])
    ghost = np.clip((off - .004) / .014, 0, 1).astype(np.float32) * (cv2.remap(skin[near], mx, my, cv2.INTER_NEAREST) > 0)
    if not who.startswith("ear") and (ghost > .5).any():   # her hair, swinging, would draw a piece of her shoulder after it
        ax, ay, _ = field(now, was, box, hair=False)
        mx, my = (mx + (ax - mx) * ghost).astype(np.float32), (my + (ay - my) * ghost).astype(np.float32)
    s = 0.7
    best, out = np.full(mx.shape, -1, np.float32), np.zeros(mx.shape, np.uint8)
    for j in np.unique(lb):
        m = (lb == j).astype(np.float32)
        m = cv2.remap(cv2.GaussianBlur(m, (0, 0), s), mx, my, cv2.INTER_LINEAR, borderValue=1.0 if j == 0 else 0.0)
        if j == 1:
            m += .03
        t = m > best
        best[t], out[t] = m[t], j
    lone = (out == 1) & (cv2.distanceTransform((out <= 1).astype(np.uint8), cv2.DIST_L2, 5) > 13) & (cv2.dilate((out == 0).astype(np.uint8), disc(14)) > 0)
    out[lone] = 0                                          # a line with nothing in it: the end of a lock pressed flat
    full = np.zeros_like(lb)
    full[box[1]:box[3], box[0]:box[2]] = out
    return full


# ---------------------------------------------------------------- the arm
def raw(who):
    return f"{ROOT}/build/raw/momo/{who}"


def arm(name):
    """Inks the arm of one picture and keeps it, small."""
    import fit
    import ink
    real = ink.ink
    half = fit.LINE * PX / 2
    worn = np.array([int(SPEC["steel"]["parts"]["worn_*"][0][j:j + 2], 16) for j in (1, 3, 5)])

    def fine(p, ss, **k):
        """Where the paint is gone there is no edge: such a place has no line of its own."""
        m = (np.abs(ink.to_srgb(p["flat"]) * 255 - worn).sum(-1) < 6) & (p["A"] > .5)
        ids = np.where(p["A"] > .5, np.rint(p["idn"]), -1).astype(np.int32)
        p["idn"], p["N"] = p["idn"].copy(), p["N"].copy()
        for one in np.unique(ids[m]):
            here = ids == one
            beside = ids[(cv2.dilate(here.astype(np.uint8), disc(3)) > 0) & (p["A"] > .5) & ~m]
            beside = beside[beside < one]                  # it was made right after the part it lies on
            if not beside.size:
                continue
            good = ids == beside.max()
            _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
            to = np.zeros((near.max() + 1, 3), p["N"].dtype)
            to[near[good]] = p["N"][good]
            p["idn"][here], p["N"][here] = beside.max(), to[near[here]]
        return real(p, ss, **{**k, **{n: half * f for n, f in LINES.items()}})
    ink.ink = fine
    fit.passes.__globals__["last"].clear()
    clip, i = name.rsplit("_", 1)
    names = {k: [int(v[j:j + 2], 16) for j in (1, 3, 5)] for k, v in json.load(open(raw("colours.txt"))).items()}
    spec = fit.spec_of("momo")
    pic, counts, beside, _ = fit.lone_of("momo", clip, int(i), names, spec["steel"], spec, PX, 3)
    ink.ink = real
    # where the iron goes in behind her neck or her chest there is no edge of its own: that seam gets a line too
    p, b = ink.read_passes(raw(name) + ".lone.exr"), ink.read_passes(raw(name) + ".body.exr")
    ss = counts.shape[0] // pic.shape[0]
    soft = lambda m: cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0) > .5
    front, hidden = soft(counts & (p["A"] > .5)), (p["A"] > .5) & (b["A"] > .5)
    cut = front & (cv2.dilate((hidden & ~front).astype(np.uint8), disc(1)) > 0)
    line = np.clip(half * LINES["w_out"] * 1.25 * ss + .5 - ink.dist_to(cut), 0, 1).astype(np.float32)
    seam = cv2.resize(line, pic.shape[1::-1], interpolation=cv2.INTER_AREA)
    os.makedirs(f"{FOUND}/arm", exist_ok=True)
    np.savez_compressed(f"{FOUND}/arm/{name}.npz", pic=(np.clip(pic, 0, 1) * 255 + .5).astype(np.uint8), counts=np.packbits(counts), beside=np.packbits(beside), seam=(seam * 255 + .5).astype(np.uint8), shape=counts.shape)
    return name


# ---------------------------------------------------------------- one picture
def clean(out, counts, wide=13):
    """What is left beside the arm of the line round the cap that the drawing had in its place."""
    H, W = out.shape
    here = cv2.resize(counts.astype(np.uint8), (W, H), interpolation=cv2.INTER_NEAREST)
    far = cv2.distanceTransform(1 - here, cv2.DIST_L2, 5)
    air = cv2.dilate((out == 0).astype(np.uint8), disc(5)) > 0
    bits = (out == 1) & (here == 0) & (far < wide)
    n, comp, stat, _ = parts(bits)
    rim = np.bincount(comp[bits & (far > wide - 2)], minlength=n)
    gone = rim < .07 * stat[:, 4]
    gone[0] = False
    return filled(out, gone[comp] & ~air, (out > 1) & (here == 0) & ~np.isin(out, [N[c] for c in SPEC["steel"]["rows"]]))


def slits(done, wide=2.6):
    """A gap between body and arm as thin as a line would glint and flicker: that is ink."""
    tight = (np.pad(done[..., 3], 1) < .84).astype(np.uint8)
    n, comp, stat, _ = cv2.connectedComponentsWithStats(tight, connectivity=4)
    deep = np.zeros(n, np.float32)
    np.maximum.at(deep, comp.ravel(), cv2.distanceTransform(tight, cv2.DIST_L2, 5).ravel())
    shut = deep < wide
    shut[[0, comp[0, 0]]] = False
    m = cv2.dilate(shut[comp][1:-1, 1:-1].astype(np.uint8), disc(1)) > 0
    return m


def make(name):
    import fit
    import ink
    bends = json.load(open(f"{ROOT}/art/redraw/momo_bends.json"))
    who, t, now = bends["pictures"][name]
    lb = cv2.imread(f"{KEPT}/{who}.png", 0)
    lb = lid(lb, who, name, t)
    out = bent(lb, now, bends["keys"][who], who)
    z = np.load(f"{FOUND}/arm/{name}.npz")
    shape = tuple(z["shape"])
    counts, beside = (np.unpackbits(z[k])[:shape[0] * shape[1]].reshape(shape) > 0 for k in ("counts", "beside"))
    out = clean(out, counts)
    body = (out > 1) & ~np.isin(out, [N[c] for c in SPEC["steel"]["rows"]])
    done = fit.lay_steel(out, table(), z["pic"].astype(np.float32) / 255, counts, beside, np.zeros(shape, bool), SPEC["steel"], SPEC, PX, name)
    h, w = done.shape[:2]
    seam = z["seam"][:h, :w].astype(np.float32) / 255 * (cv2.resize(cv2.dilate(body.astype(np.uint8), disc(5)), (w, h), interpolation=cv2.INTER_AREA) > 0)
    done[..., :3] += (fit.rgb(SPEC["ink"][1]).astype(np.float32) - done[..., :3]) * seam[..., None]
    m = slits(done)
    a = done[m][:, 3:]
    done[m] = np.concatenate([done[m][:, :3] * a + fit.rgb(SPEC["ink"][1]) * (1 - a), np.ones_like(a)], 1)
    ink.save(f"{OUT}/{name}.png", done)
    return name


if __name__ == "__main__":
    todo = sys.argv[1:]
    if todo and todo[0] == "keys":
        keys()
        sys.exit()
    names = list(json.load(open(f"{ROOT}/art/redraw/momo_bends.json"))["pictures"])
    job = make
    if todo and todo[0] == "arm":
        job, todo = arm, todo[1:]
    names = [n for n in names if not todo or n in todo or n.rsplit("_", 1)[0] in todo]
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or 2)) as ex:
        print(len(list(ex.map(job, names))), "pictures", job.__name__)
