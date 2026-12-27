"""Lays rendered poses out on one large picture, ready to be drawn over by an illustrator or an image model.

  python3 art/redraw/layout.py hero run            ->  build/redraw/hero/run.png and run.json
  python3 art/redraw/layout.py hero swings atk1,atk2:0-3 --cols 5 --rows 2

Every pose keeps its own place on the sheet. art/redraw/fit.py uses that to put the finished drawings back on the animation,
so the timing, the feet and the reach of the blade stay exactly as they play.

Wide poses waste a lot of a grid. A sheet whose poses are written with a "/" between the rows ("walk:0-6 / walk:7,turn") is packed closely instead:
every pose gets as much room as it is wide, and all of a row stand on one floor.

A figure that is turned as a whole, as in a somersault, is laid out upright, and poses that differ only in that turn share one
place: they are drawn once and turned back afterwards.
"""
import argparse
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, f"{ROOT}/art/ink")
import ink  # noqa: E402

GROUND = (0xAA, 0xB8, 0xAF)
LINE = 0.0245                                          # width of an ink line, in cells


def spec_of(who):
    """art/redraw/<who>.json. One that is `like` another only says what is different."""
    c = json.load(open(f"{ROOT}/art/redraw/{who}.json"))
    if "like" in c:
        base = spec_of(c["like"])
        c = {**base, **c, **{k: {**base[k], **c.get(k, {})} for k in ("words", "colours") if k in base}}
    return c


def poses(who, spec):
    """'atk1,atk2:0-3' -> [(clip, number)]"""
    out = []
    for part in spec.replace("/", ",").replace(" ", "").split(","):
        clip, _, span = part.partition(":")
        n = json.load(open(f"{ROOT}/build/raw/{who}/{clip}.json"))["count"]
        a, _, b = span.partition("-")
        out += [(clip, i) for i in (range(int(a), int(b or a) + 1) if span else range(n))]
    return out


def sheets_of(who, spec):
    """The sheets a character needs. "auto": all its moves in the order of its clips file, as many on a sheet as the grid holds, and every
    pose only once. Moves in `shared` are not drawn: they use the bodies of another file."""
    if spec.get("sheets") != "auto":
        return spec.get("sheets", {})
    listed = subprocess.run([sys.executable, f"{ROOT}/art/clips.py", who], capture_output=True, text=True, check=True).stdout.split()
    seen, full, sheets = {}, spec["grid"][0] * spec["grid"][1], [[]]
    for clip in listed:
        if clip in spec.get("shared", []):
            continue
        for i, a in enumerate(meta(who, clip)["anchors"]):
            key = a.get("pose", {}).get("key", f"{clip}{i}")
            if key not in seen:
                if len({seen[k] for k in seen if seen[k][0] == len(sheets)}) == full:
                    sheets.append([])
                seen[key] = (len(sheets), len(seen))
            sheets[seen[key][0] - 1].append((clip, i))
    return {f"s{n + 1}": ",".join(f"{c}:{i}" for c, i in s) for n, s in enumerate(sheets)}


def meta(who, clip):
    return json.load(open(f"{ROOT}/build/raw/{who}/{clip}.json"))


def upright(m, i, to=None):
    """2x3 matrix on the full-size render: turns the pose upright about its pivot, and moves it to where pose `to` stands."""
    at = m["anchors"][i].get("pose")
    raw, (x0, _, _, z1) = m["px"] * m["ss"], m["window"]
    if not at or not at["turn"] and not to:
        return np.float32([[1, 0, 0], [0, 1, 0]])
    spot = lambda q: ((q[0] - x0) * raw, (z1 - q[1]) * raw)
    c, q = spot(at["pivot"]), spot((to or at)["pivot"])
    M = cv2.getRotationMatrix2D(c, at["turn"], 1.0)
    M[:, 2] += (q[0] - c[0], q[1] - c[1])
    return M.astype(np.float32)


def body(who, clip, i):
    """The figure without the parts the game draws itself (the blade), at full render size."""
    f = f"{ROOT}/build/raw/{who}/{clip}_{i:02d}"
    p = ink.read_passes(f + ".body.exr" if os.path.exists(f + ".body.exr") else f + ".exr")
    m = meta(who, clip)
    px = m["px"] * m["ss"]
    a = ink.ink(p, 1, ink_rgb=(12, 15, 17), w_out=LINE * px / 2, w_form=LINE * px / 2 * 0.8, w_crease=LINE * px / 2 * 0.5, color_lines=0, noise=0)
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]]).astype(np.float32)
    if m["anchors"][i].get("pose", {}).get("turn"):
        a = cv2.warpAffine(a, upright(m, i), a.shape[1::-1], flags=cv2.INTER_CUBIC)
    return a, px


def cropped(job):
    im, _ = body(*job)
    solid = im[..., 3] > 0.5
    ys, xs = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
    return im[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], xs[0], ys[0]


def in_rows(crops, counts, size, px, most, gap=36):
    """Where every pose of a closely packed sheet goes: [(cell, x, y)], and the scale. crops: (width, height, height of the floor in it), in pixels of the render."""
    (W, H), rows, k = size, [], 0
    for n in counts:
        rows.append(crops[k:k + n])
        k += n
    tall = [(max(c[2] for c in r), max(c[1] - c[2] for c in r)) for r in rows]
    s = min([(W - gap * (len(r) + 1)) / sum(c[0] for c in r) for r in rows] + [(H - gap * (len(rows) + 1)) / sum(a + b for a, b in tall), 1.0, most / px if most else 1.0])
    out, air = [], (H - sum(a + b for a, b in tall) * s) / (len(rows) + 1)
    y = air
    for r, (up, down) in zip(rows, tall):
        g = (W - sum(c[0] for c in r) * s) / (len(r) + 1)
        x, top, foot = g, round(y - air / 2), round(y + (up + down) * s + air / 2)
        for c in r:
            a, b = round(x - g / 2), round(x + c[0] * s + g / 2)
            out.append(([a, top, b - a, foot - top], round(x), round(y + (up - c[2]) * s)))
            x += c[0] * s + g
        y += (up + down) * s + air
    return out, s


def lay_out(who, name, spec, cols=5, rows=2, size=(3840, 2160), margin=34, mirror=False, most=0.0):
    W, H = size
    cw, ch = W // cols, H // rows
    groups = {}
    name_of = lambda c, i: meta(who, c)["anchors"][i].get("pose", {}).get("key", f"{c}{i}")
    for clip, i in poses(who, spec):
        groups.setdefault(name_of(clip, i), []).append((clip, i))
    close = [len({name_of(*q) for q in poses(who, r.strip(" ,"))}) for r in spec.split("/")] if "/" in spec else None
    if not close and len(groups) > cols * rows:
        sys.exit(f"{name}: {len(groups)} poses do not fit on {cols} x {rows}")
    with ProcessPoolExecutor(min(4, os.cpu_count() or 4)) as ex:
        crops = [(same, *found) for same, found in zip(groups.values(), ex.map(cropped, [(who, *same[0]) for same in groups.values()]))]
    px = meta(who, crops[0][0][0][0])
    px = px["px"] * px["ss"]
    s = min(min((cw - 2 * margin) / c[1].shape[1], (ch - 2 * margin) / c[1].shape[0]) for c in crops)
    s = min(s, 1.0, most / px if most else 1.0)
    if close:
        high = meta(who, crops[0][0][0][0])["window"][3]
        spots, s = in_rows([(c[1].shape[1], c[1].shape[0], high * px - c[3]) for c in crops], close, size, px, most)
    sheet = np.ones((H, W, 3), np.float32) * np.array(GROUND, np.float32) / 255
    cells = []
    for k, (same, im, x0, y0) in enumerate(crops):
        h, w = round(im.shape[0] * s), round(im.shape[1] * s)
        pm = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
        if mirror:
            pm = pm[:, ::-1]
        cx, cy = (k % cols) * cw, (k // cols) * ch
        ox, oy = cx + (cw - w) // 2, cy + (ch - h) // 2
        if close:
            (cx, cy, cw, ch), ox, oy = spots[k]
        at = sheet[oy:oy + h, ox:ox + w]
        at[:] = pm[..., :3] + at * (1 - pm[..., 3:])
        cells.append(dict(poses=[[c, i] for c, i in same], cell=[cx, cy, cw, ch], at=[ox, oy, w, h], src=[int(x0), int(y0), im.shape[1], im.shape[0]]))
    os.makedirs(f"{ROOT}/build/redraw/{who}", exist_ok=True)
    out = f"{ROOT}/build/redraw/{who}/{name}"
    cv2.imwrite(out + ".png", (np.clip(sheet[..., ::-1], 0, 1) * 255 + 0.5).astype(np.uint8))
    json.dump(dict(who=who, size=[W, H], scale=s, mirror=mirror, cells=cells), open(out + ".json", "w"), indent=1)
    print(f"{out}.png: {len(cells)} places for {sum(len(c['poses']) for c in cells)} drawings, {s * px:.0f} px per cell")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("who")
    ap.add_argument("name", nargs="?", help="a sheet from art/redraw/<who>.json, a clip, or any name if poses follow. Nothing: every sheet in that file")
    ap.add_argument("poses", nargs="?")
    ap.add_argument("--cols", type=int)
    ap.add_argument("--rows", type=int)
    ap.add_argument("--size", default="3840x2160")
    ap.add_argument("--margin", type=int, default=34)
    ap.add_argument("--mirror", action="store_true", help="turn every pose to face left, like the character's model sheet")
    a = ap.parse_args()
    f = f"{ROOT}/art/redraw/{a.who}.json"
    spec = spec_of(a.who) if os.path.exists(f) else {}
    known = sheets_of(a.who, spec)
    todo = {a.name: a.poses or known.get(a.name, a.name)} if a.name else known
    cols, rows = spec.get("grid", [5, 2])
    for name, what in todo.items():
        lay_out(a.who, name, what, a.cols or cols, a.rows or rows, tuple(map(int, a.size.split("x"))), a.margin, a.mirror or spec.get("mirror", False), spec.get("px_per_cell", 0))
