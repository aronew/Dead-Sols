"""Puts the weapon into the finished drawings of her body.

  python3 art/weapons/arm.py hero_giant              every drawing whose body is finished
  python3 art/weapons/arm.py hero_giant atk1,run     some clips

art/redraw/fit.py leaves every finished body in art/paintover/<who>/body, without a weapon: she closes her fists on a short brown
rod. Here the rod goes and the weapon comes, straight from its plate, held the way the 3D pose holds it. So a weapon can be changed
or turned without drawing anything again. Moves that are the same whatever she carries (a roll, a somersault, a drink) use the
bodies of the katana, art/paintover/hero/body.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
from PIL import Image, PngImagePlugin

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, f"{ROOT}/art/ink", f"{ROOT}/art/redraw"]
import ink  # noqa: E402
import lay  # noqa: E402
from layout import meta, spec_of  # noqa: E402

FINE = 4                                               # the bodies are this many times finer than the finished sprite


def table_of(spec):
    rgb = lambda h: [int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return np.array([[0, 0, 0], rgb(spec["ink"][1])] + [rgb(r[1]) for r in spec["colours"].values()], np.float32)


def keep(folder, name, marks, win):
    """A finished body: every pixel is the number of its colour (0 nothing, 1 ink, 2 and up the colours of art/redraw/<who>.json).
    Only the part where anything is; where that part belongs is written into the file."""
    ys, xs = np.where((marks > 0).any(1))[0], np.where((marks > 0).any(0))[0]
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    k = marks.shape[1] / (win[2] - win[0])
    os.makedirs(folder, exist_ok=True)
    info = PngImagePlugin.PngInfo()
    info.add_text("place", json.dumps([round(x0 + win[0] * k), round(y0 - win[3] * k), round(k)]))
    Image.fromarray(marks[y0:y1, x0:x1]).save(f"{folder}/{name}.png", optimize=True, pnginfo=info)


def body(folder, name, win):
    im = Image.open(f"{folder}/{name}.png")
    x, y, k = json.loads(im.text["place"])
    im = np.asarray(im)
    out = np.zeros((round((win[3] - win[1]) * k), round((win[2] - win[0]) * k)), np.uint8)
    x, y = round(x - win[0] * k), round(y + win[3] * k)
    a, b = max(-x, 0), max(-y, 0)
    part = im[b:out.shape[0] - y, a:out.shape[1] - x]
    out[y + b:y + b + part.shape[0], x + a:x + a + part.shape[1]] = part
    return out


def without_rod(marks, rods, k):
    """Takes away what she held while she was drawn, with its outline. Where it lay before the body the colours around it close up."""
    rod = np.isin(marks, rods)
    if not rod.any():
        return marks
    line = max(2, round(0.030 * k))
    near = cv2.dilate(rod.astype(np.uint8), lay.disc(line)) > 0
    others = (marks > 1) & ~rod
    held = cv2.dilate(others.astype(np.uint8), lay.disc(line)) > 0        # ink that belongs to a hand or a sleeve as well stays
    gone = rod | (near & (marks == 1) & ~held)
    _, lab = cv2.distanceTransformWithLabels(gone.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    table = np.zeros(lab.max() + 1, np.uint8)
    table[lab[~gone]] = marks[~gone]
    out = table[lab]
    # specks of outline that are left standing on their own
    n, comp, stat, _ = cv2.connectedComponentsWithStats((out > 0).astype(np.uint8), connectivity=8)
    small = stat[:, 4] < (0.05 * k) ** 2 * 3
    small[0] = False
    out[small[comp]] = 0
    return out


def wear(colour, marks, p, spec, model, k):
    """What she wears and no drawing knows of, such as the strap of a battery: straight from the 3D pose, so that every move has it, the
    ones she shares with the katana as well. "worn" in art/redraw/<who>.json: {part of the 3D model: [its colour, its shadow]}."""
    if not spec.get("worn"):
        return colour, marks
    names, size = list(spec["colours"]), marks.shape[::-1]
    flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int32)
    big = lambda m: cv2.resize(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6), size, interpolation=cv2.INTER_LINEAR)
    half = lay.disc(1.5 * k / 144 * 0.5)
    lit = big(cv2.medianBlur((p["meta"][..., 0] > 0.5).astype(np.uint8), 9)) > 0.5
    before = np.isin(marks, [names.index(n) + 2 for n in ("skin", "skin_shade", "hair", "hair_shade", "hair_light", "white")])
    before = cv2.dilate(before.astype(np.uint8), lay.disc(1.5 * k / 144)) > 0            # her hands, face and hair, with their outline, stay in front
    colour, marks = colour.copy(), marks.copy()
    for j, (part, look) in enumerate(spec["worn"].items()):
        c = np.array([int(model[part][q:q + 2], 16) for q in (1, 3, 5)])
        there = (big((p["A"] > 0.5) & (np.abs(flat - c).sum(-1) < 7)) > 0.5) & (marks > 0) & ~before
        if there.sum() < (0.04 * k) ** 2:
            continue
        there = there.astype(np.uint8)
        core, edge = cv2.erode(there, half) > 0, cv2.dilate(there, half) > 0
        edge &= ~core & (marks > 0) & ~before
        for m, look_ in ((core & lit, look[0]), (core & ~lit, look[1])):
            colour[m] = np.array([int(look_[q:q + 2], 16) for q in (1, 3, 5)], np.float32) / 255
        colour[edge] = lay.INK
        marks[core], marks[edge] = 200 + j, 1
    return colour, marks


def slip(marks, own, solid, skins, fists, win, k):
    """How far the drawn hands are from the modelled ones: the weapon goes where they were drawn."""
    moves = []
    for f in fists:
        cx, cy, r = (f[0] - win[0]) * k, (win[3] - f[1]) * k, 0.17 * k
        y0, y1, x0, x1 = (int(max(v, 0)) for v in (cy - r, cy + r, cx - r, cx + r))
        a = np.isin(marks[y0:y1, x0:x1], skins)
        b = own[y0:y1, x0:x1]
        if a.sum() < 0.3 * (0.1 * k) ** 2 or b.sum() < 0.3 * (0.1 * k) ** 2:
            continue
        m = lambda q: np.array([v.mean() for v in np.nonzero(q)[::-1]])
        moves.append((m(a) - m(b)) / k)
    if not moves:
        return np.zeros(2)
    d = np.mean(moves, 0) * (1, -1)
    return d * min(1.0, 0.07 / max(np.hypot(*d), 1e-6))


def same_pose(who, at, folder):
    """Another drawing of the same pose, equally turned, whose body is finished."""
    raw, want = f"{ROOT}/build/raw/{who}", at.get("pose")
    for f in sorted(os.listdir(raw)):
        if f.endswith(".json"):
            for j, a in enumerate(json.load(open(f"{raw}/{f}")).get("anchors", [])):
                if a.get("pose") == want and os.path.exists(f"{folder}/{f[:-5]}_{j:02d}.png"):
                    return f"{f[:-5]}_{j:02d}"
    return None


def dress(job):
    who, clip, i = job
    spec = spec_of(who)
    m = meta(who, clip)
    at, name = m["anchors"][i], f"{clip}_{i:02d}"
    win, paper, k = m["window"], m.get("paper", m["window"]), m["px"] * FINE
    mine, shared = (f"{ROOT}/art/paintover/{w}/body" for w in (who, spec.get("like", who)))
    folder, file = mine if os.path.exists(f"{mine}/{name}.png") else shared, name
    if not os.path.exists(f"{folder}/{file}.png"):         # the same pose, drawn for another move
        folder, file = mine, same_pose(who, at, mine)
        if not file:
            return f"{name}: no finished body yet"
    names = list(spec["colours"])
    marks = without_rod(body(folder, file, win), [names.index(n) + 2 for n in ("hilt", "guard") if n in names], k)
    p = ink.read_passes(f"{ROOT}/build/raw/{who}/{name}.exr")
    solid = p["A"] > 0.5
    size = marks.shape[::-1]
    away = cv2.resize(np.where(solid, p["Z"] - 60.0, 1e3).astype(np.float32), size, interpolation=cv2.INTER_NEAREST)
    flat = (ink.to_srgb(p["flat"]) * 255 + 0.5).astype(np.int32)
    model = json.load(open(f"{ROOT}/build/raw/{who}/colours.txt"))
    skin = np.zeros(solid.shape, bool)
    for n in ("skin", "skinF"):
        c = np.array([int(model[n][j:j + 2], 16) for j in (1, 3, 5)])
        skin |= solid & (np.abs(flat - c).sum(-1) < 7)
    skin = cv2.resize(skin.astype(np.uint8), size, interpolation=cv2.INTER_NEAREST) > 0
    arms = []
    for plate, where, dz, fists in lay.held(at):
        d = slip(marks, skin, solid, [names.index(n) + 2 for n in ("skin", "skin_shade")], fists, win, k)
        go = lambda q: [q[0] + d[0], q[1] + d[1], q[2]]
        arms.append((plate, [go(where[0]), where[1], where[2]], dz, [go(f) for f in fists]))
    colour, marks = wear(table_of(spec)[marks], marks, p, spec, model, k)
    colour, marks, away = (lay.on_paper(v, win, paper, k, blank) for v, blank in ((colour, 0), (marks, 0), (away, 1e3)))
    low = 0.0 if clip in spec.get("stuck", []) else None
    turns = [next((r for r in [lay.plate(a[0])[2].get("turns")] if r), None) for a in arms]
    done = []
    for t in [None] + list(range(max([len(r) for r in turns if r] or [0]))):      # with nothing that runs, then with it in every position
        worn = [(a[0] if t is None or not r else r[t % len(r)], *a[1:]) for a, r in zip(arms, turns)]
        c, figure = lay.lay(colour.copy(), marks, worn, paper, k, away, low=low)
        done.append(ink.down(c, figure.astype(np.float32), FINE))
    out = f"{ROOT}/art/paintover/{who}/{name}.png"
    os.makedirs(os.path.dirname(out), exist_ok=True)
    ink.save(out, done[0])
    if len(done) > 1:
        running(f"{out[:-4]}.runs.png", done[0], done[1:])
    return f"{name}: ok"


def running(file, still, turns):
    """What is added to a drawing by something that runs, like the chain of a saw: every position of it as a small picture, one below
    the other, that only has to be laid over the drawing. Where it belongs is written into the file: x, y and how high each one is."""
    over, a0 = [], still[..., 3:]
    for t in turns:
        a1 = t[..., 3:]
        a = np.where(a1 > 0.996, 1.0, np.clip((a1 - a0) / np.maximum(1 - a0, 1e-3), 0, 1))
        c = (t[..., :3] * a1 - still[..., :3] * a0 * (1 - a)) / np.maximum(a, 1e-3)
        same = np.abs(t * a1 - still * a0).max(-1) < 0.012
        a = np.where(same[..., None] | (a < 0.01), 0, a)
        over.append(np.where(a > 0, np.dstack([np.clip(c, 0, 1), a]), 0))
    any_ = np.max([o[..., 3] for o in over], 0) > 0
    if not any_.any():
        return
    ys, xs = np.where(any_.any(1))[0], np.where(any_.any(0))[0]
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    pic = (np.vstack([o[y0:y1, x0:x1] for o in over]) * 255 + 0.5).astype(np.uint8)
    info = PngImagePlugin.PngInfo()
    info.add_text("place", json.dumps([int(x0), int(y0), int(y1 - y0)]))
    Image.fromarray(pic).save(file, optimize=True, pnginfo=info)


def main():
    who = sys.argv[1]
    clips = sys.argv[2].split(",") if len(sys.argv) > 2 else sorted(f[:-5] for f in os.listdir(f"{ROOT}/build/raw/{who}") if f.endswith(".json"))
    jobs = [(who, c, i) for c in clips for i in range(meta(who, c)["count"])]
    with ProcessPoolExecutor(max(1, (os.cpu_count() or 4) - 1)) as ex:
        for line in ex.map(dress, jobs):
            if not line.endswith("ok"):
                print(line)
    print(f"{who}: {len(jobs)} drawings looked at")


if __name__ == "__main__":
    main()
