"""Lays a weapon into a drawing of the hero: always the same clean picture of it, turned the way the pose holds it.

Seen from any side it keeps its thickness, has one even ink line around it, and goes behind whatever is nearer: hands, arms,
hair. Nothing here is drawn by hand or by an image model, so a weapon is exactly the same in every drawing.
"""
import json
import os

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PX = 576                                               # pixels of a plate per cell
INK = np.array([0x0c, 0x10, 0x16], np.float32) / 255
_kept = {}


def disc(r):
    r = max(float(r), 0.5)
    n = int(np.ceil(r))
    y, x = np.mgrid[-n:n + 1, -n:n + 1]
    return (x * x + y * y <= r * r + 0.3).astype(np.uint8)


def plate(name):
    if name not in _kept:
        spec = json.load(open(f"{HERE}/plates.json"))[name]
        im = cv2.cvtColor(cv2.imread(f"{HERE}/{name}.png", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
        _kept[name] = (im[..., :3].astype(np.float32) / 255, im[..., 3] > 127, spec)
    return _kept[name]


def drawn(name, at, win, k, size):
    """One weapon on an empty picture: colour, where its faces are, where its line is, and how deep it lies everywhere."""
    pic, solid, spec = plate(name)
    o, A, U = (np.array(v, np.float64) for v in at)
    gx, gy = spec["plate"]["grip"]
    fh, fw = size
    x = lambda v: (v[0] - win[0]) * k
    y = lambda v: (win[3] - v[1]) * k
    N = np.cross(A, U)
    N = N / max(np.linalg.norm(N), 1e-6) * spec.get("thick", 0.05) / 2
    if N[2] > 0:
        N = -N                                         # the face that is turned to the viewer
    M = np.array([[A[0] * k / PX, -U[0] * k / PX, x(o) - (gx * A[0] - gy * U[0]) * k / PX],
                  [-A[1] * k / PX, U[1] * k / PX, y(o) + (gx * A[1] - gy * U[1]) * k / PX]])
    if abs(np.linalg.det(M[:, :2])) < 2e-3:            # exactly edge on: a hair's breadth, so that it can be turned at all
        q = np.array([-M[1, 0], M[0, 0]]); q = q / max(np.linalg.norm(q), 1e-6) * 0.012
        c = M[:, :2] @ (gx, gy) + M[:, 2]
        M[:, 1] = q
        M[:, 2] = c - M[:, :2] @ (gx, gy)
    shift = np.array([N[0], -N[1]]) * k

    def put(im, by, how=cv2.INTER_LINEAR):
        m = M.copy()
        m[:, 2] += by
        return cv2.warpAffine(im, m, (fw, fh), flags=how)
    soft = solid.astype(np.float32)
    face = put(soft, shift) > 0.5
    colour = put(pic * soft[..., None], shift) / np.maximum(put(soft, shift), 1e-3)[..., None]
    n = max(1, int(np.ceil(np.hypot(*shift) * 2 / 3)))
    body = np.zeros((fh, fw), np.uint8)
    for j in range(n + 1):
        body |= (put(soft, shift * (1 - 2 * j / n)) > 0.5).astype(np.uint8)
    line = spec.get("line", 1.5) * k / 144
    around = cv2.dilate(body, disc(line)) > 0
    inner = cv2.dilate(face.astype(np.uint8), disc(line * 0.7)) > 0
    out = np.empty((fh, fw, 3), np.float32)
    out[...] = INK
    side = np.array([int(spec.get("side", "#4b4d57")[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
    out[(body > 0) & ~inner] = side
    out[face] = colour[face]
    # how deep: the plane through three points of it
    pts = [o, o + A, o + U]
    G = np.array([[x(p), y(p), 1] for p in pts])
    if abs(np.linalg.det(G)) > 40:
        plane = np.linalg.solve(G, [p[2] for p in pts])
    else:                                              # edge on: its depth follows its length only
        d = np.array([x(o + A) - x(o), y(o + A) - y(o)])
        g = d / max(d @ d, 1e-6) * A[2]
        plane = np.array([g[0], g[1], o[2] - g @ (x(o), y(o))])
    return out, around, plane


def regions(marks, near, unsure):
    """near: which pixels of the figure lie before the weapon, going by the 3D pose. The finished drawing is never off by nothing, so
    whole patches of colour decide together, and the ink line goes with its patch."""
    front = np.zeros(marks.shape, bool)
    small, close = marks[::2, ::2], near[::2, ::2]                 # half the size is plenty to count with
    for c in np.flatnonzero(np.bincount(small.ravel(), minlength=256)):
        if c < 2:
            continue
        n, comp, stat, _ = cv2.connectedComponentsWithStats((small == c).astype(np.uint8), connectivity=4)
        share = np.bincount(comp[close], minlength=n) / np.maximum(stat[:, 4], 1)
        table = np.where(share > 1 - unsure, 2, np.where(share < unsure, 0, 1)).astype(np.uint8)
        table[0] = 0
        if not table.any():
            continue
        t = cv2.dilate(table[comp], np.ones((3, 3), np.uint8)) if (table == 1).sum() == 0 else table[comp]
        t = cv2.resize(t, marks.shape[::-1], interpolation=cv2.INTER_NEAREST)
        front |= (marks == c) & ((t == 2) | ((t == 1) & near))
    return front


def held(anchor):
    """What art/blender/render_sprites.py wrote about one drawing -> [(plate, where, dz, [fists])]. A name such as motor|motor_b
    stands for pictures that take turns from drawing to drawing, like the teeth of a running chain, or that `pick` (for what hangs
    on the bone "weapon") and `pick2` choose from: drawn or in its scabbard, and - for not there at all. Hands: N her near fist (the far
    one with `other`), F the far one, F? only with `grip`, n the near one for something else than the weapon, such as the sword she
    changes to."""
    out, h = [], anchor.get("held", {})
    for key, at in anchor.get("plates", {}).items():
        names, hands = key.split("#")[0].split("|"), anchor["hands"][key]           # twin#2: the same picture once more
        far, own = h.get("other") and "N" in hands, hands in ("F", "n")
        fists = ["F"] if far else [t for t in "NF" if t in hands.upper() and (t + "?" not in hands or h.get("grip", 0) > 0.5)]
        name = names[h.get("pick2" if "pick2" in h and own else "pick", 0) % len(names)]
        if name == "-":
            continue
        dz = plate(name)[2].get("near", 0.0) if not hands else h.get("second" if (fists == ["F"] or own) and not far else "weapon", 0.0)       # what no hand holds hangs where it hangs
        out.append((name, at, dz, [anchor["fists"][t] for t in fists]))
    return out


def rough(path, m, i):
    """A pose nobody has drawn yet: the inked 3D model with the weapon in its hands, at the size of the raw render."""
    import sys
    sys.path.insert(0, f"{os.path.dirname(HERE)}/ink")
    import ink
    p = ink.read_passes(path)
    raw = m["px"] * m["ss"]
    pic = ink.ink(p, 1, ink_rgb=(12, 15, 17), w_out=raw * 0.0112, w_form=raw * 0.009, w_crease=raw * 0.005, color_lines=0.1, noise=0)
    solid = p["A"] > 0.5
    flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int64)
    keys = np.where(solid, flat[..., 0] * 65536 + flat[..., 1] * 256 + flat[..., 2] + 1, 0)
    marks = (np.unique(keys, return_inverse=True)[1].reshape(keys.shape) + (1 if (keys == 0).any() else 2)).astype(np.uint8)
    marks[~solid] = 0
    away = np.where(solid, p["Z"] - 60.0, 1e3).astype(np.float32)
    colour = pic[..., :3].astype(np.float32)
    marks[(marks == 0) & (pic[..., 3] > 0.3)] = 1
    win, paper = m["window"], m.get("paper", m["window"])
    colour, marks, away = (on_paper(v, win, paper, raw, blank) for v, blank in ((colour, 0), (marks, 0), (away, 1e3)))
    colour, figure = lay(colour, marks, held(m["anchors"][i]), paper, raw, away, wide=raw * 0.024)
    return ink.down(colour, figure.astype(np.float32), m["ss"]) if m["ss"] > 1 else np.dstack([colour, figure])


def on_paper(im, win, paper, k, blank=0):
    """The render of the body on the larger sheet that also has room for the weapon."""
    if list(win) == list(paper):
        return im
    h, w = round((paper[3] - paper[1]) * k), round((paper[2] - paper[0]) * k)
    out = np.full((h, w) + im.shape[2:], blank, im.dtype)
    x, y = round((win[0] - paper[0]) * k), round((paper[3] - win[3]) * k)
    out[y:y + im.shape[0], x:x + im.shape[1]] = im
    return out


def lay(colour, marks, weapons, win, k, away=None, over=0.02, wide=14, low=None):
    """colour: H x W x 3, marks: 0 nothing, 1 ink, 2... patches of colour, both at k pixels per cell. away: how far each pixel of the
    figure is from the viewer. weapons: [(plate, where, dz, fists)]: the fists that hold it are always in front of it, and dz moves
    it towards the viewer for the question who hides whom: 9 before everything but the hands, -9 behind it all. low: the ground it
    is stuck in."""
    # only the part of the sheet where anything is
    ys, xs = np.where((marks > 0).any(1))[0], np.where((marks > 0).any(0))[0]
    box = [[xs[0], ys[0]], [xs[-1], ys[-1]]] if len(xs) else []
    for name, (o, A, U), _, _ in weapons:
        w, h = plate(name)[2]["plate"]["size"]
        gx, gy = plate(name)[2]["plate"]["grip"]
        for u, v in ((-gx, gy), (w - gx, gy), (-gx, gy - h), (w - gx, gy - h)):
            q = np.array(o) + np.array(A) * u / PX + np.array(U) * v / PX
            box.append([(q[0] - win[0]) * k, (win[3] - q[1]) * k])
    m = round(0.12 * k)
    (x0, y0), (x1, y1) = np.maximum(np.min(box, 0).astype(int) - m, 0) // 2 * 2, np.minimum(np.max(box, 0).astype(int) + m, marks.shape[::-1])
    all_colour, all_figure, spot = colour, marks > 0, (slice(y0, y1), slice(x0, x1))
    colour, marks, away = colour[spot].copy(), marks[spot], away[spot] if away is not None else None
    if low is not None:
        low = round((win[3] - low) * k) - y0
    win = [win[0] + x0 / k, 0, 0, win[3] - y0 / k]
    fh, fw = marks.shape
    yy, xx = np.mgrid[0:fh, 0:fw].astype(np.float32)
    figure = marks > 0
    done = []
    for name, at, dz, fists in weapons:
        pic, around, plane = drawn(name, at, win, k, (fh, fw))
        deep = plane[0] * xx + plane[1] * yy + plane[2] - dz
        grip = np.zeros((fh, fw), bool)
        for f in fists:
            cx, cy, r = (f[0] - win[0]) * k, (win[3] - f[1]) * k, 0.105 * k
            grip |= (xx - cx) ** 2 + (yy - cy) ** 2 < r * r
        done.append((float(np.median(deep[around])) if around.any() else 0.0, pic, around, deep, grip))
    for _, pic, around, deep, grip in sorted(done, key=lambda d: -d[0]):
        near = figure & (away < deep - over) if away is not None else np.zeros((fh, fw), bool)
        near |= figure & grip
        front = regions(marks, near, 0.3)
        front |= (marks == 1) & (cv2.dilate(front.astype(np.uint8), disc(wide)) > 0)
        see = around & ~front
        if low is not None:
            see[max(low, 0):] = False
        colour[see] = pic[see]
        marks = np.where(see, 250, marks).astype(np.uint8)       # the next weapon goes before this one wherever it is nearer
        away = np.where(see, deep, away) if away is not None else None
        figure = marks > 0
    all_colour[spot], all_figure[spot] = colour, figure
    return all_colour, all_figure
