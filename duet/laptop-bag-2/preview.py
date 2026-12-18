"""Render laptop_bag.glb leaning on the room desk's front right leg (real desk sizes:
50 mm square legs, 30 mm top at 0.75 m, 80 mm aprons), warm lamp key and cool window fill.

    python preview.py preview_src.glb out.png [34|close]

Blender's importer does not read meshopt, so render from an uncompressed copy:
    gltf-transform optimize ../laptop-bag/laptop_bag.glb preview_src.glb --compress false \
        --texture-compress webp --texture-size 1024 --simplify false --join false
"""
import math, sys
import bpy, mathutils

args = [a for a in sys.argv[1:] if not a.startswith("-")]
GLB, OUT = args[0], args[1]
VIEW = args[2] if len(args) > 2 else "34"

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=GLB)
bag = [o for o in sc.objects if o.type == "MESH"][0]
back = max((bag.matrix_world @ v.co).y for v in bag.data.vertices)


def mat(name, col, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    return m


def box(size, loc, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.scale = size; o.data.materials.append(m)
    bpy.ops.object.modifier_add(type="BEVEL"); o.modifiers[-1].width = 0.003; o.modifiers[-1].segments = 2


oak = mat("oak", (0.26, 0.13, 0.055), 0.5)
bpy.ops.mesh.primitive_plane_add(size=5, location=(0, 0, 0))
bpy.context.object.data.materials.append(mat("floor", (0.28, 0.17, 0.09), 0.45))
# Desk in this frame: +X runs toward the room's back wall, +Y runs along the desk away from the bag.
ly = back + 0.025                       # leg centre: its outer face touches the bag's back
box((0.05, 0.05, 0.72), (0, ly, 0.36), oak)            # front right leg
box((0.05, 0.05, 0.72), (0.48, ly, 0.36), oak)         # back right leg
box((0.6, 1.2, 0.03), (0.24, ly - 0.06 + 0.6, 0.735), oak)   # top (overhangs the leg by 35 mm)
box((0.43, 0.02, 0.08), (0.24, ly, 0.68), oak)         # side apron
bpy.ops.mesh.primitive_plane_add(size=5, location=(1.0, 0, 2), rotation=(0, math.radians(90), 0))
bpy.context.object.data.materials.append(mat("wall", (0.55, 0.50, 0.42), 0.9))


def area(loc, energy, col, size, target=(0, 0, 0.25)):
    l = bpy.data.objects.new("L", bpy.data.lights.new("L", "AREA"))
    l.data.energy, l.data.color, l.data.size, l.location = energy, col, size, loc
    l.rotation_euler = (mathutils.Vector(target) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(l)


area((0.4, -0.6, 1.4), 90, (1.0, 0.72, 0.45), 0.35)
area((-1.6, -0.6, 1.2), 120, (0.62, 0.74, 1.0), 1.2)
area((-0.3, -1.8, 0.5), 20, (1.0, 0.9, 0.8), 2.0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.03, 1)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
loc, tgt, lens = {"34": ((-0.85, -1.05, 0.75), (0.05, 0.1, 0.3), 40),
                  "close": ((-0.3, -0.5, 0.45), (0.0, 0.0, 0.28), 50)}[VIEW]
cam.location, cam.data.lens = loc, lens
cam.rotation_euler = (mathutils.Vector(tgt) - mathutils.Vector(loc)).to_track_quat("-Z", "Y").to_euler()
sc.camera = cam
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 96; sc.cycles.use_denoising = True
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.resolution_x, sc.render.resolution_y = 1280, 960
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 88
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
