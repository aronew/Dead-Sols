"""Inks a room's rendered layers, grades them into one palette, and saves them for the game.

  python3 art/ink/scene.py build/raw/noon_grave game/art/noon_grave [--layers near,play] [--preview out.png]

Grading is what makes separate layers feel like one painting: each layer is pulled towards the
sky colour behind it, more with distance and more near the ground, so depth reads at a glance
and the playable layer always has the strongest contrast on screen.
"""
import argparse
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import godot  # noqa: E402
import ink  # noqa: E402


def hexc(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


SKY = [(0.00, "#2F7F88"), (0.22, "#5BAFA6"), (0.45, "#A9D8BC"), (0.64, "#E6ECC6"), (0.80, "#FBE3B0"), (1.00, "#F4C498")]
ORDER = ["sky", "sun", "far", "mid", "near", "play", "front"]
VIEW, WIDEST = (1920, 1080), 2560      # the composed view, and the widest window the painting fills

# fog: how far towards the sky colour; mist: extra at the bottom; w*: half line widths at 72 px per cell
LOOK = dict(
    sun=dict(fog=0.42, mist=0.20, w_out=0.7, w_form=0.55, w_crease=0.35, seed=3),
    far=dict(fog=0.68, mist=0.30, w_out=0.7, w_form=0.55, w_crease=0.35, seed=4),
    mid=dict(fog=0.46, mist=0.44, w_out=0.9, w_form=0.7, w_crease=0.4, seed=5, hatch=dict(spacing=4.6, angle=52, lo=0.35, hi=0.72, max=0.34)),
    near=dict(fog=0.24, mist=0.50, w_out=1.15, w_form=0.85, w_crease=0.5, seed=6, hatch=dict(spacing=5.0, angle=52, lo=0.35, hi=0.75, max=0.36)),
    play=dict(fog=0.0, mist=0.0, w_out=1.3, w_form=0.9, w_crease=0.5, seed=7, hatch=dict(spacing=5.0, angle=52, lo=0.35, hi=0.75, max=0.36)),
    props=dict(fog=0.0, mist=0.0, w_out=1.3, w_form=0.9, w_crease=0.5, seed=9, hatch=dict(spacing=5.0, angle=52, lo=0.35, hi=0.75, max=0.36)),
    front=dict(fog=0.0, mist=0.0, w_out=0.0, w_form=0.8, w_crease=0.5, seed=8),
)


def gradient(stops, v):
    xs = [s[0] for s in stops]
    cs = np.stack([hexc(s[1]) for s in stops])
    return np.stack([np.interp(v, xs, cs[:, i]) for i in range(3)], -1).astype(np.float32)


def ink_tile(job):
    t, meta, look = job
    ss, pad, k = meta["ss"], meta["pad"], meta["px"] / 72
    p = ink.read_passes(t["file"])
    o = dict(look)
    for q in ("w_out", "w_form", "w_crease"):
        o[q] = o[q] * k
    if o.get("hatch"):
        o["hatch"] = dict(o["hatch"], spacing=o["hatch"]["spacing"] * k)
    for q in ("fog", "mist"):
        o.pop(q)
    r = ink.ink(p, ss, ink_rgb=(0x12, 0x0F, 0x20), origin=((t["x"] - meta.get("ex", 0) - pad) * ss, (t["y"] - pad) * ss), noise=0.35,
                noise_cell=34 * k, depth_jump=0.09, **o)
    r = r[pad:pad + t["h"], pad:pad + t["w"]]
    return (np.clip(r, 0, 1) * 65535).astype(np.uint16)


def stitch(raw, name, workers):
    meta = json.load(open(f"{raw}/{name}/layer.json"))
    img = np.zeros((meta["h"], meta["w"], 4), np.float32)
    with ProcessPoolExecutor(workers) as ex:
        for t, r in zip(meta["tiles"], ex.map(ink_tile, [(t, meta, LOOK[name]) for t in meta["tiles"]])):
            img[t["y"]:t["y"] + t["h"], t["x"]:t["x"] + t["w"]] = r / 65535.0
    return img, meta


def grade(name, img, meta, room):
    look = LOOK[name]
    h, w = img.shape[:2]
    v = np.linspace(0, 1, h, dtype=np.float32)
    sky = gradient(SKY, v)[:, None]
    k = np.clip(look["fog"] + look["mist"] * np.clip((v - 0.35) / 0.65, 0, 1) ** 1.6, 0, 0.94)[:, None, None]
    rgb, a = img[..., :3], img[..., 3:]
    if name == "play":
        rgb = ground_fade(rgb, meta, room)
    rgb = rgb * (1 - k) + sky * k
    return np.dstack([rgb, a])


def fog_at(name, meta, z_from_top):
    """Same grading as grade(), for a single height in cells. Used for the moving props."""
    look = LOOK[name]
    v = float(np.clip(z_from_top / meta["cells"][1], 0, 1))
    k = min(look["fog"] + look["mist"] * max(0.0, (v - 0.35) / 0.65) ** 1.6, 0.94)
    return k, gradient(SKY, np.array([v]))[0]


def cut_props(raw, out, layers, workers):
    """One graded copy of each prop per layer it appears in, plus where the game should put them."""
    sheet, sm = stitch(raw, "props", workers)
    px = sm["px"]
    H = sheet.shape[0]
    pages, spots = {}, []
    for ln in layers:
        path = f"{raw}/{ln}/layer.json"
        if not os.path.exists(path):
            continue
        meta = json.load(open(path))
        for p in meta["props"]:
            key = f"{ln}_{p['name']}"
            sl = sm["slots"][p["name"]]
            top = meta["cells"][1] - p["z"]
            mid = top + (sl["pz"] - sl["h"] / 2) * p["s"]
            pages.setdefault(key, []).append(mid)
            spots.append(dict(tex=key, layer=ln, kind=p["name"].split("_")[0], x=round(p["x"], 3), y=round(top, 3), s=round(p["s"], 3),
                              flip=p["flip"], order=p["order"], speed=p["speed"], phase=p["phase"]))
    texs = {}
    for key, hs in pages.items():
        ln, name = key.split("_", 1)
        sl = sm["slots"][name]
        x0, x1 = int(sl["x"] * px), int((sl["x"] + sl["w"]) * px)
        y0 = H - int(sl["h"] * px)
        c = sheet[y0:H, x0:x1].copy()
        meta = json.load(open(f"{raw}/{ln}/layer.json"))
        if ln == "front":
            c[..., :3] = hexc("#120E24")
        else:
            k, col = fog_at(ln, meta, float(np.mean(hs)))
            c[..., :3] = c[..., :3] * (1 - k) + col * k
        ys, xs = np.where(c[..., 3].max(1) > 0.004)[0], np.where(c[..., 3].max(0) > 0.004)[0]
        t, l = ys[0], xs[0]
        c = c[t:ys[-1] + 1, l:xs[-1] + 1]
        write(f"{out}/prop_{key}.png", c)
        texs[key] = dict(file=f"prop_{key}.png", px=px, pivot=[round(sl["px"] * px - l, 1), round((sl["h"] - sl["pz"]) * px - t, 1)])
    json.dump(dict(textures=texs, props=spots), open(f"{out}/props.json", "w"), indent=0)
    print("props", len(texs), "textures,", len(spots), "placed", flush=True)


def write(path, img):
    """Straight alpha with colour bled past the edge, so filtering never pulls in a dark fringe."""
    al = img[..., 3:]
    den = np.maximum(cv2.blur(img[..., 3].astype(np.float32), (7, 7)), 1e-3)[..., None]
    blur = cv2.blur((img[..., :3] * al).astype(np.float32), (7, 7)) / den
    rgb = np.where(al > 0.002, img[..., :3], blur)
    im = (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(path, cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 6])


def ground_fade(rgb, meta, room):
    """Detail inside the ground dissolves into black away from the open air."""
    g = room["grid"]
    px = meta["px"]
    s = np.array([[c == "#" for c in row] for row in g], np.uint8)
    s = np.pad(s, 1, mode="edge")
    big = cv2.resize(s, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST)
    d = cv2.distanceTransform(big, cv2.DIST_L2, 5) / 8
    d = d[8:-8, 8:-8]
    d = cv2.resize(d, (meta["w"], meta["h"]), interpolation=cv2.INTER_LINEAR)
    solid = cv2.resize(s[1:-1, 1:-1], (meta["w"], meta["h"]), interpolation=cv2.INTER_NEAREST)[..., None]
    k = np.clip((d - 1.2) / 3.4, 0, 1)[..., None] ** 0.8 * solid
    return rgb * (1 - k) + hexc("#0F0C1B") * k


def sky_image(w, h, sun_xy, sun_r, x0=0):
    """Hard-edged halo bands instead of a soft glow: reads as printed ink, not as a filter. x0: where the picture starts."""
    v = np.linspace(0, 1, h, dtype=np.float32)
    img = np.repeat(gradient(SKY, v)[:, None], w, 1)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xx += x0
    d = np.hypot(xx - sun_xy[0], yy - sun_xy[1]) / sun_r
    warm = hexc("#FFF4D4")
    for r, k in ((2.35, 0.10), (1.92, 0.12), (1.55, 0.15), (1.26, 0.20)):
        e = np.clip((r - d) * sun_r / 1.2 + 0.5, 0, 1)[..., None]
        img = img * (1 - e * k) + warm * e * k
    # flat cloud banks
    for i, (cy, amp, col, k, sd) in enumerate(((0.52, 26, "#FFF6DC", 0.45, 2), (0.66, 34, "#FFF1CF", 0.50, 5), (0.80, 40, "#FFE9C0", 0.55, 9))):
        n = ink.value_noise(1, w, 170, sd, 3, origin=(x0, 0))[0] * 2 - 1
        puff = np.abs(np.sin(xx[0] / (38.0 + 9 * i) + n * 5)) ** 0.7
        top = cy * h - n * amp * 1.6 - puff * amp * 0.55
        e = np.clip((yy - top[None]) / 1.2, 0, 1)
        fade = np.clip(1 - (yy - top[None]) / (h * 0.16), 0, 1)
        m = (e * fade)[..., None] * k
        img = img * (1 - m) + hexc(col) * m
    return np.dstack([img, np.ones((h, w), np.float32)])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw")
    ap.add_argument("out")
    ap.add_argument("--room", default="game/rooms/noon_grave_01.json")
    ap.add_argument("--layers", default=",".join(ORDER))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--chunk", type=int, default=2048)
    a = ap.parse_args()
    room = json.load(open(a.room))
    os.makedirs(a.out, exist_ok=True)
    idx_path = f"{a.out}/layers.json"
    index = json.load(open(idx_path)) if os.path.exists(idx_path) else {}
    asked = a.layers.split(",")
    have = lambda n: os.path.exists(f"{a.raw}/{n}/layer.json")
    for name in [n for n in ORDER if n in asked or (n == "sky" and "sun" in asked)]:
        if not have("sun" if name == "sky" else name):
            print(f"{name}: not rendered on this computer yet, so the game keeps the picture it has", flush=True)
            continue
        if name == "sky":
            m = json.load(open(f"{a.raw}/sun/layer.json"))
            k = m["px"] / 72
            w, h, ex = int(WIDEST * k), int(VIEW[1] * k), int((WIDEST - VIEW[0]) / 2 * k)
            img = sky_image(w, h, (VIEW[0] * k * 0.56 * m["cells"][0] / (VIEW[0] / 72), m["h"] * 0.40), 6.3 * m["px"], -ex)
            meta = dict(px=m["px"], w=w, h=h, ex=ex, scroll=[0, 0])
        else:
            img, meta = stitch(a.raw, name, a.workers)
            img = grade(name, img, meta, room)
        for f in os.listdir(a.out):
            if f.startswith(name + "_") and f.endswith((".png", ".import")):
                os.remove(f"{a.out}/{f}")
        im = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
        al = im[..., 3:]
        blur = cv2.blur((img[..., :3] * img[..., 3:]).astype(np.float32), (7, 7)) / np.maximum(cv2.blur(img[..., 3].astype(np.float32), (7, 7)), 1e-3)[..., None]
        im = np.dstack([np.where(al > 0, im[..., :3], (np.clip(blur, 0, 1) * 255).astype(np.uint8)), al])
        parts = []
        H, W = im.shape[:2]
        step = max(a.chunk, W) if name == "sky" else a.chunk
        for y in range(0, H, step):
            for x in range(0, W, step):
                c = im[y:y + step, x:x + step]
                if not c[..., 3].any():
                    continue
                fn = f"{name}_{len(parts):02d}.png"
                cv2.imwrite(f"{a.out}/{fn}", cv2.cvtColor(c, cv2.COLOR_RGBA2BGRA), [cv2.IMWRITE_PNG_COMPRESSION, 6])
                parts.append(dict(file=fn, x=x - meta.get("ex", 0), y=y))
        index[name] = dict(px=meta["px"], w=W, h=H, scroll=meta["scroll"], parts=parts)
        json.dump(index, open(idx_path, "w"), indent=1)
        print(name, f"{W}x{H}", len(parts), "parts", flush=True)
    # lamps, flowers and the other small things that move need every layer, because each layer says where they stand
    if all(have(n) for n in ("props", "mid", "near", "play", "front")):
        cut_props(a.raw, a.out, ["mid", "near", "play", "front"], a.workers)
    else:
        print("lamps, flowers and cogs stay where they are. Paint the whole room once to move them: art/paint.sh", os.path.basename(a.out), flush=True)
    godot.refresh(a.out)


if __name__ == "__main__":
    main()
