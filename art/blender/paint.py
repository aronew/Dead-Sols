"""Renders one parallax layer of a room as a grid of data-pass tiles.

  blender -b -P art/blender/paint.py -- noon_grave near --out build/raw/noon_grave --px 108 --ss 2
"""
import argparse
import importlib
import json
import math
import os
import sys
import time

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inkmat as im  # noqa: E402
import kit  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("room")
ap.add_argument("layer")
ap.add_argument("--out", required=True)
ap.add_argument("--px", type=int, default=72)
ap.add_argument("--ss", type=int, default=3)
ap.add_argument("--tile", type=int, default=900)
ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--blend")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

room = importlib.import_module(a.room)
if a.layer == "props":
    w, h, slots = room.props_sheet()
    fn, sx, sy, shear = room.props, 0, 0, 0.0
else:
    fn, sx, sy, shear = room.LAYERS[a.layer]
    w, h = room.size(sx, sy)
    slots = None
im.clean_scene()
t = time.time()
K = kit.Kit(seed=sum(map(ord, a.layer)))
K.shear = shear
fn(K, w, h)
ex = 0                    # output pixels painted past each end of the composition, for wide windows
if slots is None:
    room.ends(K, a.layer, w)
    ex = math.ceil(room.extra(sx) * a.px)
K.build(a.layer, shear)
print(f"{a.layer}: {len(K.f)} faces, built in {time.time() - t:.1f}s", flush=True)
if a.blend:
    im.setup_render(1920, 1080, 72, (w / 2, h / 2))
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend), compress=True)

W, H = math.ceil(w * a.px) + 2 * ex, math.ceil(h * a.px)
pad = 12   # output pixels of overlap so line widths and hatching meet cleanly
out = f"{a.out}/{a.layer}"
os.makedirs(out, exist_ok=True)
tiles = []
for ty in range(0, H, a.tile):
    for tx in range(0, W, a.tile):
        tw, th = min(a.tile, W - tx), min(a.tile, H - ty)
        x0, y0, x1, y1 = tx - pad, ty - pad, tx + tw + pad, ty + th + pad
        im.setup_render((x1 - x0) * a.ss, (y1 - y0) * a.ss, a.px * a.ss,
                        (((x0 + x1) / 2 - ex) / a.px, h - (y0 + y1) / 2 / a.px), threads=a.threads)
        f = f"{out}/t_{len(tiles):03d}.exr"
        bpy.context.scene.render.filepath = os.path.abspath(f)
        bpy.ops.render.render(write_still=True)
        tiles.append(dict(file=f, x=tx, y=ty, w=tw, h=th))
json.dump(dict(layer=a.layer, px=a.px, ss=a.ss, pad=pad, ex=ex, w=W, h=H, cells=[w, h], scroll=[sx, sy], tiles=tiles, props=K.props, slots=slots), open(f"{out}/layer.json", "w"))
print(f"{a.layer}: {len(tiles)} tiles in {time.time() - t:.1f}s", flush=True)
