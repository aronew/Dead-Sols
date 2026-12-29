"""Puts finished drawings back on the animation they were drawn from.

  python3 art/redraw/fit.py hero run finished.png        finished.png was drawn over build/redraw/hero/run.png

For every pose: cuts the drawing out, lines it up with the 3D pose, turns it into clean flat colours, adds the parts the game
draws exactly (the blade), and saves it as art/paintover/<who>/<clip>_<nn>.png. art/ink/pack.py takes it from there.
"""
import argparse
import importlib
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [f"{ROOT}/art/ink", f"{ROOT}/art/weapons"]
import arm  # noqa: E402
import ink  # noqa: E402
from layout import LINE, meta as clip_meta, poses, spec_of, upright  # noqa: E402

FINE = 4                                               # work this many times finer than the finished sprite
CAMERA = 60.0                                          # how far the camera of the renders stands from the character


def rgb(h):
    return np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def lab(im):
    return cv2.cvtColor(im.astype(np.float32), cv2.COLOR_RGB2Lab)


def disc(r):
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


last = {}


def passes(path):
    """The renders of a pose are asked for twice."""
    if path not in last:
        last.clear()
        last[path] = ink.read_passes(path)
    return last[path]


def model_parts(who, clip, i):
    """Which material is where in the 3D pose, from its flat colours."""
    f = f"{ROOT}/build/raw/{who}/{clip}_{i:02d}"
    return passes(f + ".body.exr" if os.path.exists(f + ".body.exr") else f + ".exr")


def fine_lines(L, figure, dark):
    """Lines so thin that their colour is only half way to ink, such as the crease of an elbow: the darkest pixel across them, made as thick as a line is."""
    l = cv2.GaussianBlur(L[..., 0], (0, 0), 0.7)
    deep = cv2.morphologyEx(l, cv2.MORPH_CLOSE, disc(4)) - l
    valley = np.zeros(l.shape, bool)
    for dy, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
        a, b = np.roll(l, (dy, dx), (0, 1)), np.roll(l, (-dy, -dx), (0, 1))
        far = np.roll(l, (4 * dy, 4 * dx), (0, 1)), np.roll(l, (-4 * dy, -4 * dx), (0, 1))
        valley |= (l <= a) & (l <= b) & (np.minimum(*far) - l > dark)
    valley &= figure & (deep > dark)
    n, comp, stat, _ = cv2.connectedComponentsWithStats(valley.astype(np.uint8), connectivity=8)
    long_ = np.maximum(stat[:, 2], stat[:, 3]) > 9
    long_[0] = False
    return cv2.dilate(long_[comp].astype(np.uint8), np.ones((2, 2), np.uint8)) > 0


def label(cell, spec, zones, head=None):
    """Every pixel gets the number of its colour. 0 ground, 1 ink, 2... the rows of the character's colour file."""
    L = lab(cell)
    ground = np.median(np.concatenate([L[:12].reshape(-1, 3), L[-12:].reshape(-1, 3)]), 0)
    rows = list(spec["colours"].values())
    far = np.linalg.norm(L - ground, axis=2)
    figure = far > 11
    figure = cv2.morphologyEx(figure.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, comp, stat, _ = cv2.connectedComponentsWithStats(figure, connectivity=8)
    keep = np.zeros(n, bool)
    big = stat[1:, 4].max()
    keep[1:] = stat[1:, 4] > max(150, big * 0.004)
    figure = keep[comp]
    # Where a pale fill meets a black line the mixture can have the very colour of the ground: gaps without any width are no gaps.
    gaps = (~figure).astype(np.uint8)
    n, comp = cv2.connectedComponents(gaps, connectivity=4)
    wide = np.zeros(n, bool)
    wide[np.unique(comp[cv2.erode(gaps, disc(3)) > 0])] = True
    figure |= (gaps > 0) & ~wide[comp]
    if spec.get("whole"):                                  # nothing to look through: a grey as pale as the ground is still the figure
        n, comp = cv2.connectedComponents((~figure).astype(np.uint8), connectivity=4)
        outside = np.unique(np.concatenate([comp[0], comp[-1], comp[:, 0], comp[:, -1]]))
        figure |= ~np.isin(comp, outside)
    cost = [np.where(figure, 1e6, 0).astype(np.float32)]
    inkc = lab(rgb(spec["ink"][0])[None, None])[0, 0]
    d = L - inkc
    cost.append(np.sqrt(d[..., 0] ** 2 + (d[..., 1] ** 2 + d[..., 2] ** 2) * 0.35))
    pull = spec.get("pull", 5)                              # how much it counts whose place on the model it is, where two colours are nearly alike
    # z: 0 on the part itself, 1 as far from it as the colour may go. Up to 3 it still beats black ink, where nothing else fits:
    # the fingers of an open hand reach further than the fist of the 3D model.
    for (seen, _, _, _), z in zip(rows, zones):
        d = L - lab(rgb(seen)[None, None])[0, 0]
        d = np.sqrt(d[..., 0] ** 2 + (d[..., 1] ** 2 + d[..., 2] ** 2) * 2.0)
        cost.append(np.where(z < 1, d + pull * z, np.where(z < 3, d + pull + 9 * (z - 1), 1e5)).astype(np.float32))
    cost = np.stack(cost)
    cost[1:, ~figure] = 1e6
    lb = cost.argmin(0).astype(np.uint8)
    line = fine_lines(L, figure, spec["hairline"]) if "hairline" in spec else None
    if line is not None:
        lb[line] = 1
    if "eye" in spec and head is not None:                 # the white of an eye: pale, without any colour, and only in the middle of the face
        k = 2 + list(spec["colours"]).index("white")
        yy, xx = np.ogrid[:L.shape[0], :L.shape[1]]
        eye = figure & (L[..., 0] > spec["eye"][0]) & (np.abs(L[..., 1]) + np.abs(L[..., 2]) < spec["eye"][1]) & (np.hypot(xx - head[0], yy - head[1]) < head[2])
        lb[lb == k] = 1 if line is not None else 0
        lb[eye] = k
    # A sliver of colour along an ink line is only the soft edge of the line: give it to its neighbours.
    sure = lb <= 1
    for k in range(2, len(cost)):
        m = (lb == k).astype(np.uint8)
        fine = list(spec["colours"])[k - 2] in spec["fine"]          # small things such as an eye keep their small shapes
        thin = spec.get("sliver", {}).get(list(spec["colours"])[k - 2], 2)
        sure |= (cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8) if fine else disc(thin)) > 0)
    sure &= ~((lb == 0) & figure)
    _, near = cv2.distanceTransformWithLabels((~sure).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(near.max() + 1, np.uint8)
    table[near[sure]] = lb[sure]
    was, lb = lb, table[near]
    if "sliver" in spec:                                   # and between a line and a fill the middle of the way from one tone to the other decides, not the nearest place
        slip = ~sure & (was > 1)
        fill = sure & (lb > 1)
        off, near = cv2.distanceTransformWithLabels((~fill).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        slip &= off < cv2.distanceTransform((lb != 0).astype(np.uint8), cv2.DIST_L2, 5)          # the outer side of the outline is no fill
        table = np.zeros(near.max() + 1, np.uint8)
        table[near[fill]] = lb[fill]
        to = table[near]
        light = np.array([0, inkc[0]] + [lab(rgb(r[0])[None, None])[0, 0, 0] for r in rows])
        lb[slip] = np.where(L[..., 0] < (light[1] + light[to]) / 2, 1, to)[slip]
    if "vote" in spec:                                     # colours so alike that one surface comes out in patches of two: each surface, as its ink lines
        own = [2 + list(spec["colours"]).index(c) for c in spec["vote"]]         # and shadows bound it, takes the one that fits it best as a whole
        m = np.isin(lb, own)
        core = cv2.erode(m.astype(np.uint8), disc(3))
        n, comp, stat, _ = cv2.connectedComponentsWithStats(core, connectivity=4)
        size = np.maximum(np.bincount(comp.ravel(), minlength=n), 1)
        best = np.argmin([np.bincount(comp.ravel(), weights=np.minimum(cost[k], 60).ravel(), minlength=n) / size for k in own], 0)
        best = np.array(own, np.uint8)[best]
        seed = (core > 0) & (stat[comp, 4] > 60)
        _, near = cv2.distanceTransformWithLabels((~seed).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        table = np.zeros(near.max() + 1, np.uint8)
        table[near[seed]] = best[comp[seed]]
        lb[m] = table[near[m]]
    return lb


def wipe(lb, part, own):
    """A part without any markings, such as the face of a shield: islands of other colours on it are slips and are painted over."""
    other = (~np.isin(lb, own)).astype(np.uint8)
    n, comp, stat, _ = cv2.connectedComponentsWithStats(other, connectivity=8)
    inside = np.bincount(comp[(other > 0) & part], minlength=n)
    slip = inside > 0.97 * stat[:, 4]
    slip[0] = False
    bad = slip[comp]
    if bad.any():
        _, near = cv2.distanceTransformWithLabels(bad.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        table = np.zeros(near.max() + 1, np.uint8)
        table[near[~bad]] = lb[~bad]
        lb = table[near]
    return lb


def calm(lb, part, shade, lit):
    """A big plain face, such as a shield, that is shaded in one drawing and not in the next would flicker: it stays lit in all."""
    n, comp, stat, _ = cv2.connectedComponentsWithStats((lb == shade).astype(np.uint8), connectivity=8)
    on = np.bincount(comp[part & (lb == shade)], minlength=n) > 0.5 * stat[:, 4]
    on[0] = False
    lb[on[comp]] = lit
    return lb


def patches(lb, rows, on, big):
    """Small islands of the colours `rows` that lie wholly within the colours `on` are slips of the image model: they and their outline go."""
    n, comp, stat, _ = cv2.connectedComponentsWithStats(np.isin(lb, rows).astype(np.uint8), connectivity=8)
    for k in np.nonzero(stat[:, 4] < big)[0]:
        if k == 0 or stat[k, 4] < 12:
            continue
        x, y, w, h = stat[k, :4]
        r = 14
        s = (slice(max(y - r, 0), y + h + r), slice(max(x - r, 0), x + w + r))
        own, here = (comp[s] == k).astype(np.uint8), lb[s]
        ring = (cv2.dilate(own, disc(10)) > 0) & (own == 0)
        others = ring & (here != 1)
        if others.sum() < 0.12 * ring.sum() or np.isin(here[others], on).mean() < 0.86:
            continue
        hole = (own > 0) | ring & (here == 1) & (cv2.dilate(own, disc(7)) > 0)
        good = np.isin(here, on)
        _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        to = np.zeros(near.max() + 1, np.uint8)
        to[near[good]] = here[good]
        here[hole] = to[near[hole]]
    return lb


def mend(out, spec, name, px):
    """Slips of the image model. "specks": islands of a colour smaller than so many finished pixels take the colour around them. "mends", for one drawing:
    [colours or *, colour, points of an outline in finished pixels]; the colour "ink" is the line, "none" is nothing."""
    number = {"none": 0, "ink": 1} | {c: 2 + j for j, c in enumerate(spec["colours"])}
    every = [n for c, n in number.items()]
    if "touch" in spec:                                    # what only this character needs, in every drawing, laid over the kept labels
        out = importlib.import_module(spec["touch"]).touch(out, name, px * FINE, list(spec["colours"]))
    for was, to, points in spec.get("mends", {}).get(name, []):
        m = np.zeros(out.shape, np.uint8)
        cv2.fillPoly(m, [np.round(np.array(points, np.float64) * FINE * 16).astype(np.int32)], 1, shift=4)
        out[(m > 0) & np.isin(out, every if was == "*" else [number[c] for c in ([was] if isinstance(was, str) else was)])] = number[to]
    if "specks" in spec:
        bad = np.zeros(out.shape, bool)
        for k in np.unique(out[out > 1]):
            if list(spec["colours"])[k - 2] in ("white", "amber"):
                continue
            n, comp, stat, _ = cv2.connectedComponentsWithStats((out == k).astype(np.uint8), connectivity=4)
            small = stat[:, 4] < spec["specks"].get(list(spec["colours"])[k - 2], spec["specks"]["*"]) * FINE * FINE
            small[0] = False
            bad |= small[comp]
        good = ~bad & (out > 1)
        _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        to = np.zeros(near.max() + 1, np.uint8)
        to[near[good]] = out[good]
        out[bad] = to[near[bad]]
    return out


def line_up(drawn, model, hold=None):
    """Scale and shift that lay the drawing on the pose: a search for the largest overlap. Both are masks of one size.
    hold: the scale, where it is known ("scale" in the character's file), so that she is equally tall in all drawings."""
    k = 0.25
    a = cv2.resize(drawn.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    b = cv2.resize(model.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    h, w = a.shape
    best = (-1, 1.0, 0.0, 0.0)

    def score(s, x, y):
        M = np.float32([[s, 0, x + (1 - s) * w / 2], [0, s, y + (1 - s) * h / 2]])
        c = cv2.warpAffine(a, M, (w, h))
        return float(np.minimum(c, b).sum() / np.maximum(c, b).sum())
    step, sstep, at = 4.0, 0.0 if hold else 0.02, (hold or 1.0, 0.0, 0.0)
    best = score(*at)
    while step > 0.2:
        moved = False
        for ds, dx, dy in ((0, step, 0), (0, -step, 0), (0, 0, step), (0, 0, -step), (sstep, 0, 0), (-sstep, 0, 0)):
            t = (min(1.06, max(0.94, at[0] + ds)), at[1] + dx, at[2] + dy)
            q = score(*t)
            if q > best + 1e-5:
                best, at, moved = q, t, True
        if not moved:
            step, sstep = step / 2, sstep / 2
    return at[0], at[1] / k, at[2] / k, best


def holding(out, spec, a, body, win, px):
    """A hand that holds one of the exact parts: the drawn fingers lie on it with their own outline, not those of the 3D model. "holds": part: which one, hand:
    where its middle is (beside, along) from the wrist to that part's middle, round: how far around it to look, in cells, rows: the colours of the hand.
    Where something else is in front of the part, the drawn edge of that counts as well, up to `edge` cells from the 3D one.
    More than one hand: a list of them, and for each also wrist: its joint, model: its material on the 3D model, to: the point that lies in it, where that is not
    called like the part, and far: further than that from the wrist it does not hold it in this pose.
    -> where the 3D hand is, where the drawn one is, where anything is drawn, that distance"""
    if isinstance(spec["holds"], list):
        got = [holding(out, {**spec, "holds": h}, a, body, win, px) for h in spec["holds"]
               if np.hypot(*(np.array(a[h["to"]], np.float64) - a["joints"][h["wrist"]])[:2]) < h["far"]]
        return (sum(g[0] for g in got).clip(0, 1), sum(g[1] for g in got).clip(0, 1), *got[0][2:]) if got else None
    h, k = spec["holds"], px * FINE
    w, to = np.array(a["joints"][h.get("wrist", "wristN")], np.float64)[:2], np.array(a[h.get("to", h["part"])], np.float64)[:2]
    d = (to - w) / max(np.linalg.norm(to - w), 1e-6)
    c = w + d * h["hand"][1] + np.array([-d[1], d[0]]) * h["hand"][0]
    near = np.zeros(out.shape, np.uint8)
    cv2.circle(near, (round((c[0] - win[0]) * k), round((win[3] - c[1]) * k)), round(h["round"] * k), 1, -1)
    flat = (ink.to_srgb(body["flat"]) * 255 + 0.5).astype(np.int32)
    model = (body["A"] > 0.5) & (np.abs(flat - np.array(spec["model"][h.get("model", "handN")])).sum(-1) < 7)
    model = cv2.resize(cv2.dilate(model.astype(np.uint8), np.ones((5, 5), np.uint8)), out.shape[::-1], interpolation=cv2.INTER_NEAREST) & near
    rows = [2 + list(spec["colours"]).index(q) for q in h["rows"]]
    drawn = np.isin(out, rows).astype(np.uint8) & near
    n, comp, stat, _ = cv2.connectedComponentsWithStats(cv2.morphologyEx(drawn, cv2.MORPH_CLOSE, disc(round(LINE * k * 0.8))), connectivity=8)
    on = np.bincount(comp[model > 0], minlength=n) > 0.3 * stat[:, 4]       # the hand itself, not something behind it that has its colour
    on[0] = False
    drawn = (cv2.dilate(on[comp].astype(np.uint8), disc(round(LINE * k * 1.1))) | model) & (out > 0).astype(np.uint8)
    return model, drawn, out > 0, round(h.get("edge", 0.035) * k)


def draw_exact(under, parts, spec, win, px, body, raw, low=None, front=False, held=None):
    """Draws a blade and the like exactly, from its corners: flat colour, one even ink line. It is hidden only where the body is
    clearly in front of it, so a blade held along a thick trouser leg stays whole."""
    k = px * FINE
    fh, fw = under.shape[0] * FINE, under.shape[1] * FINE
    away = np.where(body["A"] > 0.5, body["Z"] - CAMERA, 1e3).astype(np.float32)
    away = cv2.erode(away, np.ones((3, 3), np.uint8))
    away = cv2.resize(away, (fw, fh), interpolation=cv2.INTER_NEAREST)
    for name, part in parts.items():
        look = spec["exact"][name]
        q = np.array(part["points"], np.float64)
        flat = np.stack([(q[:, 0] - win[0]) * k, (win[3] - q[:, 1]) * k], 1)
        shape = np.zeros((fh, fw), np.uint8)
        for f in part["faces"]:
            cv2.fillPoly(shape, [np.round(flat[f] * 16).astype(np.int32)], 1, shift=4)
        if low is not None:
            shape[round((win[3] - low) * k):] = 0            # it stands in the ground
        A = np.column_stack([flat, np.ones(len(flat))])
        plane = np.linalg.lstsq(A, q[:, 2], rcond=1e-3)[0]   # how deep it is, everywhere
        yy, xx = np.nonzero(cv2.dilate(shape, disc(round(look["line"] * FINE))))
        seen = np.zeros_like(shape)
        seen[yy, xx] = (plane[0] * xx + plane[1] * yy + plane[2]) < away[yy, xx] + (9 if front else look["over"])
        if held is not None:
            hand, drawn, any_, r = held
            back = (cv2.dilate(shape, disc(round(look["line"] * FINE) + r)) > 0) & (hand == 0)
            yy, xx = np.nonzero(back)
            over_ = np.zeros_like(shape)
            over_[yy, xx] = (plane[0] * xx + plane[1] * yy + plane[2]) >= away[yy, xx] + look["over"]
            over_ = cv2.morphologyEx(over_, cv2.MORPH_OPEN, disc(FINE))
            seam = (cv2.dilate(over_, disc(r)) > 0) & (cv2.erode(over_, disc(r)) == 0) & (cv2.dilate(drawn, disc(r)) == 0)
            seen = np.where(seam, ~any_, seen)
            seen = np.where(drawn > 0, 0, np.where(hand > 0, 1, seen)).astype(np.uint8)
        seen = cv2.morphologyEx(seen, cv2.MORPH_OPEN, disc(FINE))
        line = cv2.dilate(shape, disc(round(look["line"] * FINE))) & seen
        fill = shape & seen
        if held is not None and name in [h["part"] for h in (spec["holds"] if isinstance(spec["holds"], list) else [spec["holds"]])]:       # what is in front of it gets its edge, also where only more of the same cloth was behind
            line |= cv2.dilate(fill, disc(round(LINE * k * 0.9))) & shape & (seen == 0) & (drawn == 0)
        rgb_ = np.zeros((fh, fw, 3), np.float32)
        rgb_[...] = rgb(spec["ink"][1])
        rgb_[fill > 0] = rgb(look["colour"])
        if "side" in look:                                   # a second tone along one edge: the ground edge of a blade, a side face
            edge = np.zeros_like(shape)
            cv2.polylines(edge, [np.round(flat[look["side"]["along"]] * 16).astype(np.int32)], False, 1, 1, shift=4)
            near = cv2.distanceTransform(1 - edge, cv2.DIST_L2, 5) < look["side"]["wide"] * k
            rgb_[(fill > 0) & near] = rgb(look["side"]["colour"])
        top = ink.down(rgb_, (line > 0).astype(np.float32), FINE)
        al = top[..., 3:] + under[..., 3:] * (1 - top[..., 3:])
        col = (top[..., :3] * top[..., 3:] + under[..., :3] * under[..., 3:] * (1 - top[..., 3:])) / np.maximum(al, 1e-5)
        under = np.dstack([col, al])
    return under


def steel_of(who, clip, i, names, look, spec, px, ss, only_behind=False):
    """The parts of the 3D model that must never change their size, such as a steel arm, inked just as they are: a picture, and where it counts."""
    p = ink.read_passes(f"{ROOT}/build/raw/{who}/{clip}_{i:02d}.exr")
    solid = p["A"] > 0.5
    flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int32)
    linear = lambda h: np.where(rgb(h) <= 0.04045, rgb(h) / 12.92, ((rgb(h) + 0.055) / 1.055) ** 2.4)
    mine = np.zeros(solid.shape, bool)
    f, sh = p["flat"].copy(), p["shade"].copy()
    for part, (lit, dark) in look["parts"].items():        # the names of parts may end in *
        for n in [n for n in names if n == part or part.endswith("*") and n.startswith(part[:-1])]:
            m = solid & (np.abs(flat - np.array(names[n])).sum(-1) < look.get("near", 7))      # less than 7 where another part has almost its colour
            mine |= m
            f[m], sh[m] = linear(lit), linear(dark)
    p["flat"], p["shade"] = f, sh
    half = LINE * px / 2
    head = solid & np.any([np.abs(flat - np.array(names[n])).sum(-1) < 7 for n in names if n in ("nose", "ear")], axis=0) if "yields" in look else None
    behind = np.zeros(solid.shape, bool)                   # what of it is further away than her head: there a finished drawing of head and arms wins
    if head is not None and head.any():
        behind = mine & (p["Z"] > np.median(p["Z"][head]) + 0.02) & ~np.any([np.abs(flat - np.array(names[n])).sum(-1) < 7 for n in names if n.startswith("bar") or n == "rust"], axis=0)
        behind = cv2.dilate(behind.astype(np.uint8), disc(round(half * ss) + 1)) > 0
    if only_behind:
        return behind
    pic = ink.ink(p, ss, ink_rgb=tuple(rgb(spec["ink"][1]) * 255), w_out=half, w_form=half * 0.8, w_crease=half * 0.5, color_lines=0, noise=0)
    # Its outline lies half outside. That half counts too, except on a thing that is in front of it.
    r = round(half * ss)
    z = np.where(mine, p["Z"], 1e3).astype(np.float32)
    counts = mine | (cv2.dilate(mine.astype(np.uint8), disc(r)) > 0) & (~solid | (p["Z"] > cv2.erode(z, disc(r)) - 0.01))
    beside = cv2.dilate((solid & ~mine).astype(np.uint8), disc(round(0.035 * px * ss))) > 0       # where another part of the figure is
    return pic, counts, beside, behind


def lone_of(who, clip, i, names, look, spec, px, ss):
    """The same from a render of those parts alone (render_sprites.py: lone). They are whole there, so they are also seen wherever the drawing leaves
    them free; over the drawing they only go where the model has them nearer than the body."""
    f = f"{ROOT}/build/raw/{who}/{clip}_{i:02d}"
    p, b = ink.read_passes(f + ".lone.exr"), passes(f + ".body.exr")
    mine, body = p["A"] > 0.5, b["A"] > 0.5
    flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int32)
    linear = lambda h: np.where(rgb(h) <= 0.04045, rgb(h) / 12.92, ((rgb(h) + 0.055) / 1.055) ** 2.4)
    col, sh = p["flat"].copy(), p["shade"].copy()
    for part, (lit, dark) in look["parts"].items():
        for n in [n for n in names if n == part or part.endswith("*") and n.startswith(part[:-1])]:
            m = mine & (np.abs(flat - np.array(names[n])).sum(-1) < 7)
            col[m], sh[m] = linear(lit), linear(dark)
    p["flat"], p["shade"] = col, sh
    half = LINE * px / 2
    pic = ink.ink(p, ss, ink_rgb=tuple(rgb(spec["ink"][1]) * 255), w_out=half, w_form=half * 0.8, w_crease=half * 0.5, color_lines=0, noise=0)
    _, near = cv2.distanceTransformWithLabels((~body).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    deep = np.zeros(near.max() + 1, np.float32)
    deep[near[body]] = b["Z"][body]
    front = mine & (p["Z"] < deep[near] - 0.004)                      # beside the body: as at its nearest point
    front = cv2.morphologyEx(front.astype(np.uint8), cv2.MORPH_OPEN, disc(round(0.012 * px * ss))) > 0
    counts = front | (cv2.dilate(front.astype(np.uint8), disc(round(half * ss))) > 0) & ~mine
    beside = cv2.dilate((body & ~front).astype(np.uint8), disc(round(0.035 * px * ss))) > 0
    return pic, counts, beside, np.zeros_like(beside)


def lay_steel(out, table, pic, counts, beside, behind, look, spec, px, name=""):
    """Puts that picture over the finished drawing. Whatever the drawing shows of the same part beside it is painted over with what lies behind."""
    fh, fw = out.shape
    here = cv2.resize(counts.astype(np.uint8), (fw, fh), interpolation=cv2.INTER_NEAREST)
    drawn_there = np.zeros(out.shape, bool)
    for x0, y0, x1, y1 in look.get("as_drawn", {}).get(name, []):        # in this box, in finished pixels, the drawing stays as it is
        drawn_there[y0 * FINE:y1 * FINE, x0 * FINE:x1 * FINE] = True
    if drawn_there.any():
        here[drawn_there] = 0
        counts = cv2.resize(here, counts.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
    k = px * FINE
    rows = list(spec["colours"])
    own = [2 + rows.index(c) for c in look["rows"]]
    if behind.any():
        body = cv2.morphologyEx(np.isin(out, [2 + rows.index(c) for c in look["yields"]]).astype(np.uint8), cv2.MORPH_OPEN, disc(5))
        n, comp, stat, _ = cv2.connectedComponentsWithStats(body, connectivity=8)
        large = stat[:, 4] > 0.02 * k * k                  # a pale edge of the thing itself is no body
        large[0] = False
        body = large[comp].astype(np.uint8)
        body = (cv2.dilate(body, disc(round(LINE * k * 1.15))) > 0) & np.isin(out, [1] + [2 + rows.index(c) for c in look["yields"]]) & (cv2.resize(behind.astype(np.uint8), (fw, fh), interpolation=cv2.INTER_NEAREST) > 0)
        here[body] = 0
        n, comp, stat, _ = cv2.connectedComponentsWithStats(here, connectivity=8)      # and a mere sliver of it beside her chin looks like a beard
        far = np.bincount(comp[cv2.resize(behind.astype(np.uint8), (fw, fh), interpolation=cv2.INTER_NEAREST) > 0], minlength=n) > 0.8 * stat[:, 4]
        far &= stat[:, 4] < 0.030 * k * k
        far[0] = False
        lone_bits = far[comp]
        here[lone_bits] = 0
        out = out.copy()
        out[lone_bits & (out != 1) & ~np.isin(out, [2 + rows.index(c) for c in look["yields"]])] = 0
        counts = cv2.resize(here, counts.shape[::-1], interpolation=cv2.INTER_NEAREST) > 0
        kept = body
    else:
        kept = np.zeros(out.shape, bool)
    alike = own + [2 + rows.index(c) for c in look.get("like", [])]          # colours of the figure that its dark parts may be taken for
    ring = ~kept & ~drawn_there & (cv2.dilate(here, disc(round(look.get("clear", 0.07) * k))) > 0) & (here == 0)
    line = round(LINE * k)
    drawn = cv2.dilate((np.isin(out, own) & (ring | (here > 0))).astype(np.uint8), disc(round(line * 1.3))) > 0
    lone = ring & (cv2.resize(beside.astype(np.uint8), (fw, fh), interpolation=cv2.INTER_NEAREST) == 0)      # nothing but air here
    stays = cv2.dilate((lone & (out > 1) & ~np.isin(out, alike)).astype(np.uint8), disc(round(line * 1.1))) > 0      # but for hair and cloth that fly further
    out = np.where(lone & ~stays, 0, out).astype(np.uint8)
    slip = drawn & ring & ~(lone & ~stays)
    if slip.any():
        good = ~slip & (here == 0) & (out != 1) & ~np.isin(out, own)
        _, near = cv2.distanceTransformWithLabels((~good).astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        to = np.zeros(near.max() + 1, np.uint8)
        to[near[good]] = out[good]
        out = out.copy()
        out[slip] = to[near[slip]]
        edge = cv2.dilate((out == 0).astype(np.uint8), disc(line // 2)) & cv2.dilate((out > 1).astype(np.uint8), disc(line // 2))
        out[slip & (edge > 0)] = 1                          # the outline of what lies behind goes on
    done = ink.down(table[out], (out > 0).astype(np.float32), FINE)
    h, w = done.shape[:2]
    a = pic[:h, :w, 3:] * cv2.resize(counts.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)[..., None]
    al = a + done[..., 3:] * (1 - a)
    done = np.dstack([(pic[:h, :w, :3] * a + done[..., :3] * done[..., 3:] * (1 - a)) / np.maximum(al, 1e-5), al])
    if look.get("under"):                                  # the parts are whole (lone_of): behind the drawing they go on
        b = pic[:h, :w, 3:] * (1 - al)
        done = np.dstack([(done[..., :3] * al + pic[:h, :w, :3] * b) / np.maximum(al + b, 1e-5), al + b])
    return done


def one(job):
    who, c, cell, lay_scale, mirror, spec = job
    clip, i = c["poses"][0]
    m0 = clip_meta(who, clip)
    px, raw = m0["px"], m0["px"] * m0["ss"]
    first = m0["anchors"][i].get("pose")
    p = model_parts(who, clip, i)
    H, W = p["A"].shape
    # from the upright render to this picture's place on the sheet
    sx, sy, sw, sh = c["src"]
    ox, oy = c["at"][0] - c["cell"][0], c["at"][1] - c["cell"][1]
    ch, cw = cell.shape[:2]
    k = c["at"][2] / sw
    if mirror:
        to_cell = np.float32([[-k, 0, ox + (sx + sw) * k], [0, k, oy - sy * k]])
    else:
        to_cell = np.float32([[k, 0, ox - sx * k], [0, k, oy - sy * k]])
    square = lambda m: np.vstack([m, [0, 0, 1]])
    see = (square(to_cell) @ square(upright(m0, i)))[:2].astype(np.float32)
    q = 3                                                  # where the colours are need not be known to the pixel
    see = (square(see) @ np.diag([q, q, 1.0]))[:2].astype(np.float32)
    flat = (ink.to_srgb(p["flat"][::q, ::q]) * 255 + 0.5).astype(np.int32)
    solid = p["A"][::q, ::q] > 0.5
    H, W = solid.shape
    reach = lay_scale * raw
    zones, bald = [], np.zeros((ch, cw), bool)
    names, loose = spec["model"], spec.get("loose", ["hair"])
    for row in spec["colours"].values():
        m = np.zeros((H, W), bool)
        for part in row[2]:
            if part in names:
                m |= solid & (np.abs(flat - np.array(names[part])).sum(-1) < 7)
        m = cv2.warpAffine(m.astype(np.uint8), see, (cw, ch), flags=cv2.INTER_NEAREST) > 0
        if not set(row[2]) & set(loose):
            bald |= m
        zones.append(cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5) / (row[3] * reach))
    head = None
    if "eye" in spec and "head" in m0["anchors"][i]:
        q = m0["anchors"][i]["head"]
        q = see @ np.array([(q[0] - m0["window"][0]) * raw, (m0["window"][3] - q[1]) * raw, 1.0])
        head = q[0], q[1], 0.30 * reach
    lb = label(cell, spec, zones, head)
    for part, own in spec.get("clean", {}).items():
        m = cv2.warpAffine((solid & (np.abs(flat - np.array(names[part])).sum(-1) < 7)).astype(np.uint8), see, (cw, ch), flags=cv2.INTER_NEAREST)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, disc(round(0.2 * reach))) > 0
        own = [2 + list(spec["colours"]).index(c) for c in own]
        if len(own) > 1:                                   # lit first, then its shade
            lb = calm(lb, m, own[1], own[0])
        lb = wipe(lb, m, own)
    if "patches" in spec:
        number = {c: 2 + j for j, c in enumerate(spec["colours"])}
        q = spec["patches"]
        lb = patches(lb, [number[c] for c in q["rows"]], [number[c] for c in q["on"]], q["big"] * reach * reach)
    away = [n + 2 for n, r in enumerate(spec["colours"].values()) if set(r[2]) & set(loose)]
    drawn = (lb > 1) & ~np.isin(lb, away)
    s, dx, dy, fit = line_up(cv2.morphologyEx(drawn.astype(np.uint8), cv2.MORPH_CLOSE, disc(4)), bald, spec.get("scale"))
    B = np.linalg.inv(np.array([[s, 0, dx + (1 - s) * cw / 2], [0, s, dy + (1 - s) * ch / 2], [0, 0, 1]]))
    table = np.stack([np.zeros(3), rgb(spec["ink"][1])] + [rgb(r[1]) for r in spec["colours"].values()]).astype(np.float32)
    n = len(table)
    for clip, i in c["poses"]:
        mt = clip_meta(who, clip)
        win = mt["window"]
        # from the finished sprite, FINE times finer, to the render, upright, to the sheet, to the drawing
        q = raw / (px * FINE)
        M = (B @ square(to_cell) @ square(upright(mt, i, first)) @ np.array([[q, 0, 0], [0, q, 0], [0, 0, 1]]))[:2].astype(np.float32)
        fw, fh = round((win[2] - win[0]) * px) * FINE, round((win[3] - win[1]) * px) * FINE
        score, out = np.full((fh, fw), -1, np.float32), np.zeros((fh, fw), np.uint8)
        for j in range(n):
            m = (lb == j).astype(np.float32)
            if not m.any():
                continue
            m = cv2.GaussianBlur(m, (0, 0), 1.1)
            m = cv2.warpAffine(m, M, (fw, fh), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=1.0 if j == 0 else 0.0)
            if j == 1:
                m += 0.04                                  # thin lines win a tie
            t = m > score
            out[t], score[t] = j, m[t]
        if spec.get("bolder"):
            out[cv2.dilate((out == 1).astype(np.uint8), disc(spec["bolder"])) > 0] = 1
        if "mend" in spec:                                     # slips of the image model that only this character has
            own = importlib.import_module(spec["mend"])
            if hasattr(own, "source"):                         # it reads the drawing itself once more, finer than label() does
                own.source(cell, M, (fw, fh), clip, i, spec)
            out = own.mend(out, clip, i, mt["anchors"][i], win, px * FINE, list(spec["colours"]))
        if spec["only_body"]:
            arm.keep(f"{ROOT}/art/paintover/{who}/body", f"{clip}_{i:02d}", out, win)
            continue
        if "plates" in mt["anchors"][i]:                       # she carries a weapon that is laid in
            arm.keep(f"{ROOT}/art/paintover/{who}/body", f"{clip}_{i:02d}", out, win)
            arm.dress((who, clip, i))
            continue
        if "steel" in spec:
            kept = f"{ROOT}/build/redraw/{who}/labels/{clip}_{i:02d}.npz"      # so that art/redraw/mend.py need not do all this again
            os.makedirs(os.path.dirname(kept), exist_ok=True)
            if spec["again"] and os.path.exists(kept):         # it has been inked before: only the drawing is read anew
                z = np.load(kept)
                steel = z["pic"].astype(np.float32), z["counts"], z["beside"], z["behind"] if "behind" in z else steel_of(who, clip, i, names, spec["steel"], spec, px, mt["ss"], True)
            else:
                steel = (lone_of if spec["steel"].get("under") else steel_of)(who, clip, i, names, spec["steel"], spec, px, mt["ss"])
            np.savez_compressed(kept, out=out, pic=steel[0].astype(np.float16), counts=steel[1], beside=steel[2], behind=steel[3])
            out = mend(out, spec, f"{clip}_{i:02d}", px)
            done = lay_steel(out, table, *steel, spec["steel"], spec, px, f"{clip}_{i:02d}")
        else:
            done = ink.down(table[out], (out > 0).astype(np.float32), FINE)
        # the parts the game draws itself go on top where the pose shows them
        parts = mt["anchors"][i].get("exact")
        if parts and spec["exact"] and (clip, i) not in spec["bare"]:
            whole = ink.read_passes(f"{ROOT}/build/raw/{who}/{clip}_{i:02d}.body.exr")
            done = draw_exact(done, parts, spec, win, px, whole, raw,
                              low=0.0 if clip in spec.get("stuck", []) else None, front=clip in spec.get("front", []),
                              held=holding(out, spec, mt["anchors"][i], whole, win, px) if "holds" in spec else None)
        path = f"{ROOT}/art/paintover/{who}/{clip}_{i:02d}.png"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        ink.save(path, done)
    return f"{' '.join(f'{a} {b}' for a, b in c['poses'])}  overlap {fit:.3f}  scale {s:.3f}  shift {dx / reach:+.3f} {dy / reach:+.3f} cells"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("who"); ap.add_argument("name"); ap.add_argument("picture")
    ap.add_argument("--only", help="numbers of the poses on the sheet to take, such as 0,3,4")
    ap.add_argument("--body", help="clips, such as roll,flip: only keeps their bodies without a blade, in art/paintover/<who>/body, for her other weapons")
    ap.add_argument("--again", action="store_true", help="the exact parts stay as they were inked the last time")
    a = ap.parse_args()
    lay = json.load(open(f"{ROOT}/build/redraw/{a.who}/{a.name}.json"))
    spec = spec_of(a.who)
    spec["only_body"] = bool(a.body)
    spec["again"] = a.again
    for c, seen in spec.get("seen", {}).get(a.name, {}).items():             # on this sheet that colour came back a little different: colour, or [colour, how far]
        spec["colours"][c][0] = seen if isinstance(seen, str) else seen[0]
        if not isinstance(seen, str):
            spec["colours"][c][3] = seen[1]
    spec["model"] = {k: [int(v[i:i + 2], 16) for i in (1, 3, 5)] for k, v in json.load(open(f"{ROOT}/build/raw/{a.who}/colours.txt")).items()}
    for row in spec["colours"].values():                   # "cream_*": every part whose name begins like that
        row[2] = [n for part in row[2] for n in ([m for m in spec["model"] if m.startswith(part[:-1])] if part.endswith("*") else [part])]
    if isinstance(spec.get("bolder"), dict):               # nor are the lines of all sheets equally thick
        spec["bolder"] = spec["bolder"].get(a.name)
    spec["bare"] = [x for part in spec.get("no_blade", []) for x in poses(a.who, part)]
    im = cv2.cvtColor(cv2.imread(a.picture), cv2.COLOR_BGR2RGB)
    k = lay["size"][0] / im.shape[1]
    if abs(k - 1) > 1e-3:                                  # a larger picture is worked on at its own size
        for c in lay["cells"]:
            c["cell"] = [round(v / k) for v in c["cell"]]
            c["at"] = [v / k for v in c["at"]]
        lay["scale"] /= k
    im = im.astype(np.float32) / 255
    pick = [int(v) for v in a.only.split(",")] if a.only else range(len(lay["cells"]))
    jobs = []
    for j in pick:
        c = lay["cells"][j]
        if a.body:
            c["poses"] = [q for q in c["poses"] if q[0] in a.body.split(",")]
            if not c["poses"]:
                continue
        x, y, w, h = c["cell"]
        jobs.append((a.who, c, im[y:y + h, x:x + w], lay["scale"], lay["mirror"], spec))
    with ProcessPoolExecutor(int(os.environ.get("JOBS") or max(1, (os.cpu_count() or 4) - 1))) as ex:
        for line in ex.map(one, jobs):
            print(line, flush=True)


if __name__ == "__main__":
    main()
