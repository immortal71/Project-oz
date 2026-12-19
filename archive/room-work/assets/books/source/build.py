"""Build the modern bookshelf, two floating wall shelves and the desk stack with ~94 real books.
Run: /home/agent/bvenv/bin/python build.py [--render] [--shots a,b,...]
Blender world: metres, +Z up, objects face -Y. glTF export converts to Y up, front +Z.
"""
import bpy, bmesh, json, math, os, random, sys
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from books_data import B, BY_ID
from layout_spec import BOOKSHELF, WALL_A, WALL_B, DESK
TEX = os.path.join(HERE, 'tex'); OUT = os.path.join(HERE, 'out'); os.makedirs(OUT, exist_ok=True)
METAS = {g: json.load(open(os.path.join(TEX, f'{g}_atlas.json'))) for g in ('shelf', 'walla', 'wallb', 'desk')}
META = METAS['shelf']
MM = 0.001
R = random.Random(42)

# ------------------------------------------------------------------ materials

def img(name, colour=True):
    im = bpy.data.images.load(os.path.join(TEX, name), check_existing=True)
    if not colour: im.colorspace_settings.name = 'Non-Color'
    return im

def pbr(name, col=None, mr=None, nrm=None, base=(0.8, 0.8, 0.8, 1), rough=0.5, metal=0.0, nscale=0.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = base; bsdf.inputs['Roughness'].default_value = rough; bsdf.inputs['Metallic'].default_value = metal
    if col:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(col); t.interpolation = 'Cubic' if 'spine' in col or 'cover' in col else 'Linear'
        nt.links.new(t.outputs['Color'], bsdf.inputs['Base Color'])
    if mr:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(mr, False)
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(t.outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness']); nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    if nrm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = img(nrm, False)
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nscale
        nt.links.new(t.outputs['Color'], nm.inputs['Color']); nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m

def book_mats(g):
    sp = pbr(f'M_books_{g}_spines', f'{g}_spines.jpg', f'{g}_spines_mr.jpg'); sp.use_backface_culling = False   # flags/ribbons are single quads
    cv = pbr(f'M_books_{g}_covers', f'{g}_covers.jpg', f'{g}_covers_mr.jpg'); cv.use_backface_culling = True
    pp = pbr(f'M_books_{g}_paper', 'paper.jpg', rough=0.82); pp.use_backface_culling = True
    return [sp, cv, pp]

def materials():
    M = {}
    for g in ('shelf', 'walla', 'wallb', 'desk'): M[g] = book_mats(g)
    M['spines'] = M['shelf'][0]
    M['oak'] = pbr('M_bkshelf_oak', 'oak_col.jpg', 'oak_mr.jpg', 'oak_nrm.jpg', nscale=0.35); M['oak'].use_backface_culling = True
    M['back'] = pbr('M_bkshelf_back', base=(0.80, 0.77, 0.72, 1), rough=0.55)
    M['gold'] = pbr('M_medal_metal', base=(0.85, 0.66, 0.36, 1), rough=0.28, metal=1.0)
    return M

# ------------------------------------------------------------------ mesh accumulator

class Acc:
    """Collects triangles/quads with per-corner UVs and a material slot index (0 spines, 1 covers, 2 paper)."""
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.mi = []
    def add(s, verts, faces, uvs, mis, mat=None):
        o = len(s.v)
        s.v += [tuple(mat @ Vector(p)) if mat is not None else tuple(p) for p in verts]
        for f, u, m in zip(faces, uvs, mis):
            s.f.append([o + i for i in f]); s.uv.append(u); s.mi.append(m)
    def to_object(s, name, mats, smooth_angle=35):
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); me.update()
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for k, li in enumerate(poly.loop_indices): uvl.data[li].uv = s.uv[poly.index][k]
            poly.material_index = s.mi[poly.index]
        for m in mats: me.materials.append(m)
        ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.set_sharp_from_angle(angle=math.radians(smooth_angle))
        return ob

def tile_uv(rect, u, v):
    """rect = [x, y, w, h] in image space (y down). u, v in 0..1 with v = 0 at the bottom of the tile."""
    x, y, w, h = rect
    return (x + u * w, 1 - (y + h) + v * h)

def swatch_uv(c): u, v = META['swatch'][c]; return (u, 1 - v)

# ------------------------------------------------------------------ one book

def offset_profile(P, d):
    out = []
    n = len(P)
    for i in range(n):
        ns = []
        for a, b_ in ((P[i - 1], P[i]) if i > 0 else (None, None), (P[i], P[i + 1]) if i < n - 1 else (None, None)):
            if a is None: continue
            dx, dy = b_[0] - a[0], b_[1] - a[1]; L = math.hypot(dx, dy) or 1
            ns.append((-dy / L, dx / L))
        nx = sum(t[0] for t in ns) / len(ns); ny = sum(t[1] for t in ns) / len(ns); L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        cosh = max(0.5, nx * ns[0][0] + ny * ns[0][1])
        out.append((P[i][0] - nx * d / cosh, P[i][1] - ny * d / cosh))
    return out

def book_geo(b, acc, M4, extras=True):
    """Book in local coords: x across thickness (back cover at x=0, front cover at x=T), y from spine (0) to fore-edge (D), z up."""
    T, D, H = b['T'] * MM, b['D'] * MM, b['H'] * MM
    kind = b['kind']; hard = kind in ('hc', 'tb', 'dj')
    ct = (2.8 if kind == 'tb' else 2.5) * MM if hard else (0.45 if kind == 'mm' else 0.55) * MM
    sq = (3.0 if hard else 0.0) * MM              # squares: boards overhang the page block
    bulge = (0.10 if kind == 'dj' else 0.13) * T if hard else 0.0
    jw = 7.5 * MM; gd = (0.55 if kind == 'dj' else 0.9) * MM
    P = []  # outer profile, front fore-edge -> spine -> back fore-edge
    if hard:
        P += [(T, D), (T, jw + 1.6 * MM), (T - gd, jw), (T, jw - 1.6 * MM), (T, 0.0)]
        nA = 10
        for k in range(1, nA):
            ph = math.pi * k / nA
            P.append((T / 2 + T / 2 * math.cos(ph), -bulge * math.sin(ph)))
        P += [(0.0, 0.0), (0.0, jw - 1.6 * MM), (gd, jw), (0.0, jw + 1.6 * MM), (0.0, D)]
        iF, iS = 4, 4 + nA   # index of spine start / end in P
    else:
        r = min(1.4 * MM, T * 0.25)
        P += [(T, D), (T, r)]
        for k in range(1, 3):
            ph = math.pi / 2 * k / 3; P.append((T - r + r * math.cos(ph), r - r * math.sin(ph)))
        P.append((T - r, 0.0))
        cv = 0.035 * T if kind in ('pb', 'mm') else 0.0
        for k in range(1, 4): P.append((T - r - (T - 2 * r) * k / 4, -cv * math.sin(math.pi * k / 4)))
        P.append((r, 0.0))
        for k in range(1, 3):
            ph = math.pi / 2 + math.pi / 2 * k / 3; P.append((r + r * math.cos(ph), r - r * math.sin(ph)))
        P += [(0.0, r), (0.0, D)]
        iF, iS = 1, len(P) - 2
    I = offset_profile(P, ct)
    n = len(P)
    # arc length along the spine part for u
    seg = [math.dist(P[i], P[i + 1]) for i in range(n - 1)]
    sp_len = sum(seg[iF:iS])
    s_at = [0.0] * n
    for i in range(iF + 1, iS + 1): s_at[i] = s_at[i - 1] + seg[i - 1]
    rs, rc, rb = META['spine'][b['id']], META['cover'][b['id']], META['back'][b['id']]
    tile_len = sp_len  # tile covers the spine arc plus a small wrap; centre the arc in it
    full = (b['T'] + (2.6 * (0.12 * b['T']) ** 2 / b['T'] + 4 if hard else 1.5)) * MM
    pad = max(0.0, (full - sp_len) / 2)

    def u_spine(i): return (pad + (sp_len - s_at[i])) / full   # front side (x=T) maps to the right of the tile
    edge_uv = tile_uv(rc, 0.03, 0.97)
    inside_uv = swatch_uv('#e9e0cc')
    V = []; F = []; U = []; MI = []
    def vid(p, z): V.append((p[0], p[1], z)); return len(V) - 1
    ob = [vid(p, 0) for p in P]; ot = [vid(p, H) for p in P]
    ib = [vid(p, 0) for p in I]; it = [vid(p, H) for p in I]
    for i in range(n - 1):
        # outer surface
        if i < iF or (not hard and i < iF):
            uv = [tile_uv(rc, P[i][1] / D, 0), tile_uv(rc, P[i + 1][1] / D, 0), tile_uv(rc, P[i + 1][1] / D, 1), tile_uv(rc, P[i][1] / D, 1)]; m = 1
        elif i < iS:
            uv = [tile_uv(rs, u_spine(i), 0), tile_uv(rs, u_spine(i + 1), 0), tile_uv(rs, u_spine(i + 1), 1), tile_uv(rs, u_spine(i), 1)]; m = 0
        else:
            uv = [tile_uv(rb, 1 - P[i][1] / D, 0), tile_uv(rb, 1 - P[i + 1][1] / D, 0), tile_uv(rb, 1 - P[i + 1][1] / D, 1), tile_uv(rb, 1 - P[i][1] / D, 1)]; m = 1
        F.append([ob[i], ob[i + 1], ot[i + 1], ot[i]]); U.append(uv); MI.append(m)
        # inner surface (endpaper)
        F.append([ib[i + 1], ib[i], it[i], it[i + 1]]); U.append([inside_uv] * 4); MI.append(0)
        # head and tail edges of the case: cover colour
        F.append([ob[i + 1], ob[i], ib[i], ib[i + 1]]); U.append([edge_uv] * 4); MI.append(1)
        F.append([ot[i], ot[i + 1], it[i + 1], it[i]]); U.append([edge_uv] * 4); MI.append(1)
    for i in (0, n - 1):
        F.append([ob[i], ib[i], it[i], ot[i]]); U.append([edge_uv] * 4); MI.append(1)

    # page block: concave fore-edge on hardcovers, flat on paperbacks
    x0, x1 = ct + 0.15 * MM, T - ct - 0.15 * MM
    z0, z1 = sq if hard else 0.25 * MM, H - (sq if hard else 0.25 * MM)
    yb = (0.6 * MM if hard else ct + 0.1 * MM)
    yf = D - (sq if hard else 0.3 * MM)
    conc = 0.09 * T if hard else 0.0
    nk = 6 if hard else 2
    xs = [x0 + (x1 - x0) * k / nk for k in range(nk + 1)]
    def fy(x): t = (2 * (x - (x0 + x1) / 2) / (x1 - x0)); return yf - conc * (1 - t * t)
    def by(x): t = (2 * (x - (x0 + x1) / 2) / (x1 - x0)); return yb - (bulge * 0.7) * (1 - t * t) if hard else yb
    white = b['paper'] == 'w'
    uoff = 0.0 if white else 0.5
    def puv(along, across): return (uoff + 0.02 + 0.46 * along, across / (61 * MM))
    base = len(V)
    for x in xs:
        V.extend([(x, by(x), z0), (x, fy(x), z0), (x, by(x), z1), (x, fy(x), z1)])
    q = lambda k, j: base + 4 * k + j
    for k in range(nk):
        xa, xb = xs[k], xs[k + 1]
        # top (pages seen from above): lines along y
        F.append([q(k, 2), q(k, 3), q(k + 1, 3), q(k + 1, 2)]); U.append([puv(0, xa), puv(1, xa), puv(1, xb), puv(0, xb)]); MI.append(2)
        F.append([q(k + 1, 0), q(k + 1, 1), q(k, 1), q(k, 0)]); U.append([puv(0, xb), puv(1, xb), puv(1, xa), puv(0, xa)]); MI.append(2)
        # fore-edge: lines along z
        F.append([q(k, 1), q(k + 1, 1), q(k + 1, 3), q(k, 3)]); U.append([puv(0, xa), puv(0, xb), puv(1, xb), puv(1, xa)]); MI.append(2)
        # spine side of the block (hidden)
        F.append([q(k + 1, 0), q(k, 0), q(k, 2), q(k + 1, 2)]); U.append([puv(0, xb), puv(0, xa), puv(1, xa), puv(1, xb)]); MI.append(2)
    for k, sgn in ((0, 1), (nk, -1)):
        f = [q(k, 0), q(k, 1), q(k, 3), q(k, 2)]
        F.append(f if sgn < 0 else f[::-1]); U.append([puv(0, 0), puv(1, 0), puv(1, 0.001), puv(0, 0.001)]); MI.append(2)

    g = random.Random(b['id'] + 'x')
    if hard:  # headbands at head and tail, just behind the spine
        hb = swatch_uv(g.choice(['#d8432b', '#f4f1ea', '#2f6db3', '#1d1d1d', '#c9a45c', '#6b8f71']))
        for (za, zb) in ((z1, z1 + 1.3 * MM), (z0 - 1.3 * MM, z0)):
            o = len(V)
            ya, yb_ = by((x0 + x1) / 2) - 0.2 * MM, by((x0 + x1) / 2) + 1.8 * MM
            V.extend([(x0, ya, za), (x1, ya, za), (x1, yb_, za), (x0, yb_, za), (x0, ya, zb), (x1, ya, zb), (x1, yb_, zb), (x0, yb_, zb)])
            for f in ([0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]):
                F.append([o + i for i in f]); U.append([hb] * 4); MI.append(0)
    if extras:
        # paper bookmark / receipt sticking out of the head
        if b['kind'] != 'own' and T > 11 * MM and g.random() < 0.22:
            bw = g.uniform(28, 45) * MM; up = g.uniform(18, 42) * MM; xm = g.uniform(x0 + 1 * MM, x1 - 1 * MM)
            ym = g.uniform(0.25, 0.65) * D; tilt = g.uniform(-0.12, 0.12)
            c = g.choice(['#f4f1ea', '#f4f1ea', '#f5d742', '#e9e0cc', '#4fc3f7', '#ff7a59'])
            bm0 = len(V)
            for dx in (-0.12 * MM, 0.12 * MM):
                V.extend([(xm + dx, ym, z1 - 25 * MM), (xm + dx, ym + bw, z1 - 25 * MM), (xm + dx + tilt * up, ym + bw, z1 + up), (xm + dx + tilt * up, ym, z1 + up)])
            s = swatch_uv(c)
            F.append([bm0, bm0 + 1, bm0 + 2, bm0 + 3]); U.append([s] * 4); MI.append(0)
            F.append([bm0 + 7, bm0 + 6, bm0 + 5, bm0 + 4]); U.append([s] * 4); MI.append(0)
        # sticky index flags on study books, sticking out of the head near the fore-edge
        if b['cat'] in ('maths', 'med', 'onc', 'bio', 'code') and b['kind'] in ('tb', 'hc', 'pb') and T > 18 * MM and g.random() < 0.55:
            nf = g.randint(2, 6)
            for _ in range(nf):
                fw = 12 * MM; up = g.uniform(6, 11) * MM; xm = g.uniform(x0 + 1.5 * MM, x1 - 1.5 * MM)
                ym = g.uniform(0.55, 0.92) * D - fw
                c = g.choice(['#f5d742', '#ff7a59', '#4fc3f7', '#8bc34a', '#e84b6a'])
                bm0 = len(V)
                for dx in (-0.1 * MM, 0.1 * MM):
                    V.extend([(xm + dx, ym, z1 - 15 * MM), (xm + dx, ym + fw, z1 - 15 * MM), (xm + dx, ym + fw, z1 + up), (xm + dx, ym, z1 + up)])
                s = swatch_uv(c)
                F.append([bm0, bm0 + 1, bm0 + 2, bm0 + 3]); U.append([s] * 4); MI.append(0)
                F.append([bm0 + 7, bm0 + 6, bm0 + 5, bm0 + 4]); U.append([s] * 4); MI.append(0)
    acc.add(V, F, U, MI, M4)
    return dict(T=T, D=D, H=H, bulge=bulge)

# ------------------------------------------------------------------ transforms for the four poses

def m_up(x_left, y_spine, z, yaw=0.0):
    """Standing, spine toward -Y, back cover at x_left."""
    return Matrix.Translation((x_left, y_spine, z)) @ Matrix.Rotation(yaw, 4, 'Z')

def m_lean_left(px, y_spine, z, th):
    return Matrix.Translation((px, y_spine, z)) @ Matrix.Rotation(-th, 4, 'Y')

def m_flat(x_right, y_spine, z, yaw=0.0):
    """Lying front-cover-up, spine toward -Y, head pointing -X; occupies x in [x_right - H, x_right], z in [z, z + T]."""
    return Matrix.Translation((x_right, y_spine, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(-math.pi / 2, 4, 'Y')

def m_face(x_left, y_back, z, tilt):
    """Face-out: front cover toward -Y, spine on the left, leaning back by `tilt` onto something at y_back."""
    return Matrix.Translation((x_left, y_back, z)) @ Matrix.Rotation(-tilt, 4, 'X') @ Matrix.Rotation(-math.pi / 2, 4, 'Z')

# ------------------------------------------------------------------ props (all use the swatches of the spine atlas, except the medal)

def lathe(acc, prof, segs, col, M4, cap_bottom=True):
    V = []; F = []; U = []; MI = []; s = swatch_uv(col)
    for (r, z) in prof:
        for k in range(segs):
            a = 2 * math.pi * k / segs; V.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(len(prof) - 1):
        for k in range(segs):
            a, b_ = i * segs + k, i * segs + (k + 1) % segs
            F.append([a, b_, b_ + segs, a + segs]); U.append([s] * 4); MI.append(0)
    if cap_bottom:
        c = len(V); V.append((0, 0, prof[0][1]))
        for k in range(segs): F.append([c, (k + 1) % segs, k]); U.append([s] * 3); MI.append(0)
    acc.add(V, F, U, MI, M4)

def box(acc, x0, y0, z0, x1, y1, z1, col, M4=None, mi=0):
    V = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    s = swatch_uv(col) if isinstance(col, str) else col
    acc.add(V, F, [[s] * 4] * 6, [mi] * 6, M4)

def bookend(acc, x_plate, y0, z, side):
    """Black powder-coated steel L bookend. side 'R': plate on the right of the books, base reaching left under them."""
    t = 1.6 * MM; Hh = 140 * MM; Dd = 120 * MM; Bw = 95 * MM
    if side == 'R':
        box(acc, x_plate, y0, z, x_plate + t, y0 + Dd, z + Hh, '#1d1d1d'); box(acc, x_plate - Bw, y0, z, x_plate + t, y0 + Dd, z + t, '#1d1d1d')
    else:
        box(acc, x_plate - t, y0, z, x_plate, y0 + Dd, z + Hh, '#1d1d1d'); box(acc, x_plate - t, y0, z, x_plate + Bw, y0 + Dd, z + t, '#1d1d1d')

def vase(acc, x, y, z):
    prof = [(0.030, 0.0), (0.040, 0.006), (0.046, 0.03), (0.047, 0.06), (0.043, 0.09), (0.032, 0.115), (0.022, 0.13), (0.019, 0.142), (0.021, 0.150), (0.018, 0.150), (0.016, 0.14), (0.016, 0.10)]
    lathe(acc, prof, 40, '#b8644a', Matrix.Translation((x, y, z)))

def wraps(acc, x, y, z):
    """A pair of rolled red boxing hand wraps lying on the shelf: rolls with stepped (spiral-looking) ends and a loose tail."""
    for k, (dx, dy, rr, yaw) in enumerate(((-0.016, 0.0, 0.026, 0.1), (0.018, 0.045, 0.024, -0.25))):
        L = 0.048; prof = [(0.0, 0.0)]
        rings = 7
        for i in range(rings, 0, -1):      # bottom end: concentric steps
            r_ = rr * i / rings; prof += [(r_, 0.0006 * (i % 2)), (r_ - rr / rings * 0.35, 0.0006 * (i % 2))]
        prof += [(rr, 0.0015), (rr + 0.0008, 0.004), (rr + 0.0008, L - 0.004), (rr, L - 0.0015)]
        for i in range(1, rings + 1):      # top end
            r_ = rr * (rings + 1 - i) / rings; prof += [(r_, L - 0.0006 * (i % 2)), (r_ - rr / rings * 0.35, L - 0.0006 * (i % 2))]
        prof.append((0.0, L))
        prof = [p for p in prof if p[0] >= 0]
        M4 = Matrix.Translation((x + dx, y + dy, z + rr * 0.93)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Translation((0, 0, -L / 2)) @ Matrix.Scale(1.0, 4)
        lathe(acc, prof, 32, '#d8432b', M4, cap_bottom=False)
        # loose tail of the wrap with its black hook-and-loop end, lying on the shelf in front of the roll
        tail = Matrix.Translation((x + dx, y + dy - rr - 0.012, z)) @ Matrix.Rotation(yaw, 4, 'Z')
        box(acc, -0.022, -0.016, 0.0002, 0.022, 0.012, 0.0014, '#d8432b', tail)
        box(acc, -0.022, -0.016, 0.0003, -0.008, 0.012, 0.0018, '#1d1d1d', tail)

# ------------------------------------------------------------------ oak boards

def oak_board(bm_list, x0, y0, z0, x1, y1, z1, bevel=1.2 * MM, seed=0):
    bm_list.append((x0, y0, z0, x1, y1, z1, bevel, seed))

def boards_object(name, boards, mat_oak, mat_back=None, back_boards=()):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new('UVMap')
    for (x0, y0, z0, x1, y1, z1, bev, seed) in list(boards) + [tuple(b_) + (0.0, 'back') for b_ in back_boards]:
        is_back = seed == 'back'
        if is_back: x0, y0, z0, x1, y1, z1, bev = x0, y0, z0, x1, y1, z1, 0.5 * MM
        tmp = bmesh.new()
        bmesh.ops.create_cube(tmp, size=1.0)
        for v in tmp.verts:
            v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0); v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0); v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
        if bev > 0: bmesh.ops.bevel(tmp, geom=list(tmp.edges), offset=bev, segments=2, profile=0.5, affect='EDGES')
        dims = [x1 - x0, y1 - y0, z1 - z0]; grain = dims.index(max(dims))
        g = random.Random(str(seed)); ou, ov = g.random(), g.random()
        mi = 1 if is_back else 0
        me = bpy.data.meshes.new('tmp'); tmp.to_mesh(me); tmp.free()
        off = len(bm.verts)
        vmap = [bm.verts.new(v.co) for v in me.vertices]; bm.verts.ensure_lookup_table()
        for p in me.polygons:
            f = bm.faces.new([vmap[i] for i in p.vertices]); f.material_index = mi
            nrm = p.normal; ax = max(range(3), key=lambda i: abs(nrm[i]))
            others = [i for i in range(3) if i != ax]
            if grain in others: ua = grain; va = [i for i in others if i != grain][0]
            else: ua, va = others[0], others[1]
            for loop in f.loops:
                c = loop.vert.co
                loop[uvl].uv = (c[ua] / 1.0 + ou, c[va] / 0.5 + ov)
        bpy.data.meshes.remove(me)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.set_sharp_from_angle(angle=math.radians(40))
    me.materials.append(mat_oak)
    if mat_back: me.materials.append(mat_back)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    return ob

# ------------------------------------------------------------------ layout engine

MANIFEST = []

def lay_run(elems, acc, x_min, x_max, z, y_front, ceiling, where, own_acc=None, back_y=None, med=None):
    """Lay elements left to right. y_front = front edge of the support. Returns the final x."""
    x = x_min + 0.004; prev = None  # prev = (x_right, height) of the last upright book
    run = []  # (x_left, x_right, top_z, y_spine) of the books of the last upright run
    for el in elems:
        kind = el[0]
        if kind == 'gap': x += el[1] * MM; prev = None; continue
        if kind == 'bookend':
            if el[1] == 'L': bookend(acc, x + 0.0016, y_front + 0.03, z, 'L'); x += 0.0018
            else: bookend(acc, x + 0.0005, y_front + 0.03, z, 'R'); x += 0.0025
            prev = None; continue
        if kind == 'obj':
            name, w = el[1], el[2] * MM; cx = x + w / 2
            if name == 'vase': vase(acc, cx, y_front + 0.08, z)
            if name == 'wraps': wraps(acc, cx, y_front + 0.06, z)
            if name == 'medal' and med is not None: med.append((cx, z))
            if name == 'plant_spot': SPOTS.append((where, cx, z, w))
            x += w; prev = None; continue
        if kind == 'ontop':
            zz = None; xl0 = run[0][0] + el[1] * MM
            for bid in el[2]:
                b = BY_ID[bid]; T, H = b['T'] * MM, b['H'] * MM
                under = [r_ for r_ in run if r_[1] > xl0 and r_[0] < xl0 + H]
                if zz is None: zz = max(r_[2] for r_ in under) + 0.0005
                ys = min(r_[3] for r_ in under) + R.uniform(0.004, 0.014) + (0.13 * T if b['kind'] in ('hc', 'tb', 'dj') else 0)
                book_geo(b, acc, m_flat(xl0 + H, ys, zz, R.uniform(-0.03, 0.03)))
                MANIFEST.append((where, 'lying on top of the upright row', bid))
                if ceiling and zz + T > ceiling - 0.004: print('!! ontop too tall', bid, where)
                zz += T + 0.0003
            continue
        if kind == 'up':
            run = []
            setback = R.uniform(0.006, 0.014); drift = 0.0
            for bid in el[1]:
                b = BY_ID[bid]; T = b['T'] * MM
                if ceiling and b['H'] * MM > ceiling - z - 0.005: print('!! too tall', bid, where)
                yaw = R.uniform(-0.004, 0.004)
                drift = 0.6 * drift + R.gauss(0, 0.003)
                ys = y_front + setback + max(-0.004, drift) + (R.uniform(0.008, 0.02) if R.random() < 0.1 else 0.0)
                if b['kind'] in ('hc', 'tb', 'dj'): ys += 0.13 * T  # bulge
                if bid.startswith('own') and own_acc is not None:
                    a2 = Acc(); book_geo(b, a2, Matrix.Translation((-T / 2, 0, 0)), extras=False)
                    own_acc.append((bid, a2, (x + T / 2, ys, z)))
                else:
                    book_geo(b, acc, m_up(x, ys, z, yaw))
                MANIFEST.append((where, 'upright', bid))
                prev = (x + T, b['H'] * MM); run.append((x, x + T, z + b['H'] * MM, ys))
                x += T + R.choice([0.0, 0.0003, 0.0006, 0.001, 0.0018])
            continue
        if kind == 'lean':
            b = BY_ID[el[1]]; T, H = b['T'] * MM, b['H'] * MM
            th = math.radians(R.uniform(9, 14))
            xN, hn = prev if prev else (x, H)
            px = xN + min(H * math.cos(th), hn) * math.tan(th) + 0.0005
            book_geo(b, acc, m_lean_left(px, y_front + 0.012, z, th))
            MANIFEST.append((where, 'leaning', el[1]))
            x = px + T * math.cos(th) + 0.002; prev = None; continue
        if kind == 'stack':
            ids = el[1]; Hmax = max(BY_ID[i]['H'] for i in ids) * MM
            zz = z; xr = x + Hmax
            for k, bid in enumerate(ids):
                b = BY_ID[bid]; T, H = b['T'] * MM, b['H'] * MM
                jitter = R.uniform(-0.006, 0.006) if k else 0.0
                yaw = R.uniform(-0.035, 0.035) if k else R.uniform(-0.01, 0.01)
                xr_b = x + (Hmax + H) / 2 + jitter
                ys = y_front + R.uniform(0.010, 0.022) + (0.13 * T if b['kind'] in ('hc', 'tb', 'dj') else 0)
                book_geo(b, acc, m_flat(xr_b, ys, zz, yaw))
                MANIFEST.append((where, f'stack #{k + 1} from bottom', bid))
                zz += T + 0.0003
            if ceiling and zz > ceiling: print('!! stack too tall', where, zz, ceiling)
            x = xr + 0.004; prev = None; continue
        if kind == 'face':
            b = BY_ID[el[1]]; T, D, H = b['T'] * MM, b['D'] * MM, b['H'] * MM
            tilt = math.radians(11)
            yb = back_y - H * math.sin(tilt) - 0.001
            book_geo(b, acc, m_face(x, yb, z, tilt))
            MANIFEST.append((where, 'face-out (cover to the room)', el[1]))
            x += D + 0.004; prev = None; continue
    if x > x_max + 1e-4: print(f'!! overflow {where}: {x:.3f} > {x_max:.3f}')
    else: print(f'   {where}: used to x={x:.3f} of {x_max:.3f} (free {(x_max - x) * 1000:.0f} mm)')
    return x

SPOTS = []

def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def export(path, objs):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_format='GLB', export_yup=True, export_apply=True,
                              export_image_format='AUTO', export_jpeg_quality=88, export_extras=True)

def tri_count(objs):
    t = 0
    for o in objs:
        if o.type == 'MESH': me = o.data; me.calc_loop_triangles(); t += len(me.loop_triangles)
    return t

# ------------------------------------------------------------------ the three builds

W_, D_, H_ = 0.80, 0.30, 1.80
TH = 0.019; KICK = 0.06; BACK_T = 0.008
COMP = [0.360, 0.330, 0.320, 0.310, 0.306]

def build_bookshelf(M):
    global META; META = METAS['shelf']
    boards = []
    x0, x1 = -W_ / 2, W_ / 2; y0, y1 = -D_ / 2, D_ / 2
    oak_board(boards, x0, y0, 0, x0 + TH, y1, H_, seed='sideL'); oak_board(boards, x1 - TH, y0, 0, x1, y1, H_, seed='sideR')
    oak_board(boards, x0 + TH, y0 + 0.022, 0.0, x1 - TH, y0 + 0.022 + TH, KICK, seed='kick')
    floors = []; z = KICK
    oak_board(boards, x0 + TH, y0 + 0.003, z, x1 - TH, y1 - BACK_T, z + TH, seed='s0'); z += TH; floors.append(z)
    for i, h in enumerate(COMP):
        z += h
        oak_board(boards, x0 + TH, y0 + (0.003 if i < 4 else 0.0), z, x1 - TH, y1 - BACK_T, z + TH, seed=f's{i + 1}')
        z += TH
        if i < 4: floors.append(z)
    print('bookshelf top z', round(z, 4))
    back = [(x0 + TH - 0.004, y1 - BACK_T, KICK, x1 - TH + 0.004, y1 - 0.0005, z - 0.001)]
    frame = boards_object('obj_bookshelf_frame', boards, M['oak'], M['back'], back)
    acc = Acc(); own = []
    inner = (x0 + TH, x1 - TH)
    back_y = y1 - BACK_T
    for i in range(5):
        fz = floors[i]; ceil = fz + COMP[i]
        lay_run(BOOKSHELF[i + 1], acc, inner[0], inner[1], fz, y0 + 0.003, ceil, f'bookshelf shelf {i + 1} (from bottom)', own, back_y)
    lay_run(BOOKSHELF['top'], acc, inner[0], inner[1], H_, y0, None, 'bookshelf top', None, back_y)
    books = acc.to_object('obj_bookshelf_books', M['shelf'])
    objs = [frame, books]
    for k, (bid, a2, loc) in enumerate(own):
        o = a2.to_object(f'obj_bookshelf_ownbook_{bid[-1]}', M['shelf'])
        o.location = loc; objs.append(o)
    return objs

def build_wall(M, elems, name, where, g):
    global META; META = METAS[g]
    Wd, Dd, Tk = 0.60, 0.22, 0.028
    boards = []; oak_board(boards, -Wd / 2, -Dd, 0, Wd / 2, 0, Tk, bevel=1.5 * MM, seed=name)
    frame = boards_object(f'obj_{name}_board', boards, M['oak'])
    acc = Acc(); med = []
    lay_run(elems, acc, -Wd / 2 + 0.006, Wd / 2 - 0.006, Tk, -Dd, None, where, None, -0.002, med)
    objs = [frame]
    if acc.v: objs.append(acc.to_object(f'obj_{name}_books', M[g]))
    for (cx, z) in med:  # finisher medal: ribbon lying over the board, over the front edge, medal hanging below
        objs.append(medal(M, cx, -Dd, Tk, name, g))
    for (wh, cx, z, w) in [s for s in SPOTS if s[0] == where]:
        e = bpy.data.objects.new(f'spot_plant_{name}', None); e.location = (cx, -Dd / 2, Tk); e.empty_display_size = 0.05
        e['note'] = f'free spot for a small plant, max footprint {int(w * 1000)} x 150 mm'; bpy.context.scene.collection.objects.link(e); objs.append(e)
    return objs

def medal(M, cx, y_edge, ztop, name, g):
    acc = Acc(); s = swatch_uv('#2f6db3'); s2 = swatch_uv('#f4f1ea')
    wR = 0.022; path = [(y_edge + 0.05, ztop + 0.0004), (y_edge + 0.002, ztop + 0.0004)]
    for k in range(1, 6):
        a = math.pi / 2 * k / 5; path.append((y_edge - 0.002 * math.sin(a) + 0.002 - 0.002, ztop + 0.0004 - 0.002 * (1 - math.cos(a)) - 0.0))
    path += [(y_edge - 0.0025, ztop - 0.03), (y_edge - 0.004, ztop - 0.07), (y_edge - 0.006, ztop - 0.092)]
    V = []; F = []; U = []; MI = []
    for (y, z) in path: V += [(cx - wR / 2, y, z), (cx + wR / 2, y, z)]
    for i in range(len(path) - 1):
        a = 2 * i
        F.append([a, a + 1, a + 3, a + 2]); U.append([s] * 4); MI.append(0)
    # white centre stripe as a slightly raised strip
    o = len(V)
    for (y, z) in path: V += [(cx - 0.003, y - 0.0003, z + 0.0002), (cx + 0.003, y - 0.0003, z + 0.0002)]
    for i in range(len(path) - 1):
        a = o + 2 * i; F.append([a, a + 1, a + 3, a + 2]); U.append([s2] * 4); MI.append(0)
    acc.add(V, F, U, MI)
    ob = acc.to_object(f'obj_{name}_medal_ribbon', [M[g][0]])
    # disc
    bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.031, depth=0.0035, location=(cx, y_edge - 0.008, ztop - 0.092 - 0.031), rotation=(math.pi / 2 - 0.06, 0, 0))
    d = bpy.context.active_object; d.name = f'obj_{name}_medal'; d.data.name = f'obj_{name}_medal'
    bev = d.modifiers.new('b', 'BEVEL'); bev.width = 0.0008; bev.segments = 2
    d.data.materials.append(M['gold']); bpy.ops.object.shade_smooth()
    bpy.ops.object.modifier_apply(modifier='b')
    d.data.set_sharp_from_angle(angle=math.radians(30))
    return [ob, d]

def build_desk(M):
    global META; META = METAS['desk']
    acc = Acc(); z = 0.0
    for k, bid in enumerate(DESK):
        b = BY_ID[bid]; T, H, D = b['T'] * MM, b['H'] * MM, b['D'] * MM
        yaw = [0.0, 0.06, -0.05, 0.11][k]
        jx = [0, 0.006, -0.008, 0.01][k]
        # centre each book's footprint on the origin before rotating
        M4 = Matrix.Translation((jx, 0, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Translation((H / 2, -D / 2, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')
        book_geo(b, acc, M4)
        MANIFEST.append(('desk stack', f'#{k + 1} from bottom', bid))
        z += T + 0.0003
    return [acc.to_object('obj_desk_books', M['desk'])]

def flatten(objs):
    out = []
    for o in objs: out += flatten(o) if isinstance(o, list) else [o]
    return out

def main():
    clear(); M = materials()
    res = {}
    shelf = flatten(build_bookshelf(M)); res['bookshelf_modern.glb'] = shelf
    wa = flatten(build_wall(M, WALL_A, 'wallshelf_a', 'wall shelf A (back wall, above the desk)', 'walla'))
    for o in wa: o.location.x += 2.0  # keep them apart while building; reset before export
    wb = flatten(build_wall(M, WALL_B, 'wallshelf_b', 'wall shelf B (right wall, above the bike)', 'wallb'))
    for o in wb: o.location.x += 3.0
    dk = flatten(build_desk(M))
    for o in dk: o.location.x += 4.0
    for (name, objs, dx) in (('bookshelf_modern.glb', shelf, 0), ('wall_shelf_a_books.glb', wa, 2.0), ('wall_shelf_b_books.glb', wb, 3.0), ('desk_book_stack.glb', dk, 4.0)):
        for o in objs: o.location.x -= dx
        export(os.path.join(OUT, name), objs)
        print(f'{name}: {tri_count(objs)} tris, {os.path.getsize(os.path.join(OUT, name)) / 1e6:.2f} MB')
        for o in objs: o.location.x += dx
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'books.blend'))
    json.dump(MANIFEST, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=0)
    json.dump(SPOTS, open(os.path.join(OUT, 'spots.json'), 'w'))

if __name__ == '__main__':
    main()
