"""Texture generation for the avatar (PIL + numpy). All outputs are sRGB PNGs unless named *_normal / *_rough."""
import json, os, math
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

R = "/home/user/project-oz/refs/face/"
rng = np.random.default_rng(11)


def s2l(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def l2s(c):
    c = np.clip(np.asarray(c, float), 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hull(pts):
    pts = sorted(map(tuple, pts))
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def blur(a, r):
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8)) if a.dtype != np.uint8 else Image.fromarray(a)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float) / 255.0


def fblur(a, r):
    """float blur via 16-bit trick (two 8-bit channels would be overkill; scale to 0..1 first)."""
    mn, mx = a.min(), a.max()
    n = (a - mn) / max(mx - mn, 1e-6)
    im = Image.fromarray((n * 65535).astype(np.uint16).astype(np.int32), mode="I")
    # PIL can't gaussian-blur mode I; downsample + upsample instead (low frequencies only)
    h, w = a.shape
    sm = Image.fromarray((n * 255).astype(np.uint8)).resize((max(w // 16, 1), max(h // 16, 1)), Image.BILINEAR)
    sm = sm.filter(ImageFilter.GaussianBlur(max(r / 16, 1))).resize((w, h), Image.BICUBIC)
    return np.asarray(sm, float) / 255.0 * (mx - mn) + mn


def prepare_photos(cams, TEX):
    out_skin = []
    for ci, cm in enumerate(cams):
        name = cm["name"]; dst = os.path.join(TEX, f"photo_{ci}.png")
        im = np.asarray(Image.open(name).convert("RGB"), float) / 255.0
        h, w = im.shape[:2]
        lm = np.array(cm["lm"])
        # face region: convex hull of all landmarks, shrunk 3% toward centre, feathered
        hl = np.array(hull(lm)); cen = lm.mean(0); hl = cen + (hl - cen) * (0.95 if ci == 0 else 0.9)
        m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon([tuple(p) for p in hl], fill=255)
        mask = np.asarray(m.filter(ImageFilter.GaussianBlur(w * 0.012)), float) / 255.0
        L = im.mean(2)
        # skin reference from both cheeks (mediapipe 50 / 280 = cheek centres) and forehead centre (151)
        samp = []
        for li in (50, 280, 205, 425):
            x, y = lm[li].astype(int); r = int(w * 0.02)
            samp.append(im[y - r:y + r, x - r:x + r].reshape(-1, 3))
        samp = np.concatenate(samp); med = np.median(samp, 0); Lmed = med.mean()
        # hair over the forehead: dark pixels above the brows -> masked out (the 3D hair covers there)
        brow_y = min(lm[105][1], lm[334][1]) - h * 0.005
        yy = np.arange(h)[:, None] * np.ones((1, w))
        hair = ((L < Lmed * 0.62) & (yy < brow_y)).astype(float)
        hair = blur(np.clip(np.asarray(Image.fromarray((hair * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(15)), float) / 255, 0, 1), w * 0.006)
        sky = np.clip((im[..., 0] - im[..., 2] - 0.06) / 0.08, 0, 1) * np.clip((Lmed * 1.3 - L) / 0.08, 0, 1)
        sky = blur(sky, w * 0.004)
        alpha = np.clip((mask - 0.35) / 0.5, 0, 1) ** 1.5 * (1 - hair) * sky
        # de-light: divide out low-frequency luminance (photo lighting) inside the face, keep detail (stubble, mole, lips)
        lin = s2l(im); Ll = lin.mean(2)
        num = fblur(Ll * mask, w * 0.06); den = fblur(mask, w * 0.06) + 1e-3
        low = np.clip(num / den, 1e-3, 1)
        target = s2l(med).mean()
        ratio = np.clip(target / low, 0.6, 1.5) ** 0.85
        lin = lin * ratio[..., None] * 0.58
        # boost fine detail (stubble, moustache, brows, mole) that the flat albedo would otherwise lose
        Lc = lin.mean(2); loc = np.stack([fblur(lin[..., k], w * 0.025) for k in range(3)], 2)
        lin = np.clip(loc + (lin - loc) * 1.8, 0, 1)
        # neutralise the bluish evening sky cast toward the reference skin hue
        lin_med = s2l(med) * 0.58
        out_skin.append(lin_med)
        rgba = np.dstack([l2s(lin), alpha])
        Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA").save(dst)
    skin = np.mean(out_skin, 0)
    json.dump({"skin_lin": [float(x) for x in skin]}, open(os.path.join(TEX, "skin_ref.json"), "w"))
    print("skin ref linear", skin, "srgb", l2s(skin))


def postprocess_head(path, skin):
    pass


def skin_rough(dst, albedo_path):
    a = np.asarray(Image.open(albedo_path).convert("L"), float) / 255
    n = rng.normal(0, 1, (256, 256)); n = np.asarray(Image.fromarray(((n - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize(a.shape[::-1], Image.BICUBIC), float) / 255
    r = 0.56 + 0.08 * (n - 0.5) + 0.12 * np.clip(0.35 - a, 0, 1)
    Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).save(dst)


def body_albedo(dst, skin_lin, nails, toenails, size=2048):
    if os.path.exists(dst): return
    base = np.ones((size, size, 3)) * np.array(skin_lin)
    n = rng.normal(0, 1, (128, 128, 1)); n = np.asarray(Image.fromarray(((n[..., 0] - n.min()) / np.ptp(n) * 255).astype(np.uint8)).resize((size, size), Image.BICUBIC), float)[..., None] / 255
    base *= 0.92 + 0.16 * n
    for f in (nails, toenails):
        mk = np.asarray(Image.open(f).convert("L").resize((size, size)).filter(ImageFilter.GaussianBlur(1.5)), float)[..., None] / 255
        nail = np.array(skin_lin) * np.array([1.55, 1.35, 1.35]) + 0.02
        base = base * (1 - mk) + nail * mk
    Image.fromarray((l2s(base) * 255).astype(np.uint8)).save(dst)


def strokes_texture(dst, size, n, length, ang_fn, color, width=1, alpha=220, bg_alpha=0, v_along=False):
    w, h = size
    im = Image.new("RGBA", (w * 2, h * 2), (*color, bg_alpha)); dr = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rng.uniform(0, w * 2), rng.uniform(0, h * 2)
        a = ang_fn(x / (w * 2), y / (h * 2)); L = length * rng.uniform(0.6, 1.2) * 2
        pts = [(x, y)]
        for t in range(1, 6):
            aa = a + 0.06 * t * rng.normal()
            pts.append((pts[-1][0] + math.cos(aa) * L / 5, pts[-1][1] + math.sin(aa) * L / 5))
        c = tuple(int(cc * rng.uniform(0.8, 1.3)) for cc in color)
        dr.line(pts, fill=(*c, int(alpha * rng.uniform(0.6, 1))), width=width * 2)
    return im.resize((w, h), Image.LANCZOS)


def brow_texture(dst):
    if os.path.exists(dst): return
    # card: u across brow (lower->upper), v along brow (medial->lateral). Hairs point lateral and slightly up.
    w, h = 128, 512
    im = Image.new("RGBA", (w * 2, h * 2), (22, 15, 11, 0)); dr = ImageDraw.Draw(im)
    for _ in range(1600):
        v = rng.uniform(0, 1); u = rng.normal(0.5, 0.17)
        dens = math.sin(math.pi * min(max(v * 1.05, 0), 1)) ** 0.5
        if rng.uniform() > dens or not 0.05 < u < 0.95: continue
        x, y = u * w * 2, v * h * 2
        ang = math.radians(rng.normal(70 if v > 0.25 else 100, 12))  # medial hairs point up, lateral along
        L = rng.uniform(14, 30)
        c = int(rng.uniform(8, 20))
        dr.line([(x, y), (x + math.cos(ang) * L * 0.5, y + math.sin(ang) * L)], fill=(c, int(c * 0.75), int(c * 0.6), int(rng.uniform(190, 255))), width=3)
    im.resize((w, h), Image.LANCZOS).save(dst)


def lash_texture(dst):
    if os.path.exists(dst): return
    w, h = 512, 128  # u along lid, v root->tip
    im = Image.new("RGBA", (w * 2, h * 2), (12, 9, 8, 0)); dr = ImageDraw.Draw(im)
    for _ in range(320):
        x = rng.uniform(0, w * 2); L = rng.uniform(0.5, 0.95) * h * 2; bend = rng.normal(0, 10)
        pts = [(x + bend * (t / 6) ** 2 + rng.normal(0, 1), t / 6 * L) for t in range(7)]
        dr.line(pts, fill=(10, 8, 7, int(rng.uniform(120, 220))), width=2)
    im.resize((w, h), Image.LANCZOS).save(dst)


def hair_texture(dst, variants=4, size=1024):
    """Strand-card texture. Each column variant: u across the clump card, v root(0) -> tip(1).
    Colour: near-black roots, warm dark-brown mid, slightly lighter tips; alpha = strands, tapering at the tip."""
    if os.path.exists(dst): return
    W = size // variants
    img = np.zeros((size, size, 4))
    vv = np.linspace(0, 1, size)[:, None]  # image row 0 = top = v=1 in Blender UV -> flip at the end
    for k in range(variants):
        col = np.zeros((size, W, 4))
        ns = rng.integers(22, 34)
        for s in range(ns):
            u0 = rng.uniform(0.06, 0.94) * W; amp = rng.uniform(0.5, 3); fr = rng.uniform(2, 6); ph = rng.uniform(0, 6.28)
            tip = rng.uniform(0.75, 1.0); wpx = rng.uniform(1.6, 3.2)
            x = u0 + amp * np.sin(vv[:, 0] * fr * 6.28 + ph) + (rng.uniform(-6, 6) * vv[:, 0] ** 2)
            xs = np.arange(W)[None, :]
            d = np.abs(xs - x[:, None])
            a = np.clip(1 - d / wpx, 0, 1) * (vv < tip) * np.clip((tip - vv) / 0.08, 0, 1)
            light = rng.uniform(0.8, 1.35)
            c_root = np.array([0.006, 0.0045, 0.0038]); c_tip = np.array([0.034, 0.022, 0.015]) * light
            t = np.clip(vv, 0, 1) ** 1.3
            c = (c_root * (1 - t) + c_tip * t)[:, None, :] * np.ones((1, W, 1))
            col[..., :3] = col[..., :3] * (1 - a[..., None]) + c * a[..., None]
            col[..., 3] = np.maximum(col[..., 3], a * rng.uniform(0.75, 1))
        # fill colour under transparent pixels so mip-maps don't bleed white
        empty = col[..., 3] < 0.02
        col[..., 0][empty] = 0.02; col[..., 1][empty] = 0.014; col[..., 2][empty] = 0.01
        img[:, k * W:(k + 1) * W] = col
    rgb = l2s(img[..., :3]); out = np.dstack([rgb, img[..., 3]])[::-1]
    Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA").save(dst)


def scalp_texture(dst, size=1024):
    if os.path.exists(dst): return
    im = strokes_texture(dst, (size, size), 9000, 22, lambda u, v: math.radians(90 + 25 * math.sin(u * 30)), (10, 8, 6), 1, 255, 255)
    a = np.asarray(im, float) / 255
    base = np.array([0.018, 0.013, 0.010])
    rgb = a[..., :3] * 0.5 + base * 0.5
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(dst)
