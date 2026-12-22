"""Shared Blender setup for the ink look.

Nothing here is lit in the usual sense. Every material writes raw data into
render passes (flat colour, shadow colour, lit mask, part id, normal, depth)
and art/ink/ink.py turns those into flat fills and ink lines. That is what keeps
the result clean: there is no soft shading anywhere to begin with.
"""
import bpy
import math
from mathutils import Vector

# Direction *towards* the key light, camera space: up, left, towards the viewer.
KEY_LIGHT = Vector((-0.45, -0.55, 0.80)).normalized()

# The shadow tone of a colour is the lit tone times this, in linear light. It is the average of the hand-picked pairs.
SHADOW = (0.44, 0.42, 0.58)

_ids = {}


def srgb(h):
    """'#rrggbb' -> linear rgb tuple (Cycles works in linear). A tuple is taken as linear already."""
    if not isinstance(h, str):
        return tuple(h[:3])
    h = h.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def part_id(name):
    """A stable small integer per part name. Two parts with different ids get a line between them."""
    if name not in _ids:
        _ids[name] = len(_ids) + 1
    return _ids[name]


def ink_material(name, flat, shade, part=None, weight=1.0, emissive=False,
                 bias=0.05, shadow_len=2.0, ao=0.0, crease=True, line=None, id_attr=False):
    """Flat two-tone material.

    flat / shade : '#rrggbb' colours for the lit and shadowed tone
    part         : line group; same part = no line between them
    weight       : multiplier for line thickness on this part
    emissive     : never shadowed
    bias         : how far the light has to wrap before the shadow tone starts
    ao           : >0 also records ambient occlusion over that distance (hatching)
    line         : '#rrggbb' interior line colour; default is a darkened fill
    id_attr      : take the line group from the mesh's per-face "pid" attribute
    """
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emi = nt.nodes.new("ShaderNodeEmission")
    emi.inputs["Color"].default_value = (*srgb(flat), 1)
    nt.links.new(emi.outputs[0], out.inputs["Surface"])
    m.diffuse_color = (*srgb(flat), 1)
    _write_passes(nt, name, flat, shade, part, weight, emissive, bias, shadow_len, ao, crease, line, id_attr)
    return m


def _write_passes(nt, name, flat, shade, part=None, weight=1.0, emissive=False, bias=0.05, shadow_len=2.0, ao=0.0,
                  crease=True, line=None, id_attr=False, picture=None, own_id=False):
    """The nodes that write the data passes. picture: a colour socket to use as the lit tone. own_id: every object
    that wears this material is its own line group."""
    N = nt.nodes.new
    L = nt.links.new

    def aov(nm, color=None, value=None):
        a = N("ShaderNodeOutputAOV")
        a.aov_name = nm
        if color is not None:
            a.inputs["Color"].default_value = (*color, 1)
        if value is not None:
            a.inputs["Value"].default_value = value
        return a

    fl, sh = aov("flat", color=srgb(flat)), aov("shade", color=srgb(shade))
    if picture:
        dim = N("ShaderNodeVectorMath")
        dim.operation = "MULTIPLY"
        dim.inputs[1].default_value = SHADOW
        L(picture, fl.inputs["Color"])
        L(picture, dim.inputs[0])
        L(dim.outputs[0], sh.inputs["Color"])
    ln = aov("linec", color=srgb(line) if line else (0.0, 0.0, 0.0))
    ln.inputs["Value"].default_value = 1.0 if line else 0.0
    idn = aov("idn", value=float(part_id(part or name)))
    if id_attr:
        at = N("ShaderNodeAttribute")
        at.attribute_name = "pid"
        L(at.outputs["Fac"], idn.inputs["Value"])
    if own_id:
        info, up = N("ShaderNodeObjectInfo"), N("ShaderNodeMath")
        up.operation = "MULTIPLY_ADD"
        up.inputs[1].default_value, up.inputs[2].default_value = 40000.0, 9000.0
        L(info.outputs["Random"], up.inputs[0])
        L(up.outputs[0], idn.inputs["Value"])

    geo = N("ShaderNodeNewGeometry")
    if emissive:
        lit = N("ShaderNodeValue")
        lit.outputs[0].default_value = 1.0
        lit_out = lit.outputs[0]
    else:
        dot = N("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        dot.inputs[1].default_value = KEY_LIGHT
        L(geo.outputs["Normal"], dot.inputs[0])
        gt = N("ShaderNodeMath")
        gt.operation = "GREATER_THAN"
        gt.inputs[1].default_value = bias
        L(dot.outputs["Value"], gt.inputs[0])
        off = N("ShaderNodeVectorMath")
        off.operation = "MULTIPLY_ADD"
        off.inputs[1].default_value = (0.012, 0.012, 0.012)
        L(geo.outputs["Normal"], off.inputs[0])
        L(geo.outputs["Position"], off.inputs[2])
        ray = N("ShaderNodeRaycast")
        ray.inputs["Direction"].default_value = KEY_LIGHT
        ray.inputs["Length"].default_value = shadow_len
        L(off.outputs[0], ray.inputs["Position"])
        inv = N("ShaderNodeMath")
        inv.operation = "SUBTRACT"
        inv.inputs[0].default_value = 1.0
        L(ray.outputs["Is Hit"], inv.inputs[1])
        mul = N("ShaderNodeMath")
        mul.operation = "MULTIPLY"
        L(gt.outputs[0], mul.inputs[0])
        L(inv.outputs[0], mul.inputs[1])
        lit_out = mul.outputs[0]

    comb = N("ShaderNodeCombineXYZ")
    L(lit_out, comb.inputs[0])
    comb.inputs[1].default_value = weight
    comb.inputs[2].default_value = (1.0 if emissive else 0.0) + (0.0 if crease else 2.0)
    meta = aov("meta")
    L(comb.outputs[0], meta.inputs["Color"])

    aoa = aov("ao", value=1.0)
    if ao > 0:
        a = N("ShaderNodeAmbientOcclusion")
        a.samples = 12
        a.inputs["Distance"].default_value = ao
        L(a.outputs["AO"], aoa.inputs["Value"])


def ink_everything():
    """Gives ordinary Blender materials the ink treatment, so parts added by hand are drawn like all the others. The Base
    Color, or the picture plugged into it, becomes the lit tone, and the shadow tone is worked out from it."""
    solid = {"MESH", "CURVE", "SURFACE", "META", "FONT"}
    for k, ob in enumerate(bpy.context.scene.objects):
        if ob.type not in solid:
            continue
        if not ob.data.materials:
            ob.data.materials.append(None)
        for s in ob.material_slots:
            if s.material is None:
                bare = bpy.data.materials.get("bare") or bpy.data.materials.new("bare")
                s.material = bare
        if ob.type == "MESH" and "pid" not in ob.data.attributes:      # the room materials read their line group from here
            at = ob.data.attributes.new("pid", "FLOAT", "FACE")
            at.data.foreach_set("value", [60000.0 + k] * len(ob.data.polygons))
    for m in bpy.data.materials:
        m.use_nodes = True
        nt = m.node_tree
        if not m.users or any(n.type == "OUTPUT_AOV" and n.aov_name == "flat" for n in nt.nodes):
            continue
        look = {n.type: n for n in nt.nodes}
        n = look.get("BSDF_PRINCIPLED") or look.get("BSDF_DIFFUSE") or look.get("EMISSION")
        sock = n and (n.inputs.get("Base Color") or n.inputs.get("Color"))
        flat = tuple(sock.default_value[:3]) if sock else tuple(m.diffuse_color[:3])
        _write_passes(nt, m.name, flat, tuple(c * d for c, d in zip(flat, SHADOW)), own_id=True, weight=1.0,
                      emissive=bool(n) and n.type == "EMISSION", picture=sock.links[0].from_socket if sock and sock.is_linked else None)


def setup_render(width, height, px_per_unit, center=(0, 0), pitch=0.0, dist=60.0, threads=0):
    """Orthographic side camera. `center` is the world (x, z) in the middle of the image.

    pitch > 0 tips the camera down so floors show a sliver of their top face.
    Vertical scale is corrected so world z still maps 1:1 to pixels at y = 0.
    """
    sc = bpy.context.scene
    r = sc.render
    r.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 1
    sc.cycles.use_adaptive_sampling = False
    sc.cycles.use_denoising = False
    sc.cycles.pixel_filter_type = "BOX"
    sc.cycles.filter_width = 0.01
    sc.cycles.max_bounces = 0
    r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = int(width), int(height), 100
    r.use_persistent_data = True
    if threads:
        r.threads_mode = "FIXED"
        r.threads = threads
    r.image_settings.media_type = "MULTI_LAYER_IMAGE"
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    r.image_settings.color_depth = "32"
    r.image_settings.exr_codec = "ZIPS"
    vl = bpy.context.view_layer
    vl.use_pass_z = True
    vl.use_pass_normal = True
    have = {a.name for a in vl.aovs}
    for nm, ty in (("flat", "COLOR"), ("shade", "COLOR"), ("meta", "COLOR"), ("linec", "COLOR"), ("idn", "VALUE"), ("ao", "VALUE")):
        if nm not in have:
            a = vl.aovs.add()
            a.name, a.type = nm, ty

    cam = bpy.data.objects.get("InkCam")
    if cam is None:
        cam = bpy.data.objects.new("InkCam", bpy.data.cameras.new("InkCam"))
        sc.collection.objects.link(cam)
    cam.data.type = "ORTHO"
    p = math.radians(pitch)
    cam.data.ortho_scale = max(width, height) / px_per_unit
    # Pixel aspect undoes the cos(pitch) squash of verticals.
    r.pixel_aspect_x, r.pixel_aspect_y = 1.0, 1.0
    if pitch:
        r.pixel_aspect_x = 1.0 / math.cos(p)
        r.pixel_aspect_y = 1.0
    cam.rotation_euler = (math.pi / 2 - p, 0, 0)
    cam.location = (center[0], -dist * math.cos(p), center[1] + dist * math.sin(p))
    cam.data.clip_start, cam.data.clip_end = 0.1, dist * 4
    sc.camera = cam
    return cam


def clean_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _ids.clear()
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("World")
    # Raw data in, raw data out.
    sc.view_settings.view_transform = "Standard"


# ---------------------------------------------------------------- mesh helpers

def mesh_object(name, verts, faces, material, smooth=True, collection=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.validate()
    me.update()
    ob = bpy.data.objects.new(name, me)
    (collection or bpy.context.scene.collection).objects.link(ob)
    if material:
        me.materials.append(material)
    if smooth:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    return ob


def loft(rings, cap=True):
    """rings: list of equal-length vertex loops -> (verts, faces) tube."""
    n = len(rings[0])
    verts = [v for r in rings for v in r]
    faces = []
    for i in range(len(rings) - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    if cap:
        faces.append(tuple(range(n - 1, -1, -1)))
        faces.append(tuple(range((len(rings) - 1) * n, len(rings) * n)))
    return verts, faces


def lathe(profile, n=48, axis_origin=(0, 0, 0)):
    """profile: [(radius, z)] spun around z."""
    ox, oy, oz = axis_origin
    rings = []
    for r, z in profile:
        rings.append([(ox + r * math.cos(2 * math.pi * j / n), oy + r * math.sin(2 * math.pi * j / n), oz + z)
                      for j in range(n)])
    return loft(rings, cap=True)


def prism(poly, y0, y1):
    """2D polygon in the x-z plane, extruded along y. Concave outlines are fine."""
    from mathutils.geometry import tessellate_polygon
    n = len(poly)
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in poly]])
    verts = [(x, y0, z) for x, z in poly] + [(x, y1, z) for x, z in poly]
    faces = [tuple(t) for t in tris] + [tuple(i + n for i in reversed(t)) for t in tris]
    faces += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return verts, faces


def ellipsoid(c, r, nu=32, nv=18):
    rings = []
    for i in range(nv + 1):
        t = math.pi * i / nv
        t = min(max(t, 0.02), math.pi - 0.02)
        rings.append([(c[0] + r[0] * math.sin(t) * math.cos(2 * math.pi * j / nu),
                       c[1] + r[1] * math.sin(t) * math.sin(2 * math.pi * j / nu),
                       c[2] - r[2] * math.cos(t)) for j in range(nu)])
    return loft(rings)


class Builder:
    """Collects thousands of primitives into one mesh. Every add() is its own line group."""

    def __init__(self, seed=0):
        import random
        self.v, self.f, self.fm, self.fp = [], [], [], []
        self.mats, self.pid = [], 100
        self.rng = random.Random(seed)

    def group(self):
        self.pid += 1
        return self.pid

    def add(self, geo, mat, matrix=None, pid=None):
        v, f = geo
        if mat not in self.mats:
            self.mats.append(mat)
        k = self.mats.index(mat)
        pid = pid or self.group()
        o = len(self.v)
        if matrix is not None:
            v = [matrix @ Vector(p) for p in v]
        self.v.extend(tuple(p) for p in v)
        self.f.extend(tuple(i + o for i in q) for q in f)
        self.fm.extend([k] * len(f))
        self.fp.extend([float(pid)] * len(f))
        return pid

    def build(self, name, shear=0.0, smooth_angle=40):
        me = bpy.data.meshes.new(name)
        vs = [(x, y, z + shear * y) for x, y, z in self.v]
        me.from_pydata(vs, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.fm)
        a = me.attributes.new("pid", "FLOAT", "FACE")
        a.data.foreach_set("value", self.fp)
        me.update()
        ob = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(ob)
        if smooth_angle:
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        return ob


# ---- primitive geometry (verts, faces) -------------------------------------

def box(x0, x1, y0, y1, z0, z1):
    v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    return v, [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]


def cylinder(p0, p1, r0, r1=None, n=16):
    p0, p1 = Vector(p0), Vector(p1)
    r1 = r0 if r1 is None else r1
    d = (p1 - p0).normalized()
    a = d.orthogonal().normalized()
    b = d.cross(a)
    ring = lambda p, r: [p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
    return loft([ring(p0, r0), ring(p1, r1)])


def sweep(path, r, n=10):
    """Round tube along a polyline."""
    P = [Vector(p) for p in path]
    rings, a = [], None
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        a = d.orthogonal().normalized() if a is None else (a - d * a.dot(d)).normalized()
        b = d.cross(a)
        rr = r[i] if isinstance(r, (list, tuple)) else r
        rings.append([p + (a * math.cos(2 * math.pi * k / n) + b * math.sin(2 * math.pi * k / n)) * rr for k in range(n)])
    return loft(rings)


def annulus(cx, cz, r0, r1, y0, y1, a0=0.0, a1=2 * math.pi, n=None):
    """Flat ring segment facing the camera."""
    full = abs(a1 - a0) >= 2 * math.pi - 1e-6
    n = n or max(3, int(abs(a1 - a0) * max(r1, 0.3) * 6))
    rings = []
    for k in range(n + 1):
        a = a0 + (a1 - a0) * k / n
        c, s = math.cos(a), math.sin(a)
        rings.append([(cx + r1 * c, y0, cz + r1 * s), (cx + r1 * c, y1, cz + r1 * s),
                      (cx + r0 * c, y1, cz + r0 * s), (cx + r0 * c, y0, cz + r0 * s)])
    return loft(rings, cap=not full)


def gear_poly(cx, cz, r, teeth, tooth=0.12, phase=0.0):
    pts = []
    for k in range(teeth):
        for off, rr in ((-0.32, r), (-0.18, r + tooth), (0.18, r + tooth), (0.32, r)):
            a = phase + 2 * math.pi * (k + off) / teeth
            pts.append((cx + rr * math.cos(a), cz + rr * math.sin(a)))
    return pts


def holed(outer, holes, y0, y1):
    """Extruded polygon with holes."""
    from mathutils.geometry import tessellate_polygon
    loops = [outer] + holes
    flat = [p for lp in loops for p in lp]
    tris = tessellate_polygon([[Vector((x, z, 0)) for x, z in lp] for lp in loops])
    n = len(flat)
    v = [(x, y0, z) for x, z in flat] + [(x, y1, z) for x, z in flat]
    f = [tuple(t) for t in tris] + [tuple(i + n for i in reversed(t)) for t in tris]
    o = 0
    for lp in loops:
        m = len(lp)
        f += [(o + i, o + (i + 1) % m, o + (i + 1) % m + n, o + i + n) for i in range(m)]
        o += m
    return v, f


def circle(cx, cz, r, n=40):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def save_for_editing(path, notes):
    """Saves the open scene as a .blend that is pleasant to work in: seen through the game's camera, in flat colours
    with outlines, and with a text in the Scripting tab that says how to bring the changes into the game."""
    import os
    t = bpy.data.texts.get("READ ME") or bpy.data.texts.new("READ ME")
    t.clear()
    t.write(notes)
    t.cursor_set(0)
    for screen in bpy.data.screens:
        for area in screen.areas:
            for sp in area.spaces:
                if sp.type == "TEXT_EDITOR":
                    sp.text, sp.show_word_wrap, sp.show_syntax_highlight = t, True, False
                if sp.type != "VIEW_3D":
                    continue
                sh = sp.shading
                sh.type, sh.light, sh.color_type = "SOLID", "FLAT", "MATERIAL"
                sh.show_object_outline, sh.object_outline_color = True, srgb("#120f20")
                sh.show_shadows, sh.show_cavity = False, False
                sh.background_type, sh.background_color = "VIEWPORT", srgb("#a9d8bc")
                sp.region_3d.view_perspective = "CAMERA"
                sp.overlay.show_floor = sp.overlay.show_axis_x = sp.overlay.show_axis_y = False
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(path), compress=True)
    print("saved", path, flush=True)
