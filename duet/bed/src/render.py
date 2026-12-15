"""Render previews of ../bed.glb under warm bedside-lamp light (the GLB itself is imported,
so what you see is what ships). Usage: python src/render.py [samples] [width] [height]
Writes ../preview.png (3/4 view), ../preview_detail.png (fabric close-up) and ../preview_front.png.
"""
import math
import os
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
samples = int(sys.argv[1]) if len(sys.argv) > 1 else 64
W = int(sys.argv[2]) if len(sys.argv) > 2 else 960
H = int(sys.argv[3]) if len(sys.argv) > 3 else 540
only = sys.argv[4].split(",") if len(sys.argv) > 4 else None

bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, "bed.glb"))

s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = samples
s.cycles.use_denoising = True
s.render.resolution_x, s.render.resolution_y = W, H
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.0
w = bpy.data.worlds.new("w")
s.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.025, 0.04, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.6


def mat(name, col, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    return m


def plane(name, size, loc, rot, m):
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.scale = (*size, 1)
    o.data.materials.append(m)
    return o


# simple room corner: oak-ish floor, warm stone wall behind the headboard, side wall
plane("floor", (6, 6), (0, 0, 0), (0, 0, 0), mat("floor", (0.19, 0.13, 0.085), 0.45))
plane("wall_back", (6, 3), (0, 1.12, 1.5), (math.radians(90), 0, 0), mat("wall", (0.46, 0.44, 0.40), 0.85))
plane("wall_left", (6, 3), (-1.6, 0, 1.5), (0, math.radians(90), 0), mat("wall2", (0.44, 0.43, 0.40), 0.85))


def light(name, kind, loc, energy, color, size=0.1, target=None):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy
    d.color = color
    if kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    s.collection.objects.link(o)
    o.location = loc
    if target is not None:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


# bedside lamp (warm ~2700K) right of the headboard, at shade height
light("lamp_bedside", "POINT", (1.05, 0.85, 0.72), 120, (1.0, 0.70, 0.42), size=0.12)
# dim warm bounce from the ceiling and a cool window from the left/front
light("bounce", "AREA", (0.3, -0.2, 2.6), 22, (1.0, 0.85, 0.7), size=2.5, target=(0, 0, 0))
light("window", "AREA", (-2.4, -1.4, 1.5), 55, (0.55, 0.66, 1.0), size=1.4, target=(0, 0.2, 0.4))

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
s.collection.objects.link(cam)
s.camera = cam
shots = {
    "preview": ((2.25, -2.55, 1.55), (0.0, 0.05, 0.42), 30),
    "preview_front": ((0.0, -3.4, 1.25), (0.0, 0.1, 0.45), 32),
    "preview_detail": ((0.62, -0.38, 0.78), (0.05, 0.25, 0.47), 45),
    "preview_fabric": ((0.38, -0.12, 0.70), (0.22, 0.08, 0.47), 60),
}
for name, (loc, tgt, lens) in shots.items():
    if only and name not in only:
        continue
    cam.location = loc
    cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cam_d.lens = lens
    s.render.filepath = os.path.join(ROOT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("wrote", s.render.filepath, flush=True)
