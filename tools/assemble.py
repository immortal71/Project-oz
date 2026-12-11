"""Assemble the room from every object's GLB using room/layout.json, then render the hero shots.
Run: python /home/oz/project-oz/tools/assemble.py [samples] [width]
Writes /home/oz/project-oz/scene/room_assembled.blend and renders shot_*.png."""
import bpy, json, math, os, sys
from mathutils import Vector

P = "/home/oz/project-oz"
OBJ = P + "/objects"
OUT = P + "/scene"
os.makedirs(OUT, exist_ok=True)
args = [a for a in sys.argv if a.replace(".", "").isdigit()]
SAMPLES = int(args[0]) if args else 64
WIDTH = int(args[1]) if len(args) > 1 else 960

bpy.ops.wm.read_factory_settings(use_empty=True)
L = json.load(open(OBJ + "/room/layout.json"))["objects"]


def place(glb, key=None, pos=None, rot=0.0, name=None):
    if not os.path.exists(glb):
        print("MISSING", glb)
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=glb)
    new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new("place_" + (name or os.path.basename(glb)), None)
    bpy.context.scene.collection.objects.link(root)
    for o in new:
        if o.parent is None:
            o.parent = root
    if key:
        pos, rot = L[key]["pos"], L[key].get("rot_z_deg", 0)
    root.location = Vector(pos or (0, 0, 0))
    root.rotation_euler = (0, 0, math.radians(rot))
    print("placed", name or glb, len(new), "objects")
    return root


place(OBJ + "/room/room.glb", pos=(0, 0, 0), name="room")
for key, f in [("desk", "desk_chair/desk.glb"), ("chair", "desk_chair/chair.glb"),
               ("laptop", "laptop/laptop.glb"), ("lamp", "lamp/lamp.glb"),
               ("cube", "desk_props/rubiks_cube.glb"), ("jar", "desk_props/specimen_jar.glb"),
               ("mug", "desk_props/coffee_mug.glb"), ("chess", "chess/chess.glb"),
               ("whiteboard", "whiteboard/whiteboard.glb"), ("telescope", "telescope/telescope.glb"),
               ("bookshelf", "bookshelf/bookshelf.glb"), ("dresser", "dresser/dresser.glb"),
               ("bike", "bike/bike.glb")]:
    place(f"{OBJ}/{f}", key=key, name=key)
# pen cup and sticky notes: free spots on the desk
place(OBJ + "/desk_props/pen_cup.glb", pos=(-1.50, 1.20, 0.75), name="pen_cup")
place(OBJ + "/desk_props/sticky_notes.glb", pos=(-0.62, 1.02, 0.75), rot=-12, name="sticky")
# avatar: its origin convention is reported in avatar/NOTES.md; default = floor point under the hips
AV = json.load(open(OBJ + "/avatar/placement.json")) if os.path.exists(OBJ + "/avatar/placement.json") else {}
av_pos = AV.get("pos", [L["avatar_seat"]["pos"][0], L["avatar_seat"]["pos"][1], 0.0])
place(OBJ + "/avatar/avatar.glb", pos=av_pos, rot=AV.get("rot_z_deg", 180), name="avatar")

# ---- lighting: warm lamp, cool window, dark blue world ----
s = bpy.context.scene
w = bpy.data.worlds.new("Night"); s.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.01, 0.014, 0.035, 1); bg.inputs[1].default_value = 1


def light(name, kind, loc, target, energy, color, size=0.3):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color
    if kind == "AREA": d.size = size
    if kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


light("L_lamp", "SPOT", (-1.25, 1.38, 1.18), (-0.9, 1.2, 0.75), 120, (1.0, 0.72, 0.45), 0.06).data.spot_size = math.radians(110)
light("L_lamp_bounce", "POINT", (-1.0, 1.1, 1.3), (0, 0, 0), 25, (1.0, 0.75, 0.5), 0.3)
light("L_window", "AREA", (0.3, 2.3, 1.6), (0.3, 0.0, 0.6), 220, (0.45, 0.6, 1.0), 1.2)
light("L_moon_fill", "AREA", (2.5, -4.0, 4.0), (0, 0, 0.5), 400, (0.55, 0.65, 1.0), 3.0)
light("L_screen", "AREA", (-0.80, 1.05, 0.95), (-0.86, 0.6, 1.2), 6, (0.6, 0.75, 1.0), 0.3)

s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = SAMPLES; s.cycles.use_denoising = True
s.render.resolution_x = WIDTH; s.render.resolution_y = int(WIDTH * 9 / 16)
try: s.view_settings.view_transform = "AgX"
except TypeError: s.view_settings.view_transform = "Filmic"


def shot(name, loc, target, lens=35):
    c = bpy.data.cameras.new(name); c.lens = lens
    o = bpy.data.objects.new(name, c); s.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    s.camera = o; s.render.filepath = f"{OUT}/{name}.png"
    bpy.ops.render.render(write_still=True); print("rendered", name)


bpy.ops.wm.save_as_mainfile(filepath=OUT + "/room_assembled.blend")
only = os.environ.get("SHOTS", "behind,cutaway,desk,laptop_back").split(",")
if "behind" in only: shot("shot_behind_head", (-0.86, 0.05, 1.55), (-0.86, 1.45, 0.95), 32)
if "cutaway" in only: shot("shot_cutaway", (-1.2, -6.4, 3.9), (0.15, 0.2, 0.2), 28)
if "desk" in only: shot("shot_desk_props", (-0.25, 0.95, 1.10), (-0.95, 1.38, 0.80), 30)
if "laptop_back" in only: shot("shot_laptop_back", (-0.62, 1.56, 0.98), (-0.82, 1.22, 0.86), 22)
