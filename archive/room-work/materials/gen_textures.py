"""Procedural material textures for the room (numpy + PIL). Run: python3 gen_textures.py OUTDIR"""
import numpy as np, sys, os
from PIL import Image
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)

def hash2(x, y, seed):
    h = (x.astype(np.int64) * 374761393 + y.astype(np.int64) * 668265263 + seed * 2147483647) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    return ((h ^ (h >> 16)) & 0xffff) / 65535.0

def vnoise(x, y, seed, wrap=None):
    x0 = np.floor(x); y0 = np.floor(y); fx = x - x0; fy = y - y0
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy)
    def h(i, j):
        if wrap: i = i % wrap[0]; j = j % wrap[1]
        return hash2(i, j, seed)
    a, b, c, d = h(x0, y0), h(x0 + 1, y0), h(x0, y0 + 1), h(x0 + 1, y0 + 1)
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy

def fbm(x, y, seed, oct=4, wrap=None):
    s = 0; amp = 0.5; tot = 0; f = 1
    for o in range(oct):
        w = (wrap[0] * f, wrap[1] * f) if wrap else None
        s += amp * vnoise(x * f, y * f, seed + o * 17, w); tot += amp; amp *= 0.5; f *= 2
    return s / tot

def normal_from_height(hm, strength, tile=True):
    if tile:
        dx = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) * 0.5; dy = (np.roll(hm, -1, 0) - np.roll(hm, 1, 0)) * 0.5
    else:
        dy, dx = np.gradient(hm)
    n = np.dstack([-dx * strength, dy * strength, np.ones_like(hm)])  # +Y up (OpenGL / three.js convention)
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)

def hsl2rgb(h, s, l):  # arrays in [0,1]
    c = (1 - np.abs(2 * l - 1)) * s; hp = (h * 6) % 6; x = c * (1 - np.abs(hp % 2 - 1)); m = l - c / 2
    z = np.zeros_like(h); r = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [c, x, z, z, x], c)
    g = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [x, c, c, x, z], z)
    b = np.select([hp < 1, hp < 2, hp < 3, hp < 4, hp < 5], [z, z, x, c, c], x)
    return np.dstack([r + m, g + m, b + m])

# ---------------- oak chevron floor: 4 columns across 2.1 m, 20 planks (0.0985 m) down 1.97 m ----------------
W, H, COLS, NP = 1024, 960, 4, 20
col = W // COLS; pitch = H // NP
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
ci = (xx // col).astype(int); lx = xx - ci * col
rise = np.where(ci % 2 == 0, col, -col).astype(np.float64)
s = (yy - rise * lx / col) % H           # coordinate across the plank stack, wraps vertically
k = (s // pitch).astype(int) % NP; across = s - (s // pitch) * pitch
along = lx * np.sqrt(2.0)                  # px along the plank (45 deg)
pid = ci * NP + k
r1 = hash2(pid, pid * 0 + 3, 1); r2 = hash2(pid, pid * 0 + 5, 2); r3 = hash2(pid, pid * 0 + 7, 3)
# honey oak, lighter and quieter than before; per-plank value/hue shifts
hue = (33 + r1 * 5 - 2.5) / 360; sat = 0.31 + r2 * 0.10; lig = 0.50 + (r3 - 0.5) * 0.13
# long soft cathedral grain: fbm stretched along the plank, plus fine straight grain lines
u = across; v = along + pid * 53.0
broad = fbm(u / 22.0, v / 160.0, 11, 4)
fine = fbm(u / 2.2, v / 90.0, 23, 3)
lines = np.sin((u + 6 * broad) * 1.9 + r1 * 40) * 0.5 + 0.5
grain = (broad - 0.5) * 0.22 + (fine - 0.5) * 0.14 + (lines - 0.5) * 0.05
lig = lig + grain
sat = sat - (fine - 0.5) * 0.08
# tiny pores / flecks
pore = (hash2(np.floor(u * 1.0), np.floor(v / 5.0), 31) > 0.985) * -0.06
lig = lig + pore
rgb = hsl2rgb(hue, np.clip(sat, 0, 1), np.clip(lig, 0, 1))
# bevelled gap: dark hairline at plank edges and the column seam; slight AO falloff towards it
edge = np.minimum(np.minimum(across, pitch - 1 - across) / 1.0, 6.0)
gap = np.clip(edge, 0, 1)                  # 0 on the first px => dark joint
ao = 0.80 + 0.20 * np.clip(np.minimum(across, pitch - 1 - across) / 4.0, 0, 1)
rgb = rgb * (ao * (0.55 + 0.45 * gap))[..., None]
Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/oak_albedo.jpg', quality=88)
# height: gap groove + plank-to-plank micro offset + grain relief
hm = -1.6 * (1 - gap) + (r1 - 0.5) * 0.25 + (broad - 0.5) * 0.35 + (fine - 0.5) * 0.25
nm = normal_from_height(hm, 2.2)
Image.fromarray(nm).save(f'{OUT}/oak_normal.webp', quality=82, method=6)
# roughness: satin-oiled oak 0.55..0.72, joints and pores rougher
rough = 0.60 + (fine - 0.5) * 0.18 + (r2 - 0.5) * 0.08 + (1 - gap) * 0.25 - pore * 1.2
Image.fromarray((np.clip(rough, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/oak_rough.webp', quality=82, method=6)

# ---------------- plaster mottling (tileable 512, albedo ~0.93-1.0) ----------------
N = 512; y2, x2 = np.mgrid[0:N, 0:N].astype(np.float64)
m = fbm(x2 / 64.0, y2 / 64.0, 41, 5, wrap=(8, 8))
trowel = fbm(x2 / 10.0, y2 / 140.0, 47, 3, wrap=(51, 4)) * 0.5 + fbm(x2 / 140.0, y2 / 12.0, 53, 3, wrap=(4, 43)) * 0.5
fl = fbm(x2 / 3.0, y2 / 3.0, 59, 2, wrap=(170, 170))
val = 0.965 + (m - 0.5) * 0.07 + (trowel - 0.5) * 0.035 + (fl - 0.5) * 0.03
Image.fromarray((np.clip(val, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/plaster_mottle.jpg', quality=85)

# ---------------- rug pile (tileable 512): albedo noise (centred on 0.5 grey -> use as multiplier) + normal ----------------
fib = fbm(x2 / 1.6, y2 / 1.6, 61, 2, wrap=(320, 320)); tuft = fbm(x2 / 7.0, y2 / 7.0, 67, 3, wrap=(73, 73)); cloud = fbm(x2 / 90.0, y2 / 90.0, 71, 3, wrap=(5, 5))
pile = 0.5 + (fib - 0.5) * 0.45 + (tuft - 0.5) * 0.35 + (cloud - 0.5) * 0.25
Image.fromarray((np.clip(pile, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/rug_pile.jpg', quality=85)
Image.fromarray(normal_from_height((fib * 0.6 + tuft * 0.4) * 1.0, 1.6)).save(f'{OUT}/rug_normal.webp', quality=80, method=6)

# ---------------- bed linen weave (tileable 256 normal + albedo multiplier) ----------------
M = 256; y3, x3 = np.mgrid[0:M, 0:M].astype(np.float64)
warp = np.sin(x3 * 2 * np.pi / 4.0) * 0.5 + 0.5; weft = np.sin(y3 * 2 * np.pi / 4.0) * 0.5 + 0.5
chk = ((x3 // 4 + y3 // 4) % 2)
wv = np.where(chk == 0, warp, weft) * 0.6 + fbm(x3 / 2.0, y3 / 2.0, 73, 2, wrap=(128, 128)) * 0.4
slub = fbm(x3 / 3.0, y3 / 60.0, 79, 3, wrap=(85, 4))
Image.fromarray(normal_from_height(wv, 1.3)).save(f'{OUT}/linen_normal.webp', quality=80, method=6)
lin = 0.93 + (wv - 0.5) * 0.10 + (slub - 0.5) * 0.10
Image.fromarray((np.clip(lin, 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/linen_albedo.jpg', quality=85)
for f in sorted(os.listdir(OUT)): print(f, os.path.getsize(f'{OUT}/{f}') // 1024, 'KB')
