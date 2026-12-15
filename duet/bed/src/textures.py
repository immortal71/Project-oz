"""Generate tileable PBR fabric and oak textures for the bed (numpy + Pillow).

Run:  python src/textures.py   (writes into ../tex/)
Every map tiles seamlessly because all noise is built in the frequency domain
(FFT of white noise), so it is periodic by construction.
"""
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "tex")
os.makedirs(OUT, exist_ok=True)


def pnoise(n, scale, rng, aniso=(1.0, 1.0)):
    """Periodic gaussian-filtered noise in [-1, 1]. scale = feature size in px."""
    w = rng.standard_normal((n, n))
    f = np.fft.fftfreq(n)
    fy, fx = np.meshgrid(f, f, indexing="ij")
    r2 = (fx * aniso[0]) ** 2 + (fy * aniso[1]) ** 2
    k = np.exp(-r2 * (np.pi * scale) ** 2)
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * k))
    out -= out.mean()
    return out / (np.abs(out).max() + 1e-9)


def srgb(c):
    return np.asarray(c, dtype=np.float64)


def height_to_normal(h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5
    nx, ny, nz = -gx * strength, gy * strength, np.ones_like(h)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / l, ny / l, nz / l], -1)
    return ((n * 0.5 + 0.5) * 255).round().clip(0, 255).astype(np.uint8)


def save(arr, name, quality=None):
    p = os.path.join(OUT, name)
    img = Image.fromarray(arr)
    if name.endswith(".jpg"):
        img.convert("RGB").save(p, quality=quality or 92, subsampling=0)
    else:
        img.save(p, optimize=True)
    return p


def weave(n, period, rng, slub=0.0, irregular=0.12):
    """Plain-weave height field. period = threads repeat in px (must divide n)."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    nt = n // period
    # per-thread jitter, thickness and tone (periodic because counts tile n)
    warp_w = 1 + irregular * 0.5 * rng.standard_normal(nt)
    weft_w = 1 + irregular * 0.5 * rng.standard_normal(nt)
    wi = (x // period).astype(int) % nt
    ti = (y // period).astype(int) % nt
    fu = (x % period) / period
    fv = (y % period) / period
    # slubs: thickness swelling along each thread (linen character)
    s_warp = 1 + slub * np.clip(pnoise(n, period * 6, rng, (6.0, 0.15)), 0, None)
    s_weft = 1 + slub * np.clip(pnoise(n, period * 6, rng, (0.15, 6.0)), 0, None)
    cross_u = np.clip(1 - ((fu - 0.5) * 2 / (0.92 * warp_w[wi] * s_warp)) ** 2, 0, 1) ** 0.6
    cross_v = np.clip(1 - ((fv - 0.5) * 2 / (0.92 * weft_w[ti] * s_weft)) ** 2, 0, 1) ** 0.6
    parity = ((wi + ti) % 2) * 2 - 1
    # undulation: warp rises where it passes over the weft
    und_warp = 0.5 + 0.5 * parity * np.cos(np.pi * (fv - 0.5) * 2 * 0.5) * np.sign(1)
    und_weft = 0.5 - 0.5 * parity * np.cos(np.pi * (fu - 0.5) * 2 * 0.5)
    hw = cross_u * (0.55 + 0.45 * und_warp)
    hf = cross_v * (0.55 + 0.45 * und_weft)
    h = np.maximum(hw, hf)
    tone = np.where(hw >= hf, 1 + 0.012 * rng.standard_normal(nt)[wi], 1 + 0.012 * rng.standard_normal(nt)[ti])
    fibre = pnoise(n, 1.2, rng) * 0.15 + pnoise(n, period * 0.4, rng, (3, 0.3)) * 0.1
    return h + fibre * 0.25, tone, fibre


def fabric(name, n, period, color, rough, slub, strength, rng, extra_h=None, cover=True):
    h, tone, fibre = weave(n, period, rng, slub=slub)
    big = pnoise(n, n / 6, rng) * 0.04 + pnoise(n, n / 24, rng) * 0.03
    lum = (0.86 + 0.14 * np.clip(h, 0, 1.2)) * tone * (1 + big) * (1 + 0.04 * fibre)
    if extra_h is not None:
        lum = lum * (1 + 0.06 * np.clip(extra_h, -1, 1))
        h = h + extra_h
    col = srgb(color)[None, None, :] * lum[..., None]
    save((col * 255).clip(8, 235).astype(np.uint8), f"{name}_basecolor.jpg")
    save(height_to_normal(h, strength), f"{name}_normal.png")
    r = np.clip(rough + 0.06 * pnoise(n, 3, rng) - 0.05 * (h - 0.5), 0.3, 1.0)
    rgb = np.stack([np.zeros_like(r), r, np.zeros_like(r)], -1)  # glTF: roughness in G
    save((rgb * 255).astype(np.uint8), f"{name}_rough.jpg")


def waffle_height(n, cell, rng):
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    fu = (x % cell) / cell
    fv = (y % cell) / cell
    ridge_u = np.exp(-((fu - 0.0) ** 2) / 0.008) + np.exp(-((fu - 1.0) ** 2) / 0.008)
    ridge_v = np.exp(-((fv - 0.0) ** 2) / 0.008) + np.exp(-((fv - 1.0) ** 2) / 0.008)
    pocket = -0.6 * np.sin(np.pi * fu) * np.sin(np.pi * fv)
    return 0.9 * np.maximum(ridge_u, ridge_v) + pocket + 0.05 * pnoise(n, cell / 2, rng)


def oak(n, rng):
    """Flat-sawn white oak, grain along V (image rows = length of the board)."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float64)
    warp = pnoise(n, n / 6, rng, (1.0, 3.0)) * 30 + pnoise(n, n / 40, rng, (1.0, 6.0)) * 6
    rings = np.sin((x + warp) / n * 2 * np.pi * 36) * 0.5 + 0.5
    rings = rings ** 7.0 + 0.35 * (np.sin((x + warp * 1.3) / n * 2 * np.pi * 108) * 0.5 + 0.5) ** 4
    streak = pnoise(n, 1.5, rng, (1.0, 40.0)) * 0.5 + 0.5
    pores = np.clip(pnoise(n, 1.0, rng, (1.0, 20.0)), 0, None)  # long open pores
    rays = np.clip(pnoise(n, 2.0, rng, (1.0, 2.5)), 0.6, 1) - 0.6  # medullary flecks
    figure = pnoise(n, n / 10, rng, (1.0, 3.0)) * 0.08
    base = srgb((0.70, 0.54, 0.37))
    dark = srgb((0.47, 0.33, 0.20))
    t = np.clip(rings * 0.5 + pores * 0.5 + streak * 0.18 + figure, 0, 1)[..., None]
    col = base * (1 - t) + dark * t
    col = col * (1 + rays[..., None] * 0.6)
    save((col * 255).clip(8, 235).astype(np.uint8), "oak_basecolor.jpg")
    h = -pores * 0.8 - rings * 0.15 + rays * 0.3
    save(height_to_normal(h, 1.5), "oak_normal.png")
    r = np.clip(0.48 + 0.08 * pnoise(n, 40, rng, (1.0, 4.0)) + pores * 0.25, 0.3, 0.9)
    rgb = np.stack([np.zeros_like(r), r, np.zeros_like(r)], -1)
    save((rgb * 255).astype(np.uint8), "oak_rough.jpg")


if __name__ == "__main__":
    rng = np.random.default_rng(20261215)
    # Oat washed linen duvet: coarse, slubby, visible weave. 2048 hero map.
    fabric("linen_oat", 2048, 8, (0.74, 0.66, 0.54), 0.9, slub=0.35, strength=3.0, rng=rng)
    # White cotton percale for pillowcases and fitted sheet.
    fabric("cotton_white", 1024, 4, (0.86, 0.85, 0.82), 0.82, slub=0.05, strength=2.0, rng=rng)
    # Sage waffle-weave throw: fine weave plus 1.2 cm waffle cells.
    wh = waffle_height(1024, 64, rng)
    fabric("waffle_sage", 1024, 4, (0.50, 0.58, 0.48), 0.93, slub=0.1, strength=4.0, rng=rng, extra_h=wh * 1.4)
    oak(1024, rng)
    print("textures written to", os.path.abspath(OUT))
