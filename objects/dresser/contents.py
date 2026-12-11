import bpy,sys,math
from mathutils import Vector
sys.path.insert(0,"/home/oz/project-oz/tools"); import preview
bpy.ops.wm.open_mainfile(filepath="/home/oz/project-oz/objects/dresser/dresser.blend")
for n,off in [(1,0.34),(2,0.27),(3,0.20)]:
    bpy.data.objects["obj_dresser_drawer_%d"%n].location.y+=off
s=preview._setup_scene(24,(480,270))
L=preview._light
L("k","AREA",(0.6,1.2,1.6),(0,0.4,0.6),120,(1,0.8,0.6),0.6)
L("f","AREA",(-1,1,1.2),(0,0.4,0.5),60,(0.6,0.7,1),1.0)
cd=bpy.data.cameras.new("c"); cd.lens=35; c=bpy.data.objects.new("c",cd); s.collection.objects.link(c); s.camera=c
c.location=(0.1,1.05,1.95); c.rotation_euler=(Vector((0,0.42,0.6))-c.location).to_track_quat("-Z","Y").to_euler()
s.render.filepath="/home/oz/project-oz/objects/dresser/preview_contents.png"; bpy.ops.render.render(write_still=True)
