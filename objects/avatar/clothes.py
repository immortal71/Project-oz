# exec'd from build.py.  Garments built in rest space from the body surface, then skinned by weight transfer.
TOP = {"spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r"}
neckc = gcenter("joint-neck")
body_bvh = BVHTree.FromObject(body, bpy.context.evaluated_depsgraph_get())  # body still has all torso faces here


def is_hoodie(i):
    x, y, z = BP[i]
    b = dom[i]
    if b.startswith("lowerarm"):
        return bone_t(BP[i], b) < 1.0
    if b in TOP:
        return True
    if b == "neck_01":
        back = y > neckc.y - 0.005
        return z < neckz + (0.022 if back else -0.004)
    if b == "pelvis":
        return z > hipz - 0.065
    return False


def is_jog(i):
    x, y, z = BP[i]
    return dom[i] in ("pelvis", "thigh_l", "thigh_r", "calf_l", "calf_r") and ankle_z + 0.03 < z < hipz + 0.06


def garment_from_body(name, sel, off_fn, smooth=6):
    me = body.data.copy(); o = link(bpy.data.objects.new(name, me))
    o.vertex_groups.clear()
    bm = bmesh.new(); bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    # body object vertex indices == body_idx order (head faces removed but verts kept)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(sel(v.index) for v in f.verts)], context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.normal_update()
    lay = bm.verts.layers.int.new("src")
    for v in bm.verts: v[lay] = v.index
    orig = {v: v.co.copy() for v in bm.verts}
    for v in bm.verts: v.co += v.normal * off_fn(v.co)
    for _ in range(smooth):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    # keep the garment outside the body after smoothing
    for v in bm.verts:
        loc, n, _, _ = body_bvh.find_nearest(v.co)
        if loc is not None:
            d = (v.co - loc).dot(n)
            if d < 0.006: v.co += n * (0.006 - d)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return o


def add_lip(o, depth=0.0045):
    """Give open garment edges a visible fabric thickness (turned-in lip)."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    be = [e for e in bm.edges if e.is_boundary]
    nrm = {v: v.normal.copy() for e in be for v in e.verts}
    r = bmesh.ops.extrude_edge_only(bm, edges=be)
    newv = [g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)]
    # map new verts to the source normal through their connected original vertex
    for v in newv:
        src = [e.other_vert(v) for e in v.link_edges if e.other_vert(v) in nrm]
        if src: v.co -= nrm[src[0]] * depth
    bm.to_mesh(o.data); bm.free()


def vfield(o, name, values):
    a = o.data.attributes.new(name, "FLOAT", "POINT")
    a.data.foreach_set("value", np.asarray(values, dtype=np.float32))


def displace(o, fn):
    me = o.data
    me.calc_normals_split() if hasattr(me, "calc_normals_split") else None
    for v in me.vertices:
        v.co += v.normal * fn(v.co, v.normal)


def noise1(x):
    return math.sin(x * 1.7 + 0.3) * 0.5 + math.sin(x * 3.1 + 1.1) * 0.3 + math.sin(x * 5.3 + 2.0) * 0.2


ELB = {s: REST[f"lowerarm_{s}"][0] for s in "lr"}
hem_z = hipz - 0.065


def hood_off(c):
    x, y, z = c
    o = 0.012
    if z < hipz + 0.20 and y < neckc.y + 0.02: o += 0.012 * (1 - (z - hem_z) / 0.27)  # loose belly
    if abs(x) > 0.2: o = 0.010  # sleeves
    return o


hoodie = garment_from_body("obj_avatar_hoodie", is_hoodie, hood_off, smooth=7)


def folds(co, n):
    x, y, z = co; s = "l" if x > 0 else "r"; d = 0.0
    e = ELB[s]; r = (Vector(co) - e).length
    if abs(x) > 0.17:  # arm: elbow rings + wrist bunching
        ax = (REST[f"lowerarm_{s}"][1] - e).normalized(); sp = (Vector(co) - e).dot(ax)
        inner = 0.6 + 0.4 * max(0, -n[1])
        d += 0.0045 * math.exp(-(sp / 0.08) ** 2) * math.sin(sp / 0.026 * 6.283 + 2 * noise1(x * 40 + z * 30)) * inner
        tw = bone_t(co, f"lowerarm_{s}")
        if 0.62 < tw < 0.9: d += 0.0032 * math.sin(tw * 48 + noise1(z * 60)) * math.sin((tw - 0.62) / 0.28 * math.pi)
    else:  # torso: seated belly / lower-back folds, soft shoulder drape
        if z < hipz + 0.22:
            k = 1 - (z - hem_z) / 0.29
            amp = 0.0055 if y < neckc.y else 0.003
            d += amp * k * math.sin(z / 0.038 * 6.283 + 1.8 * noise1(x * 22))
        d += 0.0015 * noise1(x * 31 + z * 17)
    return d


displace(hoodie, folds)
# rib regions (cuffs + hem): snug them in, mark for the rib material
me = hoodie.data; ribm = []; ribu = []
for v in me.vertices:
    x, y, z = v.co; s = "l" if x > 0 else "r"
    cuff = abs(x) > 0.17 and bone_t(v.co, f"lowerarm_{s}") > 0.88
    hem = z < hem_z + 0.06 and abs(x) < 0.25
    m_ = 1.0 if (cuff or hem) else 0.0
    if cuff: v.co -= v.normal * 0.004
    if hem: v.co -= v.normal * 0.006 * (1 - (z - hem_z) / 0.06)
    ribm.append(m_)
    if cuff:
        e = ELB[s]; ax = (REST[f"lowerarm_{s}"][1] - e).normalized()
        rv = Vector(v.co) - e; rv -= ax * rv.dot(ax)
        ref = ax.cross(Vector((0, 0, 1))).normalized(); ang = math.atan2(rv.dot(ax.cross(ref)), rv.dot(ref))
        ribu.append(ang * 0.035)
    else:
        ribu.append(math.atan2(y - neckc.y, x) * 0.14)
vfield(hoodie, "rib", ribm); vfield(hoodie, "ribu", ribu)
# seam fields: armhole seam (upperarm param) and side seam (angle around the torso)
vfield(hoodie, "seam_arm", [bone_t(v.co, "upperarm_l" if v.co.x > 0 else "upperarm_r") - 0.04 for v in me.vertices])
vfield(hoodie, "seam_side", [math.atan2(v.co.y - (neckc.y + 0.02), abs(v.co.x)) if v.co.z < gcenter("joint-l-shoulder").z - 0.06 else 1.0 for v in me.vertices])
add_lip(hoodie)

# neckline band: clean collar ring that hides the jagged body-derived neckline
NA, NZ = 40, 5
cverts = []; cfaces = []
for k_ in range(NZ):
    for i in range(NA):
        a = 2 * math.pi * i / NA
        front = max(0.0, -math.cos(a))  # a=0 at the back (+y)
        zb = neckz - 0.022 - 0.022 * front ** 2
        z = zb + 0.038 * k_ / (NZ - 1)
        rr = 1.08 + 0.10 * (1 - k_ / (NZ - 1))
        cverts.append((math.sin(a) * 0.071 * rr, neckc.y + 0.004 + math.cos(a) * 0.066 * rr, z))
for k_ in range(NZ - 1):
    for i in range(NA):
        j = (i + 1) % NA
        cfaces.append((k_ * NA + i, k_ * NA + j, (k_ + 1) * NA + j, (k_ + 1) * NA + i))
cme = bpy.data.meshes.new("collar"); cme.from_pydata(cverts, [], cfaces)
bm = bmesh.new(); bm.from_mesh(cme); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.006); bm.to_mesh(cme); bm.free()
collar = link(bpy.data.objects.new("obj_avatar_hoodie_collar", cme))
for p in cme.polygons: p.use_smooth = True

# kangaroo pocket: panel on the belly with slanted side openings
pz0 = hem_z + 0.06


def pocket_sel_co(c):
    x, y, z = c
    return y < neckc.y - 0.02 and pz0 - 0.004 < z < pz0 + 0.165 and abs(x) < 0.125 - max(0, z - pz0 - 0.03) * 0.42


pk = link(bpy.data.objects.new("obj_avatar_hoodie_pocket", hoodie.data.copy()))
bm = bmesh.new(); bm.from_mesh(pk.data)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if not all(pocket_sel_co(v.co) for v in f.verts) or (f.material_index != 0)], context="FACES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.normal_update()
for v in bm.verts: v.co += v.normal * 0.0035
bm.to_mesh(pk.data); bm.free()
add_lip(pk, 0.003)

# hood lying folded behind the neck (parametric sheet resting on the upper back)
NU, NV = 26, 18
rx, ry = 0.078, 0.068
grid = []
for j in range(NV):
    v_ = j / (NV - 1); row = []
    for i in range(NU):
        u = -1 + 2 * i / (NU - 1)
        ang = u * math.radians(105)
        c0 = Vector((math.sin(ang) * rx, neckc.y + math.cos(ang) * ry, neckz + 0.012 - 0.01 * abs(u)))
        if v_ < 0.25:  # roll up and over (the fold)
            t = v_ / 0.25
            top = Vector((math.sin(ang) * rx * 1.15, neckc.y + math.cos(ang) * (ry + 0.035), neckz + 0.03 - 0.015 * abs(u)))
            p = c0.lerp(top, t) + Vector((0, 0, 0.012 * math.sin(t * math.pi)))
        else:  # lie down on the back, narrowing to a rounded tip
            t = (v_ - 0.25) / 0.75
            top = Vector((math.sin(ang) * rx * 1.15, neckc.y + math.cos(ang) * (ry + 0.035), neckz + 0.03 - 0.015 * abs(u)))
            W = 0.145 * (1 - 0.62 * t ** 2.2)
            x = u * W if abs(u) > 0 else 0
            x = top.x * (1 - t) + u * W * t
            z = top.z - 0.215 * t - 0.02 * (1 - math.cos(u * 1.4)) * t
            hit = body_bvh.ray_cast(Vector((x, neckc.y + 0.4, z)), Vector((0, -1, 0)))
            yb = hit[0].y if hit[0] is not None else neckc.y + 0.1
            bulge = 0.026 + 0.03 * math.cos(u * 1.5) * math.sin(min(t * 1.4, 1) * math.pi)
            yt = yb + bulge + 0.018
            y = top.y * (1 - min(t * 3, 1)) + yt * min(t * 3, 1)
            p = Vector((x, max(y, yt), z))
        p += Vector(rng.normal(0, 0.0012, 3))
        row.append(p)
    grid.append(row)
verts = [tuple(p) for row in grid for p in row]
faces = [(j * NU + i, j * NU + i + 1, (j + 1) * NU + i + 1, (j + 1) * NU + i) for j in range(NV - 1) for i in range(NU - 1)]
hme = bpy.data.meshes.new("hood"); hme.from_pydata(verts, [], faces)
hood = link(bpy.data.objects.new("obj_avatar_hood", hme))
bm = bmesh.new(); bm.from_mesh(hme)
for _ in range(3): bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
bm.normal_update()
r = bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=0.0045)
bm.to_mesh(hme); bm.free()
for p in hme.polygons: p.use_smooth = True
for f in hme.polygons:
    pass

# drawcords with aglets + eyelets
cords = []
for sx in (1, -1):
    x0 = sx * 0.036
    pts = []
    for k_ in range(10):
        t = k_ / 9; z = neckz - 0.006 - 0.22 * t
        x = x0 + sx * 0.004 * t + 0.006 * math.sin(t * 3 + sx)
        hit = body_bvh.ray_cast(Vector((x, -0.6, z)), Vector((0, 1, 0)))
        yb = hit[0].y if hit[0] is not None else neckc.y - 0.1
        pts.append(Vector((x, yb - 0.028 - (0.006 if t < 0.1 else 0) - 0.004 * t, z)))
    cu = bpy.data.curves.new("cord", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.0032; cu.bevel_resolution = 1
    sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
    for k_, p in enumerate(pts): sp.points[k_].co = (*p, 1)
    cu.resolution_u = 3
    co = link(bpy.data.objects.new(f"obj_avatar_drawcord_{'l' if sx > 0 else 'r'}", cu))
    bpy.context.view_layer.objects.active = co
    for o in scn.objects: o.select_set(False)
    co.select_set(True); bpy.ops.object.convert(target="MESH"); co = bpy.context.object
    cords.append(co)
    # aglet
    bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.0038, depth=0.022, location=pts[-1] - Vector((0, 0, 0.009)))
    ag = bpy.context.object; ag.name = f"obj_avatar_aglet_{'l' if sx > 0 else 'r'}"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for p in ag.data.polygons: p.use_smooth = True
    cords.append(ag)
    # eyelet ring
    bpy.ops.mesh.primitive_torus_add(major_radius=0.0055, minor_radius=0.0015, major_segments=10, minor_segments=4, location=pts[0] + Vector((0, 0.004, 0.004)), rotation=(math.radians(80), 0, 0))
    ey = bpy.context.object; ey.name = f"obj_avatar_eyelet_{'l' if sx > 0 else 'r'}"
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    cords.append(ey)

# joggers
KNEE = {s: REST[f"calf_{s}"][0] for s in "lr"}


def jog_off(c):
    return 0.012 if c.z > ankle_z + 0.09 else 0.007


jog = garment_from_body("obj_avatar_joggers", is_jog, jog_off, smooth=5)


def jog_folds(co, n):
    x, y, z = co; s = "l" if x > 0 else "r"
    k = KNEE[s]; dz = z - k.z; d = 0.0
    d += 0.004 * math.exp(-(dz / 0.09) ** 2) * math.sin(dz / 0.03 * 6.283 + noise1(x * 50 + y * 20)) * (1.0 if y > k.y else 0.6)
    if z < ankle_z + 0.16: d += 0.0035 * math.sin(z / 0.022 * 6.283 + noise1(x * 40)) * (1 - (z - ankle_z) / 0.16)  # stacking above the cuff
    if hipz - 0.12 < z < hipz and y < k.y: d += 0.003 * math.sin(z / 0.03 * 6.283 + noise1(x * 30))  # hip crease
    return d


displace(jog, jog_folds)
ribm = []; ribu = []
for v in jog.data.vertices:
    cuff = v.co.z < ankle_z + 0.075
    if cuff: v.co -= v.normal * 0.003
    ribm.append(1.0 if cuff else 0.0)
    s = "l" if v.co.x > 0 else "r"; kk = KNEE[s]
    ribu.append(math.atan2(v.co.y - kk.y, v.co.x - kk.x) * 0.05)
vfield(jog, "rib", ribm); vfield(jog, "ribu", ribu)
vfield(jog, "seam_arm", [1.0] * len(jog.data.vertices))
vfield(jog, "seam_side", [math.atan2(v.co.y - KNEE["l" if v.co.x > 0 else "r"].y, abs(v.co.x - KNEE["l" if v.co.x > 0 else "r"].x) + 1e-4) * (1 if True else 0) for v in jog.data.vertices])
add_lip(jog, 0.004)

# socks
sock = garment_from_body("obj_avatar_socks", lambda i: BP[i][2] <= ankle_z + 0.09, lambda c: 0.0025, smooth=1)

# slides: moulded sole + wide strap over the forefoot (rigid to the foot bone)
slides = []
for s, sx in (("l", 1), ("r", -1)):
    fv = BP[[i for i in range(nb) if dom[i] in (f"foot_{s}", f"ball_{s}") and BP[i][2] < ankle_z]]
    if len(fv) == 0: continue
    mn, mx = fv.min(0), fv.max(0)
    cx_, cy_ = (mn[0] + mx[0]) / 2, (mn[1] + mx[1]) / 2
    Lf, Wf = (mx[1] - mn[1]) + 0.02, (mx[0] - mn[0]) + 0.018
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx_, cy_, mn[2] - 0.011))
    so = bpy.context.object; so.scale = (Wf, Lf, 0.022); bpy.ops.object.transform_apply(scale=True, location=False)
    bev = so.modifiers.new("b", "BEVEL"); bev.width = 0.008; bev.segments = 3
    bpy.ops.object.modifier_apply(modifier="b")
    so.name = f"obj_avatar_slide_{s}"
    # strap: half tube over the forefoot
    bpy.ops.mesh.primitive_cylinder_add(vertices=18, radius=Wf * 0.56, depth=0.06, location=(cx_, mn[1] + Lf * 0.3, mn[2] + 0.005), rotation=(math.radians(90), 0, 0))
    st = bpy.context.object; st.scale = (1, 0.75, 1); bpy.ops.object.transform_apply(scale=True, rotation=True, location=False)
    bm = bmesh.new(); bm.from_mesh(st.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -0.0001 + 0], context="VERTS")
    bm.to_mesh(st.data); bm.free()
    sol = st.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.004
    bpy.context.view_layer.objects.active = st; bpy.ops.object.modifier_apply(modifier="s")
    for p in st.data.polygons: p.use_smooth = True
    for o in scn.objects: o.select_set(False)
    st.select_set(True); so.select_set(True); bpy.context.view_layer.objects.active = so; bpy.ops.object.join()
    slides.append((so, s))

# ---------------- materials: procedural fabric baked to 1K textures
for o in (hoodie, pk, hood, collar, jog, sock):
    for oo in scn.objects: oo.select_set(False)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    me = o.data
    for u in list(me.uv_layers): me.uv_layers.remove(u)
    me.uv_layers.new(name="UVMap")
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.006)
    bpy.ops.object.mode_set(mode="OBJECT")


def fabric_height(rib_scale=0.005, with_attrs=True):
    def h(nt):
        # knit micro texture + soft wrinkles (+ rib and seams through attributes)
        tc = nt.nodes.new("ShaderNodeTexCoord")
        wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 900; wv.wave_profile = "SIN"
        wv.inputs["Distortion"].default_value = 2; nt.links.new(tc.outputs["Object"], wv.inputs["Vector"])
        nz = coord_noise(nt, 2200, 2); wr = coord_noise(nt, 38, 4, stretch=(1, 1, 2.5))
        m1 = nt.nodes.new("ShaderNodeMath"); m1.operation = "MULTIPLY_ADD"; nt.links.new(wv.outputs[1], m1.inputs[0]); m1.inputs[1].default_value = 0.15; nt.links.new(nz.outputs[0], m1.inputs[2])
        m2 = nt.nodes.new("ShaderNodeMath"); m2.operation = "MULTIPLY_ADD"; nt.links.new(wr.outputs[0], m2.inputs[0]); m2.inputs[1].default_value = 3.0; nt.links.new(m1.outputs[0], m2.inputs[2])
        out = m2.outputs[0]
        if with_attrs:
            # rib: sin(ribu / period) masked by rib attribute
            ra = nt.nodes.new("ShaderNodeAttribute"); ra.attribute_name = "ribu"
            rm = nt.nodes.new("ShaderNodeAttribute"); rm.attribute_name = "rib"
            sc = nt.nodes.new("ShaderNodeMath"); sc.operation = "MULTIPLY"; nt.links.new(ra.outputs["Fac"], sc.inputs[0]); sc.inputs[1].default_value = 6.283 / rib_scale
            sn = nt.nodes.new("ShaderNodeMath"); sn.operation = "SINE"; nt.links.new(sc.outputs[0], sn.inputs[0])
            ab = nt.nodes.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; nt.links.new(sn.outputs[0], ab.inputs[0])
            rr = nt.nodes.new("ShaderNodeMath"); rr.operation = "MULTIPLY"; nt.links.new(ab.outputs[0], rr.inputs[0]); nt.links.new(rm.outputs["Fac"], rr.inputs[1])
            r2 = nt.nodes.new("ShaderNodeMath"); r2.operation = "MULTIPLY_ADD"; nt.links.new(rr.outputs[0], r2.inputs[0]); r2.inputs[1].default_value = 4.0; nt.links.new(out, r2.inputs[2])
            out = r2.outputs[0]
            for nm_, w_ in ():
                sa = nt.nodes.new("ShaderNodeAttribute"); sa.attribute_name = nm_
                a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ABSOLUTE"; nt.links.new(sa.outputs["Fac"], a1.inputs[0])
                g = nt.nodes.new("ShaderNodeMapRange"); g.inputs[1].default_value = 0; g.inputs[2].default_value = w_
                g.inputs[3].default_value = -3.0; g.inputs[4].default_value = 0.0; nt.links.new(a1.outputs[0], g.inputs[0])
                ad = nt.nodes.new("ShaderNodeMath"); ad.operation = "ADD"; nt.links.new(out, ad.inputs[0]); nt.links.new(g.outputs[0], ad.inputs[1])
                out = ad.outputs[0]
        return out
    return h


def fabric_albedo(base_lin, speck=0.25, with_attrs=True):
    def c(nt):
        nz = coord_noise(nt, 1800, 1); nz2 = coord_noise(nt, 25, 3)
        ramp = nt.nodes.new("ShaderNodeMapRange"); ramp.inputs[1].default_value = 0.35; ramp.inputs[2].default_value = 0.75
        ramp.inputs[3].default_value = 1 - speck; ramp.inputs[4].default_value = 1 + speck; nt.links.new(nz.outputs[0], ramp.inputs[0])
        r2 = nt.nodes.new("ShaderNodeMapRange"); r2.inputs[3].default_value = 0.9; r2.inputs[4].default_value = 1.1; nt.links.new(nz2.outputs[0], r2.inputs[0])
        rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = (*base_lin, 1)
        m = nt.nodes.new("ShaderNodeVectorMath"); m.operation = "SCALE"; nt.links.new(rgb.outputs[0], m.inputs[0]); nt.links.new(ramp.outputs[0], m.inputs["Scale"])
        m2 = nt.nodes.new("ShaderNodeVectorMath"); m2.operation = "SCALE"; nt.links.new(m.outputs[0], m2.inputs[0]); nt.links.new(r2.outputs[0], m2.inputs["Scale"])
        out = m2.outputs[0]
        if False:  # seam darkening disabled (fields were too blotchy at this mesh density)
            sa = nt.nodes.new("ShaderNodeAttribute"); sa.attribute_name = "seam_arm"
            a1 = nt.nodes.new("ShaderNodeMath"); a1.operation = "ABSOLUTE"; nt.links.new(sa.outputs["Fac"], a1.inputs[0])
            g = nt.nodes.new("ShaderNodeMapRange"); g.inputs[2].default_value = 0.01; g.inputs[3].default_value = 0.6; g.inputs[4].default_value = 1.0
            nt.links.new(a1.outputs[0], g.inputs[0])
            m3 = nt.nodes.new("ShaderNodeVectorMath"); m3.operation = "SCALE"; nt.links.new(out, m3.inputs[0]); nt.links.new(g.outputs[0], m3.inputs["Scale"])
            out = m3.outputs[0]
        return out
    return c


HOOD_LIN = (0.009, 0.009, 0.0102)  # very dark charcoal, not black
JOG_LIN = (0.016, 0.016, 0.018)
SOCK_LIN = (0.05, 0.05, 0.052)
mats = {}
for o, key, base, attrs in ((hoodie, "hoodie", HOOD_LIN, True), (pk, "hoodie_pocket", HOOD_LIN, True), (hood, "hood", HOOD_LIN, False), (collar, "collar", HOOD_LIN, False),
                            (jog, "joggers", JOG_LIN, True), (sock, "socks", SOCK_LIN, False)):
    a = bake(o, emit_builder(fabric_albedo(base, with_attrs=attrs)), os.path.join(TEX, f"{key}_albedo.png"), 1024, samples=2)
    n = bake(o, bump_normal_builder(fabric_height(with_attrs=attrs), 0.18, 0.002), os.path.join(TEX, f"{key}_normal.png"), 1024, kind="NORMAL", samples=2)
    mt = pbr(f"M_avatar_{key}", albedo=a, normal=n, rough=0.88, sheen=0.04, sheen_tint=(0.75, 0.75, 0.8), spec=0.12)
    o.data.materials.clear(); o.data.materials.append(mt)
M_cord = pbr("M_avatar_drawcord", color=(0.02, 0.02, 0.022), rough=0.7, sheen=0.3)
M_aglet = pbr("M_avatar_aglet", color=(0.55, 0.55, 0.57), rough=0.3, metallic=1.0)
for o in cords:
    o.data.materials.clear(); o.data.materials.append(M_aglet if ("aglet" in o.name or "eyelet" in o.name) else M_cord)
M_slide = pbr("M_avatar_slides", color=(0.03, 0.032, 0.036), rough=0.55)
for so, s in slides:
    so.data.materials.clear(); so.data.materials.append(M_slide)

# ---------------- skinning: transfer weights while the body still has its torso
for o in (hoodie, pk, jog, sock):
    transfer_weights(o)
transfer_weights(hood)
transfer_weights(collar)
for o in cords: transfer_weights(o, hoodie)
for so, s in slides: rigid_weight(so, f"foot_{s}")

# delete body faces hidden under clothes
bm = bmesh.new(); bm.from_mesh(body.data)
cov = lambda i: (is_hoodie(i) and not (dom[i].startswith("lowerarm") and bone_t(BP[i], dom[i]) > 0.9) and not dom[i] == "neck_01") or (is_jog(i) and BP[i][2] > ankle_z + 0.1)
bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(cov(v.index) for v in f.verts)], context="FACES")
bm.to_mesh(body.data); bm.free()
bm = bmesh.new(); bm.from_mesh(body.data)
bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
bm.to_mesh(body.data); bm.free()
