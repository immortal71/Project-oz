"""Desk + spindle-back chair. Run: python build.py [--render]
Wood grain is generated procedurally (wave + fractal noise, same idea as Blender's Wave/Noise
textures) in numpy and saved as 1K PNGs so it survives GLB export (procedural nodes do not)."""
import sys, os, math
import numpy as np
from PIL import Image
import bpy, bmesh
from mathutils import Vector

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/oz/project-oz/tools")
rng = np.random.default_rng(7)


# ---------------------------------------------------------------- textures
def fnoise(h, w, octaves=5, base=4, seed=0):
    r = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gh, gw = base * 2 ** o + 1, base * 2 ** o * max(1, w // h) + 1
        g = r.random((gh, gw)).astype(np.float32)
        img = np.array(Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
        out += img * amp; tot += amp; amp *= 0.5
    return out / tot


def wood(h, w, seed, stretch=1.0, fine=1.0):
    """Grain runs along U (x). Wave texture distorted by noise = growth rings."""
    y = np.linspace(0, 1, h)[:, None]; x = np.linspace(0, 1, w)[None, :]
    n = fnoise(h, w, 5, 3, seed)
    n2 = fnoise(h, w, 4, 24, seed + 1)
    nboards = 3
    board = np.minimum((y * nboards).astype(int), nboards - 1)        # glued-up boards
    off = np.array([0.0, 0.37, 0.71])[board]
    freq = np.array([13.0, 17.0, 11.0])[board] * fine
    bend = (0.35 / fine) * np.sin(x * math.pi * 2 * (0.6 + 0.3 * board) * stretch + board * 2.1)
    ring = np.sin((y * freq + off * 9 + n * 2.2 + bend + 0.15 * n2) * math.pi * 2)
    ring = np.clip(ring, 0, 1) ** 6                                      # thin late-wood lines
    fibre = fnoise(h, w, 3, 160, seed + 2)
    fibre = np.repeat(fibre[:, :1], w, 1) * 0.6 + fibre * 0.4            # streaky pores
    tone = fnoise(h, w, 3, 2, seed + 5) + 0.12 * (board - 1)             # board-to-board colour shift
    t = 0.45 * ring + 0.3 * fibre + 0.35 * tone
    light = np.array([0.26, 0.13, 0.055]); dark = np.array([0.085, 0.038, 0.015])  # oiled oak/walnut
    col = light[None, None] * (1 - t[..., None]) + dark[None, None] * t[..., None]
    rough = 0.30 + 0.15 * ring + 0.10 * fnoise(h, w, 4, 6, seed + 3)
    return col, rough


def save(arr, name, gray=False):
    a = np.clip(arr, 0, 1)
    if not gray:
        a = a ** (1 / 2.2)
    img = Image.fromarray((a * 255).astype(np.uint8), "L" if gray else "RGB")
    p = os.path.join(D, name); img.save(p); return p


def make_textures():
    # desk top: 1024x512 maps 1.2 x 0.6 m exactly (planar UV)
    h, w = 512, 1024
    col, rough = wood(h, w, 11, 2.0)
    yy, xx = np.mgrid[0:h, 0:w]
    X = xx / w * 1.2 - 0.6; Y = yy / h * 0.6 - 0.3   # metres, Y=0 front edge row 0
    # forearm wear: two soft patches near the front edge, left of centre and right
    wear = np.zeros((h, w), np.float32)
    for cx in (-0.22, 0.18):
        wear += np.exp(-(((X - cx) / 0.16) ** 2 + ((Y + 0.24) / 0.07) ** 2))
    wear *= 0.6 + 0.4 * fnoise(h, w, 4, 10, 40)
    col = col * (1 + 0.22 * wear[..., None])                       # varnish worn: paler, drier
    rough = rough + 0.32 * wear
    # mug rings (two partial rings)
    for cx, cy, r, s in ((0.34, 0.06, 0.042, 0.55), (0.40, 0.11, 0.041, 0.35)):
        d = np.sqrt((X - cx) ** 2 + (Y - cy) ** 2)
        ang = np.arctan2(Y - cy, X - cx)
        ringm = np.exp(-((d - r) / 0.0025) ** 2) * (0.5 + 0.5 * np.sin(ang * 1.3 + cx * 9)) * s
        col = col * (1 - 0.35 * ringm[..., None]); rough = rough + 0.25 * ringm
    # scratches: thin random lines, lighter and rougher
    sc = Image.new("L", (w, h), 0)
    from PIL import ImageDraw
    dr = ImageDraw.Draw(sc)
    r2 = np.random.default_rng(3)
    for _ in range(26):
        x0, y0 = r2.uniform(80, w - 80), r2.uniform(20, h * 0.7)
        a = r2.uniform(-0.6, 0.6); L = r2.uniform(15, 90)
        dr.line([(x0, y0), (x0 + L * math.cos(a), y0 + L * math.sin(a))], fill=int(r2.uniform(70, 170)), width=1)
    sc = np.array(sc, np.float32) / 255
    col = col * (1 + 0.5 * sc[..., None]); rough = rough + 0.3 * sc
    # faint dust at the back
    dust = np.clip((Y - 0.18) / 0.12, 0, 1) * fnoise(h, w, 4, 20, 50)
    col = col * (1 - 0.25 * dust[..., None]) + 0.45 * 0.25 * dust[..., None]; rough += 0.25 * dust
    save(col[::-1], "T_desk_top_col.png"); save(rough[::-1], "T_desk_top_rough.png", True)
    # generic wood for legs/apron/chair, 1024 square
    for name, seed in (("desk", 21), ("chair", 31)):
        c, r = wood(1024, 1024, seed, 1.0, fine=3.0)
        if name == "chair":
            c = c * np.array([1.05, 0.98, 0.92])  # slightly different batch of timber
        save(c, f"T_{name}_wood_col.png"); save(r, f"T_{name}_wood_rough.png", True)


# ---------------------------------------------------------------- materials
def mat(name, col, rough, wear_edges=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexImage"); tc.image = bpy.data.images.load(os.path.join(D, col))
    tr = nt.nodes.new("ShaderNodeTexImage"); tr.image = bpy.data.images.load(os.path.join(D, rough))
    tr.image.colorspace_settings.name = "Non-Color"
    nt.links.new(tc.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(tr.outputs["Color"], p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Coat Weight"].default_value = 0.0
    return m


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def box(name, size, loc, bev=0.002, segs=2):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    b = o.modifiers.new("bev", "BEVEL"); b.width = bev; b.segments = segs; b.limit_method = "ANGLE"
    return o


def cyl(name, r1, r2, depth, loc, rot=(0, 0, 0), verts=16):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    for p in o.data.polygons: p.use_smooth = True
    b = o.modifiers.new("bev", "BEVEL"); b.width = 0.0015; b.segments = 1; b.limit_method = "ANGLE"
    return o


def finish(objs, m, uv="smart", planar=None):
    for o in objs:
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.select_all(action="DESELECT"); o.select_set(True)
        bpy.ops.object.modifier_apply(modifier="bev")
        bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        o.data.materials.append(m)
        if planar:
            uvl = o.data.uv_layers.new(name="UV")
            for loop in o.data.loops:
                v = o.data.vertices[loop.vertex_index].co + o.location
                uvl.data[loop.index].uv = ((v.x - planar[0]) / planar[2], (v.y - planar[1]) / planar[3])
        else:
            bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.cube_project(cube_size=0.5)
            bpy.ops.object.mode_set(mode="OBJECT")
        for p in o.data.polygons:
            if len(p.vertices) == 4 and o.name.endswith(("top", "apron_f", "apron_b", "apron_l", "apron_r", "seat")):
                p.use_smooth = False


def build_desk():
    W, Dp, H, T = 1.2, 0.6, 0.75, 0.03
    top = box("obj_desk_top", (W, Dp, T), (0, 0, H - T / 2), bev=0.004, segs=3)
    parts = []
    lw, inset = 0.05, 0.035
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * (W / 2 - inset - lw / 2); y = sy * (Dp / 2 - inset - lw / 2)
            l = box(f"obj_desk_leg_{'r' if sx > 0 else 'l'}{'b' if sy > 0 else 'f'}", (lw, lw, H - T), (x, y, (H - T) / 2), 0.003)
            parts.append(l)
    ah = 0.08; az = H - T - ah / 2
    parts.append(box("obj_desk_apron_f", (W - 2 * inset - 2 * lw, 0.02, ah), (0, -(Dp / 2 - inset - 0.012), az)))
    parts.append(box("obj_desk_apron_b", (W - 2 * inset - 2 * lw, 0.02, ah), (0, Dp / 2 - inset - 0.012, az)))
    parts.append(box("obj_desk_apron_l", (0.02, Dp - 2 * inset - 2 * lw, ah), (-(W / 2 - inset - 0.012), 0, az)))
    parts.append(box("obj_desk_apron_r", (0.02, Dp - 2 * inset - 2 * lw, ah), (W / 2 - inset - 0.012, 0, az)))
    finish([top], mat("M_desk_top", "T_desk_top_col.png", "T_desk_top_rough.png"), planar=(-0.6, -0.3, 1.2, 0.6))
    finish(parts, mat("M_desk_frame", "T_desk_wood_col.png", "T_desk_wood_rough.png"))
    return [top] + parts


def build_chair():
    SW, SD, SH, ST = 0.42, 0.40, 0.45, 0.028
    objs = []
    seat = box("obj_chair_seat", (SW, SD, ST), (0, 0, SH - ST / 2), bev=0.006, segs=3)
    # slightly dished seat: lower the middle of the top
    objs.append(seat)
    lx, ly = SW / 2 - 0.035, SD / 2 - 0.035
    for sx in (-1, 1):  # front legs, splayed a touch
        objs.append(cyl(f"obj_chair_leg_f{'r' if sx > 0 else 'l'}", 0.016, 0.019, SH - ST, (sx * lx, -ly, (SH - ST) / 2), (math.radians(-2), math.radians(sx * 2), 0)))
    BH = 0.88
    for sx in (-1, 1):  # rear posts run from floor to backrest top, raked back
        o = cyl(f"obj_chair_post_{'r' if sx > 0 else 'l'}", 0.017, 0.016, BH, (sx * lx, ly + 0.02, BH / 2), (math.radians(-6), 0, 0))
        objs.append(o)
    for i, (z, y0) in enumerate(((0.16, None),)):
        pass
    # stretchers
    objs.append(cyl("obj_chair_str_l", 0.009, 0.009, 2 * ly, (-lx, 0, 0.16), (math.radians(90), 0, 0), 8))
    objs.append(cyl("obj_chair_str_r", 0.009, 0.009, 2 * ly, (lx, 0, 0.16), (math.radians(90), 0, 0), 8))
    objs.append(cyl("obj_chair_str_f", 0.009, 0.009, 2 * lx, (0, -ly, 0.22), (0, math.radians(90), 0), 8))
    # back: curved top rail (bent box) + spindles, following rake
    rake = math.tan(math.radians(6))
    zt = 0.82; yt = ly + 0.02 + rake * (zt - BH / 2)
    rail = box("obj_chair_rail", (2 * lx + 0.04, 0.022, 0.07), (0, yt, zt), 0.004, 2)
    rail.data.vertices  # bend via simple deform
    sd = rail.modifiers.new("bend", "SIMPLE_DEFORM"); sd.deform_method = "BEND"; sd.angle = math.radians(-25); sd.deform_axis = "Z"
    rail.data.update()
    bpy.context.view_layer.objects.active = rail; rail.select_set(True)
    bpy.ops.object.modifier_apply(modifier="bev"); bpy.ops.object.modifier_apply(modifier="bend")
    b = rail.modifiers.new("bev", "BEVEL"); b.width = 0.0001; b.segments = 1
    objs.append(rail)
    n = 5
    for i in range(n):
        x = (i - (n - 1) / 2) * (2 * lx - 0.04) / (n - 1)
        z0, z1 = SH, zt - 0.03
        zm = (z0 + z1) / 2
        ybase = ly - 0.01 + rake * (zm - SH) + 0.004 * x * x / 0.03
        objs.append(cyl(f"obj_chair_spindle_{i}", 0.0075, 0.0095, z1 - z0, (x, ybase, zm), (math.radians(-6), 0, 0), 8))
    m = mat("M_chair_wood", "T_chair_wood_col.png", "T_chair_wood_rough.png")
    finish(objs, m)
    # dish the seat
    for v in seat.data.vertices:
        if v.co.z > SH - 0.002:
            d = (v.co.x / (SW / 2)) ** 2 + ((v.co.y + 0.03) / (SD / 2)) ** 2
            v.co.z -= 0.006 * max(0.0, 1 - d)
    return objs


def join(objs, name):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); o = bpy.context.object; o.name = name
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    # origin bottom-centre
    import mathutils
    zs = [v.co.z for v in o.data.vertices]
    return o


def tris(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


if __name__ == "__main__":
    make_textures()
    reset()
    desk = join(build_desk(), "obj_desk")
    chair = join(build_chair(), "obj_chair")
    for o in (desk, chair):
        o.data.uv_layers[0].name = "UVMap"
    import preview
    print("TRIS desk", tris(desk), "chair", tris(chair))
    preview.export_glb([desk], os.path.join(D, "desk.glb"))
    preview.export_glb([chair], os.path.join(D, "chair.glb"))
    # preview pose: chair pulled out and turned a few degrees, as if just left
    chair.location = (0.08, -0.52, 0); chair.rotation_euler = (0, 0, math.radians(172))
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "desk_chair.blend"))
    if "--render" in sys.argv:
        orig = preview._setup_scene
        def small(samples=24, res=(480, 270)):
            s = orig(24, (480, 270)); s.render.threads_mode = "FIXED"; s.render.threads = 1; return s
        preview._setup_scene = small
        preview.render_previews([desk, chair], D, samples=24)
