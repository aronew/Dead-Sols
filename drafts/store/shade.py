"""shade.py -- CAMX CAMZ PX PY ... : what throws the shadow that lies under a pixel of a 1920x1080 picture."""
import bpy, sys
from mathutils import Vector
a = [float(v) for v in sys.argv[sys.argv.index('--') + 1:]]
cx, cz = a[:2]; k = 1920 / 23.1; sun = Vector((-0.80, 0.95, -0.92)).normalized()
dg = bpy.context.evaluated_depsgraph_get(); sc = bpy.context.scene
for px, py in zip(a[2::2], a[3::2]):
    o = Vector((cx, -16, cz)); d = Vector(((px - 960) / k, 16, (540 - py) / k)).normalized()
    while 1:
        hit, p, n, i, ob, m = sc.ray_cast(dg, o, d)
        if not hit or n.dot(d) < 0: break
        o = p + d * 1e-3
    print('PIXEL', px, py, ob and ob.name, [round(v, 2) for v in p] if hit else '')
    if not hit: continue
    o = p - sun * 5e-3
    for _ in range(12):
        hit, p, n, i, ob, m = sc.ray_cast(dg, o, -sun)
        if not hit: break
        if ob.get('sun', 1) and ob.get('cast', 1): print('    ', ob.name, ob.data.materials[ob.data.polygons[i].material_index].name, [round(v, 2) for v in p], 'faces the sun' if n.dot(sun) < 0 else 'back')
        o = p - sun * 1e-3
