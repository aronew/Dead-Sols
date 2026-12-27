"""Prism Orb: a dark ball with one amber lens, and three pale prism fins that open round it. An exact model: its render is inked straight
into finished drawings (art/ink/exact.py). The clips are in clips_orb.py; every number there is a pose of the function `pose` below."""
import math

import bpy
import bmesh
from mathutils import Matrix, Vector

import inkmat as im
from clips_orb import CLIPS  # noqa: F401  (read by render_sprites.py)

D = math.radians
# lit, shadow
C = dict(dome=("#3A3A48", "#1C1B22"), band=("#393D55", "#1C1B22"), rear=("#35374D", "#191923"), side=("#3A3A48", "#2C2A37"), gap=("#17161D", "#121118"), step=("#121118", "#121118"), arm=("#1E1D26", "#17161B"),
         copper=("#866746", "#6F574D"), socket=("#14121A", "#14121A"), iris=("#67411E", "#67411E"), lens=("#FFC764", "#FFC764"), core=("#FFF3CF", "#FFF3CF"),
         iris_hot=("#B9661F", "#B9661F"), lens_dim=("#4A3222", "#4A3222"), inner=("#2B2937", "#17161C"), slit=("#6B4B2C", "#4B3626"), slit_hot=("#FFC764", "#FFC764"))
SHADE = "#948882"
# the two outer faces of every fin, and the back
PALE = (("#E4D6C6", "#D9CCBE", "#DDD0C1"), ("#DCCFC1", "#E1D4C5", "#DDD0C1"), ("#DACDBF", "#DFD2C4", "#DDD0C1"))

LOW = dict(dome=.30, side=.30, band=.30, rear=.24)        # how high on the round parts the shadow begins
LEAD, WAY = 54.0, -36.0                                  # the lens looks this far out of the picture, and this way on it
FIRST = 131.1                                            # where the first fin stands on the ball; the others 120 degrees on
# tip, left corner, front corner, right corner: away from the ball, along its waist, forwards. Each fin is a little different, as drawn
FINS = (((.829, .070, -.230), (.344, .326, -.269), (.175, -.050, .140), (.240, -.278, -.151)),
        ((.947, -.001, -.234), (.330, .284, -.242), (.282, -.053, .068), (.289, -.367, -.257)),
        ((.909, -.075, -.202), (.324, .262, -.241), (.227, .017, .094), (.413, -.139, -.143)))
BLOCK = (-.080, .045, .010)                             # how far the dark block reaches in
HINGE = Vector((.235, 0, -.175))                         # the place on every fin it turns round
R = .209
LENS = Vector((0, -.032, -.032))                        # the lens is a little below the middle


def axes(lead=LEAD, way=WAY):
    """The ball's own axes in the world: x along the lens, z across it in the picture."""
    e, w = D(lead), D(way)
    a = Vector((math.cos(e) * math.cos(w), -math.sin(e), math.cos(e) * math.sin(w)))
    q = Vector((-math.sin(w), 0, math.cos(w)))
    m = Matrix((a, q.cross(a), q)).transposed()
    return m.to_4x4()


def slot(k, roll=0.0):
    """Where fin k stands: x away from the ball, y along its waist, z forwards, seen in the ball's axes."""
    f = D(FIRST + 120 * k + roll)
    r = Vector((0, math.cos(f), math.sin(f)))
    a = Vector((1, 0, 0))
    return Matrix((r, a.cross(r), a)).transposed().to_4x4()


def prism(corners, d=.034):
    """A body with four corners, each of them rounded a little so that the line runs softly round it."""
    pts = []
    V = [Vector(c) for c in corners]
    for i, v in enumerate(V):
        ways = [(w - v).normalized() for j, w in enumerate(V) if j != i]
        for a, b in ((0, 1), (0, 2), (1, 2)):
            sharp = 1.0 + max(ways[a].dot(ways[b]), 0.0)
            p, q = v + ways[a] * d * sharp, v + ways[b] * d * sharp
            pts += [p * (1 - t) ** 2 + v * 2 * t * (1 - t) + q * t * t for t in (0, .2, .4, .6, .8, 1)]
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    bmesh.ops.remove_doubles(bm, verts=vs, dist=1e-5)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    bm.verts.index_update()
    out = [v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces]
    ways = [f.normal.copy() for f in bm.faces]
    bm.free()
    mid = sum(V, Vector()) / 4
    main = []
    for i, j, k in ((0, 1, 2), (0, 2, 3), (0, 3, 1), (1, 2, 3)):       # left, right, back, inside
        n = (V[j] - V[i]).cross(V[k] - V[i]).normalized()
        main.append(n if n.dot(V[i] - mid) > 0 else -n)
    return out, [max(range(4), key=lambda q: n.dot(main[q])) for n in ways], main


def ring(h, r, dy=0.0, dz=0.0, n=72):
    return [(h, dy + r * math.cos(t), dz + r * math.sin(t)) for t in (math.tau * j / n for j in range(n))]


def build():
    same = dict(side="dome", copper="dome", iris="socket", iris_hot="socket", lens="socket", lens_dim="socket", core="socket", gap="band", slit="arm", slit_hot="arm")      # no line between these
    m = {k: im.ink_material("o_" + k, *v, part="o_" + same.get(k, k), emissive=v[0] == v[1], crease=k not in ("copper", "socket", "iris", "lens"), bias=LOW.get(k, .05)) for k, v in C.items()}
    o = {}

    def part(name, geo, mat, smooth=True):
        o[name] = im.mesh_object(name, *geo, mat, smooth=smooth)
        o[name].rotation_mode = "QUATERNION"
        return o[name]
    # the ball: a domed front, a dark step, a broad blue band, another step, the back. Under every fin runs a dark channel, where its arm moves
    n = 144

    def shell(name, rows, lit, dark, wide, side=None):
        """rows: (forwards, radius, how far off the middle). wide: half the width of the channel at every row, in degrees."""
        ob = part(name, im.loft([ring(h, r, -.032 * q, -.032 * q, n) for h, r, q in rows]), lit)
        ob.data.materials.append(dark)
        ob.data.materials.append(side or lit)
        for i in range(len(rows) - 1):
            for j in range(n):
                off = abs((math.degrees(math.tau * (j + .5) / n) - FIRST + 60) % 120 - 60)
                if off < (wide[i] + wide[i + 1]) / 2:
                    ob.data.polygons[i * n + j].material_index = 1
                elif abs(360 * (j + .5) / n - FIRST + 60) < 60:                 # the broad facet at its right
                    ob.data.polygons[i * n + j].material_index = 2
        return ob
    s = lambda h: R * math.sqrt(max(1 - (h / .185) ** 2, 0)) if h > 0 else math.sqrt(R * R - h * h)
    hs = [-.052, -.035, -.015, .005, .02, .035, .05, .065, .08, .09, .10, .108]
    shell("dome", [(h, s(h), max(h, 0) / .108) for h in hs] + [(.122, .132, 1), (.118, .122, 1), (.09, .120, 1)], m["dome"], m["gap"], [0] * 15, m["side"])
    part("step", im.loft([ring(-.045, .198), ring(-.076, .200)]), m["step"])
    shell("band", [(-.064, .204, 0), (-.070, .2125, 0), (-.13, .2135, 0), (-.19, .212, 0), (-.25, .207, 0), (-.285, .201, 0), (-.291, .191, 0)], m["band"], m["gap"], [31] * 7)
    part("step2", im.loft([ring(-.27, .178), ring(-.325, .174)]), m["step"])
    shell("rear", [(-.318, .172, 0), (-.323, .187, 0), (-.37, .178, 0), (-.405, .150, 0), (-.425, .10, 0), (-.430, .02, 0)], m["rear"], m["gap"], [36] * 6)
    # the lens in its socket
    e = lambda h, r: ring(h, r, -.032, -.032)
    part("copper", im.loft([e(.112, .1265), e(.126, .1265), e(.128, .124), e(.127, .1105), e(.10, .1105)]), m["copper"])
    part("socket", im.loft([e(.09, .111), e(.109, .111), e(.110, .01)]), m["socket"])
    for name, r1, h in (("iris", .0915, .116), ("iris_hot", .0915, .116), ("lens", .067, .122), ("lens_dim", .067, .122), ("core", .067, .122)):
        part(name, im.loft([ring(.10, r1), ring(h - .004, r1), ring(h, r1 - .004), ring(h + .002, .004)]), m[name])
    pale = [[im.ink_material(f"o_pale{k}{i}", c, d, part=f"o_fin{k}", bias=-.20 if i < 3 else .05, shadow_len=.001 if i < 3 else 2.0) for i, (c, d) in enumerate([(v, SHADE) for v in row] + [C["inner"]])] for k, row in enumerate(PALE)]
    for k, corners in enumerate(FINS):
        (v, f), side, main = prism([Vector(c) - HINGE for c in corners])
        ob = part(f"fin{k}", (v, f), pale[k][0], smooth=False)
        for q in pale[k][1:]:
            ob.data.materials.append(q)
        ob.data.polygons.foreach_set("material_index", side)
        ob.data.polygons.foreach_set("use_smooth", [True] * len(side))              # every corner belongs to the flat face next to it
        ob.data.normals_split_custom_set([main[side[p.index]] for p in ob.data.polygons for _ in p.loop_indices])
        # what it hangs on: a dark arm out of the ball, and a dark block behind the fin
        part(f"arm{k}", im.box(0, 1, -.045, .045, -.035, .035), m["arm"], smooth=False)
        c = [Vector(q) - HINGE for q in corners[1:]]
        mid = sum(c, Vector()) / 3
        inn = (c[1] - c[0]).cross(c[2] - c[0]).normalized()
        inn = inn if inn.x < 0 else -inn
        near = [mid + (q - mid) * w + inn * .004 for q, w in zip(c, (.94, .92, .50))]
        deep = [mid + (q - mid) * w + Vector(BLOCK) for q, w in zip(c, (.60, .62, .20))]
        part(f"root{k}", im.loft([near, deep]), m["arm"], smooth=False)
        for name in ("slit", "slit_hot"):                    # and a strip of light along the arm
            part(f"{name}{k}", ([(.12, -.017, .037), (1, -.017, .037), (1, .017, .037), (.12, .017, .037)], [(0, 1, 2, 3)]), m[name], smooth=False)
    return o


REST = dict(at=(0, 0), turn=(0, 0, 0), lead=LEAD, way=WAY, roll=0.0, swing=(0, 0, 0), out=(0, 0, 0), lag=(0, 0, 0), twist=(0, 0, 0), long=(1, 1, 1), eye=1.0, state="on", only=None)
BELONGS = dict(ball=("dome", "step", "band", "step2", "rear", "copper", "socket", "iris", "lens_dim"), lens=("copper", "socket", "iris", "lens_dim"),
               fin0=("fin0", "root0"), fin1=("fin1", "root1"), fin2=("fin2", "root2"))


def frames(p):
    """The matrices of a pose: the ball, and every fin."""
    x, y, z = (D(v) for v in p["turn"])                                 # nod in the picture, turn to the left or right, roll over the shoulder
    ball = Matrix.Translation((p["at"][0], 0, p["at"][1])) @ Matrix.Rotation(-x, 4, "Y") @ Matrix.Rotation(y, 4, "Z") @ Matrix.Rotation(z, 4, "X") @ axes(p["lead"], p["way"])
    fins = []
    for k in range(3):
        base = ball @ slot(k, p["roll"] + p["lag"][k])
        c = Matrix.Rotation(D(p["swing"][k]), 3, "Y") @ (Vector(FINS[k][2]) - HINGE) + HINGE       # its front corner: folding over the ball, the fin slides out as far as that needs
        h = min(max(c.z, 0) / .20, 1)
        clear = max(.215 * math.sqrt(1 - h * h) - c.x - max(p["out"][k], 0), 0)
        fins.append((base, base @ Matrix.Translation(HINGE + Vector((p["out"][k] + clear, 0, 0))) @ Matrix.Rotation(D(p["swing"][k]), 4, "Y") @ Matrix.Rotation(D(p["twist"][k]), 4, "X")))
    return ball, fins


def pose(o, f, **k):
    """at: where the ball is, in cells. turn: the whole of it, in degrees. swing: each fin back (+, open) or forwards (-, shut); out: away from
    the ball; lag: along its waist; twist: round its own length; long: stretched. eye: how wide the lens is. state: on, hot or dim. only: just this part of it."""
    p = dict(REST, **k)
    ball, fins = frames(p)

    def put(name, M, scale=(1, 1, 1), hide=False):
        ob = o[name]
        if p["only"]:                                      # one part by itself, for the pieces it bursts into
            hide = name not in BELONGS[p["only"]]
        ob.location, ob.rotation_quaternion, ob.scale, ob.hide_render = M.translation, M.to_quaternion(), scale, hide
        for path in ("location", "rotation_quaternion", "scale", "hide_render"):
            ob.keyframe_insert(path, frame=f)
    eye, glass = (1, p["eye"], p["eye"]), ball @ Matrix.Translation(LENS)
    for name in ("dome", "step", "band", "step2", "rear", "copper", "socket"):
        put(name, ball)
    put("iris", glass, hide=p["state"] == "hot")
    put("iris_hot", glass, hide=p["state"] != "hot")
    put("lens", glass, eye, p["state"] != "on")
    put("lens_dim", glass, eye, p["state"] != "dim")
    put("core", glass, eye, p["state"] != "hot")
    for k_ in range(3):
        base, M = fins[k_]
        put(f"fin{k_}", M, (p["long"][k_], 1, 1))
        put(f"root{k_}", M)
        a, b = base @ Vector((.10, 0, -.14)), M @ ((sum((Vector(c) for c in FINS[k_][1:]), Vector()) / 3 - HINGE) * .75)
        x = (b - a).normalized()
        y = (base.to_3x3() @ Vector((0, 1, 0))).normalized()
        zz = x.cross(y).normalized()
        A = Matrix((x, zz.cross(x), zz)).transposed().to_4x4()
        A.translation = a
        for name in ("arm", "slit", "slit_hot"):
            put(f"{name}{k_}", A, ((b - a).length, 1, 1), hide=name != "arm" and (name == "slit_hot") != (p["state"] == "hot"))


def points(**k):
    """Places the game wants to know, in cells: the middle of the lens, one cell further along its line, and the three tips."""
    p = dict(REST, **k)
    ball, fins = frames(p)
    lens = ball @ (LENS + Vector((.12, 0, 0)))
    a = ball.to_3x3() @ Vector((1, 0, 0))
    w = Vector((a.x, a.z)).normalized() if Vector((a.x, a.z)).length > .02 else Vector((0, -1))
    out = dict(lens=(lens.x, lens.z), ahead=(lens.x + w.x, lens.z + w.y), ball=(ball.translation.x, ball.translation.z))
    for i in range(3):
        t = fins[i][1] @ (Vector((p["long"][i] * (FINS[i][0][0] - HINGE.x), FINS[i][0][1], FINS[i][0][2] - HINGE.z)))
        out[f"tip{i}"] = (t.x, t.z)
    return {n: [round(x, 4), round(y, 4)] for n, (x, y) in out.items()}
