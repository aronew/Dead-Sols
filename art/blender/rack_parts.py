"""The metal the Rackmother bursts into, each thing by itself, as she stands in the first drawing of idle, for art/chunks/rack.json.

  blender -b --factory-startup -P art/blender/rack_parts.py      then      python3 art/blender/rack_parts.py
The first renders rack and prybar without her, the second inks them and lays her two back hands beside them: art/paintover/rack/part*_00.png
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW, OUT = f"{ROOT}/build/raw/rack_parts", f"{ROOT}/art/paintover/rack"
ONLY = dict(partrack="rack", partbar="bar")
PX, SS = 144, 3
sys.path = [f"{ROOT}/art/ink"] + [p for p in sys.path if os.path.abspath(p or ".") != HERE]     # platform.py here would hide Python's own


def render():
    sys.path.insert(0, HERE)
    import bpy
    import clips_rack
    import inkmat as im
    import rack
    import rig
    os.makedirs(RAW, exist_ok=True)
    x0, z0, x1, z1 = json.load(open(f"{OUT}/poses.json"))["idle"]["window"]
    im.clean_scene()
    arm, rest, parent, D = rack.build()
    rig.key_clip(arm, rest, parent, clips_rack.CLIPS["idle"], D, 1)
    im.setup_render(round((x1 - x0) * PX) * SS, round((z1 - z0) * PX) * SS, PX * SS, ((x0 + x1) / 2, (z0 + z1) / 2), threads=2)
    bpy.context.scene.frame_set(1)
    for name, bone in ONLY.items():
        for ob in bpy.data.objects:
            if ob.type == "MESH":
                ob.hide_render = {g.name for g in ob.vertex_groups} != {bone}
        bpy.context.scene.render.filepath = f"{RAW}/{name}.exr"
        bpy.ops.render.render(write_still=True)


def finish():
    import cv2
    import ink
    import numpy as np
    from machine import LINE
    for name in ONLY:
        ink.save(f"{OUT}/{name}_00.png", ink.ink(ink.read_passes(f"{RAW}/{name}.exr"), SS, **LINE))
    whole = cv2.imread(f"{OUT}/partrack_00.png", cv2.IMREAD_UNCHANGED)
    idle = json.load(open(f"{OUT}/poses.json"))["idle"]
    x0, _, _, z1 = idle["window"]
    for name, pic, post, off in (("partnear", "rest_m_05", "postN", (-.50, .33)), ("partfar", "rest_p_01", "postF", (.50, .35))):
        hand = cv2.imread(f"{ROOT}/art/paintover/rackhand/{pic}.png", cv2.IMREAD_UNCHANGED)
        at = idle["anchors"][0][post]
        x, y = round((at[0] + off[0] - x0) * PX - hand.shape[1] / 2), round((z1 - at[1] - off[1]) * PX - hand.shape[0] / 2)
        out = np.zeros_like(whole)
        a, b = max(0, -y), max(0, -x)
        h, w = min(hand.shape[0], out.shape[0] - y) - a, min(hand.shape[1], out.shape[1] - x) - b
        out[y + a:y + a + h, x + b:x + b + w] = hand[a:a + h, b:b + w]
        cv2.imwrite(f"{OUT}/{name}_00.png", out)


if "bpy" in sys.modules or sys.argv[0].endswith("blender"):
    render()
elif __name__ == "__main__":
    finish()
