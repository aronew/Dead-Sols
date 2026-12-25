"""Runs the scenery code without saving anything, and measures what is drawn past the standing edges of the two gaps.
blender -b --factory-startup -P pics/dry.py"""
import os, sys, runpy, collections
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
sys.path.insert(0,D+'art/blender')
src=''.join(open(D+f+'.py').read() for f in ('part1','part3','part2'))
os.makedirs(D+'pics/dry',exist_ok=True)
open(D+'art/blender/_dry_store.py','w').write(src)
try:
    import _dry_store as st
finally:
    os.remove(D+'art/blender/_dry_store.py')
import bpy
S=st.S
objs=[o for o in S.built.objects if o.type=='MESH']
tri=sum(len(p.vertices)-2 for o in objs for p in o.data.polygons)
print('DRY parts',len(objs),'triangles about',tri)
import json, pickle
out=[]
for o in objs:
    m=o.data; M=o.matrix_world
    out.append(dict(name=o.name, props={k:(o[k] if isinstance(o[k],(int,float,str)) else str(o[k])) for k in o.keys()},
        v=[tuple(M@v.co) for v in m.vertices], f=[tuple(p.vertices) for p in m.polygons], mat=[m.materials[p.material_index].name if m.materials else '' for p in m.polygons],
        loose=[tuple(e.vertices) for e in m.edges if e.is_loose]))
pickle.dump(out,open(D+'pics/dry/parts.pickle','wb'))
print('DRY saved')
