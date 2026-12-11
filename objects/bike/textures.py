"""Generate every texture for the bike prop (system python3: PIL + numpy).
Run:  python3 textures.py   -> writes PNGs into ./tex/
All maps are <= 1024 px. Normal maps are OpenGL convention (+Y up), as glTF expects.
"""
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "tex")
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(71)
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_COND = "/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf"


def save(arr, name, mode=None):
    arr = np.clip(arr, 0, 1)
    img = Image.fromarray((arr * 255 + 0.5).astype(np.uint8), mode)
    img.save(os.path.join(OUT, name))


def value_noise(h, w, cells, seed=0, tile=True):
    """Tileable smooth noise in [0,1]."""
    r = np.random.default_rng(seed)
    ch, cw = cells if isinstance(cells, tuple) else (cells, cells)
    g = r.random((ch, cw))
    img = Image.fromarray((g * 255).astype(np.uint8))
    # tile 3x3 then crop the middle so edges wrap
    big = np.tile(g, (3, 3))
    img = Image.fromarray((big * 255).astype(np.uint8)).resize((w * 3, h * 3), Image.BICUBIC)
    a = np.asarray(img, dtype=np.float32)[h:2 * h, w:2 * w] / 255.0
    return a


def fbm(h, w, base=4, octaves=5, seed=0):
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = base * 2 ** o
        acc += amp * value_noise(h, w, (max(1, int(c * h / w)), c), seed + o)
        tot += amp
        amp *= 0.5
    return acc / tot


def height_to_normal(hgt, strength=2.0):
    gy, gx = np.gradient(hgt.astype(np.float32))
    # wrap-around gradients so tiles stay seamless
    gx = (np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1)) * 0.5
    gy = (np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)) * 0.5
    nx = -gx * strength
    ny = gy * strength  # image rows go down; OpenGL green = up
    nz = np.ones_like(nx)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / l, ny / l, nz / l], -1)
    return n * 0.5 + 0.5


# ---------------------------------------------------------------- shared grunge
def grunge():
    n = fbm(1024, 1024, 4, 6, 11)
    speck = (rng.random((1024, 1024)) > 0.9985).astype(np.float32)
    speck = np.asarray(Image.fromarray((speck * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    g = 0.5 + (n - 0.5) * 1.6 + speck * 0.8
    save(g, "grunge.png", "L")
    return g


# ---------------------------------------------------------------- carbon twill
def carbon():
    S = 1024
    tows = 32  # 1 UV unit = 0.1 m, so 32 tows -> ~3.1 mm tows (3K twill)
    p = S // tows
    y, x = np.mgrid[0:S, 0:S]
    cx, cy = x // p, y // p
    fx, fy = (x % p) / p, (y % p) / p
    # 2x2 twill: warp over when (cx + cy) % 4 < 2
    warp = ((cx + cy) % 4) < 2
    # tow cross-section bulge
    hw = np.sin(np.pi * fy) ** 0.6  # warp tows run along x, vary across y
    hf = np.sin(np.pi * fx) ** 0.6
    hgt = np.where(warp, hw, hf)
    # fibre streaks along each tow
    streak_x = value_noise(S, S, (512, 8), 3)
    streak_y = value_noise(S, S, (8, 512), 4)
    fib = np.where(warp, streak_y, streak_x)
    hgt = hgt * 0.8 + fib * 0.2
    # albedo: near-black with tow-dependent sheen (fakes anisotropic flip)
    alb = np.where(warp, 0.055, 0.032) + (fib - 0.5) * 0.02 + (hgt - 0.5) * 0.01
    col = np.stack([alb * 0.95, alb * 0.98, alb * 1.05], -1)
    save(col, "carbon_col.png")
    save(height_to_normal(hgt, 1.2), "carbon_nrm.png")
    # glTF ORM-ish: we only use G (roughness) -> store roughness in all channels
    r = 0.38 + (fib - 0.5) * 0.08 + (fbm(S, S, 3, 4, 9) - 0.5) * 0.12
    save(np.stack([np.ones_like(r), r, np.zeros_like(r)], -1), "carbon_rgh.png")


# ---------------------------------------------------------------- tyre
def tyre():
    """1024 x 512. u: along the circumference (4 repeats per wheel => 0.528 m per tile).
    v: around the tyre cross-section, 0 = bead left, 0.5 = tread crown, 1 = bead right."""
    W, H = 1024, 512
    y, x = np.mgrid[0:H, 0:W]
    v = y / H
    # file tread on the shoulders, slick centre
    diamond = (np.abs(((x * 0.55 + y * 1.0) % 9) - 4.5) + np.abs(((x * 0.55 - y * 1.0) % 9) - 4.5)) / 9.0
    shoulder = np.clip(1 - np.abs(np.abs(v - 0.5) - 0.13) / 0.07, 0, 1)
    hgt = 0.5 + (diamond - 0.5) * 0.6 * shoulder
    # moulding sipes near crown edges (short diagonal cuts)
    sipe = ((((x + y * 0.8) % 46) < 2) & (np.abs(np.abs(v - 0.5) - 0.085) < 0.018)).astype(np.float32)
    hgt -= sipe * 0.35
    # raised ribs at bead edge
    rib = (np.abs(np.abs(v - 0.5) - 0.40) < 0.006).astype(np.float32)
    hgt += rib * 0.4
    base = np.full((H, W), 0.034, np.float32)
    n = fbm(H, W, 6, 5, 21)
    base += (n - 0.5) * 0.012
    # dust: grey on the upper sidewall and in the tread grooves, trainer rubber on crown
    dust = np.clip((fbm(H, W, 12, 4, 23) - 0.45) * 2.2, 0, 1) * 0.05
    groove = np.clip(0.5 - hgt, 0, 1) * 2
    base = base + dust * (0.5 + groove) + np.exp(-((v - 0.5) / 0.05) ** 2) * 0.012
    col = np.stack([base, base * 0.98, base * 0.95], -1)
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(FONT_BOLD, 20)
    f2 = ImageFont.truetype(FONT_COND, 14)
    # sidewall bands: v in [0.22,0.32] (left) and [0.68,0.78] (right). Text is moulded, so
    # only slightly lighter than the rubber.
    txt_col = (70, 70, 68)
    for vc, flip in ((0.27, False), (0.73, True)):
        layer = Image.new("L", (W, 40), 0)
        ld = ImageDraw.Draw(layer)
        ld.text((40, 8), "700 x 25C", font=f1, fill=255)
        ld.text((300, 11), "ETRTO 25-622", font=f2, fill=255)
        ld.text((560, 11), "MAX 8.3 BAR / 120 PSI", font=f2, fill=255)
        ld.text((860, 11), "ROTATION >", font=f2, fill=255)
        if flip:
            layer = layer.transpose(Image.FLIP_TOP_BOTTOM)
        mask = layer
        top = int(vc * H) - 20
        img.paste(Image.new("RGB", (W, 40), txt_col), (0, top), mask)
    arr = np.asarray(img, np.float32) / 255
    save(arr, "tyre_col.png")
    # text is slightly raised
    tm = np.asarray(img.convert("L"), np.float32) / 255
    hgt = hgt + np.clip(tm - 0.1, 0, 1) * 0.8
    save(height_to_normal(hgt, 1.6), "tyre_nrm.png")
    r = 0.62 + (n - 0.5) * 0.1 - np.exp(-((v - 0.5) / 0.04) ** 2) * 0.12 + dust * 2
    save(np.stack([np.ones_like(r), r, np.zeros_like(r)], -1), "tyre_rgh.png")


# ---------------------------------------------------------------- bar tape
def bartape():
    """u around the bar (0..1 = ~0.08 m circumference), v along the bar, 1 unit = 0.25 m."""
    S = 512
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    # wrap pitch along bar ~ 0.025 m -> 0.025/0.25*512 = 51 px per wrap, one wrap per u unit
    pitch = 51.2
    phase = (y + x / S * pitch) % pitch / pitch  # helical wraps
    overlap = np.clip((phase - 0.82) / 0.04, 0, 1) * np.clip((1 - phase) / 0.04, 0, 1)
    edge = np.exp(-((phase - 0.84) / 0.015) ** 2)
    perf = (((x % 9) < 2) & ((y % 9) < 2)).astype(np.float32)
    perf = np.asarray(Image.fromarray((perf * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6)), np.float32) / 255
    n = fbm(S, S, 16, 4, 31)
    hgt = 0.5 + phase * 0.25 - edge * 0.5 - perf * 0.12 + (n - 0.5) * 0.15
    base = 0.036 + (n - 0.5) * 0.01 + edge * 0.01
    # palm grime / shine on the top (u around 0.5 is the upper side)
    shine = np.exp(-((x / S - 0.5) / 0.18) ** 2)
    base = base + shine * 0.012
    col = np.stack([base, base, base * 1.05], -1)
    save(col, "bartape_col.png")
    save(height_to_normal(hgt, 3.0), "bartape_nrm.png")
    r = 0.78 - shine * 0.22 + (n - 0.5) * 0.08
    save(np.stack([np.ones_like(r), r, np.zeros_like(r)], -1), "bartape_rgh.png")


# ---------------------------------------------------------------- chain
def chain():
    """Side view of 8 links (pitch 12.7 mm). 1024 x 128 covers 0.1016 m x 0.0127 m strip.
    Alpha cuts out the gaps between plates."""
    W, H = 1024, 128
    p = W / 8.0
    ss = 2
    a = Image.new("L", (W * ss, H * ss), 0)
    hm = Image.new("L", (W * ss, H * ss), 0)
    da, dh = ImageDraw.Draw(a), ImageDraw.Draw(hm)
    cy = H * ss / 2
    for i in range(-1, 9):
        x0 = i * p * ss
        outer = i % 2 == 0
        h_end = 0.33 * H * ss if outer else 0.30 * H * ss
        h_mid = 0.26 * H * ss
        # figure-8 plate: two round ends joined with a waisted middle
        for xx in (x0, x0 + p * ss):
            da.ellipse([xx - h_end, cy - h_end, xx + h_end, cy + h_end], fill=255)
            dh.ellipse([xx - h_end, cy - h_end, xx + h_end, cy + h_end], fill=150 if outer else 110)
        da.rectangle([x0, cy - h_mid, x0 + p * ss, cy + h_mid], fill=255)
        dh.rectangle([x0, cy - h_mid, x0 + p * ss, cy + h_mid], fill=150 if outer else 110)
    for i in range(-1, 10):
        xx = i * p * ss
        r = 0.11 * H * ss
        dh.ellipse([xx - r, cy - r, xx + r, cy + r], fill=230)  # pin head
    a = a.resize((W, H), Image.LANCZOS)
    hm = hm.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.5))
    hgt = np.asarray(hm, np.float32) / 255
    al = np.asarray(a, np.float32) / 255
    n = fbm(H, W, 32, 3, 41)
    base = 0.30 + hgt * 0.15 + (n - 0.5) * 0.08
    # grease/grime: darker near pins and lower edge
    yy = np.linspace(0, 1, H)[:, None]
    base = base * (0.75 + 0.25 * np.exp(-((yy - 0.5) / 0.25) ** 2)) * (0.85 + 0.15 * n)
    col = np.stack([base, base * 0.97, base * 0.92, al], -1)
    save(col, "chain_col.png", "RGBA")
    save(height_to_normal(hgt, 4.0), "chain_nrm.png")


# ---------------------------------------------------------------- saddle
def saddle():
    """Top projection, u = across (-0.075..0.075 m), v = along (rear 0 .. nose 1, 0.27 m)."""
    S = 1024
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    u = x / S - 0.5
    v = 1 - y / S
    n = fbm(S, S, 8, 6, 51)
    grain = fbm(S, S, 128, 2, 52)
    base = 0.040 + (n - 0.5) * 0.01 + (grain - 0.5) * 0.008
    # thigh rub zones: sides of the nose/waist, worn lighter and shinier
    rub = np.exp(-((np.abs(u) - 0.17) / 0.08) ** 2) * np.exp(-((v - 0.55) / 0.16) ** 2)
    rub *= 0.6 + 0.8 * fbm(S, S, 20, 3, 53)
    # sit-bone patches near the rear
    sit = np.exp(-((np.abs(u) - 0.16) / 0.10) ** 2 - ((v - 0.22) / 0.10) ** 2)
    # dried sweat salt rings
    salt_n = fbm(S, S, 6, 4, 54)
    salt = np.clip(1 - np.abs(salt_n - 0.55) / 0.012, 0, 1) * np.exp(-((v - 0.45) / 0.25) ** 2) * (np.abs(u) < 0.42)
    base = base + rub * 0.03 + sit * 0.012 + salt * 0.10
    col = np.stack([base, base * 0.99, base * 0.97], -1)
    # small printed logo-free accent: a blue centre stripe in the nose (common on saddles)
    stripe = (np.abs(u) < 0.012) & (v > 0.62) & (v < 0.95)
    col[stripe] = [0.04, 0.12, 0.40]
    save(col, "saddle_col.png")
    hgt = grain * 0.6 + n * 0.2 - rub * 0.1
    seam = np.exp(-((np.abs(u) - 0.44) / 0.004) ** 2)  # stitch line near edge
    stitch = seam * ((y % 14) < 8)
    hgt -= stitch * 0.4
    save(height_to_normal(hgt, 2.0), "saddle_nrm.png")
    r = 0.55 - rub * 0.25 - sit * 0.1 + salt * 0.2 + (n - 0.5) * 0.08
    save(np.stack([np.ones_like(r), r, np.zeros_like(r)], -1), "saddle_rgh.png")


# ---------------------------------------------------------------- towel
def towel():
    """Terry cloth, UV 0..1 over the whole 0.30 x 0.50 m towel."""
    S = 1024
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    loops = value_noise(S, S, (340, 220), 61)
    loops2 = value_noise(S, S, (170, 110), 62)
    hgt = loops * 0.7 + loops2 * 0.3
    n = fbm(S, S, 6, 4, 63)
    v = y / S
    c = np.array([0.20, 0.34, 0.42])  # faded petrol-blue gym towel
    band = ((v > 0.08) & (v < 0.12)) | ((v > 0.88) & (v < 0.92))
    hem = (v < 0.025) | (v > 0.975)
    col = np.ones((S, S, 3)) * c
    col *= (0.82 + 0.3 * hgt[..., None]) * (0.92 + 0.12 * n[..., None])
    col[band] = np.array([0.62, 0.62, 0.58]) * (0.85 + 0.2 * hgt[band][:, None])
    col[hem] *= 0.85
    # faint sweat darkening in the middle (where it was used)
    damp = np.exp(-((x / S - 0.5) / 0.25) ** 2 - ((v - 0.5) / 0.2) ** 2) * 0.12
    col *= (1 - damp[..., None])
    save(col, "towel_col.png")
    hgt = np.where(hem, 0.3, hgt)
    save(height_to_normal(hgt, 5.0), "towel_nrm.png")


# ---------------------------------------------------------------- bottle print
def bottle():
    """u around the bottle, v up the body (0..1 over 0.2 m)."""
    W, H = 1024, 512
    img = Image.new("RGBA", (W, H), (235, 238, 240, 255))
    d = ImageDraw.Draw(img)
    # two printed navy bands and the volume scale, all real text
    d.rectangle([0, 300, W, 330], fill=(25, 45, 110, 255))
    d.rectangle([0, 338, W, 346], fill=(25, 45, 110, 255))
    f = ImageFont.truetype(FONT_COND, 16)
    for i, ml in enumerate((100, 200, 300, 400, 500, 600)):
        yy = 470 - i * 55
        d.line([40, yy, 58, yy], fill=(60, 70, 90, 255), width=2)
        d.text((64, yy - 9), f"{ml}", font=f, fill=(60, 70, 90, 255))
    d.text((520, 360), "620 ml   BPA FREE", font=ImageFont.truetype(FONT_COND, 22), fill=(25, 45, 110, 255))
    arr = np.asarray(img, np.float32) / 255
    n = fbm(H, W, 8, 4, 71)
    arr[..., :3] *= (0.94 + 0.08 * n[..., None])
    save(arr[..., :3], "bottle_col.png")


if __name__ == "__main__":
    grunge(); carbon(); tyre(); bartape(); chain(); saddle(); towel(); bottle()
    print("textures ->", OUT, sorted(os.listdir(OUT)))
