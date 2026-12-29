"""Renders a character's clips as raw data passes, ready for art/ink/pack.py.

art/render.sh runs this. It does two different things:
  blender -b -P art/blender/render_sprites.py -- hero --blend art/source/hero.blend      builds the Blender file from the scripts
  blender -b art/source/hero.blend -P art/blender/render_sprites.py -- hero --use-open --out build/raw/hero [--clips idle,run]
"""
import argparse
import importlib
import json
import math
import os
import sys

import bpy
from mathutils import Vector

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
ap.add_argument("--quick", action="store_true", help="only a look at the poses: skip the second render for the redraw step")
ap.add_argument("--data", action="store_true", help="no pictures at all, only write each clip's .json again")
ap.add_argument("--share", default="0/1", help="k/n: renders only every n-th drawing, starting with number k, so that several Blenders can share the work")
ap.add_argument("--window", default="-2.3,-0.45,2.5,3.1", help="x0,z0,x1,z1 in cells")
ap.add_argument("--paper", help="the same for the finished drawing, if a weapon that is laid in later reaches further than the body")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:])

here = os.path.dirname(os.path.abspath(__file__))
model = importlib.import_module(a.who + "_figure" * os.path.exists(f"{here}/{a.who}_figure.py"))      # a name that Python has already given away (marshal)
simple = hasattr(model, "pose")   # props animated by a plain function instead of the humanoid rig
clips = model.CLIPS if simple else importlib.import_module("clips_" + a.who).CLIPS
names = [c for c in a.clips.split(",") if c] or list(clips)

if a.use_open:
    meta = json.loads(bpy.context.scene["clip_index"])
    names = [c for c in names if c in meta] if not a.clips else names
    for c in names:
        if c not in meta:
            sys.exit(f"This file has no clip called {c}. It has: {', '.join(meta)}")
    im.ink_everything()
elif simple:
    im.clean_scene()
    obs, meta, f = model.build(), {}, 1
    for n in (list(clips) if a.blend else names):
        c = clips[n]
        for i in range(c["n"]):
            model.pose(obs, f + i, **c["f"](i))
        holds = c["dur"] if isinstance(c["dur"], (list, tuple)) else [c["dur"]] * c["n"]                    # one number, or one for every drawing
        named = getattr(model, "points", lambda **k: {})                                                   # places the game wants to know
        meta[n] = dict(start=f, count=c["n"], loop=c["loop"], events=c.get("events", {}), anchors=[dict(t=sum(holds[:i]), dur=holds[i], **named(**c["f"](i))) for i in range(c["n"])])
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
    bpy.context.scene["blade"] = D.get("blade", 1.45)
    getattr(model, "clipped", lambda meta: None)(meta)                # what a figure wants to set for some of its clips only
    bpy.context.scene["apart"] = ",".join(D.get("apart", ()))       # left out of the picture that gets painted over
    bpy.context.scene["lone"] = int(D.get("lone", 0))                # a third picture with only those parts, for fit.py (steel)
    bpy.context.scene["exact"] = ",".join(D.get("exact", D.get("apart", ())))      # drawn on top again, exactly
    bpy.context.scene["plates"] = json.dumps(D.get("plates", {}))     # weapons that are laid in afterwards: {plate: [bone, hands]}
    bpy.context.scene["points"] = json.dumps(D.get("points", {}))     # more places the game wants to know: {name: [bone, x, y, z]}


def anchors_now():
    """Where the scarf knot, the hand, the tip of the blade and so on are in this frame. Read from the bones, so they
    follow any pose made by hand."""
    arm = next((o for o in bpy.context.scene.objects if o.type == "ARMATURE" and "weapon" in o.pose.bones), None)
    if arm is None:                                    # a machine without bones: every empty called at_NAME is a place the game may ask for
        return {o.name[3:]: [round(o.matrix_world.translation.x, 4), round(o.matrix_world.translation.z, 4)] for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name.startswith("at_")}
    at = lambda b, y=0.0, x=0.0, z=0.0: arm.matrix_world @ arm.pose.bones[b].matrix @ Vector((x, y, z))
    pts = dict(neck=at("neck", 0.03), head=at("head", 0.18), hips=at("hips"), hand=at("weapon"), tip=at("weapon", bpy.context.scene["blade"]),
               footN=at("footN"), footF=at("footF"))
    for k, (b, x, y, z) in json.loads(bpy.context.scene.get("points", "{}")).items():
        pts[k] = at(b, y, x, z)
    out = {k: [round(v.x, 4), round(v.z, 4)] for k, v in pts.items()}
    for k in pts:                                                      # how far a tip is in front of the body, for swings that go round it
        if k.startswith("tip"):
            out["deep" if k == "tip" else k + "_deep"] = [round(pts["hips"].y - pts[k].y, 4), 0.0]
    # the joints: art/ink/parts.py cuts the body into pieces, and the game lays them where they are in the pose it dies in
    bones = arm.pose.bones
    joints = dict(neck=at("neck"), top=at("head", 0.36), waist=at("hips"), chest=at("chest"), grip=at("weapon"), tip=at("weapon", bpy.context.scene["blade"]))
    for t in "NF":
        joints.update({"shoulder" + t: at("uarm" + t), "elbow" + t: at("farm" + t), "wrist" + t: at("hand" + t), "hip" + t: at("thigh" + t),
                       "knee" + t: at("shin" + t), "ankle" + t: at("foot" + t), "toe" + t: at("foot" + t, 0.20)})
    if "shield" in bones:
        joints.update(shieldlow=at("shield", -0.6), shieldtop=at("shield", 0.6))
    out["joints"] = {k: [round(v.x, 3), round(v.z, 3)] for k, v in joints.items()}
    plates = json.loads(bpy.context.scene.get("plates", "{}"))
    if plates:                                             # where it is held, one cell along it, one cell towards its back: x, z and depth
        three = lambda v: [round(v.x, 4), round(v.z, 4), round(v.y, 4)]
        out["plates"] = {k: [three(at(b)), three(at(b, 1.0) - at(b)), three(at(b, 0.0, 0.0, -1.0) - at(b))] for k, (b, _) in plates.items()}
        out["hands"] = {k: h for k, (_, h) in plates.items()}
        out["fists"] = {t: three(at("hand" + t, 0.05)) for t in "NF"}
    return out


def exact_now(parts):
    """The parts the game draws exactly, such as a blade, as outlines: every corner as x, z and depth."""
    out, look = {}, bpy.context.evaluated_depsgraph_get()
    for o in parts:
        e = o.evaluated_get(look)
        m = e.to_mesh()
        out[o.name] = dict(points=[[round(v, 4) for v in (q.x, q.z, q.y)] for q in (e.matrix_world @ v.co for v in m.vertices)], faces=[list(f.vertices) for f in m.polygons])
        e.to_mesh_clear()
    return out


x0, z0, x1, z1 = map(float, a.window.split(","))
# Whole pixels only: then a wider window adds empty border and never moves the drawing, so paint-overs keep fitting.
x0, z0, x1, z1 = math.floor(x0 * a.px) / a.px, math.floor(z0 * a.px) / a.px, math.ceil(x1 * a.px) / a.px, math.ceil(z1 * a.px) / a.px
paper = [round(float(v) * a.px) / a.px for v in a.paper.split(",")] if a.paper else [x0, z0, x1, z1]
scale = a.px * a.ss
w, h = round((x1 - x0) * a.px) * a.ss, round((z1 - z0) * a.px) * a.ss
im.setup_render(w, h, scale, ((x0 + x1) / 2, (z0 + z1) / 2), threads=a.threads)
sc = bpy.context.scene

if a.blend:
    im.save_for_editing(a.blend, f"""Every clip of {a.who} is on this timeline, one drawing per frame. The markers name the clips.
Pose the bones, reshape the parts or change the colours, save, then run in the project folder:

  art/render.sh {a.who}                  (or only some clips: art/render.sh {a.who} {",".join(list(meta)[:2])})
  python3 art/ink/pack.py {a.who}

The first command renders this file, the second inks it and packs it for the game.

New parts: add any mesh and give it an ordinary material. Its Base Color becomes the flat colour. Shadow and ink lines are made for you.
To make a part move with a bone: select the part, shift-click the rig, switch to Pose Mode, click the bone, then press Ctrl P and choose Bone.

Keep the number of frames per clip. How long each drawing is held is set in art/blender/{"" if simple else "clips_"}{a.who}.py.
""")

if a.out:
    os.makedirs(a.out, exist_ok=True)
    # which flat colour stands for which material: the redraw step reads the parts of the model from it
    tone = lambda v: round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))
    with open(f"{a.out}/colours.{os.getpid()}", "w") as f:
        json.dump({m.name.partition("_")[2] or m.name: "#%02X%02X%02X" % tuple(tone(v) for v in m.diffuse_color[:3]) for m in bpy.data.materials if m.use_nodes}, f)
    os.replace(f"{a.out}/colours.{os.getpid()}", f"{a.out}/colours.txt")
    apart, exact = ([bpy.data.objects[k] for k in sc.get(key, "").split(",") if k in bpy.data.objects] for key in ("apart", "exact"))
    mine, of = map(int, a.share.split("/"))
    done, seen = 0, {}
    for n in names:
        m = meta[n]
        for i in range(m["count"]):
            sc.frame_set(m["start"] + i)
            m["anchors"][i].update(anchors_now())
            if exact:
                m["anchors"][i]["exact"] = exact_now(exact)
            done += 1
            if a.data or done % of != mine:
                continue
            if not sc.get("lone") or a.quick:                                       # else pack.py lays the two pictures below together
                sc.render.filepath = os.path.abspath(f"{a.out}/{n}_{i:02d}.exr")
                bpy.ops.render.render(write_still=True)
            if apart and not a.quick:                                          # once more without the parts that are never painted over
                key = m["anchors"][i].get("pose", {}).get("key", i)
                had = seen.setdefault((n, key), i) if sc.get("lone") else i    # the same body again, only those parts have moved
                file = lambda i, what: os.path.abspath(f"{a.out}/{n}_{i:02d}.{what}.exr")
                if had != i:
                    if os.path.exists(file(i, "body")):
                        os.remove(file(i, "body"))
                    os.link(file(had, "body"), file(i, "body"))
                else:
                    for o in apart:
                        o.hide_render = True
                    if os.path.exists(file(i, "body")):                        # it may be the same file as a neighbour's, from the last time
                        os.remove(file(i, "body"))
                    sc.render.filepath = file(i, "body")
                    bpy.ops.render.render(write_still=True)
                    for o in apart:
                        o.hide_render = False
                if sc.get("lone"):
                    rest_ = [o for o in sc.objects if o.type == "MESH" and not o.hide_render and o not in apart]
                    for o in rest_:
                        o.hide_render = True
                    sc.render.filepath = file(i, "lone")
                    bpy.ops.render.render(write_still=True)
                    for o in rest_:
                        o.hide_render = False
        with open(f"{a.out}/{n}.{os.getpid()}", "w") as f:
            json.dump(dict(name=n, px=a.px, ss=a.ss, window=[x0, z0, x1, z1], paper=paper, **m), f)
        os.replace(f"{a.out}/{n}.{os.getpid()}", f"{a.out}/{n}.json")
        print("clip", n, m["count"], flush=True)
