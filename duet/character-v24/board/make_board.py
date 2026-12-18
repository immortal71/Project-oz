# New whiteboard writing for the room: to-do list and this week's progress, black marker only.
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
base = bg - ghost * 0.0 + np.random.normal(0, 1.0, a.shape)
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
    fonts = {}
    def F(sz):
        if sz not in fonts: fonts[sz] = ImageFont.truetype(FONTS + font, sz)
        return fonts[sz]
    tmp = Image.new('RGBA', (int(size * K * len(s) * (0.95 + sp)) + 300, int(size * K * 2.6)), (0, 0, 0, 0))
    x = 100; base_y = int(size * K * 1.5)
    drift = random.uniform(-0.035, 0.035); ph = random.random() * 6
    for i, ch in enumerate(s):
        sz = int(size * K * random.uniform(0.9, 1.1)); f = F(sz)
        cw = f.getlength(ch)
        if ch != ' ':
            c = Image.new('RGBA', (int(cw) + sz, sz * 2), (0, 0, 0, 0))
            ImageDraw.Draw(c).text((sz // 2, int(sz * 1.4)), ch, font=f, fill=INK + (alpha,), anchor='ls')
            c = c.rotate(random.uniform(-5, 5), resample=Image.BICUBIC, center=(sz // 2 + cw / 2, int(sz * 1.2)))
            yy = base_y + (x - 100) * drift + math.sin(i * 0.45 + ph) * size * K * 0.035 + random.uniform(-2.5, 2.5) * K
            tmp.alpha_composite(c, (int(x - sz // 2), int(yy - sz * 1.4)))
        x += cw + sp * size * K * random.uniform(0.6, 1.4)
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
# ---------------- right: this week's progress, scribbled
hw = text('OpenOncology - this week', (1150, 178), 60, rot=-0.8, sp=0.04)
line(seg((1145, 222), (1150 + hw - 30, 212), 30, 4), 5.5, 1.6)
prog = [
    ('holdout set up to 215 cases', True),
    ('results reproducible now', True),
    ('new site live', True),
    ('backend on Render', False),
    ('launch video script', False),
]
y = 330
for s_, done in prog:
    x0 = 1160 + random.uniform(-6, 6)
    line([(x0, y - 22), (x0 + 12, y - 20)], 6, 0.2)          # dash bullet
    tw = text(s_, (x0 + 36, y + random.uniform(-4, 4)), 56, R, rot=random.uniform(-1.4, 1.0), sp=0.05)
    if done:
        tx = x0 + 36 + tw + 26
        line([(tx, y - 26), (tx + 12, y - 8), (tx + 40, y - 52)], 6, 0.3)   # tick
    y += 104 + random.uniform(-8, 8)
# arrow pointing at the unfinished backend line
line(seg((1880, 690), (1770, 652), 14, -10), 5, 1.0)
for d_ in ((24, -6), (8, 24)): line([(1770, 652), (1770 + d_[0], 652 + d_[1])], 5, 0.2)
text('half way', (1800, 735), 46, R, rot=-6)
# rough progress bar + tally
bx0, by0, bx1, by1 = 1165, 900, 1580, 975
line([(bx0, by0), (bx1, by0 + 5), (bx1 + 3, by1), (bx0 - 2, by1 - 3), (bx0, by0)], 5, 1.1)
fill = bx0 + (bx1 - bx0) * 0.6
xh = bx0 + 10
while xh < fill - 20:
    line([(xh, by1 - 8 + random.uniform(-4, 3)), (xh + random.uniform(22, 36), by0 + 8 + random.uniform(-3, 4))], 4, 0.3)
    xh += random.uniform(18, 30)
line(seg((fill, by0 - 4), (fill + 3, by1 + 4), 6), 5, 0.4)
text('3 of 5 done', (1615, 960), 56, rot=-1.5)
# next up, with an underline
text('next:', (1165, 1140), 64, rot=-0.5)
nw = text('get oncologists to try it', (1340, 1142), 58, R, rot=-1.2)
line(seg((1335, 1164), (1340 + nw, 1180), 30, 4), 5, 1.4)
text('+ YC update', (1340, 1275), 56, R, rot=0.8)
layer = layer.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
res = base.convert('RGBA'); res.alpha_composite(layer); res.convert('RGB').save(OUT)
print('saved', OUT)
