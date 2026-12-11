# Poster, tread-wear, decal textures + 1K JPG conversion of normal/roughness maps.
# Run with system python3 (PIL, numpy, python-chess). Rerun-safe.
import os, io, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import chess, chess.pgn
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex")
FD = "/usr/share/fonts/truetype/dejavu/"
def F(n, s): return ImageFont.truetype(FD + n, s)
rng = np.random.default_rng(7)
def blur_noise(h, w, r, seed):
    g = np.random.default_rng(seed).random((h // 8 + 2, w // 8 + 2))
    im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im).astype(np.float32) / 255

# ---------- 1K JPG conversion of the heavy maps (normal + roughness) ----------
for n in ["floor_nrm", "floor_rgh", "plaster_nrm", "plaster_rgh", "woodA_nrm", "woodA_rgh", "woodB_nrm", "woodB_rgh", "rug_nrm", "weave_nrm"]:
    p = f"{D}/{n}.png"
    if not os.path.exists(p): continue
    im = Image.open(p).convert("RGB" if "nrm" in n else "L")
    lim = 512 if "rgh" in n else 1024
    if max(im.size) > lim:
        s = lim / max(im.size); im = im.resize((round(im.size[0] * s), round(im.size[1] * s)), Image.LANCZOS)
    im.save(f"{D}/{n}.jpg", quality=88)
im = Image.open(f"{D}/floor_col.jpg")
if max(im.size) > 1024: im.resize((1024, round(1024 * im.size[1] / im.size[0])), Image.LANCZOS).save(f"{D}/floor_col.jpg", quality=88)

# ---------- plaster colour: very slight warm/cool mottling ----------
h = w = 1024
base = np.array([0.78, 0.71, 0.60])
m1 = blur_noise(h, w, 40, 1) - 0.5; m2 = blur_noise(h, w, 12, 2) - 0.5; fine = rng.random((h, w)) - 0.5
col = base[None, None, :] * (1 + 0.035 * m1[..., None] + 0.015 * m2[..., None] + 0.012 * fine[..., None])
col[..., 2] *= 1 + 0.02 * m2
Image.fromarray((np.clip(col, 0, 1) * 255).astype(np.uint8)).save(f"{D}/plaster_col.jpg", quality=90)

# ---------- decals: scuff (alpha) ----------
def scuff(name, seed, streaks):
    S = 512; a = np.zeros((S, S), np.float32); r = np.random.default_rng(seed)
    img = Image.new("L", (S, S), 0); d = ImageDraw.Draw(img)
    for _ in range(streaks):
        x, y = r.uniform(60, 450), r.uniform(150, 360); L = r.uniform(30, 160); ang = r.uniform(-0.25, 0.25)
        d.line([(x, y), (x + L * math.cos(ang), y + L * math.sin(ang))], fill=int(r.uniform(60, 160)), width=int(r.uniform(2, 7)))
    img = img.filter(ImageFilter.GaussianBlur(3))
    cloud = blur_noise(S, S, 30, seed + 9)
    yy, xx = np.mgrid[0:S, 0:S]; fall = np.exp(-(((xx - 256) / 200) ** 2 + ((yy - 256) / 120) ** 2))
    a = np.clip(np.asarray(img) / 255 * 0.8 + 0.25 * cloud * fall, 0, 1) * fall
    rgba = np.zeros((S, S, 4), np.uint8); rgba[..., :3] = (np.array([0.30, 0.27, 0.23]) * 255).astype(np.uint8); rgba[..., 3] = (a * 0.55 * 255).astype(np.uint8)
    Image.fromarray(rgba, "RGBA").save(f"{D}/{name}.png")
scuff("scuff_bed", 11, 14); scuff("scuff_switch", 12, 4)

# ---------- tread wear (col + rgh), maps 0.82 m x 0.31 m tread top ----------
wa = Image.open(f"{D}/woodA_col.jpg").convert("RGB"); W, H = 1024, 388
ppm = 1024 / 0.5
tile = Image.new("RGB", (int(0.82 * ppm), int(0.31 * ppm)))
for i in range(0, tile.size[0], 1024):
    for j in range(0, tile.size[1], 1024): tile.paste(wa, (i, j))
c = np.asarray(tile.resize((W, H), Image.LANCZOS)).astype(np.float32) / 255
yy, xx = np.mgrid[0:H, 0:W]; u = xx / W; v = yy / H          # v=0 front (nosing) edge, v=1 back
path = np.exp(-((u - 0.5) / 0.22) ** 2) * np.exp(-((v - 0.25) / 0.28) ** 2)   # foot-traffic zone
nos = np.exp(-(v / 0.04) ** 2) * (0.6 + 0.4 * np.exp(-((u - 0.5) / 0.3) ** 2))  # worn nosing lip
grime = np.clip(np.exp(-(u / 0.04)) + np.exp(-((1 - u) / 0.04)) + np.exp(-((1 - v) / 0.05)), 0, 1)
n = blur_noise(H, W, 4, 21)
c = c * (1 + 0.16 * path[..., None] * (0.6 + 0.6 * n[..., None]) + 0.22 * nos[..., None]) * (1 - 0.28 * grime[..., None])
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save(f"{D}/tread_col.jpg", quality=90)
rg = 0.32 + 0.10 * (blur_noise(H, W, 6, 22) - 0.5) + 0.22 * path + 0.25 * nos + 0.2 * grime
Image.fromarray((np.clip(rg, 0, 1) * 255).astype(np.uint8)).save(f"{D}/tread_rgh.jpg", quality=90)

# ---------- terrazzo (landing / lower floor) fading into darkness at the far edge ----------
S = 1024; t = np.ones((S, S, 3), np.float32) * np.array([0.56, 0.54, 0.50])
img = Image.fromarray((t * 255).astype(np.uint8)); d = ImageDraw.Draw(img); r = random.Random(4)
for _ in range(5500):
    x, y = r.uniform(0, S), r.uniform(0, S); s = r.uniform(1.5, 7)
    cc = r.choice([(70, 66, 60), (170, 160, 145), (120, 95, 80), (210, 205, 195), (40, 42, 44)])
    d.polygon([(x + s * math.cos(a + r.uniform(-.4, .4)), y + s * math.sin(a)) for a in np.linspace(0, 6.28, 6)[:-1]], fill=cc)
t = np.asarray(img).astype(np.float32) / 255
fade = np.clip(1 - np.mgrid[0:S, 0:S][0] / S * 1.15, 0, 1) ** 1.5   # row 0 = near edge (bright), far rows dark
t = t * (0.06 + 0.94 * fade[..., None])
Image.fromarray((t * 255).astype(np.uint8)).save(f"{D}/terrazzo_col.jpg", quality=88)

# ---------- poster A: vintage neuron plate (original line art) ----------
def aged(w, h, base, seed):
    a = np.ones((h, w, 3), np.float32) * np.array(base)
    a *= (1 + 0.06 * (blur_noise(h, w, 30, seed) - 0.5)[..., None])
    yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(xx, w - xx), np.minimum(yy, h - yy)) / 60
    a *= (0.86 + 0.14 * np.clip(e, 0, 1))[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
W, H = 683, 1024; im = aged(W, H, (0.86, 0.80, 0.66), 31); d = ImageDraw.Draw(im); ink = (62, 44, 30); r = random.Random(8)
d.rectangle([28, 28, W - 29, H - 29], outline=ink, width=2); d.rectangle([36, 36, W - 37, H - 37], outline=ink, width=1)
d.text((W / 2, 78), "PLATE IV", font=F("DejaVuSerif.ttf", 20), fill=ink, anchor="mm")
d.text((W / 2, 122), "THE NERVE CELL", font=F("DejaVuSerif-Bold.ttf", 40), fill=ink, anchor="mm")
d.text((W / 2, 160), "structure of a motor neuron, magnified", font=F("DejaVuSerif-Italic.ttf", 18), fill=ink, anchor="mm")
cx, cy = 340, 380
def branch(x, y, a, L, wd, depth):
    if depth == 0 or L < 6: return
    x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
    mx, my = (x + x2) / 2 + r.uniform(-6, 6), (y + y2) / 2 + r.uniform(-6, 6)
    d.line([(x, y), (mx, my), (x2, y2)], fill=ink, width=max(1, int(wd)), joint="curve")
    for s in (-1, 1):
        branch(x2, y2, a + s * r.uniform(0.25, 0.6), L * r.uniform(0.6, 0.78), wd * 0.68, depth - 1)
for k in range(7):
    a = -math.pi / 2 + (k - 3) * 0.55 + r.uniform(-.15, .15)
    branch(cx + 40 * math.cos(a), cy + 34 * math.sin(a), a, r.uniform(42, 60), 6, 5)
pts = [(cx + (48 + r.uniform(-5, 5)) * math.cos(t_), cy + (40 + r.uniform(-4, 4)) * math.sin(t_)) for t_ in np.linspace(0, 6.28, 24)]
d.polygon(pts, fill=(205, 180, 150), outline=ink, width=3)
for yy_ in range(int(cy - 30), int(cy + 30), 5): d.line([(cx - 30, yy_), (cx + 30, yy_ + 3)], fill=(150, 120, 95), width=1)
d.ellipse([cx - 16, cy - 14, cx + 16, cy + 14], fill=(140, 100, 80), outline=ink, width=2); d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=ink)
ax = [(cx + 2 * math.sin(i / 9), cy + 40 + i) for i in range(0, 430)]
d.line(ax, fill=ink, width=4)
y = cy + 90
while y < cy + 400:
    d.rounded_rectangle([cx - 13, y, cx + 15, y + 62], radius=12, fill=(222, 205, 170), outline=ink, width=2)
    for k in range(4): d.line([(cx - 9, y + 10 + k * 13), (cx + 11, y + 16 + k * 13)], fill=(140, 110, 85), width=1)
    y += 72
tx, ty = ax[-1]
for k in range(6):
    a = math.pi / 2 + (k - 2.5) * 0.32; x2, y2 = tx + 60 * math.cos(a), ty + 50 * math.sin(a)
    d.line([(tx, ty), (x2, y2)], fill=ink, width=2); d.ellipse([x2 - 6, y2 - 6, x2 + 6, y2 + 6], fill=(205, 180, 150), outline=ink, width=2)
lab = F("DejaVuSerif-Italic.ttf", 17)
for (lx, ly), (px, py), txt in [((70, 210), (250, 250), "a. dendrites"), ((470, 290), (380, 322), "b. nucleus"), ((470, 360), (378, 352), "c. cell body"),
                               ((70, 430), (334, 405), "d. axon hillock"), ((70, 520), (325, 520), "e. myelin sheath"), ((470, 600), (346, 637), "f. node of Ranvier"),
                               ((470, 860), (400, 880), "g. axon terminals")]:
    d.line([(px, py), (lx + (60 if lx < 300 else 0), ly + 8)], fill=ink, width=1); d.text((lx, ly), txt, font=lab, fill=ink)
d.text((W / 2, H - 90), "Fig. 1. Impulses travel from dendrites to terminals,", font=F("DejaVuSerif.ttf", 15), fill=ink, anchor="mm")
d.text((W / 2, H - 68), "leaping from node to node along the sheath.", font=F("DejaVuSerif.ttf", 15), fill=ink, anchor="mm")
im = im.filter(ImageFilter.GaussianBlur(0.5)); im.save(f"{D}/poster_neuron.jpg", quality=90)

# ---------- poster B: Breslau 1912 chess, verified with python-chess ----------
PGN = ("1.d4 e6 2.e4 d5 3.Nc3 c5 4.Nf3 Nc6 5.exd5 exd5 6.Be2 Nf6 7.O-O Be7 8.Bg5 O-O 9.dxc5 Be6 10.Nd4 Bxc5 11.Nxe6 fxe6 "
       "12.Bg4 Qd6 13.Bh3 Rae8 14.Qd2 Bb4 15.Bxf6 Rxf6 16.Rad1 Qc5 17.Qe2 Bxc3 18.bxc3 Qxc3 19.Rxd5 Nd4 20.Qh5 Ref8 21.Re5 Rh6 "
       "22.Qg5 Rxh3 23.Rc5 Qg3 0-1")
g = chess.pgn.read_game(io.StringIO('[Event "Breslau"]\n\n' + PGN)); assert not g.errors
b = g.end().board(); last = g.end().move
assert b.fen().split()[0] == "5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1" and chess.square_name(last.to_square) == "g3"
W, H = 768, 1024; im = Image.new("RGB", (W, H), (232, 226, 212)); d = ImageDraw.Draw(im); dark = (38, 36, 34)
d.text((W / 2, 110), "Breslau, 1912 · ...Qg3!!", font=F("DejaVuSerif-Bold.ttf", 44), fill=dark, anchor="mm")
d.text((W / 2, 160), "S. Levitsky v F. J. Marshall, after Black's 23rd move", font=F("DejaVuSerif-Italic.ttf", 19), fill=(90, 84, 76), anchor="mm")
sq = 64; ox, oy = (W - 8 * sq) // 2, 220
L_, D_ = (226, 214, 190), (150, 128, 100); hl = (214, 168, 80)
gl = {"K": "♔", "Q": "♕", "R": "♖", "B": "♗", "N": "♘", "P": "♙"}
pf = F("DejaVuSans.ttf", 52)
for rk in range(8):
    for fl in range(8):
        s = chess.square(fl, 7 - rk); x, y = ox + fl * sq, oy + rk * sq
        c = L_ if (fl + rk) % 2 == 0 else D_
        if s in (last.from_square, last.to_square): c = tuple(int(0.55 * a + 0.45 * b_) for a, b_ in zip(c, hl))
        d.rectangle([x, y, x + sq, y + sq], fill=c)
        p = b.piece_at(s)
        if p:
            ch = gl[p.symbol().upper()]; filled = chr(ord(ch) + 6)
            if p.color == chess.BLACK: d.text((x + sq / 2, y + sq / 2 + 2), filled, font=pf, fill=(28, 26, 24), anchor="mm")
            else:
                d.text((x + sq / 2, y + sq / 2 + 2), filled, font=pf, fill=(248, 244, 234), anchor="mm")
                d.text((x + sq / 2, y + sq / 2 + 2), ch, font=pf, fill=(28, 26, 24), anchor="mm")
d.rectangle([ox - 2, oy - 2, ox + 8 * sq + 1, oy + 8 * sq + 1], outline=dark, width=3)
cf = F("DejaVuSans.ttf", 15)
for i in range(8):
    d.text((ox + i * sq + sq / 2, oy + 8 * sq + 16), "abcdefgh"[i], font=cf, fill=(90, 84, 76), anchor="mm")
    d.text((ox - 16, oy + i * sq + sq / 2), str(8 - i), font=cf, fill=(90, 84, 76), anchor="mm")
bf = F("DejaVuSerif.ttf", 19)
for k, line in enumerate(["The queen steps into three captures at once.",
                          "Every one of them loses. White resigned.",
                          "Legend says the crowd showered the board with gold."]):
    d.text((W / 2, oy + 8 * sq + 80 + k * 32), line, font=bf, fill=dark, anchor="mm")
d.text((W / 2, H - 60), "0-1", font=F("DejaVuSerif-Bold.ttf", 22), fill=dark, anchor="mm")
im.save(f"{D}/poster_chess.jpg", quality=92)

# ---------- poster C: dark star map, original wording ----------
W, H = 683, 1024; a = np.ones((H, W, 3), np.float32) * np.array([0.035, 0.05, 0.10])
a *= (1 + 0.25 * (blur_noise(H, W, 60, 41) - 0.5))[..., None]
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); d = ImageDraw.Draw(im); r = random.Random(12)
cx, cy, R = W / 2, 400, 280; gold = (214, 190, 140); faint = (70, 80, 110)
d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=gold, width=2); d.ellipse([cx - R - 8, cy - R - 8, cx + R + 8, cy + R + 8], outline=gold, width=1)
for k in range(1, 4): rr = R * k / 4; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=faint, width=1)
for k in range(12):
    t_ = k * math.pi / 6; d.line([(cx, cy), (cx + R * math.cos(t_), cy + R * math.sin(t_))], fill=faint, width=1)
for k in range(72):
    t_ = k * math.pi / 36; l = 10 if k % 6 == 0 else 5
    d.line([(cx + (R + 8) * math.cos(t_), cy + (R + 8) * math.sin(t_)), (cx + (R + 8 + l) * math.cos(t_), cy + (R + 8 + l) * math.sin(t_))], fill=gold, width=1)
stars = []
while len(stars) < 260:
    x, y = r.uniform(-R, R), r.uniform(-R, R)
    if x * x + y * y < (R - 6) ** 2: stars.append((cx + x, cy + y, r.random() ** 3))
for x, y, m in stars:
    s = 0.8 + 3.2 * m; d.ellipse([x - s, y - s, x + s, y + s], fill=(235, 232, 220))
used = set()
for st in sorted(range(len(stars)), key=lambda i: -stars[i][2])[:6]:
    if st in used: continue
    ch = [st]; used.add(st)
    for _ in range(r.randint(3, 5)):
        x0, y0, _m = stars[ch[-1]]
        cand = [(math.hypot(stars[j][0] - x0, stars[j][1] - y0), j) for j in range(len(stars)) if j not in used and stars[j][2] > 0.05]
        cand = [c_ for c_ in cand if 25 < c_[0] < 75]
        if not cand: break
        j = min(cand)[1]; ch.append(j); used.add(j)
    if len(ch) > 2: d.line([stars[i][:2] for i in ch], fill=(200, 185, 150), width=1)
im = im.filter(ImageFilter.GaussianBlur(0.6)); d = ImageDraw.Draw(im)
d.text((W / 2, 780), "Look up.", font=F("DejaVuSerif.ttf", 58), fill=(236, 226, 200), anchor="mm")
d.text((W / 2, 850), "Then build.", font=F("DejaVuSerif-Italic.ttf", 58), fill=gold, anchor="mm")
d.text((W / 2, 930), "THE SKY OVER KATHMANDU · 27.7° N 85.3° E", font=F("DejaVuSans.ttf", 15), fill=(150, 150, 170), anchor="mm")
im.save(f"{D}/poster_stars.jpg", quality=92)
print("ok")
