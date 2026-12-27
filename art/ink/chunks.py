"""Cuts a character's finished drawings into the pieces it bursts into, and paints a cut face wherever a piece was severed.

  python3 art/ink/chunks.py riot            art/chunks/riot.json -> game/art/riot/riot_chunks.png + riot_chunks.json
  python3 art/ink/chunks.py riot --look x.png     also a sheet of all the pieces, three times as large

art/chunks/<who>.json lists the pieces from the back to the front. Each one names
  from    the finished drawing it is cut out of, one where nothing covers it: art/paintover/<who>/<from>.png
  at      a point inside the piece, in pixels of that drawing
  in      an outline around it, in the same pixels. Where the figure goes on beyond it, the ink line is drawn again
  cuts    the lines where it was severed, [x0, y0, x1, y1, depth of the face as a share of its width]: they get a cut face
  breaks  jagged lines where a shell broke, [[x, y], ...]: the dark inside of its far wall shows, with torn cables
  fills   shapes painted by hand where something covered it: {"shape": outline, "colour": "4b4552"}, with "over": also on top of
          what is drawn there, with "rim": with an ink line all around, with "soft": with rounded corners
  lines   ink lines drawn by hand
  on      the two joints it hangs on: the first gives its place, the way to the second its turn. None: it stays where it is drawn
  round   it rolls: true, or its radius in cells where it has a hole
  stuff   "flesh", "metal", or "thing" for what has no inside: a shield, a hat, a bow
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = 4                                                   # everything is cut and painted this many times finer
LINE = 3.3                                              # the ink line around a figure, in pixels of the drawing
INK = "0c1016"
FLESH = dict(main="9c1620", dark="640b16", light="c23a38", fibre="7a0f1a", bone="ecdcc0", marrow="8e2a2a", stain="86121c", stain2="5e0a14")
METAL = dict(main="2b2e35", dark="17191e", light="6f767f", ring="4a5059", stain="17181d", stain2="0d0e12", wires=["c07a48", "d9cfb8", "62928a", "b23b36"])


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def noise(n, seed, rough=1.0):
    """A closed, smooth, random curve around 0 with n points."""
    r = np.random.default_rng(seed)
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    return sum(r.uniform(-1, 1) * np.cos(k * t + r.uniform(0, 7)) / k ** rough for k in range(2, 8)) / 2.2


def poly(mask, pts):
    cv2.fillPoly(mask, [np.round(np.asarray(pts, np.float64) * 16).astype(np.int32)], 1, lineType=cv2.LINE_8, shift=4)
    return mask > 0


def ellipse(shape, c, u, v, a, b, wob=None):
    n = 96
    t = np.linspace(0, 2 * math.pi, n, endpoint=False)
    k = 1 + (wob if wob is not None else 0)
    p = c + np.outer(np.cos(t) * a * k, u) + np.outer(np.sin(t) * b * k, v)
    return poly(np.zeros(shape, np.uint8), p)


def grow(m, r):
    r = int(round(r))
    return cv2.dilate(m.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))) > 0


def stroke(shape, pts, w):
    m = np.zeros(shape, np.uint8)
    cv2.polylines(m, [np.round(np.asarray(pts, np.float64) * 16).astype(np.int32)], False, 1, max(1, int(round(w))), cv2.LINE_8, 4)
    return m > 0


def soft(pts, times=3):
    """Rounds the corners of an outline."""
    p = np.asarray(pts, np.float64)
    for _ in range(times):
        q = np.roll(p, -1, 0)
        p = np.stack([p * 0.75 + q * 0.25, p * 0.25 + q * 0.75], 1).reshape(-1, 2)
    return p


def flood(solid, seed, walls):
    free = (solid & ~walls).astype(np.uint8)
    n, comp = cv2.connectedComponents(free, connectivity=4)
    k = comp[seed[1], seed[0]]
    if k == 0:
        raise SystemExit(f"the point {seed[0] // F}, {seed[1] // F} is not on the drawing")
    return comp == k


def soak(col, piece, a, b, inward, stuff, seed):
    """Blood or oil that has run over the piece next to the cut: a band with a few long fingers. The ink lines stay."""
    u = (b - a) / max(1e-6, np.linalg.norm(b - a))
    wide = np.linalg.norm(b - a)
    yy, xx = np.nonzero(piece)
    d = np.stack([xx, yy], 1) - a
    along, deep = d @ u, d @ inward
    r = np.random.default_rng(seed)
    reach = np.full(len(along), wide * 0.10 + 2.0 * F)
    n = max(3, int(wide / F / 9))
    for k in range(n):
        at, w, l = (k + r.uniform(0.2, 0.8)) / n * wide, r.uniform(1.6, 3.4) * F, wide * r.uniform(0.12, 0.42) + 2.5 * F
        q = np.clip(1 - ((along - at) / w) ** 2, 0, None)
        reach = np.maximum(reach, np.where(q > 0, l - w * (1 - np.sqrt(q)), 0))
    lum = col[yy, xx] @ np.array([0.3, 0.59, 0.11], np.float32)
    hit = (deep > -2 * F) & (deep < reach) & (along > -4 * F) & (along < wide + 4 * F) & (lum > 34)
    shade = hit & (deep < reach * 0.45)
    col[yy[hit], xx[hit]] = rgb(stuff["stain"])
    col[yy[shade], xx[shade]] = rgb(stuff["stain2"])


def face(col, al, piece, a, b, out, depth, kind, seed):
    """The cut face: an ellipse as wide as the limb, seen a little from the side."""
    shape = al.shape
    wide = np.linalg.norm(b - a)
    u, c = (b - a) / wide, (a + b) / 2
    r = np.random.default_rng(seed)
    A, B = wide / 2 - 0.3 * F, max(2.4 * F, wide / 2 * depth)
    wob = noise(96, seed) * (0.09 if kind == "flesh" else 0.0)
    line = LINE * F * 0.5
    whole = ellipse(shape, c, u, out, A, B, wob)
    ring = grow(whole, line)
    # what the limb is wrapped in: the most common colour next to the cut
    near = piece & ellipse(shape, c - out * B * 1.4, u, out, A * 0.95, B * 1.6)
    px = col[near]
    px = px[px @ np.array([0.3, 0.59, 0.11], np.float32) > 34]
    skin = rgb("8a7a6a")
    if len(px):
        q, n = np.unique((px / 6).astype(np.int32), axis=0, return_counts=True)
        skin = (q[n.argmax()] * 6 + 3).astype(np.float32)
    col[ring] = rgb(INK); al[ring] = True
    if kind == "flesh":
        P = FLESH
        col[whole] = skin * 0.62 + rgb(P["stain"]) * 0.38
        meat = ellipse(shape, c, u, out, A - 1.7 * F, max(B - 1.5 * F, 1.4 * F), wob)
        col[meat] = rgb(P["main"])
        yy, xx = np.nonzero(meat)
        side = (np.stack([xx, yy], 1) - c)
        low = side @ out < -B * 0.22 + (side @ u) / A * B * 0.25           # the half that lies deeper is darker
        col[yy[low], xx[low]] = rgb(P["dark"])
        for k in range(int(5 + wide / F / 7)):                              # muscle
            t, q = r.uniform(0, 6.283), r.uniform(0.45, 0.85)
            p = c + u * math.cos(t) * A * q + out * math.sin(t) * B * q
            e = c + u * math.cos(t) * A * (q + 0.18) + out * math.sin(t) * B * (q + 0.18)
            m = stroke(shape, [p, e], 1.1 * F) & meat
            col[m] = rgb(P["fibre"] if k % 3 else P["light"])
        wet = ellipse(shape, c + u * A * 0.42 + out * B * 0.36, u, out, A * 0.2, B * 0.2) & meat
        col[wet] = rgb(P["light"])
        if wide / F > 15:                                                   # bone
            k = min(0.34, 5.6 * F / A)
            bone = ellipse(shape, c - u * A * 0.06, u, out, A * k, max(B * k * 1.25, 1.9 * F))
            col[grow(bone, 0.95 * F)] = rgb(INK)
            col[bone] = rgb(P["bone"])
            col[ellipse(shape, c - u * A * 0.06, u, out, A * k * 0.45, max(B * k * 0.5, 0.8 * F))] = rgb(P["marrow"])
    else:
        P = METAL
        col[whole] = skin * 0.8 + rgb(P["light"]) * 0.2
        hole = ellipse(shape, c, u, out, A - 1.9 * F, max(B - 1.7 * F, 1.5 * F))
        col[grow(hole, 0.7 * F) & whole] = rgb(INK)
        col[hole] = rgb(P["main"])
        yy, xx = np.nonzero(hole)
        low = (np.stack([xx, yy], 1) - c) @ out < -B * 0.1
        col[yy[low], xx[low]] = rgb(P["dark"])
        n = 2 + int(wide / F / 16)
        cables(col, al, [c + u * A * q + out * B * r.uniform(-0.25, 0.25) for q in np.linspace(-0.62, 0.62, n)], u, out,
               min(wide * 0.42, 15 * F), (2.5 if wide / F > 26 else 1.9) * F, seed)


def cables(col, al, roots, u, out, longest, w, seed):
    """Torn cables that stick out of a cut."""
    r = np.random.default_rng(seed + 99)
    P, shape = METAL, al.shape
    for k, p in enumerate(roots):
        s = 2 * k / max(1, len(roots) - 1) - 1
        way = out + u * (s * 0.45 + r.uniform(-0.35, 0.35))
        way /= np.linalg.norm(way)
        bow = np.array([-way[1], way[0]]) * r.uniform(-0.3, 0.3)
        l = r.uniform(0.55, 1.05) * longest
        pts = [p + way * l * q + bow * l * math.sin(q * 3) for q in np.linspace(0, 1, 12)]
        ink_, fill = stroke(shape, pts, w + 1.9 * F), stroke(shape, pts, w)
        col[ink_] = rgb(INK); al[ink_] = True
        col[fill] = rgb(P["wires"][(seed + k) % len(P["wires"])])
        col[ellipse(shape, pts[-1], u, out, w * 0.5, w * 0.5)] = rgb("e6dfcf" if k % 2 else "b8bec4")


def rupture(col, al, piece, line, out, depth, seed):
    """A broken shell: its thickness along the edge, and the dark inside of its far wall behind it."""
    shape = al.shape
    line = np.asarray(line, np.float64)
    a, b = line[0], line[-1]
    u = (b - a) / np.linalg.norm(b - a)
    t = np.clip(((line - a) @ u) / np.linalg.norm(b - a), 0, 1)
    r = np.random.default_rng(seed)
    far = a + np.outer(t, b - a) + np.outer(np.sin(t * math.pi) ** 0.6 * depth * F * (1 + 0.25 * r.uniform(-1, 1, len(t))), out)
    wall = poly(np.zeros(shape, np.uint8), np.vstack([line, far[::-1]])) & ~piece
    ring = grow(wall, LINE * F * 0.5) & ~piece
    col[ring] = rgb(INK); al[ring] = True
    col[wall] = rgb(METAL["main"])
    deep = poly(np.zeros(shape, np.uint8), np.vstack([line, (line + (far - line) * 0.45)[::-1]])) & wall
    col[deep] = rgb(METAL["dark"])
    for q in (0.3, 0.7):                                                    # ribs
        k = int(q * (len(line) - 1))
        col[stroke(shape, [line[k], far[k]], 1.6 * F) & wall] = rgb(METAL["ring"])
    rim = stroke(shape, line, 8.5 * F) & piece
    px = col[grow(rim, 6 * F) & piece & ~rim]
    px = px[px @ np.array([0.3, 0.59, 0.11], np.float32) > 60]
    tone = np.median(px, 0) if len(px) else rgb("cfc0a6")
    col[stroke(shape, line, 11 * F) & piece] = rgb(INK)
    col[rim] = tone * 0.72
    col[stroke(shape, line, LINE * F * 0.9) & (piece | wall)] = rgb(INK)
    roots = [line[int(q * (len(line) - 1))] + out * depth * F * 0.35 for q in (0.22, 0.42, 0.6, 0.8)]
    cables(col, al, roots, u, out, depth * F * 1.15, 2.4 * F, seed)


def cut_out(who, name, spec, poses, k):
    im = cv2.imread(f"{ROOT}/art/paintover/{who}/{spec['from']}.png", cv2.IMREAD_UNCHANGED)
    if im is None:
        raise SystemExit(f"{name}: there is no drawing {spec['from']}")
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA)
    lines = [np.array(c[:4], np.float64) for c in spec.get("cuts", [])]
    pad = 40
    im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_CONSTANT)
    # colour under transparent pixels, so no pale rim appears when the drawing is made larger
    al = im[..., 3].astype(np.float32) / 255
    blur = cv2.blur(np.dstack([im[..., :3].astype(np.float32) * al[..., None], al]), (5, 5))
    col = np.where(al[..., None] > 0.02, im[..., :3], blur[..., :3] / np.maximum(blur[..., 3:], 1e-4)).astype(np.float32)
    big = lambda a, how: cv2.resize(a, None, fx=F, fy=F, interpolation=how)
    solid = big(al, cv2.INTER_LINEAR) > 0.5
    col = np.clip(big(col, cv2.INTER_CUBIC), 0, 255)
    to = lambda p: (np.asarray(p, np.float64) + pad) * F
    shape = solid.shape
    inside = poly(np.zeros(shape, np.uint8), [to(p) for p in spec["in"]])
    beyond = solid & ~inside
    for f in spec.get("fills", []):
        beyond &= ~poly(np.zeros(shape, np.uint8), [to(p) for p in (soft(f["shape"]) if f.get("soft") else f["shape"])])
    seed = tuple(int(v) for v in to(spec["at"]))
    piece = flood(solid & inside, seed, np.zeros(shape, bool))
    thin = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * F + 3, 2 * F + 3))   # slivers of a neighbour's ink line fall away
    piece = flood(cv2.morphologyEx(piece.astype(np.uint8), cv2.MORPH_OPEN, thin) > 0, seed, np.zeros(shape, bool))
    # the ink line is drawn again where the piece was parted from its neighbours
    col[grow(beyond, LINE * F * 0.62) & piece] = rgb(INK)
    for f in spec.get("fills", []):                                          # a shape painted by hand: the hair under a hat
        m = poly(np.zeros(shape, np.uint8), [to(p) for p in (soft(f["shape"]) if f.get("soft") else f["shape"])])
        ring = grow(m, LINE * F * 0.5) & ~m & (~piece if not f.get("rim") else True)
        col[ring] = rgb(INK); col[m if f.get("over") else m & ~piece] = rgb(f["colour"])
        piece |= ring | m
    for l in spec.get("lines", []):
        col[stroke(shape, [to(p) for p in l], 1.9 * F) & piece] = rgb(INK)
    out_al = piece.copy()
    kind = spec.get("stuff", "flesh")
    middle = np.array(np.nonzero(piece)[::-1]).mean(1)
    ends, bleeds = [], []
    for n, l in enumerate(lines):
        a, b = to(l[:2]), to(l[2:4])
        steps = int(np.linalg.norm(b - a))
        at = np.round(np.linspace(a, b, steps)).astype(int)
        on = grow(piece, 1.2 * F)[at[:, 1], at[:, 0]]
        w = 14 * F                                                           # small gaps do not break the line
        on = cv2.morphologyEx(np.pad(on.astype(np.uint8), 2 * w)[None], cv2.MORPH_CLOSE, np.ones((1, w), np.uint8))[0][2 * w:-2 * w] > 0
        run, best, start = 0, (0, 0), 0                                      # the longest stretch that touches the piece
        for q, v in enumerate(np.append(on, False)):
            if v:
                run += 1
            else:
                if run > best[1] - best[0]:
                    best = (q - run, q)
                run = 0
        if best[1] - best[0] < 3 * F:
            print(f"  {name}: cut {n} does not touch the piece")
            continue
        P, Q = at[best[0]].astype(np.float64), at[best[1] - 1].astype(np.float64)
        u = (Q - P) / np.linalg.norm(Q - P)
        nrm = np.array([-u[1], u[0]])
        if (middle - (P + Q) / 2) @ nrm > 0:
            nrm = -nrm
        c = spec["cuts"][n]
        flip = len(c) > 5 and c[5] < 0                                       # the piece's middle lies beyond its own cut
        if flip:
            nrm = -nrm
        ends.append((P, Q, nrm, c[4] if len(c) > 4 else 0.36, k * 31 + n * 7 + 5))
    for n, b in enumerate(spec.get("breaks", [])):
        l = [to(p) for p in b]
        v = l[-1] - l[0]
        nrm = np.array([-v[1], v[0]]) / np.linalg.norm(v)
        if (middle - (l[0] + l[-1]) / 2) @ nrm > 0:
            nrm = -nrm
        rupture(col, out_al, piece, l, nrm, 13, k * 17 + n)
        bleeds.append([(l[0] + l[-1]) / 2 / F, nrm, np.linalg.norm(v) / F])
    if kind != "thing":
        for P, Q, nrm, depth, seed in ends:
            soak(col, piece, P, Q, -nrm, FLESH if kind == "flesh" else METAL, seed)
        for P, Q, nrm, depth, seed in ends:
            face(col, out_al, piece, P, Q, nrm, depth, kind, seed)
            bleeds.append([(P + Q) / 2 / F, nrm, np.linalg.norm(Q - P) / F])
    # down to the size of the drawings
    a = out_al.astype(np.float32)
    small_a = cv2.resize(a, None, fx=1 / F, fy=1 / F, interpolation=cv2.INTER_AREA)
    prem = cv2.resize(col * a[..., None], None, fx=1 / F, fy=1 / F, interpolation=cv2.INTER_AREA)
    small = prem / np.maximum(small_a[..., None], 1e-4)
    spread = cv2.blur(np.dstack([prem, small_a]), (5, 5))
    small = np.where(small_a[..., None] > 0.004, small, spread[..., :3] / np.maximum(spread[..., 3:], 1e-4))
    ys, xs = np.nonzero(small_a > 1 / 255)
    x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    crop = np.clip(np.dstack([small, small_a * 255]), 0, 255)[y0:y1, x0:x1]
    crop = (crop + 0.5).astype(np.uint8)
    # numbers for the game: everything in cells, measured from the middle of the piece
    clip, i = spec["from"].rsplit("_", 1)
    pose = poses.get(clip) or poses["idle"]                                  # pieces that were drawn for this alone are as large as every other clip
    win, px = pose["window"], pose["px"]
    yy, xx = np.nonzero(small_a > 0.5)
    mid = np.array([xx.mean(), yy.mean()]) + 0.5
    cell = lambda p: (np.asarray(p, np.float64) - mid) / px
    pts = np.stack([xx, yy], 1).astype(np.int32)
    hull = cv2.convexHull(pts).reshape(-1, 2) + 0.5
    hull = cv2.approxPolyDP(hull.astype(np.float32).reshape(-1, 1, 2), 1.6, True).reshape(-1, 2)
    d = dict(name=name, size=crop.shape[1::-1], off=[round(float(v), 3) for v in cell([x0, y0])], hull=[[round(float(v), 3) for v in cell(p)] for p in hull])
    feet = np.array([-win[0] * px + pad, win[3] * px + pad])
    d["at"] = [round(float(v), 3) for v in (mid - feet) / px]                # its middle, seen from the character's feet
    if spec.get("on"):
        J = pose["anchors"][int(i)]["joints"]
        A, B = [np.array([(J[j][0] - win[0]) * px, (win[3] - J[j][1]) * px]) + pad for j in spec["on"]]
        way = math.atan2(B[1] - A[1], B[0] - A[0])
        d["on"], d["way"], d["from"] = spec["on"], round(way, 4), [round(float(v), 3) for v in cell(A)]
    d["bleeds"] = [[round(float(v), 3) for v in cell(p)] + [round(float(n[0]), 3), round(float(n[1]), 3), round(float(w) / px, 3)] for p, n, w in bleeds]
    d["area"] = round(len(xx) / px / px, 3)
    d["stuff"] = kind
    if spec.get("round"):
        d["round"] = round(math.sqrt(len(xx) / math.pi) / px if spec["round"] is True else spec["round"], 3)
    # the ways it can lie: an edge of its outline under its middle
    rest = []
    h = np.array(d["hull"])
    if cv2.contourArea(h.astype(np.float32), True) < 0:
        h = h[::-1]
    for a_, b_ in zip(h, np.roll(h, -1, 0)):
        e = b_ - a_
        l = np.linalg.norm(e)
        if l < 0.02:
            continue
        t = -(a_ @ e) / (l * l)
        if 0.12 < t < 0.88:
            down = np.array([-a_ @ np.array([e[1], -e[0]]) / l, 0])[0]
            nrm = np.array([e[1], -e[0]]) / l
            if a_ @ nrm < 0:
                nrm = -nrm
            rest.append([round(math.pi / 2 - math.atan2(nrm[1], nrm[0]), 3), round(float(abs(a_ @ nrm)), 3), round(float(l * min(t, 1 - t)), 3)])
    d["rest"] = [r[:2] for r in sorted(rest, key=lambda r: -r[2] / max(r[1], 0.02))[:6]] or [[0.0, round(float(max(p[1] for p in d["hull"])), 3)]]
    return crop, d


def pack(ims, wide):
    order = sorted(range(len(ims)), key=lambda k: -ims[k].shape[0])
    x = y = shelf = 0
    spots = {}
    for k in order:
        h, w = ims[k].shape[:2]
        if x + w + 4 > wide:
            x, y, shelf = 0, y + shelf, 0
        spots[k] = (x, y)
        x += w + 4
        shelf = max(shelf, h + 4)
    page = np.zeros(((y + shelf + 3) // 4 * 4, wide, 4), np.uint8)
    for k, (x, y) in spots.items():
        h, w = ims[k].shape[:2]
        page[y:y + h, x:x + w] = ims[k]
    return page, spots


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("who"); ap.add_argument("--look"); ap.add_argument("--only")
    a = ap.parse_args()
    spec = json.load(open(f"{ROOT}/art/chunks/{a.who}.json"))
    poses = json.load(open(f"{ROOT}/art/paintover/{a.who}/poses.json"))
    pieces = {k: v for k, v in spec["pieces"].items() if not a.only or k in a.only.split(",")}
    done = [cut_out(a.who, n, dict(dict(stuff=spec["stuff"]), **p), poses, k) for k, (n, p) in enumerate(pieces.items())]
    if a.look:
        z, gap = 3, 14
        W = 1900
        x = y = gap; row = 0; place = []
        for im, d in done:
            h, w = im.shape[0] * z, im.shape[1] * z
            if x + w + gap > W:
                x, y, row = gap, y + row + gap + 14, 0
            place.append((x, y)); x += w + gap; row = max(row, h)
        sheet = np.zeros((y + row + gap + 16, W, 3), np.uint8); sheet[:] = (200, 208, 196)
        for (im, d), (x, y) in zip(done, place):
            q = cv2.resize(im, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC).astype(np.float32)
            t = q[..., 3:] / 255
            s = sheet[y:y + q.shape[0], x:x + q.shape[1]]
            s[:] = s * (1 - t) + q[..., :3] * t
            cv2.putText(sheet, d["name"], (x, y + q.shape[0] + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (20, 20, 20), 1, cv2.LINE_AA)
        cv2.imwrite(a.look, cv2.cvtColor(sheet, cv2.COLOR_RGB2BGR))
    if a.only:
        return
    page, spots = pack([im for im, _ in done], 512 if sum(i.shape[0] * i.shape[1] for i, _ in done) < 200000 else 1024)
    out = f"{ROOT}/game/art/{a.who}"
    f = f"{out}/{a.who}_chunks.png"
    new = cv2.cvtColor(page, cv2.COLOR_RGBA2BGRA)
    old = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    if old is None or old.shape != new.shape or (old != new).any():
        cv2.imwrite(f, new, [cv2.IMWRITE_PNG_COMPRESSION, 9])
    rows = []
    for k, (im, d) in enumerate(done):
        w, h = d.pop("size")
        rows.append(dict(d, r=[*spots[k], int(w), int(h)]))
    with open(f"{out}/{a.who}_chunks.json", "w") as g:
        g.write('{"px": %d, "stuff": "%s", "pieces": [\n' % (next(iter(poses.values()))["px"], spec["stuff"]) + ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows) + "\n]}\n")
    print(a.who, len(done), "pieces,", page.shape[1], "x", page.shape[0])
    godot.refresh(out)


if __name__ == "__main__":
    main()
