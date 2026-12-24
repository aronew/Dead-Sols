"""what.py -- CAMX CAMZ PX PY ... : which parts lie under a pixel of a 1920x1080 picture (camera 16 before the hero's plane)."""
import bpy, sys
from mathutils import Vector
a = [float(v) for v in sys.argv[sys.argv.index('--') + 1:]]
cx, cz = a[:2]; k = 1920 / 23.1
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
for px, py in zip(a[2::2], a[3::2]):
    o = Vector((cx, -16, cz)); d = Vector(((px - 960) / k, 16, (540 - py) / k)).normalized(); out = []
    for _ in range(9):
        hit, p, n, i, ob, m = sc.ray_cast(dg, o, d)
        if not hit: break
        f = ob.data.polygons[i] if ob.type == 'MESH' else None; mat = ob.data.materials[f.material_index].name if f and ob.data.materials else '-'
        out.append(f"{ob.name} [{mat}] at {p.x:.2f},{p.y:.2f},{p.z:.2f} n {n.x:.1f},{n.y:.1f},{n.z:.1f}{'' if n.dot(d) < 0 else ' (back)'}"); o = p + d * 1e-3
    print('PIXEL', px, py, '\n   ' + '\n   '.join(out))
