"""Writes every shape of an open place to build/raw/<name>/place.npz, for art/ink/place.py.

  blender -b art/source/station.blend -P art/blender/place_export.py -- station
"""
import json
import os
import sys

import bmesh
import bpy
import numpy as np

SHADOW = (0.44, 0.42, 0.58)          # shadow tone of an ordinary Blender material: lit colour times this, in linear light


def _hex(c):
    c = [max(0.0, min(1.0, v)) for v in c]
    return "#" + "".join(f"{round(255 * (1.055 * v ** (1 / 2.4) - 0.055 if v > 0.0031308 else 12.92 * v)):02x}" for v in c)


def _base(m):
    """The colour of an ordinary material."""
    if m and m.use_nodes and m.node_tree:
        for n in m.node_tree.nodes:
            if n.type == "BSDF_PRINCIPLED":
                return n.inputs["Base Color"].default_value[:3]
    return m.diffuse_color[:3] if m else (0.6, 0.6, 0.6)


def write(name, path, says, known):
    dg = bpy.context.evaluated_depsgraph_get()
    V, L, start, mat, smooth, owner = [], [], [0], [], [], []
    E, EF, EW, EO = [], [], [], []
    objects, names, extra, figures = [], [], {}, []
    for ob in bpy.context.scene.objects:
        if "figure" in ob and not ob.hide_render:         # a drawing (Place.hologram, Place.figure): art/ink/figures.py makes its shapes from its file
            at, _, size = ob.matrix_world.decompose()
            figures.append(dict(name=ob.name, figure=ob["figure"], at=at[:], high=float(ob.get("high", 1.0)) * size.z, fog=float(ob.get("fog", 0.0)),
                                reads=int(ob.get("reads", 0)), front=int(ob.get("front", 0)), colours=ob.get("colours", ""), goes=[float(q) for q in ob.get("goes", [])],
                                spin=float(ob["spin"]) if "spin" in ob else None, angle=float(ob.get("angle", 0.0)), rings=int(ob.get("rings", 1)), column=[float(q) for q in ob["column"]] if "column" in ob else None,
                                rows={t: ob[t] for t in ("dark", "deep", "mid", "light", "line") if t in ob}, **({"only": ob["only"]} if ob.get("only") else {}), **{k: ob[k] if k not in ("near", "starts") else [float(q) for q in ob[k]] for k in ("when", "near", "soft", "starts") if k in ob}))
            continue
        if ob.type not in ("MESH", "CURVE", "SURFACE", "FONT", "META") or ob.hide_render:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        if me is None:
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        bm.transform(ob.matrix_world)
        if ob.matrix_world.determinant() < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bm.verts.index_update(); bm.faces.index_update()
        ink = bm.edges.layers.float.get("ink")
        v0, f0, oid = len(V), len(mat), len(objects)
        V += [v.co[:] for v in bm.verts]
        keys = []
        for s in (ob.material_slots or [None]):
            m = s.material if s else None
            k = m.name.split(".")[0] if m else "plain"
            if k not in known:
                k = f"{k}*"                       # not in the palette: take the colour from the material itself
                c = _base(m)
                extra[k] = [_hex(c), _hex([a * b for a, b in zip(c, SHADOW)])]
            if k not in names:
                names.append(k)
            keys.append(names.index(k))
        for f in bm.faces:
            L += [v0 + v.index for v in f.verts]
            start.append(len(L)); smooth.append(f.smooth); owner.append(oid)
            mat.append(keys[min(f.material_index, len(keys) - 1)])
        for e in bm.edges:
            lf = [f0 + f.index for f in e.link_faces]
            w = e[ink] if ink else 0.0
            if not lf and w == 0.0:
                w = 0.6
            E.append((v0 + e.verts[0].index, v0 + e.verts[1].index)); EO.append(oid); EW.append(w)
            EF.append((lf[0] if lf else -1, lf[1] if len(lf) == 2 else (-1 if len(lf) < 2 else lf[-1])))
        objects.append(dict(name=ob.name, fog=float(ob.get("fog", 0.0)), line=float(ob.get("line", 1.0)), sun=int(ob.get("sun", 1)),
                            cast=int(ob.get("cast", 1)), floor=int(ob.get("floor", 0)), tuck=int(ob.get("tuck", 0)), draw=int(ob.get("draw", 1)), clean=int(ob.get("clean", 0)), reads=int(ob.get("reads", 0)), when=int(ob.get("when", 0)),
                            turn=[float(q) for q in ob.get("turn", [])], **({"only": ob["only"]} if ob.get("only") else {}), **({"cover": 1} if ob.get("cover") else {})))      # only: what only open water shows, or only the air. cover: it hides a secret place
        bm.free(); ev.to_mesh_clear()
    used = {names[m] for m in mat}                    # parts that are only lines have no material
    extra = {k: v for k, v in extra.items() if k in used}
    os.makedirs(os.path.dirname(path), exist_ok=True)
    np.savez_compressed(path, V=np.array(V, np.float32), L=np.array(L, np.int32), start=np.array(start, np.int32), mat=np.array(mat, np.int32),
                        smooth=np.array(smooth, bool), owner=np.array(owner, np.int32), E=np.array(E, np.int32).reshape(-1, 2),
                        EF=np.array(EF, np.int32).reshape(-1, 2), EW=np.array(EW, np.float32), EO=np.array(EO, np.int32),
                        info=json.dumps(dict(name=name, says=says, objects=objects, materials=names, extra=extra, figures=figures)))
    print(f"{len(objects)} parts, {len(mat)} faces, {len(E)} edges" + (f", {len(figures)} figures" if figures else ""))


if __name__ == "__main__":
    name = sys.argv[sys.argv.index("--") + 1]
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    says = json.loads(bpy.context.scene["place"])
    write(name, f"{root}/build/raw/{name}/place.npz", says, set(json.load(open(f"{root}/game/art/{says['palette']}/palette.json"))["colours"]))
