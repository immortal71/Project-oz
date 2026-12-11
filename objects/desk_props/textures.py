"""Texture generators for the desk props (numpy + PIL, deterministic seeds).
Run standalone or imported from build.py. All outputs go to ./tex/.
"""
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FONTS = os.path.join(HERE, "fonts")
os.makedirs(TEX, exist_ok=True)


def noise(h, w, scale, rng, octaves=4, persist=0.5):
    """Fractal value noise in [0,1], shape (h,w). scale = cells across the base octave."""
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cells = max(2, int(scale * (2 ** o)))
        g = rng.random((cells, max(2, int(cells * w / h)))).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(im, np.float32) / 255.0
        tot += amp
        amp *= persist
    out /= tot
    return (out - out.min()) / max(1e-6, out.max() - out.min())


def save_gray(a, name):
    p = os.path.join(TEX, name)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "L").save(p)
    return p


def save_rgb(a, name):
    p = os.path.join(TEX, name)
    Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGB").save(p)
    return p


def scratches(img, rng, n, length, val, width=1):
    d = ImageDraw.Draw(img)
    w, h = img.size
    for _ in range(n):
        x, y = rng.random() * w, rng.random() * h
        a = rng.random() * math.pi
        L = length * (0.3 + rng.random())
        # slightly curved scratch made of 4 segments
        pts = []
        for k in range(5):
            t = k / 4
            pts.append((x + math.cos(a + 0.15 * t) * L * t, y + math.sin(a + 0.15 * t) * L * t))
        d.line(pts, fill=int(val * 255), width=width)


# ---------------------------------------------------------------- Rubik's cube
def cube_textures():
    rng = np.random.default_rng(11)
    n = noise(1024, 1024, 6, rng)
    base = 0.16 + 0.06 * n
    img = Image.fromarray((base * 255).astype(np.uint8), "L")
    scratches(img, rng, 140, 60, 0.42, 1)
    scratches(img, rng, 25, 120, 0.34, 2)
    a = np.asarray(img, np.float32) / 255
    # a few greasy thumb smudges (smoother = lower roughness halo is unrealistic; grease is rougher on gloss)
    yy, xx = np.mgrid[0:1024, 0:1024]
    for _ in range(10):
        cx, cy, r = rng.random() * 1024, rng.random() * 1024, 40 + rng.random() * 70
        m = np.exp(-(((xx - cx) / r) ** 2 + ((yy - cy) / (r * 1.3)) ** 2))
        a = a + 0.12 * m * noise(1024, 1024, 40, rng, 2)
    save_gray(a, "cube_sticker_rough.png")
    n2 = noise(512, 512, 5, rng)
    img2 = Image.fromarray(((0.30 + 0.10 * n2) * 255).astype(np.uint8), "L")
    scratches(img2, rng, 60, 40, 0.55, 1)
    save_gray(np.asarray(img2, np.float32) / 255, "cube_body_rough.png")


# ---------------------------------------------------------------- planarian
# Worm outline in mm, tail at x=0, heads towards +x. Shared with the mesh builder.
def _catmull(pts, n=6, closed=True):
    pts = np.asarray(pts, float)
    out = []
    N = len(pts)
    for i in range(N if closed else N - 1):
        p0, p1, p2, p3 = pts[(i - 1) % N], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    return np.array(out)


def worm_heads():
    """Return list of (tip, axis_unit, eye positions) for the two heads, in mm."""
    heads = []
    for s in (+1, -1):
        ang = math.radians(24) * s
        d = np.array([math.cos(ang), math.sin(ang)])
        base = np.array([9.6, 0.0]) + d * 2.4      # neck end / head base
        tip = base + d * 3.6
        eye_c = base + d * 1.55
        nrm = np.array([-d[1], d[0]])
        eyes = [eye_c + nrm * 0.42, eye_c - nrm * 0.42]
        heads.append((tip, d, eyes, base))
    return heads


def worm_outline():
    """Closed outline (counter-clockwise) of a two-headed Dugesia, mm."""
    pts = []
    # tail tip and right-hand (y<0) flank
    flank = [(0.0, 0.0), (0.8, -0.45), (2.5, -0.95), (5.0, -1.25), (7.5, -1.3), (9.0, -1.25)]
    pts += flank
    heads = worm_heads()
    # lower head (s=-1)
    for idx in (1, 0):
        tip, d, eyes, base = heads[idx]
        nrm = np.array([-d[1], d[0]])
        neck = base - d * 0.6
        # outer side of this head is -nrm for lower head (s=-1), +nrm for upper
        outer = -nrm if idx == 1 else nrm
        inner = -outer
        hp = [
            neck + outer * 0.78,
            base + d * 0.75 + outer * 0.72,   # notch below auricle
            base + d * 1.25 + outer * 1.18,   # auricle point
            base + d * 1.75 + outer * 0.86,
            base + d * 2.65 + outer * 0.48,
            tip,                               # snout (blunt triangle)
            base + d * 2.65 + inner * 0.48,
            base + d * 1.75 + inner * 0.86,
            base + d * 1.25 + inner * 1.18,
            base + d * 0.75 + inner * 0.72,
            neck + inner * 0.7,
        ]
        if idx == 1:
            pts += [tuple(p) for p in hp]
            pts += [(9.55, 0.0)]  # crotch of the Y
        else:
            pts += [tuple(p) for p in hp]
    pts += [(9.0, 1.25), (7.5, 1.3), (5.0, 1.25), (2.5, 0.95), (0.8, 0.45)]
    return _catmull(pts, 5)


def poly_sdf(P, poly):
    """Signed distance from points P (N,2) to closed polygon (negative inside)."""
    A = poly
    B = np.roll(poly, -1, axis=0)
    d = np.full(len(P), np.inf)
    inside = np.zeros(len(P), bool)
    for a, b in zip(A, B):
        ab = b - a
        ap = P - a
        t = np.clip((ap @ ab) / (ab @ ab), 0, 1)
        q = a + t[:, None] * ab
        d = np.minimum(d, np.hypot(*(P - q).T))
        cond = ((a[1] > P[:, 1]) != (b[1] > P[:, 1]))
        xint = (b[0] - a[0]) * (P[:, 1] - a[1]) / (b[1] - a[1] + 1e-12) + a[0]
        inside ^= cond & (P[:, 0] < xint)
    return np.where(inside, -d, d)


WORM_BOUNDS = (-0.5, 15.5, -5.0, 5.0)  # x0,x1,y0,y1 mm -> UV 0..1


def worm_texture():
    rng = np.random.default_rng(5)
    W, H = 1024, 640
    x0, x1, y0, y1 = WORM_BOUNDS
    xs = np.linspace(x0, x1, W)
    ys = np.linspace(y1, y0, H)  # image row 0 = top = y1
    X, Y = np.meshgrid(xs, ys)
    P = np.stack([X.ravel(), Y.ravel()], 1)
    sdf = poly_sdf(P, worm_outline()).reshape(H, W)
    inside = np.clip(-sdf / 0.5, 0, 1)
    # dorsal pigment: brown-grey with dense dark speckles (D. japonica has a mottled dorsum)
    sp1 = noise(H, W, 60, rng, 3)
    sp2 = noise(H, W, 140, rng, 2)
    speck = np.clip((sp1 * 0.6 + sp2 * 0.4 - 0.45) * 3.5, 0, 1)
    base = np.array([0.36, 0.27, 0.19])
    dark = np.array([0.12, 0.085, 0.06])
    col = base[None, None] * (1 - speck[..., None]) + dark[None, None] * speck[..., None]
    # mid-dorsal darker stripe and paler margins
    stripe = np.exp(-(Y / 0.45) ** 2) * (X < 9.6)
    col = col * (1 - 0.35 * stripe[..., None])
    margin = np.clip(1 - (-sdf) / 0.35, 0, 1)
    col = col * (1 - margin[..., None]) + np.array([0.55, 0.47, 0.38]) * margin[..., None]
    # eyes: unpigmented white patch + black eye cup facing inward
    for tip, d, eyes, base_pt in worm_heads():
        nrm = np.array([-d[1], d[0]])
        for k, e in enumerate(eyes):
            r2 = (X - e[0]) ** 2 + (Y - e[1]) ** 2
            halo = np.exp(-r2 / (0.28 ** 2))
            col = col * (1 - 0.85 * halo[..., None]) + np.array([0.80, 0.76, 0.68]) * 0.85 * halo[..., None]
            # black pigment cup offset towards the midline of the head
            c = e - nrm * (0.07 if k == 0 else -0.07)
            cup = np.clip(1.6 - np.sqrt((X - c[0]) ** 2 + (Y - c[1]) ** 2) / 0.13, 0, 1)
            col = col * (1 - cup[..., None]) + np.array([0.03, 0.03, 0.035]) * cup[..., None]
        # auricles slightly paler (chemosensory, less pigmented)
        for sgn in (1, -1):
            a = base_pt + d * 1.25 + nrm * sgn * 1.0
            m = np.exp(-((X - a[0]) ** 2 + (Y - a[1]) ** 2) / (0.3 ** 2))
            col = col * (1 - 0.5 * m[..., None]) + np.array([0.58, 0.5, 0.42]) * 0.5 * m[..., None]
    # outside the worm: margin colour (so bleeding mips look right)
    col = col * inside[..., None] + np.array([0.5, 0.42, 0.34]) * (1 - inside[..., None])
    save_rgb(col, "worm_albedo.png")


# ---------------------------------------------------------------- glass smudges
def glass_textures():
    rng = np.random.default_rng(21)
    W, H = 1024, 512
    n = noise(H, W, 8, rng, 3)
    a = 0.02 + 0.02 * n
    yy, xx = np.mgrid[0:H, 0:W]
    # fingerprints: elliptical patches with ridge rings
    for _ in range(7):
        cx, cy = rng.random() * W, (0.2 + 0.6 * rng.random()) * H
        rx, ry = 22 + rng.random() * 14, 30 + rng.random() * 16
        q = np.sqrt(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2)
        ridges = 0.5 + 0.5 * np.sin(q * 38 + rng.random() * 6)
        m = np.clip(1.2 - q, 0, 1) ** 1.5
        a = a + m * (0.10 + 0.12 * ridges)
    # dried water line marks low on the outside
    a = a + 0.05 * np.exp(-((yy - H * 0.9) / 6) ** 2) * noise(H, W, 30, rng, 2)
    save_gray(np.clip(a, 0, 1), "jar_glass_rough.png")


def tape_label(text="D. japonica 2H"):
    rng = np.random.default_rng(3)
    W, H = 640, 256
    n = noise(H, W, 30, rng, 3)
    crepe = noise(H, W * 4, 200, rng, 1)[:, ::4]  # streaky crepe paper
    base = np.array([0.86, 0.80, 0.63])
    col = base[None, None] * (0.93 + 0.07 * n[..., None]) * (0.96 + 0.04 * crepe[..., None])
    img = Image.fromarray((col * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    font = ImageFont.truetype(os.path.join(FONTS, "Caveat.ttf"), 118)
    font.set_variation_by_axes([600])
    # marker ink, slight baseline drift: draw word by word
    x, y = 26, 40
    for i, word in enumerate(text.split(" ")):
        d.text((x, y + (i * 5)), word, font=font, fill=(28, 30, 42))
        x += d.textlength(word + " ", font=font) - 4
    img = img.filter(ImageFilter.GaussianBlur(0.8))
    p = os.path.join(TEX, "label_albedo.png")
    img.save(p)
    return p


# ---------------------------------------------------------------- sticky notes
NOTE_TEXTS = [
    ("fix holdout\ndedup", (0.98, 0.88, 0.40), (30, 40, 110)),          # canary yellow, blue ballpoint
    ("Hit@3\n0.975!!", (0.99, 0.80, 0.80), (24, 24, 30)),                # pastel pink, black marker
    ("email\nBrown lab", (0.72, 0.87, 0.93), (30, 40, 110)),             # pastel blue, blue ballpoint
]


def note_texture(i):
    text, paper, ink = NOTE_TEXTS[i]
    rng = np.random.default_rng(100 + i)
    S = 1024
    fib = noise(S, S, 90, rng, 2)
    blot = noise(S, S, 5, rng, 3)
    col = np.array(paper)[None, None] * (0.95 + 0.04 * fib[..., None] + 0.03 * blot[..., None])
    # adhesive strip on the back shows through as a slightly darker band at the top 18%
    yy = np.mgrid[0:S, 0:S][0] / S
    col = col * (1 - 0.025 * (yy < 0.19)[..., None])
    img = Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8), "RGB")
    d = ImageDraw.Draw(img)
    fname = "Caveat.ttf" if i != 1 else "NanumPen.ttf"
    size = 205 if i != 1 else 260
    font = ImageFont.truetype(os.path.join(FONTS, fname), size)
    if fname == "Caveat.ttf":
        font.set_variation_by_axes([480 if i == 0 else 520])
    lines = text.split("\n")
    y = 210
    for k, line in enumerate(lines):
        x = 95 + k * 25 + rng.integers(-10, 10)
        # handwriting: each word nudged a little on the baseline and in size
        for w_ in line.split(" "):
            layer = Image.new("L", (S, S), 0)
            ld = ImageDraw.Draw(layer)
            ld.text((x, y + rng.integers(-8, 8)), w_, font=font, fill=255)
            layer = layer.rotate(float(rng.uniform(-3, 3)) - 2.5, center=(x, y + size // 2), resample=Image.BICUBIC)
            img.paste(Image.new("RGB", (S, S), ink), (0, 0), layer)
            x += d.textlength(w_ + " ", font=font)
        y += int(size * 0.92)
    if i == 1:  # double underline under the score
        for k in range(2):
            yy0 = y - 20 + k * 30
            pts = [(110 + t * 7.2, yy0 + 6 * math.sin(t * 0.09) + k * 3 - t * 0.12) for t in range(0, 110, 2)]
            d.line(pts, fill=ink, width=12 - k * 2)
    if i == 0:  # a check-box doodle at the left
        d.rounded_rectangle((60, 760, 150, 850), radius=8, outline=ink, width=9)
    img = img.filter(ImageFilter.GaussianBlur(1.0))
    p = os.path.join(TEX, f"note{i}_albedo.png")
    img.save(p)
    return p


# ---------------------------------------------------------------- wood (pen cup + preview desk)
def wood(name, W, H, light, dark, seed, rings=9.0, rough_base=0.45):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    warp = noise(H, W, 3, rng, 3) * 18 + noise(H, W, 12, rng, 2) * 3
    fine = noise(H, W * 8, 160, rng, 1)[:, ::8]
    t = (xx / W) * rings * 2 * math.pi + warp
    grain = 0.5 + 0.5 * np.sin(t)
    grain = grain ** 3
    m = np.clip(0.55 * grain + 0.25 * fine + 0.2 * noise(H, W, 8, rng, 2), 0, 1)
    col = np.array(light)[None, None] * (1 - m[..., None]) + np.array(dark)[None, None] * m[..., None]
    save_rgb(col, name + "_albedo.png")
    save_gray(rough_base + 0.15 * m + 0.05 * fine, name + "_rough.png")


def mug_textures():
    rng = np.random.default_rng(8)
    # inner wall: u = angle, v = height (0 bottom .. 1 rim)
    W, H = 1024, 512
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - yy / H
    glaze = np.array([0.86, 0.84, 0.79])
    wob = noise(H, W, 6, rng, 3) - 0.5
    col = np.ones((H, W, 3)) * glaze
    stain = np.array([0.52, 0.36, 0.20])
    # recent dried line just above the coffee (coffee surface sits at v=COFFEE_V)
    def ring(vc, width, strength, tint):
        vv = vc + 0.012 * wob
        edge = np.exp(-((v - vv) / width) ** 2)
        haze = np.clip((vv - v) / 0.25, 0, 1) * 0.35
        m = np.clip(edge + haze * (v < vv), 0, 1) * strength
        return col * (1 - m[..., None]) + tint * m[..., None]
    col = ring(0.705, 0.006, 0.75, stain)     # sharp tidemark
    col = ring(0.80, 0.004, 0.35, stain * 1.15)  # older, fainter ring from a fuller cup
    col = ring(0.56, 0.005, 0.5, stain)       # under the coffee, invisible but consistent
    speck = noise(H, W, 120, rng, 1)
    col = col * (0.985 + 0.015 * speck[..., None])
    save_rgb(col, "mug_inner_albedo.png")
    # glaze roughness (used for both inner and outer)
    r = 0.07 + 0.05 * noise(512, 512, 10, rng, 3)
    img = Image.fromarray((r * 255).astype(np.uint8), "L")
    scratches(img, rng, 30, 50, 0.22, 1)
    save_gray(np.asarray(img, np.float32) / 255, "mug_glaze_rough.png")
    # outer glaze albedo: off-white with faint iron speckle, typical stoneware
    W2 = 512
    o = np.ones((W2, W2, 3)) * glaze
    sp = noise(W2, W2, 200, rng, 1)
    dots = (sp > 0.93).astype(np.float32)
    o = o * (1 - 0.45 * dots[..., None]) + np.array([0.42, 0.33, 0.25]) * 0.45 * dots[..., None]
    o = o * (0.985 + 0.02 * noise(W2, W2, 6, rng, 3)[..., None])
    save_rgb(o, "mug_outer_albedo.png")
    # coffee surface: planar, centre (0.5,0.5), radius 0.5
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S - 0.5
    rr = np.hypot(xx, yy) * 2
    c = np.array([0.075, 0.035, 0.015]) * np.ones((S, S, 3))
    crema = np.clip((rr - 0.88) / 0.1, 0, 1)
    c = c * (1 - 0.6 * crema[..., None]) + np.array([0.28, 0.16, 0.07]) * 0.6 * crema[..., None]
    bub = noise(S, S, 90, rng, 1)
    b = ((bub > 0.82) & (rr > 0.86) & (rr < 0.99)).astype(np.float32)
    c = c * (1 - 0.5 * b[..., None]) + np.array([0.35, 0.22, 0.12]) * 0.5 * b[..., None]
    save_rgb(c, "coffee_albedo.png")


def envelope_textures():
    """C5 envelope 229x162 mm: body (back side up, cream paper + printed postmark) 1024x724, flap paper 512x256."""
    rng = np.random.default_rng(77)
    W, H = 1024, 724
    def paper(h, w, seed):
        r = np.random.default_rng(seed)
        n = noise(h, w, 6, r, 5) * 0.5 + noise(h, w, 60, r, 2) * 0.5
        fib = noise(h, w, 140, r, 1)
        base = np.array([0.70, 0.62, 0.46])   # cream, not white
        return np.clip(base * (0.93 + 0.08 * n[..., None] + 0.03 * (fib[..., None] - 0.5)), 0, 1)
    body = paper(H, W, 1)
    # faint side-seam creases of the back (diagonal fold lines from the bottom corners) and edge darkening
    img = Image.fromarray((body * 255).astype(np.uint8)); d = ImageDraw.Draw(img, "RGBA")
    d.line((0, H, W * 0.5, H * 0.42), fill=(120, 100, 70, 38), width=2)
    d.line((W, H, W * 0.5, H * 0.42), fill=(120, 100, 70, 38), width=2)
    # postmark: lower-right (flap side), uv v=0 is the bottom of the image, so image y = H - v*H
    cx, cy, R = int((0.5 + 0.082 / 0.229) * W), int((1 - (0.081 - 0.056) / 0.162) * H), int(0.0195 / 0.229 * W)
    stamp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(stamp)
    ink = (28, 36, 84, 255)
    sd.ellipse((cx - R, cy - R, cx + R, cy + R), outline=ink, width=5)
    sd.ellipse((cx - R + 12, cy - R + 12, cx + R - 12, cy + R - 12), outline=ink, width=2)
    f1 = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", 34)
    f2 = ImageFont.truetype("/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", 16)
    sd.text((cx, cy - 8), "FALL", font=f1, fill=ink, anchor="mm")
    sd.text((cx, cy + 28), "2027", font=f1, fill=ink, anchor="mm")
    sd.line((cx - R + 22, cy + 8, cx + R - 22, cy + 8), fill=ink, width=2)
    sd.text((cx, cy - R + 26), "* POST *", font=f2, fill=ink, anchor="mm")
    # ink dropout / uneven pressure
    a = np.asarray(stamp).copy().astype(np.float32)
    dm = noise(H, W, 90, rng, 2) ; a[..., 3] *= np.clip(1.15 - 0.8 * (dm > 0.72) - 0.2 * noise(H, W, 8, rng, 3), 0.15, 1)
    stamp = Image.fromarray(a.astype(np.uint8)).rotate(-10, center=(cx, cy), resample=Image.BICUBIC)
    img = Image.alpha_composite(img.convert("RGBA"), stamp.filter(ImageFilter.GaussianBlur(0.8))).convert("RGB")
    img.save(os.path.join(TEX, "envelope_body_albedo.png"))
    save_rgb(paper(256, 512, 2), "envelope_flap_albedo.png")
    # paper roughness (matte, fibrous)
    save_gray(0.78 + 0.12 * noise(512, 512, 40, rng, 3), "envelope_rough.png")
    # wax: albedo-free (plain colour in material); nothing to generate


def all_textures():
    cube_textures()
    worm_texture()
    glass_textures()
    tape_label()
    for i in range(3):
        note_texture(i)
    wood("pencup_wood", 1024, 512, (0.30, 0.17, 0.09), (0.14, 0.07, 0.035), 31, rings=11)
    wood("desk_wood", 1024, 512, (0.42, 0.25, 0.13), (0.22, 0.12, 0.06), 41, rings=5, rough_base=0.38)
    mug_textures()
    envelope_textures()


if __name__ == "__main__":
    all_textures()
    print("textures done")
