"""Writes art/redraw/momo_bends.json: which drawing of Momo every picture is bent out of, and where her bones and her hair are, in the drawing and in the picture.

  blender -b --factory-startup -P art/blender/bends_momo.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_momo as C  # noqa: E402
import momo as M  # noqa: E402
import rig  # noqa: E402
from mathutils import Vector  # noqa: E402

up = lambda bone, l: (lambda T: T[bone] @ Vector((0, l, 0)))
# hair, sleeves, pouches: from the joint they swing on to their end, in the pixels of the design
def hang(name, x, y):
    at = M.SWING[name][1]
    p = M._spot(at).inverted() @ Vector((M.px(x, y)[0], at[1], M.px(x, y)[1]))
    return (lambda T: T[name].translation), (lambda T: T[name] @ p)


BONES = [(up("hips", 0), up("hips", .12)), (up("spine", 0), up("spine", .22)), (up("chest", .02), up("chest", .36)), (up("neck", 0), up("neck", .115)), (up("head", .03), up("head", .34)),
         (up("uarmN", 0), up("uarmN", .355)), (up("farmN", 0), up("farmN", .325)), (up("handN", 0), up("palmN", .14)),
         (up("thighN", .08), up("thighN", .46)), (up("shinN", .02), up("shinN", .40)), (lambda T: T["footN"].translation, up("footN", .16)),
         (up("thighF", .08), up("thighF", .46)), (up("shinF", .02), up("shinF", .40)), (lambda T: T["footF"].translation, up("footF", .24)),
         hang("maneB", 226, 70), hang("maneC", 206, 158), hang("tuft", 346, 22), hang("curl", 456, 128), hang("slA", 386, 700), hang("slB", 482, 706), hang("bagN", 252, 700), hang("bagF", 520, 676)]


def places(p):
    T = rig.solve(p, M.D)
    return [[round(c, 4) for q in (a(T), b(T)) for c in (q.x, q.z)] for a, b in BONES]


out = {"keys": {w: places({**M.MORE, **C.B[w]}) for w in C.B}, "pictures": {}}
for name, who in C.SHOWN.items():
    c = C.CLIPS[name]
    for i, (t, _) in enumerate(c.frames):
        out["pictures"][f"{name}_{i:02d}"] = [who[i], t, places(c.pose(t))]
f = os.path.join(HERE, "..", "redraw", "momo_bends.json")
with open(f, "w") as h:
    h.write('{"keys": {\n' + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in out["keys"].items()) + '},\n"pictures": {\n'
            + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in out["pictures"].items()) + "}}\n")
far = {}
for k, (w, t, p) in out["pictures"].items():
    far[k] = max(((a[i] - b[i]) ** 2 + (a[i + 1] - b[i + 1]) ** 2) ** .5 for a, b in zip(p, out["keys"][w]) for i in (0, 2))
print("bends:", len(far), "pictures; farthest:", sorted(((round(v, 3), k) for k, v in far.items()), reverse=True)[:14])
