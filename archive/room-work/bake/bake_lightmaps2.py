"""Bake diffuse-lighting-only lightmaps (Cycles) from bedroom.blend for the web viewer.

Run:  /home/agent/bvenv/bin/python bake_lightmaps.py -- --out /home/agent/work/wBake/web/public/bake \
          [--blend /mnt/project-files/room-work/blender/bedroom.blend] [--samples 64] [--res-shell 2048] [--res-furn 2048] [--only shell|furn]

What it does
  1. opens the scene (all lights, materials and non-baked props stay in place: they still bounce / occlude light)
  2. for every baked object adds a UV layer 'lightmap' (Smart UV Project, one shared pack per atlas); very dense meshes
     (bed ~100k tris, school bag ~30k) are decimated first: the lightmap proxy only has to carry low-frequency light
  3. Cycles bake type DIFFUSE with Direct + Indirect and Colour OFF  -> pure irradiance/pi, the web multiplies by albedo
  4. denoise (OIDN through the compositor), dilate into the gutter, encode (scale + sRGB) -> atlas_<name>.png (then WebP)
  5. writes proxy.bin + bake.json: world-space (three.js Y-up) triangles of every baked object with their lightmap UVs.
     The viewer matches its own (full-res) triangles to the proxy by nearest surface, so it needs no vertex-order or
     name agreement with Blender.
"""
import bpy, bmesh, sys, os, math, time, json
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(name, default, cast=str):
    return cast(argv[argv.index(name) + 1]) if name in argv else default
OUT = arg('--out', '/tmp/bake_out'); BLEND = arg('--blend', '/mnt/project-files/room-work/blender/bedroom.blend')
SAMPLES = arg('--samples', 64, int); RES = {'shell': arg('--res-shell', 2048, int), 'furn': arg('--res-furn', 2048, int), 'bed': arg('--res-bed', 2048, int)}
ONLY = arg('--only', '')
TAG = arg('--tag', '')                       # '' -> proxy.bin/bake.json ; 'bed' -> proxy_bed.bin/bake_bed.json (extra atlas, loaded next to the main one)
SUF = f'_{TAG}' if TAG else ''
PACK = '--nopack' not in argv
UV_ONLY = '--uv-only' in argv
GUTTER = arg('--gutter', 0.0035, float)
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)

bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
cy = scene.cycles
cy.device = 'CPU'; cy.samples = SAMPLES; cy.use_adaptive_sampling = False
cy.use_denoising = False                         # bake has no denoise pass; done afterwards on the image
BOUNCES = arg('--bounces', 4, int)
cy.max_bounces = BOUNCES + 2; cy.diffuse_bounces = BOUNCES; cy.glossy_bounces = 1; cy.transmission_bounces = 2; cy.transparent_max_bounces = 8
cy.sample_clamp_indirect = 8.0; cy.sample_clamp_direct = 0
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.blur_glossy = 0.5
scene.render.engine = 'CYCLES'

# ------------------------------------------------------------------------------------------- what gets baked
SHELL = ['obj_room_floor', 'obj_room_walls', 'obj_room_slab', 'obj_room_sk_b', 'obj_room_sk_l', 'obj_room_sk_r',
         'obj_room_window_frame', 'obj_room_curtain', 'obj_room_rug', 'obj_room_stair_landing', 'obj_room_stair_sidewall',
         'obj_room_stair_soffit', 'obj_room_stair_stringer_L', 'obj_room_stair_stringer_R'] + [f'step_{i:02d}' for i in range(1, 11)]
FURN = [o.name for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Cube.001_')] + [
    'wardrobe__0', 'door_L__0', 'door_R__0', 'obj_bookshelf_frame', 'obj_bookshelf_books', 'obj_desk', 'chair_chair_0',
    'Object_2', 'Object_2.001']
BED = ['Plane.001_Material_0', 'Plane.001_Material_0.001']   # platform bed (duvet + frame) : its own atlas, much denser proxy
GROUPS = {'shell': SHELL, 'furn': FURN, 'bed': BED}
# per object, dense meshes are decimated to this (first matching prefix wins)
MAX_TRIS = {'Cube.001_': 2600}   # the bed (Plane.001_*, 32k tris) is baked undecimated: a 6k-tri collapse left dark self-shadow patches on the duvet

for g, names in GROUPS.items():
    missing = [n for n in names if n not in bpy.data.objects]
    if missing: log('MISSING', g, missing)

def dense_target(name, tris):
    for k, v in MAX_TRIS.items():
        if name.startswith(k) and tris > v: return v
    return None

def mesh_area(o):
    return sum(p.area for p in o.data.polygons) * abs(o.matrix_world.to_scale()[0]) ** 2

# ------------------------------------------------------------------------------------------- UV layers
def make_uvs(group):
    names = [n for n in GROUPS[group] if n in bpy.data.objects]
    objs = [bpy.data.objects[n] for n in names]
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.update()
    for o in objs:
        if o.data.users > 1: o.data = o.data.copy()
        # bring the mesh into world space (Smart UV works in object space, glTF/FBX imports carry odd parent scales)
        mw = o.matrix_world.copy()
        o.data.transform(mw)
        if mw.determinant() < 0: o.data.flip_normals()
        o.parent = None; o.matrix_world = Matrix.Identity(4)
        o.data.update()
        # decimate dense meshes (proxy geometry)
        tris = sum(len(p.vertices) - 2 for p in o.data.polygons)
        tgt = dense_target(o.name, tris)
        if tgt:
            bpy.context.view_layer.objects.active = o
            md = o.modifiers.new('proxy', 'DECIMATE'); md.ratio = tgt / tris; md.use_collapse_triangulate = True
            bpy.ops.object.modifier_apply(modifier=md.name)
            log(f'  decimated {o.name}: {tris} -> {sum(len(p.vertices) - 2 for p in o.data.polygons)} tris')
        me = o.data
        if 'lightmap' in me.uv_layers: me.uv_layers.remove(me.uv_layers['lightmap'])
        orig_active = me.uv_layers.active_index if me.uv_layers else 0
        orig_render = next((i for i, l in enumerate(me.uv_layers) if l.active_render), 0)
        lm = me.uv_layers.new(name='lightmap')
        me.uv_layers.active = lm                      # smart_project writes into the active layer
        o['_uv_orig'] = (orig_active, orig_render)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=GUTTER, area_weight=0.0,
                             correct_aspect=True, scale_to_bounds=True)
    if PACK:
        bpy.ops.uv.pack_islands(rotate=True, margin=GUTTER, scale=True, shape_method='CONCAVE')
    bpy.ops.object.mode_set(mode='OBJECT')
    allv = np.concatenate([np.array([l.uv[:] for l in o.data.uv_layers['lightmap'].data]) for o in objs])
    log(f'  uv bounds {allv.min(0)} {allv.max(0)}')
    # report texel density
    res = RES[group]; tot_uv = tot_3d = 0.0
    for o in objs:
        uv = o.data.uv_layers['lightmap'].data
        a_uv = 0.0
        for p in o.data.polygons:
            pts = [uv[l].uv for l in p.loop_indices]
            a_uv += 0.5 * abs(sum(pts[i].x * pts[(i + 1) % len(pts)].y - pts[(i + 1) % len(pts)].x * pts[i].y for i in range(len(pts))))
        a_3d = mesh_area(o); tot_uv += a_uv; tot_3d += a_3d
        log(f'  {o.name:40s} area3d {a_3d:7.3f} m2  uv {a_uv:7.4f}  texel {math.sqrt(a_3d / max(a_uv, 1e-9) / res / res) * 1000:5.2f} mm')
    log(f'{group}: uv coverage {tot_uv:.3f}  area {tot_3d:.2f} m2  mean texel {math.sqrt(tot_3d / tot_uv / res / res) * 1000:.2f} mm @ {res}px')
    return objs

# ------------------------------------------------------------------------------------------- bake
def bake(group, objs):
    res = RES[group]
    img = bpy.data.images.new(f'lm_{group}', res, res, alpha=False, float_buffer=True)
    img.colorspace_settings.name = 'Non-Color'
    mats = []
    for o in objs:
        for s in o.material_slots:
            if s.material and s.material not in mats: mats.append(s.material)
        if any(s.material is None for s in o.material_slots): log('  WARNING empty slot', o.name)
    saved = {}
    for m in mats:
        nt = m.node_tree
        n = nt.nodes.get('BAKE_TARGET') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE_TARGET'
        n.image = img; nt.nodes.active = n; n.select = True
    # bake picks the active UV layer; image textures of the materials follow the render-active one (unchanged)
    for o in objs:
        o.data.uv_layers.active = o.data.uv_layers['lightmap']
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    scene.render.bake.use_clear = True
    t = time.time()
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=8, margin_type='EXTEND',
                        use_selected_to_active=False, use_clear=True, target='IMAGE_TEXTURES')
    log(f'{group}: bake {res}px {SAMPLES} spp took {time.time() - t:.1f}s')
    arr = np.empty(res * res * 4, np.float32); img.pixels.foreach_get(arr)
    return img, arr.reshape(res, res, 4)[..., :3].copy(), time.time() - t

def fill_background(arr):
    """flood the uncovered texels with neighbouring colours so the denoiser never sees black next to an island"""
    res = arr.shape[0]
    valid = arr.sum(2) > 0
    out = arr.copy(); v = valid.copy()
    for _ in range(48):
        if v.all(): break
        acc = np.zeros_like(out); cnt = np.zeros(out.shape[:2], np.float32)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            vs = np.roll(np.roll(v, dy, 0), dx, 1); os_ = np.roll(np.roll(out, dy, 0), dx, 1)
            acc += os_ * vs[..., None]; cnt += vs
        new = (~v) & (cnt > 0)
        out[new] = acc[new] / cnt[new][:, None]; v = v | new
    out[~v] = out[v].mean(0)
    return out, valid

def denoise(arr):
    """OIDN through the compositor (Blender 5: scene.compositing_node_group, CPU compositor device)"""
    res = arr.shape[0]
    src = bpy.data.images.new('dn_src', res, res, alpha=False, float_buffer=True)
    src.colorspace_settings.name = 'Non-Color'
    rgba = np.concatenate([arr, np.ones((res, res, 1), np.float32)], 2)
    src.pixels.foreach_set(rgba.ravel()); src.update()
    ng = bpy.data.node_groups.new('dn', 'CompositorNodeTree')
    ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
    nodes, links = ng.nodes, ng.links
    inn = nodes.new('CompositorNodeImage'); inn.image = src
    dn = nodes.new('CompositorNodeDenoise')
    out = nodes.new('NodeGroupOutput')
    links.new(inn.outputs['Image'], dn.inputs['Image']); links.new(dn.outputs['Image'], out.inputs[0])
    scene.compositing_node_group = ng
    scene.render.compositor_device = 'CPU'
    scene.render.resolution_x = res; scene.render.resolution_y = res; scene.render.resolution_percentage = 100
    scene.render.use_compositing = True
    scene.render.image_settings.file_format = 'OPEN_EXR'; scene.render.image_settings.color_depth = '32'
    scene.render.filepath = '/tmp/dn_out.exr'
    cy_s = cy.samples; cy.samples = 1
    bpy.ops.render.render(write_still=True)
    cy.samples = cy_s
    r = bpy.data.images.load('/tmp/dn_out.exr', check_existing=False); r.colorspace_settings.name = 'Non-Color'
    o = np.empty(res * res * 4, np.float32); r.pixels.foreach_get(o)
    bpy.data.images.remove(r); bpy.data.images.remove(src)
    return o.reshape(res, res, 4)[..., :3].copy()

def srgb_oetf(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)

def encode(group, raw):
    """fill -> denoise -> scale -> sRGB -> PNG (+ WebP through PIL of the system python). returns meta"""
    t = time.time()
    filled, valid = fill_background(raw)
    den = denoise(filled)
    den = np.maximum(den, 0)
    # keep very dark texels from being flattened to 0 by the denoiser, and keep the lit values the bake produced
    scale = float(np.percentile(den[valid], 99.7))
    scale = max(scale, 1e-3)
    enc = srgb_oetf(den / scale)
    enc[~valid] = enc[valid].mean(0)
    res = raw.shape[0]
    img = bpy.data.images.new(f'enc_{group}', res, res, alpha=False)
    img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.concatenate([enc, np.ones((res, res, 1), np.float32)], 2).ravel())
    png = os.path.join(OUT, f'lightmap_{group}.png')
    img.filepath_raw = png; img.file_format = 'PNG'; img.save()
    webp = png[:-4] + '.webp'
    import subprocess
    subprocess.run(['/usr/bin/python3', '-c', f"from PIL import Image; Image.open({png!r}).convert('RGB').save({webp!r}, 'WEBP', quality=90, method=6)"], check=True)
    log(f'{group}: encode+denoise {time.time() - t:.1f}s  scale(p99.7)={scale:.3f}  webp {os.path.getsize(webp) / 1024:.0f} KB')
    return dict(file=os.path.basename(webp), res=res, scale=scale, mean=float(den[valid].mean()))

def export_proxy(groups_objs):
    tris_pos, tris_uv, tris_atlas = [], [], []
    atlas_ids = {g: i for i, g in enumerate(groups_objs)}
    for g, objs in groups_objs.items():
        for o in objs:
            dg = bpy.context.evaluated_depsgraph_get()
            ev = o.evaluated_get(dg); me = ev.to_mesh()
            me.calc_loop_triangles()
            uvl = me.uv_layers['lightmap'].data
            mw = o.matrix_world
            co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
            M = np.array(mw, dtype=np.float64)
            w = co @ M[:3, :3].T + M[:3, 3]                       # Blender world, Z up
            w3 = np.stack([w[:, 0], w[:, 2], -w[:, 1]], 1)        # three.js: B(x,y,z) = (x, z, -y)
            lt = me.loop_triangles
            n = len(lt)
            vi = np.empty(n * 3, np.int32); lt.foreach_get('vertices', vi)
            li = np.empty(n * 3, np.int32); lt.foreach_get('loops', li)
            uvs = np.empty(len(uvl) * 2, np.float32); uvl.foreach_get('uv', uvs); uvs = uvs.reshape(-1, 2)
            tris_pos.append(w3[vi].reshape(n, 9)); tris_uv.append(uvs[li].reshape(n, 6)); tris_atlas.append(np.full(n, atlas_ids[g], np.uint8))
            ev.to_mesh_clear()
    P = np.concatenate(tris_pos); U = np.concatenate(tris_uv); A = np.concatenate(tris_atlas)
    lo = P.reshape(-1, 3).min(0) - 0.01; hi = P.reshape(-1, 3).max(0) + 0.01
    q = np.round((P.reshape(-1, 3) - lo) / (hi - lo) * 65535).astype(np.uint16).reshape(-1, 9)
    uq = np.round(np.clip(U, 0, 1) * 65535).astype(np.uint16)
    with open(os.path.join(OUT, f'proxy{SUF}.bin'), 'wb') as f:
        f.write(q.tobytes()); f.write(uq.tobytes()); f.write(A.tobytes())
    return len(A), lo.tolist(), hi.tolist(), atlas_ids

# ------------------------------------------------------------------------------------------- main
groups_objs = {}
results = {}
for g in GROUPS:
    if ONLY and g != ONLY: continue
    log('UV', g)
    objs = make_uvs(g)
    groups_objs[g] = objs
if UV_ONLY: sys.exit(0)
for g, objs in groups_objs.items():
    img, raw, secs = bake(g, objs)
    results[g] = dict(raw=raw, secs=secs)
    np.save(f'/tmp/raw_{g}.npy', raw)
    log(f'{g}: raw mean {raw.mean():.4f} p50 {np.percentile(raw, 50):.4f} p99 {np.percentile(raw, 99):.4f} max {raw.max():.2f}')

n, lo, hi, ids = export_proxy(groups_objs)
log('proxy tris', n)
atlases = []
for g in groups_objs:
    atlases.append(dict(name=g, tol={'shell': 0.012, 'furn': 0.035, 'bed': 0.012}[g], **encode(g, results[g]['raw'])))
meta = dict(count=n, lo=lo, hi=hi, atlases=atlases, samples=SAMPLES, bounces=BOUNCES,
            bake_seconds={g: round(r['secs'], 1) for g, r in results.items()})
json.dump(meta, open(os.path.join(OUT, f'bake{SUF}.json'), 'w'), indent=1)
log('done', json.dumps(meta)[:400])
