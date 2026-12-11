"""Generate the wooden tournament board textures (1K): maple/walnut squares, walnut frame with
mitred corners, maple stringer, a-h / 1-8 coordinates in a real font, roughness with lacquer wear
and a grain normal map. Run with system python3 (PIL + numpy).

Layout (board 0.40 m): 16 mm walnut frame, 1 mm maple stringer at 12-13 mm, 8 x 46 mm squares.
Array index [iy, ix] has iy=0 at the WHITE side (y=-0.2 m, rank 1); flipped on save so that
Blender UV v=0 (image bottom) is rank 1.
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "textures")
os.makedirs(OUT, exist_ok=True)
N = 1024
BOARD = 0.40
FRAME = 0.016
SQ = (BOARD - 2 * FRAME) / 8.0  # 0.046
PX = N / BOARD
rng = np.random.default_rng(1999)


def vnoise(shape_grid, seed, size=(N, N)):
    r = np.random.default_rng(seed).random(shape_grid).astype(np.float32)
    im = Image.fromarray((r * 255).astype(np.uint8)).resize(size, Image.BICUBIC)
    return np.asarray(im, np.float32) / 255.0


def fbm(seed, base=(4, 4), octaves=4, size=(N, N), aniso=(1, 1)):
    acc = np.zeros(size[::-1], np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        gy = max(2, int(base[0] * aniso[0] * 2 ** o))
        gx = max(2, int(base[1] * aniso[1] * 2 ** o))
        acc += amp * vnoise((gy, gx), seed + o * 17, size)
        tot += amp
        amp *= 0.5
    return acc / tot


def grain_field(seed, along_x, ring_freq, pore_amt, W=2 * N):
    """Return (tone 0..1, pore 0..1, height) for a WxW field with grain running along x or y."""
    # build with grain along x, transpose if needed
    warp = fbm(seed, base=(3, 1), octaves=4, size=(W, W), aniso=(1, 1))
    warp2 = fbm(seed + 5, base=(12, 2), octaves=3, size=(W, W))
    yy = np.linspace(0, 1, W, dtype=np.float32)[:, None]
    rings = (yy * ring_freq + warp * 6.0 + warp2 * 1.2) % 1.0
    late = np.clip((rings - 0.62) / 0.38, 0, 1) ** 1.6  # latewood band
    # pores: fine streaks, long along x, thin across y
    pores = vnoise((W // 2, W // 64), seed + 99, (W, W))
    pores = np.clip((pores - 0.62) * 4.0, 0, 1) * pore_amt
    tone = 0.75 * late + 0.25 * fbm(seed + 3, base=(6, 2), octaves=3, size=(W, W))
    height = late * 0.6 + pores * 0.4
    if not along_x:
        tone, pores, height = tone.T, pores.T, height.T
    return tone, pores, height


def srgb(c):
    return np.array(c, np.float32) / 255.0


MAPLE_A, MAPLE_B = srgb((214, 178, 128)), srgb((186, 146, 96))
WALNUT_A, WALNUT_B = srgb((92, 60, 40)), srgb((52, 32, 21))
STRINGER = srgb((206, 170, 120))

ys, xs = np.mgrid[0:N, 0:N].astype(np.float32)
bx = (xs + 0.5) / PX  # 0..0.4 metres from left (a-file side)
by = (ys + 0.5) / PX  # 0..0.4 metres from front (white side)

inner = (bx > FRAME) & (bx < BOARD - FRAME) & (by > FRAME) & (by < BOARD - FRAME)
fi = np.clip(((bx - FRAME) / SQ).astype(int), 0, 7)
ri = np.clip(((by - FRAME) / SQ).astype(int), 0, 7)
dark = ((fi + ri) % 2 == 0)  # a1 is dark

# per-square random offsets into big grain fields (each square = a different veneer piece)
W2 = 2 * N
offx = rng.integers(0, W2 - N, (8, 8))
offy = rng.integers(0, W2 - N, (8, 8))
tone_var = rng.normal(0, 0.035, (8, 8))

maple_t, maple_p, maple_h = grain_field(11, True, 38, 0.5)
waln_t, waln_p, waln_h = grain_field(23, True, 30, 1.0)
waln_ty, waln_py, waln_hy = grain_field(37, False, 30, 1.0)

sx = ((xs.astype(int) + offx[ri, fi]) % W2)
sy = ((ys.astype(int) + offy[ri, fi]) % W2)

col = np.zeros((N, N, 3), np.float32)
height = np.zeros((N, N), np.float32)
rough = np.zeros((N, N), np.float32)

# squares
mt, mp, mh = maple_t[sy, sx], maple_p[sy, sx], maple_h[sy, sx]
wt, wp, wh = waln_t[sy, sx], waln_p[sy, sx], waln_h[sy, sx]
sq_maple = MAPLE_A[None, None] * (1 - mt[..., None]) + MAPLE_B[None, None] * mt[..., None]
sq_maple *= (1 - 0.25 * mp)[..., None]
sq_wal = WALNUT_A[None, None] * (1 - wt[..., None]) + WALNUT_B[None, None] * wt[..., None]
sq_wal *= (1 - 0.35 * wp)[..., None]
sq = np.where(dark[..., None], sq_wal, sq_maple) * (1 + tone_var[ri, fi])[..., None]
col = np.where(inner[..., None], sq, col)
height = np.where(inner, np.where(dark, wh, mh), height)

# frame with mitred corners: which side does each frame pixel belong to?
d_left, d_right, d_front, d_back = bx, BOARD - bx, by, BOARD - by
dmin = np.minimum(np.minimum(d_left, d_right), np.minimum(d_front, d_back))
side_lr = (np.minimum(d_left, d_right) <= np.minimum(d_front, d_back))
fr_x = WALNUT_A * (1 - waln_t[:N, :N, None]) + WALNUT_B * waln_t[:N, :N, None]
fr_x *= (1 - 0.35 * waln_p[:N, :N])[..., None]
fr_y = WALNUT_A * (1 - waln_ty[:N, :N, None]) + WALNUT_B * waln_ty[:N, :N, None]
fr_y *= (1 - 0.35 * waln_py[:N, :N])[..., None]
frame_col = np.where(side_lr[..., None], fr_y, fr_x) * 0.92
frame_h = np.where(side_lr, waln_hy[:N, :N], waln_h[:N, :N])
col = np.where(inner[..., None], col, frame_col)
height = np.where(inner, height, frame_h)

# thin mitre joint line (diagonal) and the frame/field joint
mitre = (np.abs(np.minimum(d_left, d_right) - np.minimum(d_front, d_back)) < 0.00035) & (dmin < FRAME)
col[mitre] *= 0.55
# maple stringer 12-13 mm from edge
string = (dmin > 0.0120) & (dmin < 0.0130)
col[string] = STRINGER * (0.95 + 0.1 * maple_t[:N, :N][string, None])
height[string] = 0.3
# dark glue line around the playing field and between squares (very faint)
edge_field = inner & (((bx - FRAME) % SQ < 0.00025) | ((by - FRAME) % SQ < 0.00025))
col[edge_field] *= 0.8

# coordinates a-h (front + back) and 1-8 (left + right), printed in light ink, 5 mm cap height
img = Image.fromarray((np.clip(col, 0, 1) ** 1.0 * 255).astype(np.uint8)[::-1].copy())  # flip: row0 = back
d = ImageDraw.Draw(img)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", int(0.0062 * PX))
ink = (222, 196, 150)
c_off = 0.0062 * PX  # centre of letters, from outer edge (inside the stringer)
for i in range(8):
    cx = (FRAME + (i + 0.5) * SQ) * PX
    L = "abcdefgh"[i]
    # front edge (white side): bottom of image
    d.text((cx, N - c_off), L, font=font, fill=ink, anchor="mm")
    # back edge (black side), upside down for black
    t = Image.new("L", (40, 40), 0)
    ImageDraw.Draw(t).text((20, 20), L, font=font, fill=255, anchor="mm")
    t = t.rotate(180)
    img.paste(Image.new("RGB", (40, 40), ink), (int(cx - 20), int(c_off - 20)), t)
    # ranks: left edge (a-file side), rank 1 at bottom
    cy = N - (FRAME + (i + 0.5) * SQ) * PX
    d.text((c_off, cy), str(i + 1), font=font, fill=ink, anchor="mm")
    t = Image.new("L", (40, 40), 0)
    ImageDraw.Draw(t).text((20, 20), str(i + 1), font=font, fill=255, anchor="mm")
    t = t.rotate(180)
    img.paste(Image.new("RGB", (40, 40), ink), (int(N - c_off - 20), int(cy - 20)), t)
# printed ink is slightly worn: multiply back a bit of wood texture through it
ink_mask = np.asarray(img, np.float32) / 255.0
base_flip = np.clip(col, 0, 1)[::-1]
wear = fbm(71, base=(40, 40), octaves=2)[..., None]
wear = wear[::-1]
blend = np.where(wear > 0.42, 1.0, 0.55)
final = base_flip * (1 - blend) + ink_mask * blend
final = np.where((np.abs(ink_mask - base_flip).sum(-1, keepdims=True) > 0.02), final, base_flip)

# edge wear: outer 2.5 mm of frame slightly lighter/faded (lacquer worn through at the rim)
dmin_f = dmin[::-1]
rim = np.clip(1 - dmin_f / 0.0025, 0, 1)[..., None] * (0.5 + 0.5 * fbm(5, base=(30, 30), octaves=2)[::-1][..., None])
final = final * (1 - 0.18 * rim) + srgb((140, 104, 72)) * 0.18 * rim
# faint dust/haze in low-frequency patches
haze = fbm(81, base=(5, 5), octaves=3)[::-1][..., None]
final = final * (1 + 0.04 * (haze - 0.5))
Image.fromarray((np.clip(final * np.array([0.84, 0.80, 0.76]), 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "board_top_basecolor.png"))

# roughness: satin lacquer ~0.32, pores rougher, hand-traffic smudges in the centre, worn rim rougher
smudge = fbm(91, base=(8, 8), octaves=4)[::-1]
centre = np.exp(-(((bx - 0.2) ** 2 + (by - 0.2) ** 2) / (2 * 0.09 ** 2)))[::-1]
r = 0.40 + 0.10 * height[::-1] + 0.10 * (smudge - 0.5) + 0.06 * centre * smudge + 0.25 * rim[..., 0]
Image.fromarray((np.clip(r, 0.18, 0.75) * 255).astype(np.uint8)).save(os.path.join(OUT, "board_top_roughness.png"))

# normal map from grain height (tangent space, OpenGL / glTF convention: +Y up in image)
h = height[::-1] * 0.8 - (np.where(mitre | edge_field, 0.6, 0.0))[::-1]
h = np.asarray(Image.fromarray((np.clip(h + 0.6, 0, 1.6) / 1.6 * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)), np.float32) / 255.0
gy, gx = np.gradient(h)
strength = 2.2
nx, ny = -gx * strength, gy * strength  # image rows go down, so flip y
nz = np.ones_like(nx)
ln = np.sqrt(nx * nx + ny * ny + nz * nz)
nrm = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
Image.fromarray((nrm * 255).astype(np.uint8)).save(os.path.join(OUT, "board_top_normal.png"))
print("ok", OUT)

# ---- edge (side) strip of the board: walnut, long grain along u, worn rims top & bottom ----
EW, EH = 1024, 128
t, p, hgt = grain_field(53, True, 9, 1.0, W=EW)
t, p, hgt = t[:EH], p[:EH], hgt[:EH]
ec = WALNUT_A * (1 - t[..., None]) + WALNUT_B * t[..., None]
ec *= (1 - 0.35 * p)[..., None] * 0.9
v = (np.arange(EH, dtype=np.float32)[:, None] + 0.5) / EH  # 0 top row .. 1 bottom row
rimv = np.clip(1 - np.minimum(v, 1 - v) / 0.12, 0, 1) * (0.4 + 0.6 * vnoise((4, 64), 7, (EW, EH)))
ec = ec * (1 - 0.22 * rimv[..., None]) + srgb((140, 104, 72)) * 0.22 * rimv[..., None]
Image.fromarray((np.clip(ec, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, "board_edge_basecolor.png"))
er = 0.34 + 0.10 * hgt + 0.08 * (vnoise((8, 64), 9, (EW, EH)) - 0.5) + 0.25 * rimv
Image.fromarray((np.clip(er, 0.18, 0.8) * 255).astype(np.uint8)).save(os.path.join(OUT, "board_edge_roughness.png"))
print("edge ok")
