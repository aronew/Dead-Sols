"""Renders one parallax layer of a room as a grid of data-pass tiles.

art/paint.sh runs this. To look at a layer in Blender and add things of your own to it, save it first:
  blender -b -P art/blender/paint.py -- noon_grave near --blend art/source/noon_grave_near.blend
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
ap.add_argument("--out")
ap.add_argument("--px", type=int, default=72)
ap.add_argument("--ss", type=int, default=3)
ap.add_argument("--tile", type=int, default=900)
ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--blend")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

room = importlib.import_module(a.room)


def mine(path):
    """What somebody added by hand: the collection MINE of the layer's Blender file. Everything else in that file is
    rebuilt from the scripts, so hand-made things survive any change to the room's shape."""
    col = None
    if os.path.exists(path):
        with bpy.data.libraries.load(os.path.abspath(path)) as (src, dst):
            dst.collections = [c for c in src.collections if c == "MINE"]
        col = dst.collections[0] if dst.collections else None
        for lib in list(bpy.data.libraries):      # everything has been copied; let go of the file, so it can be saved again
            bpy.data.libraries.remove(lib)
    col = col or bpy.data.collections.new("MINE")
    bpy.context.scene.collection.children.link(col)
    if len(col.all_objects):
        print(f"{a.layer}: {len(col.all_objects)} things added by hand", flush=True)
    return col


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
made = K.build(a.layer, shear)
mine(f"art/source/{a.room}_{a.layer}.blend")
print(f"{a.layer}: {len(K.f)} faces, built in {time.time() - t:.1f}s", flush=True)
if a.blend:
    im.setup_render(1920, 1080, 72, (w / 2, h / 2))
    made.hide_select = True                   # so that clicks reach your own things, not the whole layer
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection.children["MINE"]
    im.save_for_editing(a.blend, f"""The {a.layer} layer of {a.room}, seen the way the game sees it. One unit is one cell.

Add your own things to the collection MINE (it is selected, so new objects land there). Ordinary materials are fine: the Base Color, or the picture plugged into it, becomes the flat colour. Shadow and ink lines are made for you. Save, then run in the project folder:

  LAYERS={a.layer} art/paint.sh {a.room}                 (DRAFT=1 in front of it for a quick look)

Everything outside MINE is only here to look at. It is built by {a.layer}() in art/blender/{a.room}.py and made again every time. When the room has changed, this brings the file up to date and keeps MINE:

  blender -b -P art/blender/paint.py -- {a.room} {a.layer} --blend art/source/{a.room}_{a.layer}.blend
""")
    if not a.out:
        sys.exit()
im.ink_everything()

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
