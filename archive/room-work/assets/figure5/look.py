# python -I look.py SRC.glb OUT_PREFIX
import bpy, sys, math
from mathutils import Vector
SRC, OUTP = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
sc = bpy.context.scene
for o in sc.objects:
    if o.type=='MESH': print('MESH', o.name, len(o.data.polygons), [m.name for m in o.data.materials])
bpy.context.view_layer.update()
mn = Vector((1e9,)*3); mx = Vector((-1e9,)*3)
for o in sc.objects:
    if o.type!='MESH' or o.name.startswith('Ico'): continue
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c); mn = Vector(map(min, mn, w)); mx = Vector(map(max, mx, w))
print('BBOX', mn, mx)
sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True; sc.render.compositor_device='CPU'
sc.render.resolution_x=sc.render.resolution_y=700
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0.6
for loc, e in (((1.5,-2,3),400),((-2,-1,2),200)):
    l = bpy.data.lights.new('l','AREA'); l.energy=e; l.size=1.5; lo = bpy.data.objects.new('l', l); sc.collection.objects.link(lo); lo.location=loc
    lo.rotation_euler = (Vector((0,0,mx.z*0.9))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
H = mx.z - mn.z
# assume y-forward unknown: two cameras, front (-Y) and +Y
for tag, d in (('front', Vector((0,-1,0))), ('back', Vector((0,1,0))), ('full', None)):
    c = bpy.data.cameras.new(tag); o = bpy.data.objects.new(tag, c); sc.collection.objects.link(o)
    ctr = (mn+mx)/2
    if d is None:
        c.lens=35; o.location = ctr + Vector((0.6,-1,0)).normalized()*H*1.6; tgt = ctr
    else:
        c.lens=85; top = Vector((ctr.x, ctr.y, mx.z - H*0.07)); o.location = top + d*H*0.55 + Vector((0.12*H,0,0)); tgt = top
    o.rotation_euler = (tgt - o.location).to_track_quat('-Z','Y').to_euler()
    sc.camera = o; sc.render.filepath = f'{OUTP}_{tag}.png'; bpy.ops.render.render(write_still=True)
