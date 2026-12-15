"""Render the preview of laptop_bag.glb leaning on a desk side, warm lamp key and cool window fill.

    python preview.py [glb] [out.png] [view]      view: 34 (default), front, close
"""
import math
import os
import sys

import bpy
import mathutils

HERE = os.path.dirname(os.path.abspath(__file__))
args = [a for a in sys.argv[1:] if not a.startswith("-")]
GLB = args[0] if args else os.path.join(HERE, "laptop_bag.glb")
OUT = args[1] if len(args) > 1 else os.path.join(HERE, "preview.png")
VIEW = args[2] if len(args) > 2 else "34"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
bag = [o for o in sc.objects if o.type == "MESH"][0]
pts = [bag.matrix_world @ v.co for v in bag.data.vertices]
back = max(p.y for p in pts)


def mat(name, col, rough, noise_scale=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    if noise_scale:
        nt = m.node_tree
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (noise_scale, noise_scale * 30, noise_scale * 30)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexNoise")
        wv.inputs["Scale"].default_value = 1.0
        wv.inputs["Detail"].default_value = 8
        nt.links.new(mp.outputs["Vector"], wv.inputs["Vector"])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        mx.inputs[6].default_value = (*col, 1)
        mx.inputs[7].default_value = (col[0] * 0.75, col[1] * 0.72, col[2] * 0.7, 1)
        nt.links.new(wv.outputs["Fac"], mx.inputs["Factor"])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


# floor (warm oak boards) and the desk's side panel just behind the bag
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, 0))
floor = bpy.context.object
floor.data.materials.append(mat("floor", (0.30, 0.18, 0.09), 0.45, 1.5))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.15, back + 0.012, 0.375))
desk = bpy.context.object
desk.scale = (0.9, 0.024, 0.75)
desk.data.materials.append(mat("desk", (0.42, 0.27, 0.15), 0.5, 2))
bpy.ops.mesh.primitive_cube_add(size=1, location=(0.15, back + 0.012 - 0.31, 0.75 + 0.012))
top = bpy.context.object
top.scale = (0.9, 0.62, 0.024)
top.data.materials.append(mat("desktop", (0.42, 0.27, 0.15), 0.45, 2))
# back wall (oat)
bpy.ops.mesh.primitive_plane_add(size=4, location=(0, back + 0.55, 2), rotation=(math.radians(90), 0, 0))
bpy.context.object.data.materials.append(mat("wall", (0.55, 0.50, 0.42), 0.9))


def area(loc, energy, col, size, target=(0, 0, 0.25)):
    l = bpy.data.objects.new("L", bpy.data.lights.new("L", "AREA"))
    l.data.energy = energy
    l.data.color = col
    l.data.size = size
    l.location = loc
    l.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(l)


area((0.9, -0.5, 1.3), 90, (1.0, 0.72, 0.45), 0.35)       # warm desk lamp, about 3000 K
area((-1.6, -0.9, 1.2), 110, (0.62, 0.74, 1.0), 1.2)      # cool window light
area((0.2, -1.8, 0.5), 18, (1.0, 0.9, 0.8), 2.0)          # soft bounce
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.03, 1)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
sc.collection.objects.link(cam)
views = {
    "34": ((0.75, -1.05, 0.62), (0.0, 0.0, 0.22), 45),
    "front": ((0.05, -1.25, 0.42), (0.0, 0.0, 0.22), 45),
    "close": ((0.25, -0.45, 0.42), (0.0, -0.05, 0.30), 50),
}
loc, tgt, lens = views[VIEW]
cam.location = loc
cam.data.lens = lens
cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 128
sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x = 1280
sc.render.resolution_y = 960
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
