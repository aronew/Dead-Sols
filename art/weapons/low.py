"""The knee slide under a low edge (clip `low`): her body for all nine sets, bent out of the finished drawings of the slide.

  python3 art/weapons/low.py                   her body for everybody: art/paintover/hero/body/low_*.png, and for the twin blades a second one,
                                               whose trailing hand is closed: art/paintover/hero_twin/body/low_*.png
  python3 art/weapons/arm.py hero_giant low    lays a weapon in, as always
  python3 art/weapons/slide.py katana low      the same for the katana

A finished body knows the colour of every pixel, not its shade of grey: so it can be cut along its own lines, bent and put together again without
a smeared edge. The joints of the 3D pose say where every piece goes. Pieces, from the back: her far arm, the foot she kneels on, her body from the
knees to the collar in one piece, bent at the waist, her head, the collar once more, her near arm.
"""
import json
import os
import sys

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, f"{ROOT}/art/ink", f"{ROOT}/art/redraw"]
import arm  # noqa: E402
import lay  # noqa: E402
from layout import meta, spec_of  # noqa: E402

BODIES = f"{ROOT}/art/paintover/%s/body"
WIN, K = [-1.75, -0.548611, 1.75, 2.951389], 576       # the sheet of a body: what part of the world, pixels to a cell
ROOM = 200, 840, 1360, 1760                             # where on it there is anything of her: left, top, right, bottom
FROM = 3                                               # the drawing of the slide her body and both arms come from
HEADS = [4, 2, 3, 4]                                   # and her head: each drawing of the slide has hair of its own
LINE = 6                                               # half as wide as the line around a figure

# Where the pieces are cut, in pixels of the sheet, along the lines that are there.
FAR = [(809, 1138), (1240, 1110), (1240, 1240), (1000, 1265), (930, 1262), (919, 1246), (910, 1228), (895, 1214), (850, 1192), (836, 1182), (830, 1172), (812, 1164)]
FOOT = [(590, 1710), (590, 1560), (760, 1530), (915, 1543), (926, 1556), (932, 1553), (950, 1564), (978, 1580), (984, 1600), (990, 1640), (1000, 1665), (1012, 1684), (1000, 1710)]
NEAR = [(440, 1640), (440, 1520), (560, 1340), (620, 1300), (650, 1240), (675, 1246), (690, 1238), (706, 1235), (724, 1236), (740, 1242), (756, 1257), (769, 1282), (771, 1300), (768, 1313), (750, 1336), (742, 1350),
        (700, 1420), (690, 1470), (560, 1640)]
FLAP = [(630, 1215), (655, 1180), (690, 1148), (720, 1138), (752, 1132), (768, 1165), (782, 1186), (800, 1196), (790, 1202), (748, 1204), (712, 1216), (702, 1240), (680, 1226)]
# her head goes down to the collar: the same line in each of the three drawings, moved to where her collar is there
CHIN = [(440, 1190), (440, 860), (900, 860), (900, 1080), (818, 1120), (812, 1146), (800, 1150), (786, 1152), (770, 1147), (756, 1139), (746, 1139), (724, 1144), (700, 1153), (660, 1172), (640, 1190)]
COLLAR = {2: (20, -15), 3: (0, 0), 4: (17, -8)}


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * t * (t * (6 * t - 15) + 10)


def px(p):
    return np.array([(p[0] - WIN[0]) * K, (WIN[3] - p[1]) * K])


def turned(a, b):
    """How far b is turned against a, both on the sheet."""
    return np.arctan2(a[0] * b[1] - a[1] * b[0], a @ b)


def about(t, of, to):
    """2x3: turns by t, and `of` comes to lie on `to`."""
    c, s = np.cos(t), np.sin(t)
    R = np.array([[c, -s], [s, c]])
    return np.column_stack([R, np.array(to) - R @ of])


def cut(marks, line, but=()):
    m = np.zeros(marks.shape, np.uint8)
    cv2.fillPoly(m, [np.array(line, np.int32)], 1)
    for b in but:
        cv2.fillPoly(m, [np.array(b, np.int32)], 0)
    return np.where(m > 0, marks, 0).astype(np.uint8)


def curve(pts, n=16):
    """A round line through the points."""
    p, out = [np.array(q, float) for q in pts], []
    for i in range(len(p) - 1):
        a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])


def fill(marks, pts, colour, only=None):
    m = np.zeros(marks.shape, np.uint8)
    cv2.fillPoly(m, [np.round(curve(pts) * 16).astype(np.int32)], 1, shift=4)
    marks[(m > 0) & (only if only is not None else True)] = colour


def stroke(marks, pts, r=LINE, ends=(1.0, 1.0)):
    """An ink line, thinner towards an end if it has to fade."""
    q = curve(pts, 40)
    for i, p in enumerate(q):
        t = i / (len(q) - 1)
        w = r * min(1.0, ends[0] + (1 - ends[0]) * t * 3, ends[1] + (1 - ends[1]) * (1 - t) * 3)
        cv2.circle(marks, tuple(np.round(p * 16).astype(int).tolist()), int(w * 16), 1, -1, shift=4)


def bent(marks, back):
    """A piece as it comes to lie. back: for a list of places on the sheet, where on the piece they come from."""
    x0, y0, x1, y1 = ROOM                              # nothing of her is anywhere else on the sheet
    h, w = y1 - y0, x1 - x0
    yy, xx = np.mgrid[0:h // 4 + 1, 0:w // 4 + 1].astype(np.float32) * 4                      # her bones bend softly: every fourth place is plenty
    M = np.array([[4, 0, 0], [0, 4, 0]], np.float32)
    x, y = (cv2.warpAffine(v.astype(np.float32), M, (w, h), flags=cv2.INTER_LINEAR) for v in back(xx + x0, yy + y0))
    x, y = x - x0, y - y0
    whole, marks = marks, marks[y0:y1, x0:x1]
    best, out = np.zeros((h, w), np.float32), np.zeros((h, w), np.uint8)
    for c in np.flatnonzero(np.bincount(marks.ravel(), minlength=256)):
        m = cv2.GaussianBlur((marks == c).astype(np.float32), (0, 0), 1.3)
        m = cv2.remap(m, x, y, cv2.INTER_LINEAR, borderValue=1.0 if c == 0 else 0.0) * (1.12 if c == 1 else 1.0)       # a thin line must not get lost
        out = np.where(m > best, c, out).astype(np.uint8)
        best = np.maximum(best, m)
    sheet = np.zeros_like(whole)
    sheet[y0:y1, x0:x1] = out
    return sheet


def stiff(M):
    R, t = M[:, :2], M[:, 2]
    return lambda x, y: ((x - t[0]) * R[0, 0] + (y - t[1]) * R[1, 0], (x - t[0]) * R[0, 1] + (y - t[1]) * R[1, 1])


def limb(a, b, c, A, B, C, soft=22):
    """An arm: two stiff bones a-b and b-c that come to lie on A-B and B-C, soft at the elbow."""
    a, b, c, A, B, C = (np.array(v, float) for v in (a, b, c, A, B, C))
    up, low = about(turned(b - a, B - A), a, A), about(turned(c - b, C - B), c, C)
    mid = (b - a) / np.linalg.norm(b - a) + (c - b) / np.linalg.norm(c - b)
    mid /= np.linalg.norm(mid)
    return bones([up, low], lambda x, y: [1 - (w := smooth((x - b[0]) * mid[0] + (y - b[1]) * mid[1], -soft, soft)), w])


def bones(Ms, weights):
    """The way back of a piece that follows several bones at once."""
    def forth(x, y):
        w = weights(x, y)
        X = sum(v * (M[0, 0] * x + M[0, 1] * y + M[0, 2]) for v, M in zip(w, Ms))
        Y = sum(v * (M[1, 0] * x + M[1, 1] * y + M[1, 2]) for v, M in zip(w, Ms))
        t = sum(v * np.arctan2(M[1, 0], M[0, 0]) for v, M in zip(w, Ms))
        return X, Y, t

    def back(X, Y):
        x, y = stiff(Ms[0])(X, Y)
        near = [stiff(M)(X, Y) for M in Ms]            # begin with the bone that finds itself nearest
        off = [np.hypot(*(np.array(forth(*q)[:2]) - (X, Y))) for q in near]
        k = np.argmin(off, 0)
        x, y = np.choose(k, [q[0] for q in near]), np.choose(k, [q[1] for q in near])
        for _ in range(24):
            a, b, t = forth(x, y)
            dx, dy = X - a, Y - b
            x, y = x + 0.8 * (np.cos(t) * dx + np.sin(t) * dy), y + 0.8 * (-np.sin(t) * dx + np.cos(t) * dy)
        return x, y
    return back


# the joints of the three drawings of the slide, in cells: art/blender/clips_hero.py
REST = {2: dict(neck=(-0.441, 0.878), top=(-0.466, 1.333)), 4: dict(neck=(-0.448, 0.872), top=(-0.467, 1.327)),
        3: dict(neck=(-0.467, 0.849), top=(-0.510, 1.302), waist=(-0.100, 0.450), chest=(-0.255, 0.669), shoulderN=(-0.483, 0.697), elbowN=(-0.692, 0.485), wristN=(-0.848, 0.259),
                shoulderF=(-0.337, 0.906), elbowF=(-0.037, 0.885), wristF=(0.237, 0.897), kneeN=(0.241, 0.127))}


def pieces(who, num):
    """What is there of her in the drawing of the slide, cut apart, and what lay hidden behind another piece filled in."""
    shade, skin = num["cream_shade"], num["skin"]
    m = arm.body(BODIES % who, f"slide_{FROM:02d}", WIN)
    near, far, foot = cut(m, NEAR), cut(m, FAR), cut(m, FOOT)
    flap = cut(m, FLAP)
    n, comp, stat, _ = cv2.connectedComponentsWithStats((flap > 1).astype(np.uint8), connectivity=8)
    flap[(comp > 0) & ((stat[:, 4] < 300)[comp] | np.isin(flap, [skin, num["skin_shade"]]))] = 1                       # nothing of her neck
    body = m.copy()
    for p in (NEAR, FAR, FOOT, CHIN):
        body[cut(np.ones_like(m), p) > 0] = 0
    # the round of her shoulder, all of it, now that the sleeve swings out from her side
    stroke(near, [(664, 1262), (678, 1247), (704, 1236), (735, 1241), (757, 1260), (769, 1288), (769, 1310)], 2.8)
    # her back, where the sleeve lay before it: in the shade of the arm
    side = [(712, 1240), (690, 1262), (690, 1290), (704, 1316), (724, 1335), (748, 1350)]
    under = cut(np.ones_like(m), side + [(785, 1372), (782, 1330), (782, 1284), (756, 1250)]) > 0
    under &= (body == 0) | (body == 1) & (cut(np.ones_like(m), [(735, 1236), (768, 1282), (776, 1300), (775, 1320), (745, 1346), (690, 1300)]) > 0)
    body[under] = shade
    stroke(body, side + [(768, 1363), (781, 1374), (789, 1386), (800, 1390)], 5)
    # the edge of her shirt before the far sleeve
    stroke(body, [(814, 1168), (834, 1178), (852, 1191), (880, 1204), (902, 1219), (913, 1236), (917, 1256)], 3.6, (0.6, 1.0))
    return dict(near=near, far=far, foot=foot, flap=flap, body=body)


def head(k, num):
    dx, dy = COLLAR[k]
    m = arm.body(BODIES % "hero", f"slide_{k:02d}", WIN)
    h = cut(m, [(x + (dx if y > 1000 else 0), y + (dy if y > 1000 else 0)) for x, y in CHIN])
    h[h == num["cream"]] = num["skin"]                 # the light on her chin has the colour of her shirt in two of them
    yy, xx = np.mgrid[:h.shape[0], :h.shape[1]]
    h[np.isin(h, [num["skin"], num["skin_shade"]]) & (xx < 750 + dx)] = 1               # her nape: hair and collar close over it
    if k == 2:                                         # in this one her lips are open; under the edge they stay shut
        fill(h, [(797, 1090), (812, 1088), (824, 1096), (822, 1114), (806, 1112), (797, 1104)], num["skin"])
        stroke(h, [(801, 1096), (810, 1102), (828, 1103)], 2.6, (0.8, 1.0))
    return h


def drawing(i, P, num, J):
    r = {k: px(v) for k, v in REST[FROM].items()}
    j = {k: px(v) for k, v in J["joints"].items()}
    hips, chest = r["waist"], r["chest"]
    u = (chest - hips) / np.linalg.norm(chest - hips)
    knee, thigh = r["kneeN"], hips - r["kneeN"]
    still, sunk = about(0, knee, knee), about(0, hips, j["waist"])
    spine = about(turned(chest - hips, j["chest"] - j["waist"]), hips, j["waist"])
    ribs = about(turned(r["neck"] - chest, j["neck"] - j["chest"]), chest, j["chest"])

    def weights(x, y):
        t = (x - hips[0]) * u[0] + (y - hips[1]) * u[1]
        a, b = smooth(t, -45, 60), smooth(t, 40, 128)
        s = smooth(((x - knee[0]) * thigh[0] + (y - knee[1]) * thigh[1]) / (thigh @ thigh), 0.1, 0.8) * (1 - smooth(y, 1530, 1620))
        return (1 - a) * (1 - s), (1 - a) * s, a * (1 - b), a * b
    whole = bones([still, sunk, spine, ribs], weights)
    out = np.zeros_like(P["body"])

    def put(piece):
        out[piece > 0] = piece[piece > 0]
    put(bent(P["far"], limb(r["shoulderF"], r["elbowF"], r["wristF"], j["shoulderF"], j["elbowF"], j["wristF"])))
    put(P["foot"])
    put(bent(P["body"], whole))
    k = HEADS[i]
    q = {a: px(v) for a, v in REST[k].items()}
    put(bent(head(k, num), stiff(about(turned(q["top"] - q["neck"], j["top"] - j["neck"]), q["top"], j["top"]))))
    put(bent(P["flap"], stiff(ribs)))
    put(bent(P["near"], limb(r["shoulderN"], r["elbowN"], r["wristN"], j["shoulderN"], j["elbowN"], j["wristN"])))
    return out


def main():
    spec = spec_of("hero")
    num = {n: k + 2 for k, n in enumerate(spec["colours"])}
    m = json.load(open(f"{ROOT}/build/raw/hero_twin/low.json"))
    for who in ("hero", "hero_twin"):
        P = pieces(who, num)
        for i, a in enumerate(m["anchors"]):
            arm.keep(BODIES % who, f"low_{i:02d}", drawing(i, P, num, a), WIN)
    print("bodies: ok")


if __name__ == "__main__":
    main()
