"""What fit.py cannot know about the finished drawings of the Lantern Keeper, put right in every one of them (keeper.json: "mend").

It works on the numbers of the colours, four times finer than the finished sprite: 0 ground, 1 ink, 2... the rows of the colour file, then the
colours of what she carries. fit.py leaves the untouched numbers, and how deep the model is, in build/redraw/keeper/labels, so all of this can be
laid on again without cutting anything out anew and without the renders:

  python3 art/redraw/mend_keeper.py idle walk_03        no names: all of them. Then art/ink/pack.py keeper
"""
import glob
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEPT = f"{ROOT}/build/redraw/keeper/labels"
OUT = f"{ROOT}/art/paintover/keeper"
PX, FINE = 144, 4
K = PX * FINE
SPEC = json.load(open(f"{ROOT}/art/redraw/keeper.json"))
ROWS = list(SPEC["colours"])
N = {c: 2 + j for j, c in enumerate(ROWS)} | {"none": 0, "ink": 1}
MORE = {"clapA": "#ddcbb6", "clapB": "#cbb9a4", "hole": "#2b2324", "iron": "#57494a", "knob": "#6b5a58"}      # what she carries
for c in MORE:
    N[c] = len(N)
INK = 1
CLOTH = ("robe", "robe_shade", "moss", "moss_shade")


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def of(lb, *names):
    return np.isin(lb, [N[n] for n in names])


def grow(m, r):
    return cv2.dilate(m.astype(np.uint8), disc(r)) > 0 if r else m


def spread(lb, bad, good):
    """What is bad takes the colour of the nearest good place."""
    if bad.any() and good.any():
        _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        to = np.zeros(near.max() + 1, np.uint8)
        to[near[good]] = lb[good]
        lb[bad] = to[near[bad]]
    return lb


def curve(points, shut=False, n=14):
    """A soft line through all its points. A point with a third number that is not 0 is a corner."""
    p = [np.array(q[:2], np.float64) for q in points]
    hard = [len(q) > 2 and bool(q[2]) for q in points]
    m, out = len(p), []
    for i in range(m if shut else m - 1):
        a, b = p[i], p[(i + 1) % m]
        z = p[i - 1] if (i > 0 or shut) and not hard[i] else None
        e = p[(i + 2) % m] if (i + 2 < m or shut) and not hard[(i + 1) % m] else None
        l = np.linalg.norm(b - a)
        def way(u, v, w):                                  # the direction in v, as long as this piece
            d = w - u
            return d / max(np.linalg.norm(d), 1e-9) * l
        ta = way(z, a, b) if z is not None else (b - a)
        tb = way(a, b, e) if e is not None else (b - a)
        t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append((2 * t ** 3 - 3 * t ** 2 + 1) * a + (t ** 3 - 2 * t ** 2 + t) * ta + (-2 * t ** 3 + 3 * t ** 2) * b + (t ** 3 - t ** 2) * tb)
    if not shut:
        out.append(p[-1][None])
    return np.concatenate(out)


class Pen:
    """Paints shapes and lines into a drawing, through a turn and a shift."""
    def __init__(self, shape, M):
        self.lb, self.on, self.M = np.zeros(shape, np.uint8), np.zeros(shape, bool), np.array(M, np.float64)

    def at(self, p):
        return np.asarray(p) @ self.M[:, :2].T + self.M[:, 2]

    def mask(self, pts):
        m = np.zeros(self.lb.shape, np.uint8)
        cv2.fillPoly(m, [np.round(self.at(pts) * 16).astype(np.int32)], 1, shift=4)
        return m > 0

    def fill(self, pts, colour, inside=None):
        m = self.mask(pts)
        if inside is not None:
            m &= inside
        self.lb[m] = N[colour]
        self.on |= m
        return m

    def line(self, pts, wide, thin=None, inside=None, colour="ink"):
        """wide: in finished pixels. thin: how wide its two ends are, if not the same."""
        p, m = self.at(pts), np.zeros(self.lb.shape, np.uint8)
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
        t = np.linspace(0, d[-1], max(int(d[-1] / 1.5), 2))
        q = np.stack([np.interp(t, d, p[:, j]) for j in (0, 1)], 1)
        ends = thin if thin is not None else (wide, wide)
        u = t / d[-1]
        w = np.where(u < .5, ends[0] + (wide - ends[0]) * np.sin(np.minimum(u * 2, 1) * np.pi / 2), ends[1] + (wide - ends[1]) * np.sin(np.minimum((1 - u) * 2, 1) * np.pi / 2))
        for (x, y), r in zip(q, w * FINE / 2):
            cv2.circle(m, (round(x * 16), round(y * 16)), round(r * 16), 1, -1, shift=4)
        m = m > 0
        if inside is not None:
            m &= inside
        self.lb[m] = N[colour]
        self.on |= m
        return m


# ------------------------------------------------------------------ her face
# One head for all drawings, drawn over that of halt 1, four times as large as on its sheet. HOME: from there to the drawing halt_01.
HOME = np.array([[0.44, 0, 554.4], [0, 0.44, 464.7]])
HEAD_AT, HEAD_WAY = (-0.085, 2.506), 98.14               # where the joint of her head is there, and which way she holds it
SKULL = curve([(503, 78, 1), (470, 70), (430, 74), (380, 88), (320, 120), (270, 165), (235, 222), (219, 285), (222, 340), (240, 380, 1), (300, 440), (372, 470), (440, 482, 1),
               (470, 440), (480, 380), (473, 290), (480, 180)], True)
LOCK = curve([(417, 76, 1), (408, 130), (409, 200), (423, 290), (447, 385), (478, 465), (508, 552, 1), (497, 480), (484, 400), (473, 330), (471, 270), (478, 180), (487, 120), (503, 78, 1)], True)
FACE = curve([(500, 84, 1), (550, 88), (604, 116), (645, 162), (665, 208), (666, 240), (684, 270), (716, 298, 1), (697, 324, 1), (694, 346), (700, 364, 1), (694, 384), (702, 420), (704, 446), (690, 468), (640, 482), (590, 493, 1), (500, 466, 1), (450, 380), (450, 200)], True)
BUN = curve([(282, 391), (340, 402), (384, 440), (392, 480), (370, 526), (326, 556), (280, 563), (232, 553), (190, 520), (172, 474), (186, 428), (228, 398)], True)
BUN_LIT = curve([(258, 398), (292, 420), (303, 455), (290, 492), (252, 512), (212, 500), (188, 470), (196, 428), (226, 404)], True)
NAPE = curve([(262, 392, 1), (320, 372), (372, 392), (398, 430), (440, 440, 1), (440, 484, 1), (390, 474), (330, 446)], True)
EAR = curve([(374, 330), (396, 308), (424, 310), (440, 332), (450, 378), (462, 420), (440, 434), (408, 420), (382, 392), (370, 358)], True)
EAR_IN = curve([(402, 344), (426, 342), (430, 372), (442, 398), (424, 404), (404, 384), (398, 362)], True)
EYE = curve([(492, 244, 1), (530, 229), (580, 226), (616, 236), (630, 264, 1), (584, 266), (534, 260)], True)
IRIS = curve([(538, 249), (552, 243), (592, 244), (602, 252), (590, 259), (554, 257)], True)
DULL = curve([(548, 254), (572, 250), (594, 252), (584, 259), (560, 259)], True)
SHUT = [(498, 252), (536, 264), (586, 266), (630, 254)]
BROW = [(514, 196), (552, 184), (596, 187), (642, 212)]
MOUTH = [(640, 382), (664, 371), (696, 374)]
JAW = curve([(488, 456, 1), (590, 480), (694, 462, 1), (690, 470), (640, 484), (592, 496), (590, 548, 1), (556, 540), (520, 496)], True)
PINS = (((262, 384), (105, 351), (52, 339)), ((186, 436), (102, 456), (52, 466)))
NECK = ((-78, 40), (-84, -98), (-92, -250), (62, -230), (58, -98), (58, 40))      # from the joint of her neck, as she holds it there


def turned(at, way, home, home_way, flip=False):
    """From the drawing the pattern was made on to this one: at, home: the same place in both, in pixels; way: the same direction, in degrees."""
    a = np.radians(way - home_way)
    R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])        # y goes down
    if flip:
        R = R @ np.diag([-1.0, 1.0])
    M = np.column_stack([R, np.asarray(at) - R @ np.asarray(home)])
    return M


def after(M, H):
    """First H, then M."""
    return np.column_stack([M[:, :2] @ H[:, :2], M[:, :2] @ H[:, 2] + M[:, 2]])


def way_of(a, b):
    return np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))


def head(lb, mark, pt, flip=False, eye="calm"):
    """Takes the drawn head and neck away and puts hers there. flip: she looks to the left."""
    j = mark["joints"]
    way = way_of(j["neck"], j["top"]) 
    at = pt(mark["head"])
    home = ((HEAD_AT[0] + 1.40278) * K, (3.5 - HEAD_AT[1]) * K)
    M = after(turned(at, way if not flip else 180 - (180 - way), home, HEAD_WAY if not flip else 180 - HEAD_WAY, flip), HOME)
    neck = pt(j["neck"])
    tilt = way_of(j["chest"], j["neck"]) - 94.1
    a = np.radians(tilt * 0.6)
    R = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) * 0.44
    if flip:
        R = R @ np.diag([-1.0, 1.0])
    # the old one: hair and skin near the joint, with their ink
    yy, xx = np.mgrid[:lb.shape[0], :lb.shape[1]].astype(np.float32)
    inv = np.linalg.inv(M[:, :2])
    down = inv[1, 0] * (xx - M[0, 2]) + inv[1, 1] * (yy - M[1, 2])
    near = (np.hypot(xx - at[0], yy - at[1]) < 0.50 * K) & (down < 600)
    own = near & of(lb, "hair", "hair_shade", "skin", "skin_shade", "iris", "pin", "wood_shade", "moss_shade")
    n, comp = cv2.connectedComponents((near & (lb != 0) & ~of(lb, "robe", "robe_shade")).astype(np.uint8))
    on = np.bincount(comp[own & (np.hypot(xx - at[0], yy - at[1]) < 0.2 * K)], minlength=n) > 200
    on[0] = False
    cloth = of(lb, "robe", "robe_shade", "belt", "moss")
    q, c2, stat, _ = cv2.connectedComponentsWithStats(cloth.astype(np.uint8))
    cloth = (stat[:, 4] > 40 * FINE * FINE)[c2] & cloth
    old = near & (on[comp] | own) & ~cloth
    rim = grow(cloth, 9)                                   # the outline of her collar stays
    lb = lb.copy()
    lb[old & ~(rim & (lb == INK))] = 0
    # the neck comes out of the collar, the head lies over both
    p = Pen(lb.shape, np.column_stack([np.eye(2), np.zeros(2)]))
    pts = neck + np.array(NECK[:2] + NECK[4:]) @ R.T                      # its lower end
    jaw = np.array([(592, 470), (428, 430)]) @ M[:, :2].T + M[:, 2]        # its upper one: under the jaw and behind the ear
    low, up = [pts[0], pts[1]], [pts[3], pts[2]]
    left = curve([(*low[0], 0), (*low[1], 0), (*jaw[1], 0)])
    right = curve([(*up[0], 0), (*up[1], 0), (*jaw[0], 0)])
    p.fill(np.concatenate([left, right[::-1]]), "skin")
    stem = p.on.copy()
    p.line(left, 1.7), p.line(right, 1.7)
    free = (lb == 0) | of(lb, "skin", "skin_shade", "hair", "hair_shade", "iris") & near
    m = p.on & free
    lb[m] = p.lb[m]
    seam = m & of(lb, "skin") & grow(cloth, 8)
    lb[seam] = INK
    q = Pen(lb.shape, M)
    q.fill(JAW, "skin_shade", stem | ~(lb > 0))
    m = q.on & ~seam & grow(stem, 3) & ~(rim & (lb == INK)) & ~cloth
    lb[m] = q.lb[m]
    h = Pen(lb.shape, M)
    for pin in PINS:
        h.line(pin[:2], 3.2), h.line(pin[1:], 4.7)
        h.line(pin[:2], 1.1, colour="pin"), h.line((pin[1], np.array(pin[2]) * .97 + np.array(pin[1]) * .03), 2.3, colour="pin")
    h.fill(FACE, "skin"), h.line(np.r_[FACE, FACE[:1]], 1.8)
    s = h.fill(SKULL, "hair")
    h.fill(NAPE, "hair_shade", s)
    h.line(np.r_[SKULL, SKULL[:1]], 1.8)
    h.fill(BUN, "hair_shade"), h.fill(BUN_LIT, "hair"), h.line(np.r_[BUN, BUN[:1]], 1.6)
    h.fill(EAR, "skin"), h.line(np.r_[EAR, EAR[:1]], 1.2), h.fill(EAR_IN, "ink")
    h.fill(LOCK, "hair"), h.line(np.r_[LOCK, LOCK[:1]], 1.3, inside=None)
    if eye == "shut":                                      # it hurts, or would, if she were not a doll
        h.line(curve(SHUT), 2.0, (.8, 1.2)), h.line(curve([(q[0], q[1] - 2) for q in BROW]), 1.9, (.6, .9))
    else:
        h.fill(EYE, "ink"), h.fill(IRIS if eye == "calm" else DULL, "iris")
        h.line(curve(BROW), 1.9, (.6, .9))
    h.line(curve(MOUTH), 1.2, (.6, 1.0))
    h.line([(676, 330), (684, 322)], .8)
    lb[h.on] = h.lb[h.on]
    return lb


# ------------------------------------------------------------------ her hands and what they hold
# In finished pixels. The far one: from the middle of the grip, along the rod to its hook, and across it. The near one: from the wrist, along the clappers.
FIST = curve([(-10.2, -3.5), (-8.4, -8.8), (-3, -10.4), (3.5, -10.2), (8.8, -8.2), (10.8, -2), (10.4, 4.5), (8.2, 8.6), (3, 9.8), (-2.6, 9.6), (-7.4, 8.4), (-10.2, 4)], True)
FIST_LOW = [(-12, 5.8), (-7.5, 5.2), (-2.6, 6.2), (3, 6.4), (8.2, 5.4), (12, 4.6), (12, 14), (-12, 14)]
FIST_IN = ([(-5.6, -6.6), (-5.9, 0), (-5.4, 7.6)], [(-1.2, -8.2), (-1.5, 0), (-1.0, 8.6)], [(3.4, -8.2), (3.1, 0), (3.4, 8.8)], [(7.6, -6.6), (7.7, 0), (7.2, 7.6)])
HAND = curve([(-4.4, 1.5), (-7.4, 7), (-8.8, 13), (-8.9, 21.5), (-7.4, 23.8), (-4.9, 24.4), (-3.4, 25.9), (-1.2, 26.2), (.8, 26.2), (3.0, 25.6), (5.0, 23.0), (6.4, 21.9), (8.9, 20.6), (9.7, 14), (8.0, 7), (4.4, 1.5)], True)
HAND_IN = ([(-4.8, 13.4), (-5.0, 23.6)], [(-.9, 13.0), (-1.1, 25.6)], [(4.9, 12.6), (5.2, 17), (5.6, 21.6)])
HAND_LOW = [(-12, 21.2), (-5, 21.6), (-1, 22.8), (3, 22.4), (5.4, 20.4), (6.6, 30), (-12, 30)]
OPEN = {"dark_01": 42, "dark_02": 12, "dark_03": 4, "relight_00": 50}      # the near hand feels about, so many degrees down; the clappers hang from its wrist
PALM = [(0, -3.6, 1), (6, -5.4), (15, -6.0, 1), (17.5, -2), (17, 2), (14, 5.2, 1), (8, 5.2), (0, 3.4, 1)]
FINGERS = ([(5, 2.4), (10.5, 8.2), (16.8, 11.4)], [(14, -4.4), (23.5, -7.2), (30, -6.8)], [(14.5, -2.0), (26, -3.2), (34.6, -1.2)], [(14, .8), (25.5, 1.4), (34.4, 4.8)], [(13, 3.4), (23, 6.0), (29.6, 10.2)])


def frame(at, to, flip=False):
    """From finished pixels round a place to the drawing. Its second axis (y) goes along `to`."""
    u = np.asarray(to, np.float64) / np.linalg.norm(to)
    x = np.array([u[1], -u[0]]) * (-1 if flip else 1)
    return np.column_stack([x * FINE, u * FINE, at])


def limb(lb, a, b, wide, seen, M=None):
    """The end of a forearm, from a to the wrist b, with the ring and the ball there."""
    d = (b - a) / np.linalg.norm(b - a)
    p = Pen(lb.shape, frame(b, d))
    p.fill([(-wide * .6, -34), (wide * .6, -34), (wide * .46, -5), (-wide * .46, -5)], "wood")
    p.line([(-wide * .6, -34), (-wide * .46, -5)], 1.6), p.line([(wide * .6, -34), (wide * .46, -5)], 1.6)
    p.lb[~seen], p.on[~seen] = 0, False
    q = Pen(lb.shape, frame(b, d))
    ring = curve([(-wide * .56, -6.6), (0, -5.4), (wide * .56, -6.6), (wide * .62, -4), (wide * .5, -2), (0, -1), (-wide * .5, -2), (-wide * .62, -4)], True)
    ball = curve([(-4.4, -2), (0, -2.8), (4.4, -2), (4.6, 1.5), (3, 4), (-3, 4), (-4.6, 1.5)], True)
    for s in (ball, ring):
        q.fill(s, "wood"), q.line(np.r_[s, s[:1]], 1.3)
    for z in (p, q):
        lb[z.on] = z.lb[z.on]
    return lb


def without(lb, at, r, wide=8, keep=None):
    """Takes a drawn hand away: what is pale round this place, and its ink. What lies beside it closes the gap."""
    yy, xx = np.mgrid[:lb.shape[0], :lb.shape[1]].astype(np.float32)
    near = np.hypot(xx - at[0], yy - at[1]) < r * FINE
    pale = near & of(lb, "wood", "wood_shade", "skin", "skin_shade", "toggle", "stub", "pin", "shoe")
    cloth = of(lb, *CLOTH, "belt", "belt_shade")
    n, comp, stat, _ = cv2.connectedComponentsWithStats(cloth.astype(np.uint8))
    crumbs = cloth & ~of(lb, "belt") & (stat[:, 4] < 40 * FINE * FINE)[comp] & near          # bits of dark between the fingers
    old = pale | crumbs
    big = cloth & ~crumbs
    rim = grow(big, 7) & (lb == INK)
    bad = near & grow(old, wide) & ~big & (lb != 0) & ~(rim & ~grow(old, 2))
    if keep is not None:
        bad &= ~keep
    was = bad.copy()
    out = lb.copy()
    good = ~bad & (lb != INK)
    spread(out, bad, good)
    edge = bad & grow(out == 0, 3) & grow(out > 1, 3)
    out[edge] = INK
    return out, was, old


def feels(shape, at, down):
    """The near hand, open: five fingers, palm to the floor."""
    a = np.radians(down)
    p = Pen(shape, np.column_stack([np.array([np.cos(a), np.sin(a)]) * FINE, np.array([-np.sin(a), np.cos(a)]) * FINE, at]))
    for q in FINGERS:
        c = curve(q)
        p.line(c, 3.3 + 2.8), p.line(c, 3.3, colour="wood")
    s = p.fill(curve(PALM, True), "wood")
    c = curve(PALM)
    p.line(c[:14 * 2 + 1], 1.5), p.line(c[14 * 5:], 1.5)
    return p


def fist(shape, grip, to):
    u = to / np.linalg.norm(to)
    x = np.array([-u[1], u[0]])
    if x[1] < 0:
        x = -x
    p = Pen(shape, np.column_stack([u * FINE, x * FINE, grip]))
    s = p.fill(FIST, "wood")
    p.fill(FIST_LOW, "wood_shade", s)
    for q in FIST_IN:
        p.line(curve(q), 1.15, inside=s)
    p.line(np.r_[FIST, FIST[:1]], 1.7)
    return p


def grips(shape, mark, pt, flip=False):
    """The near hand, closed round the clappers."""
    p = Pen(shape, frame(pt(mark["joints"]["wristN"]), pt(mark["clap"]) - pt(mark["clapA"]), flip))
    s = p.fill(HAND, "wood")
    p.fill(HAND_LOW, "wood_shade", s)
    for q in HAND_IN:
        p.line(curve(q), 1.15, inside=s)
    p.line(np.r_[HAND, HAND[:1]], 1.6)
    return p


def whole(lb):
    """Only what hangs together with her: what is left round a hand that was taken away goes."""
    n, comp, stat, _ = cv2.connectedComponentsWithStats((lb > 0).astype(np.uint8), connectivity=4)
    small = stat[:, 4] < 500 * FINE * FINE
    small[0] = False
    lb[small[comp]] = 0
    return lb


def lay(lb, name, part, pt, line, deep=None, behind=None):
    """An exact part: flat colour, one even line round it. deep: only where the model has it in front of her; behind: what covers it."""
    q = np.array(part["points"], np.float64)
    flat = np.stack([pt(v) for v in q])
    if np.abs(flat).max() > 9000:
        return lb
    m = np.zeros(lb.shape, np.uint8)
    for f in part["faces"]:
        cv2.fillPoly(m, [np.round(flat[f] * 16).astype(np.int32)], 1, shift=4)
    r = round(line * FINE)
    whole = grow(m, r) > 0
    if deep is not None:
        plane = np.linalg.lstsq(np.column_stack([flat, np.ones(len(flat))]), q[:, 2], rcond=1e-3)[0]
        yy, xx = np.nonzero(whole)
        s = np.zeros(lb.shape, np.uint8)
        s[yy, xx] = plane[0] * xx + plane[1] * yy + plane[2] < deep[yy, xx] + .02
        whole &= cv2.morphologyEx(s, cv2.MORPH_OPEN, disc(FINE)) > 0
    if behind is not None:
        whole &= ~behind
    lb[whole] = N[name] if not r else INK
    lb[whole & (m > 0)] = N[name]
    return lb


def depth(z, shape):
    a = np.where(z["A"], z["Z"].astype(np.float32), 1e3).astype(np.float32)
    return cv2.resize(cv2.erode(a, np.ones((3, 3), np.uint8)), shape[::-1], interpolation=cv2.INTER_NEAREST)


def tidy(lb, name, win, mark, pt):
    """What holds for every drawing: no moss but at the hem, one name for each pale colour, no crumbs, one line."""
    yy = np.arange(lb.shape[0])[:, None]
    high = yy < (win[3] - 0.62) * K
    lb[of(lb, "moss_shade") & high] = N["robe_shade"]
    lb[of(lb, "moss") & high] = N["robe"]
    lb[of(lb, "skin")] = N["wood"]
    lb[of(lb, "skin_shade")] = N["wood_shade"]
    if name == "turn_00":                                    # her own face, half from the front
        xx, top = np.arange(lb.shape[1])[None, :], pt(mark["joints"]["neck"])
        up = (yy < top[1] - 8 * FINE) & (np.abs(xx - top[0]) < 0.3 * K)
        for a, b in (("wood", "skin"), ("wood_shade", "skin_shade"), ("robe_shade", "hair_shade")):
            lb[up & of(lb, a) & ((yy < top[1] - 15 * FINE) | (a != "robe_shade"))] = N[b]
    chest, neck = pt(mark["joints"]["chest"]), pt(mark["joints"]["neck"])                              # the two toggles are one piece each
    way = (chest - neck) / np.linalg.norm(chest - neck)
    xx = np.arange(lb.shape[1])[None, :]
    along = (xx - neck[0]) * way[0] + (yy - neck[1]) * way[1]
    zone = (along > 0.13 * K) & (along < 0.52 * K) & (np.abs((xx - neck[0]) * way[1] - (yy - neck[1]) * way[0]) < 0.3 * K)
    pale = zone & of(lb, "wood", "wood_shade", "toggle", "stub", "pin", "shoe")
    pale = cv2.morphologyEx(pale.astype(np.uint8), cv2.MORPH_CLOSE, disc(4)) > 0
    n, comp, stat, _ = cv2.connectedComponentsWithStats(pale.astype(np.uint8), connectivity=8)
    good = (stat[:, 4] > 5 * FINE * FINE) & (stat[:, 4] < 140 * FINE * FINE)
    good[0] = False
    lb[good[comp]] = N["toggle"]
    ink = (zone & (lb == INK)).astype(np.uint8)
    lb[(cv2.morphologyEx(ink, cv2.MORPH_OPEN, disc(6)) > 0) & ~grow(good[comp], 5)] = N["robe_shade"]
    # black patches: deep shade that is as dark as the ink on the sheet. They become shade, and one even line stays round her
    edge = cv2.distanceTransform(cv2.copyMakeBorder((lb > 0).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]
    ink = lb == INK
    deep = cv2.morphologyEx(cv2.copyMakeBorder(of(lb, "robe_shade").astype(np.uint8), 40, 40, 40, 40, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, disc(9))[40:-40, 40:-40] > 0
    lb[ink & deep & (edge > 6) & (edge < 34)] = N["robe_shade"]                   # a second line just inside the outline
    framed = cv2.copyMakeBorder(ink.astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT)
    core = ink & (cv2.erode(cv2.morphologyEx(framed, cv2.MORPH_OPEN, disc(8)), disc(4))[1:-1, 1:-1] > 0)
    fat = lambda r: cv2.morphologyEx(framed, cv2.MORPH_OPEN, disc(r))[1:-1, 1:-1] > 0
    side = ink & fat(4) & (edge > 7.2) & (edge < 30) & ~grow(of(lb, "belt", "belt_shade", "toggle", "wood", "hair", "skin", "stub"), 10)
    thick = core | side & fat(8)
    core |= side
    if core.any():
        far = lb.copy()
        spread(far, core, lb > 1)
        dark = {"robe": "robe_shade", "moss": "moss_shade", "belt": "belt_shade", "hair": "hair_shade", "wood": "robe_shade", "wood_shade": "robe_shade", "toggle": "robe_shade", "stub": "robe_shade", "pin": "hair_shade"}
        skull = np.hypot(xx - pt(mark["head"])[0], yy - pt(mark["head"])[1]) < 0.42 * K
        far[skull & (far == N["wood"])] = N["hair_shade"]
        for a, b in dark.items():
            lb[core & (far == N[a])] = N[b if a not in ("robe", "moss") else a]
            lb[thick & (far == N[a])] = N[b]
        for a in ("robe_shade", "moss_shade", "belt_shade", "hair_shade", "shoe"):
            lb[core & (far == N[a])] = N[a]
        foot = cv2.morphologyEx(cv2.copyMakeBorder((core & (yy > (win[3] - 0.16) * K)).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.MORPH_OPEN, disc(7))[1:-1, 1:-1]
        n, comp, stat, _ = cv2.connectedComponentsWithStats(foot)
        toe = np.where((lb[-80 * FINE:] > 0).any(0))[0][-1]
        big = (stat[:, 4] > 20 * FINE * FINE) & (stat[:, 0] + stat[:, 2] > toe - 12 * FINE)
        big[0] = False
        lb[grow(big[comp], 2) & core] = N["shoe"]
    for turn in range(2):
        bad = np.zeros(lb.shape, bool)
        for c in ("robe", "robe_shade", "moss", "moss_shade", "belt", "belt_shade", "hair", "hair_shade", "wood", "wood_shade", "shoe", "stub", "pin", "iris"):
            n, comp, stat, _ = cv2.connectedComponentsWithStats(of(lb, c).astype(np.uint8), connectivity=4)
            small = stat[:, 4] < SPECK.get(c, 12) * FINE * FINE
            small[0] = False
            bad |= small[comp]
        n, comp, stat, _ = cv2.connectedComponentsWithStats((lb == INK).astype(np.uint8), connectivity=8)
        small = stat[:, 4] < 10 * FINE * FINE
        small[0] = False
        bad |= small[comp]
        n, comp, stat, _ = cv2.connectedComponentsWithStats((lb == 0).astype(np.uint8), connectivity=4)
        small = stat[:, 4] < 14 * FINE * FINE
        small[0] = False
        bad |= small[comp]
        spread(lb, bad, ~bad & (lb > 0))
    for a, b in (("robe_shade", "robe"), ("moss_shade", "moss")):                       # a scrap of shade is no fold
        m = of(lb, a)
        n, comp, stat, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, disc(9)))
        small = stat[:, 4] < (90 if a == "robe_shade" else 130) * FINE * FINE
        small[0] = False
        lb[small[comp] & m & ~grow(of(lb, "belt", "belt_shade", "toggle", "wood", "hair", "hair_shade", "skin", "stub"), 12)] = N[b]
    for turn in range(2):                                    # one weight for all lines: the broad ones came out a little too heavy
        ink = lb == INK
        broad = grow(cv2.morphologyEx(ink.astype(np.uint8), cv2.MORPH_OPEN, disc(4)) > 0, 1)
        spread(lb, ink & broad & ~(cv2.erode(ink.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0) & ~(grow(lb == 0, 7)), ~ink & (lb > 0))
    return lb


def threads(lb):
    """Ink that belongs to nothing, what is left of a hand that was taken away, a thread that hangs from a sleeve."""
    off = cv2.distanceTransform((lb <= INK).astype(np.uint8), cv2.DIST_L2, 5)
    far = (lb == INK) & (off > 3.4 * FINE)
    out = grow(lb == 0, 8)
    lb[far & out] = 0
    lb[far & ~out] = N["robe_shade"]
    n, comp, stat, _ = cv2.connectedComponentsWithStats((lb > 0).astype(np.uint8), connectivity=8)
    small = stat[:, 4] < 60 * FINE * FINE
    small[0] = False
    lb[small[comp]] = 0
    n, comp, stat, _ = cv2.connectedComponentsWithStats((lb == 0).astype(np.uint8), connectivity=4)
    small = stat[:, 4] < 12 * FINE * FINE
    small[0] = False
    spread(lb, small[comp], lb > 0)
    edge = cv2.distanceTransform(cv2.copyMakeBorder((lb > 0).astype(np.uint8), 1, 1, 1, 1, cv2.BORDER_CONSTANT), cv2.DIST_L2, 5)[1:-1, 1:-1]
    pale = of(lb, "wood", "wood_shade", "skin", "skin_shade", "toggle", "clapA", "clapB", "hole", "iron", "knob")
    lb[(lb > 1) & (edge > 0) & (edge < np.where(of(lb, "pin"), 5.0, np.where(pale, 6.8, 9.4)))] = INK           # her outline is as heavy as the other enemies'
    return lb


# Single places, in finished pixels: a patch of one colour, a line of that width, or a toggle from end to end. ON: from the joint of her neck
ON = {
    "seek_00": [("bone", [(-2, 9.2), (12.6, 10.0)])],
    "seek_01": [("bone", [(-3.2, 8.8), (9.6, 12.7)])],
    "seek_02": [("bone", [(-1.2, 8.6), (10.6, 12.9)])],
    "turn_00": [("pin", [(-22, -35), (-39, -43.5)]), ("pin", [(-22, -28), (-41, -30)]), ("bun", [(-18.5, -26)]), ("tint", [(-5, -23), (8, -23), (8, -15), (2, -11), (-4, -16)], "hair_shade", "skin_shade")],
    "turn_01": [("none", [(-17, -40), (17, -40), (14, -17), (-1, -14), (-13, -13.6)])],
    "relight_02": [("bone", [(0, 13.4), (14.4, 13.8)]), ("bone", [(.8, 25.2), (15.4, 25.6)])],
    "hurt_00": [("bone", [(4.6, 5.6), (19.0, -.2)]), ("robe", [(12, 28), (23, 28), (23, 38), (12, 38)])],
    "stagger_00": [("bone", [(2.2, 4.4), (14.2, -3.0)])],
    "stagger_01": [("bone", [(-3, 9.2), (11.8, 13.4)])],
    "stunned_00": [("bone", [(3.2, 12.4), (8.8, 16.6)]), ("bone", [(3.6, 22.6), (9.4, 26.8)])],
}
BY_HAND = {
    "stunned_00": [("calm", [(214, 395), (247, 395), (247, 462), (214, 462)]), ("calm", [(240, 306), (262, 312), (272, 346), (246, 346)]), ("none", [(257.6, 400), (272, 394), (272, 411), (257.6, 411)]), ("none", [(260.6, 440), (270, 440), (270, 450), (260.6, 450)])],
    "strike_01": [("tint", [(219, 296), (240, 296), (240, 310), (219, 310)], "robe_shade", "robe")],
    "strike_02": [("calm", [(200, 268), (214, 268), (214, 298), (200, 298)])],
    "turn_00": [("skin_shade", [(186.6, 170), (193, 170), (193.4, 181), (187.4, 181)])],
    "halt_01": [("robe", [(189, 321), (204, 321), (204, 331), (189, 331)]), ("ink", [(195.5, 317), (190.6, 331)], 1.5)],
    "lift_02": [("none", [(168, 151), (193, 151), (190, 171), (170, 171)])],
    "hurt_00": [("tint", [(218, 350), (240, 350), (240, 400), (218, 400)], "robe_shade", "robe")],
    "stagger_00": [("tint", [(216, 355), (240, 355), (240, 405), (216, 405)], "robe_shade", "robe"), ("shoe", [(270, 493), (277, 495), (282.6, 497.6), (282, 503.4), (270, 503.4)]),
                   ("moss", [(226, 499), (257, 499), (257.5, 503.6), (226, 503.6)]), ("ink", [(214, 501.6), (228, 503.9), (262, 503.9)], 1.8)],
    "stagger_01": [("tint", [(248, 425), (272, 425), (272, 460), (248, 460)], "robe_shade", "robe"), ("robe", [(263, 452), (267, 452), (276, 476), (270, 480)])],
    "hurt2_01": [("tint", [(245, 494), (286, 494), (286, 506), (245, 506)], "shoe", "moss"), ("none", [(236, 501.2), (300, 501.2), (300, 510), (236, 510)]), ("ink", [(232, 500.4), (286, 500.4)], 1.8)],
    "rise_01": [("moss", [(226, 497), (277, 488), (281, 490), (285, 499), (284, 500.6), (226, 500.6)]), ("ink", [(231.5, 480), (232.8, 497)], 1.6), ("none", [(222, 501.4), (300, 501.4), (300, 512), (222, 512)]), ("ink", [(220, 500.6), (286, 500.6, 1), (280.6, 489)], 1.8)],
    "relight_00": [("none", [(302.6, 338), (318, 338), (318, 354), (301.6, 354)]), ("tint", [(282, 338), (300, 338), (300, 366), (282, 366)], "robe", "robe_shade")],
    "dark_01": [("calm", [(236, 236), (262, 236), (272, 300), (236, 300)])],
    "hurt2_00": [("calm", [(246, 231), (272, 234), (268, 274), (246, 290)]), ("calm", [(203, 335), (241, 335), (241, 372), (203, 372)])],
    "rise_00": [("calm", [(240, 262), (262, 262), (262, 300), (240, 300)])],
    "turn_01": [("none", [(250, 280), (300, 284), (300, 322), (262, 318), (252, 304)])],
}


AFTER = {                                                    # the same, when her hands are on
    "rise_00": [("robe", [(243.4, 371), (252, 371), (252, 386), (244.4, 386)])],
}


def tread(lb):
    """Every drawing stands on the same line: the lowest part is stretched a little until it does."""
    low = np.where((lb > 0).any(1))[0][-1] + 1
    a, b = 436 * FINE, round((FLOOR + .9) * FINE)
    if low == b or not 494 * FINE < low < 512 * FINE:
        return lb
    y = np.arange(lb.shape[0])
    of_ = np.where(y < a, y, a + (y - a) * (low - a) / (b - a))
    of_ = np.clip(np.round(np.where(of_ > low - 1, np.maximum(of_, low), of_)), 0, lb.shape[0] - 1).astype(int)
    return lb[of_]


def by_hand(lb, name, neck, last=None):
    for table, at in ((BY_HAND, (0, 0)), (ON, neck)) if last is None else ((last, (0, 0)),):
        for colour, pts, *wide in table.get(name, []):
            p = Pen(lb.shape, [[FINE, 0, at[0]], [0, FINE, at[1]]])
            if colour == "bone":
                ends = [curve([(x + 1.9, y), (x, y + 1.9), (x - 1.9, y), (x, y - 1.9)], True) for x, y in pts]
                for e in ends:
                    p.line(np.r_[e, e[:1]], 2.6)
                p.line(pts, 4.4), p.line(pts, 1.8, colour="toggle")
                for e in ends:
                    p.fill(e, "toggle")
            elif colour == "tint":
                lb[p.mask(pts) & of(lb, wide[0])] = N[wide[1]]
                continue
            elif colour == "pin":
                (a, b), h = np.array(pts, float), None
                p.line([a, b], 3.2), p.line([a + (b - a) * .45, b], 4.7), p.line([a, b], 1.1, colour="pin"), p.line([a + (b - a) * .45, b], 2.3, colour="pin")
            elif colour == "bun":
                t = np.linspace(0, 2 * np.pi, 33)
                o = np.array(pts[0]) + np.stack([9.8 * np.cos(t), 8.8 * np.sin(t)], 1)
                p.fill(o, "hair_shade"), p.fill(np.array(pts[0]) + (-1.6, -2) + np.stack([5.6 * np.cos(t), 5 * np.sin(t)], 1), "hair"), p.line(o, 1.6)
            elif colour == "calm":                             # no lines in the dark
                m = p.mask(pts) & (lb == INK) & ~grow(of(lb, "robe", "moss", "belt", "wood", "toggle"), 6) & ~grow(lb == 0, 6)
                lb[m] = N["robe_shade"]
                continue
            elif wide:
                p.line(curve(pts), wide[0], colour=colour)
            else:
                p.fill(pts, colour)
            lb[p.on] = p.lb[p.on]
    return lb


# The same plain sash in every drawing in which it is seen from the front: knot, tilt, band, lean and length of the ends
SASH = {
    "halt_00": ((199.7, 248.1),), "halt_01": ((203, 248.1),), "turn_00": ((201.8, 248.1),), "seek_00": ((206.2, 249.3),),
    "seek_01": ((224.5, 254.2), 6, (7.4, 7), -.5, 91), "seek_02": ((232.5, 255), 6, (8.6, 7), -.9, 92),
    "lift_00": ((218.7, 267), 8, (8, 7), 0, 89), "lift_01": ((210, 246.7),), "lift_02": ((204.5, 240.5), -3, (14, 13), 2.4, 92),
    **{f"lift_{i:02d}": ((202.4, 243), -3, (14, 13), 2.4, 92) for i in range(3, 8)},
    "strike_00": ((258, 272), 25, (20, 0), 3.4, 87), "strike_01": ((257.4, 279.5), 17, (19, 0), 1, 94), "strike_02": ((234.5, 261.7), 5, (13, 7), 1.7, 96),
    "dark_00": ((201, 254), 6, (18, 11), 2, 108), "dark_02": ((209.5, 280.5), 37, (28.5, 0), 3.7, 108), "dark_03": ((213.7, 287.5), 42, (27.5, 0), 4.3, 104),
    "dark_01": ((215, 273), 0, (0, 0), 0, 100, 0, [(203, 330), (222, 314), (236, 318), (236, 390), (195, 390), (195, 334)], 338),
    "hurt2_00": ((213, 288), 0, (0, 0), 0, 96, 0, [(200, 333.6), (250, 328), (250, 400), (200, 400)], 362),
    "hurt2_01": ((217, 262), 0, (0, 0), 0, 98, 0, [(206, 303), (214, 293), (226, 287), (240, 287), (240, 380), (200, 380), (200, 308)], 303),
    "rise_00": ((219, 296), 0, (0, 0), 0, 98, 0, [(200, 377), (240, 377), (240, 402), (200, 402)]),
    "relight_00": ((210.7, 269.5), 23, (27, 0), 4.1, 110), "relight_01": ((216, 255), 0, (7.6, 8.6), 1, 112), "relight_02": ((203.6, 251.3),),
    "hurt_00": ((183.7, 250.7), -17, (19.5, 14.5), 1.9, 109), "hurt_01": ((206.7, 252.5), 3, (11, 6.6), -.8, 108),
    "stagger_00": ((164, 254.5), -26, (18, 17), 5, 104), "stagger_01": ((203.7, 298.7), 3, (12, 7.4), 0, 101), "rise_01": ((210, 252.5), 2, (10.6, 7.6), 0, 107),
}

CLEAR = ("dark_00", "dark_01", "dark_02", "dark_03", "relight_00", "relight_01", "relight_02", "hurt_00", "hurt_01", "hurt2_00", "hurt2_01", "rise_00", "rise_01", "stunned_00", "stagger_01")    # nothing but the rod beyond her fist

SPECK = {"robe": 30, "robe_shade": 36, "moss": 30, "moss_shade": 30, "belt": 12, "belt_shade": 14, "hair": 12, "hair_shade": 20, "iris": 1, "stub": 40, "pin": 40}
EYES = {"hurt_00": "shut", "hurt2_00": "shut", "stagger_00": "shut", "stunned_00": "dull"}


def mend(whole, clip, i, mark, win, k, rows, keep=True):
    """Called by fit.py: keeps the drawing as it was cut out."""
    if keep:
        import fit
        body = fit.passes(f"{ROOT}/build/raw/keeper/{clip}_{i:02d}.body.exr")
        os.makedirs(KEPT, exist_ok=True)
        np.savez_compressed(f"{KEPT}/{clip}_{i:02d}.npz", out=whole, A=body["A"] > 0.5, Z=np.where(body["A"] > 0.5, body["Z"] - 60, 0).astype(np.float16))
    return whole


def table():
    h = lambda c: [int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([[0, 0, 0], h(SPEC["ink"][1])] + [h(r[1]) for r in SPEC["colours"].values()] + [h(c) for c in MORE.values()], np.float32)


def save(lb, name):
    sys.path.insert(0, f"{ROOT}/art/ink")
    import ink
    ink.save(f"{OUT}/{name}.png", ink.down(table()[lb], (lb > 0).astype(np.float32), FINE))


# ------------------------------------------------------------------ her robe when she stands and glides
# In these three only the skirt moves: her upper body is one drawing for the whole clip, the skirt below it is drawn from curves. How far its edges
# go out was measured on all the finished drawings of the clip and smoothed over the round, so there can be more drawings than were painted.
# from: the drawing the upper body comes from; count, dur: drawings in one round, and how many ticks each stands; left, right, shade, fold, open: from the
# waist down to where the wave begins, in finished pixels; at: how far across the skirt (0 left, 1 right) fold and opening lie further down
LOOPS = {
    "idle": dict(base="halt_01", count=13, dur=6, more=1.35, left=[(177, 287), (167.7, 318.7), (163.4, 336)], right=[(225, 291.7), (235.4, 329)], wide=[(326, 4.6), (350, 6.5), (420, 8.5), (490, 6)], peak=.57, lift=(0, 0),
                 fold=[(195.5, 317), (187.5, 339.6)], at=[(352, .30), (398, .262), (443, .27)], open=[(210.5, 336)], split=[(350, .62), (400, .624), (504, .69)], keep=(1, 358), sash=(203, 248.1), swing=(1.1, -.3), wedge=3.0),
    "walk": dict(base="walk_00", count=16, dur=3, more=1.0, left=[(179, 290), (176.7, 302), (174.6, 324), (172.8, 338)], right=[(222, 260), (236.7, 327)], wide=[(326, 4.0), (350, 5.2), (420, 8.5), (490, 5)], peak=.636, lift=(4.2, 0),
                 fold=[(193.5, 303.7), (189.4, 336)], at=[(350, .234), (375, .25), (443, .345)], open=[(220.4, 336)], split=[(350, .68), (396, .706), (504, .74)], keep=(0, 0), sash=(212, 248.8), swing=(2.4, -1.8), wedge=4.5),
    "back": dict(base="back_00", count=14, dur=3, more=1.0, left=[(173.3, 262.5), (165, 300), (156.7, 333)], right=[(222.3, 287.5), (226.6, 316.7), (228.8, 326), (230.6, 335)], wide=[(326, 2.6), (350, 3.0), (420, 5.5), (490, 4)], peak=.53, lift=(0, 4.0),
                 fold=[(175.4, 303), (172.2, 337)], at=[(352, .245), (399, .248), (443, .28)], open=[(204.2, 336)], split=[(350, .656), (399, .668), (504, .69)], keep=(-1, 362), sash=(194.5, 248.8), swing=(2.0, 1.4), wedge=4.0, dark=[(326, 6.6), (350, 9), (399, 8.5), (420, 8), (490, 4)]),
}
ROW = np.arange(350, 491, 10)                               # where the edges are measured
MOSS = [(0, 28), (.127, 30), (.145, 27), (.17, 23), (.19, 25), (.21, 29), (.23, 33), (.255, 33), (.28, 37), (.297, 38), (.31, 27.5), (.34, 28), (.364, 27), (.38, 22.5), (.4, 27.5), (.424, 27.5), (.446, 19.2), (.467, 18.5), (.485, 22),
        (.51, 25), (.533, 32), (.55, 35.5), (.57, 43.5), (.594, 49.5), (.618, 54), (.636, 55.5), (.655, 53), (.675, 41), (.7, 39.5), (.725, 36), (.74, 32), (.764, 30), (.788, 26), (.806, 29), (.824, 30), (.85, 26), (.87, 25), (.89, 25.5),
        (.91, 29), (.933, 31), (.955, 29), (1, 27)]
FLOOR = 504.6


def measured(clip):
    """Left and right edge of the skirt in every painted drawing of a clip, and how both go through a round: rows x (mean, cos, sin, cos 2, sin 2)."""
    q = []
    for f in [f"{KEPT}/{LOOPS[clip]['base']}.npz"] + sorted(glob.glob(f"{KEPT}/{clip}_*.npz")):
        lb = np.load(f)["out"]
        m = (lb > 0) & ~grow(of(lb, "shoe"), 12)
        row = [np.where(m[y * FINE + 1])[0] for y in ROW]
        tip = np.where(m[475 * FINE:].any(0))[0]
        q.append(np.r_[[x[0] / FINE for x in row], tip[0] / FINE, [x[-1] / FINE for x in row], tip[-1] / FINE])
    first, q = q[0], q[1:]
    n = len(q)
    t = np.arange(n) / n * 2 * np.pi
    A = np.stack([np.ones(n), np.cos(t), np.sin(t)] + ([np.cos(2 * t), np.sin(2 * t)] if n > 4 else []), 1)
    c = np.linalg.lstsq(A, np.array(q), rcond=None)[0]
    m = len(ROW) + 1
    if clip == "back":                                      # up there the tip of her sleeve hangs before it
        c[:, 0] = c[:, 1] + (c[:, 1] - c[:, 2]) * .9
        first[0] = first[1] * 1.9 - first[2] * .9
    if clip == "idle":                                      # and there the shoe
        c[:, -2] = c[:, -3] * 2 - c[:, -4]
        c[:, -1] = c[:, -2] * 2 - c[:, -3] + [2.0, 0, 0]
        first[0], first[m] = first[1] * 1.9 - first[2] * .9, first[m + 1] * 2 - first[m + 2]
    c[1:3] *= LOOPS[clip]["more"]
    c[3:] *= .7
    soft = np.clip((np.r_[ROW, 500] - 336) / 96, 0, 1)       # it begins at the hips, where the painted part ends
    soft = np.tile(soft * soft * (3 - 2 * soft), 2)
    c *= soft
    c[0] += (1 - np.minimum(soft * 1.6, 1)) * first + (np.minimum(soft * 1.6, 1) - soft) * c[0] / np.maximum(soft, 1e-6)
    return np.moveaxis(c.reshape(len(c), 2, -1), 0, 2)      # side, row, part


def through(points, y):
    p = np.array(points, float)
    return np.interp(y, p[:, 0], p[:, 1])


def smoother(x, y, n=5):
    return np.convolve(np.pad(x, n, mode="edge"), np.hanning(2 * n + 3)[1:-1] / np.hanning(2 * n + 3)[1:-1].sum(), "valid")


def sash(lb, at, tilt=0.0, band=(13.8, 12.6), lean=0.0, long=92.0, swing=0.0, seen=None, dusk=None):
    """The band round her waist, its knot and the two plain ends. at: the middle of the knot; tilt: of the band; band: how far it can be seen to the
    left and right of it; lean: of the ends, long: how far down they come; swing: how far out the lowest point swings. Finished pixels, degrees.
    seen: only in there, where her sleeve hangs before it; dusk: above this height it lies in the shadow of that sleeve."""
    def way(d):
        d = np.radians(d)
        return np.column_stack([np.array([[np.cos(d), -np.sin(d)], [np.sin(d), np.cos(d)]]) * FINE, np.array(at) * FINE])
    p = Pen(lb.shape, way(-lean))
    def hang(points, shut=True):                            # what hangs swings, the lower the more
        q = curve(points, shut)
        d = np.maximum(q[:, 1], 0) / 92
        return np.stack([q[:, 0] + swing * d ** 1.5, q[:, 1] * long / 92], 1)
    for shape, crease in (([(-5.6, 4, 1), (.4, 4, 1), (.6, 40), (-.2, 74.6, 1), (-4.8, 73.4), (-10, 74.2, 1), (-7.8, 40)], [(-3.4, 14), (-4.8, 66)]),
                          ([(-2, 4, 1), (5.6, 4, 1), (7.8, 46), (10.8, 93.6, 1), (4.2, 91.6), (-3.4, 92.4, 1), (-2.4, 46)], [(2.2, 24), (3.8, 84)])):
        q = hang(shape)
        m = p.fill(q, "belt")
        p.fill([(-12, 2), (12, 2), (12, 10.6), (-12, 11.6)], "belt_shade", m)
        p.line(np.r_[q, q[:1]], 1.6), p.line(hang(crease, False), 1.1, (.7, .5))
    p.M = way(tilt)
    l, r = band
    if l + r > 0:
        q = curve([(-l, -5.6, 1), (0, -7), (r, -5.0, 1), (r - .2, 6.8, 1), (0, 7.6), (-l + .2, 6.6, 1)], True)
        p.fill(q, "belt"), p.line(np.r_[q, q[:1]], 1.6)
        if l > 7:
            p.line([(-l, .4), (-5, .1)], 1.2)
        if r > 7:
            p.line([(5, .6), (r, .8)], 1.2)
    q = curve([(-5.6, -7.6), (0, -8.4), (5.8, -7.4), (6.8, -.4), (5.4, 7.0), (-.2, 8.0), (-5.2, 6.8), (-6.6, -.4)], True)
    m = p.fill(q, "belt")
    p.fill([(-8, 4.4), (8, 4.4), (8, 10), (-8, 10)], "belt_shade", m)
    p.line(np.r_[q, q[:1]], 1.6), p.line([(-2.2, -7), (-.6, -2.6)], 1.1, (.9, .5))
    if seen:
        p.on &= Pen(lb.shape, [[FINE, 0, 0], [0, FINE, 0]]).mask(seen)
    if dusk:
        up = p.on & (np.arange(lb.shape[0])[:, None] < dusk * FINE)
        lb[up & of(p.lb, "belt")] = N["belt_shade"]
        p.on &= ~(up & of(p.lb, "belt"))
    lb[p.on] = p.lb[p.on]
    return lb


def unbelted(lb, at, long=92, seen=None):
    """Takes the painted sash away, and the small shadows that lay beside it."""
    yy, xx = np.mgrid[:lb.shape[0], :lb.shape[1]].astype(np.float32) / FINE
    ends = (np.abs(xx - at[0] - 5) < 20) & (yy > at[1]) & (yy < at[1] + max(long, 104) + 12)
    near = ends | (np.hypot(xx - at[0], yy - at[1]) < 34)
    if seen:
        ends = near = grow(Pen(lb.shape, [[FINE, 0, 0], [0, FINE, 0]]).mask(seen), 12) & (np.abs(xx - at[0] - 2) < 16)
    belt = of(lb, "belt", "belt_shade")
    bad = near & grow(belt, 14) & (belt | (lb == INK))
    spread(lb, bad, ~grow(bad, 1) & (lb > INK) & ~belt)
    n, comp, stat, _ = cv2.connectedComponentsWithStats((ends & (yy > at[1] + 14) & of(lb, "robe_shade")).astype(np.uint8), connectivity=4)
    small = stat[:, 4] < 70 * FINE * FINE
    small[0] = False
    lb[small[comp]] = N["robe"]
    n, comp, stat, mid = cv2.connectedComponentsWithStats((lb == INK).astype(np.uint8))      # and what is left of its lines
    hit = np.zeros(n, bool)
    hit[np.unique(comp[near & (lb == INK)])] = True
    small = hit & (stat[:, 4] < 24 * FINE * FINE)
    small[0] = False
    spread(lb, small[comp], (lb > INK) & ~small[comp])
    return lb


def skirt(lb, clip, t):
    """The robe from the hips down, t: where in the round, 0 to 1."""
    a = LOOPS[clip]
    c = measured(clip)
    w = np.array([1, np.cos(2 * np.pi * t), np.sin(2 * np.pi * t), np.cos(4 * np.pi * t), np.sin(4 * np.pi * t)])[:c.shape[2]]
    edges = c @ w                                           # side x row
    lift = [q * (.5 + .5 * np.cos(2 * np.pi * (t - .02))) for q in a["lift"]]
    edges[0] += .9                                          # they were measured outside the line
    edges[1] -= .9
    side = []
    for j, top in enumerate((a["left"], a["right"])):
        pts = [*[(x + .9 - 1.8 * j, y) for x, y in top], *[(x, y) for x, y in zip(edges[j][:-1], ROW)], (edges[j][-1], FLOOR - 1.2 - lift[j])]
        side.append(curve(pts))
    y = np.arange(286, 506.0)
    L, R = (np.interp(y, q[:, 1], q[:, 0]) for q in side)
    lb = unbelted(lb, a["sash"])
    # below the hips nothing is left of the painted one
    yy, xx = np.arange(lb.shape[0])[:, None], np.arange(lb.shape[1])[None, :]
    low = np.broadcast_to(yy >= 343 * FINE, lb.shape).copy()
    where, until = a["keep"]
    if where:
        full = np.arange(lb.shape[0]) / FINE
        rim = np.interp(full, y, R if where > 0 else L)[:, None] * FINE
        low &= ~((yy < until * FINE) & ((xx > rim + 2) if where > 0 else (xx < rim - 2)))
    lb[low] = 0
    p = Pen(lb.shape, [[FINE, 0, 0], [0, FINE, 0]])
    if clip == "idle":                                      # the tip of her shoe, as she came to stand
        q = curve([(250, 484, 1), (263, 486), (272, 490), (277.5, 496), (278, 504.4, 1), (250, 504.4, 1)], True)
        p.fill(q, "shoe"), p.line(np.r_[q, q[:1]], 1.7)
    l, r_ = side
    n0, n1 = (np.argmax(q[:, 1] >= 326) for q in side)
    hem = curve([(*l[-1], 1), (l[-1][0] + 26, FLOOR - lift[0] * .45 + .2), (l[-1][0] + 60, FLOOR), (r_[-1][0] - 40, FLOOR), (r_[-1][0] - 16, FLOOR - lift[1] * .45), (*r_[-1], 1)])
    body = np.concatenate([l[n0:], hem, r_[n1:][::-1]])
    m = p.fill(body, "robe")
    # shade: along the back edge, wider and narrower as the wave goes down
    wave = lambda lag: np.sin(2 * np.pi * (t - lag))
    soft = np.clip((y - 330) / 70, 0, 1)
    b = through(a["wide"], y) * (1 + soft * .42 * np.sin(2 * np.pi * (t - (y - 330) / 330)))
    on = y >= 326
    p.fill(np.concatenate([np.stack([L - 9, y], 1)[on], np.stack([L + b + .9, y], 1)[on][::-1]]), "robe_shade", m)
    if "dark" in a:
        b = through(a["dark"], y) * (1 + soft * .4 * np.sin(2 * np.pi * (t - (y - 330) / 330 + .3)))
        p.fill(np.concatenate([np.stack([R + 9, y], 1)[on], np.stack([R - b, y], 1)[on][::-1]]), "robe_shade", m)
    f = curve([*a["fold"], *[(np.interp(v, y, L) * (1 - u) + np.interp(v, y, R) * u, v) for v, u in a["at"]]])
    deep = np.maximum(wave(.25) * .5 + .5, .12) * a["wedge"] * np.sin(np.clip((f[:, 1] - 352) / 92, 0, 1) * np.pi) ** 1.5
    p.fill(np.concatenate([f, (f - np.stack([deep, 0 * deep], 1))[::-1]]), "robe_shade", m)
    u = np.array([(x - l[-1][0]) / (r_[-1][0] - l[-1][0]) for x in np.arange(l[-1][0] - 4, r_[-1][0] + 5, 1.0)])
    h = np.interp(np.interp(u, [0, a["peak"], 1], [0, .636, 1]), *np.array(MOSS).T) * (1 + .03 * np.sin(2 * np.pi * (t - u)))
    x = l[-1][0] + u * (r_[-1][0] - l[-1][0])
    ground = np.interp(x, hem[:, 0], hem[:, 1])
    top = np.stack([x, ground - h], 1)
    p.fill(np.concatenate([top, [(x[-1], 512), (x[0], 512)]]), "moss", m)
    o = curve([*a["open"], *[(np.interp(v, y, L) * (1 - u) + np.interp(v, y, R) * u, v) for v, u in a["split"]]])
    p.line(f, 1.35, (1.2, .5)), p.line(o, 1.6)
    p.line(l[n0:], 1.9), p.line(r_[n1:], 1.9), p.line(hem, 1.9)
    p.on[yy[:, 0] > 505.6 * FINE] = False
    lb[p.on] = p.lb[p.on]
    s = a["swing"]
    return sash(lb, a["sash"], swing=s[1] + s[0] * wave(.18))


def marks():
    """Where her joints, hook, rod and clappers are in every pose of the rough model: from the last render, and kept, so that the render itself can go."""
    kept, raw = f"{ROOT}/build/redraw/keeper/marks.json", sorted(glob.glob(f"{ROOT}/build/raw/keeper/*.json"))
    if raw and (not os.path.exists(kept) or os.path.getmtime(kept) < max(map(os.path.getmtime, raw))):
        json.dump({os.path.basename(f)[:-5]: json.load(open(f)) for f in raw}, open(kept, "w"), separators=(",", ":"))
    return json.load(open(kept))


# While she kneels she only breathes: one drawing, bent softly through the three poses of the rough model, so that nothing in it flickers
BREATH = {"stunned": dict(base="stunned_00", count=14, dur=3)}


def between(poses, t):
    """What lies between poses that stand evenly in a round (each a dict of points): t from 0 to 1, soft all the way round."""
    a = poses[0]
    if isinstance(a, dict):
        return {k: between([p[k] for p in poses], t) if k not in ("faces", "dur", "held", "pose") else v for k, v in a.items()}
    if isinstance(a, list):
        return [between(list(p), t) for p in zip(*poses)]
    n = len(poses)
    return float(sum(p * (1 + 2 * np.cos(2 * np.pi * (t - i / n))) / n for i, p in enumerate(poses)))


def bent(pictures, old, new, pt):
    """Moves a drawing from one pose to another: every place goes with the joints near it, the hem stays where it is."""
    a = [pt(old["joints"][k]) for k in ("top", "neck", "waist", "shoulderN", "elbowN", "wristN", "shoulderF", "elbowF", "wristF", "grip")]
    b = [pt(new["joints"][k]) for k in ("top", "neck", "waist", "shoulderN", "elbowN", "wristN", "shoulderF", "elbowF", "wristF", "grip")]
    still = [np.array([x, y]) * FINE for x in range(10, 330, 20) for y in (470.0, 505.0)]
    at, by = np.array(b + still), np.array([p - q for p, q in zip(b, a)] + [np.zeros(2)] * len(still))
    H, W = pictures[0].shape
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32)
    w = np.stack([1 / ((xx - p[0]) ** 2 + (yy - p[1]) ** 2 + (12 * FINE) ** 2) ** 1.5 for p in at])
    move = [cv2.resize(((w * by[:, i, None, None]).sum(0) / w.sum(0)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR) for i in (0, 1)]
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    return [cv2.remap(q, xx - move[0], yy - move[1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE) for q in pictures]


def rounds():
    """Tells pack.py how many drawings the three rounds have now and how long each stands (art/paintover/keeper/poses.json)."""
    f = f"{OUT}/poses.json"
    d = json.load(open(f))
    for clip, a in LOOPS.items():
        d[clip].update(count=a["count"], loop=True, anchors=[{**d[clip]["anchors"][0], "dur": a["dur"]} for _ in range(a["count"])])
    for clip, a in BREATH.items():
        keys, poses = [k for k in d[clip]["anchors"][0] if k != "dur"], marks()[clip]["anchors"]
        near = lambda v: {k: near(q) for k, q in v.items()} if isinstance(v, dict) else [near(q) for q in v] if isinstance(v, list) else round(v, 4)
        each = [near(between([{k: p[k] for k in keys} for p in poses], i / a["count"])) for i in range(a["count"])]
        d[clip].update(count=a["count"], loop=True, anchors=[{"dur": a["dur"], **p} for p in each])
    with open(f, "w") as o:
        o.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in d.items()) + "\n}\n")


def one(name):
    bare = name == "bare_00"                                # idle_00 without her hands: the skirt is whole there, art/ink/chunks.py cuts it out
    clip, i = "idle" if bare else name[:-3], int(name[-2:])
    raw = marks()[clip]
    loop, breath = LOOPS.get(clip), BREATH.get(clip)
    mark, win = raw["anchors"][0 if loop or breath else i], raw["window"]
    pt = lambda p: np.array([(p[0] - win[0]) * K, (win[3] - p[1]) * K])
    base = (loop or breath or {"base": name})["base"]
    z = np.load(f"{KEPT}/{base}.npz")
    lb = by_hand(tidy(z["out"].copy(), base, win, mark, pt), base, pt(mark["joints"]["neck"]))
    deep = depth(z, lb.shape)
    if breath:
        was = mark
        mark = between(raw["anchors"], i / breath["count"])
        lb, deep = bent([lb, deep], was, mark, pt)
    e, j = mark["exact"], mark["joints"]
    if clip != "turn" or i:
        lb = head(lb, mark, pt, clip == "turn", EYES.get(base, "calm"))
    iron = [("rod", "iron", 1.6), ("knee", "knob", 1.6), ("ring", "iron", 1.6), ("hook", "iron", 1.5)]
    boards = [("clapB", "clapB", 1.5), ("holeB", "hole", 0), ("clapA", "clapA", 1.5), ("holeA", "hole", 0)]
    # both hands away first, then the far one, then the near one
    grip, wrist = pt(j["grip"]), pt(j["wristN"])
    down = OPEN.get(name)
    mid = wrist + (np.array([np.cos(np.radians(down)), np.sin(np.radians(down))]) * 17 * FINE if down is not None else (pt(mark["clapA"]) - wrist) * .45)
    lb, was, _ = without(lb, grip, 19, 13)
    lb, too, _ = without(lb, mid, 25 if down is None else 30)
    was |= too
    arm = pt(j["elbowN"]) - wrist
    lb, too, _ = without(lb, wrist + arm / np.linalg.norm(arm) * 16 * FINE, 15)
    was |= too
    if base in CLEAR:
        yy, xx = np.mgrid[:lb.shape[0], :lb.shape[1]]
        way = (grip - pt(j["elbowF"])) / np.linalg.norm(grip - pt(j["elbowF"]))
        lb[((xx - grip[0]) * way[0] + (yy - grip[1]) * way[1] > 2 * FINE) & (np.hypot(xx - grip[0], yy - grip[1]) < (17 if name in ("relight_02", "rise_01") else 24) * FINE)] = 0
    lb = whole(lb)
    if loop:
        lb = skirt(lb, clip, i / loop["count"])
    elif name == "halt_01":                                 # she has come to stand: from here on it is the robe she stands in
        lb = skirt(lb, "idle", -1 / 13)
    elif name in SASH:
        q = SASH[name]
        lb = sash(unbelted(lb, q[0], q[4] if len(q) > 4 else 92, q[6] if len(q) > 6 else None), *q)
    if bare:
        save(threads(lb), name)
        return name
    lb = limb(lb, pt(j["elbowF"]), pt(j["wristF"]), 9.0, was | (lb == 0))
    f = fist(lb.shape, grip, pt(mark["knee"]) - pt(e["rod"]["points"][0]))
    for part, colour, line in iron:
        lay(lb, colour, e[part], pt, line, deep if part == "rod" and name != "turn_01" else None, f.on)
    lb[f.on] = f.lb[f.on]
    g = feels(lb.shape, wrist, down) if down is not None else grips(lb.shape, mark, pt, clip == "turn" and i > 0)
    if down is not None:
        lb[g.on] = g.lb[g.on]
    for part, colour, line in boards:
        lay(lb, colour, e[part], pt, line, None, g.on if down is None else None)
    lb = limb(lb, pt(j["elbowN"]), wrist, 8.6, was)
    if down is None:
        lb[g.on] = g.lb[g.on]
    else:
        lay(lb, "hole", e["loop"], pt, 0)
    lb = threads(tread(by_hand(lb, name, (0, 0), AFTER)))
    save(lb, name)
    return name


def main():
    names = sorted([n for f in glob.glob(KEPT + "/*.npz") if (n := os.path.basename(f)[:-4])[:-3] not in LOOPS | BREATH] + [f"{c}_{i:02d}" for c, q in (LOOPS | BREATH).items() for i in range(q["count"])] + ["bare_00"])
    if sys.argv[1:]:
        names = [n for n in names if n in sys.argv[1:] or n[:-3] in sys.argv[1:]]
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or 2)) as ex:
        print(" ".join(ex.map(one, names)))
    rounds()


if __name__ == "__main__":
    main()
