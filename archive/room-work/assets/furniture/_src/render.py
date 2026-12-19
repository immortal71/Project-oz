"""Stage the new furniture in a copy of bedroom.blend (old pieces hidden) and render Cycles shots.
Run: cd /tmp && /home/agent/bvenv/bin/python render.py -- [--quick] [--only name,name] [--save]
The shared bedroom.blend is opened read-only; the staged scene is saved as assets/furniture/bedroom_furniture.blend.
"""
import bpy, sys, os, math
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from placements import ITEMS, LAMP_LIGHT
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.normpath(os.path.join(HERE, '..'))
argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
QUICK = '--quick' in argv
ONLY = argv[argv.index('--only') + 1].split(',') if '--only' in argv else None
D = math.radians

bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
sc = bpy.context.scene
coll = bpy.data.collections.new('furniture_w2'); sc.collection.children.link(coll)

def hide(name):
    o = bpy.data.objects.get(name)
    if not o: print('missing', name); return
    for x in [o] + list(o.children_recursive):
        x.hide_render = True; x.hide_viewport = True

for k, it in ITEMS.items():
    for h in it['hide_blend']: hide(h)
# vintage leather books on the old pipe shelves belong to the bookshelf curator; hidden here so the new shelf reads alone
for h in ('P_booksA', 'P_booksB'): hide(h)
# the blend still carries the old blazer avatar (not the current figure): hidden so the chair can be judged
hide('P_avatar')

roots = {}
for k, it in ITEMS.items():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(OUT, it['glb']))
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('W2_' + k, None); coll.objects.link(root)
    root.location = it['pos']; root.rotation_euler = (0, 0, D(it['rot']))
    for o in new:
        for c in o.users_collection: c.objects.unlink(o)
        coll.objects.link(o)
        if o.parent is None: o.parent = root
    roots[k] = root

# the LED head as a real light (area, pointing down the head normal)
ll = LAMP_LIGHT
ld = bpy.data.lights.new('W2_lamp_led', 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = ll['size']
ld.energy = ll['watts_cycles']; ld.use_temperature = True if hasattr(ld, 'use_temperature') else None
if hasattr(ld, 'temperature'): ld.temperature = ll['kelvin']
else: ld.color = (1.0, 0.87, 0.74)
lo = bpy.data.objects.new('W2_lamp_led', ld); coll.objects.link(lo)
lo.parent = roots['lamp']; lo.location = ll['local_pos']
lo.rotation_euler = (0, -D(ll['tilt_deg']), 0)  # area lights emit along -Z; +7 deg about Y matches the head's dip

cam = sc.camera
cy = sc.cycles
cy.use_denoising = True
def shot(name, loc, tgt, lens, w=1440, h=900, s=48):
    if ONLY and name not in ONLY: return
    c = bpy.data.objects.new('cam_' + name, bpy.data.cameras.new('cam_' + name)); coll.objects.link(c)
    c.location = loc; c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens; c.data.sensor_width = 36
    sc.camera = c
    sc.render.resolution_x, sc.render.resolution_y = (w // 3, h // 3) if QUICK else (w, h)
    cy.samples = 16 if QUICK else s
    sc.render.filepath = os.path.join(OUT, '_src' if QUICK else '', ('q_' if QUICK else 'render_') + name + '.png')
    bpy.ops.render.render(write_still=True)
    print('saved', sc.render.filepath)

shot('desk', (-0.05, -0.05, 1.45), (-0.95, 1.25, 0.62), 30)
shot('chair', (-0.05, 0.05, 0.95), (-0.86, 0.66, 0.5), 35)
shot('desk_under', (-0.25, 0.80, 0.32), (-0.95, 1.50, 0.62), 28)
shot('lamp', (-0.75, 0.75, 1.15), (-1.30, 1.40, 0.92), 40)
shot('shelf_back', (-0.45, 0.35, 1.55), (-1.0, 1.55, 1.45), 32)
shot('frame_lorenz', (-0.2, -1.05, 1.6), (-1.8, -1.10, 1.62), 40)
shot('right_wall', (0.9, -0.35, 1.55), (2.5, -0.40, 1.55), 30)
if not ONLY or 'hero' in ONLY:
    sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = (480, 300) if QUICK else (1440, 900)
    cy.samples = 16 if QUICK else 96
    sc.render.filepath = os.path.join(OUT, '_src' if QUICK else '', ('q_' if QUICK else 'render_') + 'hero.png')
    bpy.ops.render.render(write_still=True); print('saved hero')
sc.camera = cam
if '--save' in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'bedroom_furniture.blend'), compress=True)
