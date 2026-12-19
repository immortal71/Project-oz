# usage: bvenv/bin/python -I render6.py CHECK.blend OUTDIR [engine]
import sys, math, bpy
from mathutils import Vector
B, OUTD, ENG = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=B)
sc = bpy.context.scene; sc.render.compositor_device = 'CPU'
sc.render.engine = 'CYCLES' if ENG == 'cycles' else 'BLENDER_EEVEE'
if ENG == 'cycles': sc.cycles.samples = 16; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 960, 640
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0.6; sc.world = w
for loc, e in (((2, 2, 3), 3.0), ((-2, -1, 2.5), 1.5)):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); l.data.energy = e; sc.collection.objects.link(l)
    l.rotation_euler = (Vector((0, 0, 0.9)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
pm = bpy.data.materials.new('prop'); pm.diffuse_color = (0.55, 0.55, 0.6, 1); pm.use_nodes = True
pm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.5, 0.52, 0.56, 1)
for o in sc.objects:
    if o.type == 'MESH' and ('_obj_' in o.name or o.name.split('_')[0] in ('mouse', 'mug', 'laptop', 'notepad', 'phone', 'desk', 'task')):
        o.data.materials.clear(); o.data.materials.append(pm)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
# model space: he faces -Y, his left = +X; mouse ~(-0.03,-0.55), keyboard ~(0.28,-0.53)
views = {'hands_close': ((0.05, -1.05, 1.15), (0.12, -0.5, 0.78), 40), 'side': ((1.6, -0.35, 1.0), (0.0, -0.3, 0.75), 45),
         'front34': ((-0.9, -1.5, 1.35), (0.05, -0.2, 0.85), 45), 'hands_top': ((0.12, -0.75, 1.35), (0.12, -0.5, 0.77), 45)}
sel = sys.argv[-4].split(',') if len(sys.argv) > 5 else list(views)
for name, (p, t, lens_fov) in views.items():
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(lens_fov)
    sc.frame_set(1); sc.render.filepath = f'{OUTD}/{ENG}_{name}.png'; bpy.ops.render.render(write_still=True)
