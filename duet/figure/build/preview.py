"""Render previews of figure.glb (imports the exported GLB, so what you see is what ships).
python preview.py -- <figure.glb> <out_dir> [shots]"""
import bpy, sys, math, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]
GLB, OUT = a[0], a[1]
SHOTS = a[2].split(',') if len(a) > 2 else ['closeup', 'seated', 'hands']
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (0.32, 0.36, 0.42, 1); bg.inputs[1].default_value = 0.25

def mat(name, col, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    return m
def box(name, loc, size, m):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object; o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2); o.data.materials.append(m); return o
oak = mat('oak', (0.36, 0.22, 0.12), 0.5); grey = mat('grey', (0.05, 0.05, 0.055), 0.45); wall = mat('wall', (0.42, 0.45, 0.38), 0.9)
alu = mat('alu', (0.55, 0.56, 0.58), 0.3); scr = mat('scr', (0.02, 0.03, 0.05), 0.2)
# proxies, figure faces -Y; desk front edge about 0.33 m in front of the hip joints
box('floor', (0, 0, -0.01), (6, 6, 0.02), mat('floor', (0.30, 0.22, 0.15), 0.6))
box('desktop', (0, -0.78, 0.73), (1.2, 0.6, 0.04), oak)
for x in (-0.57, 0.57):
    box('leg', (x, -0.78, 0.355), (0.04, 0.55, 0.71), oak)
box('seat', (0, 0.02, 0.425), (0.46, 0.46, 0.05), grey)
box('back', (0, 0.27, 0.8), (0.44, 0.05, 0.6), grey)
box('stem', (0, 0.02, 0.2), (0.05, 0.05, 0.4), grey)
box('wall', (0, -1.2, 1.3), (4, 0.05, 2.6), wall)
box('laptop_base', (0, -0.62, 0.758), (0.31, 0.22, 0.016), alu)
lid = box('laptop_lid', (0, -0.735, 0.87), (0.31, 0.012, 0.21), alu); lid.rotation_euler = (math.radians(-12), 0, 0)
sc_ = box('laptop_screen', (0, -0.728, 0.87), (0.29, 0.002, 0.19), scr); sc_.rotation_euler = (math.radians(-12), 0, 0)

def area(name, loc, target, energy, color, size):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = bpy.data.objects.new(name, l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
area('lamp', (0.45, -0.75, 1.25), (0.0, -0.3, 0.95), 30, (1.0, 0.72, 0.45), 0.25)         # warm desk lamp ~3000K
area('window', (-1.6, -0.6, 1.7), (0, -0.2, 1.0), 120, (0.62, 0.74, 1.0), 1.6)          # cool window
area('bounce', (0.6, 1.4, 1.6), (0, 0, 1.0), 35, (1.0, 0.9, 0.8), 2.0)
ps = bpy.data.lights.new('screen', 'AREA'); ps.energy = 6; ps.color = (0.7, 0.8, 1.0); ps.size = 0.28
pso = bpy.data.objects.new('screen', ps); sc.collection.objects.link(pso); pso.location = (0, -0.70, 0.87)
pso.rotation_euler = (Vector((0, 0, 1.2)) - pso.location).to_track_quat('-Z', 'Y').to_euler()

def shot(name, loc, target, lens, res):
    c = bpy.data.cameras.new(name); c.lens = lens; o = bpy.data.objects.new(name, c); sc.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = os.path.join(OUT, f'preview_{name}.png'); bpy.ops.render.render(write_still=True)
if 'closeup' in SHOTS:
    shot('closeup', (0.38, -0.95, 1.36), (0.0, -0.18, 1.18), 60, (960, 720))
if 'seated' in SHOTS:
    shot('seated', (2.2, -0.55, 1.3), (0.0, -0.3, 0.7), 35, (960, 720))
if 'hands' in SHOTS:
    shot('hands', (0.55, -0.35, 1.15), (0.0, -0.55, 0.78), 50, (960, 720))
if 'back' in SHOTS:
    shot('back', (-0.9, 1.3, 1.5), (0.0, -0.2, 0.9), 40, (960, 720))
