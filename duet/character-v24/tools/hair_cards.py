# Build short-hair strand cards over the painted hair area of the head (offline), write a compact binary for the viewer.
import json, struct, sys, numpy as np
from PIL import Image, ImageFilter
rng = np.random.default_rng(7)
GLB, STRAND, HEADC, OUT = sys.argv[1:5]
N_CARDS = int(sys.argv[5]) if len(sys.argv) > 5 else 4200
d = open(GLB, 'rb').read(); l = struct.unpack('<I', d[12:16])[0]; j = json.loads(d[20:20 + l]); off = 20 + l
bl = struct.unpack('<I', d[off:off + 4])[0]; B = d[off + 8:off + 8 + bl]
def acc(i):
    a = j['accessors'][i]; bv = j['bufferViews'][a['bufferView']]; n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
    o = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
    x = np.frombuffer(B, dtype=dt, count=a['count'] * n, offset=o)
    return x.reshape(a['count'], n) if n > 1 else x
prim = [p for p in j['meshes'][0]['primitives'] if j['materials'][p['material']]['name'] == 'M_avatar_head'][0]
P = acc(prim['attributes']['POSITION']).astype(np.float64); Nn = acc(prim['attributes']['NORMAL']).astype(np.float64)
UV = acc(prim['attributes']['TEXCOORD_0']).astype(np.float64); I = acc(prim['indices']).reshape(-1, 3)
# hair mask in UV (v down, glTF convention): strand map B (inside hairline) and the painted hair being dark
st = np.asarray(Image.open(STRAND).convert('RGB')).astype(np.float32) / 255
hc = Image.open(HEADC).convert('RGB').resize((st.shape[1], st.shape[0]))
hcs = np.asarray(hc.filter(ImageFilter.GaussianBlur(3))).astype(np.float32) / 255
lin = np.where(hcs <= 0.04045, hcs / 12.92, ((hcs + 0.055) / 1.055) ** 2.4); lum = lin @ np.array([0.3, 0.59, 0.11])
hcol = np.asarray(hc).astype(np.float32) / 255
H, W = lum.shape
def samp(img, uv):
    x = np.clip((uv[:, 0] * W).astype(int), 0, W - 1); y = np.clip((uv[:, 1] * H).astype(int), 0, H - 1); return img[y, x]
mask = np.clip((st[..., 2] - 0.35) / 0.4, 0, 1) * np.clip((0.12 - lum) / 0.07, 0, 1)
# area-weighted sampling of roots on triangles weighted by mask
a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
cuv = (UV[I[:, 0]] + UV[I[:, 1]] + UV[I[:, 2]]) / 3
w = area * samp(mask, cuv); w /= w.sum()
tri = rng.choice(len(I), size=N_CARDS * 2, p=w)
r1, r2 = rng.random(len(tri)), rng.random(len(tri)); s = np.sqrt(r1)
bw = np.stack([1 - s, s * (1 - r2), s * r2], 1)
pos = (P[I[tri]] * bw[:, :, None]).sum(1); nor = (Nn[I[tri]] * bw[:, :, None]).sum(1); nor /= np.linalg.norm(nor, axis=1, keepdims=True)
uv = (UV[I[tri]] * bw[:, :, None]).sum(1)
mv = samp(mask, uv); keep = (rng.random(len(mv)) < mv) & (mv > 0.65)
pos, nor, uv = pos[keep][:N_CARDS], nor[keep][:N_CARDS], uv[keep][:N_CARDS]
n = len(pos)
crown = np.array([0.1598, 1.3856, 0.2996])
top = P[:, 1].max(); print('cards', n, 'head top y', top)
# growth direction: away from the crown, pulled down; tangent to the scalp
g = pos - crown; g /= np.linalg.norm(g, axis=1, keepdims=True); g = g + np.array([0, -0.55, 0])
g -= nor * (g * nor).sum(1, keepdims=True); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
# front hairline (the strand map's B falls off toward the face): sweep those strands up and back, keep them short
bv = samp(st[..., 2], uv); fr = np.clip((0.95 - bv) / 0.5, 0, 1)
g = g + np.array([0, 1.0, 0]) * (fr * 1.6)[:, None]
g -= nor * (g * nor).sum(1, keepdims=True); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
# face direction from the head itself: centre of the face (UV around the nose bridge) vs the head's centre
fc = P[np.argmin(np.linalg.norm(UV - np.array([0.5, 0.33]), axis=1))]; hcen = P.mean(0); fdir = fc - hcen; fdir[1] = 0; fdir /= np.linalg.norm(fdir)
rel = pos - hcen; rel[:, 1] = 0; rel /= np.linalg.norm(rel, axis=1, keepdims=True) + 1e-9
front = np.clip(((rel * fdir).sum(1) - 0.1) / 0.6, 0, 1)
# front of the head: strands lie back, flatter and shorter, so no spikes stand up over the forehead
g = g - fdir * (front * 1.4)[:, None]
g -= nor * (g * nor).sum(1, keepdims=True); g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
# no cards along the front hairline or right at the edge: the shells and painted hair finish those cleanly
ok = (fr < 0.2) & (samp(mask, uv) > 0.75)
pos, nor, uv, g, fr, front = pos[ok], nor[ok], uv[ok], g[ok], fr[ok], front[ok]; n = len(pos); print('cards after edge trim', n)
# random swirl
ang = rng.normal(0, 0.45, n); side = np.cross(nor, g); g = g * np.cos(ang)[:, None] + side * np.sin(ang)[:, None]
# v24c clumps: strands gather into small tufts that share a tip, like real short hair
K = max(1, n // 7); seeds = rng.choice(n, K, replace=False)
from scipy.spatial import cKDTree
lab = cKDTree(pos[seeds]).query(pos)[1]
tipc = pos[seeds] + g[seeds] * 0.03
pull = tipc[lab] - pos; pull -= nor * (pull * nor).sum(1, keepdims=True); pull /= np.linalg.norm(pull, axis=1, keepdims=True) + 1e-9
g = g * 0.55 + pull * 0.45; g /= np.linalg.norm(g, axis=1, keepdims=True) + 1e-9
side = np.cross(nor, g); side /= np.linalg.norm(side, axis=1, keepdims=True)
# length: longer on top, short back and sides (height above the ear line)
hgt = np.clip((pos[:, 1] - (top - 0.13)) / 0.11, 0, 1)
L = (0.016 + 0.028 * hgt ** 1.3) * rng.uniform(0.75, 1.15, n) * (1 - 0.55 * fr) * (1 - 0.45 * front) * np.clip((samp(mask, uv) - 0.6) / 0.4, 0.25, 1) ** 1.5
Wd = (0.0042 + 0.0028 * hgt) * rng.uniform(0.8, 1.2, n)
LIFT = (0.0020 + 0.0032 * hgt) * (1 - 0.6 * fr) * (1 - 0.65 * front)     # how far the tip stands off the scalp (volume)
# v24c wisps: a few hundred thin, longer strands that stand a little further off the head on top and near
# the edges, so the outline breaks up a few millimetres instead of reading as a smooth helmet
mv2 = samp(mask, uv)
wt = np.where((hgt > 0.45) & (front < 0.5))[0]; we = np.where(mv2 < 0.9)[0]
pick = np.array([], dtype=int)  # wisps tried and dropped: at room distance they read as floating specks
def ext(a, b): return np.concatenate([a, b], 0)
ang2 = rng.normal(0, 0.35, len(pick)) if len(pick) else np.zeros(0); g2 = g[pick] * np.cos(ang2)[:, None] + side[pick] * np.sin(ang2)[:, None]
side2 = np.cross(nor[pick], g2); side2 /= np.linalg.norm(side2, axis=1, keepdims=True)
pos, nor, uv, hgt = ext(pos, pos[pick]), ext(nor, nor[pick]), ext(uv, uv[pick]), ext(hgt, hgt[pick])
g, side = ext(g, g2), ext(side, side2)
L = ext(L, L[pick] * rng.uniform(1.0, 1.35, len(pick))); Wd = ext(Wd, Wd[pick] * 0.45); LIFT = ext(LIFT, LIFT[pick] * 2.4 + 0.002)
n = len(pos); print('cards with wisps', n)
SEG = 5
verts, norms, uvs, cols, idx = [], [], [], [], []
root_col = samp(hcol, uv)
# hair colour: painted hair, a touch lifted, per-card tone variation
# one hair colour (the median of the painted hair) with a little per-card variation, never the skin at the hairline
sel = hcol[mask > 0.85]; med = np.median(sel, axis=0); print('hair median', (med * 255).round())
rc = np.clip(root_col, 0, 1); dark = (rc @ np.array([0.3, 0.59, 0.11])) < (med @ np.array([0.3, 0.59, 0.11])) * 1.25
base = np.tile(np.array([94, 66, 48]) / 255.0, (n, 1))  # v24c: one natural mid-dark brown, matched to the shells
tone = rng.uniform(0.85, 1.12, n)[:, None]
for k in range(n):
    p0, nn, gg, sd = pos[k] - nor[k] * 0.0012, nor[k], g[k], side[k]
    col0 = np.clip(base[k] * tone[k], 0, 1)
    u0 = rng.integers(0, 4) / 4.0  # which strand column of the atlas
    vstart = len(verts)
    for sgi in range(SEG + 1):
        t = sgi / SEG
        # arc: leave the scalp, then lie along the head and droop
        p = p0 + gg * L[k] * t + nn * (LIFT[k] * np.sin(min(1, t * 1.3) * np.pi / 2) - 0.0012 * t * t) + np.array([0, -1, 0]) * 0.004 * hgt[k] * t * t
        wdt = Wd[k] * (1.0 - 0.55 * t)
        for sgn in (-1, 1):
            verts.append(p + sd * wdt * sgn / 2); norms.append(nn)
            uvs.append([u0 + (0.25 if sgn > 0 else 0.0), t])
            tip = 0.92 + 0.2 * t
            cols.append(np.clip(col0 * tip * np.array([1.0 + 0.06 * t, 1.0, 1.0 - 0.05 * t]), 0, 1))
    for sgi in range(SEG):
        a0 = vstart + 2 * sgi; idx += [a0, a0 + 2, a0 + 1, a0 + 1, a0 + 2, a0 + 3]
V = np.array(verts, np.float32); Nm = np.array(norms, np.float32); U = np.array(uvs, np.float32); C = (np.clip(np.array(cols), 0, 1) ** 2.2 * 255).round().astype(np.uint8); X = np.array(idx, np.uint32)
hdr = json.dumps({'v': len(V), 'i': len(X)}).encode(); hdr += b' ' * (64 - len(hdr))
with open(OUT, 'wb') as f:
    f.write(hdr); f.write(V.tobytes()); f.write(Nm.tobytes()); f.write(U.tobytes()); f.write(np.pad(C, ((0, 0), (0, 1)), constant_values=255).tobytes()); f.write(X.tobytes())
print('verts', len(V), 'tris', len(X) // 3, 'bytes', 64 + V.nbytes + Nm.nbytes + U.nbytes + len(V) * 4 + X.nbytes)
