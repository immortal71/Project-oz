import bpy, sys, os, math
from mathutils import Vector
glb, png = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.data.objects if o.type == 'MESH']
pts = [o.matrix_world @ Vector(c) for o in objs for c in o.bound_box]
lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
c = (lo + hi) / 2; r = (hi - lo).length / 2
sc = bpy.context.scene
bpy.ops.mesh.primitive_plane_add(size=r * 12, location=(c.x, c.y, lo.z))
fl = bpy.context.object; m = bpy.data.materials.new('floor'); m.use_nodes = True
m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.42, 0.33, 0.24, 1)
m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.55; fl.data.materials.append(m)
d = Vector((0.75, -1.0, 0.62)).normalized()
cam = bpy.data.cameras.new('c'); cam.lens = 60; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co)
co.location = c + d * r * 3.2; co.rotation_euler = (c - co.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = co
for loc, e, s in (((-1.5, -1.2, 2.0), 3.0, 1.6), ((1.8, 1.0, 1.2), 1.2, 1.2)):
    ld = bpy.data.lights.new('a', 'AREA'); ld.energy = e * r * r * 60; ld.size = s * r
    lo_ = bpy.data.objects.new('a', ld); sc.collection.objects.link(lo_)
    lo_.location = c + Vector(loc) * r * 2.2; lo_.rotation_euler = (c - lo_.location).to_track_quat('-Z', 'Y').to_euler()
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (0.55, 0.57, 0.6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.35
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True
sc.render.resolution_x = sc.render.resolution_y = 420; sc.render.filepath = png
sc.view_settings.view_transform = 'AgX'
bpy.ops.render.render(write_still=True)
