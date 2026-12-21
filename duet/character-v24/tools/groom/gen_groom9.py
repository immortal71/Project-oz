# Short-hair card groom grown from the head surface (offline). Writes polish_hair/groom.bin.txt (base64).
# Layout: header (64 B JSON) | per card: rows*{pos int16x3, nrm int8x3, col u8x3} | per card: width u8, twist i8, variant u8, pad
import sys, json, base64, numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from scipy.spatial import cKDTree
from headdata import load
A = dict(a.split('=') for a in sys.argv[1:])
f = lambda k, d: float(A.get(k, d))
rng = np.random.default_rng(int(f('seed', 5)))
OUT = A.get('out', '../../room-details/viewer/assets/polish_hair/groom.bin.txt')
P, N, UV, I = load()
# ---------------- hair mask on the head UVs (v down) from the painted hair
S = 1024
im = np.asarray(Image.open('./data').convert('RGB').resize((S, S), Image.LANCZOS)).astype(np.float32)
lum = 0.299 * im[..., 0] + 0.587 * im[..., 1] + 0.114 * im[..., 2]
gy, gx = np.mgrid[0:S, 0:S]; gu = (gx + 0.5) / S; gv = (gy + 0.5) / S
m = np.clip((118 - lum) / 40, 0, 1); m[lum < 6] = 0; m[gv > 0.52] = 0
face = ((gu > 0.36) & (gu < 0.64) & (gv > 0.175)) | ((gu > 0.30) & (gu < 0.70) & (gv > 0.33))
m[face] = 0
for cu in (0.258, 0.742):
    m[((gu - cu) / 0.052) ** 2 + ((gv - 0.368) / 0.075) ** 2 < 1] = 0
m = ndimage.grey_closing(m, size=(11, 11)); m = ndimage.grey_opening(m, size=(5, 5))
m[face] = 0
for cu in (0.258, 0.742):
    m[((gu - cu) / 0.052) ** 2 + ((gv - 0.368) / 0.075) ** 2 < 1] = 0
# r8: nape: narrow painted locks hanging below the hairline (one made a dark tail at the nape centre) are cut with a
# horizontal opening (rolled so the back seam is in the middle); the broad irregular shape of the hairline stays
nape = (np.abs(gu - 0.5) > f('nu', 0.26)) & (gv > 0.30)
mr = np.roll(m, S // 2, 1); op = np.roll(ndimage.grey_opening(mr, size=(1, int(f('nopen', 29)))), -(S // 2), 1)
m = np.where(nape, op, m)
m = ndimage.gaussian_filter(m, 2.0, mode=('nearest', 'wrap'))
np.save('mask.npy', m); Image.fromarray((m * 255).astype(np.uint8)).save('mask.png')
def samp(img, uv):
    x = np.clip((uv[:, 0] * S).astype(int), 0, S - 1); y = np.clip((uv[:, 1] * S).astype(int), 0, S - 1); return img[y, x]
# ---------------- dense surface samples (for projection and hairline distance)
a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]
area = 0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1)
def sample_tris(n, w):
    w = w / w.sum(); tri = rng.choice(len(I), size=n, p=w)
    r1, r2 = rng.random(n), rng.random(n); s = np.sqrt(r1); bw = np.stack([1 - s, s * (1 - r2), s * r2], 1)
    pos = (P[I[tri]] * bw[:, :, None]).sum(1); nor = (N[I[tri]] * bw[:, :, None]).sum(1); nor /= np.linalg.norm(nor, axis=1, keepdims=True)
    uv = (UV[I[tri]] * bw[:, :, None]).sum(1); return pos, nor, uv
cuv = UV[I].mean(1)
upper = (cuv[:, 1] < 0.62).astype(float)   # head UV island only (not eyes/mouth bits)
DP, DN, DUV = sample_tris(400000, area * upper)
DM = samp(m, DUV)
tree = cKDTree(DP)
edge = DP[(DM > 0.35) & (DM < 0.65)]; etree = cKDTree(edge)
def project(p):
    d, i = tree.query(p, k=6); w = 1 / (d + 1e-5); w /= w.sum(1, keepdims=True)
    q = (DP[i] * w[..., None]).sum(1); n = (DN[i] * w[..., None]).sum(1); n /= np.linalg.norm(n, axis=1, keepdims=True)
    return q, n
# ---------------- frame: face direction, crown
hc = P[UV[:, 1] < 0.45].mean(0)
fcp = P[np.argmin(np.linalg.norm(UV - np.array([0.5, 0.33]), axis=1))]
fdir = fcp - hc; fdir[1] = 0; fdir /= np.linalg.norm(fdir)
up = np.array([0, 1.0, 0]); rgt = np.cross(up, fdir)
top = P[:, 1].max()
crown0 = np.array([0.1598 + f('cx', 0), 1.3856 + f('cy', 0), 0.2996 + f('cz', 0)])
crown, crownN = project(crown0[None]); crown = crown[0]; crownN = crownN[0]
print('crown', crown, 'fdir', fdir, 'top', top)
# ---------------- roots
NC = int(f('n', 9000))
RP, RN, RUV = sample_tris(NC * 4, area * upper * samp(m, cuv) ** 1.0)
# r8: a sparse scatter of extra roots in a band just below the nape hairline (density fading to nothing ~8 mm down),
# so the nape ends in single short hairs over the skin instead of a hard edge under the mass
NB = int(f('nbn', 0))
if NB > 0:
    dout_img = ndimage.distance_transform_edt(m < 0.5) * (0.5 / S)
    bandimg = ((np.abs(gu - 0.5) > f('nu', 0.26)) & (gv > 0.30) & (m < 0.5)) * np.clip(1 - dout_img / f('nbel', 0.008), 0, 1) ** f('nbp', 1.5)
    bp, bn_, buv = sample_tris(NB, area * upper * samp(bandimg, cuv) + 1e-12)
    RP = np.concatenate([RP, bp]); RN = np.concatenate([RN, bn_]); RUV = np.concatenate([RUV, buv]); NBX = len(bp)
else:
    NBX = 0
RM = samp(m, RUV)
dist_edge = etree.query(RP)[0] * np.where(RM >= 0.5, 1, -1)   # metres inside the hairline
hgt = np.clip((RP[:, 1] - (top - 0.15)) / 0.13, 0, 1)            # 0 at ear level, 1 at the top
rel = RP - hc; rel[:, 1] = 0; rel /= np.linalg.norm(rel, axis=1, keepdims=True) + 1e-9
front = np.clip(((rel * fdir).sum(1) - 0.15) / 0.6, 0, 1)        # front of the head (forehead side)
back = np.clip((-(rel * fdir).sum(1) - 0.2) / 0.6, 0, 1)
# feathered density: full well inside, thinning over the last ~12 mm to the hairline (random acceptance)
FE = f('feather', 0.012) + f('fenape', 0.014) * back * (1 - hgt)
# r9: sides and temples (above/behind the ear, front temple, sideburn): a wider fade so the skin shows through at the
# last ~1 cm instead of a hard helmet edge
sidez = np.clip(1 - hgt / f('fsh', 0.55), 0, 1) * (1 - back) 
FE = FE + f('fside', 0.0) * sidez
dens = np.clip((dist_edge + 0.002) / FE, 0, 1) ** f('fepow', 1.3)
keep = rng.random(len(RP)) < np.clip(dens * 0.98 + 0.02 * (dist_edge > -0.001), 0, 1)
keep &= dist_edge > -0.0015
idx = np.where(keep[:len(keep) - NBX])[0]; rng.shuffle(idx); idx = idx[:NC]
if NBX: idx = np.concatenate([idx, np.arange(len(keep) - NBX, len(keep))]); print('nape band roots', NBX)
RP, RN, RUV, dist_edge, hgt, front, back, sidez = RP[idx], RN[idx], RUV[idx], dist_edge[idx], hgt[idx], front[idx], back[idx], sidez[idx]
n = len(RP); print('roots', n)
# ---------------- growth direction field
def tang(v, nn):
    v = v - nn * (v * nn).sum(1, keepdims=True); return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
def field(p, nn):
    r = tang(p - crown, nn)
    dc = np.linalg.norm(p - crown, axis=1)
    sw = np.cross(nn, r)
    w = f('swirl', 1.3) * np.exp(-dc / f('swr', 0.028))
    g = r + sw * w[:, None]
    hg = np.clip((p[:, 1] - (top - 0.15)) / 0.13, 0, 1)
    g = tang(g, nn) + tang(np.tile(-up, (len(p), 1)), nn) * (f('grav', 0.55) * (1 - hg) ** 1.2)[:, None]
    # front top: comb forward and a little to one side (soft side sweep), never spiking up
    rl = p - hc; rl[:, 1] = 0; rl /= np.linalg.norm(rl, axis=1, keepdims=True) + 1e-9
    fr = np.clip(((rl * fdir).sum(1) - 0.0) / 0.7, 0, 1) * hg
    g = tang(g, nn) + (tang(np.tile(fdir * 0.8 + rgt * f('sweep', 0.35), (len(p), 1)), nn) * (fr * 1.2)[:, None])
    # forehead-facing band: brushed up and back with a slight side sweep, so nothing overhangs the forehead
    fb = np.clip(((rl * fdir).sum(1) - f('fb0', 0.5)) / 0.3, 0, 1) * np.clip((p[:, 1] - (top - 0.09)) / 0.03, 0, 1)
    g = tang(g, nn) * (1 - fb[:, None]) + tang(np.tile(up + rgt * f('sweep', 0.35) * 0.8, (len(p), 1)), nn) * (fb * 1.6)[:, None]
    # low-frequency wander so the flow is not mechanical
    q = p * 70
    wan = np.stack([np.sin(q[:, 1] * 1.3 + q[:, 2] * 0.7), np.sin(q[:, 2] * 1.1 + q[:, 0] * 0.9 + 1), np.sin(q[:, 0] * 1.2 + q[:, 1] * 0.8 + 2)], 1)
    g = tang(g, nn) + tang(wan, nn) * f('wander', 0.22)
    return tang(g, nn)
G = field(RP, RN)
# clumps: neighbours share a direction and converge a little at the tips
from scipy.cluster.vq import kmeans2
K = int(n / f('clumpsize', 9))
# clumps elongated along the growth direction (positions squashed along the local flow before clustering)
KP = RP - G * (RP * G).sum(1, keepdims=True) * f('celong', 0.0)
cent, lab = kmeans2(KP, KP[rng.choice(n, K, replace=False)], minit='matrix', iter=6, seed=3)
cG = np.zeros((K, 3)); np.add.at(cG, lab, G); cG = cG[lab]
G = tang(G * (1 - f('clumpdir', 0.5)) + cG * f('clumpdir', 0.5), RN)
ang = rng.normal(0, f('jit', 0.18), n); sd = np.cross(RN, G); G = tang(G * np.cos(ang)[:, None] + sd * np.sin(ang)[:, None], RN)
clumpTone = rng.uniform(f('ct0', 0.82), f('ct1', 1.16), K)
# soft spatial smoothing of clump tones so neighbouring clumps differ but not as salt and pepper
ctree = cKDTree(cent); _, nb = ctree.query(cent, k=6)
clumpTone = clumpTone * (1 - f('csm', 0.0)) + clumpTone[nb].mean(1) * f('csm', 0.0)
clumpTone = 1 + (clumpTone - clumpTone.mean()) * f('cgain', 1.0)
clumpTone = clumpTone[lab]
# r7: broad low-frequency locks along the growth flow (a few cm long, ~1.5 cm wide): each lock shares a direction,
# has its own value (about +-8%) and darkens a little toward its borders, so the comb lines from the crown read far away
MK = int(f('mK', 0))
macroTone = np.ones(n); macroEdge = np.zeros(n); mtiltA = np.zeros(n); mside = np.zeros((n, 3))
if MK > 0:
    MP = RP - G * (RP * G).sum(1, keepdims=True) * f('mel', 0.85)
    mcent, mlab = kmeans2(MP, MP[rng.choice(n, MK, replace=False)], minit='matrix', iter=10, seed=11)
    mG = np.zeros((MK, 3)); np.add.at(mG, mlab, G); mG = mG[mlab]
    G = tang(G * (1 - f('mdir', 0.3)) + mG * f('mdir', 0.3), RN)
    mt = rng.uniform(-1, 1, MK)
    _, mnb = cKDTree(mcent).query(mcent, k=2)
    mt = mt - 0.35 * mt[mnb[:, 1]]          # neighbours tend to differ
    mt = mt / (np.abs(mt).max() + 1e-9)
    macroTone = 1 + f('mgain', 0.08) * mt[mlab]
    dd, ii = cKDTree(mcent).query(MP, k=2)
    rr = dd[:, 0] / (dd[:, 0] + dd[:, 1] + 1e-9)      # 0 at the lock centre, 0.5 at its border
    macroEdge = np.clip(rr * 2, 0, 1) ** 2
    macroTone *= 1 - f('medge', 0.05) * macroEdge
    # lock cross-section: the side of each lock leaning toward the light shades lighter (rounded bundles), plus a small
    # random tilt per lock; applied to the card normals after growing
    mside = np.cross(RN, G); mside /= np.linalg.norm(mside, axis=1, keepdims=True) + 1e-9
    lat = ((MP - mcent[mlab]) * mside).sum(1)
    lsd = np.zeros(MK); np.add.at(lsd, mlab, lat ** 2); cnt = np.bincount(mlab, minlength=MK); lsd = np.sqrt(lsd / np.maximum(cnt, 1))
    lat = np.clip(lat / (1.7 * lsd[mlab] + 1e-6), -1, 1)
    mtiltA = f('mround', 0.0) * lat + f('mtilt', 0.0) * rng.uniform(-1, 1, MK)[mlab]
    mtiltA *= np.clip((np.linalg.norm(RP - crown, axis=1) - 0.012) / f('mcr', 0.03), 0, 1)   # calm at the whorl (flow turns fast there)
# ---------------- layers: 0 inner flat dense, 1 mid, 2 outer lifted wisps
lay = np.where(rng.random(n) < f('l0', 0.42), 0, np.where(rng.random(n) < f('l2frac', 0.22) * np.clip(dist_edge / 0.02, 0.15, 1), 2, 1))
l3 = rng.random(n) < f('l3', 0.12) * np.clip(dist_edge / 0.015, 0.1, 1)
lay = np.where(l3, 3, lay)
lay = np.where((lay == 0) & (dist_edge < f('l0edge', 0.012)), 1, lay)
# r7 layer 4: sparse thin wisps standing a little proud of the mass at the crown, top and above the ears, so the outline is
# not a clean helmet curve (rooted in the scalp, tapered, hair coloured)
l4zone = np.clip((hgt - f('l4h', 0.25)) / 0.25, 0, 1) * np.clip((dist_edge - 0.008) / 0.012, 0, 1) * (1 - 0.8 * front * hgt)
lay = np.where(rng.random(n) < f('l4', 0.0) * l4zone, 4, lay)
a3 = rng.normal(0, f('nang', 0.0), n) * back * (1 - hgt) * np.clip(1 - dist_edge / f('nangd', 0.02), 0, 1) + rng.normal(0, 0.35, n) * (lay == 3) + rng.normal(0, f('a4', 0.4), n) * (lay == 4); sd3 = np.cross(RN, G); G = tang(G * np.cos(a3)[:, None] + sd3 * np.sin(a3)[:, None], RN)
LFE = f('lenfe', 0.02) + f('lenape', 0.0) * back * (1 - hgt)
edgeF = np.clip(dist_edge / LFE, 0, 1)               # 0 at the hairline, 1 deep inside
Lbase = f('Lside', 0.017) + (f('Ltop', 0.042) - f('Lside', 0.017)) * hgt ** 1.4
Lbase *= 1 - 0.25 * front * (1 - hgt)                              # short at temples
Lbase *= 1 - f('lback', 0.0) * (1 - hgt) * (1 - 0.5 * front)       # shorter back and sides
midback = back * np.clip(1 - np.abs(hgt - f('mbc', 0.5)) / f('mbw', 0.3), 0, 1) ** f('mbp', 1.0)   # mid-back zone: shorter, more upright tips
Lbase *= 1 - f('mbL', 0.0) * midback
nedge = back * (1 - hgt)   # nape and lower back
L = Lbase * (0.35 + f('nlen', 0.0) * nedge * (1 - edgeF) + 0.65 * edgeF ** 0.8) * rng.uniform(f('lj0', 0.65), f('lj1', 1.3), n) * np.where(lay == 0, 0.85, np.where(lay == 2, 1.1, np.where(lay == 3, f('L3', 0.75), np.where(lay == 4, f('L4', 1.0), 1.0))))
# r8: at the nape edge the cards vary more in length (some stop well short, a few hang a little longer), so the tips do
# not end on one horizontal line
nfe = nedge * (1 - edgeF) ** f('nfp', 1.0)
L *= 1 + nfe * (rng.uniform(f('nl0', -0.55), f('nl1', 0.35), n))
# r9: sides/temples: staggered, mostly shorter cards in the fade zone (tips do not all stop on one line at the hairline)
sfe = sidez * np.clip(1 - dist_edge / f('sfz', 0.012), 0, 1)
L *= 1 + sfe * rng.uniform(f('sl0', 0.0), f('sl1', 0.0), n)
L = np.maximum(L, 0.004)
Wd = np.where(lay == 0, f('w0', 0.0065), np.where(lay == 1, f('w1', 0.0050), np.where(lay == 2, f('w2', 0.0032), np.where(lay == 4, f('w4', 0.0016), f('w3', 0.0022))))) * rng.uniform(0.8, 1.2, n) * (0.25 - f('nthin', 0.0) * nedge - f('sthin', 0.0) * sidez + (0.75 + f('nthin', 0.0) * nedge + f('sthin', 0.0) * sidez) * edgeF)
H0 = np.where(lay == 0, 0.0004, np.where(lay == 1, 0.0012, np.where(lay == 2, 0.0020, np.where(lay == 4, f('h4r', 0.0025), 0.0018))))                 # root height
H1 = np.where(lay == 0, 0.0012, np.where(lay == 1, 0.0028, np.where(lay == 2, 0.0045, np.where(lay == 4, f('h4', 0.008), f('h3', 0.0065))))) * (f('hlo', 0.35) + (1.45 - f('hlo', 0.35)) * hgt) * (0.15 + 0.85 * edgeF)  # tip height
H1 *= rng.uniform(0.7, 1.3, n)
H1 *= 1 + f('mbH', 0.0) * midback
H1 *= 1 - f('crownlow', 0.0) * hgt ** 1.5   # flatter, less puffy top
# front hairline: no visor. Cards within ~2 cm of the forehead edge lie close along the forehead curve
fe = front * np.clip(1 - dist_edge / f('visd', 0.02), 0, 1)
H1 *= 1 - f('visH', 0.0) * fe; L *= 1 - f('visL', 0.0) * fe
twist = np.where(lay == 0, rng.normal(0, 0.15, n), np.where(lay == 1, rng.normal(0, 0.35, n), np.where(lay == 2, rng.normal(0, 0.6, n), np.where(lay == 4, rng.normal(0, f('tw4', 1.0), n), rng.normal(0, 0.9, n)))))
var = rng.integers(0, 6, n)
var = np.where(rng.random(n) < np.clip(1 - edgeF / (f('sparseF', 0.0001) + f('nsp', 0.0) * nedge + f('ssp', 0.0) * sidez), 0, 1), rng.integers(6, 8, n), var)   # r8: wider sparse zone at the nape
var = np.where(lay == 4, np.where(rng.random(n) < f('v4s', 0.5), rng.integers(6, 8, n), rng.integers(0, 6, n)), var)
# ---------------- grow each card along the surface at a height profile
ROWS = int(f('rows', 5))
pts = np.zeros((n, ROWS, 3)); nrm = np.zeros((n, ROWS, 3))
cur = RP.copy(); g = G.copy(); nn = RN.copy()
for r in range(ROWS):
    t = r / (ROWS - 1)
    if r > 0:
        step = L / (ROWS - 1)
        cur = cur + g * step[:, None]
        q, nq = project(cur)
        # keep the comb direction, re-tangent to the new surface point, bend a little toward the local field
        gf = field(q, nq)
        g = tang(g * 0.8 + gf * 0.2, nq); cur, nn = q, nq
    h = H0 + (H1 - H0) * np.sin(min(1.0, t * 1.15) * np.pi / 2) - 0.0003 * t * t
    pts[:, r] = cur + nn * h[:, None]
    nrm[:, r] = nn
# droop: tips sag with gravity slightly on the longer top hair
pts[:, :, 1] -= (np.linspace(0, 1, ROWS) ** 2)[None, :] * (0.0025 * hgt * L / 0.04)[:, None]
# normals: scalp normal blended toward the head's sphere normal for a soft, massy shading
sph = pts - hc; sph /= np.linalg.norm(sph, axis=2, keepdims=True)
nrm = nrm * (1 - f('sph', 0.35)) + sph * f('sph', 0.35); nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
nrm = nrm + mside[:, None, :] * mtiltA[:, None, None]; nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
# ---------------- colour (sRGB 0-1): dark roots, mid shaft, slightly warmer tips; per-clump/card tone
root = np.array([float(x) for x in A.get('root', '0.11,0.075,0.055').split(',')])
mid = np.array([float(x) for x in A.get('mid', '0.21,0.145,0.10').split(',')])
tip = np.array([float(x) for x in A.get('tip', '0.27,0.19,0.13').split(',')])
tt = np.linspace(0, 1, ROWS)[None, :, None]
col = np.where(tt < 0.4, root + (mid - root) * (tt / 0.4), mid + (tip - mid) * ((tt - 0.4) / 0.6))
layAO = np.where(lay == 0, f('ao0', 0.70), np.where(lay == 1, f('ao1', 0.9), np.where(lay == 2, 1.0, np.where(lay == 4, f('ao4', 1.0), f('ao3', 1.05)))))
tone = clumpTone * rng.uniform(1 - f('cardvar', 0.07), 1 + f('cardvar', 0.07), n) * layAO
col = np.repeat(col, n, 0); outer = np.where(lay > 0, f('rootlift', 0.55), f('rootlift0', 0.0))[:, None, None] * (1 - tt) ** 2; col = col + (mid[None, None, :] * 0.85 - col) * np.clip(outer, 0, 1); ef = (1 - edgeF) ** 1.5   # near the hairline: lighter roots (fine sparse hair over skin, no dark blobs)
col[:, :2] = col[:, :2] * (1 - ef[:, None, None]) + mid[None, None, :] * ef[:, None, None] * 0.9
col = col * tone[:, None, None]
# r7: lock values baked as a smooth field over the head, sampled at every card vertex (not per card), so overlapping
# cards from neighbouring roots agree and the locks read as broad soft forms instead of adding pixel noise
if MK > 0:
    lv = macroTone * (1 + f('mshade', 0.0) * lat * np.clip(mside[:, 1] * 3, -1, 1))
    lv = 1 + (lv - 1) * np.clip((np.linalg.norm(RP - crown, axis=1) - 0.01) / f('mcr2', 0.035), 0, 1)   # no light patch at the whorl
    rt = cKDTree(RP); VP = pts.reshape(-1, 3)
    dk, ik = rt.query(VP, k=16); wk = np.exp(-(dk / f('msig', 0.004)) ** 2) + 1e-6
    lvv = (lv[ik] * wk).sum(1) / wk.sum(1)
    col = col * lvv.reshape(n, ROWS)[:, :, None]
# r9: crown whorl: soft spiral streaks of value around the whorl (light/dark arms that turn with the flow), so the whorl
# reads from a distance; fades in from 4 mm and out by ~3 cm, and a gentle lift right at the whorl centre
if f('wha', 0.0) > 0 or f('whc', 0.0) > 0:
    VP = pts.reshape(-1, 3); d = VP - crown; d = d - crownN * (d @ crownN)[:, None]
    e1 = np.cross(crownN, fdir); e1 /= np.linalg.norm(e1); e2 = np.cross(crownN, e1)
    rr = np.linalg.norm(d, axis=1); th = np.arctan2(d @ e2, d @ e1)
    ph = th * f('wharm', 5) + f('whtw', 2.5) * np.log(np.maximum(rr, 0.002) / 0.01)
    wv = np.clip((rr - 0.004) / 0.008, 0, 1) * np.clip(1 - (rr - f('whr0', 0.015)) / f('whr1', 0.02), 0, 1)
    wt = 1 + f('wha', 0.0) * np.cos(ph) * wv + f('whc', 0.0) * np.exp(-(rr / f('whcr', 0.01)) ** 2)
    col = col * wt.reshape(n, ROWS)[:, :, None]
# broad soft top light (baked, no specular): upward-facing hair lighter, lower back a little darker
upf = np.clip((sph[:, :, 1] - f('up0', 0.15)) / f('upw', 0.65), 0, 1) ** f('upp', 1.2)
col = col * (1 + f('toplift', 0.0) * upf)[:, :, None]
lowb = (back * (1 - hgt) ** 1.5)[:, None] * np.ones((1, ROWS))
col = col * (1 - f('lowdark', 0.0) * lowb + f('lowlift', 0.0) * lowb ** 0.7)[:, :, None]
# r9: side/temple fade: cards near the side hairline a little lighter and warmer (at a distance, sparse hair over skin)
sz2 = (sidez * np.clip(1 - dist_edge / f('sfz', 0.012), 0, 1) ** f('slp', 1.0))[:, None, None]
col = col * (1 + f('slift', 0.0) * sz2 * np.array([1.0, f('slg', 0.96), f('slb', 0.92)])[None, None, :])
# hanging nape tips: lighter (fine sparse hair over skin reads lighter than the mass)
col = col * (1 + f('nlight', 0.0) * (nedge * (1 - edgeF) ** 1.5)[:, None, None])
nw = f('nwarm', 0.0) * (nedge * (1 - edgeF) ** 1.2)[:, None] * (np.linspace(0, 1, ROWS) ** 1.5)[None, :]
col = col * np.stack([1 + nw, 1 + 0.2 * nw, 1 - 0.6 * nw], 2)
col = np.clip(col, 0, 1)
tq, ti = tree.query(pts[:, -1]); tipM = DM[ti]
bad = (tipM < f('tipm', 0.3)) & ((front > 0.15) | (hgt > 0.35)) & (lay < 3)
bad |= (front > 0.15) & (dist_edge < f('rootin', 0.001))   # no stray cards rooted on the forehead skin
bad |= (tipM < np.where(var >= 6, f('tipms6', f('tipms', 0.0)), f('tipms', 0.0))) & (back < f('backs', 0.35))   # r8: temples and above the ears: no tips on skin (dark specks)   # no stray cards rooted on the forehead skin
bad |= (tipM < f('tipmb', 0.0)) & (back >= f('backs', 0.35)) & (rng.random(n) < f('pdropb', 0.0))   # r8: fewer stray hairs hanging below the nape edge
bad |= (dist_edge < f('ndrop', -1.0)) & (back * (1 - hgt) > 0.3)   # r8: the last mm above the nape edge carry no cards (the scalp tint fades out there)
keepc = ~bad; print('dropped stray tips', int(bad.sum()))
pts, nrm, col, Wd, twist, var, lay = pts[keepc], nrm[keepc], col[keepc], Wd[keepc], twist[keepc], var[keepc], lay[keepc]; n = len(pts)
# ---------------- pack
lo = pts.reshape(-1, 3).min(0); hi = pts.reshape(-1, 3).max(0); sc = (hi - lo) / 65535
qp = np.round((pts - lo) / sc).astype(np.uint16)
qn = np.round(nrm * 127).astype(np.int8)
qc = np.round(col * 255).astype(np.uint8)
order = np.argsort(lay, kind='stable')   # inner layer first (draw order)
rowrec = np.concatenate([qp.view(np.uint8).reshape(n, ROWS, 6), qn.view(np.uint8).reshape(n, ROWS, 3), qc.reshape(n, ROWS, 3)], 2)[order]
card = np.stack([np.clip(np.round(Wd / 0.0001), 1, 255).astype(np.uint8), np.round(np.clip(twist, -1.5, 1.5) * 80).astype(np.int8).view(np.uint8), var.astype(np.uint8), lay.astype(np.uint8)], 1)[order]
hdr = json.dumps({'n': int(n), 'r': ROWS, 'lo': [round(float(x), 6) for x in lo], 'sc': [float('%.6g' % x) for x in sc]}).encode()
assert len(hdr) <= 160; hdr += b' ' * (160 - len(hdr))
blob = hdr + rowrec.tobytes() + card.tobytes()
open(OUT, 'w').write(base64.b64encode(blob).decode())
print('cards', n, 'layers', np.bincount(lay), 'bytes', len(blob), 'b64', len(blob) * 4 // 3)
