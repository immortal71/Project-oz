"""usage: python -I build_scene.py -- <tag> <cam1,cam2,...|all> [samples]   (writes /mnt/project-files/room-work/models/render_<tag>_<cam>.png)"""
import bpy, sys, math, json, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]
TAG, CAMS = a[0], a[1].split(',')
SAMPLES = int(a[2]) if len(a) > 2 else 96
M = '/mnt/project-files/room-work/models'
DEG = math.pi/180
P = json.load(open('/home/agent/work/models_w/placements_blender.json'))   # Blender-space: pos xyz, rot_z deg, scale
bpy.ops.wm.open_mainfile(filepath='/mnt/project-files/room-work/blender/bedroom.blend')
sc = bpy.context.scene
def rm_tree(o):
    for c in list(o.children): rm_tree(c)
    bpy.data.objects.remove(o)
rm_tree(bpy.data.objects['P_notebook'])
def load(glb, key, p):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{M}/{glb}.glb')
    objs = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new('N_'+key, None); sc.collection.objects.link(root)
    root.location = p['pos']; root.rotation_euler = (0, 0, p['rot_z']*DEG); root.scale = (p.get('scale', 1),)*3
    for o in objs:
        if o.parent is None: o.parent = root
    return root
for key, p in P.items():
    if p.get('skip'): continue
    if p.get('move'):
        r = bpy.data.objects['P_'+key]; r.location = p['pos']; r.rotation_euler[2] = p['rot_z']*DEG; continue
    load(p.get('file', key), key, p)
# cameras
CAMDEF = json.load(open('/home/agent/work/models_w/cams.json'))
def mkcam(name, loc, tgt, lens):
    c = bpy.data.cameras.new(name); c.lens = lens; c.sensor_fit = 'HORIZONTAL'; c.sensor_width = 36
    o = bpy.data.objects.new(name, c); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
hero = sc.camera
cy = sc.cycles; cy.samples = SAMPLES; sc.render.resolution_x = 1440; sc.render.resolution_y = 900
for name in (list(CAMDEF) + ['room']) if CAMS == ['all'] else CAMS:
    if name == 'room': sc.camera = hero
    else:
        d = CAMDEF[name]; sc.camera = mkcam(name, d['loc'], d['tgt'], d.get('lens', 70))
    sc.render.filepath = f'{M}/render_{TAG}_{name}.png'
    bpy.ops.render.render(write_still=True)
