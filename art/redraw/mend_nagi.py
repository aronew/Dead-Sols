"""Lays the finished drawings of Nagi together: every drawing of the game out of layers of the drawn ones, bent to where her joints are in it.

The 23 drawn poses are a clip of their own that the game never shows ("sheet", names in SHEET below). For fit.py (nagi.json: "mend") source() keeps each of
them on its place, four times finer than the sprite, and mend() takes the drawn tray away; the exact one is laid on. nagi_read.py makes layers out of
them: hair, legs, body (and her near arm by itself), head. Then this one, for the 178 drawings of the game:

  python3 art/redraw/mend_nagi.py              all of them (JOBS=3: three at a time); or names: idle near_04

nagi_bends.json (art/blender/bends_nagi.py) says which drawn pose each one is made of and where her joints and her hair are in both; PARTS, where a layer comes
out of another drawing. So nothing differs from drawing to drawing but what moves. Her hair is behind her and follows its own points; the tray is never bent.
Then: rm art/paintover/nagi/sheet_*.png; python3 art/ink/pack.py nagi; python3 art/redraw/check_nagi.py
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEPT = f"{ROOT}/build/redraw/nagi/labels"
OUT = f"{ROOT}/art/paintover/nagi"
SOURCE = f"{ROOT}/build/redraw/nagi/source"
READ = f"{ROOT}/build/redraw/nagi/read"
FINE = 4
SPEC = json.load(open(f"{ROOT}/art/redraw/nagi.json"))
ROWS = list(SPEC["colours"])
N = {c: 2 + j for j, c in enumerate(ROWS)} | {"none": 0, "ink": 1}
HAIR = (N["hair"], N["hair_shade"])
# the points of nagi_bends.json, two by two: her bones. The last word: how far around it a bone has a say
BONES = [(0, 1), (2, 3), (4, 5), (6, 7), (7, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19), (20, 22), (23, 24), (25, 26), (27, 28), (29, 30), (31, 32), (33, 34)]
HEAD, LEG, NEAR, FAR = 4, 11, (6, 7), (9, 10)
# Which layer of a drawing comes out of which finished one, where that is not the drawing itself. While her feet stand still they are one and the same drawing.
SHEET = ["stand", "greet1", "greet2", "greet3", "near", "busy1", "busy2", "busy3", "busy4", "busy5", "busy6", "busy7",      # sheet stand
         "offer1", "offer2", "offer3", "offer4", "offer5", "wait", "taken1", "taken2", "taken3", "taken4", "taken5"]       # sheet offer
PARTS = {n: {"legs": "stand"} for n in SHEET[:12]} | {
    "busy5": {"hair": "busy6"},                              # its own has other locks than those before and after it
    "offer1": {"legs": "stand", "body": "near", "hair": "near", "head": "busy7"},
    "offer2": {"hair": "offer3", "head": "greet1"},          # one hair for the whole way forward and one for the way back: its locks flow on from drawing to drawing
    "offer3": {"head": "busy4"},
    "offer4": {"hair": "offer3", "head": "busy4"},
    "offer5": {"hair": "offer3", "head": "busy2"},
    "wait": {"head": "busy4"},
    "taken1": {"hair": "wait", "head": "busy2"},
    "taken2": {"hair": "wait", "head": "greet1"},
    "taken3": {"head": "greet1"},
    "taken4": {"legs": "stand", "body": "greet3", "hair": "near", "head": "greet3"},
    "taken5": {"legs": "stand", "body": "near", "hair": "near", "head": "near"},
    # single drawings on the way, where one layer already is what the next one shows
    "offer_02": {"legs": "offer2"}, "offer_11": {"hair": "wait"}, "offer_12": {"hair": "wait"}, "back_01": {"hair": "wait"}, "back_02": {"hair": "wait"},
    "taken_08": {"hair": "taken4"}, "back_05": {"hair": "taken4"},
    "taken_09": {"legs": "taken3", "hair": "taken4"}, "back_06": {"legs": "taken3", "hair": "taken4"},
}
NEARLY, UNDER = (5, 6, 7), ("stand", "busy5")              # the bones of her near arm; and who knows how she looks behind it
STRANDS = 9                                              # locks of hair, each a row of points; the two short ones before the ears come after them


def sheet(name):
    """The file of a drawing of the sheets."""
    return f"sheet_{SHEET.index(name):02d}"


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def away(m):
    """How far it is to the nearest place of m."""
    return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)


def nearest(good):
    """Everywhere the row and the column of the nearest good place."""
    _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    r = []
    for q in np.nonzero(good):
        to = np.zeros(near.max() + 1, np.int32)
        to[near[good]] = q
        r.append(to[near])
    return r


def source(cell, M, size, clip, i, spec):
    """fit.py: the drawing as it came back, on its place, four times finer than the sprite, and the colours of its sheet."""
    os.makedirs(SOURCE, exist_ok=True)
    im = cv2.warpAffine(cell, M, size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    cv2.imwrite(f"{SOURCE}/{clip}_{i:02d}.png", (np.clip(im[..., ::-1], 0, 1) * 255 + .5).astype(np.uint8))
    json.dump({c: r[0] for c, r in spec["colours"].items()}, open(f"{SOURCE}/{clip}_{i:02d}.json", "w"))


def mend(out, clip, i, mark, win, k, rows):
    out = out.copy()
    H, W = out.shape
    a, b = mark["trayA"], mark["trayB"]
    X, Z = np.arange(W) / k + win[0], win[3] - np.arange(H) / k
    box = ((X > a[0] - .035) & (X < b[0] + .035))[None] & ((Z < a[1] + .035) & (Z > a[1] - .045))[:, None]
    glove = np.isin(out, [N["glove"], N["glove_shade"], N["shirt"], N["shirt_shade"]] + list(HAIR))
    line = 2.6 * FINE
    out[box & (out == N["tray"])] = 0
    out[box & (out == 1) & (away(glove) > line)] = 0
    out[(out == N["tray"])] = 1                          # a slip somewhere else
    os.makedirs(KEPT, exist_ok=True)
    J = mark["joints"]
    np.savez_compressed(f"{KEPT}/{clip}_{i:02d}.npz", out=out, win=np.array(win), k=k, mark=np.array([J["neck"][:2], J["top"][:2]]))
    return out


def moves(now, was, bones):
    """For every bone the turn and the shift from where it is now to where it was: (middle now, middle was, cos, sin)."""
    r = []
    for a, b in bones:
        p, q, u, v = (np.array(x, np.float64) for x in (now[a], now[b], was[a], was[b]))
        t = np.arctan2(*(v - u)[::-1]) - np.arctan2(*(q - p)[::-1])
        r.append(((p + q) / 2, (u + v) / 2, np.cos(t), np.sin(t)))
    return r


def field(shape, win, k, now, was, bones, sharp, step=6):
    """Where every place of the new drawing comes from in the old one, in pixels of the old one. Near a bone that bone alone decides."""
    H, W = shape
    y, x = np.mgrid[0:H + step:step, 0:W + step:step]
    P = np.stack([x / k + win[0], win[3] - y / k], -1)
    top, low = np.zeros(P.shape), np.zeros(P.shape[:2])
    for (a, b), (mid, old, c, s) in zip(bones, moves(now, was, bones)):
        p, q = np.array(now[a]), np.array(now[b])
        d = q - p
        t = np.clip(((P - p) @ d) / max(d @ d, 1e-9), 0, 1)
        far = ((P - p - t[..., None] * d) ** 2).sum(-1)
        w = 1 / (far + .0006) ** sharp
        e = P - mid
        top += w[..., None] * (np.stack([c * e[..., 0] - s * e[..., 1], s * e[..., 0] + c * e[..., 1]], -1) + old)
        low += w
    S = (top / low[..., None]).astype(np.float32)
    full = cv2.resize(S, (S.shape[1] * step, S.shape[0] * step), interpolation=cv2.INTER_LINEAR)
    full = cv2.warpAffine(full, np.float32([[1, 0, -(step - 1) / 2], [0, 1, -(step - 1) / 2]]), (W, H), borderMode=cv2.BORDER_REPLICATE)      # resize puts its places in the middle
    return ((full[..., 0] - win[0]) * k).astype(np.float32), ((win[3] - full[..., 1]) * k).astype(np.float32)


def flow(shape, win, k, now, was, head, step=6):
    """The same for her hair: in every height the locks move together, a little more or less from the back to the front, so that none tears
    from its neighbour. now, was: [lock][point]. On her head it is the head that decides."""
    H, W = shape
    y, x = np.mgrid[0:H + step:step, 0:W + step:step]
    P = np.stack([x / k + win[0], win[3] - y / k], -1)
    rows = []
    for q, o in zip(np.swapaxes(now, 0, 1), np.swapaxes(was, 0, 1)):
        m, d = q.mean(0), o - q
        e = q[:, 0] - m[0]
        lean = np.clip((e @ (d - d.mean(0))) / (e @ e + .01), -.35, .35)
        rows.append((m[1], m[0], d.mean(0), lean))
    rows.sort(key=lambda r: r[0])
    z = np.array([r[0] for r in rows])
    at = [np.interp(P[..., 1], z, v) for v in ([r[1] for r in rows], [r[2][0] for r in rows], [r[2][1] for r in rows], [r[3][0] for r in rows], [r[3][1] for r in rows])]
    e = np.clip(P[..., 0] - at[0], -.3, .3)
    S = P + np.stack([at[1] + at[3] * e, at[2] + at[4] * e], -1)
    (mid, old, c, s), = moves(*head, [BONES[HEAD]])
    q = P - mid
    skull = np.stack([c * q[..., 0] - s * q[..., 1], s * q[..., 0] + c * q[..., 1]], -1) + old
    low = np.array(head[0][7])[1]                          # the joint of her head
    g = np.clip((P[..., 1] - (low - .15)) / .25, 0, 1)[..., None]
    g = np.maximum(g, np.clip((P[..., 0] - np.array(head[0][7])[0] + .03) / .05, 0, 1)[..., None] * (P[..., 1:] > low - .25))      # and the lock before her ear hangs from it
    S = (S + (skull - S) * g * g * (3 - 2 * g)).astype(np.float32)
    full = cv2.resize(S, (S.shape[1] * step, S.shape[0] * step), interpolation=cv2.INTER_LINEAR)
    full = cv2.warpAffine(full, np.float32([[1, 0, -(step - 1) / 2], [0, 1, -(step - 1) / 2]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    return ((full[..., 0] - win[0]) * k).astype(np.float32), ((win[3] - full[..., 1]) * k).astype(np.float32)


def taken(name):
    """The layers of a finished drawing (nagi_read.py)."""
    if name not in kept:
        z = np.load(f"{READ}/{sheet(name)}.parts.npz")
        kept[name] = {q: z[q].astype(np.float32) / 255 for q in ("hair", "legs", "body", "head", "arm", "bare")} | {"win": z["win"], "k": float(z["k"])}
        if len(kept) > 6:
            kept.pop(next(iter(kept)))
    return kept[name]


kept = {}


# Her eyes shut, for a blink, on the heads that have none drawn: what goes away (middle, half width, half height) and the line of the lid (forward, up, half its
# width), in cells from the joint of her neck, forward and up as her head looks
EYES = {
    "stand": [((.077, .193), (.040, .022), [(.042, .193, .0016), (.053, .184, .0036), (.070, .1785, .0040), (.088, .179, .0034), (.101, .184, .0018)])],
    "busy4": [((.074, .190), (.038, .021), [(.041, .190, .0016), (.052, .181, .0036), (.068, .1755, .0040), (.085, .176, .0034), (.098, .181, .0018)])],
    "near": [((.013, .197), (.041, .0205), [(-.024, .199, .0018), (-.009, .190, .0036), (.012, .1855, .0042), (.032, .188, .0037), (.048, .196, .0018)]),
                ((.112, .197), (.019, .0150), [(.095, .193, .0018), (.106, .1885, .0033), (.119, .1890, .0030), (.129, .194, .0016)])],
}


def shut(im, head, name, win, k):
    """Her head with the eyes shut."""
    neck, top = (np.array(head[q]) for q in (6, 9))
    up = (top - neck) / np.linalg.norm(top - neck)
    fore = np.array([up[1], -up[0]])
    spot = lambda f, h: ((neck + fore * f + up * h - [win[0], win[3]]) * [k, -k])
    im = im.copy()
    y, x = np.mgrid[:im.shape[0], :im.shape[1]].astype(np.float32)
    skin = fit_rgb("skin")
    for (f, h), (a, b), lid in EYES[name]:
        c = spot(f, h)
        dx, dy = (x - c[0]) / k, (c[1] - y) / k
        e = np.hypot((dx * fore[0] + dy * fore[1]) / a, (dx * up[0] + dy * up[1]) / b)
        t = np.clip((1 - e) * 9, 0, 1)[..., None]
        im = im * (1 - t) + np.append(skin, 1).astype(np.float32) * t
        u = np.linspace(0, len(lid) - 1, 60)
        q = np.array(lid)
        from scipy.interpolate import CubicSpline
        p = CubicSpline(np.arange(len(lid)), q)(u)
        ink = np.zeros(im.shape[:2], np.float32)
        for f_, h_, r in p:
            s = spot(f_, h_)
            ink = np.maximum(ink, np.clip(r * k + .5 - np.hypot(x - s[0], y - s[1]), 0, 1))
        im = im * (1 - ink[..., None]) + np.append(fit_rgb("ink"), 1).astype(np.float32) * ink[..., None]
    return im


def fit_rgb(c):
    h = (SPEC["ink"] if c == "ink" else SPEC["colours"][c])[1]
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def bent(im, mx, my):
    return cv2.remap(im, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


def swung(now, was):
    """How far her near arm has moved, seen from her chest."""
    (mid, old, c, s), = moves(now, was, [BONES[2]])
    e = np.array([now[j] for j in (12, 14, 15)]) - mid
    return np.linalg.norm(np.stack([c * e[:, 0] - s * e[:, 1], s * e[:, 0] + c * e[:, 1]], 1) + old - np.array([was[j] for j in (12, 14, 15)]), axis=1).max()


def whole(im):
    """Without the crumbs that bending tears off."""
    n, comp, stat, _ = cv2.connectedComponentsWithStats((im[..., 3] > .1).astype(np.uint8), connectivity=8)
    if n > 2:
        keep = stat[:, 4] > .02 * stat[1:, 4].max()
        keep[0] = True
        im = im * keep[comp][..., None]
    return im


def under(G, B, hem, k):
    """What goes on of her legs under her skirt never looks out beside it. hem: the row its edge is in, more or less."""
    skirt = B[hem - int(.05 * k):hem + int(.05 * k), :, 3] > .5
    cols = np.nonzero(skirt.any(0))[0]
    if not len(cols):
        return G
    a, b = cols[0] + 3, cols[-1] - 3
    end = lambda c: hem - int(.05 * k) + int(np.nonzero(skirt[:, c - 3:c + 4].any(1))[0].max()) - 4
    G = G.copy()
    G[:end(a), :a] = 0
    G[:end(b), b:] = 0
    return G


def tight(B, to, win, k):
    """No little hole in her trunk where one layer ends before the next begins."""
    n, comp, stat, mid = cv2.connectedComponentsWithStats((B[..., 3] < .6).astype(np.uint8), connectivity=4)
    y, x = np.mgrid[:B.shape[0], :B.shape[1]].astype(np.float32)
    p, q = np.array(to[2]), np.array(to[6])
    fill = np.zeros(B.shape[:2], bool)
    for j in range(1, n):
        m = np.array([mid[j][0] / k + win[0], win[3] - mid[j][1] / k])
        t = np.clip(((m - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)
        if 12 < stat[j, 4] < 2600 and np.linalg.norm(m - p - t * (q - p)) < .20:
            fill |= comp == j
    if fill.any():
        fill = cv2.dilate(fill.astype(np.uint8), disc(3)) > 0
        r, c = nearest((B[..., 3] > .98) & ~fill & (B[..., :3].sum(-1) > np.sum(fit_rgb("ink")) + .02))
        B = np.where(fill[..., None], B[r, c], B)
    return B


def behind(shape, win, k, locks, to):
    """Where her long hair may be seen at all: not farther to the front than its foremost lock, and never in front of her.
    And the line along that edge."""
    neck = to[7][1]
    H, W = shape
    order = locks.mean(0)[:, 1].argsort()
    z = win[3] - np.arange(H, dtype=np.float32) / k
    x = np.interp(z, locks.mean(0)[order, 1], locks[..., 0].max(0)[order]) + .02
    x = np.minimum(x, np.interp(z, [to[0][1], to[2][1], to[4][1], to[6][1]], [to[0][0], to[2][0], to[4][0], to[6][0]]) + .06) + np.clip(z - neck + .10, 0, 1) * 9
    d = (((x - win[0]) * k)[:, None] - np.arange(W, dtype=np.float32)[None]).astype(np.float32)
    return np.clip(d, 0, 1), np.clip(5.5 - d, 0, 1) * (z < neck - .20)[:, None]


def joined(A, H, to, win, k):
    """Her long hair under the hair of her head, which may come out of another drawing: its back edge goes on where that of the head ends."""
    h, w = A.shape[:2]
    neck, top = np.array(to[6]), np.array(to[9])
    up = (top - neck) / np.linalg.norm(top - neck)
    y, x = np.mgrid[:h, :w].astype(np.float32)
    X, Z = x / k + win[0] - neck[0], win[3] - y / k - neck[1]
    high, fore = X * up[0] + Z * up[1], X * up[1] - Z * up[0]
    shift, row = [], []
    for y_ in range(h):                                   # where the back edge is in both, in every line that crosses the seam
        x_ = np.nonzero((H[y_, :, 3] > .3) & (high[y_] > .272) & (high[y_] < .300) & (fore[y_] < -.05))[0]
        if not len(x_) or high[y_, x_[0]] > .299:
            continue
        line = np.nonzero(A[y_, :, 3] > .3)[0]
        if len(line) and H[y_, x_[0] - 1, 3] <= .3:
            shift.append(int(x_[0]) - int(line[0]))
            row.append(y_)
    if shift:
        shift = [np.median(shift[max(j - 4, 0):j + 5]) for j in range(len(shift))]
        t = np.clip((y - max(row)) / (.42 * k), 0, 1)
        A = cv2.remap(A, x - np.float32(np.interp(y[:, 0], row, shift))[:, None] * (1 - t * t * (3 - 2 * t)), y, cv2.INTER_LINEAR, borderValue=0)
    A = A * np.clip((.306 - high) * k, 0, 1)[..., None]
    return A * (1 - np.clip((fore + .035) * k, 0, 1) * np.clip((high + .16) * k, 0, 1))[..., None]


def locks_of(d):
    return np.array(d["hair"][:-8]).reshape(STRANDS, -1, 2)


def make(name):
    import fit
    import ink
    from layout import meta
    bends = json.load(open(f"{ROOT}/art/redraw/nagi_bends.json"))
    now = bends[name]
    like = SHEET[int(now["like"][-2:])]
    part = dict.fromkeys(("body", "legs", "head", "hair"), like) | PARTS.get(like, {}) | PARTS.get(name, {})
    for q in part.values():
        if not os.path.exists(f"{READ}/{sheet(q)}.parts.npz"):
            return f"{name}: {q} is not drawn yet"
    win, k = (taken(part["body"])[q] for q in ("win", "k"))
    to = now["body"]
    shape = taken(part["body"])["body"].shape[:2]
    was = lambda q: bends[sheet(part[q])]["body"]
    over = lambda low, top: top + low * (1 - top[..., 3:])
    A = bent(taken(part["hair"])["hair"], *flow(shape, win, k, locks_of(now), locks_of(bends[sheet(part["hair"])]), (to, was("hair"))))
    room, rim = behind(shape, win, k, locks_of(now), to)
    A = A * (1 - rim[..., None]) + A[..., 3:] * np.append(fit_rgb("ink"), 1).astype(np.float32) * rim[..., None]
    A *= room[..., None]
    blue = (A[..., 3] > .5) & (A[..., 2] > .45 * A[..., 3])                  # a line that no longer has hair beside it goes too
    A *= (away(cv2.morphologyEx(blue.astype(np.uint8), cv2.MORPH_OPEN, disc(2)) > 0) < 14)[..., None]
    A = whole(A)
    stay, old = list(to), was("legs")
    for j in (26, 27, 28, 32, 33, 34):                     # a foot that all but stands where it was drawn stands exactly there: no foot swims while she breathes
        if np.hypot(*np.subtract(to[j], old[j])) < .012:
            stay[j] = old[j]
    if name in ("taken_09", "back_06"):                    # the far foot is only half on its way back beside the near one
        for j in (24, 25, 26, 27, 28, 30, 31, 32, 33, 34):
            stay[j] = [(u + v) / 2 for u, v in zip(stay[j], old[j])]
    if name == "offer_02":                                 # and here it only starts out from behind it
        for j in range(29, 35):
            stay[j] = [.7 * u + .3 * v for u, v in zip(stay[j], bends[sheet("stand")]["body"][j])]
    G = bent(taken(part["legs"])["legs"], *field(shape, win, k, stay, old, BONES[LEG:], 2.0))
    if swung(to, was("body")) < .05:
        B = bent(taken(part["body"])["body"], *field(shape, win, k, to, was("body"), BONES[:HEAD] + BONES[HEAD + 1:], 2.0))
    else:                                                  # her near arm goes its own way in front of her; where it was, another drawing knows what is behind it
        still = [b for j, b in enumerate(BONES[:LEG]) if j != HEAD and j not in NEARLY]
        B, seen = np.zeros(shape + (4,), np.float32), None
        for q in (UNDER if swung(to, was("body")) > .1 else (part["body"],) + UNDER[::-1]):
            on = field(shape, win, k, to, bends[sheet(q)]["body"], still, 2.0)
            layer, gap = bent(taken(q)["bare"], *on), bent(cv2.dilate(taken(q)["arm"][..., 3], disc(4)), *on)
            layer *= 1 if seen is None else seen[..., None]
            B = B + layer * (1 - B[..., 3:])
            seen = gap if seen is None else np.minimum(seen, gap)
        B = over(B, bent(taken(part["body"])["arm"], *field(shape, win, k, to, was("body"), [BONES[j] for j in NEARLY], 2.0)))
        B = tight(B, to, win, k)
    B = whole(B)
    G = under(G, B, int((win[3] - to[23][1] + .11) * k), k)
    H = taken(part["head"])["head"]
    if now["lid"] and part["head"] in EYES:
        H = shut(H, was("head"), part["head"], win, k)
    H = bent(H, *field(shape, win, k, to, was("head"), [BONES[HEAD]], 2.0))
    A = joined(A, H, to, win, k)
    out = over(over(over(A, G), B), H)
    done = ink.down(out[..., :3] / np.maximum(out[..., 3:], 1e-4), out[..., 3], FINE)
    # the near hand is in front of the tray, everything else behind it
    clip, i = name.rsplit("_", 1)
    mt = meta("nagi", clip)
    H_, W_ = shape
    y, x = np.mgrid[0:H_:FINE, 0:W_:FINE]
    P = np.stack([x / k + win[0], win[3] - y / k], -1)

    def off(which):
        d = 9.0
        for j in which:
            p, q = (np.array(to[v]) for v in BONES[j])
            t = np.clip(((P - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1)
            d = np.minimum(d, np.linalg.norm(P - p - t[..., None] * (q - p), axis=-1))
        return d
    hand = (B[::FINE, ::FINE, 3] > .5) & (off(NEAR) < .13) & (off(NEAR) < off(FAR) + .03) & (np.array(to[15])[0] > .2)
    body = {"A": hand.astype(np.float32), "Z": np.full(hand.shape, fit.CAMERA - 5, np.float32)}
    done = fit.draw_exact(done, mt["anchors"][int(i)]["exact"], SPEC, win, k / FINE, body, k / FINE)
    os.makedirs(OUT, exist_ok=True)
    ink.save(f"{OUT}/{name}.png", done)
    return f"{name} out of {', '.join(f'{q} {v}' for q, v in part.items())}"


if __name__ == "__main__":
    bends = json.load(open(f"{ROOT}/art/redraw/nagi_bends.json"))
    want = sys.argv[1:]
    names = [n for n in bends if not n.startswith("sheet") and (not want or n in want or n.rsplit("_", 1)[0] in want)]
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or 2)) as ex:
        for line in ex.map(make, names):
            print(line, flush=True)
