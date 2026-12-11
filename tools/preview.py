"""Shared preview renderer. Every agent uses this so all objects are judged under the same light.

Usage inside a bpy script (run with python):
    import sys; sys.path.insert(0, "/home/oz/project-oz/tools")
    from preview import render_previews
    render_previews(collection_or_objects, "/home/oz/project-oz/objects/<name>")

Writes preview_front.png and preview_34.png (640x360) plus preview_detail.png (close-up).
Lighting matches the room: warm desk-lamp key (~3000K), cool blue window fill, soft rim.
"""
import math
import bpy
from mathutils import Vector


def _bbox(objs):
    pts = []
    for o in objs:
        if o.type not in {"MESH", "CURVE", "SURFACE", "META", "FONT"}:
            continue
        for c in o.bound_box:
            pts.append(o.matrix_world @ Vector(c))
    if not pts:
        return Vector((0, 0, 0)), 1.0
    mn = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    mx = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return (mn + mx) / 2, max((mx - mn).length, 0.05)


def _setup_scene(samples=48, res=(640, 360)):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.render.threads_mode = "FIXED"
    s.render.threads = 1  # many agents share 2 cores; keep each render polite
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    try:
        s.view_settings.view_transform = "AgX"
    except TypeError:
        s.view_settings.view_transform = "Filmic"
    s.view_settings.look = "None"
    w = s.world or bpy.data.worlds.new("PreviewWorld")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (0.012, 0.016, 0.03, 1)
    bg.inputs[1].default_value = 1.0
    return s


def _light(name, kind, loc, target, energy, color, size=0.5):
    data = bpy.data.lights.new(name, kind)
    data.energy = energy
    data.color = color
    if kind == "AREA":
        data.size = size
    ob = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    d = Vector(target) - Vector(loc)
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def render_previews(objs, out_dir, samples=48, floor=True):
    import os
    os.makedirs(out_dir, exist_ok=True)
    if isinstance(objs, bpy.types.Collection):
        objs = list(objs.all_objects)
    objs = list(objs)
    s = _setup_scene(samples)
    c, size = _bbox(objs)
    temp = []
    if floor:
        bpy.ops.mesh.primitive_plane_add(size=size * 12, location=(c.x, c.y, min(
            (o.matrix_world @ Vector(b)).z for o in objs if o.type == "MESH" for b in o.bound_box)))
        fl = bpy.context.object
        m = bpy.data.materials.new("PV_floor")
        m.use_nodes = True
        p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (0.16, 0.12, 0.09, 1)
        p.inputs["Roughness"].default_value = 0.6
        fl.data.materials.append(m)
        temp.append(fl)
    r = size * 1.6
    temp.append(_light("PV_key_lamp", "AREA", c + Vector((r * 0.7, -r * 0.6, r * 0.8)), c, 60 * size ** 2 * 6, (1.0, 0.78, 0.55), size * 0.4))
    temp.append(_light("PV_fill_window", "AREA", c + Vector((-r, r * 0.4, r * 0.5)), c, 40 * size ** 2 * 6, (0.55, 0.68, 1.0), size * 1.2))
    temp.append(_light("PV_rim", "AREA", c + Vector((0, r, r * 0.9)), c, 30 * size ** 2 * 6, (1, 1, 1), size * 0.6))
    cam_data = bpy.data.cameras.new("PV_cam")
    cam_data.lens = 50
    cam = bpy.data.objects.new("PV_cam", cam_data)
    s.collection.objects.link(cam)
    temp.append(cam)
    s.camera = cam
    shots = {
        "preview_front": (0, -1, 0.25, 1.9),
        "preview_34": (0.75, -0.8, 0.55, 1.9),
        "preview_detail": (0.45, -0.6, 0.35, 1.0),
    }
    paths = []
    for name, (dx, dy, dz, dist) in shots.items():
        v = Vector((dx, dy, dz)).normalized() * size * dist
        cam.location = c + v
        cam.rotation_euler = (c - cam.location).to_track_quat("-Z", "Y").to_euler()
        s.render.filepath = os.path.join(out_dir, name + ".png")
        bpy.ops.render.render(write_still=True)
        paths.append(s.render.filepath)
    for t in temp:
        bpy.data.objects.remove(t, do_unlink=True)
    return paths


def export_glb(objs, path):
    """Export only the given objects as GLB (Y-up, applied modifiers, Draco off; we compress later)."""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True,
                              export_apply=True, export_yup=True)
    return path
