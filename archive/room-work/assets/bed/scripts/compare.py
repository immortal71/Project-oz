import bpy, sys
sys.path.insert(0,'/home/agent/work/bed2/scripts')
from common import *
key=sys.argv[-1]
OUT='/home/agent/work/bed2/renders/'
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
old=bpy.data.objects['P_bed']
for o in [old]+list(old.children_recursive): o.hide_render=True; o.hide_viewport=True
root,meshes=load(key)
if key=='linen':
    for o in meshes:
        me=o.data
        if len(me.polygons)>20000:
            m=o.modifiers.new('dec','DECIMATE'); m.ratio=20000/len(me.polygons)
        for p in me.polygons: p.use_smooth=True
root.matrix_world=old.matrix_world.copy()
sc=bpy.context.scene
sc.cycles.samples=int(sys.argv[-2]); sc.cycles.use_denoising=True
sc.render.resolution_x=1440; sc.render.resolution_y=900; sc.render.resolution_percentage=60
hero=sc.camera
sc.render.filepath=OUT+f'{key}_hero.png'; bpy.ops.render.render(write_still=True)
sc.camera=cam('bedcam',(0.55,-3.3,1.75),(-0.85,-1.05,0.4),32)
sc.render.filepath=OUT+f'{key}_close.png'; bpy.ops.render.render(write_still=True)
