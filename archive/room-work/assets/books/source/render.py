"""Cycles previews of out/books.blend. Run: /home/agent/bvenv/bin/python render.py [shot,...] [--samples N] [--pct P]"""
import bpy, math, os, sys
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'out')
args = sys.argv[1:]
samples = int(args[args.index('--samples') + 1]) if '--samples' in args else 96
pct = int(args[args.index('--pct') + 1]) if '--pct' in args else 100
shots = [a for a in args if not a.startswith('--') and not a.isdigit()] or ['hero']
bpy.ops.wm.open_mainfile(filepath=os.path.join(OUT, 'books.blend'))
sc = bpy.context.scene

def mat(name, col, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = col; b.inputs['Roughness'].default_value = rough; return m

def plane(name, size, loc, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.name = name
    o.scale = (size[0], size[1], 1); o.data.materials.append(m); return o

# room context: oat plaster wall behind everything, pale oak-ish floor, a desk top for the stack
wall = mat('wall', (0.62, 0.58, 0.52, 1), 0.9); floor = mat('floor', (0.45, 0.34, 0.24, 1), 0.55); desk = mat('desk', (0.55, 0.42, 0.30, 1), 0.45)
plane('wall', (12, 4), (1.5, 0.15, 2.0), (math.pi / 2, 0, 0), wall)
plane('floor', (12, 6), (1.5, -2.5, 0.0), (0, 0, 0), floor)
# move the wall shelves onto the wall at 1.45 m, the desk stack onto a desk top at 0.75 m
for o in bpy.data.objects:
    if o.name.startswith('obj_wallshelf') or o.name.startswith('spot_plant'):
        o.location.y += 0.15; o.location.z += 1.45
    if o.name.startswith('obj_desk'):
        o.location.y += 0.15 - 0.35; o.location.z += 0.75
bpy.ops.mesh.primitive_cube_add(location=(4.0, -0.15, 0.75 - 0.0125)); d = bpy.context.active_object; d.scale = (0.6, 0.3, 0.0125); d.data.materials.append(desk)

# light: big soft window from the left-front, cool sky, warm practical from the right
bpy.ops.object.light_add(type='AREA', location=(-1.6, -1.6, 1.9)); win = bpy.context.active_object
win.data.shape = 'RECTANGLE'; win.data.size = 1.6; win.data.size_y = 1.4; win.data.energy = 260; win.data.color = (1.0, 0.95, 0.88)
win.rotation_euler = (Vector((0.6, 0.2, 0.9)) - win.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(2.8, -2.0, 2.4)); fill = bpy.context.active_object
fill.data.size = 2.5; fill.data.energy = 70; fill.data.color = (0.85, 0.9, 1.0)
fill.rotation_euler = (Vector((1.0, 0.0, 1.0)) - fill.location).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='POINT', location=(0.9, -1.2, 2.3)); warm = bpy.context.active_object
warm.data.energy = 25; warm.data.color = (1.0, 0.8, 0.6); warm.data.shadow_soft_size = 0.3
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.55, 0.6, 0.68, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.2

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = samples; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1440, 900; sc.render.resolution_percentage = pct
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print('look', e)
sc.cycles.max_bounces = 6; sc.render.film_transparent = False

SHOTS = {  # cam position, target, vertical fov (deg)
    'hero': ((-0.20, -1.30, 1.20), (0.0, 0.05, 0.92), 55),      # the site's 'Books' stop, shelf-local
    'mid': ((0.12, -0.62, 1.02), (0.0, 0.0, 0.88), 42),
    'low': ((-0.18, -0.70, 0.62), (0.02, 0.0, 0.34), 44),
    'top': ((0.20, -0.62, 1.42), (0.0, 0.0, 1.55), 44),
    'spines': ((0.05, -0.42, 0.98), (0.05, 0.0, 0.96), 34),
    'full': ((0.55, -2.3, 1.05), (0.0, 0.0, 0.92), 50),
    'wallA': ((2.05, -0.55, 1.55), (2.0, 0.05, 1.53), 40),
    'wallB': ((2.85, -0.55, 1.50), (3.0, 0.05, 1.50), 40),
    'desk': ((3.75, -0.72, 1.05), (4.0, -0.2, 0.80), 38),
}
cam_data = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_data); sc.collection.objects.link(cam); sc.camera = cam
cam_data.sensor_fit = 'VERTICAL'; cam_data.clip_start = 0.02
for s in shots:
    p, t, fov = SHOTS[s]
    cam.location = p; cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
    cam_data.angle_y = math.radians(fov)
    sc.render.filepath = os.path.join(OUT, f'render_{s}.png')
    bpy.ops.render.render(write_still=True)
    print('wrote', sc.render.filepath)
