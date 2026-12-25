"""A rough picture of the unsaved scenery from the game's camera: flat colours, no ink. No build.
blender -b --factory-startup -P pics/look.py -- NAME "x,row,dir;..." [1 normal | 2 turned]"""
import os, sys, math
D='/tmp/claude-0/s/214224207069/scratchpad/sw/store/'
a=sys.argv[sys.argv.index('--')+1:]
sys.path.insert(0,D+'art/blender')
src=''.join(open(D+f+'.py').read() for f in ('part1','part3','part2'))
open(D+'art/blender/_dry_store.py','w').write(src)
try: import _dry_store as st
finally: os.remove(D+'art/blender/_dry_store.py')
import bpy
S=st.S; sc=bpy.context.scene
which=int(a[2]) if len(a)>2 else 1
for o in S.built.objects:
    w=o.get('when',0)
    if (w and w!=which) or o.get('draw',1)==0: o.hide_render=True
for m in bpy.data.materials:
    c=m.diffuse_color[:]; m.use_nodes=True; n=m.node_tree; n.nodes.clear()
    e=n.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c[:3],1); t=n.nodes.new('ShaderNodeOutputMaterial')
    if m.name in ('hall_cone','store_shaft','store_beam','hall_pool','store_glass','hall_shade'):
        mix=n.nodes.new('ShaderNodeMixShader'); tr=n.nodes.new('ShaderNodeBsdfTransparent'); mix.inputs[0].default_value=0.25
        n.links.new(tr.outputs[0],mix.inputs[1]); n.links.new(e.outputs[0],mix.inputs[2]); n.links.new(mix.outputs[0],t.inputs[0])
    else: n.links.new(e.outputs[0],t.inputs[0])
print('MATS',len(bpy.data.materials))
sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.cycles.device='CPU'; sc.cycles.max_bounces=2; sc.cycles.transparent_max_bounces=12
sc.render.resolution_x,sc.render.resolution_y=1280,720; sc.view_settings.view_transform='Standard'
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.32,.38,.45,1)
sc.render.use_freestyle=False
cam=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',cam); sc.collection.objects.link(o); sc.camera=o
cam.sensor_width=36; cam.lens=36*16/(1920/83.1); cam.clip_end=400
o.rotation_euler=(math.radians(90),0,0)
os.makedirs(D+'pics/'+a[0],exist_ok=True)
for i,q in enumerate(a[1].split(';')):
    x,row,d=(float(k) for k in q.split(','))
    o.location=(x+2.0*d,-16,28-row+3.37)
    sc.render.filepath=D+'pics/%s/%02d.png'%(a[0],i); bpy.ops.render.render(write_still=True)
