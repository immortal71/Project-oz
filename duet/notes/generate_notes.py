"""Render the handwritten note textures for the room.

Usage:  python generate_notes.py FONT_DIR OUT_DIR

FONT_DIR must hold the Google Fonts files (all SIL OFL 1.1):
  caveat/Caveat[wght].ttf
  kalam/Kalam-Light.ttf, kalam/Kalam-Regular.ttf, kalam/Kalam-Bold.ttf
  shadowsintolight/ShadowsIntoLight.ttf
Get them from https://github.com/google/fonts/tree/main/ofl

Needs Pillow and numpy. Everything is drawn at 2x and scaled down to 1024 px.
Seeds are fixed, so the output is the same every run.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

SS = 2            # supersampling factor
OUT = 1024        # final texture size
C = OUT * SS      # working canvas size

FONT_DIR = sys.argv[1] if len(sys.argv) > 1 else "fonts"
OUT_DIR = sys.argv[2] if len(sys.argv) > 2 else "."

F_CAVEAT = os.path.join(FONT_DIR, "caveat", "Caveat[wght].ttf")
F_KALAM_L = os.path.join(FONT_DIR, "kalam", "Kalam-Light.ttf")
F_KALAM = os.path.join(FONT_DIR, "kalam", "Kalam-Regular.ttf")
F_KALAM_B = os.path.join(FONT_DIR, "kalam", "Kalam-Bold.ttf")
F_SHADOWS = os.path.join(FONT_DIR, "shadowsintolight", "ShadowsIntoLight.ttf")

_font_cache = {}


def font(path, size, wght=None):
    key = (path, int(size), wght)
    if key not in _font_cache:
        f = ImageFont.truetype(path, int(size))
        if wght is not None:
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass
        _font_cache[key] = f
    return _font_cache[key]


# ---------------------------------------------------------------- noise
def periodic_noise(h, w, beta, seed):
    """Tileable 1/f^beta noise in 0..1 (built in frequency space, so it wraps)."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal((h, w))
    F = np.fft.fft2(white)
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx * fx + fy * fy)
    f[0, 0] = 1.0
    F = F / (f ** beta)
    F[0, 0] = 0
    n = np.real(np.fft.ifft2(F))
    n = (n - n.min()) / (n.max() - n.min() + 1e-9)
    return n.astype(np.float32)


def fibre_noise(h, w, seed):
    """Short stretched streaks, like the fibres you see in raking light."""
    n = periodic_noise(h, w // 4, 0.4, seed)
    n = np.array(Image.fromarray((n * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    return n


def paper_grain(h, w, seed):
    fine = periodic_noise(h, w, 0.5, seed)
    mid = periodic_noise(h, w, 1.6, seed + 1)
    fib = fibre_noise(h, w, seed + 2)
    g = 0.5 * fine + 0.3 * mid + 0.2 * fib
    g = (g - g.mean()) / (g.std() + 1e-9)
    return g  # zero mean, unit std


# ---------------------------------------------------------------- hand drawing
class Ink:
    """One ink colour: a coverage mask we draw into, plus how it sits on paper."""

    def __init__(self, size, color, kind="ballpoint"):
        self.mask = Image.new("L", size, 0)
        self.color = np.array(color, np.float32) / 255.0
        self.kind = kind

    def _merge(self, layer, box=None):
        if box is None:
            self.mask = Image.fromarray(np.maximum(np.asarray(self.mask), np.asarray(layer)))
            return
        x0, y0, x1, y1 = box
        W, H = self.mask.size
        cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if cx1 <= cx0 or cy1 <= cy0:
            return
        reg = np.asarray(self.mask.crop((cx0, cy0, cx1, cy1)))
        lay = np.asarray(layer.crop((cx0 - x0, cy0 - y0, cx1 - x0, cy1 - y0)))
        self.mask.paste(Image.fromarray(np.maximum(reg, lay)), (cx0, cy0))


def hand_text(ink, x, y, text, fpath, size, rng, wght=None, rot=3.0, jit=0.06,
              alpha=(0.78, 1.0), stroke=0, spacing=1.0):
    """Write text one glyph at a time with small random turns, bobs and ink changes.
    x, y are the baseline start in canvas pixels. Returns the x where it ended."""
    size = size * SS
    for ch in text:
        if ch == " ":
            x += font(fpath, size, wght).getlength(" ") * rng.uniform(0.85, 1.25) * spacing
            continue
        s = size * rng.uniform(0.94, 1.06)
        f = font(fpath, s, wght)
        l, t, r, b = f.getbbox(ch, anchor="ls", stroke_width=stroke)
        pad = int(s * 0.4)
        w, h = r - l + 2 * pad, b - t + 2 * pad
        g = Image.new("L", (w, h), 0)
        ox, oy = pad - l, pad - t
        a = rng.uniform(*alpha)
        ImageDraw.Draw(g).text((ox, oy), ch, font=f, fill=int(255 * a), anchor="ls",
                               stroke_width=stroke, stroke_fill=int(255 * a))
        g = g.rotate(rng.normal(0, rot), resample=Image.BICUBIC, center=(ox, oy))
        dy = rng.normal(0, jit * size * 0.35)
        px, py = int(round(x - ox)), int(round(y + dy - oy))
        ink._merge(g, (px, py, px + w, py + h))
        x += f.getlength(ch) * rng.uniform(0.97, 1.04) * spacing
    return x


def text_width(text, fpath, size, wght=None):
    return font(fpath, size * SS, wght).getlength(text)


def _smooth_walk(n, rng, amp):
    w = np.cumsum(rng.normal(0, 1, n))
    k = max(3, n // 6)
    w = np.convolve(np.pad(w, k, mode="edge"), np.ones(k) / k, mode="same")[k:-k]
    w -= np.linspace(w[0], w[-1], n)
    m = np.abs(w).max() + 1e-9
    return w / m * amp


def hand_line(ink, pts, width, rng, wobble=1.2, alpha=(0.8, 1.0), taper=True):
    """Draw a polyline that looks drawn by hand: resampled, wobbled, width and ink vary."""
    pts = np.array(pts, np.float32) * 1.0
    segs = []
    for i in range(len(pts) - 1):
        p, q = pts[i], pts[i + 1]
        n = max(2, int(np.linalg.norm(q - p) / (3 * SS)))
        tt = np.linspace(0, 1, n, endpoint=False)
        segs.append(p[None] + (q - p)[None] * tt[:, None])
    segs.append(pts[-1:])
    P = np.concatenate(segs)
    n = len(P)
    if n < 2:
        return
    d = np.gradient(P, axis=0)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-9
    P = P + nrm * _smooth_walk(n, rng, wobble * SS)[:, None]
    if ink.kind == "fineliner":
        width = width * 1.35
    wv = width * SS * (0.85 + 0.3 * np.clip(_smooth_walk(n, rng, 0.5) + 0.5, 0, 1))
    if taper and n > 6:
        k = min(6, n // 3)
        ramp = np.linspace(0.45, 1, k)
        wv[:k] *= ramp
        wv[-k:] *= ramp[::-1]
    av = np.clip(rng.uniform(*alpha) + _smooth_walk(n, rng, 0.08), 0.3, 1)
    xs, ys = P[:, 0], P[:, 1]
    pad = int(width * SS * 2 + 4)
    x0, y0 = int(xs.min()) - pad, int(ys.min()) - pad
    x1, y1 = int(xs.max()) + pad, int(ys.max()) + pad
    layer = Image.new("L", (x1 - x0, y1 - y0), 0)
    dr = ImageDraw.Draw(layer)
    for i in range(n - 1):
        v = int(255 * av[i])
        a = (xs[i] - x0, ys[i] - y0)
        b = (xs[i + 1] - x0, ys[i + 1] - y0)
        wi = max(1, int(round(wv[i])))
        dr.line([a, b], fill=v, width=wi)
        r = wi / 2
        dr.ellipse([b[0] - r, b[1] - r, b[0] + r, b[1] + r], fill=v)
    ink._merge(layer, (x0, y0, x1, y1))


def hand_arrow(ink, p, q, width, rng, head=14, curve=0.0, **kw):
    p, q = np.array(p, np.float32), np.array(q, np.float32)
    if curve:
        m = (p + q) / 2
        d = q - p
        m = m + np.array([-d[1], d[0]]) * curve
        t = np.linspace(0, 1, 12)[:, None]
        pts = (1 - t) ** 2 * p + 2 * (1 - t) * t * m + t ** 2 * q
        tail = pts[-2]
    else:
        pts = [p, q]
        tail = p
    hand_line(ink, pts, width, rng, **kw)
    d = q - np.array(tail)
    d /= np.linalg.norm(d) + 1e-9
    h = head * SS
    for ang in (2.6, -2.6):
        c, s = math.cos(ang + rng.normal(0, 0.1)), math.sin(ang + rng.normal(0, 0.1))
        e = q + h * np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
        hand_line(ink, [q, e], width, rng, wobble=0.3, taper=False)


def hand_ellipse(ink, cx, cy, rx, ry, width, rng, overshoot=0.15, **kw):
    start = rng.uniform(0, 2 * math.pi)
    t = np.linspace(start, start + 2 * math.pi * (1 + overshoot), 60)
    grow = np.linspace(1.0, 1.05, len(t))
    pts = np.stack([cx + rx * grow * np.cos(t), cy + ry * grow * np.sin(t)], 1)
    hand_line(ink, pts, width, rng, **kw)


def hand_rect(ink, x0, y0, x1, y1, width, rng, **kw):
    j = lambda: rng.normal(0, 1.2 * SS)
    for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)),
                 ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        o = rng.uniform(2, 5) * SS
        d = np.array(b, float) - np.array(a, float)
        d /= np.linalg.norm(d) + 1e-9
        hand_line(ink, [(a[0] - d[0] * o + j(), a[1] - d[1] * o + j()),
                        (b[0] + d[0] * o + j(), b[1] + d[1] * o + j())], width, rng, **kw)


# ---------------------------------------------------------------- paper
def make_paper(w, h, base, seed, grain_amt=0.035, edge_dark=0.04):
    g = paper_grain(h, w, seed)
    rgb = np.ones((h, w, 3), np.float32) * (np.array(base, np.float32) / 255)
    rgb *= (1 + grain_amt * g)[..., None]
    yy, xx = np.mgrid[0:h, 0:w]
    ex = np.minimum(xx, w - 1 - xx) / (0.08 * w)
    ey = np.minimum(yy, h - 1 - yy) / (0.08 * h)
    e = np.clip(np.minimum(ex, ey), 0, 1)
    rgb *= (1 - edge_dark * (1 - e) ** 2)[..., None]
    return rgb, g


def apply_print(rgb, mask, color, opacity):
    a = np.asarray(mask, np.float32)[..., None] / 255 * opacity
    col = np.array(color, np.float32) / 255
    return rgb * (1 - a) + rgb * col * a


def apply_ink(rgb, grain, ink, seed):
    rng = np.random.default_rng(seed)
    h, w = rgb.shape[:2]
    a = np.asarray(ink.mask, np.float32) / 255
    press = periodic_noise(h, w, 2.2, seed)  # slow pressure change across the page
    if ink.kind == "pencil":
        tooth = np.clip(0.6 + 0.4 * grain, 0, 1)  # graphite skips paper valleys
        a = np.clip(a * 1.15, 0, 1) * (0.85 + 0.15 * press) * (0.55 + 0.45 * tooth)
    elif ink.kind == "marker":
        a = np.clip(a * 1.05, 0, 1) * (0.88 + 0.12 * press)
    elif ink.kind == "fineliner":
        a = a * (0.85 + 0.15 * press)
    else:  # ballpoint: slightly uneven, a little lighter on fast strokes
        a = a * (0.78 + 0.22 * press)
    a = a[..., None]
    return rgb * (1 - a + a * ink.color)


def to_rgba(rgb, alpha):
    out = np.dstack([np.clip(rgb, 0, 1), np.clip(alpha, 0, 1)])
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")


def place_centered(page, angle=0.0, offset=(0, 0)):
    canvas = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    if angle:
        page = page.rotate(angle, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0, 0))
    x = (C - page.width) // 2 + offset[0]
    y = (C - page.height) // 2 + offset[1]
    canvas.alpha_composite(page, (x, y))
    return canvas


def finish(canvas, name):
    img = canvas.resize((OUT, OUT), Image.LANCZOS)
    # Bleed the paper colour into the clear pixels so mipmaps and texture filtering
    # do not pull a dark fringe in around the paper edge. Alpha is unchanged.
    arr = np.asarray(img, np.float32) / 255
    rgb, a = arr[..., :3], arr[..., 3:]
    fill = np.zeros_like(rgb)
    got = np.zeros_like(a)
    for r in (4, 16, 64, 256):
        pm = Image.fromarray((np.clip(rgb * a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r))
        am = Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.BoxBlur(r))
        pm = np.asarray(pm, np.float32) / 255
        am = np.asarray(am, np.float32)[..., None] / 255
        est = pm / np.maximum(am, 1e-4)
        take = (got == 0) & (am > 0.01)
        fill = np.where(take, est, fill)
        got = np.where(take, 1.0, got)
    mean = (rgb * a).reshape(-1, 3).sum(0) / max(a.sum(), 1e-4)
    fill = np.where(got > 0, fill, mean)
    rgb = np.where(a > 0, rgb, fill)
    out = np.dstack([np.clip(rgb, 0, 1), a])
    img = Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGBA")
    img.save(os.path.join(OUT_DIR, name), optimize=True)
    print("wrote", name)


# ---------------------------------------------------------------- (a) Big-O study notes
def notes_a():
    rng = np.random.default_rng(101)
    H = int(980 * SS)
    W = int(H * 148 / 210)  # A5 portrait
    rgb, grain = make_paper(W, H, (247, 244, 236), 11)
    # printed rules: pale blue lines every ~6.5 mm, red margin
    pr = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(pr)
    pitch = H / 33.0
    top = pitch * 3.2
    rules = [top + i * pitch for i in range(30)]
    for y in rules:
        dr.line([(0, y), (W, y)], fill=255, width=max(1, int(1.1 * SS)))
    rgb = apply_print(rgb, pr, (120, 165, 215), 0.55)
    mg = Image.new("L", (W, H), 0)
    mx = W * 0.135
    ImageDraw.Draw(mg).line([(mx, 0), (mx, H)], fill=255, width=int(1.2 * SS))
    rgb = apply_print(rgb, mg, (215, 95, 100), 0.55)
    # punched holes are not used on A5 pads; a perforated top edge instead (slightly ragged alpha)
    alpha = np.ones((H, W), np.float32)
    perf = rng.uniform(0.0, 1.0, W) < 0.5
    alpha[:2 * SS, perf] = 0

    ink = Ink((W, H), (28, 48, 140), "ballpoint")
    sz = 31
    L = mx + 14 * SS
    # date top right
    hand_text(ink, W - 150 * SS, rules[0] - pitch * 1.05, "Mon 14/12", F_CAVEAT, 25, rng, wght=450)
    # title
    x_end = hand_text(ink, L + 40 * SS, rules[1] - 4 * SS, "Big-O cheat sheet", F_CAVEAT, 46, rng, wght=600, rot=2.5)
    hand_line(ink, [(L + 36 * SS, rules[1] + 6 * SS), (x_end + 6 * SS, rules[1] + 3 * SS)], 1.6, rng)
    hand_line(ink, [(L + 50 * SS, rules[1] + 12 * SS), (x_end - 20 * SS, rules[1] + 10 * SS)], 1.3, rng)

    lines = [
        ("O(1)", "hash lookup, array index"),
        ("O(log n)", "binary search (sorted!)"),
        ("O(n)", "linear scan, one loop"),
        ("O(n log n)", "merge sort, heapsort"),
        ("O(n^2)", "bubble / insertion, 2 nested loops"),
    ]
    r = 3
    for k, (a, b) in enumerate(lines):
        y = rules[r + k] - 5 * SS
        hand_text(ink, L, y, "•", F_CAVEAT, sz, rng)
        if a.endswith("^2)"):
            xe = hand_text(ink, L + 18 * SS, y, a[:-3], F_CAVEAT, sz, rng, wght=600)
            xe = hand_text(ink, xe + 1 * SS, y - 12 * SS, "2", F_CAVEAT, 20, rng, wght=600)
            xe = hand_text(ink, xe + 2 * SS, y, ")", F_CAVEAT, sz, rng, wght=600)
        else:
            xe = hand_text(ink, L + 18 * SS, y, a, F_CAVEAT, sz, rng, wght=600)
        hand_text(ink, max(xe + 14 * SS, L + 150 * SS), y, b, F_CAVEAT, sz, rng, wght=420)
    # box around the O(n log n) row to mark it
    yb = rules[r + 3]
    hand_ellipse(ink, L + 76 * SS, yb - 14 * SS, 72 * SS, 18 * SS, 1.3, rng, overshoot=0.2)

    # crossed-out line, then the correction
    r2 = r + 6
    y = rules[r2] - 5 * SS
    xe = hand_text(ink, L, y, "quicksort is always n log n", F_CAVEAT, sz, rng, wght=420)
    hand_line(ink, [(L - 4 * SS, y - 9 * SS), (xe + 4 * SS, y - 13 * SS)], 1.7, rng, wobble=1.5)
    hand_line(ink, [(L, y - 5 * SS), (xe, y - 10 * SS)], 1.5, rng, wobble=1.5)
    y = rules[r2 + 1] - 5 * SS
    xe = hand_text(ink, L, y, "quicksort: avg n log n, worst n²", F_CAVEAT, sz, rng, wght=500)
    hand_text(ink, xe + 10 * SS, y, "(bad pivot!)", F_CAVEAT, 26, rng, wght=420)

    # merge sort diagram
    r3 = r2 + 3
    hand_text(ink, L, rules[r3] - 5 * SS, "merge sort:", F_CAVEAT, sz, rng, wght=600)
    cx = W * 0.56
    bw, bh = 30 * SS, 26 * SS
    rows = [
        [[5, 2, 8, 1, 9, 3]],
        [[5, 2, 8], [1, 9, 3]],
        [[5], [2, 8], [1], [9, 3]],
        [[2, 5, 8], [1, 3, 9]],
        [[1, 2, 3, 5, 8, 9]],
    ]
    y0 = rules[r3 + 1] - 2 * SS
    dy = pitch * 1.55
    centers = []
    for ri, groups in enumerate(rows):
        total = sum(len(g) for g in groups) * bw + (len(groups) - 1) * 26 * SS
        x = cx - total / 2
        yy = y0 + ri * dy
        cs = []
        for g in groups:
            gx0 = x
            for v in g:
                hand_text(ink, x + 9 * SS, yy + bh - 6 * SS, str(v), F_CAVEAT, 27, rng, wght=500, rot=4)
                x += bw
            hand_rect(ink, gx0, yy, x, yy + bh, 1.2, rng, wobble=0.6)
            for i in range(1, len(g)):
                xi = gx0 + i * bw
                hand_line(ink, [(xi, yy + 2 * SS), (xi, yy + bh - 2 * SS)], 1.0, rng, wobble=0.4)
            cs.append(((gx0 + x) / 2, yy, yy + bh))
            x += 26 * SS
        centers.append(cs)
    # arrows between rows
    for ri in range(len(rows) - 1):
        a, b = centers[ri], centers[ri + 1]
        if len(b) > len(a):
            for i, (ax, _, ab) in enumerate(a):
                for (bx, bt, _) in b[2 * i:2 * i + 2]:
                    hand_arrow(ink, (ax + (bx - ax) * 0.25, ab + 4 * SS), (bx, bt - 4 * SS), 1.1, rng, head=7)
        else:
            for j, (bx, bt, _) in enumerate(b):
                for (ax, _, ab) in a[2 * j:2 * j + 2]:
                    hand_arrow(ink, (ax, ab + 4 * SS), (bx + (ax - bx) * 0.25, bt - 4 * SS), 1.1, rng, head=7)
    xs = hand_text(ink, cx + 160 * SS, y0 + 1.0 * dy + bh * 0.8, "split", F_CAVEAT, 26, rng, wght=420)
    hand_arrow(ink, (cx + 158 * SS, y0 + 1.0 * dy + bh * 0.5), (cx + 112 * SS, y0 + 1.0 * dy + bh * 0.5),
               1.1, rng, head=7)
    xm = hand_text(ink, cx + 160 * SS, y0 + 3.0 * dy + bh * 0.8, "merge", F_CAVEAT, 26, rng, wght=420)
    hand_arrow(ink, (cx + 158 * SS, y0 + 3.0 * dy + bh * 0.5), (cx + 112 * SS, y0 + 3.0 * dy + bh * 0.5),
               1.1, rng, head=7)

    # footnote with an arrow
    r4 = r3 + 10
    y = rules[r4] - 5 * SS
    xe = hand_text(ink, L, y, "extra space: merge O(n), heap O(1)", F_CAVEAT, sz, rng, wght=420)
    y = rules[r4 + 1] - 5 * SS
    hand_arrow(ink, (L + 2 * SS, y - 10 * SS), (L + 34 * SS, y - 10 * SS), 1.3, rng, head=8)
    hand_text(ink, L + 44 * SS, y, "stable? merge yes, quick no", F_CAVEAT, 28, rng, wght=420)
    y = rules[r4 + 3] - 5 * SS
    xe = hand_text(ink, L, y, "drop constants, keep the biggest term", F_CAVEAT, sz, rng, wght=500)
    hand_line(ink, [(L, y + 8 * SS), (xe, y + 6 * SS)], 1.2, rng, wobble=2)

    rgb = apply_ink(rgb, grain, ink, 7)
    page = to_rgba(rgb, alpha)
    finish(place_centered(page), "notes_a_bigo_cheatsheet.png")


# ---------------------------------------------------------------- (b) pencil training plan
def notes_b():
    rng = np.random.default_rng(202)
    H = int(980 * SS)
    W = int(H * 148 / 210)
    rgb, grain = make_paper(W, H, (246, 245, 240), 22)
    # dot grid, 5 mm
    pr = Image.new("L", (W, H), 0)
    dr = ImageDraw.Draw(pr)
    step = W / 29.6
    rr = 1.3 * SS
    yy = step * 1.5
    while yy < H - step:
        xx = step * 1.3
        while xx < W - step:
            dr.ellipse([xx - rr, yy - rr, xx + rr, yy + rr], fill=255)
            xx += step
        yy += step
    rgb = apply_print(rgb, pr, (150, 150, 150), 0.6)
    alpha = np.ones((H, W), np.float32)

    ink = Ink((W, H), (44, 44, 52), "pencil")
    L = step * 2.3
    xe = hand_text(ink, L, step * 4.4, "TRAINING WEEK", F_SHADOWS, 50, rng, rot=2)
    hand_line(ink, [(L - 4 * SS, step * 4.4 + 10 * SS), (xe + 10 * SS, step * 4.4 + 6 * SS)], 2.0, rng, wobble=2)
    hand_text(ink, xe + 24 * SS, step * 4.4, "wk 3", F_KALAM_L, 28, rng)

    days = [
        ("Mon", "easy run 5k + core 15 min", True),
        ("Tue", "boxing: pads, bag 6 x 3 min", True),
        ("Wed", "rest, stretch, foam roll", False),
        ("Thu", "intervals 6 x 400 m, 90 s jog", False),
        ("Fri", "boxing: footwork + light spar", False),
        ("Sat", "long run 10k, slow", False),
        ("Sun", "rest", False),
    ]
    y = step * 7.5
    col2 = L + 92 * SS
    for name, what, done in days:
        hand_text(ink, L, y, name, F_KALAM, 30, rng, rot=2.5)
        hand_text(ink, col2, y, what, F_KALAM_L, 28, rng, rot=2.5)
        # tick box at right
        bx = W - step * 3.0
        hand_rect(ink, bx, y - 22 * SS, bx + 20 * SS, y - 2 * SS, 1.5, rng, wobble=0.6)
        if done:
            hand_line(ink, [(bx + 3 * SS, y - 12 * SS), (bx + 9 * SS, y - 4 * SS), (bx + 24 * SS, y - 30 * SS)],
                      2.0, rng, wobble=0.6)
        y += step * 2.6
    # vertical divider between day and plan
    hand_line(ink, [(col2 - 14 * SS, step * 6.2), (col2 - 12 * SS, y - step * 2.0)], 1.2, rng, wobble=2)

    # goal circled
    y += step * 1.0
    gx = L + 10 * SS
    xe = hand_text(ink, gx, y, "goal: 5k under 25:00", F_SHADOWS, 38, rng)
    hand_ellipse(ink, (gx + xe) / 2, y - 14 * SS, (xe - gx) / 2 + 40 * SS, 38 * SS, 1.8, rng, overshoot=0.25)
    hand_arrow(ink, (xe + 10 * SS, y + 30 * SS), (xe - 20 * SS, y + 100 * SS), 1.6, rng, head=12, curve=0.35)
    hand_text(ink, xe - 150 * SS, y + 136 * SS, "PB now 26:40", F_KALAM_L, 28, rng)

    y += step * 9.0
    hand_text(ink, L, y, "bag: wraps, gum shield, rope", F_KALAM_L, 28, rng)
    y += step * 2.2
    hand_text(ink, L, y, "sleep 8h, water 3L", F_KALAM_L, 28, rng)
    # a light erased smudge near the top (graphite ghost)
    sm = Ink((W, H), (90, 90, 95), "pencil")
    hand_text(sm, W - 220 * SS, step * 7.5 - step * 1.3, "4k?", F_KALAM_L, 26, rng, alpha=(0.25, 0.35))
    rgb = apply_ink(rgb, grain, sm, 4)
    rgb = apply_ink(rgb, grain, ink, 8)
    page = to_rgba(rgb, alpha)
    finish(place_centered(page), "notes_b_training_plan_pencil.png")


# ---------------------------------------------------------------- (c) sticky notes
def sticky(color, seed, title, items, marker=(30, 30, 34)):
    rng = np.random.default_rng(seed)
    S = int(400 * SS)
    rgb, grain = make_paper(S, S, color, seed + 5, grain_amt=0.03, edge_dark=0.03)
    yy = np.mgrid[0:S, 0:S][0] / S
    # glue strip at the top is a touch denser, the free bottom lifts and catches light
    rgb *= (1 - 0.035 * np.clip((0.16 - yy) / 0.16, 0, 1))[..., None]
    rgb *= (1 + 0.04 * np.clip((yy - 0.78) / 0.22, 0, 1) ** 1.5)[..., None]
    ink = Ink((S, S), marker, "marker")
    L = 34 * SS
    y = 82 * SS
    xe = hand_text(ink, L, y, title, F_KALAM_B, 46, rng, rot=3, alpha=(0.9, 1.0))
    hand_line(ink, [(L, y + 12 * SS), (xe, y + 9 * SS)], 3.2, rng, wobble=1.5, alpha=(0.9, 1))
    y += 74 * SS
    for text, done in items:
        hand_rect(ink, L, y - 28 * SS, L + 26 * SS, y - 2 * SS, 2.6, rng, wobble=0.8, alpha=(0.9, 1))
        if done:
            hand_line(ink, [(L + 4 * SS, y - 16 * SS), (L + 12 * SS, y - 5 * SS), (L + 32 * SS, y - 38 * SS)],
                      3.4, rng, wobble=0.6, alpha=(0.9, 1))
        xe = hand_text(ink, L + 42 * SS, y, text, F_KALAM_B, 36, rng, rot=3, alpha=(0.88, 1.0))
        if done:
            hand_line(ink, [(L + 40 * SS, y - 12 * SS), (xe + 4 * SS, y - 14 * SS)], 2.6, rng, wobble=1, alpha=(0.85, 1))
        y += 66 * SS
    rgb = apply_ink(rgb, grain, ink, seed)
    alpha = np.ones((S, S), np.float32)
    return to_rgba(rgb, alpha)


def notes_c():
    canvas = Image.new("RGBA", (C, C), (0, 0, 0, 0))
    notes = [
        (sticky((247, 226, 120), 31, "today", [("fix shader bug", True), ("push branch", False),
                                              ("review PR", False)]), -4.0, (60, 70)),
        (sticky((188, 204, 170), 32, "run", [("5k easy", True), ("stretch", True),
                                            ("new laces", False)]), 3.0, (1060, 90)),
        (sticky((244, 184, 196), 33, "boxing", [("6pm class", False), ("wash wraps", False),
                                               ("skip rope 10'", True)]), -1.5, (560, 1080)),
    ]
    for img, ang, (x, y) in notes:
        img = img.rotate(ang, resample=Image.BICUBIC, expand=True, fillcolor=(0, 0, 0, 0))
        canvas.alpha_composite(img, (x * SS // 2, y * SS // 2))
    finish(canvas, "notes_c_sticky_notes.png")


# ---------------------------------------------------------------- (d) torn graph paper room sketch
def torn_profile(n, rng, amp):
    p = np.cumsum(rng.normal(0, 1, n))
    p -= np.linspace(p[0], p[-1], n)
    p = p / (np.abs(p).max() + 1e-9) * amp
    p += rng.normal(0, amp * 0.08, n)  # small fibre teeth
    return p


def notes_d():
    rng = np.random.default_rng(404)
    W = int(900 * SS)
    H = int(940 * SS)
    rgb, grain = make_paper(W, H, (248, 248, 244), 44, grain_amt=0.03)
    # 5 mm grid, darker every 2 cm
    sq = W / 36.0
    gr = Image.new("L", (W, H), 0)
    gm = Image.new("L", (W, H), 0)
    d1, d2 = ImageDraw.Draw(gr), ImageDraw.Draw(gm)
    for i in range(0, 80):
        v = i * sq
        if v > W and v > H:
            break
        tgt = d2 if i % 4 == 0 else d1
        if v <= W:
            tgt.line([(v, 0), (v, H)], fill=255, width=max(1, int(0.9 * SS)))
        if v <= H:
            tgt.line([(0, v), (W, v)], fill=255, width=max(1, int(0.9 * SS)))
    rgb = apply_print(rgb, gr, (110, 170, 175), 0.38)
    rgb = apply_print(rgb, gm, (90, 150, 160), 0.62)

    # torn top and left edges; straight cut on the other two
    alpha = np.ones((H, W), np.float32)
    top = 26 * SS + torn_profile(W, rng, 16 * SS)
    left = 22 * SS + torn_profile(H, rng, 12 * SS)
    Y, X = np.mgrid[0:H, 0:W]
    dist = np.minimum(Y - top[None, :], X - left[:, None])
    alpha = np.clip(dist / (1.5 * SS), 0, 1)
    # torn fibre rim: thin, whiter, slightly see-through band along the tear
    fib = periodic_noise(H, W, 0.3, 45)
    rim = (dist > 0) & (dist < 7 * SS)
    rgb[rim] = rgb[rim] * 0.4 + np.array([0.985, 0.985, 0.975]) * 0.6
    alpha = np.where(rim, alpha * (0.75 + 0.25 * fib), alpha)
    alpha = np.where((dist < 0) & (dist > -4 * SS) & (fib > 0.62), 0.55, alpha)

    ink = Ink((W, H), (20, 20, 26), "fineliner")
    S = lambda v: v * sq  # grid units to pixels
    ox, oy = S(5), S(8)
    rw, rh = 24, 21   # room drawn at 1 square = 14 cm-ish
    t = S(0.6)
    # walls: double line
    for off in (0, t):
        hand_rect(ink, ox - off, oy - off, ox + S(rw) + off, oy + S(rh) + off, 1.5, rng, wobble=0.6)
    # window on top wall: gap with three thin lines
    wx0, wx1 = ox + S(8), ox + S(17)
    hand_line(ink, [(wx0, oy - t / 2), (wx1, oy - t / 2)], 1.0, rng, wobble=0.3)
    for xw in (wx0, wx1):
        hand_line(ink, [(xw, oy - t - 3 * SS), (xw, oy + 3 * SS)], 1.4, rng, wobble=0.3)
    hand_text(ink, wx0 + S(2.4), oy - t - 10 * SS, "window", F_SHADOWS, 28, rng)
    # door bottom right with swing arc
    dx = ox + S(rw - 6)
    dw = S(4.5)
    hand_line(ink, [(dx, oy + S(rh)), (dx, oy + S(rh) - dw)], 1.6, rng, wobble=0.3)
    arc = [(dx + dw * math.sin(a), oy + S(rh) - dw * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)]
    hand_line(ink, arc, 1.0, rng, wobble=0.4, alpha=(0.6, 0.75))
    hand_text(ink, dx + S(1.0), oy + S(rh) + S(1.8), "door", F_SHADOWS, 28, rng)
    # bed on the left wall with two pillows
    bx0, by0, bx1, by1 = ox + S(0.6), oy + S(4), ox + S(10.6), oy + S(18.4)
    hand_rect(ink, bx0, by0, bx1, by1, 1.6, rng, wobble=0.6)
    hand_rect(ink, bx0 + S(0.8), by0 + S(0.8), bx0 + S(4.6), by0 + S(3.0), 1.2, rng, wobble=0.5)
    hand_rect(ink, bx0 + S(5.6), by0 + S(0.8), bx0 + S(9.4), by0 + S(3.0), 1.2, rng, wobble=0.5)
    hand_line(ink, [(bx0, by0 + S(9)), (bx1, by0 + S(8.2))], 1.1, rng, wobble=2)  # duvet fold
    hand_text(ink, bx0 + S(3.4), by0 + S(7.0), "bed", F_SHADOWS, 34, rng)
    hand_text(ink, bx0 + S(2.4), by0 + S(12.2), "1.4 x 2.0", F_CAVEAT, 24, rng, wght=450)
    # desk on the right wall, chair circle
    kx0, ky0, kx1, ky1 = ox + S(rw - 5.2), oy + S(1.0), ox + S(rw - 0.6), oy + S(10)
    hand_rect(ink, kx0, ky0, kx1, ky1, 1.6, rng, wobble=0.6)
    hand_text(ink, kx0 + S(0.8), ky0 + S(5), "desk", F_SHADOWS, 32, rng)
    hand_rect(ink, kx0 + S(1.6), ky0 + S(1.0), kx0 + S(3.6), ky0 + S(2.8), 1.0, rng, wobble=0.4)  # laptop
    hand_ellipse(ink, kx0 - S(1.8), ky0 + S(5.4), S(1.5), S(1.5), 1.8, rng)
    hand_text(ink, kx0 - S(3.4), ky0 + S(8.4), "chair", F_CAVEAT, 26, rng, wght=450)
    # shelf / wardrobe on bottom wall
    hand_rect(ink, ox + S(11.4), oy + S(rh - 2.4), ox + S(16.8), oy + S(rh - 0.5), 1.4, rng, wobble=0.5)
    hand_text(ink, ox + S(12.0), oy + S(rh - 3.0), "shelf", F_CAVEAT, 26, rng, wght=450)
    # crossed-out first idea for the desk
    xe = hand_text(ink, ox + S(11.6), oy + S(15.8), "desk here?", F_CAVEAT, 26, rng, wght=450)
    hand_line(ink, [(ox + S(11.4), oy + S(15.4)), (xe + 6 * SS, oy + S(15.2))], 1.6, rng, wobble=1)
    hand_arrow(ink, (xe + 6 * SS, oy + S(14.6)), (kx0 + S(2.2), ky1 + 10 * SS), 1.4, rng, head=9, curve=0.25)
    # dimension line under the room
    dy_ = oy + S(rh) + S(4.0)
    hand_line(ink, [(ox, dy_), (ox + S(rw), dy_)], 1.0, rng, wobble=0.5)
    for xx in (ox, ox + S(rw)):
        hand_line(ink, [(xx, dy_ - S(0.7)), (xx, dy_ + S(0.7))], 1.0, rng, wobble=0.2)
    hand_text(ink, ox + S(rw / 2 - 1.6), dy_ - S(0.4), "3.4 m", F_CAVEAT, 28, rng, wght=550)
    dx_ = ox - S(3.0)
    hand_line(ink, [(dx_, oy), (dx_, oy + S(rh))], 1.0, rng, wobble=0.5)
    for yv in (oy, oy + S(rh)):
        hand_line(ink, [(dx_ - S(0.7), yv), (dx_ + S(0.7), yv)], 1.0, rng, wobble=0.2)
    hand_text(ink, dx_ - S(1.2), oy - S(1.0), "3.0 m", F_CAVEAT, 26, rng, wght=550)
    # north arrow and title
    nx, ny = ox + S(rw) + S(3.5), oy + S(1.5)
    hand_arrow(ink, (nx, ny + S(3)), (nx, ny), 1.3, rng, head=10)
    hand_text(ink, nx - S(0.5), ny - S(0.8), "N", F_SHADOWS, 30, rng)
    xe = hand_text(ink, ox, oy - S(3.6), "my room v2", F_SHADOWS, 44, rng)
    hand_line(ink, [(ox - 3 * SS, oy - S(3.2)), (xe + 4 * SS, oy - S(3.4))], 1.6, rng, wobble=1.5)
    hand_text(ink, xe + S(1.5), oy - S(3.6), "(1 sq = 14 cm)", F_CAVEAT, 24, rng, wght=420)
    # light pencil hatch in the walking space
    pen = Ink((W, H), (70, 70, 75), "pencil")
    for i in range(9):
        x0 = ox + S(12) + i * S(0.7)
        hand_line(pen, [(x0, oy + S(13.4)), (x0 + S(2.6), oy + S(10.4))], 1.0, rng, wobble=0.4, alpha=(0.35, 0.5))
    rgb = apply_ink(rgb, grain, pen, 9)
    rgb = apply_ink(rgb, grain, ink, 10)
    page = to_rgba(rgb, alpha)
    finish(place_centered(page), "notes_d_room_sketch_graph_paper.png")


# ---------------------------------------------------------------- normal map
def normal_map():
    n = OUT
    fine = periodic_noise(n, n, 0.45, 501)
    mid = periodic_noise(n, n, 1.4, 502)
    fib = fibre_noise(n, n, 503)
    h = 0.55 * fine + 0.25 * mid + 0.2 * fib
    h = (h - h.min()) / (h.max() - h.min())
    strength = 2.2
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    nx, ny, nz = -dx, dy, np.ones_like(h)  # OpenGL / three.js convention (green = +Y up)
    l = np.sqrt(nx * nx + ny * ny + nz * nz)
    rgb = np.dstack([nx / l, ny / l, nz / l]) * 0.5 + 0.5
    Image.fromarray((rgb * 255 + 0.5).astype(np.uint8), "RGB").save(
        os.path.join(OUT_DIR, "paper_grain_normal.png"), optimize=True)
    print("wrote paper_grain_normal.png")


def preview():
    names = ["notes_a_bigo_cheatsheet.png", "notes_b_training_plan_pencil.png",
             "notes_c_sticky_notes.png", "notes_d_room_sketch_graph_paper.png",
             "paper_grain_normal.png"]
    tile = 512
    sheet = Image.new("RGBA", (tile * 3, tile * 2), (176, 140, 98, 255))  # warm oak-ish backdrop
    wood = periodic_noise(tile * 2, tile * 3, 1.2, 9)
    wood = np.dstack([176 + 30 * wood, 140 + 24 * wood, 98 + 16 * wood, np.full_like(wood, 255)])
    sheet = Image.fromarray(np.clip(wood, 0, 255).astype(np.uint8), "RGBA")
    for i, nme in enumerate(names):
        im = Image.open(os.path.join(OUT_DIR, nme)).convert("RGBA").resize((tile, tile), Image.LANCZOS)
        sheet.alpha_composite(im, ((i % 3) * tile, (i // 3) * tile))
    sheet.convert("RGB").save(os.path.join(OUT_DIR, "preview.png"), optimize=True)
    print("wrote preview.png")


if __name__ == "__main__":
    os.makedirs(OUT_DIR, exist_ok=True)
    notes_a()
    notes_b()
    notes_c()
    notes_d()
    normal_map()
    preview()
