"""Packs a character's drawings into sprite pages plus one JSON the game reads.

  python3 art/ink/pack.py hero

The finished drawings live in art/paintover/<name>/<clip>_<nn>.png. A pose that has none yet is inked straight from the
rough 3D model, so a new move can be played and tuned before anyone draws it.
Each frame stores where it sits relative to the character's feet, how many ticks it is held, and anchor points
(hips, hand, blade tip) so effects can attach to the drawing. All of that comes from the last render, and is kept in
art/paintover/<name>/poses.json: whoever only paints needs neither Blender nor a render.
"""
import argparse
import glob
import json
import os
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "weapons"))
import godot  # noqa: E402
import ink  # noqa: E402
import lay  # noqa: E402


ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Those who live on the train. What nobody plays yet, and what is never seen of a move (People: SKIPS, LEAVES_OFF), lies on pages of its own, behind the others. They are read
# when such a drawing is to be seen, and not before (Art.brings): name -> move -> from this tick to that. And on a phone all of their pages are read at half their size.
LATE = {"kuri": {"listen": (0, 999), "give": (13, 999)}, "momo": {"take": (0, 999), "feed": (0, 999), "greet": (12, 30)}, "nagi": {"taken": (0, 999)}}
ROUGH = dict(ink_rgb=(0x0c, 0x0f, 0x11), w_out=1.0, w_form=0.8, w_crease=0.4, color_lines=0.1, noise=0.1)


def together(path, ss, opts):
    """Inks a drawing whose parts that are never drawn over have a render of their own (render_sprites.py: lone): of both, whatever is nearer."""
    p, q = ink.read_passes(path[:-4] + ".body.exr"), ink.read_passes(path[:-4] + ".lone.exr")
    here = (q["A"] > 0.5) & ((p["A"] <= 0.5) | (q["Z"] < p["Z"]))
    ys, xs = (np.where(((p["A"] > 0) | (q["A"] > 0)).any(n))[0] for n in (1, 0))
    H, W = here.shape
    y0, x0, y1, x1 = max(ys[0] // ss - 12, 0) * ss, max(xs[0] // ss - 12, 0) * ss, min(ys[-1] // ss + 13, H // ss) * ss, min(xs[-1] // ss + 13, W // ss) * ss
    cut = lambda v: v[y0:y1, x0:x1]
    at = cut(here)
    im = ink.ink({k: None if v is None else np.where(at if v.ndim == 2 else at[..., None], cut(q[k]), cut(v)) for k, v in p.items()}, ss, **opts)
    out = np.zeros((H // ss, W // ss, 4), np.float32)                # only where there is anything
    out[y0 // ss:y1 // ss, x0 // ss:x1 // ss] = im
    return out


def one(job):
    """One finished drawing, cropped. Kept in build/ink so a repack only inks what changed."""
    path, ss, opts, over, keep, size, clip, i = job
    painted = bool(over) and os.path.exists(over)
    src = over if painted else path if os.path.exists(path) else path[:-4] + ".lone.exr"
    seen = [clip["anchors"][i].get("plates"), clip["anchors"][i].get("held"), os.path.getmtime(lay.__file__)] if not painted and "plates" in clip["anchors"][i] else []
    also = [os.path.getmtime(path[:-4] + ".body.exr")] if src.endswith(".lone.exr") else []
    key = json.dumps([src, os.path.getmtime(src), os.path.getmtime(ink.__file__), os.path.getmtime(__file__), ss, opts, *seen, *also], sort_keys=True)
    if os.path.exists(keep):
        z = np.load(keep)
        if str(z["key"]) == key:
            return z["crop"], int(z["x"]), int(z["y"])
    if painted:
        import cv2
        im = cv2.imread(over, cv2.IMREAD_UNCHANGED)
        if im.shape[:2] != size:
            raise SystemExit(f"{over} is {im.shape[1]} x {im.shape[0]}, but this clip is now rendered at {size[1]} x {size[0]}. "
                             "Run art/krita/krita_step.py send for this clip again: it moves the painting to fit.")
        rgba = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    elif seen:                                       # with one of the weapons that are laid in
        rgba = lay.rough(path, clip, i)
    else:
        rgba = ink.ink(ink.read_passes(path), ss, **opts) if os.path.exists(path) else together(path, ss, opts)
    a = rgba[..., 3] > 1 / 255
    ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
    if len(ys) == 0:
        raise SystemExit(f"{path}: empty frame")
    y0, y1, x0, x1 = ys[0], ys[-1] + 1, xs[0], xs[-1] + 1
    if y0 == 0 or x0 == 0 or y1 == rgba.shape[0] or x1 == rgba.shape[1]:
        print("warning: drawing touches the image edge:", path)
    crop = rgba[y0:y1, x0:x1]
    # Bleed colour under transparent pixels so bilinear sampling never pulls in black.
    import cv2
    rgb, al = crop[..., :3].copy(), crop[..., 3]
    blur = cv2.blur(np.dstack([rgb * al[..., None], al]), (5, 5))
    rgb = np.where(al[..., None] > 0.004, rgb, blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
    crop = (np.clip(np.dstack([rgb, al]), 0, 1) * 255 + 0.5).astype(np.uint8)
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    np.savez_compressed(keep, key=key, crop=crop, x=x0, y=y0)
    return crop, int(x0), int(y0)


whole = {}                                           # what the render said about each clip, with everything that only matters here


def poses(who, raw=None):
    """Every clip of a character: what the last render said about it, or what poses.json remembers."""
    raw, kept = raw or f"{ROOT}/build/raw/{who}", f"{ROOT}/art/paintover/{who}/poses.json"
    known = subprocess.run([sys.executable, f"{ROOT}/art/clips.py", who], capture_output=True, text=True, check=True).stdout.split()
    old = json.load(open(kept)) if os.path.exists(kept) else {}
    out = {}
    for c in sorted(known):
        if os.path.exists(f"{raw}/{c}.json"):
            d = json.load(open(f"{raw}/{c}.json"))
            whole[c] = json.loads(json.dumps(d))
            d["anchors"] = [{k: v for k, v in a.items() if k in ("dur", "joints") or (isinstance(v, list) and len(v) == 2)} for a in d["anchors"]]
            if "paper" in d:                         # from here on only the finished drawing counts
                d["window"] = d.pop("paper")
            out[c] = d
        elif c in old:
            out[c] = old[c]
    if out and out != old:
        os.makedirs(os.path.dirname(kept), exist_ok=True)
        with open(kept, "w") as f:
            f.write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in out.items()) + "\n}\n")
    return out


def running(path):
    """The pictures of something that runs (art/weapons/arm.py): [(crop, x, y)]."""
    from PIL import Image
    import cv2
    im = Image.open(path)
    x, y, h = json.loads(im.text["place"])
    im, out = np.asarray(im.convert("RGBA")), []
    for t in range(im.shape[0] // h):
        c = im[t * h:(t + 1) * h].astype(np.float32) / 255
        a = c[..., 3] > 1 / 255
        ys, xs = np.where(a.any(1))[0], np.where(a.any(0))[0]
        y0, y1, x0, x1 = (ys[0], ys[-1] + 1, xs[0], xs[-1] + 1) if len(ys) else (0, 1, 0, 1)
        c = c[y0:y1, x0:x1]
        blur = cv2.blur(np.dstack([c[..., :3] * c[..., 3:], c[..., 3]]), (5, 5))
        rgb = np.where(c[..., 3:] > 0.004, c[..., :3], blur[..., :3] / np.maximum(blur[..., 3:], 1e-4))
        out.append(((np.clip(np.dstack([rgb, c[..., 3]]), 0, 1) * 255 + 0.5).astype(np.uint8), x + int(x0), y + int(y0)))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("name", help="hero, or the name of an enemy")
    ap.add_argument("--raw", help="folder with the raw passes, if not build/raw/<name>")
    ap.add_argument("--out", help="folder for the finished sheet, if not game/art/<name>")
    ap.add_argument("--workers", type=int, default=min(8, max(1, (os.cpu_count() or 4) - 1)))
    ap.add_argument("--page", type=int, default=2048)
    a = ap.parse_args()
    os.chdir(ROOT)
    a.raw, a.out, opts = a.raw or f"build/raw/{a.name}", a.out or f"game/art/{a.name}", ROUGH
    clips = [c for c in poses(a.name, a.raw).values() if c["name"] != "parts"]      # "parts" only feeds chunks.py
    if not clips:
        raise SystemExit(f"Nothing in {a.raw} yet. Run: art/render.sh {a.name}")
    jobs, where = [], []
    for c in clips:
        x0, z0, x1, z1 = c["window"]
        size = (round((z1 - z0) * c["px"]), round((x1 - x0) * c["px"]))
        for i in range(c["count"]):
            over = f"art/paintover/{a.name}/{c['name']}_{i:02d}.png"
            jobs.append((f"{a.raw}/{c['name']}_{i:02d}.exr", c["ss"], opts, over, f"build/ink/{a.name}/{c['name']}_{i:02d}.npz", size, whole.get(c["name"], c), i))
            where.append((c, i))
    with ProcessPoolExecutor(a.workers) as ex:
        ims = list(ex.map(one, jobs, chunksize=2))
    turns = {}                                       # small pictures that lie over a drawing and take turns: a running chain
    for k, j in enumerate(jobs):
        f = j[3][:-4] + ".runs.png"
        if os.path.exists(f):
            turns[k] = list(range(len(ims), len(ims) + len(more := running(f))))
            ims += more

    late = set()
    for k, (c, i) in enumerate(where):
        t = sum(q["dur"] for q in c["anchors"][:i])
        u, v = LATE.get(a.name, {}).get(c["name"], (0, 0))
        if u <= t < v:
            late |= {k, *turns.get(k, [])}

    # Shelf packing, tallest first. What is read later begins a page of its own.
    pad, P = 4, a.page                               # room enough that neighbours never leak in when drawn small
    order = sorted(range(len(ims)), key=lambda k: (k in late, -ims[k][0].shape[0]))
    pages, spots = [], {}
    x = y = shelf = 0
    page, first = -1, 0
    for k in order:
        h, w = ims[k][0].shape[:2]
        if k in late and not first:
            first, y = page + 1, P
        if w + pad > P or h + pad > P:
            raise SystemExit(f"frame {jobs[k][0] if k < len(jobs) else k} is {w}x{h}, larger than a {P} page")
        if page < 0 or x + w + pad > P:
            x, y = 0, y + shelf
            shelf = 0
        if page < 0 or y + h + pad > P:
            pages.append(np.zeros((P, P, 4), np.uint8))
            page += 1
            x = y = shelf = 0
        pages[page][y:y + h, x:x + w] = ims[k][0]
        spots[k] = (page, x, y, w, h)
        x += w + pad
        shelf = max(shelf, h + pad)

    os.makedirs(a.out, exist_ok=True)
    import cv2
    names = []
    for i, pg in enumerate(pages):
        used = max(s[2] + s[4] for s in spots.values() if s[0] == i)
        pg = pg[:min(P, (used + 7) // 4 * 4)]
        fn = f"{a.name}_{i}.png"
        names.append(fn)
        # Godot may be open and watching: never leave a gap where the picture is missing, and leave equal pictures alone.
        old = cv2.imread(f"{a.out}/{fn}", cv2.IMREAD_UNCHANGED)
        new = cv2.cvtColor(pg, cv2.COLOR_RGBA2BGRA)
        if old is None or old.shape != new.shape or (old != new).any():
            cv2.imwrite(f"{a.out}/.{fn}", new, [cv2.IMWRITE_PNG_COMPRESSION, 9])
            os.replace(f"{a.out}/.{fn}", f"{a.out}/{fn}")
    for f in glob.glob(f"{a.out}/{a.name}_*.png"):
        if os.path.basename(f) not in names and not f.endswith("_chunks.png"):
            os.remove(f)                             # a page left over from a bigger sheet
    out = dict(px=clips[0]["px"], pages=names, clips={})
    if a.name in LATE:
        out.update(late=first or len(names), small=True)
    for k, (c, i) in enumerate(where):
        cl = out["clips"].setdefault(c["name"], dict(loop=c["loop"], events=c["events"], frames=[]))
        pg, sx, sy, w, h = spots[k]
        x0, z0, x1, z1 = c["window"]
        fr = dict(p=pg, r=[sx, sy, w, h], o=[round(ims[k][1] + x0 * c["px"], 2), round(ims[k][2] - z1 * c["px"], 2)],
                  d=c["anchors"][i]["dur"])
        if k in turns:
            fr["t"] = [[*spots[q], round(ims[q][1] + x0 * c["px"], 2), round(ims[q][2] - z1 * c["px"], 2)] for q in turns[k]]
        for key, v in c["anchors"][i].items():
            if isinstance(v, list):
                fr[key] = [round(v[0], 3), round(-v[1], 3)]   # cells, y down
        if "joints" in c["anchors"][i]:                   # for the pieces it falls into: x, y of every joint, in the order of the list
            out.setdefault("joints", list(c["anchors"][i]["joints"]))
            fr["j"] = [q for n in out["joints"] for v in [c["anchors"][i]["joints"][n]] for q in (round(v[0], 2), round(-v[1], 2))]
        cl["frames"].append(fr)
    json.dump(out, open(f"{a.out}/.{a.name}.json", "w"), separators=(",", ":"))
    os.replace(f"{a.out}/.{a.name}.json", f"{a.out}/{a.name}.json")
    print(a.name, len(jobs), "frames on", len(pages), "pages")
    rough = [f"{c['name']} {i}" for (c, i), j in zip(where, jobs) if not os.path.exists(j[3])]
    print("no finished drawing yet, shown as the rough model:" if rough else "every pose has its finished drawing", ", ".join(rough))
    godot.refresh(a.out)


if __name__ == "__main__":
    main()
