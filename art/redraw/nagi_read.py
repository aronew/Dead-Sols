"""Reads a finished drawing of Nagi (build/redraw/nagi/source, left there by fit.py) into what mend_nagi.py bends and lays together:

  fill   which colour is where, as if there were no lines: 0 ground, 2... the rows of the colour file
  line   how much ink lies on it, 0 to 1, as fine as it was drawn: a crease stays thin, an outline full
  face   the drawn face itself (eyes, lips, nose), cleaned, and where it counts

and then into layers with nothing cut off where one goes on under the next: hair (the long hair behind her), legs, body, head, and once more the body in
two, arm (her near arm) and bare (the body without it).

  python3 art/redraw/nagi_read.py [names]         all that fit.py has left -> build/redraw/nagi/read/NAME.npz, NAME.parts.npz
  AGAIN=1: only the layers once more (JOBS=3: three at a time; LOOK=folder: pictures of them)
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
W = f"{ROOT}/build/redraw/nagi"
SPEC = json.load(open(f"{ROOT}/art/redraw/nagi.json"))
ROWS = list(SPEC["colours"])
N = {c: 2 + j for j, c in enumerate(ROWS)}
FAMILY = [("hair", "hair_shade"), ("skin", "skin_shade", "belly"), ("shirt", "shirt_shade"), ("glove", "glove_shade"), ("band", "band_shade"),
          ("vest", "vest_shade"), ("skirt", "skirt_shade"), ("belt",), ("tights", "tights_shade"), ("boot", "boot_shade"), ("button",)]
OF = np.zeros(2 + len(ROWS), np.int32)
for j, f in enumerate(FAMILY):
    for c in f:
        OF[N[c]] = j + 1
LINES = {"stand": 0.0, "offer": 1.6}                    # the outline of this sheet came back so much thicker, in quarter pixels of the sprite


def rgb(h):
    return np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def lab(im):
    return cv2.cvtColor(im.astype(np.float32), cv2.COLOR_RGB2Lab)


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def away(m):
    return cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5)


def smooth(x, a, b):
    x = np.clip((x - a) / (b - a), 0, 1)
    return x * x * (3 - 2 * x)


def read(name):
    im = cv2.cvtColor(cv2.imread(f"{W}/source/{name}.png"), cv2.COLOR_BGR2RGB)
    seen = json.load(open(f"{W}/source/{name}.json"))
    z = np.load(f"{W}/labels/{name}.npz")
    rough, win, k = z["out"], z["win"], float(z["k"])
    mark = z["mark"]                                      # her head: joint, crown side
    im = cv2.bilateralFilter(im, 7, 14, 2.5).astype(np.float32) / 255
    L = lab(im)
    tone = np.stack([L[..., 0], L[..., 1] * 1.4, L[..., 2] * 1.4], -1)
    three = np.ones((3, 3), np.uint8)
    step = np.stack([cv2.dilate(tone[..., j], three) - cv2.erode(tone[..., j], three) for j in range(3)], -1).max(-1)
    black = L[..., 0] < 4.2
    flat = (step < 4.5) & ~black
    n, comp, stat, _ = cv2.connectedComponentsWithStats(flat.astype(np.uint8), connectivity=4)
    size = np.maximum(np.bincount(comp.ravel(), minlength=n), 1)
    mean = np.stack([np.bincount(comp.ravel(), weights=tone[..., j].ravel(), minlength=n) / size for j in range(3)], -1)
    wide = np.zeros(n)
    np.maximum.at(wide, comp.ravel(), cv2.distanceTransform(flat.astype(np.uint8), cv2.DIST_L2, 5).ravel())
    share = np.stack([np.bincount(comp.ravel(), weights=(OF[rough] == j).ravel(), minlength=n) / size for j in range(len(FAMILY) + 1)], -1)
    # every flat piece takes the colour of the sheet that fits it best; where two are alike, the place on the figure decides
    cost = np.full((n, 2 + len(ROWS)), 1e6)
    g = L[4:40, 4:200].reshape(-1, 3).mean(0) * [1, 1.4, 1.4]
    cost[:, 0] = np.linalg.norm(mean - g, axis=1)
    for c in ROWS:
        if OF[N[c]]:
            t = lab(rgb(seen[c])[None, None])[0, 0] * [1, 1.4, 1.4]
            cost[:, N[c]] = np.linalg.norm(mean - t, axis=1) + 9 * (1 - share[:, OF[N[c]]])
    of = cost.argmin(1).astype(np.uint8)
    of[of == N["belly"]] = N["skin"]
    good = (wide > 1.9) & (stat[:, 4] > 40)
    good[0] = False
    (hx, hy), (cx, cy) = mark
    yy, xx = np.mgrid[:L.shape[0], :L.shape[1]].astype(np.float32)
    up = np.array([cx - hx, cy - hy])
    up /= np.linalg.norm(up)
    X, Z = xx / k + win[0] - hx, win[3] - yy / k - hy       # as her head sees it: how far up from her neck, how far forward
    high, fore = X * up[0] + Z * up[1], X * up[1] - Z * up[0]
    head = np.hypot(high - .160, fore - .070) < .185
    # small blue and white things at the height of her eyes are her eyes, and those belong to her face
    eye = np.isin(of, [N["hair"], N["hair_shade"], N["shirt"], N["glove"], N["band"], N["band_shade"], N["shirt_shade"]]) & (stat[:, 4] < 1100)
    mid = [np.bincount(comp.ravel(), weights=q.ravel(), minlength=n) / size for q in (high, fore)]
    eye &= (mid[0] > .135) & (mid[0] < .222) & (mid[1] > .02) & (mid[1] < .19)
    of[eye] = N["skin"]
    # the bands on her forearms are as blue as her hair behind them: what lies on the bone of a forearm is no hair
    at = [np.bincount(comp.ravel(), weights=q.ravel(), minlength=n) / size for q in (xx / k + win[0], win[3] - yy / k)]
    arm = np.array(json.load(open(f"{ROOT}/art/redraw/nagi_bends.json"))[name]["body"])
    for a, b in ((12, 14), (18, 20)):
        p, q = arm[a], arm[b]
        t = ((at[0] - p[0]) * (q - p)[0] + (at[1] - p[1]) * (q - p)[1]) / ((q - p) @ (q - p))
        off = np.hypot(at[0] - p[0] - t * (q - p)[0], at[1] - p[1] - t * (q - p)[1])
        on = (t > .15) & (t < .95) & (off < .045) & (stat[:, 4] > 250) & (stat[:, 4] < 5000)
        of[on & (of == N["hair"])] = N["band"]
        of[on & (of == N["hair_shade"])] = N["band_shade"]
    # every place: which colour, with how much ink over it, comes nearest to what is seen there, and how far it is to a flat piece of that colour
    blur = cv2.GaussianBlur(im, (0, 0), .7)
    best, fill, own = np.full(comp.shape, 1e9, np.float32), np.zeros(comp.shape, np.uint8), np.full(comp.shape, 50, np.float32)
    ink_ = np.array([.01, .01, .015], np.float32)
    for j in np.unique(of[good]):
        seed = (good & (of == j))[comp]
        off, near = cv2.distanceTransformWithLabels((~seed).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        to = np.zeros(near.max() + 1, np.int32)
        to[near[seed]] = comp[seed]
        c = im[seed].mean(0)
        v = ink_ - c
        u = np.clip((blur - c) @ v / (v @ v), 0, 1)
        res = np.linalg.norm(blur - c - u[..., None] * v, axis=2)
        cost_ = 100 * res + 6 * u + .35 * np.minimum(off, 40) + 3 * ((OF[rough] != OF[j]) & (rough != 1))
        cost_ = cv2.GaussianBlur(cost_, (0, 0), .8)
        t = cost_ < best
        best[t], fill[t], own[t] = cost_[t], j, mean[to[near], 0][t]
    # little islands take the colour around them
    for j in np.unique(fill):
        n2, c2, s2, _ = cv2.connectedComponentsWithStats((fill == j).astype(np.uint8), connectivity=4)
        bad = (s2[:, 4] < 45)[c2] & (fill == j)
        if bad.any():
            q = cv2.dilate(np.where(bad, 0, fill).astype(np.uint8), disc(3))
            fill[bad & (q > 0)] = q[bad & (q > 0)]
    light = L[..., 0]
    R = np.maximum(own - 1.0, 3.0)
    fall = own - light
    low = np.maximum(2.4, .13 * R)
    line = np.clip((fall - low) / np.maximum(.52 * R - low, 1.0), 0, 1)
    line[black] = 1
    # her ear is small: what is brown in it is its shade, and only what is nearly black is a line
    lug = (high > .09) & (high < .27) & (fore > -.17) & (fore < -.01) & ~np.isin(fill, [N["hair"], N["hair_shade"]]) & (fill > 0)
    fill[lug] = np.where(light[lug] < 68, N["skin_shade"], N["skin"])
    line[lug] = np.clip((44 - light[lug]) / 26, 0, 1)
    # behind her back is only hair: no band, and what is white there is a gap between two ends
    x_, z_ = xx / k + win[0], win[3] - yy / k
    off = np.full(fill.shape, 9.0)
    for a, b in ((12, 14), (18, 20)):
        t = np.clip(((x_ - arm[a][0]) * (arm[b] - arm[a])[0] + (z_ - arm[a][1]) * (arm[b] - arm[a])[1]) / ((arm[b] - arm[a]) @ (arm[b] - arm[a])), 0, 1)
        off = np.minimum(off, np.hypot(x_ - arm[a][0] - t * (arm[b] - arm[a])[0], z_ - arm[a][1] - t * (arm[b] - arm[a])[1]))
    fill[np.isin(fill, [N["band"], N["band_shade"]]) & (off > .07)] = N["hair_shade"]
    n2, c2, s2, _ = cv2.connectedComponentsWithStats(np.isin(fill, [N[q] for q in ("shirt", "shirt_shade", "glove", "glove_shade", "skin", "skin_shade", "button")]).astype(np.uint8), connectivity=8)
    lost = (s2[:, 4] < 900)[c2] & (c2 > 0) & (off > .10) & (z_ < arm[4][1]) & (x_ < arm[0][0] - .14)
    fill[lost] = 0
    dark = cv2.morphologyEx(((line > .5) & (fill > 0)).astype(np.uint8), cv2.MORPH_OPEN, disc(8)) > 0       # no line is that wide: a black shadow
    dark &= np.isin(fill, [N[q + e] for q in ("vest", "skirt", "boot") for e in ("", "_shade")])
    for q in ("vest", "skirt", "boot"):
        fill[dark & np.isin(fill, [N[q], N[q + "_shade"]])] = N[q + "_shade"]
    line[dark] = 0
    sheet = "stand" if int(name[-2:]) < 12 else "offer"
    if LINES[sheet]:                                       # its outline is thicker: it becomes thinner from outside
        body = ((fill > 0) | (line > .5)).astype(np.uint8)
        inner = cv2.distanceTransform(cv2.resize(body, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST), cv2.DIST_L2, 5) / 2
        inner = cv2.resize(inner, line.shape[::-1], interpolation=cv2.INTER_AREA)
        line = np.where(fill == 0, line * np.clip(inner - LINES[sheet] + .5, 0, 1), line)
    # the face as it was drawn: the skin made even, everything that differs from it left alone
    skin = np.isin(fill, [N["skin"], N["skin_shade"]])
    n, comp = cv2.connectedComponents((skin & (head | (away(head) < 30))).astype(np.uint8), connectivity=4)
    best = np.bincount(comp[head & (comp > 0)], minlength=n).argmax() if n > 1 else 0
    area = comp == best
    gain = rgb(SPEC["colours"]["skin"][1]) / rgb(seen["skin"])
    face = np.clip(im * gain, 0, 1)
    d = np.linalg.norm((L - lab(rgb(seen["skin"])[None, None])[0, 0]) * [1, 1.3, 1.3], axis=2)
    flat_ = np.where((fill == N["skin_shade"])[..., None], rgb(SPEC["colours"]["skin_shade"][1]), rgb(SPEC["colours"]["skin"][1]))
    t = smooth(d, 5, 15)[..., None]
    face = flat_ + (face - flat_) * t
    edge = cv2.distanceTransform(area.astype(np.uint8), cv2.DIST_L2, 5)
    counts = smooth(edge, 3, 7) * smooth(np.hypot(high - .160, fore - .070), .185, .165) * (fore > .012)
    return dict(fill=fill, line=line, face=face.astype(np.float32), counts=counts.astype(np.float32), win=win, k=k)


TABLE = np.stack([np.zeros(3, np.float32), np.zeros(3)] + [rgb(r[1]) for r in SPEC["colours"].values()]).astype(np.float32)
INK = rgb(SPEC["ink"][1])
HAIR = [N["hair"], N["hair_shade"]]
SKIN = [N["skin"], N["skin_shade"], N["belly"]]
LEGS = [N["tights"], N["tights_shade"], N["boot"], N["boot_shade"]]


def over(low, top):
    return top + low * (1 - top[..., 3:])


def paint(fill, line, face=None, counts=None):
    """Colour and ink of one layer as a picture, colour times cover."""
    c = TABLE[fill]
    if face is not None:
        c = c + (face - c) * counts[..., None]
    solid = (fill > 0).astype(np.float32)
    line = line[..., None]
    return np.dstack([c * solid[..., None] * (1 - line) + INK * line, solid + line[..., 0] * (1 - solid)]).astype(np.float32)


def spread(fill, good, where):
    """What `where` hides goes on with the nearest colour of `good`."""
    if not good.any():
        return fill
    _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    to = np.zeros(near.max() + 1, np.uint8)
    to[near[good]] = fill[good]
    return np.where(where, to[near], fill).astype(np.uint8)


def near_arm(fill, line, x, z, b):
    """Where her near arm is, sleeve, glove and outline. b: the joints of nagi_bends.json."""
    def off(way):
        d = np.full(fill.shape, 9.0, np.float32)
        for p, q in zip(way[:-1], way[1:]):
            t = np.clip(((x - p[0]) * (q - p)[0] + (z - p[1]) * (q - p)[1]) / ((q - p) @ (q - p)), 0, 1)
            d = np.minimum(d, np.hypot(x - p[0] - t * (q - p)[0], z - p[1] - t * (q - p)[1]))
        return d
    near, far = off([b[10], b[12], b[14], b[14] + (b[15] - b[14]) * 2]), off([b[16], b[18], b[20], b[22]])
    out = np.zeros(fill.shape, bool)
    for tones, most in ((("glove", "glove_shade", "band", "band_shade"), .10), (("shirt", "shirt_shade"), .085)):
        n, comp = cv2.connectedComponents((np.isin(fill, [N[q] for q in tones]) & (line < .5)).astype(np.uint8), connectivity=4)
        area = np.maximum(np.bincount(comp.ravel(), minlength=n), 1)
        mine, other, high = (np.bincount(comp.ravel(), weights=q.ravel(), minlength=n) / area for q in (near, far, z))
        cx, cz = (np.bincount(comp.ravel(), weights=q.ravel(), minlength=n) / area for q in (x, z))
        t = ((cx - b[12][0]) * (b[14] - b[12])[0] + (cz - b[12][1]) * (b[14] - b[12])[1]) / ((b[14] - b[12]) @ (b[14] - b[12]))
        mine = np.where((tones[0] == "shirt") & (t > .38) & (area < 1500), 9, mine)         # a piece of the front of her shirt beside her forearm
        out |= ((mine < most) & (mine < other + .02) & ((high < b[10][1] + .01) & (area > 260) | (tones[0] == "glove")))[comp] & (comp > 0)
    d = away(out)
    others = away((fill > 0) & (line < .3) & ~out)
    return out | ((line > .02) & (d < 10) & (d < others + 5))


def hemmed(B, LB, hem, k):
    """The lower edge of her skirt runs on without crumbs that hang from it. hem: the row it is in, more or less."""
    a, b = hem - int(.05 * k), hem + int(.08 * k)
    on = (B[a:b] > 0) | (LB[a:b] > .5)
    cols = np.nonzero(on.any(0) & np.isin(B[a - int(.03 * k):a], [N["skirt"], N["skirt_shade"]]).any(0))[0]
    if len(cols) < 60:
        return B, LB
    low = (b - 1 - on[::-1].argmax(0)[cols]).astype(np.float64)
    w = np.ones(len(cols))
    for _ in range(8):                                     # an even bow through most of it
        p = np.polyfit(cols - cols[0], low, 2, w=w)
        w = 1 / (1 + (np.maximum(np.abs(low - np.polyval(p, cols - cols[0])) - 1.5, 0) / 2) ** 2)
    edge = np.polyval(p, np.clip(np.arange(B.shape[1]), cols[0], cols[-1]) - cols[0])
    y = np.arange(B.shape[0])[:, None]
    out = (y > edge[None] + 4) & (y < b + int(.04 * k))
    return np.where(out, 0, B), np.where(out, 0, LB)


def apart(d, mark, locks, hem, bones):
    """The drawing in layers, each whole also where the next one hides it: her long hair, her legs, her body, her head. And her body once more in two: her near arm
    (arm) and the rest of it (bare), with a hole where the arm was.
    mark: her neck and the crown of her head; locks: the points of her long hair; hem: how high the lower edge of her skirt is."""
    fill, line, win, k = d["fill"].copy(), d["line"].copy(), d["win"], float(d["k"])
    H, W_ = fill.shape
    yy, xx = np.mgrid[:H, :W_].astype(np.float32)
    x, z = xx / k + win[0], win[3] - yy / k
    (hx, hy), (cx, cy) = mark
    up = np.array([cx - hx, cy - hy])
    up /= np.linalg.norm(up)
    high, fore = (x - hx) * up[0] + (z - hy) * up[1], (x - hx) * up[1] - (z - hy) * up[0]
    pale = np.isin(fill, [N[q] for q in ("shirt", "shirt_shade", "glove", "glove_shade")]) & (high > .13) & (high < .29) & (fore > -.16) & (fore < .20)
    fill[pale] = N["skin"]                                  # nothing up there is linen
    hair, skin = np.isin(fill, HAIR), np.isin(fill, SKIN)
    # her head: the face down to the line of the jaw, the ear, the fringe, the lock before the ear
    n, comp = cv2.connectedComponents((skin & (line < .45)).astype(np.uint8), connectivity=4)
    core = (np.hypot(high - .150, fore - .075) < .045) & (comp > 0)
    face = comp == (np.bincount(comp[core], minlength=n).argmax() if core.any() else -1)
    face = (face | (d["counts"] > .2)) & (high > .070 - .42 * fore)      # no further down than her jaw
    area = np.maximum(np.bincount(comp.ravel(), minlength=n), 1)
    mid = [np.bincount(comp.ravel(), weights=q.ravel(), minlength=n) / area for q in (high, fore)]
    ear = ((mid[0] > .130) & (mid[1] < -.010) & (mid[1] > -.17) & (area < 4000))[comp] & (comp > 0)
    ear |= skin & (high > .145) & (fore < .0) & (fore > -.17)
    n, comp = cv2.connectedComponents((hair & (line < .45) & (high < .20) & (high > -.10)).astype(np.uint8), connectivity=4)
    area = np.maximum(np.bincount(comp.ravel(), minlength=n), 1)
    mid = np.bincount(comp.ravel(), weights=fore.ravel(), minlength=n) / area
    strand = ((mid > -.045) & (mid < .10) & (area > 60))[comp] & (comp > 0)          # it hangs before her ear, the hair behind her neck farther back
    lock = hair & (((high > .185) & ((fore > -.060) | (high > .235))) | strand | (cv2.dilate(strand.astype(np.uint8), disc(5)) > 0) & (high < .20))
    head = face | ear | lock
    rest = (fill > 0) & ~head
    legs = (np.isin(fill, LEGS) & (z < hem + .12)) | (fill > 0) & (z < hem - .06) & ~hair
    long_ = hair & ~head
    body = rest & ~legs & ~long_
    dh, dg, da, db = (away(m & (line < .5)) if m.any() else np.full(fill.shape, 1e3, np.float32) for m in (head, legs, long_, body))
    wide = 9.0
    lined = line > .02
    # a line belongs to the layer in front, wherever that touches it
    ih = lined & (dh < wide) & ~((da < dh) & (db < wide) & (high < .0)) & ~(hair & (fore < -.06) & (dh > 3.0) & (high < .235))
    ih &= (high > -.09)
    ib = lined & ~ih & (z > hem - .05) & ((db < wide) | (~hair & ~legs & (fill > 0)))
    ig = lined & ~ih & ~ib & (dg < wide)
    ia = lined & ~ih & ~ib & ~ig
    # each layer whole
    top = paint(np.where(head, fill, 0).astype(np.uint8), line * (ih | head), d["face"], d["counts"] * head)
    soft = np.clip((high - .235) / .06, 0, 1)
    top *= np.where((fore < -.10) & (away(ear) > 9), soft * soft * (3 - 2 * soft), 1)[..., None]       # at the back of her head it goes over into the long hair
    B = np.where(body, fill, 0).astype(np.uint8)
    neck = (head | ih) & (fore > -.085 + np.clip(high, 0, 1) * .15) & (fore < .045 + np.clip(high, 0, 1) * .15) & (high > -.12) & (high < .19)
    neck |= (lock | (ih & (away(lock) < 9))) & (high < .09)       # and under the lock before her ear
    good = body & (line < .3) & np.where(high > .0, skin, True) & (high < .16)
    skull = (high > .125) & (fore > -.2) & (fore < .24)
    B = np.where(ih | head | skull, 0, B).astype(np.uint8)
    ib &= ~skull
    B = spread(B, good & ~ih, neck)
    B = np.where(ib & ~body & ((away(long_ | (fill == 0)) < 6)), 0, B)
    LB = line * (ib | (body & ~ih & ~skull))
    at_neck = (LB > .3) & (high > -.16) & (high < .13) & (np.abs(fore) < .15)
    n, comp, stat, _ = cv2.connectedComponentsWithStats(((LB > .12) & (high > -.20) & (high < .16) & (np.abs(fore) < .2)).astype(np.uint8), connectivity=8)
    stub = (np.maximum(stat[:, 2], stat[:, 3]) < 26)[comp] & at_neck      # what the lock left behind
    LB = np.where(cv2.dilate(stub.astype(np.uint8), disc(3)) > 0, 0, LB)
    cloth = cv2.morphologyEx((np.isin(B, [N["skirt"], N["skirt_shade"], N["skin"], N["skin_shade"]]) & (LB < .5)).astype(np.uint8), cv2.MORPH_OPEN, disc(3)) > 0
    LB = np.where((z < hem + .06) & (away(cloth) > 7), 0, LB)              # below her skirt no line of her legs
    B = np.where((z < hem + .06) & (away(cloth) > 7), 0, B)
    on = (B > 0) & (LB < .5) & ~np.isin(B, HAIR)                           # what shows in the slit of her skirt has one tone, however a sheet has it
    slit = (z > hem - .004) & (z < hem + .17) & (np.cumsum(on, 1) > 12) & (np.cumsum(on[:, ::-1], 1)[:, ::-1] > 12) & ~np.isin(B, [N[q] for q in ("skirt", "skirt_shade", "glove", "glove_shade", "band", "band_shade")])
    B = np.where(slit & ((LB < .5) | (B == 0)), N["skin_shade"], B)
    B, LB = hemmed(B, LB, int(np.abs(z[:, 0] - hem).argmin()), k)
    skirt = paint(B.astype(np.uint8), LB)
    a = near_arm(B, LB, x, z, bones)
    arm = paint(np.where(a, B, 0).astype(np.uint8), LB * a)
    bare = paint(np.where(a, 0, B).astype(np.uint8), LB * ~a)
    G = spread(np.where(legs, fill, 0).astype(np.uint8), legs & (line < .3), body & (z < hem + .13) & (z > hem - .03) & (away(legs) < .13 * k))
    row = int(np.abs(z[:, 0] - (hem - .045)).argmin())                       # under her skirt they are as wide as just below it
    wide_ = np.nonzero(legs[row] | (ig[row] & (line[row] > .4)))[0]
    if len(wide_):
        G[:row, :wide_[0] + 3], G[:row, wide_[-1] - 2:] = 0, 0
    G = np.where(np.isin(G, LEGS), G, np.where((G > 0) & (z < hem - .06), N["boot_shade"], 0))
    LG = line * (ig | legs & ~ib)
    foot = paint(G.astype(np.uint8), LG)
    # her long hair goes on behind her, as wide as its locks reach on the figure
    t = np.linspace(0, locks.shape[1] - 1, 60)
    fine = np.stack([np.stack([np.interp(t, np.arange(locks.shape[1]), l[:, j]) for j in (0, 1)], 1) for l in locks])
    back, front = fine[fine[..., 0].argmin(0), np.arange(60)], fine[fine[..., 0].argmax(0), np.arange(60)]
    shape = np.concatenate([back - [.0, 0], front[::-1] + [.012, 0]])
    shape = np.stack([(shape[:, 0] - win[0]) * k, (win[3] - shape[:, 1]) * k], 1)
    whole = np.zeros(fill.shape, np.uint8)
    cv2.fillPoly(whole, [np.round(shape * 16).astype(np.int32)], 1, shift=4)
    allhair = hair & (line < .5)
    front_ = (body | ib | legs | ig) & ~hair
    hide = (whole > 0) & (front_ | ih | head | (ib & hair))
    both = cv2.morphologyEx((hair | hide).astype(np.uint8), cv2.MORPH_CLOSE, disc(20)) > 0
    more = both & (front_ | ib | head | ih)
    A = np.where(hair, fill, 0).astype(np.uint8)
    A = spread(A, allhair & (long_ | (high > .2)), more & (~hair | (ih & (high < .24))))
    LA = line * (ia | (hair & ~ib & ~head & ~ih) | (hair & (high > .25)))
    # behind her waist it goes on as far as its foremost lock; the crumbs and gaps at its drawn edge there are gone, mend_nagi.py gives it a clean one
    seen_ = cv2.morphologyEx((long_ & (line < .4)).astype(np.uint8), cv2.MORPH_OPEN, disc(4)) > 0
    seen_ &= (x < np.interp(z, front[::-1, 1], front[::-1, 0]) + .03)
    last = np.where(seen_.any(1), W_ - 1 - seen_[:, ::-1].argmax(1), -1)
    last = np.where(last >= 0, last, 10 ** 6)
    low_ = (z < hy - .24) & (z > hem + .20)
    order = np.where(low_[:, 0], last, 10 ** 6)
    order = np.array([np.sort(order[max(j - 12, 0):j + 13])[8] for j in range(H)])
    more_ = low_ & (xx > order[:, None] - 5) & (x < np.interp(z, front[::-1, 1], front[::-1, 0]) + .06)
    A = np.where(more_, N["hair_shade"], A)
    LA = np.where(more_ | (low_ & (cv2.dilate(more_.astype(np.uint8), disc(9)) > 0) & ~hair), 0, LA)
    rim = more & ~more_ & (away(~both) < 9)                        # and has its outline there too
    nape = (fore < -.09) & (high > .12) & (high < .42)     # at the back of her head the outline is there already, as it was drawn
    LA = np.where(more_, 0, LA)
    LA = np.where(nape, np.where(away(hair) < 14, line, 0), np.maximum(LA, rim * np.clip(9 - away(~both), 0, 1)))
    A = np.where(LA > 0, np.where(A > 0, A, np.where(both, fill * hair, 0)), A)
    by_ear = (high > .11) & (high < .36) & (fore > -.150) & (fore < .3)      # beside her ear nothing of the ear itself is left
    LA = np.where(by_ear, 0, LA)
    A = np.where(by_ear & (A > 0) & (high > .16), N["hair"], A)
    n, comp, stat, _ = cv2.connectedComponentsWithStats(((A > 0) | (LA > .05)).astype(np.uint8), connectivity=8)
    main_ = comp == (1 + int(stat[1:, 4].argmax()))
    tress = paint((A * main_).astype(np.uint8), LA * main_)
    return dict(hair=tress, legs=foot, body=skirt, head=top, arm=arm, bare=bare)


def picture(d, ground=(.62, .62, .62)):
    """The drawing in its colours, four times finer than the sprite."""
    table = np.stack([np.array(ground, np.float32), np.zeros(3)] + [rgb(r[1]) for r in SPEC["colours"].values()]).astype(np.float32)
    c = table[d["fill"]]
    c = c + (rgb(SPEC["ink"][1]) - c) * d["line"][..., None]
    return c + (d["face"] - c) * d["counts"][..., None]


def layers_of(name, d, bend, strands=9):
    # the tray as it was drawn goes away: mend_nagi.py lays the exact one there
    clip, i = name.rsplit("_", 1)
    m = json.load(open(f"{ROOT}/build/raw/nagi/{clip}.json"))["anchors"][int(i)]
    (ax, az), (bx, _) = m["trayA"][:2], m["trayB"][:2]
    h, w = d["fill"].shape
    x, z = np.arange(w) / d["k"] + d["win"][0], d["win"][3] - np.arange(h) / d["k"]
    box = ((x > ax - .06) & (x < bx + .06))[None] & ((z < az + .06) & (z > az - .07))[:, None]
    hand = np.isin(d["fill"], [N["glove"], N["glove_shade"], N["band"], N["band_shade"], N["shirt"], N["shirt_shade"], N["skin"]]) & (d["line"] < .5)
    hand = cv2.morphologyEx(hand.astype(np.uint8), cv2.MORPH_OPEN, disc(2)) > 0
    gone = box & ~hand & (away(hand) > 8)
    d["fill"], d["line"] = np.where(gone, 0, d["fill"]).astype(np.uint8), np.where(gone, 0, d["line"])
    mark = np.load(f"{W}/labels/{name}.npz")["mark"]
    locks = np.array(bend["hair"][:-8]).reshape(strands, -1, 2)
    b = np.array(bend["body"])
    return apart(d, mark, locks, b[23][1] - .11, b)


def load(name):
    z = np.load(f"{W}/read/{name}.npz")
    return {q: (z[q].astype(np.float32) / 255 if q in ("line", "face", "counts") else z[q]) for q in z.files}


def one(name):
    if os.environ.get("AGAIN"):
        d = load(name)
    else:
        d = read(name)
    os.makedirs(f"{W}/read", exist_ok=True)
    np.savez_compressed(f"{W}/read/{name}.npz", fill=d["fill"], line=(d["line"] * 255 + .5).astype(np.uint8), face=(np.clip(d["face"], 0, 1) * 255 + .5).astype(np.uint8),
                        counts=(d["counts"] * 255 + .5).astype(np.uint8), win=d["win"], k=d["k"])
    bend = json.load(open(f"{ROOT}/art/redraw/nagi_bends.json"))[name]
    parts = layers_of(name, d, bend)
    np.savez_compressed(f"{W}/read/{name}.parts.npz", win=d["win"], k=d["k"], **{q: (im * 255 + .5).clip(0, 255).astype(np.uint8) for q, im in parts.items()})
    if os.environ.get("LOOK"):
        cv2.imwrite(f"{os.environ['LOOK']}/{name}.png", (picture(d)[..., ::-1] * 255 + .5).astype(np.uint8))
        for q, im in parts.items():
            g = np.array([.62, .62, .62]) if q != "hair" else np.array([.9, .6, .6])
            cv2.imwrite(f"{os.environ['LOOK']}/{name}.{q}.png", ((im[..., :3] + g * (1 - im[..., 3:]))[..., ::-1] * 255 + .5).clip(0, 255).astype(np.uint8))
    return name


if __name__ == "__main__":
    names = sys.argv[1:] or sorted(f[:-4] for f in os.listdir(f"{W}/source") if f.endswith(".png"))
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or 2)) as ex:
        print("read:", " ".join(ex.map(one, names)))
