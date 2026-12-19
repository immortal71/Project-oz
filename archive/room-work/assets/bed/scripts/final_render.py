import bpy, sys, mathutils
sys.path.insert(0,'/home/agent/work/bed2/scripts')
from common import cam
tag=sys.argv[-1]; spp=int(sys.argv[-2])
OUT='/mnt/project-files/room-work/assets/bed/'
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
old=bpy.data.objects['P_bed']
for o in [old]+list(old.children_recursive): o.hide_render=True
before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=OUT+'bed.glb')
new=[o for o in bpy.data.objects if o not in before]
e=bpy.data.objects.new('newbed',None); bpy.context.scene.collection.objects.link(e)
for r in [o for o in new if o.parent is None]: r.parent=e
e.location=(-0.783,-1.055,0)
sc=bpy.context.scene; sc.cycles.samples=spp; sc.cycles.use_denoising=True
sc.render.resolution_x=1440; sc.render.resolution_y=900; sc.render.resolution_percentage=100
sc.render.filepath=OUT+f'{tag}_hero.png'; bpy.ops.render.render(write_still=True)
sc.camera=cam('bedcam',(0.55,-3.3,1.75),(-0.85,-1.05,0.4),32)
sc.render.filepath=OUT+f'{tag}_close.png'; bpy.ops.render.render(write_still=True)
