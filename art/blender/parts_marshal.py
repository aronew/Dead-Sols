"""The Marshal in pieces: every piece he bursts into, alone and with nothing in front of it, for art/ink/chunks.py.

  blender -b art/source/marshal.blend -P art/blender/parts_marshal.py -- build/raw/marshal_parts
  python3 art/blender/parts_marshal.py build/raw/marshal_parts          inks them -> art/paintover/marshal/parts_NN.png

The pose is the first drawing of idle, so the joints of parts_NN are those of idle_NN's first drawing (chunks.py takes them from there).
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = [                                                # from the back to the front: which objects belong to it
    ("fan", r"plate\d|rim\d|side\d|cap[01]$|pin$|collar_$"),
    ("blade", r"steel|spine|shine|edge$|groove|cheek|guard|notch|grip|pommel"),
    ("arm_far", r"armF|sleeveF|glovecuffF|fistF|knuckleF"),
    ("leg_far", r"trouserF|wrapF"),
    ("boot_far", r"bootlegF|bootcuffF|bootF|heelF"),
    ("skirt", r"skirt"),
    ("leg", r"trouserN|wrapN|seat|belt"),
    ("boot", r"bootlegN|bootcuffN|bootN|heelN"),
    ("torso", r"coat$|suit|belly|bone|breast|border|collar$|collaredge|collarfront|socket"),
    ("lamp", r"ring|bezel|lamp"),
    ("head", r"skull|ear|nose|brow|chin|lip|cap$|lock|nape|seam|slit|spike|neck"),
    ("arm", r"armN|sleeveN|glovecuffN|fistN|knuckleN"),
]

if __name__ == "__main__" and "bpy" not in sys.modules and "--" not in sys.argv:
    sys.path[0] = HERE + "/../ink"                       # not this folder: it has a platform.py
    import cv2
    import numpy as np
    import ink
    import pack
    for k, (n, _) in enumerate(PARTS):
        im = ink.ink(ink.read_passes(f"{sys.argv[1]}/parts_{k:02d}.exr"), 3, **pack.ROUGH)
        im = np.clip(im * 255 + .5, 0, 255).astype(np.uint8)
        cv2.imwrite(f"{HERE}/../paintover/marshal/parts_{k:02d}.png", cv2.cvtColor(im, cv2.COLOR_RGBA2BGRA))
        print(k, n, im.shape)
elif __name__ == "__main__":
    import json

    import bpy
    sys.path.insert(0, HERE)
    import inkmat as im
    out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
    x0, z0, x1, z1 = -2.5, -58 / 144, 483 / 144, 735 / 144              # the window of his line in art/render.sh, in whole pixels
    im.ink_everything()
    im.setup_render(round((x1 - x0) * 144) * 3, round((z1 - z0) * 144) * 3, 432, ((x0 + x1) / 2, (z0 + z1) / 2), threads=1)
    sc = bpy.context.scene
    sc.frame_set(json.loads(sc["clip_index"])["idle"]["start"])
    meshes = [o for o in sc.objects if o.type == "MESH" and not o.hide_render]
    for o in meshes:
        for m in o.modifiers:
            if m.type == "BOOLEAN":                      # the whole blade, also what stands in the floor
                m.show_render = m.show_viewport = False
    for k, (n, what) in enumerate(PARTS):
        mine = [o for o in meshes if re.match(what, o.name)]
        for o in meshes:
            o.hide_render = o not in mine
        sc.render.filepath = f"{out}/parts_{k:02d}.exr"
        bpy.ops.render.render(write_still=True)
        print("PART", k, n, len(mine), flush=True)
