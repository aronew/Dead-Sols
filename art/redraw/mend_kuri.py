"""Kuri, from the finished sheets to every drawing of his moves. He is drawn once for each of his poses (NAME in art/blender/clips_kuri.py); whatever moves while a
drawing stands (his breath, a laugh into his collar, the weapon he weighs, the last of the way into a pose and the first of the way out) is that one drawing
bent after the rough model. So nothing in him flickers and nobody has to draw it. The hammer and the five handles in his back are exact and laid in here.

  python3 art/redraw/fit.py kuri meet ...  (work, rest)      lays the drawings on their poses and leaves them here as numbers (build/redraw/kuri/labels)
  python3 art/redraw/mend_kuri.py clean [NAME ...]           mends what the sheets got wrong -> art/paintover/kuri/body, one picture for each drawing
  python3 art/redraw/mend_kuri.py [clips]                    bends them for every drawing of the moves and lays the iron in -> art/paintover/kuri
Then art/ink/pack.py kuri. KURI_RAW, KURI_FIT: folders with the numbers of the moves, and with the render the sheets were laid on, if they are not in build/raw/kuri.
The last two steps need only the numbers of a render (render_sprites.py --data, or art/render.sh kuri).
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, f"{ROOT}/art/ink"]
KEPT, BODY, RAW = f"{ROOT}/build/redraw/kuri/labels", f"{ROOT}/art/paintover/kuri/body", os.environ.get("KURI_RAW", f"{ROOT}/build/raw/kuri")
FINE = 4
NAME = "idle dip up half shy stow reach weight cradle lay sorry no_near no_far aim tap listen rise set lift top force hit bounce seal offer bow".split()       # as in clips_kuri.py
CLIPS = "idle greet take holds listen tap strike give sorry".split()
UNDER_HAMMER, UNDER_HANDLES = 64, 128                    # with the number of the colour: this place of him lies behind the hammer, behind the handles
EMPTY = ("stow", "reach", "weight", "cradle", "lay")     # the hammer is put away: nothing in his fist
HIDDEN = ("stow", "offer")                               # his far arm is behind him
UPRIGHT = "idle up half shy stow reach weight cradle sorry no_near no_far aim tap rise set lift top".split()       # the rust on his shell is that of `dip` in all of these


def mend(out, clip, i, anchor, win, k, colours):
    """Called by fit.py with every finished drawing. Only keeps it."""
    os.makedirs(KEPT, exist_ok=True)
    name = NAME[anchor["held"]["pick"] - 101]
    np.savez_compressed(f"{KEPT}/{name}.npz", out=out, at=json.dumps(dict(name=name, of=f"{clip}_{i:02d}", win=win, **{k: anchor[k] for k in ("joints", "palmN", "palmF", "hammer", "head", "exact")})))
    return out


def spec_():
    s = json.load(open(f"{HERE}/kuri.json"))
    rgb = lambda h: [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    s["table"] = np.array([[0, 0, 0], rgb(s["ink"][1])] + [rgb(r[1]) for r in s["colours"].values()], np.float32)
    s["no"] = {"none": 0, "ink": 1, **{c: 2 + j for j, c in enumerate(s["colours"])}}
    s["rgb"] = rgb
    return s


disc = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def fill_from(lb, bad, good):
    """What is bad takes the colour of the nearest good place."""
    _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    to = np.zeros(near.max() + 1, np.uint8)
    to[near[good]] = lb[good]
    lb = lb.copy()
    lb[bad] = to[near[bad]]
    return lb


def firm(lb, least, *keep):
    """No line is thinner than twice `least`."""
    line = lb == 1
    d = cv2.distanceTransform(line.astype(np.uint8), cv2.DIST_L2, 5)
    ridge = line & (d >= cv2.dilate(d, np.ones((3, 3), np.uint8)) - .35)
    out = lb.copy()
    free = (lb > 0) & ~np.isin(lb, keep)
    for r in range(1, least):                              # a line of half width r is made wider by what it lacks
        m = ridge & (d >= r - .5) & (d < r + .5)
        out[(cv2.dilate(m.astype(np.uint8), disc(least)) > 0) & free] = 1
    return out


def smooth(lb, s, ink=.06):
    """Edges without steps and frays: every colour spread a little, the strongest wins."""
    best, out = np.full(lb.shape, -1, np.float32), np.zeros(lb.shape, np.uint8)
    for j in np.unique(lb):
        m = cv2.GaussianBlur((lb == j).astype(np.float32), (0, 0), s)
        if j == 1:
            m += ink
        t = m > best
        out[t], best[t] = j, m[t]
    return out


# ------------------------------------------------------------------ what the sheets got wrong
def rusty(lb, at, no, px):
    """The same stains in the same places of his shell, or they would swim from drawing to drawing."""
    z = np.load(f"{KEPT}/dip.npz")
    a, m = json.loads(str(z["at"])), z["out"]
    pts = lambda q: np.float32([px(p) for i in range(5) for p in q["exact"][f"tang{i}"]["points"]])
    M, _ = cv2.estimateAffinePartial2D(pts(a), pts(at), method=cv2.LMEDS)
    iron_ = np.isin(m, [no["shell"], no["shell_shade"]]).astype(np.uint8)

    def on_shell(q, rust, metal):
        n, comp, st, _ = cv2.connectedComponentsWithStats(rust.astype(np.uint8), connectivity=8)
        by = cv2.dilate(metal.astype(np.uint8), disc(5)) > 0
        ok = np.bincount(comp[by], minlength=n) > .12 * np.sqrt(st[:, 4]) * 4
        ok[0] = False
        return ok[comp]
    stain = on_shell(m, m == no["rust"], iron_) & (np.mgrid[:m.shape[0], :m.shape[1]][1] < px(a["joints"]["shoulderN"])[0])
    stain = cv2.warpAffine(cv2.dilate(stain.astype(np.uint8), disc(3)), M, lb.shape[::-1], flags=cv2.INTER_NEAREST) > 0
    metal = np.isin(lb, [no["shell"], no["shell_shade"]])
    old = on_shell(lb, lb == no["rust"], metal)
    # the cracks inside of it are left out too
    n, comp, st, _ = cv2.connectedComponentsWithStats((lb == 1).astype(np.uint8), connectivity=8)
    for q in np.nonzero((st[:, 4] < 2600))[0]:
        x, y, w, h = st[q, :4]
        t = (slice(max(y - 7, 0), y + h + 7), slice(max(x - 7, 0), x + w + 7))
        own = comp[t] == q
        ring = (cv2.dilate(own.astype(np.uint8), disc(5)) > 0) & ~own
        if q and (metal | old)[t][ring].mean() > .9:
            old[t] |= own
    lb = fill_from(lb, old, metal & ~old)
    lb[stain & (lb == no["shell"])] = no["rust"]
    return lb


def clean(lb, name, at, body, spec):
    """-> the drawing with what lies behind the hammer and behind the handles marked in it"""
    no, k = spec["no"], 144 * FINE
    x0, _, _, z1 = at["win"]
    px = lambda p: np.array([(p[0] - x0) * k, (z1 - p[1]) * k])
    H, W = lb.shape
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    away = lambda p: np.hypot(xx - p[0], yy - p[1]) / k
    skin = np.isin(lb, [no["skin"], no["skin_shade"]])
    J = at["joints"]
    holds = name not in EMPTY
    if name == "idle":                                     # his picture has lines as thin as a hair: as thick as on the sheets
        face = (away(px(at["head"])) < .16) | (away(px(at["palmN"])) < .16)
        air = cv2.distanceTransform((lb > 0).astype(np.uint8), cv2.DIST_L2, 5)
        knee = (away(px((.62, .33))) < .19) & (lb == 1) & (air > 9) & (cv2.dilate(skin.astype(np.uint8), disc(9)) == 0)        # a fold beside the outline: the two would make one fat line
        lb = fill_from(lb, knee, lb != 1)
        n, comp, st, _ = cv2.connectedComponentsWithStats((lb == 1).astype(np.uint8), connectivity=8)
        for q in range(1, n):                              # a crease of his forearm that no other drawing has
            own = comp == q
            if away(px(np.add(J["elbowN"], J["wristN"]) / 2))[own].max() < .2 and skin[(cv2.dilate(own.astype(np.uint8), disc(5)) > 0) & ~own].mean() > .95:
                lb = fill_from(lb, own, lb != 1)
        line = (lb == 1).astype(np.uint8)
        out_ = cv2.dilate((lb > 0).astype(np.uint8), disc(2))
        rim = (out_ > 0) & (cv2.erode(out_, disc(9)) == 0)
        thick = np.where(face, line, cv2.dilate(line, disc(1))) > 0
        keep = np.isin(lb, [no["eye"], no["white"], no["brow"]])
        lb = np.where(rim | thick & ~keep, 1, lb).astype(np.uint8)
    # the fist, all its fingers with the lines between them
    fist = np.zeros(lb.shape, bool)
    if holds and name != "offer":
        g, w = px(J["grip"]), px(J["wristF"])
        e = np.array(at["hammer"], np.float64) - J["grip"]
        e = e / np.linalg.norm(e)
        ax = np.array([e[0], -e[1]])
        along, off = ((xx - g[0]) * ax[0] + (yy - g[1]) * ax[1]) / k, ((xx - g[0]) * -ax[1] + (yy - g[1]) * ax[0]) / k
        n, comp, st, _ = cv2.connectedComponentsWithStats(skin.astype(np.uint8), connectivity=4)
        close = (away(g) < .115)
        share = np.bincount(comp[close & skin], minlength=n) / np.maximum(st[:, 4], 1)
        ok = share > .5
        ok[0] = False
        fist = ok[comp] | skin & (away(g) < .10) & (comp > 0) & (np.bincount(comp[skin & (away(w) < .06)], minlength=n)[comp] > 0)
        fist = cv2.morphologyEx(fist.astype(np.uint8), cv2.MORPH_CLOSE, disc(9)) > 0
        # the short piece of a handle the sheets showed goes: the real one comes later
        stub = (np.abs(off) < .085) & (along > -.21) & (along < .24) & ~fist & (lb > 0)
        near = cv2.dilate(fist.astype(np.uint8), disc(11)) > 0
        dark = np.isin(lb, [no[c] for c in ("stub", "boot", "boot_shade", "shell", "shell_shade", "cloth", "cloth_shade", "brow", "eye", "ink", "rust")])
        seen = (lb == no["stub"]) | (cv2.distanceTransform((lb == 1).astype(np.uint8), cv2.DIST_L2, 5) > 6.5)
        seen &= stub
        seen = cv2.dilate(seen.astype(np.uint8), disc(16)) > 0
        cut = stub & dark & seen & ~(near & (lb == 1) & (cv2.dilate(fist.astype(np.uint8), disc(7)) > 0))
        good = ~cut & (lb != 1) & ~near & ~cv2.dilate((stub & seen).astype(np.uint8), disc(4)).astype(bool) & (lb != no["stub"])
        lb = fill_from(lb, cut, good)
        rim = cut & (lb > 0) & (cv2.dilate((lb == 0).astype(np.uint8), disc(5)) > 0)      # the outline of what lay behind it goes on
        lb[rim] = 1
        # and hairs of its line that hang on nothing
        n, comp, st, _ = cv2.connectedComponentsWithStats((lb == 1).astype(np.uint8), connectivity=8)
        lone = (st[:, 4] < 900) & (np.bincount(comp[fist], minlength=n) == 0) & (np.bincount(comp[away(g) < .26], minlength=n) == st[:, 4])
        lone[0] = False
        air = cv2.blur((lb == 0).astype(np.float32), (41, 41)) > .3
        lb[lone[comp] & air] = 0
        fist = cv2.dilate(fist.astype(np.uint8), disc(10)).astype(bool) & (fist | (lb == 1)) & (lb > 0)
    # one surface, one colour: cloth, iron and leather are nearly alike on the sheets
    for group in (("cloth", "shell", "boot", "stub"), ("cloth_shade", "shell_shade", "boot_shade")):
        own = [no[c] for c in group]
        m = np.isin(lb, own)
        core = cv2.erode(m.astype(np.uint8), disc(3))
        n, comp, st, _ = cv2.connectedComponentsWithStats(core, connectivity=4)
        votes = np.stack([np.bincount(comp[(lb == o)], minlength=n) for o in own])
        best = np.array(own, np.uint8)[votes.argmax(0)]
        seed = (core > 0) & (st[comp, 4] > 40)
        if seed.any():
            one = np.zeros_like(lb)
            one[seed] = best[comp[seed]]
            lb = np.where(m, fill_from(one, ~seed, seed), lb)
    # rust is a stain without lines in it
    r = (lb == no["rust"]).astype(np.uint8)
    lb[(cv2.morphologyEx(r, cv2.MORPH_CLOSE, disc(5)) > 0) & (lb == 1) & (cv2.dilate(np.isin(lb, [0, no["skin"]]).astype(np.uint8), disc(14)) == 0)] = no["rust"]
    n, comp, st, _ = cv2.connectedComponentsWithStats((lb == 1).astype(np.uint8), connectivity=8)
    for q in np.nonzero(st[:, 4] < 420)[0]:
        if q == 0 or name == "idle":
            continue
        x, y, w, h = st[q, :4]
        t = (slice(max(y - 9, 0), y + h + 9), slice(max(x - 9, 0), x + w + 9))
        own = comp[t] == q
        ring = (cv2.dilate(own.astype(np.uint8), disc(7)) > 0) & ~own
        if (lb[t][ring] == no["rust"]).mean() > .2:
            lb[t][own] = no["rust"]
    if name in UPRIGHT:
        lb = rusty(lb, at, no, px)
    # crumbs
    bad = np.zeros(lb.shape, bool)
    least = dict(white=6, eye=6, brow=30, skin=60, skin_shade=60, rust=160)
    for c, j in no.items():
        if c == "none":
            continue
        n, comp, st, _ = cv2.connectedComponentsWithStats((lb == j).astype(np.uint8), connectivity=8 if j == 1 else 4)
        few = st[:, 4] < least.get(c, 150 if j == 1 else 420)
        few[0] = False
        bad |= few[comp]
    face = away(px(at["head"] if "head" in at else J["top"])) < .22
    hands = (away(px(at["palmN"])) < .16) | (away(px(at["palmF"])) < .16)
    bad &= ~(face & (lb == 1)) & ~(hands & skin)           # the nails of his fingers are no crumbs
    lb = fill_from(lb, bad, ~bad)
    # where lines run together there is a deep shade with a line around it, not a black blot
    head = away(px(at["head"])) < .17
    d = cv2.distanceTransform((lb == 1).astype(np.uint8), cv2.DIST_L2, 5)
    big = (d > np.where(hands, 5.5, 7.5)) & ~head & ~fist
    core = (cv2.dilate(big.astype(np.uint8), disc(5)) > 0) & (d > np.where(hands, 2.5, 4))
    dark = {no[c]: no[c + "_shade"] for c in ("skin", "cloth", "shell", "boot")} | {no["stub"]: no["boot_shade"], no["rust"]: no["cloth_shade"]}
    shades = [no[c + "_shade"] for c in ("skin", "cloth", "shell", "boot")]
    n, comp, st, _ = cv2.connectedComponentsWithStats((lb == 1).astype(np.uint8), connectivity=8)
    for q in range(1, n):                                  # a blot that hangs on no line is all shade
        x, y, w, h = st[q, :4]
        t = (slice(y, y + h), slice(x, x + w))
        if st[q, 4] < 3000 and d[t][comp[t] == q].max() > 5 and not head[t].any():
            core[t] |= comp[t] == q
    n, comp, st, _ = cv2.connectedComponentsWithStats(core.astype(np.uint8), connectivity=8)
    for q in range(1, n):
        x, y, w, h = st[q, :4]
        t = (slice(max(y - 16, 0), y + h + 16), slice(max(x - 16, 0), x + w + 16))
        own = comp[t] == q
        ring = lb[t][(cv2.dilate(own.astype(np.uint8), disc(14)) > 0) & (lb[t] != 1)]
        near = np.bincount([dark.get(v, v) for v in ring], minlength=32)[shades]
        if len(ring) and near.sum():
            near[0] = near[0] if near[0] > .88 * near.sum() and name != "shy" else 0        # a gap between his arm and his shirt is cloth
            lb[t][own] = shades[near.argmax()]
    fine = head | hands                                    # the lines of his face and hands stay thin
    keep = no["white"], no["eye"], no["brow"]
    lb = np.where(fine, firm(lb, 2, *keep), firm(lb, 3, *keep))
    lb = np.where(fine, smooth(lb, 1.3), smooth(lb, 2.2))
    # what is behind the hammer, what is behind the handles
    deep = np.where(body["A"] > .5, body["Z"] - 60.0, 0).astype(np.float32)
    has = body["A"] > .5
    deep, has = (cv2.resize(v.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST) for v in (deep, has))
    has = has > .5
    _, near = cv2.distanceTransformWithLabels((~has).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    to = np.zeros(near.max() + 1, np.float32)
    to[near[has]] = deep[has]
    deep = np.where(has, deep, to[near])
    out = lb.astype(np.uint8)
    tangs = max(np.mean([q[2] for q in at["exact"][f"tang{i}"]["points"]]) for i in range(5))
    ham = np.mean([q[2] for q in at["exact"]["hammer"]["points"]])
    out[(lb > 0) & (deep > ham + .03) & ~fist] |= UNDER_HAMMER
    out[(lb > 0) & (deep > tangs + .10)] |= UNDER_HANDLES
    return out


# ------------------------------------------------------------------ bending
STILL = [((-.28, .12), (.50, .12)), ((-.40, .02), (.55, .02))]


def bones(a, name):
    """The drawing hangs on these: pieces of him that keep their length, each with how much it counts."""
    j, t = a["joints"], [np.mean(np.array(a["exact"][f"tang{i}"]["points"])[:, :2], 0) for i in range(5)]
    out = [(p, q, 1.0) for p, q in STILL] + [(j["kneeN"], j["waist"], 1.0), (j["waist"], j["chest"], 1.0), (j["chest"], j["neck"], 1.0), (j["neck"], j["top"], 1.0, .13), (t[0], t[2], 1.0), (t[2], t[4], 1.0),
           (j["shoulderN"], j["elbowN"], 1.0), (j["elbowN"], j["wristN"], 1.0), (j["wristN"], a["palmN"], 1.0)]
    if name not in HIDDEN:
        out += [(j["shoulderF"], j["elbowF"], .5), (j["elbowF"], j["wristF"], .8), (j["wristF"], a["palmF"], 1.0)]
    return out


def hands(was, now, name, A, B):
    """A hand is stiff: seen from its end it would become a stump or swell. It turns with the hammer it holds, or as it lies."""
    turn = lambda p, q: np.arctan2(p[0] * q[1] - p[1] * q[0], p @ q)
    v = lambda p, q: np.array(q[:2], np.float64) - np.array(p[:2], np.float64)
    for n in range(len(A)):
        for wrist, elbow in (("wristN", "elbowN"), ("wristF", "elbowF")):
            if A[n][0] is not was["joints"][wrist]:
                continue
            p, q = v(*A[n][:2]), v(*B[n][:2])
            t = turn(p, q) if min(np.hypot(*p), np.hypot(*q)) > .06 else turn(v(was["joints"][elbow], A[n][0]), v(now["joints"][elbow], B[n][0]))
            a, b = np.array(A[n][0][:2]), np.array(B[n][0][:2])
            if wrist == "wristF" and name not in EMPTY:
                a, b = np.array(was["joints"]["grip"][:2]), np.array(now["joints"]["grip"][:2])
                g, h = v(a, was["hammer"]), v(b, now["hammer"])
                if min(np.hypot(*g), np.hypot(*h)) > .12:
                    t = turn(g, h)
                p = g / np.hypot(*g) * .09
            t = np.clip(t, -.6, .6)
            r = np.array([p[0] * np.cos(t) - p[1] * np.sin(t), p[0] * np.sin(t) + p[1] * np.cos(t)])
            if wrist == "wristF" and name not in EMPTY:
                A[n], B[n] = (a - p / 2, a + p / 2, 1.4), (b - r / 2, b + r / 2, 1.4)
            else:
                A[n], B[n] = (a, a + p, A[n][2]), (b, b + r, B[n][2])


def bent(lb, was, now, name, win, k, grid=8):
    """The drawing made for the pose `was`, bent to the pose `now`."""
    pt = lambda p: np.array([(p[0] - win[0]) * k, (win[3] - p[1]) * k])
    A, B = bones(was, name), bones(now, name)
    hands(was, now, name, A, B)
    if max(np.hypot(*(np.array(p) - q)) for a, b in zip(A, B) for p, q in zip(a[:2], b[:2])) < 4e-4:
        return lb
    H, W = lb.shape
    yy, xx = np.mgrid[0:H + grid:grid, 0:W + grid:grid].astype(np.float32)
    sx, sy, sw = 0, 0, 1e-9
    for (a0, a1, c, *thick), (b0, b1, *_) in zip(A, B):
        a0, a1, b0, b1 = map(pt, (a0, a1, b0, b1))
        d = b1 - b0
        u = np.clip(((xx - b0[0]) * d[0] + (yy - b0[1]) * d[1]) / max(d @ d, 1e-6), 0, 1)
        far = (xx - b0[0] - u * d[0]) ** 2 + (yy - b0[1] - u * d[1]) ** 2
        if thick:                                          # his skull: nothing in it gives way
            far = np.maximum(np.sqrt(far) - thick[0] * k, 0) ** 2
        w = c / (far + (.045 * k) ** 2) ** 1.5
        e = a1 - a0
        t = np.arctan2(e[1], e[0]) - np.arctan2(d[1], d[0])
        co, si, g = np.cos(t), np.sin(t), np.hypot(*e) / max(np.hypot(*d), 1e-6)
        m0, m1 = (a0 + a1) / 2, (b0 + b1) / 2
        x, y = xx - m1[0], yy - m1[1]
        # along it as long as it has become (an arm that points a little more to us), across it as thick as it was
        dx, dy = d / max(np.hypot(*d), 1e-6)
        l, q = x * dx + y * dy, -x * dy + y * dx
        l = l * np.clip(g, .9, 1.1)
        x, y = l * dx - q * dy, l * dy + q * dx
        sx, sy, sw = sx + w * (m0[0] + co * x - si * y - xx), sy + w * (m0[1] + si * x + co * y - yy), sw + w
    M = [cv2.resize((v / sw).astype(np.float32), None, fx=grid, fy=grid, interpolation=cv2.INTER_LINEAR) for v in (sx, sy)]
    # resize puts the grid points in the middle of their squares
    s = np.float32([[1, 0, -(grid - 1) / 2], [0, 1, -(grid - 1) / 2]])
    M = [cv2.warpAffine(v, s, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for v in M]
    yy, xx = np.mgrid[:H, :W].astype(np.float32)
    return cv2.remap(lb, xx + M[0], yy + M[1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_CONSTANT, borderValue=0)


# ------------------------------------------------------------------ the iron
def iron(part, look, win, k, shape, line=None):
    """An exact part: where it is, and where with its line."""
    q = np.array(part["points"], np.float64)
    q = np.round(np.stack([(q[:, 0] - win[0]) * k, (win[3] - q[:, 1]) * k], 1) * 16).astype(np.int32)
    m = np.zeros(shape, np.uint8)
    for f in part["faces"]:
        cv2.fillPoly(m, [q[f]], 1, shift=4)
    r = round((look["line"] if line is None else line) * FINE)
    return m > 0, cv2.dilate(m, disc(r)) > 0 if r else m > 0


def paint(rgb, al, m, wide, col, ink, where):
    wide, m = wide & where, m & where
    rgb[wide], al[wide] = ink, 1
    rgb[m] = col


def finished(lb, a, spec, win, name):
    """The drawing in its colours, the handles behind it, the hammer in its fist."""
    k, table, look = 144 * FINE, spec["table"], spec["exact"]
    of = lb & 63
    H, W = lb.shape
    rgb, al = np.zeros((H, W, 3), np.float32), np.zeros((H, W), np.float32)
    ink = table[1]
    free = (of == 0) | (lb & UNDER_HANDLES > 0)
    rgb[of > 0], al[of > 0] = table[of[of > 0]], 1
    E = a["exact"]
    for n in E:
        if n[-1] in "01234":
            m, wide = iron(E[n], look[n], win, k, (H, W))
            paint(rgb, al, m, wide, spec["rgb"](look[n]["colour"]), ink, free)
    if name not in EMPTY and name != "offer":
        free = (of == 0) | (lb & UNDER_HAMMER > 0)
        for n in ("butt", "hammer", "hammerlow", "hammerrust"):
            m, wide = iron(E[n], look[n], win, k, (H, W))
            paint(rgb, al, m, wide, spec["rgb"](look[n]["colour"]), ink, free)
    for n in ("lid", "lash"):
        if n in E and E[n]["points"][0][0] < 20:
            m, wide = iron(E[n], look[n], win, k, (H, W))
            paint(rgb, al, m, wide, spec["rgb"](look[n]["colour"]), ink, of > 0)
    return rgb, al


def draw(job):
    import ink
    clip, i, a, win = job
    spec = spec_()
    name = NAME[a["held"]["pick"] - 101]
    lb, was = cv2.imread(f"{BODY}/{name}.png", 0), json.load(open(f"{BODY}/poses.json"))[name]
    if a.get("same"):
        a = was
    rgb, al = finished(bent(lb, was, a, name, win, 144 * FINE), a, spec, win, name)
    ink.save(f"{ROOT}/art/paintover/kuri/{clip}_{i:02d}.png", ink.down(rgb, al, FINE))


def cleaned(name):
    import ink
    z = np.load(f"{KEPT}/{name}.npz")
    at = json.loads(str(z["at"]))
    body = ink.read_passes(f"{os.environ.get("KURI_FIT", f"{ROOT}/build/raw/kuri")}/{at['of']}.body.exr")
    out = clean(z["out"].copy(), name, at, body, spec_())
    cv2.imwrite(f"{BODY}/{name}.png", out, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    return name, {k: at[k] for k in ("joints", "palmN", "palmF", "hammer")} | {"exact": {f"tang{i}": dict(points=at["exact"][f"tang{i}"]["points"]) for i in range(5)}}


def main():
    want, n = sys.argv[1:], int(os.environ.get("JOBS") or 3)
    os.makedirs(BODY, exist_ok=True)
    with ProcessPoolExecutor(n) as ex:
        if want[:1] == ["clean"]:
            f = f"{BODY}/poses.json"
            kept = json.load(open(f)) if os.path.exists(f) else {}
            kept.update(ex.map(cleaned, want[1:] or [n for n in NAME if os.path.exists(f"{KEPT}/{n}.npz")]))
            json.dump(kept, open(f, "w"), separators=(",", ":"))
            print(len(kept), "drawings of him")
            return
        jobs = []
        for clip in want or CLIPS:
            m = json.load(open(f"{RAW}/{clip}.json"))
            jobs += [(clip, i, a, m["window"]) for i, a in enumerate(m["anchors"])]
        list(ex.map(draw, jobs, chunksize=2))
        print(len(jobs), "drawings")


if __name__ == "__main__":
    main()
