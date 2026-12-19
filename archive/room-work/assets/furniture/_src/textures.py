"""Procedural PBR textures for the furniture wave-2 set (system python3: numpy + PIL).
Writes into ../_tex. All noise is FFT-filtered white noise, so every map tiles seamlessly.
Run: python3 textures.py
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '_tex')
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(7)


def fnoise(h, w, su, sv, seed):
    """Anisotropic gaussian-filtered noise, periodic. su: sigma along x (px), sv: along y (px). Normalised to -1..1-ish."""
    r = np.random.default_rng(seed)
    n = r.standard_normal((h, w))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    g = np.exp(-2 * (math.pi ** 2) * ((fx * su) ** 2 + (fy * sv) ** 2))
    o = np.real(np.fft.ifft2(np.fft.fft2(n) * g))
    return o / (o.std() + 1e-9)


def fbm(h, w, base, seed, oct=5, aniso=1.0):
    o = np.zeros((h, w)); a = 1.0; s = base; tot = 0
    for i in range(oct):
        o += a * fnoise(h, w, s * aniso, s, seed + i)
        tot += a; a *= 0.55; s *= 0.5
    return o / tot


def save(arr, name, mode='RGB'):
    a = np.clip(arr, 0, 1)
    img = Image.fromarray((a * 255 + 0.5).astype(np.uint8), mode if a.ndim == 3 else 'L')
    img.save(os.path.join(OUT, name), optimize=True)
    print('wrote', name, img.size)


def normal_from_height(hgt, strength):
    gy, gx = np.gradient(hgt)
    # periodic gradient
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5
    gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5
    nx = -gx * strength; ny = gy * strength  # OpenGL convention (+Y up in tangent space; image row 0 = top)
    nz = np.ones_like(hgt)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    return np.stack([nx / l * 0.5 + 0.5, ny / l * 0.5 + 0.5, nz / l * 0.5 + 0.5], -1)


def srgb(c):
    return np.array(c) / 255.0


# ----------------------------------------------------------------------------- oak (flat sawn, natural matt oil)
def oak(W=2048, H=1024, seed=11, name='oak'):
    u = np.linspace(0, 1, W, endpoint=False)[None, :] * np.ones((H, 1))   # along the grain (board length)
    v = np.linspace(0, 1, H, endpoint=False)[:, None] * np.ones((1, W))   # across the grain
    warp = fbm(H, W, 120, seed, 4, aniso=8.0) * 0.010 + fbm(H, W, 25, seed + 9, 3, aniso=12.0) * 0.0025
    # one long flat-sawn cathedral (arches open toward -u), fading into straight grain at the far end
    cu, cv = 0.62, 0.47
    arch = np.sqrt((v - cv + warp) ** 2 + 0.012 ** 2) + 0.30 * np.clip(cu - u, 0, None) ** 1.5 * (1 + 0.2 * fbm(H, W, 200, seed + 2, 2))
    tip = np.sqrt((v - cv + warp) ** 2 + (0.05 * np.clip(u - cu, 0, None)) ** 2)
    straight = np.abs(v - cv + warp * 1.3) + 0.03 * (u - cu)
    w = np.clip((u - cu) / 0.25, 0, 1)
    dist = arch * (1 - w) + (straight * 0.6 + tip * 0.4) * w
    freq = 34.0
    # uneven ring widths: compress/expand the distance field (fast and slow growth years)
    dist = dist + 0.010 * np.sin(dist * 23.0 + 1.7) + 0.006 * np.sin(dist * 61.0)
    ph = dist * freq + fbm(H, W, 80, seed + 3, 3, aniso=10) * 0.25
    f = ph - np.floor(ph)
    ring_id = np.floor(ph)
    ringvar = (np.sin(ring_id * 12.9898) * 43758.5453) % 1  # per-ring tone variation
    # latewood: a fairly sharp darker line at the end of each ring
    lw = 0.55 + 0.25 * ringvar  # latewood fraction varies per ring
    late = np.clip((f - lw) / (0.92 - lw), 0, 1) ** 1.6 * np.clip((1.0 - f) / 0.08, 0, 1)
    pore_band = np.clip(1 - f / 0.35, 0, 1) ** 1.5
    dash = fnoise(H, W, 5, 0.55, seed + 21)
    pores = np.clip((dash - 1.0) * 1.3, 0, 1) * (0.35 + 0.65 * pore_band)
    fine = fnoise(H, W, 60, 0.7, seed + 31)
    fine2 = fnoise(H, W, 14, 0.5, seed + 32)
    rays = np.clip((fnoise(H, W, 0.9, 6, seed + 41) - 2.6) * 2.0, 0, 1) * 0.25
    low = fbm(H, W, 260, seed + 51, 3, aniso=3)
    early = srgb((212, 180, 137)); latec = srgb((186, 146, 102))
    t = (late * (0.45 + 0.75 * ringvar ** 2))[..., None]
    col = early * (1 - t) + latec * t
    col = col * (1 + 0.025 * fine[..., None] + 0.018 * fine2[..., None] + 0.04 * low[..., None] + 0.03 * (ringvar[..., None] - 0.5))
    col = col * (1 - 0.22 * pores[..., None] * np.array([0.9, 1.0, 1.1]))
    col = col + rays[..., None] * srgb((22, 20, 14))
    col = np.clip(col, 0, 1)
    save(col, f'{name}_albedo.png')
    rough = 0.46 + 0.05 * late + 0.02 * fine2 + 0.12 * pores + 0.03 * low
    save(rough, f'{name}_rough.png')
    hgt = -pores * 0.8 - late * 0.12 + fine * 0.04
    save(normal_from_height(hgt, 1.2), f'{name}_normal.png')


def oak_endgrain(W=512, H=512, seed=5, name='oak_end'):
    y, x = np.mgrid[0:H, 0:W] / H
    r = np.sqrt((x + 0.3) ** 2 + (y - 1.9) ** 2) + fbm(H, W, 30, seed, 3) * 0.004
    f = (r * 60) % 1
    late = np.clip((f - 0.6) / 0.3, 0, 1)
    pores = np.clip((fnoise(H, W, 1.2, 1.2, seed + 3) - 1.6), 0, 1) * np.exp(-((f - 0.08) / 0.08) ** 2)
    col = srgb((196, 160, 116)) * (1 - late[..., None]) + srgb((150, 110, 72)) * late[..., None]
    col *= (1 - 0.5 * pores[..., None])
    save(col, f'{name}_albedo.png')


# ----------------------------------------------------------------------------- powder coat (matt black, orange peel)
def powder(W=512, seed=3):
    peel = fbm(W, W, 6, seed, 3)
    speck = fnoise(W, W, 0.8, 0.8, seed + 7)
    low = fbm(W, W, 80, seed + 9, 2)
    save(0.55 + 0.05 * low + 0.03 * speck, 'powder_rough.png')
    save(normal_from_height(peel, 0.35), 'powder_normal.png')


# ----------------------------------------------------------------------------- woven upholstery (oat melange)
def fabric(W=1024, seed=17, name='fabric_oat', base=(170, 152, 126), n=64, heather=0.07):
    n = n  # yarns per tile in each direction (tile = 6.4 cm -> 1 mm yarn pitch)
    p = W / n
    y, x = np.mgrid[0:W, 0:W].astype(float)
    cx = (x / p) % 1; cy = (y / p) % 1
    ix = np.floor(x / p).astype(int); iy = np.floor(y / p).astype(int)
    over = ((ix + iy) % 2 == 0)                       # plain weave
    # yarns: rounded tubes; the visible one arches over the crossing yarn (high in the middle of its float)
    warp_h = np.sin(np.pi * cx) ** 0.5 * (0.55 + 0.45 * np.sin(np.pi * cy) ** 0.7)
    weft_h = np.sin(np.pi * cy) ** 0.5 * (0.55 + 0.45 * np.sin(np.pi * cx) ** 0.7)
    h = np.where(over, warp_h + 0.25, weft_h + 0.25)
    fib = fnoise(W, W, 3, 0.4, seed)                   # fibre hairiness along the yarn
    fib2 = fnoise(W, W, 0.4, 3, seed + 1)
    fibre = np.where(over, fib2, fib)
    h = h + 0.12 * fibre
    # melange: each yarn is a twist of light and dark fibres
    yarn_x = np.random.default_rng(seed + 2).normal(0, 1, n)[ix]
    yarn_y = np.random.default_rng(seed + 3).normal(0, 1, n)[iy]
    yv = np.where(over, yarn_x, yarn_y)
    mel = np.clip(fnoise(W, W, 1.2, 1.2, seed + 4) * 0.8 + yv * 0.35, -2.5, 2.5)
    b = srgb(base)
    col = b[None, None, :] * (1 + heather * mel[..., None]) * (0.78 + 0.22 * np.clip(h, 0, 1.25)[..., None])
    slub = np.where(over, fnoise(W, W, 0.3, 6, seed + 6), fnoise(W, W, 6, 0.3, seed + 7))
    col = col * (1 + 0.05 * slub[..., None])
    gap = np.clip(np.minimum(np.where(over, cx, cy), 1 - np.where(over, cx, cy)) / 0.12, 0, 1)[..., None]
    col = col * (0.62 + 0.38 * gap)
    save(np.clip(col, 0, 1), f'{name}_albedo.png')
    save(normal_from_height(h, 2.2), f'{name}_normal.png')
    save(0.88 + 0.06 * fibre * 0.3 + 0 * h, f'{name}_rough.png')


# ----------------------------------------------------------------------------- perforated steel (cable tray) mask
def perf(W=256):
    y, x = np.mgrid[0:W, 0:W] / W
    p = 1 / 8.0
    cx = (x % p) / p - 0.5; cy = (y % p) / p - 0.5
    hole = np.sqrt(cx ** 2 + cy ** 2) < 0.30
    a = np.where(hole, 0.0, 1.0)
    img = np.stack([np.full_like(a, 0.12), np.full_like(a, 0.12), np.full_like(a, 0.125), a], -1)
    Image.fromarray((img * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, 'perf_rgba.png'))
    print('wrote perf_rgba.png')


# ----------------------------------------------------------------------------- art prints
FONT = '/usr/share/fonts/opentype/inter/'
def font(w, size):
    return ImageFont.truetype(FONT + {'l': 'Inter-Light.otf', 'r': 'Inter-Regular.otf', 'm': 'Inter-Medium.otf', 's': 'Inter-SemiBold.otf', 'el': 'Inter-ExtraLight.otf'}[w], size)


def paper(W, H, base, seed):
    n = fbm(H, W, 3, seed, 3) * 0.012 + fbm(H, W, 60, seed + 1, 2) * 0.008
    return np.clip(np.array(base)[None, None, :] / 255.0 + n[..., None], 0, 1)


def print_lorenz(W=1536, H=2048):
    """30x40 cm print: Lorenz attractor line plot, navy -> terracotta, on warm off-white paper."""
    S = 2
    bg = paper(W, H, (243, 239, 231), 91)
    img = Image.fromarray((bg * 255).astype(np.uint8)).resize((W * S, H * S), Image.BICUBIC)
    d = ImageDraw.Draw(img)
    s, r, b = 10.0, 28.0, 8.0 / 3.0
    dt = 0.0025; x, y, z = 0.1, 0.0, 0.0
    pts = []
    for i in range(48000):
        # RK4
        def f(x, y, z): return s * (y - x), x * (r - z) - y, x * y - b * z
        k1 = f(x, y, z); k2 = f(x + dt / 2 * k1[0], y + dt / 2 * k1[1], z + dt / 2 * k1[2])
        k3 = f(x + dt / 2 * k2[0], y + dt / 2 * k2[1], z + dt / 2 * k2[2]); k4 = f(x + dt * k3[0], y + dt * k3[1], z + dt * k3[2])
        x += dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]); y += dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]); z += dt / 6 * (k1[2] + 2 * k2[2] + 2 * k3[2] + k4[2])
        if i > 200: pts.append((x, y, z))
    P = np.array(pts)
    # slight 3D rotation for depth
    a = 0.55
    px = P[:, 0] * math.cos(a) + P[:, 1] * math.sin(a); pz = P[:, 2]
    cx0, cx1 = px.min(), px.max(); cz0, cz1 = pz.min(), pz.max()
    m = 0.16 * W * S; top = 0.12 * H * S; bot = 0.70 * H * S
    sc = min((W * S - 2 * m) / (cx1 - cx0), (bot - top) / (cz1 - cz0))
    X = (W * S) / 2 + (px - (cx0 + cx1) / 2) * sc
    Y = (top + bot) / 2 - (pz - (cz0 + cz1) / 2) * sc
    navy = np.array((22, 34, 66)); terra = np.array((178, 78, 50))
    N = len(X)
    for i in range(0, N - 1):
        t = i / N
        c = navy * (1 - t) ** 1.3 + terra * (1 - (1 - t) ** 1.3)
        d.line([(X[i], Y[i]), (X[i + 1], Y[i + 1])], fill=tuple(int(v) for v in c), width=4)
    img = img.resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(img)
    ink = (34, 38, 46)
    d.text((W / 2, H * 0.775), 'THE LORENZ ATTRACTOR', font=font('m', 58), fill=ink, anchor='mm')
    d.line([(W * 0.42, H * 0.805), (W * 0.58, H * 0.805)], fill=(190, 92, 62), width=3)
    eq = ['dx/dt = σ (y − x)', 'dy/dt = x (ρ − z) − y', 'dz/dt = xy − βz']
    for i, e in enumerate(eq):
        d.text((W / 2, H * 0.84 + i * 52), e, font=font('l', 38), fill=ink, anchor='mm')
    d.text((W / 2, H * 0.935), 'σ = 10    ρ = 28    β = 8/3    —    E. N. LORENZ, 1963', font=font('r', 26), fill=(110, 110, 112), anchor='mm')
    img.save(os.path.join(OUT, 'print_lorenz.png'), optimize=True); print('wrote print_lorenz.png')


def moon_disc(R, phase, seed, light=(1.0, 1.0)):
    """Return RGBA float array of a moon of radius R px lit for a phase in [0,1) (0 new, .5 full)."""
    D = 2 * R + 4
    y, x = (np.mgrid[0:D, 0:D] - D / 2 + 0.5) / R
    rr = x ** 2 + y ** 2
    inside = rr <= 1.0
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    # surface albedo: maria (dark seas) + crater speckle, on a sphere-projected noise
    alb = 0.62 + 0.0 * x
    maria = fbm(D, D, D / 9, seed, 4)
    alb = alb - 0.26 * np.clip(maria * 1.6 - 0.2, 0, 1) - 0.06 * np.clip(fbm(D, D, D / 25, seed + 2, 3) * 1.5, 0, 1)
    sp = fbm(D, D, D / 90, seed + 5, 3)
    alb = alb + 0.06 * sp
    rs = np.random.default_rng(seed + 9)
    for i in range(int(min(R * 0.25, 140))):
        cx, cy = rs.uniform(-1, 1, 2); cr = rs.uniform(0.1, 1.0) ** 3 * 0.08 + 0.006
        dd = np.sqrt((x - cx) ** 2 + (y - cy) ** 2) / cr
        alb = alb + 0.035 * np.exp(-((dd - 1) / 0.25) ** 2) - 0.02 * np.exp(-(dd / 0.7) ** 2)
    for (cx, cy, cr) in [(-0.25, 0.62, 0.035), (0.35, -0.3, 0.025)]:  # two young rayed craters (Tycho / Copernicus-like)
        dd = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        th = np.arctan2(y - cy, x - cx)
        alb = alb + 0.22 * np.exp(-(dd / cr) ** 2) + 0.05 * np.exp(-dd / 0.35) * np.clip(np.sin(th * 11 + 1.3) * np.sin(th * 7), 0, 1)
    # terminator: sun direction from the phase angle
    ang = (phase) * 2 * math.pi
    L = np.array([math.sin(ang), 0.0, -math.cos(ang)])
    nd = x * math.sin(ang) - z * math.cos(ang)
    shade = np.clip(nd * 3.0 + 0.1, 0, 1) ** 0.9
    v = np.clip(alb * shade, 0, 1)
    earthshine = 0.035 * np.clip(alb, 0, 1)
    v = np.maximum(v, earthshine)
    rgb = np.stack([v * 0.98, v * 0.96, v * 0.92], -1)
    edge = np.clip((1 - np.sqrt(rr)) * R, 0, 1)
    a = edge * inside
    return rgb, a


def print_moon(W=1536, H=2048):
    """30x40 cm print: lunar phases. Deep blue-black, one large waxing gibbous moon, 8 phases below."""
    bg = paper(W, H, (22, 27, 38), 77)
    stars = fnoise(H, W, 0.5, 0.5, 5)
    bg = bg + (np.clip(stars - 3.3, 0, 1) * 0.5)[..., None]
    img = bg.copy()
    def paste(rgb, a, cx, cy):
        h, w = a.shape; x0 = int(cx - w / 2); y0 = int(cy - h / 2)
        sub = img[y0:y0 + h, x0:x0 + w]
        sub[:] = sub * (1 - a[..., None]) + rgb * a[..., None]
    rgb, a = moon_disc(int(W * 0.30), 0.40, 3); paste(rgb, a, W / 2, H * 0.36)
    for i in range(8):
        ph = i / 8
        rgb, a = moon_disc(int(W * 0.038), ph, 20 + i)
        paste(rgb, a, W * (0.5 + (i - 3.5) * 0.105), H * 0.745)
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    pale = (226, 222, 212)
    d.text((W / 2, H * 0.67), 'L U N A R   P H A S E S', font=font('l', 54), fill=pale, anchor='mm')
    names = ['NEW', 'WAX. CRES.', '1ST QTR', 'WAX. GIB.', 'FULL', 'WAN. GIB.', '3RD QTR', 'WAN. CRES.']
    for i, n in enumerate(names):
        d.text((W * (0.5 + (i - 3.5) * 0.105), H * 0.79), n, font=font('r', 17), fill=(160, 160, 158), anchor='mm')
    d.line([(W * 0.2, H * 0.835), (W * 0.8, H * 0.835)], fill=(90, 96, 110), width=2)
    d.text((W / 2, H * 0.87), 'SYNODIC MONTH  29.530 588 d', font=font('m', 30), fill=pale, anchor='mm')
    d.text((W / 2, H * 0.905), 'MEAN DISTANCE 384 400 km   ·   ALBEDO 0.12   ·   TIDALLY LOCKED', font=font('r', 22), fill=(150, 150, 150), anchor='mm')
    d.text((W / 2, H * 0.955), '☾', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 36), fill=(196, 102, 70), anchor='mm')
    im.save(os.path.join(OUT, 'print_moon.png'), optimize=True); print('wrote print_moon.png')


if __name__ == '__main__':
    import sys
    which = sys.argv[1:] or ['oak', 'end', 'powder', 'fabric', 'perf', 'lorenz', 'moon']
    if 'oak' in which: oak()
    if 'end' in which: oak_endgrain()
    if 'powder' in which: powder()
    if 'fabric' in which: fabric(); fabric(name='fabric_char', base=(84, 84, 88), seed=29, n=40, heather=0.22)
    if 'perf' in which: perf()
    if 'lorenz' in which: print_lorenz()
    if 'moon' in which: print_moon()
