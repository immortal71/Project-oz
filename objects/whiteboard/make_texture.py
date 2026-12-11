"""Generate whiteboard textures (2K): board_written.png, whiteboard_clean.png, board_rough.png.
Fonts: Caveat + Patrick Hand (OFL, google/fonts), DejaVu Sans fallback for math glyphs."""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 2048, 1536
rng = random.Random(7)
CAVEAT = os.path.join(HERE, "fonts/Caveat.ttf")
PATRICK = os.path.join(HERE, "fonts/PatrickHand.ttf")
DEJAVU = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_cmaps = {}

def has(path, ch):
    if path not in _cmaps:
        _cmaps[path] = TTFont(path).getBestCmap()
    return ord(ch) in _cmaps[path]

_fc = {}
def font(path, size):
    k = (path, size)
    if k not in _fc:
        f = ImageFont.truetype(path, size)
        if path == CAVEAT:
            f.set_variation_by_axes([700])
        _fc[k] = f
    return _fc[k]

BLUE = (14, 40, 150)
RED = (170, 20, 26)
BLACK = (22, 24, 30)
GREEN = (20, 120, 70)

def draw_text(layer, x, y, text, size, col, fpath=CAVEAT, jitter=1.0, slope=-0.6):
    """Per-character handwriting: jitter in position, rotation, size; baseline wobble.
    Markup: ^{..} superscript."""
    i = 0
    base_rot = slope + rng.uniform(-0.6, 0.6)
    sup = False
    cx = x
    while i < len(text):
        if text.startswith("^{", i):
            sup = True; i += 2; continue
        if text[i] == "}" and sup:
            sup = False; i += 1; continue
        ch = text[i]; i += 1
        s = int(size * (0.55 if sup else 1.0) * rng.uniform(0.95, 1.05))
        fp = fpath if has(fpath, ch) else DEJAVU
        if fp == DEJAVU:
            s = int(s * 0.78)
        f = font(fp, s)
        if ch == " ":
            cx += s * 0.32; continue
        bb = f.getbbox(ch)
        cw = bb[2] - bb[0]
        pad = s
        tile = Image.new("L", (cw + pad * 2, s * 2 + pad), 0)
        ImageDraw.Draw(tile).text((pad - bb[0], pad // 2), ch, font=f, fill=255)
        rot = base_rot + rng.uniform(-4, 4) * jitter
        tile = tile.rotate(rot, resample=Image.BICUBIC, expand=False)
        dy = rng.uniform(-2, 2) * jitter + math.sin(cx * 0.01) * 2 * jitter
        dy += -size * 0.1 if sup else 0
        dy += size * 0.1 if fp == DEJAVU else 0
        dy += (cx - x) * math.tan(math.radians(slope))
        # marker ink: slight alpha unevenness
        a = np.asarray(tile, dtype=np.float32) / 255.0
        a = np.clip(a * 1.25, 0, 1) * rng.uniform(0.92, 1.0)
        tile = Image.fromarray((a * 255).astype(np.uint8))
        col_img = Image.new("RGBA", tile.size, col + (0,))
        col_img.putalpha(tile)
        layer.alpha_composite(col_img, (int(cx - pad), int(y + dy - pad // 2)))
        cx += cw + s * 0.02 + rng.uniform(-1, 1.5)
    return cx

def stroke(d, pts, col, w=5):
    """Hand-drawn polyline with wobble."""
    out = []
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 12))
        for k in range(n):
            t = k / n
            out.append((x0 + (x1 - x0) * t + rng.uniform(-1.2, 1.2), y0 + (y1 - y0) * t + rng.uniform(-1.2, 1.2)))
    out.append(pts[-1])
    d.line(out, fill=col + (250,), width=w+1, joint="curve")

def circle(d, cx, cy, r, col, w=4):
    pts = []
    start = rng.uniform(0, 6.28)
    for k in range(34):
        t = start + k / 32 * 2 * math.pi
        rr = r * (1 + rng.uniform(-0.04, 0.04))
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    d.line(pts, fill=col + (250,), width=w+1, joint="curve")

def content(layer):
    d = ImageDraw.Draw(layer)
    # ---- Erdos-Straus, big, top-left
    draw_text(layer, 110, 90, "Erdős–Straus: true for all n?", 92, RED, slope=-0.8)
    draw_text(layer, 120, 230, "4/n = 1/x + 1/y + 1/z", 132, BLUE, slope=-0.5)
    stroke(d, [(120, 420), (500, 416), (900, 424), (1040, 418)], BLUE, 5)  # underline
    draw_text(layer, 140, 455, "n ≡ 1 (mod 24) hard cases", 66, BLACK, slope=-0.4)
    draw_text(layer, 140, 545, "Mordell: open only for n ≡ 1, 121, 169,", 48, BLACK, slope=-0.3)
    draw_text(layer, 200, 600, "289, 361, 529 (mod 840)", 48, BLACK, slope=-0.3)
    draw_text(layer, 140, 675, "n = 4k+3:  4/n = 1/(k+1) + 1/(2n(k+1)) + 1/(2n(k+1))", 46, GREEN, slope=-0.3)
    # ---- Ramsey graph sketch, top-right
    gx, gy, gr = 1690, 290, 150
    nodes = []
    for k in range(8):
        t = -math.pi / 2 + k * 2 * math.pi / 8 + rng.uniform(-0.06, 0.06)
        nodes.append((gx + gr * math.cos(t), gy + gr * math.sin(t)))
    # triangle-free edges (bipartite between even/odd + a few) -> C8 + chords of odd length
    edges = [(k, (k + 1) % 8) for k in range(8)] + [(0, 3), (2, 5), (4, 7), (6, 1), (0, 5), (2, 7)]
    for a, b in edges:
        stroke(d, [nodes[a], nodes[b]], BLACK, 4)
    for (x, y) in nodes:
        circle(d, x, y, 15, BLACK, 4)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(240, 240, 238, 255))
    draw_text(layer, 1370, 490, "R(3,10) ∈ {40, 41}?", 72, RED, slope=-0.6)
    draw_text(layer, 1450, 580, "no K₃, no indep. set of 10", 46, BLACK, slope=-0.3)
    # ---- Loss curve, bottom-left
    ox, oy, aw, ah = 190, 1300, 620, 440
    stroke(d, [(ox, oy - ah), (ox, oy)], BLACK, 5)
    stroke(d, [(ox, oy), (ox + aw, oy)], BLACK, 5)
    d.polygon([(ox - 12, oy - ah + 10), (ox, oy - ah - 14), (ox + 12, oy - ah + 10)], fill=BLACK + (230,))
    d.polygon([(ox + aw - 10, oy - 12), (ox + aw + 14, oy), (ox + aw - 10, oy + 12)], fill=BLACK + (230,))
    draw_text(layer, ox + aw - 150, oy + 25, "epoch", 58, BLACK, slope=0)
    draw_text(layer, ox - 140, oy - ah + 30, "loss", 58, BLACK, slope=0)
    tr, va = [], []
    for k in range(60):
        e = k / 59
        x = ox + 20 + e * (aw - 50)
        tr.append((x, oy - 30 - (ah - 80) * math.exp(-4.2 * e) - 12 + rng.uniform(-1.5, 1.5)))
        v = math.exp(-3.6 * e) * 0.92 + 0.08 + 0.22 * max(0, e - 0.55) ** 1.6
        va.append((x, oy - 30 - (ah - 80) * v - 40))
    d.line(tr, fill=BLUE + (235,), width=5, joint="curve")
    d.line(va, fill=RED + (235,), width=5, joint="curve")
    draw_text(layer, ox + aw - 180, oy - 330, "train", 46, BLUE, slope=0)
    draw_text(layer, ox + aw - 180, oy - 270, "val", 46, RED, slope=0)
    # early stopping marker at val minimum
    vi = min(range(len(va)), key=lambda i: -va[i][1])
    vx = va[vi][0]
    for yy in range(int(oy - ah + 60), int(oy), 28):
        d.line([(vx, yy), (vx, yy + 14)], fill=BLACK + (200,), width=3)
    draw_text(layer, vx - 70, oy - ah + 10, "early stop", 40, BLACK, slope=0)
    # ---- Ridge regression, bottom-middle/right
    draw_text(layer, 960, 930, "ridge:", 64, GREEN, slope=-0.4)
    draw_text(layer, 960, 1010, "β = (X^{T}X + λI)^{-1} X^{T}y", 112, BLACK, slope=-0.5)
    draw_text(layer, 990, 1165, "min ‖y − Xβ‖² + λ‖β‖²", 58, BLUE, slope=-0.3)
    # ---- Corner box: MIT MicroMasters (once)
    bx, by = 1450, 1300
    stroke(d, [(bx, by), (bx + 540, by + 3), (bx + 538, by + 185), (bx - 2, by + 182), (bx, by)], RED, 5)
    draw_text(layer, bx + 28, by + 22, "MIT MicroMasters:", 54, RED, slope=-0.2)
    draw_text(layer, bx + 60, by + 100, "Data Science", 54, RED, slope=-0.2)

def ghost_layer():
    """Faint residue of old erased writing (different, plausible content)."""
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_text(g, 1050, 760, "TODO: rerun CV, k = 5", 70, BLUE, slope=-1)
    draw_text(g, 200, 760, "p(x|θ) ∝ exp(−E(x))", 80, BLACK, slope=-0.8)
    draw_text(g, 1350, 120, "∑ 1/k² = π²/6", 74, RED, slope=-0.4)
    draw_text(g, 600, 1420, "PCA → top 50 PCs", 60, BLACK, slope=-0.5)
    a = np.asarray(g, dtype=np.float32)
    a[..., 3] *= 0.075
    g = Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))
    # eraser swipe streaks of grey residue
    s = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(s)
    for _ in range(14):
        x = rng.uniform(0, W); y = rng.uniform(0, H)
        L = rng.uniform(250, 700); ang = math.radians(rng.uniform(-20, 20))
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=(110, 115, 125, 10), width=int(rng.uniform(60, 120)))
    s = s.filter(ImageFilter.GaussianBlur(25))
    g.alpha_composite(s)
    return g

def base_board():
    rs = np.random.RandomState(3)
    base = np.ones((H, W, 3), np.float32) * np.array([0.80, 0.805, 0.81]) * 255
    low = rs.rand(H // 64, W // 64).astype(np.float32)
    low = np.asarray(Image.fromarray((low * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    base *= (0.985 + 0.02 * low)[..., None]
    # slight edge darkening (grime near frame)
    yy, xx = np.mgrid[0:H, 0:W]
    e = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)).astype(np.float32)
    base *= (1 - 0.05 * np.exp(-e / 30))[..., None]
    return Image.fromarray(base.clip(0, 255).astype(np.uint8)).convert("RGBA")

def rough_map():
    rs = np.random.RandomState(11)
    r = np.full((1024, 1024 * 3 // 4), 0.0)
    r = np.full((768, 1024), 0.12, np.float32)
    im = Image.fromarray((r * 255).astype(np.uint8))
    d = ImageDraw.Draw(im)
    for _ in range(26):  # smudges / wipe marks
        x, y = rs.uniform(0, 1024), rs.uniform(0, 768)
        rad = rs.uniform(25, 110)
        d.ellipse([x - rad, y - rad * rs.uniform(0.4, 1), x + rad, y + rad], fill=int(255 * rs.uniform(0.22, 0.38)))
    for _ in range(10):  # fingerprints-ish small blobs near bottom (tray)
        x, y = rs.uniform(80, 950), rs.uniform(620, 760)
        rad = rs.uniform(8, 16)
        d.ellipse([x - rad, y - rad * 1.3, x + rad, y + rad * 1.3], fill=int(255 * 0.32))
    im = im.filter(ImageFilter.GaussianBlur(14))
    n = rs.rand(768, 1024).astype(np.float32) * 0.03
    a = np.asarray(im, np.float32) / 255 + n
    Image.fromarray((a.clip(0, 1) * 255).astype(np.uint8)).save(os.path.join(HERE, "board_rough.png"))

def main():
    base = base_board()
    ghost = ghost_layer()
    clean = base.copy(); clean.alpha_composite(ghost)
    clean.convert("RGB").save(os.path.join(HERE, "whiteboard_clean.png"))
    ink = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    content(ink)
    ink = ink.filter(ImageFilter.GaussianBlur(0.6))
    full = clean.copy(); full.alpha_composite(ink)
    full.convert("RGB").save(os.path.join(HERE, "board_written.png"))
    rough_map()

if __name__ == "__main__":
    main()
