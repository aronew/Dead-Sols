"""near.py -- X0 X1 Y0 Y1 Z0 Z1 : every part that has a face corner or a line in this box."""
import bpy, sys
a = [float(v) for v in sys.argv[sys.argv.index('--') + 1:]]
for ob in bpy.context.scene.objects:
    if ob.type != 'MESH': continue
    m = ob.matrix_world; n = {}
    for f in ob.data.polygons:
        c = [m @ ob.data.vertices[i].co for i in f.vertices]
        for p in c:
            if a[0] <= p.x <= a[1] and a[2] <= p.y <= a[3] and a[4] <= p.z <= a[5]:
                k = ob.data.materials[f.material_index].name if ob.data.materials else '-'; n.setdefault(k, set()).add((round(p.x, 2), round(p.y, 2), round(p.z, 2)))
    for e in ob.data.edges:
        pass
    if n: print('PART', ob.name, {k: sorted(v)[:6] for k, v in n.items()})
