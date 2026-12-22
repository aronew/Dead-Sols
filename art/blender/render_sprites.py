"""Renders a character's clips as raw data passes, ready for art/ink/pack.py.

  blender -b -P art/blender/render_sprites.py -- hero --out build/raw/hero [--clips idle,run] [--px 144] [--ss 3]
  blender -b -P art/blender/render_sprites.py -- hero --blend art/source/hero.blend     (save the editable scene)
  blender -b art/source/hero.blend -P art/blender/render_sprites.py -- hero --use-open --out ...  (render YOUR edits)
"""
import argparse
import importlib
import json
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inkmat as im  # noqa: E402
import rig  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("who")
ap.add_argument("--out")
ap.add_argument("--clips", default="")
ap.add_argument("--px", type=int, default=144, help="pixels per cell in the final sprite")
ap.add_argument("--ss", type=int, default=3, help="supersampling for the ink step")
ap.add_argument("--blend")
ap.add_argument("--use-open", action="store_true")
ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--window", default="-2.3,-0.45,2.5,3.1", help="x0,z0,x1,z1 in cells")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

model = importlib.import_module(a.who)
simple = hasattr(model, "pose")   # props animated by a plain function instead of the humanoid rig
clips = model.CLIPS if simple else importlib.import_module("clips_" + a.who).CLIPS
names = [c for c in a.clips.split(",") if c] or list(clips)

if a.use_open:
    meta = json.loads(bpy.context.scene["clip_index"])
elif simple:
    im.clean_scene()
    obs, meta, f = model.build(), {}, 1
    for n in (list(clips) if a.blend else names):
        c = clips[n]
        for i in range(c["n"]):
            model.pose(obs, f + i, **c["f"](i))
        meta[n] = dict(start=f, count=c["n"], loop=c["loop"], events={}, anchors=[dict(t=i * c["dur"], dur=c["dur"]) for i in range(c["n"])])
        bpy.context.scene.timeline_markers.new(n, frame=f)
        f += c["n"] + 2
    bpy.context.scene["clip_index"] = json.dumps(meta)
else:
    im.clean_scene()
    arm, rest, parent, D = model.build()
    meta, f = {}, 1
    for n in (list(clips) if a.blend else names):
        c = clips[n]
        anchors = rig.key_clip(arm, rest, parent, c, D, f)
        meta[n] = dict(start=f, count=len(c.frames), loop=c.loop, events=c.events, anchors=anchors)
        bpy.context.scene.timeline_markers.new(n, frame=f)
        f += len(c.frames) + 2
    bpy.context.scene.frame_start, bpy.context.scene.frame_end = 1, f
    bpy.context.scene["clip_index"] = json.dumps(meta)

x0, z0, x1, z1 = map(float, a.window.split(","))
scale = a.px * a.ss
w, h = int((x1 - x0) * a.px) * a.ss, int((z1 - z0) * a.px) * a.ss
im.setup_render(w, h, scale, ((x0 + x1) / 2, (z0 + z1) / 2), threads=a.threads)
sc = bpy.context.scene

if a.blend:
    os.makedirs(os.path.dirname(a.blend), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend), compress=True)
    print("saved", a.blend)

if a.out:
    os.makedirs(a.out, exist_ok=True)
    for n in names:
        m = meta[n]
        for i in range(m["count"]):
            sc.frame_set(m["start"] + i)
            sc.render.filepath = os.path.abspath(f"{a.out}/{n}_{i:02d}.exr")
            bpy.ops.render.render(write_still=True)
        json.dump(dict(name=n, px=a.px, ss=a.ss, window=[x0, z0, x1, z1], **m), open(f"{a.out}/{n}.json", "w"))
        print("clip", n, m["count"], flush=True)
