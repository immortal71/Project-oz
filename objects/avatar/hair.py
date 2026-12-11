# exec'd from build.py. Curly hair: procedural helix-curled clumps grown from the scalp, kept outside the head,
# written as (1) a Blender hair-curves object (Cycles hair, kept hidden in the .blend for reference) and
# (2) ribbon cards with a strand alpha texture (what renders in previews and ships in the GLB).
TX.hair_texture(os.path.join(TEX, "hair_strands.png")); TX.scalp_texture(os.path.join(TEX, "hair_scalp.png"))
HAIR_ROOT = (0.010, 0.0075, 0.006)

hv = np.array([v.co for v in head.data.vertices]); hn = np.array([v.normal for v in head.data.vertices])
HC = Vector((0, eyec.y + 0.09, eyec.z + 0.03))  # head centre (joint-head-2 is the crown)
R_HEAD = 0.095


scalp_v = np.array([hair_rel(c) > -0.002 and not ear_like(c, n) for c, n in zip(hv, hn)])
# scalp cap: dark short-hair shell under the curls (prevents scalp showing through)
bm = bmesh.new(); bm.from_mesh(head.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(scalp_v[v.index] for v in f.verts)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.normal_update()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(v.is_boundary for v in f.verts)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.0013
scalp_faces = [(np.array([v.co for v in f.verts]), np.array(f.normal), f.calc_area()) for f in bm.faces]
cap_me = bpy.data.meshes.new("hair_cap"); bm.to_mesh(cap_me); bm.free()
cap = bpy.data.objects.new("obj_avatar_hair_cap", cap_me)  # helper only (not linked / not exported)
scn.collection.objects.link(cap)
for p in cap_me.polygons: p.use_smooth = True
M_cap = pbr("M_avatar_hair_cap", albedo=os.path.join(TEX, "hair_scalp.png"), rough=0.75, spec=0.1)
cap_me.materials.append(M_cap)
# (cap uses head UVs copied by bmesh)

# volume shell: dark curly mass under the clumps so gaps read as hair, not scalp
vol_me = cap_me.copy(); vol = link(bpy.data.objects.new("obj_avatar_hair_volume", vol_me))
bm = bmesh.new(); bm.from_mesh(vol_me)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(hair_rel(v.co) < 0.012 for v in f.verts)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True); bm.normal_update()
for v in bm.verts:
    rz = v.co.z - eyec.z; fr = -(v.co.y - hc.y)
    hgt = 0.009 + 0.014 * np.clip((rz - 0.04) / 0.07, 0, 1) + 0.006 * np.clip(fr / 0.08, 0, 1)
    lump = 0.007 * math.sin(v.co.x * 260 + 1.3) * math.sin(v.co.y * 230) * math.sin(v.co.z * 250 + 0.7)
    v.co += v.normal * (hgt + lump)
for _ in range(2): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.to_mesh(vol_me); bm.free()
for p in vol_me.polygons: p.use_smooth = True
vol_me.materials.clear(); vol_me.materials.append(M_cap)

# root sampling, area weighted
areas = np.array([a for _, _, a in scalp_faces]); cdf = np.cumsum(areas) / areas.sum()
N_CLUMPS = 1500; N_FLY = 60
roots = []
for i in range(N_CLUMPS + N_FLY):
    fi = int(np.searchsorted(cdf, rng.uniform()))
    vs, fn, _ = scalp_faces[fi]
    b = rng.dirichlet([1, 1, 1]); p = (vs[:3] * b[:, None]).sum(0)
    roots.append((Vector(p), Vector(fn).normalized(), i >= N_CLUMPS))

# extra fringe clumps along the front hairline (his curls fall over the forehead)
front_faces = [i for i, (vs, fn, a) in enumerate(scalp_faces) if vs.mean(0)[1] < eyec.y + 0.03 and hair_rel(Vector(vs.mean(0))) < 0.03]
for i in range(260 if front_faces else 0):
    vs, fn, _ = scalp_faces[front_faces[rng.integers(len(front_faces))]]
    b_ = rng.dirichlet([1, 1, 1]); roots.append((Vector((vs[:3] * b_[:, None]).sum(0)), Vector(fn).normalized(), False))
cap_bvh = BVHTree.FromObject(cap, bpy.context.evaluated_depsgraph_get())


def zone(p):
    top = (p.z - eyec.z - 0.05) / 0.08
    front = -(p.y - hc.y) / 0.09
    side = abs(p.x) / 0.08
    return max(min(top, 1), -1), max(min(front, 1), -1), min(side, 1)


strands = []
for (p, n, fly) in roots:
    top, front, side = zone(p)
    # length (centreline): voluminous top, fringe at the front, short sides and back
    if fly:
        L = rng.uniform(0.09, 0.14)
    elif top > 0.35:
        L = rng.uniform(0.075, 0.11)
    elif front > 0.35:
        L = rng.uniform(0.07, 0.10)
    elif top > -0.1:
        L = rng.uniform(0.05, 0.075)
    else:
        L = rng.uniform(0.038, 0.06)
    # comb direction: top and front fall forward (owner's fringe falls to his right / our -x), sides down-back
    if front > 0.35 and top < 0.45:  # fringe falls forward and down over the forehead, toward his right (-x)
        comb = Vector((-0.3, -0.6, -0.75)); lift = 0.2
    elif top > 0.3:  # crown: stands up, curls go every which way, overall slightly forward
        rd = Vector(rng.normal(0, 1, 3)); rd -= n * rd.dot(n)
        comb = rd.normalized() * 0.8 + Vector((-0.05, -0.35, 0.3)); lift = 0.6
    else:  # sides / back: down and back
        comb = Vector((0.4 * (1 if p.x > 0 else -1), 0.45, -0.8)); lift = 0.3
    comb = comb.normalized()
    if fly: lift = 0.95
    nseg = int(np.clip(L / 0.0055, 6, 18))
    pts = [p.copy()]; d = (n * lift + comb * (1 - lift)).normalized()
    for j in range(nseg):
        t = (j + 1) / nseg
        grav = Vector((0, 0, -0.35 * t * (0.4 if top > 0.3 else 1.0)))
        d = (d + comb * 0.08 + grav * 0.15 + Vector(rng.normal(0, 0.12, 3))).normalized()
        q = pts[-1] + d * (L / nseg)
        loc, nn, _, _ = head_bvh.find_nearest(q)
        if loc is not None:
            minoff = 0.004 + (0.045 if top > 0.3 else (0.008 if front > 0.35 else 0.016)) * t * (1.0 if not fly else 1.4)
            off = (q - loc).dot(nn)
            if off < minoff: q += nn * (minoff - off) * 0.7
        pts.append(q)
    # helix curl around the centreline
    rad = rng.uniform(0.008, 0.016) * (0.6 if (top < -0.1 and not fly) else 1.0)
    per = rng.uniform(0.03, 0.055); ph = rng.uniform(0, 6.28); hand = rng.choice([-1, 1])
    out = []; s = 0.0
    for j, q in enumerate(pts):
        if j: s += (pts[j] - pts[j - 1]).length
        T = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
        e1 = T.cross(Vector((0.3, 0.5, 1))).normalized(); e2 = T.cross(e1)
        r = rad * min(s / (0.25 * L + 1e-4), 1)
        a = hand * 6.2832 * s / per + ph
        out.append(q + (e1 * math.cos(a) + e2 * math.sin(a)) * r)
    radial = [(q - HC).normalized() for q in out]
    widths = [(0.0015 if fly else rng.uniform(0.006, 0.010)) * (1 - 0.6 * (j / (len(out) - 1))) for j in range(len(out))]
    sides = []
    for j in range(len(out)):
        T = (out[min(j + 1, len(out) - 1)] - out[max(j - 1, 0)]).normalized()
        sides.append(T.cross(radial[j]).normalized())
    strands.append((out, widths, sides))

# (1) hair curves object for reference / Cycles hair rendering
try:
    hcv = bpy.data.hair_curves.new("hair_curves") if hasattr(bpy.data, "hair_curves") else None
except Exception:
    hcv = None
if hcv is not None:
    try:
        hcv.add_curves([len(s[0]) for s in strands])
        flat = [c for s in strands for c in s[0]]
        for i, pt in enumerate(hcv.points): pt.position = flat[i]
        hco = link(bpy.data.objects.new("ref_hair_curves", hcv)); hco.hide_render = True; hco.hide_set(True)
    except Exception as e:
        print("hair curves skipped", e)

# (2) ribbons -> one mesh, random texture variant per clump
M_hair = pbr("M_avatar_hair", albedo=os.path.join(TEX, "hair_strands.png"), alpha_from_albedo=True, rough=0.5, spec=0.25)
pH = M_hair.node_tree.nodes["Principled BSDF"]; pH.inputs["Anisotropic"].default_value = 0.6
pH.inputs["Coat Weight"].default_value = 0.0
M_hair.use_backface_culling = False
uvs = [(k / 4 + 0.0, (k + 1) / 4 - 0.0) for k in rng.integers(0, 4, len(strands))]
hair = ribbon_mesh("obj_avatar_hair", strands, M_hair, uvs)
transfer_weights(hair, head)
transfer_weights(vol, head)
for o in (hair, cap):  # hair follows the head bone rigidly enough; clean stray neck weights
    pass
print("hair clumps", len(strands))
bpy.data.objects.remove(cap, do_unlink=True)
