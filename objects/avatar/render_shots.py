# exec'd from build.py (or standalone on avatar.blend). Shared-preview lighting, extra close-ups.
import sys as _s
_s.path.insert(0, "/home/user/project-oz/tools")
import preview as PV
RES = (640, 360); SAMPLES = 32
shots_arg = [a.split("=", 1)[1] for a in sys.argv if a.startswith("--shots=")]
WANT = set(shots_arg[0].split(",")) if shots_arg else None
scn = bpy.context.scene
PV._setup_scene(SAMPLES, RES)
scn.render.threads = 2
meshes = [o for o in scn.objects if o.type == "MESH" and not o.hide_render]
c, size = PV._bbox(meshes)
fz = min((o.matrix_world @ Vector(b)).z for o in meshes for b in o.bound_box)
bpy.ops.mesh.primitive_plane_add(size=size * 12, location=(c.x, c.y, 0))
fl = bpy.context.object; fm = bpy.data.materials.new("PV_floor"); fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.16, 0.12, 0.09, 1); fl.data.materials.append(fm)
r = size * 1.6
PV._light("PV_key_lamp", "AREA", c + Vector((r * 0.7, -r * 0.6, r * 0.8)), c, 60 * size ** 2 * 6, (1.0, 0.78, 0.55), size * 0.4)
PV._light("PV_fill_window", "AREA", c + Vector((-r, r * 0.4, r * 0.5)), c, 40 * size ** 2 * 6, (0.55, 0.68, 1.0), size * 1.2)
PV._light("PV_rim", "AREA", c + Vector((0, r, r * 0.9)), c, 30 * size ** 2 * 6, (1, 1, 1), size * 0.6)
cam = bpy.data.objects.new("PV_cam", bpy.data.cameras.new("PV_cam")); scn.collection.objects.link(cam); scn.camera = cam

pbn = ao.pose.bones
headp = ao.matrix_world @ pbn["head"].matrix.translation + Vector((0, -0.03, 0.06))
handp = {s: ao.matrix_world @ pbn[f"middle_01_{s}"].matrix.translation for s in "lr"}
shots = {}
for name, (dx, dy, dz, dist) in {"preview_front": (0, -1, 0.25, 1.9), "preview_34": (0.75, -0.8, 0.55, 1.9), "preview_detail": (0.45, -0.6, 0.35, 1.0)}.items():
    v = Vector((dx, dy, dz)).normalized() * size * dist
    shots[name] = (c + v, c, 50)
shots["preview_behind"] = (headp + Vector((0.05, 0.85, 0.55)), headp + Vector((0, -0.25, -0.25)), 40)
_dg = bpy.context.evaluated_depsgraph_get(); _e = bpy.data.objects["obj_avatar_eyes"].evaluated_get(_dg)
_ev = [_e.matrix_world @ v.co for v in _e.to_mesh().vertices]; eyesc = sum(_ev, Vector()) / len(_ev)
_hb = pbn["head"]; _R = (_hb.matrix @ ao.data.bones["head"].matrix_local.inverted()).to_3x3()
fwd = (_R @ Vector((0, -1, 0))).normalized(); upv = (_R @ Vector((0, 0, 1))).normalized()
facec = eyesc - upv * 0.03 + fwd * 0.0
shots["preview_face_close"] = (facec + (fwd * 0.5 + Vector((0.28, 0, 0))).normalized() * 0.55 + upv * 0.03, facec, 85)
shots["preview_hands_close"] = ((handp["l"] + handp["r"]) / 2 + Vector((0.18, -0.38, 0.22)), (handp["l"] + handp["r"]) / 2, 50)
shots["preview_hands_close_b"] = (handp["l"] + Vector((0.32, -0.05, 0.06)), handp["l"] + Vector((-0.04, 0, 0)), 50)
shots["face_render_front"] = (facec + fwd * 0.62 - upv * 0.12, facec + upv * 0.02, 70)
for name, (loc, tgt, lens) in shots.items():
    if WANT and name not in WANT: continue
    cam.location = loc; cam.data.lens = lens
    cam.rotation_euler = (tgt - loc).to_track_quat("-Z", "Y").to_euler()
    if name == "face_render_front":
        scn.render.resolution_x, scn.render.resolution_y = 480, 640
    else:
        scn.render.resolution_x, scn.render.resolution_y = RES
    scn.view_settings.exposure = -2.2 if 'face' in name else (-1.2 if 'hands' in name else -0.4)
    scn.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("rendered", name)
