import bpy, math, sys, os
from mathutils import Vector
sys.path.insert(0,'./work'); import scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
scene.PLACE['avatar']=('c20/avatar_v24.glb',(-.86,.55,0),148)
scene.PLACE['board']=('wb_new_dec.glb',(-1.8,.3,.9),90)
P=scene.load_props()
bv=scene.wverts(P['board'][1]); lo=Vector([min(v[i] for v in bv) for i in range(3)]); hi=Vector([max(v[i] for v in bv) for i in range(3)]); bc=(lo+hi)/2
print('board bbox',lo,hi)
bpy.ops.mesh.primitive_plane_add(size=10, location=(-0.9,1.0,0))
fl=bpy.context.object; m=bpy.data.materials.new('floor'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0.33,0.27,0.22,1); fl.data.materials.append(m)
w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True
w.node_tree.nodes['Background'].inputs[0].default_value=(0.78,0.8,0.84,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.8
bpy.ops.object.light_add(type='AREA', location=(-0.3,0.2,2.4)); L=bpy.context.object; L.data.energy=250; L.data.size=1.5
bpy.ops.object.light_add(type='SUN', location=(0,0,3)); S=bpy.context.object; S.data.energy=2.5; S.rotation_euler=(math.radians(40),0,math.radians(200))
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=96; sc.cycles.use_denoising=True
sc.render.resolution_x=1200; sc.render.resolution_y=1200
VIEWS={
 '1_back':[(-0.95,-0.45,1.6),(-0.82,0.85,0.9),38,(1200,1200)],
 '2_side':[(0.95,0.72,0.95),(-0.84,0.88,0.72),40,(1200,1200)],
 '3_front34':[(0.0,1.8,1.3),(-0.84,0.78,0.95),36,(1200,1200)],
 '4_board':[tuple(bc+Vector((2.2,0,0.02))),tuple(bc),40,(1600,1200)],
}
OUTD='work/c20/final/'; os.makedirs(OUTD,exist_ok=True)
for k,(p,t,lens,res) in VIEWS.items():
    cd=bpy.data.cameras.new(k); cd.lens=lens; c=bpy.data.objects.new(k,cd); sc.collection.objects.link(c)
    c.location=Vector(p); c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
    sc.render.resolution_x,sc.render.resolution_y=res
    sc.camera=c; sc.render.filepath=OUTD+k+'.png'; bpy.ops.render.render(write_still=True); print('rendered',k)
