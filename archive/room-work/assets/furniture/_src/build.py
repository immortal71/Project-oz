"""Build the five modern desk-area assets from scratch and export one GLB each.
Run: cd /tmp && /home/agent/bvenv/bin/python /mnt/project-files/room-work/assets/furniture/_src/build.py
Blender space: Z up, metres, the user-facing front looks down -Y, origin = bottom centre (wall items: bottom centre of the
back face that touches the wall). glTF export converts to Y up / front +Z.
"""
import bpy, bmesh, math, os, sys, json
from mathutils import Vector, Matrix
import mathutils.noise as mnoise
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

OUT = os.path.normpath(os.path.join(HERE, '..'))
bpy.ops.wm.read_factory_settings(use_empty=True)
D = math.radians

# ================================================================== materials
M_OAK = mat('M_oak_desk', albedo='oak_albedo.jpg', rough_tex='oak_rough.jpg', normal='oak_normal.jpg', nstr=0.6)
M_OAK1 = mat('M_oak', albedo='oak1k_albedo.jpg', rough_tex='oak1k_rough.jpg', normal='oak1k_normal.jpg', nstr=0.6)
M_END = mat('M_oak_endgrain', albedo='oak_end_albedo.jpg', rough=0.62)
M_BLACK = mat('M_powdercoat_black', color=(0.022, 0.022, 0.023), rough_tex='powder_rough.jpg', normal='powder_normal.jpg', nstr=0.25)
M_NYLON = mat('M_nylon_black', color=(0.028, 0.028, 0.03), rough=0.42)
M_RUBBER = mat('M_rubber', color=(0.012, 0.012, 0.012), rough=0.75)
M_PLASTIC_W = mat('M_plastic_white', color=(0.78, 0.78, 0.76), rough=0.35)
M_CABLE = mat('M_cable_black', color=(0.016, 0.016, 0.017), rough=0.45)
M_CABLE_W = mat('M_cable_white', color=(0.72, 0.72, 0.70), rough=0.4)
M_PERF = mat('M_perforated_steel', color=(0.022, 0.022, 0.023), rough=0.55, alpha_tex='perf_rgba.png')
M_OAT = mat('M_fabric_charcoal', albedo='fabric_char_albedo.jpg', rough_tex='fabric_char_rough.jpg', normal='fabric_char_normal.jpg', nstr=1.4, sheen=0.2)
M_SOCKET = mat('M_socket_dark', color=(0.05, 0.05, 0.05), rough=0.5)
M_ALU = mat('M_alu_brushed', color=(0.80, 0.80, 0.80), metal=1.0, rough=0.32)
M_ALU_BLACK = mat('M_alu_anodised_black', color=(0.03, 0.03, 0.032), metal=0.9, rough=0.38)
M_LED = mat('M_led_diffuser', color=(0.95, 0.95, 0.93), rough=0.3, emit=(1.0, 0.89, 0.76), emit_str=6.0)
M_LED_DOT = mat('M_led_indicator', color=(0.9, 0.9, 0.9), rough=0.3, emit=(1.0, 0.95, 0.9), emit_str=3.0)
M_MAT = mat('M_mat_board', color=(0.86, 0.85, 0.82), rough=0.85, coat=1.0, coat_rough=0.02)
M_MATCORE = mat('M_mat_core', color=(0.93, 0.92, 0.89), rough=0.9, coat=1.0, coat_rough=0.02)
M_BACKBOARD = mat('M_hardboard', color=(0.35, 0.29, 0.22), rough=0.8)
M_LORENZ = mat('M_print_lorenz', albedo='print_lorenz.jpg', rough=0.8, coat=1.0, coat_rough=0.02)
M_MOON = mat('M_print_moon', albedo='print_moon.jpg', rough=0.8, coat=1.0, coat_rough=0.02)

report = {}

def finish(objs, name, folder):
    o = join(objs, name)
    report[name] = tris(o)
    print(f'## {name}: {tris(o)} tris')
    return o


def cable(name, pts, r=0.0026, mat_=M_CABLE, n=8, seg=6):
    path = catmull(pts, seg)
    return new_obj(name, sweep_bm(path, circle(r, n)), mat_)


# ================================================================== DESK  1200 x 600, top at 0.75
def build_desk():
    parts = []
    W, Dp, H, T = 1.20, 0.60, 0.75, 0.025
    top = box('top', (W, Dp, T), (0, 0, H - T / 2), bev=0.0025, segs=3)
    weighted(top); bake(top)
    # top faces: oak long grain; the two ends: end grain
    me = top.data
    me.materials.append(M_OAK); me.materials.append(M_END)
    for p in me.polygons:
        p.material_index = 1 if abs(p.normal.x) > 0.9 else 0
    uv_box(top, su=1 / W, sv=1 / Dp, grain='x', off=(0.5, 0.5))
    # end grain UVs: rescale
    parts.append(top)

    # powder-coated steel frame: 40x40 legs, 40x20 rails, 2 mm radius tube corners
    lx, ly = W / 2 - 0.055, Dp / 2 - 0.045
    frame = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            frame.append(box('leg', (0.04, 0.04, H - T - 0.012), (sx * lx, sy * ly, 0.012 + (H - T - 0.012) / 2), bev=0.0035, segs=3))
    for sy in (-1, 1):
        frame.append(box('rail_long', (2 * lx - 0.04, 0.02, 0.05), (0, sy * (ly + 0.01), H - T - 0.025), bev=0.0025, segs=2))
    for sx in (-1, 1):
        frame.append(box('rail_side', (0.02, 2 * ly - 0.04, 0.05), (sx * (lx + 0.01), 0, H - T - 0.025), bev=0.0025, segs=2))
    # rear lower stretcher (stiffens the frame, a common detail on slim modern desks)
    frame.append(box('stretcher', (2 * lx - 0.04, 0.02, 0.03), (0, ly, 0.16), bev=0.002, segs=2))
    # mounting plates under the top (seen from low angles)
    for sx in (-1, 1):
        for sy in (-1, 1):
            frame.append(box('plate', (0.07, 0.07, 0.003), (sx * lx, sy * ly, H - T - 0.0015), bev=0.001, segs=1))
    for f in frame:
        weighted(f)
    for f in frame:
        f.data.materials.append(M_BLACK)
    parts += frame
    # adjustable glides
    for sx in (-1, 1):
        for sy in (-1, 1):
            g = cyl('glide', 0.017, 0.010, (sx * lx, sy * ly, 0.005), n=20, bev=0.0025, material=M_RUBBER)
            s = cyl('glide_stem', 0.005, 0.006, (sx * lx, sy * ly, 0.012), n=10, material=M_ALU)
            parts += [g, s]

    # perforated cable tray hung under the back rail: 800 long, 120 wide, 80 deep, 1.5 mm sheet
    tz0, tz1 = H - T - 0.09, H - T - 0.005
    ty0, ty1 = ly - 0.13, ly - 0.012
    tray = []
    tray.append(box('tray_bot', (0.80, ty1 - ty0, 0.0015), (0, (ty0 + ty1) / 2, tz0), bev=0))
    tray.append(box('tray_front', (0.80, 0.0015, tz1 - tz0 - 0.03), (0, ty0, tz0 + (tz1 - tz0 - 0.03) / 2), bev=0))
    tray.append(box('tray_back', (0.80, 0.0015, tz1 - tz0 - 0.03), (0, ty1, tz0 + (tz1 - tz0 - 0.03) / 2), bev=0))
    for t in tray:
        t.data.materials.append(M_PERF)
        uv_box(t, su=1 / 0.064, sv=1 / 0.064, grain='x')
    # rolled top lips (solid) and hanging brackets
    lips = [box('lip', (0.80, 0.006, 0.006), (0, y, tz0 + (tz1 - tz0 - 0.03)), bev=0.0025, segs=2) for y in (ty0, ty1)]
    brk = []
    for x in (-0.33, 0.33):
        brk.append(box('bracket', (0.025, 0.002, tz1 - tz0 + 0.005), (x, ty1 + 0.0025, (tz0 + tz1) / 2), bev=0.0008, segs=1))
        brk.append(box('bracket_flange', (0.025, 0.03, 0.002), (x, ty1 - 0.012, H - T - 0.001), bev=0.0008, segs=1))
    for b in lips + brk:
        b.data.materials.append(M_BLACK)
    parts += tray + lips + brk

    # 4-way power strip lying in the tray, plus the cables that make it read as used
    ps_c = Vector((-0.08, (ty0 + ty1) / 2, tz0 + 0.0008 + 0.02))
    ps = box('powerstrip', (0.30, 0.055, 0.04), ps_c, bev=0.006, segs=3, material=M_PLASTIC_W)
    weighted(ps)
    parts.append(ps)
    for i in range(4):
        x = ps_c.x - 0.105 + i * 0.07
        parts.append(cyl('socket', 0.018, 0.002, (x, ps_c.y, ps_c.z + 0.0195), n=20, material=M_SOCKET))
    parts.append(box('switch', (0.016, 0.024, 0.006), (ps_c.x + 0.135, ps_c.y, ps_c.z + 0.021), bev=0.002, segs=2, material=mat('M_switch_red', color=(0.55, 0.06, 0.04), rough=0.3)))
    # plugs + cables: laptop charger brick, phone charger, monitor/lamp lead; power lead to the wall socket
    pz = ps_c.z + 0.02
    brick = box('charger_brick', (0.065, 0.065, 0.028), (ps_c.x - 0.105, ps_c.y, pz + 0.016), bev=0.006, segs=3, material=M_PLASTIC_W)
    weighted(brick); parts.append(brick)
    parts.append(cable('cable_laptop', [(ps_c.x - 0.105, ps_c.y + 0.02, pz + 0.03), (ps_c.x - 0.12, ps_c.y + 0.05, pz + 0.045), (-0.13, ty1 + 0.02, H - 0.012), (-0.12, Dp / 2 + 0.004, H + 0.002), (-0.10, Dp / 2 - 0.04, H + 0.0022), (-0.06, 0.08, H + 0.0022), (-0.03, 0.0, H + 0.0022), (-0.012, -0.03, H + 0.004)], mat_=M_CABLE_W, r=0.0022))
    parts.append(box('plug2', (0.018, 0.03, 0.03), (ps_c.x - 0.035, ps_c.y, pz + 0.014), bev=0.003, segs=2, material=M_CABLE))
    parts.append(cable('cable_phone', [(ps_c.x - 0.035, ps_c.y + 0.012, pz + 0.025), (ps_c.x - 0.02, ps_c.y + 0.045, pz + 0.04), (0.10, ty1 + 0.015, H - 0.008), (0.14, Dp / 2 + 0.004, H + 0.003), (0.16, Dp / 2 - 0.05, H + 0.0025), (0.12, Dp / 2 - 0.09, H + 0.0025)], r=0.0018))
    parts.append(box('plug3', (0.018, 0.03, 0.03), (ps_c.x + 0.035, ps_c.y, pz + 0.014), bev=0.003, segs=2, material=M_CABLE))
    parts.append(cable('cable_lead', [(ps_c.x + 0.035, ps_c.y + 0.015, pz + 0.02), (ps_c.x + 0.06, ps_c.y + 0.05, pz + 0.02), (0.3, ty1 + 0.03, tz0 + 0.02), (0.36, ty1 + 0.035, 0.40), (0.40, Dp / 2 + 0.012, 0.08), (0.44, Dp / 2 + 0.008, 0.004)], r=0.0028))
    # strip's own lead: out of the tray end, down the back right leg to the floor
    parts.append(cable('cable_strip', [(ps_c.x + 0.15, ps_c.y, ps_c.z), (0.2, ps_c.y + 0.01, tz0 + 0.01), (0.38, ty1 + 0.01, tz0 - 0.01), (lx - 0.03, ly + 0.025, 0.45), (lx - 0.03, ly + 0.025, 0.02), (lx - 0.15, ly + 0.03, 0.003)], r=0.003))
    # velcro cable tie on the back leg
    parts.append(cyl('tie', 0.006, 0.012, (lx - 0.03, ly + 0.025, 0.30), n=10, material=M_CABLE))

    for p in parts:
        if not p.data.uv_layers:
            uv_box(p, su=1 / 0.1, sv=1 / 0.1)
    return finish(parts, 'obj_desk_modern', 'desk')


# ================================================================== CHAIR  modern upholstered task chair
SEAT_TOP = 0.465
def build_chair():
    parts = []
    # --- 5-star base (glass-filled nylon), 660 mm span
    R = 0.31
    for k in range(5):
        a = D(90 + 72 * k)
        bm = bmesh.new()
        # arm: a tapered, arched beam from hub to tip, built as a sweep with a shrinking rounded profile
        path = []; profs = []
        N = 10
        for i in range(N + 1):
            t = i / N
            r = 0.03 + t * (R - 0.03)
            z = 0.115 - 0.045 * t ** 1.3
            path.append(Vector((r * math.cos(a), r * math.sin(a), z)))
        rings = []
        for i, p in enumerate(path):
            t = i / N
            w = 0.052 - 0.018 * t; h = 0.05 - 0.02 * t
            tng = (path[min(i + 1, N)] - path[max(i - 1, 0)]).normalized()
            side = tng.cross(Vector((0, 0, 1))).normalized(); up = side.cross(tng).normalized()
            # inverted-U section: rounded top, slightly hollow underside
            prof = [(x, y) for (x, y) in rrect(w, h, min(w, h) * 0.38, 3)]
            rings.append([bm.verts.new(p + side * x + up * (y - h * 0.1)) for (x, y) in prof])
        n = len(rings[0])
        for r0, r1 in zip(rings[:-1], rings[1:]):
            for j in range(n):
                bm.faces.new((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]))
        bm.faces.new(rings[-1]); bm.faces.new(list(reversed(rings[0])))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        parts.append(new_obj('base_arm', bm, M_NYLON))
        # caster: hood + twin wheels, trailing toward the centre
        tip = path[-1]
        c = Vector((tip.x, tip.y, 0))
        out = Vector((math.cos(a), math.sin(a), 0))
        parts.append(cyl('caster_stem', 0.008, 0.02, (c.x, c.y, tip.z - 0.03), n=12, material=M_ALU))
        hood_c = c - out * 0.012 + Vector((0, 0, 0.042))
        hb = rounded_box_bm(0.022, 0.022, 0.012, 0.011, cuts=4, center=hood_c)
        parts.append(new_obj('caster_hood', hb, M_NYLON))
        sidev = Vector((-out.y, out.x, 0))
        for s in (-1, 1):
            wc = c - out * 0.02 + sidev * s * 0.014 + Vector((0, 0, 0.025))
            w = cyl('wheel', 0.025, 0.012, (0, 0, 0), axis='z', n=24, bev=0.004, segs=2, material=M_RUBBER)
            rot = Matrix.Rotation(math.atan2(sidev.y, sidev.x), 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y')
            w.data.transform(rot); w.data.transform(Matrix.Translation(wc))
            parts.append(w)
            hub = cyl('wheel_hub', 0.012, 0.0125, (0, 0, 0), n=16, material=M_NYLON)
            hub.data.transform(rot); hub.data.transform(Matrix.Translation(wc + sidev * s * 0.0005))
            parts.append(hub)
    hub = cyl('base_hub', 0.048, 0.07, (0, 0, 0.09), n=32, bev=0.006, segs=3, material=M_NYLON)
    parts.append(hub)
    # --- gas lift with stepped telescopic cover
    parts.append(cyl('lift_cover1', 0.034, 0.075, (0, 0, 0.16), n=32, bev=0.003, material=M_NYLON))
    parts.append(cyl('lift_cover2', 0.030, 0.07, (0, 0, 0.225), n=32, bev=0.003, material=M_NYLON))
    parts.append(cyl('lift_rod', 0.014, 0.08, (0, 0, 0.29), n=24, material=M_BLACK))
    # --- mechanism + seat pan
    mech = box('mech', (0.20, 0.24, 0.045), (0, 0.0, 0.345), bev=0.008, segs=3, material=M_BLACK); weighted(mech); parts.append(mech)
    lever = new_obj('lever', sweep_bm(catmull([(0.09, -0.04, 0.345), (0.17, -0.06, 0.348), (0.235, -0.085, 0.352)], 4), rrect(0.018, 0.007, 0.003, 2), twist_up=(0, 0, 1)), M_NYLON)
    parts.append(lever)
    parts.append(cyl('lever_knob', 0.011, 0.04, (0.245, -0.088, 0.352), axis='x', n=16, bev=0.004, material=M_NYLON))
    pan = rounded_box_bm(0.235, 0.225, 0.012, 0.011, cuts=8, center=(0, 0, 0.383))
    parts.append(new_obj('seat_pan', pan, M_NYLON))
    # --- seat cushion: rounded box, crowned top, waterfall front, piped top edge
    hx, hy, hz, r = 0.245, 0.235, 0.039, 0.03
    zc = SEAT_TOP - hz - 0.006
    bm = rounded_box_bm(hx, hy, hz, r, cuts=16, center=(0, 0, zc))
    for v in bm.verts:
        p = v.co
        ux = min(1, abs(p.x) / hx); uy = min(1, abs(p.y) / hy)
        top = max(0.0, (p.z - zc) / hz)
        p.z += 0.009 * (1 - ux ** 4) * (1 - uy ** 4) * top          # crown
        side = 1 - abs(p.z - zc) / hz
        p.x += 0.004 * side * math.copysign(1, p.x) * (1 - uy ** 6)   # sides bulge slightly
        p.y += 0.004 * side * math.copysign(1, p.y) * (1 - ux ** 6)
        if p.y < 0: p.z -= 0.010 * (abs(p.y) / hy) ** 6 * top         # waterfall front edge rolls down
        p.z -= 0.004 * math.exp(-((p.x / 0.12) ** 2 + ((p.y + 0.03) / 0.12) ** 2)) * top  # seat dish where he sits
        # soft, uneven upholstery: low-frequency lumps + faint creases running front-to-back
        p.z += top * (0.0012 * mnoise.noise(Vector((p.x * 14, p.y * 14, 3.1))) + 0.0006 * mnoise.noise(Vector((p.x * 60, p.y * 9, 7.7))))
    seat = new_obj('seat_cushion', bm, M_OAT)
    parts.append(seat)
    # welt (piping) around the top edge, following the rounded corner at 45 degrees
    k = r * (1 - 0.7071)
    ex, ey = hx - k + 0.0015, hy - k + 0.0015
    ring = []
    rr = 0.045
    for cx, cy, a0 in ((ex - rr, ey - rr, 0), (-ex + rr, ey - rr, 90), (-ex + rr, -ey + rr, 180), (ex - rr, -ey + rr, 270)):
        for j in range(7):
            aa = D(a0 + 90 * j / 6)
            ring.append(Vector((cx + rr * math.cos(aa), cy + rr * math.sin(aa), 0)))
    ring.append(ring[0])
    zt = zc + hz - k + 0.0005
    path = []
    for p in ring:
        z = zt
        if p.y < 0: z -= 0.010 * (abs(p.y) / hy) ** 6
        path.append(Vector((p.x, p.y, z)))
    parts.append(new_obj('seat_welt', sweep_bm(path, circle(0.0032, 8), caps=False), M_OAT))
    # --- backrest: curved upholstered pad on a black shell, carried by a steel spine
    def back_pad(hw, hh, th, rad, yb, zc_, tilt, cuts=14, crown=0.0, mat_=M_OAT, name='back'):
        bm = rounded_box_bm(hw, th, hh, rad, cuts=cuts, center=(0, 0, 0))
        for v in bm.verts:
            p = v.co
            if crown and p.y < 0:
                p.y -= crown * (1 - min(1, abs(p.x) / hw) ** 4) * (1 - min(1, abs(p.z) / hh) ** 4)
            # lumbar: a gentle forward bulge in the lower third
            if p.y < 0:
                p.y -= 0.012 * math.exp(-(((p.z + hh * 0.35) / (hh * 0.35)) ** 2)) * (1 - min(1, abs(p.x) / hw) ** 4)
            # wrap around the sitter (radius ~0.55 m)
            p.y += (p.x ** 2) / (2 * 0.55)
            if p.y < 0: p.y -= 0.0012 * mnoise.noise(Vector((p.x * 12, p.z * 12, 5.3)))
        M = Matrix.Translation((0, yb, zc_)) @ Matrix.Rotation(D(tilt), 4, 'X')
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts[:])
        return new_obj(name, bm, mat_)
    BY, BZ, TILT = 0.245, 0.745, -9
    parts.append(back_pad(0.215, 0.165, 0.026, 0.024, BY, BZ, TILT, crown=0.006, name='back_pad'))
    parts.append(back_pad(0.205, 0.155, 0.012, 0.011, BY + 0.034, BZ - 0.004, TILT, cuts=8, mat_=M_NYLON, name='back_shell'))
    # spine: 60 x 10 mm flat bar from the mechanism, out behind the seat, up behind the shell
    tr = Matrix.Rotation(D(TILT), 4, 'X')
    top_pt = Vector((0, BY + 0.048, BZ)) + (tr @ Vector((0, 0, 0.02)))
    spine_path = catmull([(0, 0.08, 0.34), (0, 0.20, 0.335), (0, 0.285, 0.36), (0, 0.30, 0.46), (0, 0.29, 0.58), top_pt], 6)
    parts.append(new_obj('spine', sweep_bm(spine_path, rrect(0.06, 0.012, 0.005, 2), twist_up=(0, 1, 0)), M_BLACK))
    # back-height knob on the spine
    parts.append(cyl('spine_knob', 0.016, 0.014, (0, 0.305, 0.52), axis='y', n=20, bev=0.003, material=M_NYLON))
    for p in parts:
        weighted(p)
        if not p.data.uv_layers:
            uv_box(p, su=1 / 0.08, sv=1 / 0.08, grain='x')
    return finish(parts, 'obj_task_chair', 'chair')


# ================================================================== LAMP  matte black LED task lamp
def build_lamp():
    parts = []
    # weighted round base, 150 mm, 16 mm tall with a softly radiused top edge
    base = cyl('base', 0.075, 0.016, (0, 0, 0.0095), n=64, bev=0.005, segs=4, material=M_BLACK)
    parts.append(base)
    parts.append(cyl('foot', 0.07, 0.0015, (0, 0, 0.00075), n=48, material=M_RUBBER))
    # rotary dimmer knob front-right of the base: knurled black ring with an aluminium face
    kc = Vector((0.035, -0.032, 0.0175))
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=48, radius1=0.0135, radius2=0.0135, depth=0.010)
    for i, v in enumerate(bm.verts):
        ang = math.atan2(v.co.y, v.co.x)
        if abs(v.co.z) < 0.0049:
            pass
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x); rr = math.hypot(v.co.x, v.co.y)
        if rr > 0.013:
            s = 1 + 0.06 * (1 if (round(ang / (2 * math.pi / 48)) % 2) else 0)
            v.co.x *= s; v.co.y *= s
        v.co += kc + Vector((0, 0, 0.005))
    parts.append(new_obj('knob', bm, M_NYLON))
    parts.append(cyl('knob_face', 0.0115, 0.0008, kc + Vector((0, 0, 0.0104)), n=32, material=M_ALU))
    parts.append(cyl('led_dot', 0.0012, 0.0006, (0.035, -0.010, 0.0185), n=8, material=M_LED_DOT))
    # hinge at the back of the base
    hp = Vector((-0.035, 0.0, 0.03))
    parts.append(box('hinge_block', (0.024, 0.026, 0.018), (hp.x, 0, 0.022), bev=0.005, segs=3, material=M_BLACK))
    parts.append(cyl('hinge', 0.011, 0.028, hp, axis='y', n=24, bev=0.002, material=M_BLACK))
    for s in (-1, 1):
        parts.append(cyl('hinge_cap', 0.0085, 0.0015, hp + Vector((0, s * 0.0145, 0)), axis='y', n=24, material=M_ALU))
    # upright: 20 x 12 mm stadium aluminium extrusion, leaning slightly forward over the base
    elbow = hp + Vector((0.07, 0, 0.395))
    up_path = [hp + (elbow - hp) * t for t in (0, 0.02, 0.98, 1)]
    parts.append(new_obj('upright', sweep_bm(up_path, stadium(0.012, 0.02, 6), twist_up=(1, 0, 0)), M_BLACK))
    parts.append(cyl('elbow', 0.0125, 0.03, elbow, axis='y', n=24, bev=0.002, material=M_BLACK))
    for s in (-1, 1):
        parts.append(cyl('elbow_cap', 0.0095, 0.0015, elbow + Vector((0, s * 0.0155, 0)), axis='y', n=24, material=M_ALU))
    # arm + head: a 420 mm flat bar, 36 x 14 mm, dipping 7 degrees, LED diffuser underneath
    ang = D(-7)
    L = 0.42
    dirv = Vector((math.cos(ang), 0, math.sin(ang)))
    a0 = elbow + dirv * 0.005 + Vector((0, 0, -0.0))
    a1 = elbow + dirv * L
    pts = [a0 + (a1 - a0) * t for t in (0, 0.02, 0.98, 1)]
    head = new_obj('head', sweep_bm(pts, rrect(0.036, 0.014, 0.006, 3), twist_up=(0, 0, 1)), M_BLACK)
    parts.append(head)
    # rounded end cap
    endc = cyl('head_end', 0.007, 0.036, a1, axis='y', n=16, material=M_BLACK)
    parts.append(endc)
    # diffuser strip (emissive), inset under the head
    nrm = Vector((-math.sin(ang), 0, math.cos(ang)))
    dc = elbow + dirv * (0.05 + 0.34 / 2) - nrm * 0.0071
    dif = box('diffuser', (0.34, 0.026, 0.0012), (0, 0, 0), bev=0.0005, segs=1, material=M_LED)
    dif.data.transform(Matrix.Translation(dc) @ Matrix.Rotation(-ang, 4, 'Y'))
    parts.append(dif)
    # touch strip on top of the head
    tc = elbow + dirv * 0.36 + nrm * 0.0071
    ts = box('touch', (0.04, 0.008, 0.0006), (0, 0, 0), bev=0.0002, segs=1, material=M_ALU)
    ts.data.transform(Matrix.Translation(tc) @ Matrix.Rotation(-ang, 4, 'Y'))
    parts.append(ts)
    # cable out of the back of the base, across the desk and down behind it (placement: drops at local y ~0.11)
    # exits the rear of the base heading local (-0.5, 0.866) = world +Y at the -30 deg placement, over the desk's back edge
    parts.append(cable('cable', [(-0.03, 0.05, 0.004), (-0.037, 0.064, 0.0025), (-0.043, 0.0745, 0.0025), (-0.0455, 0.079, -0.004), (-0.0467, 0.081, -0.05), (-0.046, 0.081, -0.40), (-0.035, 0.085, -0.747)], r=0.0022, seg=6))
    for p in parts:
        weighted(p)
        if not p.data.uv_layers:
            uv_box(p, su=10, sv=10)
    return finish(parts, 'obj_led_task_lamp', 'lamp')


# ================================================================== FLOATING SHELF  580 x 200 x 38, solid oak
def build_shelf():
    W, Dp, T = 0.58, 0.20, 0.038
    s = box('shelf', (W, Dp, T), (0, -Dp / 2, T / 2), bev=0.002, segs=3)
    weighted(s); bake(s)
    me = s.data; me.materials.append(M_OAK1); me.materials.append(M_END)
    for p in me.polygons:
        p.material_index = 1 if abs(p.normal.x) > 0.9 else 0
    uv_box(s, su=1 / 1.2, sv=1 / 0.6, grain='x', off=(0.05, 0.12))
    # end faces: map the end-grain disc
    bm = bmesh.new(); bm.from_mesh(me); uvl = bm.loops.layers.uv.verify()
    for f in bm.faces:
        if abs(f.normal.x) > 0.9:
            for l in f.loops:
                l[uvl].uv = ((l.vert.co.y + Dp) / 0.25, l.vert.co.z / 0.25 + 0.1)
    bm.to_mesh(me); bm.free()
    # concealed bracket rods are inside the wood; only the wall-side shadow gap shows, so nothing else to model
    report['obj_floating_shelf_oak'] = tris(s)
    s.name = 'obj_floating_shelf_oak'
    print('## shelf', tris(s))
    return s


# ================================================================== FRAMES  40 x 50 cm, 5 cm mat, 30 x 40 print
def build_frame(name, frame_mat, print_mat, face=0.012, depth=0.024, grain_wood=False):
    W, H = 0.40, 0.50
    parts = []
    # four mitred bars: trapezoid prisms (front y = -depth, back y = 0)
    def bar(x0, z0, x1, z1, inward):
        # outer edge from (x0,z0)->(x1,z1); inward unit vector (in x,z)
        ix, iz = inward
        o0 = Vector((x0, z0)); o1 = Vector((x1, z1))
        d = (o1 - o0).normalized()
        i0 = o0 + Vector((ix, iz)) * face + d * face
        i1 = o1 + Vector((ix, iz)) * face - d * face
        bm = bmesh.new()
        ring = [o0, o1, i1, i0]
        fr = [bm.verts.new((p.x, -depth, p.y)) for p in ring]
        bk = [bm.verts.new((p.x, 0.0, p.y)) for p in ring]
        bm.faces.new(fr); bm.faces.new(list(reversed(bk)))
        for k in range(4):
            bm.faces.new((fr[k], bk[k], bk[(k + 1) % 4], fr[(k + 1) % 4]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        # soften only the front outer/inner edges, keep mitre joints crisp so the joint line shows
        fe = [e for e in bm.edges if all(abs(v.co.y + depth) < 1e-6 for v in e.verts) and abs((e.verts[0].co - e.verts[1].co).length - (o1 - o0).length) < 0.2]
        long_e = [e for e in bm.edges if (e.verts[0].co - e.verts[1].co).length > 0.1 and abs(e.verts[0].co.y - e.verts[1].co.y) < 1e-6]
        bmesh.ops.bevel(bm, geom=long_e, offset=0.0016, offset_type='OFFSET', segments=2, profile=0.5, affect='EDGES', clamp_overlap=True)
        o = new_obj('frame_bar', bm, frame_mat)
        weighted(o)
        vertical = abs(x1 - x0) < 1e-6
        uv_box(o, su=1 / 1.2, sv=1 / 0.6, grain='z' if vertical else 'x', off=(0.1 + 0.3 * x0, 0.2 + 0.4 * z0))
        return o
    parts.append(bar(-W / 2, 0, W / 2, 0, (0, 1)))
    parts.append(bar(W / 2, 0, W / 2, H, (-1, 0)))
    parts.append(bar(W / 2, H, -W / 2, H, (0, -1)))
    parts.append(bar(-W / 2, H, -W / 2, 0, (1, 0)))
    # mat board with a 45-degree bevelled window (white core shows), sitting just behind the front lip
    iw, ih = W - 2 * face + 0.004, H - 2 * face + 0.004
    ow, oh = 0.291, 0.391
    my = -depth + 0.004
    bm = bmesh.new()
    def rect(w, h, y, zoff=H / 2):
        return [bm.verts.new((x, y, z + zoff)) for (x, z) in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    outer = rect(iw, ih, my); inner = rect(ow, oh, my); core = rect(ow - 0.003, oh - 0.003, my + 0.0015)
    for k in range(4):
        bm.faces.new((outer[k], outer[(k + 1) % 4], inner[(k + 1) % 4], inner[k]))
    matb = new_obj('mat', bm, M_MAT)
    bm = bmesh.new()
    inner = rect(ow, oh, my); core = rect(ow - 0.003, oh - 0.003, my + 0.0015)
    for k in range(4):
        bm.faces.new((inner[k], inner[(k + 1) % 4], core[(k + 1) % 4], core[k]))
    matc = new_obj('mat_core', bm, M_MATCORE)
    for o in (matb, matc):
        bmesh_fix = bmesh.new(); bmesh_fix.from_mesh(o.data)
        for f in bmesh_fix.faces:
            if f.normal.y > 0: f.normal_flip()
        bmesh_fix.to_mesh(o.data); bmesh_fix.free()
    parts += [matb, matc]
    # the print: 300 x 400, UV 0..1
    bm = bmesh.new()
    pv = [bm.verts.new((x, my + 0.0016, z + H / 2)) for (x, z) in ((-0.15, -0.2), (0.15, -0.2), (0.15, 0.2), (-0.15, 0.2))]
    f = bm.faces.new(pv)
    if f.normal.y > 0: f.normal_flip()
    uvl = bm.loops.layers.uv.verify()
    for l in f.loops:
        l[uvl].uv = ((l.vert.co.x + 0.15) / 0.30, (l.vert.co.z - H / 2 + 0.2) / 0.40)
    parts.append(new_obj('print', bm, print_mat))
    # hardboard back panel
    back = box('backboard', (iw, 0.003, ih), (0, -0.0035, H / 2), bev=0, material=M_BACKBOARD)
    parts.append(back)
    for p in parts:
        if not p.data.uv_layers:
            uv_box(p, su=1, sv=1)
    return finish(parts, name, 'frames')


# ================================================================== run
desk = build_desk()
chair = build_chair()
lamp = build_lamp()
shelf = build_shelf()
f1 = build_frame('obj_frame_lorenz', M_ALU_BLACK, M_LORENZ)
f2 = build_frame('obj_frame_moon', M_OAK1, M_MOON)
f2.location.x = 0  # each frame is exported on its own

# move to their own collections for clarity, then export each
exports = {'desk/desk_modern.glb': desk, 'chair/task_chair.glb': chair, 'lamp/led_task_lamp.glb': lamp,
           'floating_shelf/floating_shelf_oak.glb': shelf, 'frames/frame_lorenz.glb': f1, 'frames/frame_moon.glb': f2}
for rel, o in exports.items():
    export_glb([o], os.path.join(OUT, rel))
    print('exported', rel, os.path.getsize(os.path.join(OUT, rel)) // 1024, 'KB')
# spread them out in the source file for inspection
for i, o in enumerate([desk, chair, lamp, shelf, f1, f2]):
    o.location.x = i * 1.5
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, '_src', 'furniture_assets.blend'), compress=True)
json.dump(report, open(os.path.join(OUT, '_src', 'tricounts.json'), 'w'), indent=1)
print(report)
