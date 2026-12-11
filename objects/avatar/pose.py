# exec'd from build.py.  Seated typing pose on the rig (FK result stored as action "Typing").
bpy.context.view_layer.objects.active = ao
bpy.ops.object.mode_set(mode="POSE")
pb = ao.pose.bones
UPD = bpy.context.view_layer.update


def rot_world(b, axis, ang):
    M = b.matrix.copy(); h = M.translation.copy()
    b.matrix = Matrix.Translation(h) @ Matrix.Rotation(ang, 4, Vector(axis).normalized()) @ Matrix.Translation(-h) @ M
    UPD()


def aim(b, target):
    M = b.matrix.copy(); h = M.translation.copy()
    cur = (M.to_3x3() @ Vector((0, 1, 0))).normalized(); want = (Vector(target) - h).normalized()
    q = cur.rotation_difference(want)
    b.matrix = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ M
    UPD()


def bdir(b):
    return (b.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()


def head_of(b):
    return b.matrix.translation.copy()


def tail_of(b):
    return b.matrix.translation + bdir(b) * b.length


def two_bone(upper, lower, target, pole):
    a = upper.length; bl = lower.length
    S = head_of(upper); W = Vector(target)
    d = min((W - S).length, a + bl - 1e-3); dirv = (W - S).normalized()
    x = (a * a - bl * bl + d * d) / (2 * d); hgt = math.sqrt(max(a * a - x * x, 0))
    pv = (Vector(pole) - S); pv = (pv - dirv * pv.dot(dirv)).normalized()
    E = S + dirv * x + pv * hgt
    aim(upper, E); aim(lower, W)


def frame(d, a):
    d = d.normalized(); a = (a - d * a.dot(d)).normalized(); return Matrix((d, a, d.cross(a))).transposed()


def orient(b, d_cur, a_cur, d_tgt, a_tgt):
    Rm = frame(d_tgt, a_tgt) @ frame(d_cur, a_cur).transposed()
    M = b.matrix.copy(); h = M.translation.copy()
    b.matrix = Matrix.Translation(h) @ Rm.to_4x4() @ Matrix.Translation(-h) @ M
    UPD()


# hips on the 0.45 m seat; origin = floor under seat centre
hipj = head_of(pb["pelvis"])
pb["pelvis"].matrix = Matrix.Translation(Vector((0, 0.03, 0.545)) - hipj) @ pb["pelvis"].matrix; UPD()
rot_world(pb["pelvis"], (1, 0, 0), math.radians(-4))  # slight posterior tilt (slouch)
for sx, s in ((1, "l"), (-1, "r")):
    th = pb[f"thigh_{s}"]; H = head_of(th)
    knee = H + Vector((sx * 0.035, -th.length * 0.99, -0.03))
    two_bone(th, pb[f"calf_{s}"], Vector((sx * 0.14, knee.y + 0.05, 0.09)), knee + Vector((0, -0.5, 0)))
    aim(pb[f"foot_{s}"], head_of(pb[f"foot_{s}"]) + Vector((sx * 0.02, -0.12, -0.065)))
    aim(pb[f"ball_{s}"], head_of(pb[f"ball_{s}"]) + Vector((0, -0.05, -0.004)))
# rounded typing spine: lean forward, upper back curves, head looks down at the screen
for bn, a in (("spine_01", 7), ("spine_02", 7), ("spine_03", 7)):
    rot_world(pb[bn], (1, 0, 0), math.radians(a))
rot_world(pb["neck_01"], (1, 0, 0), math.radians(-6))  # neck comes forward, chin back up
rot_world(pb["head"], (1, 0, 0), math.radians(14))
rot_world(pb["head"], (0, 0, 1), math.radians(-3))
# shoulders a little forward and down
for sx, s in ((1, "l"), (-1, "r")):
    rot_world(pb[f"clavicle_{s}"], (0, 0, 1), math.radians(-sx * 10))
    rot_world(pb[f"clavicle_{s}"], (0, 1, 0), math.radians(sx * 4))

KEY_Y, KEY_Z = -0.555, 0.775
FINGERS = ("index", "middle", "ring", "pinky")
CURL = {"index": (26, 38, 18), "middle": (22, 44, 22), "ring": (25, 47, 22), "pinky": (30, 50, 24)}
SPLAY = {"index": -4, "middle": 0, "ring": 4, "pinky": 9}


def hand_vectors(s):
    h = pb[f"hand_{s}"]
    d = (head_of(pb[f"middle_01_{s}"]) - head_of(h)).normalized()
    a = (head_of(pb[f"index_01_{s}"]) - head_of(pb[f"pinky_01_{s}"])).normalized()
    return d, a


for sx, s in ((1, "l"), (-1, "r")):
    ua, la, hb = pb[f"upperarm_{s}"], pb[f"lowerarm_{s}"], pb[f"hand_{s}"]
    S = head_of(ua)
    wrist = Vector((sx * 0.13, KEY_Y + 0.105, KEY_Z + 0.035))
    for it in range(6):
        two_bone(ua, la, wrist, S + Vector((sx * 0.25, 0.35, -0.9)))
        fore = bdir(la)
        d_t = (Vector((fore.x * 0.7 - sx * 0.05, fore.y, fore.z)).normalized() + Vector((0, 0, -0.16))).normalized()  # wrist neutral, fingers drop to the keys
        a_t = Vector((-sx, 0, 0)); a_t = (a_t - d_t * a_t.dot(d_t)).normalized()
        a_t = (a_t * math.cos(math.radians(14)) + Vector((0, 0, 1)) * math.sin(math.radians(14))).normalized()  # thumb side slightly up
        # distribute forearm twist: roll the forearm half way toward the hand orientation
        d_c, a_c = hand_vectors(s)
        fa = bdir(la)
        def proj(v): return (v - fa * v.dot(fa)).normalized()
        ang = proj(a_c).angle(proj(a_t)); sgn = 1 if proj(a_c).cross(proj(a_t)).dot(fa) > 0 else -1
        M = la.matrix.copy(); hh = M.translation.copy()
        la.matrix = Matrix.Translation(hh) @ Matrix.Rotation(sgn * ang * 0.55, 4, fa) @ Matrix.Translation(-hh) @ M; UPD()
        d_c, a_c = hand_vectors(s)
        orient(hb, d_c, a_c, d_t, a_t)
        d_c, a_c = hand_vectors(s)
        n_palm = d_c.cross(a_c).normalized()
        if n_palm.z > 0: n_palm = -n_palm
        # reset fingers to rest relative to the hand before curling (re-run safe)
        for fi in FINGERS:
            for j in (1, 2, 3): pb[f"{fi}_0{j}_{s}"].matrix_basis = Matrix.Identity(4)
        for j in (1, 2, 3): pb[f"thumb_0{j}_{s}"].matrix_basis = Matrix.Identity(4)
        UPD()
        for fi in FINGERS:
            for j in (1, 2, 3):
                b = pb[f"{fi}_0{j}_{s}"]
                if j == 1: rot_world(b, n_palm, math.radians(SPLAY[fi] * sx))
                bd = bdir(b); axis = bd.cross(n_palm)
                jitter = rng.normal(0, 2.5)
                rot_world(b, axis, math.radians(CURL[fi][j - 1] + jitter))
        # thumb: rests beside the index, pointing forward/in toward the space bar
        t1 = pb[f"thumb_01_{s}"]
        tgt = head_of(t1) + (d_c * 0.75 + a_c * 0.35 + n_palm * 0.55).normalized() * 0.05
        aim(t1, tgt)
        for j, ang in ((2, 12), (3, 18)):
            b = pb[f"thumb_0{j}_{s}"]; bd = bdir(b); rot_world(b, bd.cross(n_palm), math.radians(ang))
        # fingertip correction: middle fingertip onto the home row
        tip = tail_of(pb[f"middle_03_{s}"])
        want = Vector((sx * 0.095, KEY_Y, KEY_Z + 0.008))
        err = want - tip
        print("hand", s, "iter", it, "tip err mm", [round(1000 * e) for e in err])
        if err.length < 0.004: break
        wrist += err * 0.6
TIPS = {s: {fi: tuple(round(c, 3) for c in tail_of(pb[f"{fi}_03_{s}"])) for fi in FINGERS + ("thumb",)} for s in "lr"}
print("fingertips", TIPS)
bpy.ops.object.mode_set(mode="OBJECT")
ao.animation_data_create()
act = bpy.data.actions.new("Typing"); ao.animation_data.action = act
for b in pb:
    b.keyframe_insert("location", frame=1); b.keyframe_insert("rotation_quaternion", frame=1)
