"""Chess set prop: Khronos 'ABeautifulGame' piece geometry (CC-BY 4.0), decimated and re-surfaced as a
classic Staunton wooden set (boxwood / ebony, baked 1K textures, green baize felt), on a modelled
walnut/maple tournament board. Position: Levitsky vs Marshall, Breslau 1912, before 23...Qg3!!
Run: python build.py [--render]
"""
import sys, os, json, math, random
import bpy, bmesh
from mathutils import Vector, Matrix
import chess

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = "/home/oz/project-oz/assets_cache/khronos/Models/ABeautifulGame/glTF/ABeautifulGame.gltf"
TEX = os.path.join(HERE, "textures")
BOARD, FRAME, THICK = 0.40, 0.016, 0.018
SQ = (BOARD - 2 * FRAME) / 8
KING_H = 0.09
FELT = 0.0012            # baize disc thickness
BAKE_RES = 1024
RENDER = "--render" in sys.argv
SKIP_BAKE = "--skip-bake" in sys.argv   # reuse textures/piece_*.jpg from a previous run

# ---------- the game ----------
GAME = {"Event": "Breslau", "Site": "Breslau GER", "Date": "1912.07.20", "Round": "?",
        "White": "Stefan Levitsky", "Black": "Frank James Marshall", "Result": "0-1"}
MOVES = ("d4 e6 e4 d5 Nc3 c5 Nf3 Nc6 exd5 exd5 Be2 Nf6 O-O Be7 Bg5 O-O dxc5 Be6 Nd4 Bxc5 "
         "Nxe6 fxe6 Bg4 Qd6 Bh3 Rae8 Qd2 Bb4 Bxf6 Rxf6 Rad1 Qc5 Qe2 Bxc3 bxc3 Qxc3 Rxd5 Nd4 "
         "Qh5 Ref8 Re5 Rh6 Qg5 Rxh3 Rc5").split()
NEXT_SAN = "Qg3"

TARGET = {"K": 1600, "Q": 1500, "B": 1150, "N": 1900, "R": 1100, "P_body": 780, "P_top": 140}
SRCNAME = {"K": "King_W", "Q": "Queen_W", "B": "Bishop_W1", "N": "Knight_W1", "R": "Castle_W1"}
TYPENAME = {"K": "king", "Q": "queen", "B": "bishop", "N": "knight", "R": "rook", "P": "pawn"}

# ---------- replay + verify the game before anything else ----------
cb = chess.Board()
captured_log = []   # (capturer colour, captured piece symbol)
for i, s in enumerate(MOVES):
    mv = cb.parse_san(s)          # raises if illegal / ambiguous
    if cb.is_capture(mv):
        cap = cb.piece_at(mv.to_square)
        captured_log.append(("w" if cb.turn else "b", ("w" if cap.color else "b") + cap.symbol().upper()))
    cb.push(mv)
FEN = cb.fen()
assert cb.turn == chess.BLACK and cb.fullmove_number == 23, "position must be Black to play move 23"
assert cb.peek().uci() == "e5c5" and cb.piece_at(chess.C5).symbol() == "R", "White's last move must be 23.Rc5"
nxt = cb.parse_san(NEXT_SAN)
assert nxt.uci() == "c3g3" and cb.piece_at(chess.C3).symbol() == "q"
att = sorted(chess.square_name(s) + cb.piece_at(s).symbol() for s in cb.attackers(chess.WHITE, chess.G3))
assert att == ["f2P", "g5Q", "h2P"], att   # the queen goes where pawn f2, pawn h2 and Qg5 can all take
after = cb.copy(); after.push(nxt)
print("GAME OK", FEN, "| g3 attacked by", att)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
src = {o.name: o for o in bpy.data.objects}


def tris(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def make_proto(objs, key):
    """Copy source objects into one mesh in world space, decimate, base-centre at origin."""
    me = bpy.data.meshes.new(f"obj_chess_{TYPENAME[key]}")
    bm = bmesh.new()
    for o in objs:
        parts = o.data.copy()
        parts.transform(o.matrix_world)
        tgt = TARGET["P_top"] if o.name.startswith("Pawn_Top") else TARGET["P_body"] if o.name.startswith("Pawn_Body") else TARGET[key]
        tmp = bpy.data.objects.new("tmp", parts)
        bpy.context.scene.collection.objects.link(tmp)
        mod = tmp.modifiers.new("dec", "DECIMATE")
        mod.ratio = min(1.0, tgt / tris(parts))
        ev = tmp.evaluated_get(bpy.context.evaluated_depsgraph_get())
        m2 = bpy.data.meshes.new_from_object(ev)
        for mat in m2.materials:
            if mat.name not in [x.name for x in me.materials]:
                me.materials.append(mat)
        idx = [list(me.materials).index(mm) for mm in m2.materials]
        for p in m2.polygons:
            p.material_index = idx[p.material_index]
        bm.from_mesh(m2)
        bpy.data.objects.remove(tmp)
        bpy.data.meshes.remove(m2)
        bpy.data.meshes.remove(parts)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    zmin = min(v.co.z for v in me.vertices)
    base = [v.co for v in me.vertices if v.co.z < zmin + 0.001]
    cx = (min(c.x for c in base) + max(c.x for c in base)) / 2
    cy = (min(c.y for c in base) + max(c.y for c in base)) / 2
    me.transform(Matrix.Translation((-cx, -cy, -zmin)))
    return me


# one mesh per piece TYPE (white source geometry; black uses the same shape, as in a real turned set)
shapes = {k: make_proto([src[SRCNAME[k]]], k) for k in "KQBNR"}
shapes["P"] = make_proto([src["Pawn_Body_W1"], src["Pawn_Top_W1"]], "P")
scale = KING_H / max(v.co.z for v in shapes["K"].vertices)
for me in shapes.values():
    me.transform(Matrix.Scale(scale, 4))
    for p in me.polygons:
        p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(38))

# source normal / ORM maps per source material (read through the source UVs during the bake)
srcmaps = {}
for m in bpy.data.materials:
    d = {}
    for nd in m.node_tree.nodes if m.node_tree else []:
        if nd.type == "TEX_IMAGE":
            n = nd.image.name.lower()
            if "normal" in n: d["normal"] = nd.image
            elif "orm" in n: d["orm"] = nd.image
    srcmaps[m.name] = d
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)

# ---------- wood: procedural boxwood / ebony, baked to 1K per piece type ----------
WOOD = {  # linear RGB
    "w": dict(base=(0.58, 0.36, 0.14), late=(0.45, 0.26, 0.085), fleck=(0.66, 0.45, 0.2), grain_scale=95.0, contrast=0.55),
    "b": dict(base=(0.026, 0.017, 0.012), late=(0.016, 0.011, 0.008), fleck=(0.05, 0.03, 0.019), grain_scale=60.0, contrast=0.9),
}


def wood_material(name, pal, srcmat, seed):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    p = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    g = pal["grain_scale"]
    mp.inputs["Scale"].default_value = (g, g * 0.35, g * 0.06)      # grain runs up the turned axis
    mp.inputs["Location"].default_value = (seed * 0.37, seed * 0.11, 0)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "X"
    wave.inputs["Scale"].default_value = 1.0; wave.inputs["Distortion"].default_value = 5.0
    wave.inputs["Detail"].default_value = 3.0; wave.inputs["Detail Scale"].default_value = 0.6
    L.new(mp.outputs[0], wave.inputs["Vector"])
    fine = N.new("ShaderNodeTexNoise"); fine.inputs["Scale"].default_value = 3.0; fine.inputs["Detail"].default_value = 8.0
    L.new(mp.outputs[0], fine.inputs["Vector"])
    big = N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.08; big.inputs["Detail"].default_value = 2.0
    L.new(mp.outputs[0], big.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25; ramp.color_ramp.elements[0].color = (*pal["base"], 1)
    ramp.color_ramp.elements[1].position = 0.95; ramp.color_ramp.elements[1].color = (*pal["late"], 1)
    mixw = N.new("ShaderNodeMath"); mixw.operation = "MULTIPLY_ADD"
    L.new(wave.outputs["Fac"], mixw.inputs[0]); mixw.inputs[1].default_value = pal["contrast"]
    L.new(fine.outputs["Fac"], mixw.inputs[2])
    sub = N.new("ShaderNodeMath"); sub.operation = "SUBTRACT"; L.new(mixw.outputs[0], sub.inputs[0]); sub.inputs[1].default_value = 0.3
    L.new(sub.outputs[0], ramp.inputs["Fac"])
    # slow colour drift across the blank (mineral streaks / heartwood)
    drift = N.new("ShaderNodeMix"); drift.data_type = "RGBA"; drift.blend_type = "MIX"
    fl = N.new("ShaderNodeMapRange"); fl.inputs["From Min"].default_value = 0.45; fl.inputs["From Max"].default_value = 0.75
    fl.inputs["To Min"].default_value = 0.0; fl.inputs["To Max"].default_value = 0.35
    L.new(big.outputs["Fac"], fl.inputs["Value"]); L.new(fl.outputs[0], drift.inputs["Factor"])
    L.new(ramp.outputs[0], drift.inputs["A"]); drift.inputs["B"].default_value = (*pal["fleck"], 1)
    col = drift.outputs["Result"]
    uvn = N.new("ShaderNodeUVMap"); uvn.uv_map = "UVMap"
    sm = srcmaps.get(srcmat, {})
    if "orm" in sm:  # source ambient occlusion, softened, darkens the turned grooves
        ti = N.new("ShaderNodeTexImage"); ti.image = sm["orm"]; ti.image.colorspace_settings.name = "Non-Color"
        L.new(uvn.outputs[0], ti.inputs[0])
        sep = N.new("ShaderNodeSeparateColor"); L.new(ti.outputs[0], sep.inputs[0])
        ao = N.new("ShaderNodeMix"); ao.data_type = "RGBA"; ao.blend_type = "MULTIPLY"; ao.inputs["Factor"].default_value = 0.55
        L.new(col, ao.inputs["A"]); L.new(sep.outputs[0], ao.inputs["B"]); col = ao.outputs["Result"]
        aoinv = sep.outputs[0]
    else:
        aoinv = None
    L.new(col, p.inputs["Base Color"])
    # satin lacquer roughness: 0.34 +- noise, rougher in grooves (old wax), slightly glossier on worn tops
    r1 = N.new("ShaderNodeMapRange"); r1.inputs["To Min"].default_value = 0.30; r1.inputs["To Max"].default_value = 0.44
    L.new(big.outputs["Fac"], r1.inputs["Value"])
    rr = r1.outputs[0]
    if aoinv is not None:
        r2 = N.new("ShaderNodeMapRange"); r2.inputs["To Min"].default_value = 0.12; r2.inputs["To Max"].default_value = 0.0
        L.new(aoinv, r2.inputs["Value"])
        ad = N.new("ShaderNodeMath"); ad.operation = "ADD"; L.new(rr, ad.inputs[0]); L.new(r2.outputs[0], ad.inputs[1]); rr = ad.outputs[0]
    L.new(rr, p.inputs["Roughness"])
    p.inputs["Metallic"].default_value = 0.0
    # normal: source turned detail + faint grain pores
    nrm = None
    if "normal" in sm:
        tn = N.new("ShaderNodeTexImage"); tn.image = sm["normal"]; tn.image.colorspace_settings.name = "Non-Color"
        L.new(uvn.outputs[0], tn.inputs[0])
        nm = N.new("ShaderNodeNormalMap"); nm.uv_map = "UVMap"; L.new(tn.outputs[0], nm.inputs["Color"]); nrm = nm.outputs[0]
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.0002
    L.new(wave.outputs["Fac"], bump.inputs["Height"])
    if nrm is not None:
        L.new(nrm, bump.inputs["Normal"])
    L.new(bump.outputs[0], p.inputs["Normal"])
    return m


def bake_type(key, me):
    """Make a non-overlapping 'bake' UV set, bake basecolour (both woods), roughness and normal."""
    names = {k: f"piece_{TYPENAME[key]}_{k}" for k in ("boxwood_basecolor", "ebony_basecolor", "roughness", "normal")}
    paths = {k: os.path.join(TEX, v + ".jpg") for k, v in names.items()}
    me.uv_layers.new(name="bake")
    ob = bpy.data.objects.new("bake_" + key, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.scene.objects:
        o.select_set(o == ob)
    me.uv_layers.active = me.uv_layers["bake"]
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, scale_to_bounds=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    if not SKIP_BAKE:
        s = bpy.context.scene
        s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.render.threads_mode = "FIXED"; s.render.threads = 1
        s.render.bake.margin = 6
        srcmats = [m.name for m in me.materials]
        seed = "KQBNRP".index(key)
        for what, colour, btype in (("boxwood_basecolor", "w", "DIFFUSE"), ("ebony_basecolor", "b", "DIFFUSE"),
                                    ("roughness", "w", "ROUGHNESS"), ("normal", "w", "NORMAL")):
            img = bpy.data.images.new(names[what], BAKE_RES, BAKE_RES)
            if what in ("roughness", "normal"):
                img.colorspace_settings.name = "Non-Color"
            mats = [wood_material(f"BAKE_{key}_{i}", WOOD[colour], sm, seed) for i, sm in enumerate(srcmats)]
            for i, mm in enumerate(mats):
                me.materials[i] = mm
                t = mm.node_tree.nodes.new("ShaderNodeTexImage"); t.image = img
                mm.node_tree.nodes.active = t
            s.cycles.samples = 4 if btype == "NORMAL" else 1
            if btype == "DIFFUSE":
                bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, margin=6, use_clear=True)
            else:
                bpy.ops.object.bake(type=btype, margin=6, use_clear=True)
            img.filepath_raw = paths[what]; img.file_format = "JPEG"
            try:
                img.save(quality=88)
            except TypeError:
                img.save()
            for i, sm in enumerate(srcmats):
                me.materials[i] = bpy.data.materials[sm]
            for mm in mats:
                bpy.data.materials.remove(mm)
            bpy.data.images.remove(img)
            print("baked", key, what)
    bpy.data.objects.remove(ob)
    # final UVs: the bake set only
    me.uv_layers.remove(me.uv_layers["UVMap"])
    me.uv_layers["bake"].name = "UVMap"
    return paths


os.makedirs(TEX, exist_ok=True)
tex = {k: bake_type(k, me) for k, me in shapes.items()}

# drop the source scene's materials and images; nothing from them ships
for me in shapes.values():
    me.materials.clear()
for m in list(bpy.data.materials):
    bpy.data.materials.remove(m)
for im in list(bpy.data.images):
    bpy.data.images.remove(im)
for me in list(bpy.data.meshes):
    if me.users == 0 and me not in shapes.values():
        bpy.data.meshes.remove(me)

_imgcache = {}


def img(path, noncolor=False):
    if path not in _imgcache:
        im = bpy.data.images.load(path)
        if noncolor:
            im.colorspace_settings.name = "Non-Color"
        _imgcache[path] = im
    return _imgcache[path]


def final_wood(key, colour):
    wood = "boxwood" if colour == "w" else "ebony"
    m = bpy.data.materials.new(f"M_chess_{TYPENAME[key]}_{wood}")
    m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links; p = N["Principled BSDF"]
    t = tex[key]
    b = N.new("ShaderNodeTexImage"); b.image = img(t[f"{wood}_basecolor"]); L.new(b.outputs[0], p.inputs["Base Color"])
    r = N.new("ShaderNodeTexImage"); r.image = img(t["roughness"], True)
    sep = N.new("ShaderNodeSeparateColor"); L.new(r.outputs[0], sep.inputs[0]); L.new(sep.outputs[1], p.inputs["Roughness"])
    n = N.new("ShaderNodeTexImage"); n.image = img(t["normal"], True)
    nm = N.new("ShaderNodeNormalMap"); L.new(n.outputs[0], nm.inputs["Color"]); L.new(nm.outputs[0], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = 0.0
    p.inputs["Coat Weight"].default_value = 0.0
    return m


felt = bpy.data.materials.new("M_chess_felt_baize")
felt.use_nodes = True
fp = felt.node_tree.nodes["Principled BSDF"]
fp.inputs["Base Color"].default_value = (0.035, 0.16, 0.06, 1)   # billiard-cloth green
fp.inputs["Roughness"].default_value = 0.95
fp.inputs["Sheen Weight"].default_value = 0.8
fp.inputs["Sheen Tint"].default_value = (0.35, 0.7, 0.4, 1)


def add_felt(me):
    """Lift the piece by FELT and add a baize disc under the base (base radius minus 0.4 mm)."""
    me.transform(Matrix.Translation((0, 0, FELT)))
    base = [v.co for v in me.vertices if v.co.z < FELT + 0.0006]
    rad = max(math.hypot(c.x, c.y) for c in base) - 0.0004
    bm = bmesh.new(); bm.from_mesh(me)
    uvl = bm.loops.layers.uv.active
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=40, radius1=rad, radius2=rad, depth=FELT * 0.98)
    bmesh.ops.translate(bm, vec=(0, 0, FELT * 0.49), verts=res["verts"])
    fset = {f for v in res["verts"] for f in v.link_faces}
    bmesh.ops.triangulate(bm, faces=list(fset))
    fset = {f for v in res["verts"] for f in v.link_faces}
    for f in fset:
        f.material_index = 1
        f.smooth = False
        for l in f.loops:
            l[uvl].uv = (0.999, 0.999)
    bm.to_mesh(me); bm.free()
    return rad


meshes = {}
for key, shape in shapes.items():
    for colour in "wb":
        me = shape.copy()
        me.name = f"obj_chess_{TYPENAME[key]}_{'boxwood' if colour == 'w' else 'ebony'}"
        me.materials.append(final_wood(key, colour))
        me.materials.append(felt)
        meshes[colour + key] = me
felt_r = {k: add_felt(me) for k, me in meshes.items()}
for me in shapes.values():
    bpy.data.meshes.remove(me)

# ---------- board ----------
def board_material(name, base, rough, normal=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, base))
    nt.links.new(t.outputs[0], p.inputs["Base Color"])
    r = nt.nodes.new("ShaderNodeTexImage"); r.image = bpy.data.images.load(os.path.join(TEX, rough))
    r.image.colorspace_settings.name = "Non-Color"
    nt.links.new(r.outputs[0], p.inputs["Roughness"])
    if normal:
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(os.path.join(TEX, normal))
        n.image.colorspace_settings.name = "Non-Color"
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.6
        nt.links.new(n.outputs[0], nm.inputs["Color"]); nt.links.new(nm.outputs[0], p.inputs["Normal"])
    p.inputs["Metallic"].default_value = 0.0
    return m


m_top = board_material("M_chess_board_top", "board_top_basecolor.png", "board_top_roughness.png", "board_top_normal.png")
m_edge = board_material("M_chess_board_edge", "board_edge_basecolor.png", "board_edge_roughness.png")
bm = bmesh.new()
bmesh.ops.create_cube(bm, size=1.0)
bmesh.ops.scale(bm, vec=(BOARD, BOARD, THICK), verts=bm.verts)
bmesh.ops.translate(bm, vec=(0, 0, THICK / 2), verts=bm.verts)
bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.0015, segments=2, affect="EDGES", profile=0.6)
uv = bm.loops.layers.uv.new("UVMap")
for f in bm.faces:
    n = f.normal
    f.material_index = 0 if n.z > 0.7 else 1
    for l in f.loops:
        co = l.vert.co
        if n.z > 0.7:
            l[uv].uv = ((co.x + BOARD / 2) / BOARD, (co.y + BOARD / 2) / BOARD)
        elif n.z < -0.7:
            l[uv].uv = ((co.x + BOARD / 2) / BOARD, 0.5)
        elif abs(n.y) >= abs(n.x):
            l[uv].uv = ((co.x + BOARD / 2) / BOARD, co.z / THICK)
        else:
            l[uv].uv = ((co.y + BOARD / 2) / BOARD + 0.37, co.z / THICK)
bme = bpy.data.meshes.new("obj_chess_board")
bm.to_mesh(bme); bm.free()
bme.materials.append(m_top); bme.materials.append(m_edge)
board = bpy.data.objects.new("obj_chess_board", bme)
bpy.context.scene.collection.objects.link(board)
TOPZ = THICK

# ---------- position ----------
rnd = random.Random(1912)


def sq_center(sq):
    f, r = chess.square_file(sq), chess.square_rank(sq)
    return Vector((-BOARD / 2 + FRAME + (f + 0.5) * SQ, -BOARD / 2 + FRAME + (r + 0.5) * SQ, TOPZ))


pieces = []
for sq, pc in cb.piece_map().items():
    colour = "w" if pc.color else "b"
    t = pc.symbol().upper()
    o = bpy.data.objects.new(f"piece_{chess.square_name(sq)}_{colour}{t}", meshes[colour + t])
    bpy.context.scene.collection.objects.link(o)
    jit = rnd.uniform(3, 11) * rnd.choice((-1, 1))
    face = 0.0 if colour == "w" else 180.0  # knights face the opponent
    o.location = sq_center(sq) + Vector((rnd.uniform(-1.2, 1.2) * 1e-3, rnd.uniform(-1.2, 1.2) * 1e-3, 0))
    o.rotation_euler = (0, 0, math.radians(face + jit))
    pieces.append(o)


def rest_on_side(me):
    """Lowest-COM resting tilt of a piece lying on its side (about its local X axis)."""
    vs = [v.co.copy() for v in me.vertices]
    com = sum(vs, Vector()) / len(vs)
    best = None
    for a10 in range(450, 1351, 5):
        a = math.radians(a10 / 10)
        R = Matrix.Rotation(a, 3, "X")
        zmin = min((R @ v).z for v in vs)
        h = (R @ com).z - zmin
        if best is None or h < best[0]:
            best = (h, a, zmin)
    return best[1], -best[2]


# captured pieces, derived from the replay. Each player keeps what he took on his own right-hand side:
# White's haul (black pieces) at +X near White (-Y); Black's haul (white pieces) at -X near Black (+Y).
order = "QRBNP"
took = {c: sorted([p for (by, p) in captured_log if by == c], key=lambda p: order.index(p[1])) for c in "wb"}
SLOTS = {  # (x, y) standing spots, two rows; mirrored for black
    "w": [(0.234, -0.176), (0.234, -0.134), (0.234, -0.093), (0.272, -0.170), (0.270, -0.132), (0.271, -0.097)],
    "b": [(-0.234, 0.176), (-0.234, 0.134), (-0.234, 0.093), (-0.272, 0.170), (-0.270, 0.132), (-0.271, 0.097)],
}
TIP = {"w": (5, 0.272, -0.048, 70), "b": (5, -0.252, 0.040, 205)}  # one pawn each lies on its side
captured = []
i = 0
for c in "wb":
    for j, k in enumerate(took[c]):
        o = bpy.data.objects.new(f"captured_{i}_{k}", meshes[k]); i += 1
        bpy.context.scene.collection.objects.link(o)
        if TIP[c][0] == j:
            _, x, y, zt = TIP[c]
            a, z0 = rest_on_side(meshes[k])
            o.matrix_world = Matrix.Translation((x, y, z0)) @ Matrix.Rotation(math.radians(zt), 4, "Z") @ Matrix.Rotation(a, 4, "X")
        else:
            x, y = SLOTS[c][j if j < TIP[c][0] else j - 1]
            o.location = (x + rnd.uniform(-2, 2) * 1e-3, y + rnd.uniform(-2, 2) * 1e-3, 0)
            o.rotation_euler = (0, 0, math.radians(rnd.uniform(0, 360)))
        captured.append(o)
bpy.context.view_layer.update()

# ---------- verification ----------
errs = []
board_pieces = {}
for o in pieces:
    _, sqn, ck = o.name.split("_")
    p = o.location
    f = int((p.x + BOARD / 2 - FRAME) // SQ); r = int((p.y + BOARD / 2 - FRAME) // SQ)
    board_pieces[chess.square(f, r)] = ck
    if chess.square_name(chess.square(f, r)) != sqn:
        errs.append(f"{o.name}: lands on {chess.square_name(chess.square(f, r))}")
    zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    if abs(zmin - TOPZ) > 1e-5:
        errs.append(f"{o.name} base z {zmin}")
    rad = max(math.hypot(*(o.matrix_world @ v.co - p).xy) for v in o.data.vertices)
    if rad > SQ / 2:
        errs.append(f"{o.name} footprint radius {rad:.4f} > half square")
# square by square, all 64, against the replayed board
for sq in chess.SQUARES:
    pc = cb.piece_at(sq)
    want = None if pc is None else ("w" if pc.color else "b") + pc.symbol().upper()
    if board_pieces.get(sq) != want:
        errs.append(f"{chess.square_name(sq)}: scene has {board_pieces.get(sq)}, game has {want}")
# captured = starting material minus what is on the board
start = chess.Board()
for c, C in (("w", chess.WHITE), ("b", chess.BLACK)):
    for pt in chess.PIECE_TYPES:
        lost = len(start.pieces(pt, C)) - len(cb.pieces(pt, C))
        sym = c + chess.piece_symbol(pt).upper()
        n = sum(1 for o in captured if o.name.endswith("_" + sym))
        if lost != n:
            errs.append(f"captured {sym}: scene {n}, game {lost}")
for o in captured:
    zmin = min((o.matrix_world @ v.co).z for v in o.data.vertices)
    xs = [abs((o.matrix_world @ v.co).x) for v in o.data.vertices]
    if abs(zmin) > 2e-4:
        errs.append(f"{o.name} rests at z {zmin}")
    if min(xs) < BOARD / 2 + 0.002:
        errs.append(f"{o.name} intersects board edge ({min(xs):.4f})")
for a_i, a in enumerate(captured):
    for b in captured[a_i + 1:]:
        pa = [(a.matrix_world @ v.co).xy for v in list(a.data.vertices)[::25]]
        pb = [(b.matrix_world @ v.co).xy for v in list(b.data.vertices)[::25]]
        if min((p - q).length for p in pa for q in pb) < 0.002:
            errs.append(f"{a.name} touches {b.name}")
print("VERIFY:", "OK" if not errs else errs)
assert not errs

allobjs = [board] + pieces + captured
total = sum(tris(o.data) for o in allobjs)
unique = tris(board.data) + sum(tris(m) for m in meshes.values())
print("TRIS rendered", total, "unique", unique)
print("king h", max(v.co.z for v in meshes["wK"].vertices), "felt r", {k: round(v, 4) for k, v in felt_r.items()})

pgn_moves = " ".join((f"{i // 2 + 1}. " if i % 2 == 0 else "") + m for i, m in enumerate(MOVES))
pgn = "".join(f'[{k} "{v}"]\n' for k, v in GAME.items()) + "\n" + pgn_moves + " 23... Qg3!! 0-1\n"
cap_names = [o.name for o in captured]
pos = {
    "game": "Stefan Levitsky vs Frank Marshall, Breslau 1912 (the 'gold coins' game)",
    "story": "Marshall's 23...Qg3!! put his queen where three white pieces (pawns f2 and h2, queen g5) could take it; "
             "every capture loses. Levitsky resigned, and spectators are said to have showered the board with gold coins.",
    "fen": FEN,
    "side_to_move": "black",
    "last_move": {"san": "23.Rc5", "uci": "e5c5"},
    "pgn": pgn,
    "moves_san": MOVES,
    "moves_pgn": pgn_moves,
    "next_move": {"san": "23...Qg3!!", "uci": nxt.uci(), "from": chess.square_name(nxt.from_square),
                  "to": chess.square_name(nxt.to_square), "piece": f"piece_{chess.square_name(nxt.from_square)}_bQ",
                  "captures": None,
                  "attacked_by": ["piece_f2_wP", "piece_h2_wP", "piece_g5_wQ"],
                  "to_position_blender": list(sq_center(nxt.to_square)),
                  "after_fen": after.fen()},
    "board": {"size_m": BOARD, "square_m": SQ, "frame_m": FRAME, "top_z_m": TOPZ,
              "a1_centre_blender_xyz": list(sq_center(chess.A1)),
              "a1_centre_gltf_xyz": [sq_center(chess.A1).x, TOPZ, -sq_center(chess.A1).y],
              "white_side": "-Y in Blender (+Z in glTF)", "files": "a..h along +X"},
    "naming": "piece_<square>_<w|b><KQRBNP>; captured_<i>_<colour><type> lie beside the board",
    "captured": cap_names,
    "captured_by_white": [n for n in cap_names if n.endswith(tuple("_b" + t for t in "KQRBNP"))],
    "captured_by_black": [n for n in cap_names if n.endswith(tuple("_w" + t for t in "KQRBNP"))],
}
json.dump(pos, open(os.path.join(HERE, "position.json"), "w"), indent=2)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "chess.blend"))
bpy.ops.object.select_all(action="DESELECT")
for o in allobjs:
    o.select_set(True)
# same call as tools/preview.export_glb, plus JPEG images so the 1K maps are not re-encoded as PNG
bpy.ops.export_scene.gltf(filepath=os.path.join(HERE, "chess.glb"), export_format="GLB", use_selection=True,
                          export_apply=True, export_yup=True, export_image_format="JPEG", export_jpeg_quality=85)
print("GLB MB", os.path.getsize(os.path.join(HERE, "chess.glb")) / 1e6)

if RENDER:
    sys.path.insert(0, "/home/oz/project-oz/tools")
    import preview
    _orig = preview._setup_scene
    preview._setup_scene = lambda samples=32, res=(640, 360): _orig(32, (640, 360))
    only = os.environ.get("ONLY")
    if only != "top":
        preview.render_previews(allobjs, HERE, samples=32)
    s = preview._setup_scene()
    s.render.resolution_x = s.render.resolution_y = 400
    [preview._light("T_key", "AREA", (0.3, -0.3, 0.8), (0, 0, 0), 25, (1, 0.85, 0.7), 0.6),
     preview._light("T_fill", "AREA", (-0.4, 0.3, 0.7), (0, 0, 0), 15, (0.7, 0.8, 1), 0.8)]
    cd = bpy.data.cameras.new("T_cam"); cd.type = "ORTHO"; cd.ortho_scale = 0.62
    cam = bpy.data.objects.new("T_cam", cd); s.collection.objects.link(cam)
    cam.location = (0, 0, 1.0); s.camera = cam
    s.render.filepath = os.path.join(HERE, "preview_topdown.png")
    bpy.ops.render.render(write_still=True)
