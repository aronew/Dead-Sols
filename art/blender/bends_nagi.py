"""Writes art/redraw/nagi_bends.json: which drawing of the sheets every drawing of Nagi is bent out of (clips_nagi.py: SHOWN), and where her joints and her hair are in all of them.

  blender -b --factory-startup -P art/blender/bends_nagi.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clips_nagi as C  # noqa: E402
import nagi as N  # noqa: E402
import rig  # noqa: E402

BONES = [("hips", 0), ("hips", .12), ("spine", 0), ("spine", .2), ("chest", .18), ("chest", .30), ("neck", 0), ("head", 0), ("head", .12), ("head", .30), ("uarmN", 0), ("uarmN", .17), ("farmN", 0), ("farmN", .16), ("handN", 0),
         ("palmN", .09), ("uarmF", 0), ("uarmF", .17), ("farmF", 0), ("farmF", .16), ("handF", 0), ("palmF", .09), ("palmF", .2), ("thighN", .06), ("thighN", .26), ("shinN", 0), ("shinN", .28), ("shoeN", 0), ("shoeN", .2), ("thighF", .06),
         ("thighF", .26), ("shinF", 0), ("shinF", .28), ("shoeF", 0), ("shoeF", .2)]
ORDER = list(C.SHEET)
out = {}
for name, c in C.CLIPS.items():
    for i, (t, _) in enumerate(c.frames):
        P = c.pose(t)
        T = rig.solve(P, N.D)
        w = [T[b] @ N.Vector((0, l, 0)) for b, l in BONES]
        two = lambda p: [round(p[0], 4), round(p[2], 4)]
        nm = f"{name}_{i:02d}"
        out[nm] = dict(like="sheet_%02d" % ORDER.index(C.SHOWN[name][i]), lid=P["lid"], body=[two(p) for p in w],
                       hair=[[round(P[f"h{k}{r}x"], 4), round(P[f"h{k}{r}z"], 4)] for k in range(C.K) for r in range(C.R)] + [[round(P[f"l{s}{r}x"], 4), round(P[f"l{s}{r}z"], 4)] for s in "NF" for r in range(N.LOCK)])
f = os.path.join(HERE, "..", "redraw", "nagi_bends.json")
open(f, "w").write("{\n" + ",\n".join(f"{json.dumps(k)}: {json.dumps(v, separators=(',', ':'))}" for k, v in out.items()) + "\n}\n")
far = {k: max(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** .5 for q in ("body", "hair") for a, b in zip(d[q], out[d["like"]][q])) for k, d in out.items()}
print("bends:", len(out) - len(ORDER), "drawings out of", len(ORDER), "on the sheets")
print("farthest:", sorted(((round(v, 3), k, ORDER[int(out[k]["like"][-2:])]) for k, v in far.items()), reverse=True)[:16])
