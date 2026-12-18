# New whiteboard writing for the room: OpenOncology to-do list and pipeline, black marker only.
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as ndi
SRC, FONTS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
random.seed(11); np.random.seed(11)
im = Image.open(SRC).convert('RGB'); W, H = im.size; a = np.asarray(im).astype(np.float32)
# clean board: grey closing removes the dark strokes, blur smooths it, keep a faint ghost of old writing
bg = np.stack([ndi.grey_closing(a[..., c], size=(31, 31)) for c in range(3)], -1)
bg = np.stack([ndi.gaussian_filter(bg[..., c], 16) for c in range(3)], -1)
ghost = np.clip(bg - a, 0, None)
base = bg - ghost * 0.012 + np.random.normal(0, 1.0, a.shape)
base = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))
INK = (24, 25, 30)
K = 2; layer = Image.new('RGBA', (W * K, H * K), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
def jit(pts, amp=1.0):
    ph = random.random() * 10
    return [(x + amp * math.sin(i * 0.14 + ph), y + amp * math.sin(i * 0.1 + ph * 1.7)) for i, (x, y) in enumerate(pts)]
def line(pts, w=6, amp=1.0, alpha=235):
    pts = [(x * K, y * K) for x, y in jit(pts, amp)]
    d.line(pts, fill=INK + (alpha,), width=int(w * K), joint='curve'); r = w * K / 2
    for x, y in (pts[0], pts[-1]): d.ellipse((x - r, y - r, x + r, y + r), fill=INK + (alpha,))
def seg(p0, p1, n=24, sag=0.0):
    return [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t + sag * math.sin(math.pi * t)) for t in np.linspace(0, 1, n)]
def text(s, xy, size, font='Kalam-Bold.ttf', rot=0.0, sp=0.06, alpha=238):
    f = ImageFont.truetype(FONTS + font, int(size * K))
    tmp = Image.new('RGBA', (int(size * K * len(s) * (0.85 + sp)) + 300, int(size * K * 2.4)), (0, 0, 0, 0))
    td = ImageDraw.Draw(tmp); x = 100; base_y = int(size * K * 1.5)
    for ch in s:
        td.text((x, base_y + random.uniform(-1.2, 1.2) * K), ch, font=f, fill=INK + (alpha,), anchor='ls')
        x += f.getlength(ch) + sp * size * K
    tmp = tmp.rotate(rot, resample=Image.BICUBIC, center=(100, base_y))
    layer.alpha_composite(tmp, (int(xy[0] * K) - 100, int(xy[1] * K) - base_y))
    return (x - 100) / K   # width in board px
def arrow_down(x, y0, y1):
    line(seg((x, y0), (x, y1), 12, 0), 5, 0.6)
    for s in (-1, 1): line(seg((x, y1), (x + s * 18, y1 - 24), 6), 5, 0.3)
R = 'Kalam-Regular.ttf'
# ---------------- left: to-do list
w = text('TO DO', (115, 180), 104, rot=0.4, sp=0.12)
text('Fri 18 Dec', (115 + w + 40, 178), 62, R, rot=0.3)
line(seg((105, 215), (1010, 222), 30, 3), 6, 1.2)
items = [
    ('Fix holdout dedup bug', True),
    ('Tue: meeting with oncologists', False),
    ('Email the PM about the demo', True),
    ('Connect the Render backend', False),
    ('Push new frontend to Vercel', True),
    ('Update the YC application', False),
    ("Finish today's to-do list :)", False),
]
y = 350
for i, (s, done) in enumerate(items):
    bx, by = 118, y - 46
    sz = 46; wob = random.uniform(-3, 3)
    line([(bx, by), (bx + sz, by + 2), (bx + sz + 1, by + sz), (bx - 1, by + sz - 1), (bx, by)], 4.5, 0.4)
    tw = text(s, (bx + 82, y), 62, R, rot=random.uniform(-0.6, 0.6), sp=0.05)
    if done:
        line([(bx + 8, by + 22), (bx + 20, by + 38), (bx + 52, by - 10)], 6, 0.3)          # tick
        line(seg((bx + 70, y - 20 + wob), (bx + 82 + tw + 12, y - 24 - wob), 30, random.uniform(-3, 3)), 5.5, 1.4)  # crossed out
    y += 138
# ---------------- right: OpenOncology pipeline
ow = text('OpenOncology', (1165, 180), 96, rot=-0.5, sp=0.07)
line(seg((1160, 214), (1165 + ow + 10, 208), 30, 2), 6, 1.0)
line(seg((1175, 230), (1165 + ow - 20, 226), 30, 2), 4, 1.0)
cx = 1440
steps = ['tumour DNA', 'variants', 'ranked drugs', 'matched trials']
yb = 330
for i, s in enumerate(steps):
    f = ImageFont.truetype(FONTS + R, 58); tw = f.getlength(s) * 1.05
    x0, x1, y0, y1 = cx - tw / 2 - 30, cx + tw / 2 + 30, yb - 62, yb + 26
    line([(x0, y0), (x1, y0 + 2), (x1 + 2, y1), (x0 - 1, y1 - 1), (x0, y0)], 4.5, 0.6)
    text(s, (cx - tw / 2, yb), 58, R, sp=0.05)
    if i < len(steps) - 1: arrow_down(cx, y1 + 10, y1 + 70)
    yb += 170
text('Hit@3 = 0.975', (1665, 640), 44, R, rot=-1.5)
text('215 test cases', (1665, 700), 44, R, rot=-1.5)
# ---------------- bottom right: the reason
qx, qy = 1120, 1135
text('Precision oncology', (qx + 30, qy + 70), 64, rot=-0.6)
text("shouldn't depend on", (qx + 30, qy + 160), 64, rot=-0.6)
ww = text("where you're born.", (qx + 30, qy + 250), 64, rot=-0.6)
line(seg((qx + 30, qy + 270), (qx + 30 + ww, qy + 262), 30, 3), 5, 1.2)
line([(qx, qy - 10), (1960, qy - 6), (1962, qy + 310), (qx - 2, qy + 306), (qx, qy - 10)], 4.5, 0.8)
layer = layer.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
res = base.convert('RGBA'); res.alpha_composite(layer); res.convert('RGB').save(OUT)
print('saved', OUT)
