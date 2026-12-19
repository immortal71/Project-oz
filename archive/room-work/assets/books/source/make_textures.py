"""Generate every book texture: spine atlas, cover atlas (front + back), roughness/metal maps, paper edges, oak.
All designs are original type-only layouts (no cover art, no logos). Fonts: OFL (fonts/), Inter, Caladea, Carlito.
Run: python3 make_textures.py   ->  tex/*.png|jpg + tex/atlas.json
"""
import json, math, os, random, hashlib, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from books_data import B, BY_ID, FOIL
from layout_spec import COVER_HI

OUT = os.path.join(HERE, 'tex'); os.makedirs(OUT, exist_ok=True)
F = os.path.join(HERE, 'fonts'); INTER = '/usr/share/fonts/opentype/inter'
FONTS = {
    'serif_b': f'{F}/CrimsonPro-Bold.ttf', 'serif': f'{F}/CrimsonPro-Regular.ttf', 'serif_i': f'{F}/CrimsonPro-Italic.ttf',
    'bask': f'{F}/LibreBaskerville-Regular.ttf', 'lora_b': f'{F}/Lora-Bold.ttf', 'lora': f'{F}/Lora-Regular.ttf', 'lora_i': f'{F}/Lora-Italic.ttf',
    'plex_b': f'{F}/IBMPlexSerif-Bold.ttf', 'plex': f'{F}/IBMPlexSerif-Regular.ttf', 'plex_i': f'{F}/IBMPlexSerif-Italic.ttf',
    'young': f'{F}/YoungSerif-Regular.ttf', 'gloock': f'{F}/Gloock-Regular.ttf', 'instr_serif': f'{F}/InstrumentSerif-Regular.ttf',
    'caladea_b': '/usr/share/fonts/truetype/crosextra/Caladea-Bold.ttf',
    'inter_k': f'{INTER}/Inter-Black.otf', 'inter_b': f'{INTER}/Inter-Bold.otf', 'inter_sb': f'{INTER}/Inter-SemiBold.otf',
    'inter_m': f'{INTER}/Inter-Medium.otf', 'inter': f'{INTER}/Inter-Regular.otf', 'inter_l': f'{INTER}/Inter-Light.otf',
    'interd_b': f'{INTER}/InterDisplay-Bold.otf', 'interd_k': f'{INTER}/InterDisplay-Black.otf', 'interd_l': f'{INTER}/InterDisplay-Light.otf',
    'work_b': f'{F}/WorkSans-Bold.ttf', 'work': f'{F}/WorkSans-Regular.ttf', 'isans_b': f'{F}/InstrumentSans-Bold.ttf', 'isans': f'{F}/InstrumentSans-Regular.ttf',
    'outfit_b': f'{F}/Outfit-Bold.ttf', 'brico_b': f'{F}/BricolageGrotesque-Bold.ttf', 'bigsh_b': f'{F}/BigShoulders-Bold.ttf',
    'carlito_b': '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', 'mono': f'{F}/IBMPlexMono-Regular.ttf', 'mono_b': f'{F}/IBMPlexMono-Bold.ttf',
}
_fc = {}
def font(key, px):
    px = max(4, int(px)); k = (key, px)
    if k not in _fc: _fc[k] = ImageFont.truetype(FONTS[key], px)
    return _fc[k]

def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def seed_of(s): return int(hashlib.md5(s.encode()).hexdigest()[:8], 16)
def lum(c): return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
def mix(a, b, t): return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))

# Per-template font pairs (title font, author font, small font). Chosen per book from these, deterministically.
TPL_FONTS = {
    'trade': [('serif_b', 'serif', 'inter_m'), ('inter_b', 'inter', 'inter_m'), ('lora_b', 'lora_i', 'inter_m'), ('young', 'inter_m', 'inter_m'),
              ('gloock', 'serif', 'inter_m'), ('work_b', 'work', 'work'), ('brico_b', 'inter', 'inter_m'), ('plex_b', 'plex_i', 'inter_m')],
    'block': [('interd_k', 'inter_sb', 'inter_m'), ('outfit_b', 'inter', 'inter_m'), ('bigsh_b', 'inter_sb', 'inter_m'), ('work_b', 'work', 'work')],
    'band': [('inter_b', 'inter', 'inter_m'), ('plex_b', 'plex', 'inter_m'), ('isans_b', 'isans', 'isans'), ('carlito_b', 'inter', 'inter_m')],
    'minimal': [('inter_sb', 'inter_l', 'inter'), ('interd_b', 'interd_l', 'inter'), ('isans_b', 'isans', 'isans'), ('bigsh_b', 'inter', 'inter')],
    'classic': [('bask', 'serif_i', 'serif'), ('serif', 'serif_i', 'serif'), ('lora', 'lora_i', 'lora'), ('instr_serif', 'serif_i', 'serif'), ('caladea_b', 'serif_i', 'serif')],
    'textbook': [('interd_k', 'inter_sb', 'inter_b'), ('inter_b', 'inter_m', 'inter_b'), ('work_b', 'work', 'work_b'), ('outfit_b', 'inter_m', 'inter_b')],
    'stack': [('plex_b', 'plex', 'plex'), ('serif_b', 'serif_i', 'serif')],
    'springer': [('inter_m', 'inter', 'inter_b')],
    'own': [('mono', 'mono', 'mono')],
}

def fit(text, fkey, max_w, max_h, start=None):
    """Largest font size whose rendered bbox fits in max_w x max_h."""
    lo, hi = 4, int(start or max_h * 1.4)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        f = font(fkey, mid); bb = f.getbbox(text)
        if bb[2] - bb[0] <= max_w and bb[3] - bb[1] <= max_h: lo = mid
        else: hi = mid - 1
    return font(fkey, lo)

def text_img(text, f, fill, track=0.0):
    """Render text tightly cropped on transparent; returns RGBA. track = letter spacing in em."""
    if track:
        widths = [f.getlength(ch) for ch in text]; sp = track * f.size
        w = int(sum(widths) + sp * (len(text) - 1)) + 4
    else:
        w = int(f.getlength(text)) + 4
    asc, desc = f.getmetrics(); h = asc + desc + 4
    im = Image.new('RGBA', (max(w, 1), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = 2
        for ch, cw in zip(text, widths): d.text((x, 2), ch, font=f, fill=fill); x += cw + sp
    else:
        d.text((2, 2), text, font=f, fill=fill)
    bb = im.getbbox() or (0, 0, 1, 1)
    # keep the full line height (ascender to descender) so baselines align, crop only horizontally
    return im.crop((bb[0], 0, bb[2], h)), (bb[1], bb[3])

def fit_track(text, fkey, max_w, max_h, track):
    lo, hi = 4, int(max_h * 1.6)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        im, (t, b) = text_img(text, font(fkey, mid), (0, 0, 0, 255), track)
        if im.width <= max_w and (b - t) <= max_h: lo = mid
        else: hi = mid - 1
    return font(fkey, lo)

def paste_text(canvas, mask, text, f, fill, cx, cy, track=0.0, anchor='c', foil=False, rot=0):
    """Paste text so its ink box is centred (or left/right aligned) at cx, cy. rot=90 turns it CCW."""
    im, (t, b) = text_img(text, f, fill + (255,), track)
    im = im.crop((0, t, im.width, b))
    if rot: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    x = cx - im.width // 2 if anchor == 'c' else (cx if anchor == 'l' else cx - im.width)
    y = cy - im.height // 2
    canvas.alpha_composite(im, (int(x), int(y)))
    if foil and mask is not None:
        a = im.split()[3]; mask.paste(255, (int(x), int(y)), a)
    return im.width, im.height

# ------------------------------------------------------------------ surface finish

rng_np = np.random.default_rng(7)
def noise(w, h, scale, seed):
    g = np.random.default_rng(seed)
    sw, sh = max(2, int(w / scale)), max(2, int(h / scale))
    small = g.random((sh, sw)).astype(np.float32)
    return np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255.0

def finish(img, b, part, rough_base, seed):
    """Apply print/cloth/lamination texture, edge rub and paperback reading creases. Returns (rgb image, roughness array 0..1)."""
    w, h = img.size; a = np.asarray(img.convert('RGB'), np.float32)
    r = np.full((h, w), rough_base, np.float32)
    n1 = noise(w, h, 3, seed) - 0.5; n2 = noise(w, h, 40, seed + 1) - 0.5
    kind = b['kind']; cloth = kind == 'hc' and b['tpl'] in ('classic', 'stack', 'band') and b['id'] not in ('sicp', 'pragprog', 'concrete', 'plonsey', 'ramsey', 'rudin')
    if cloth:  # book cloth: fine weave
        yy, xx = np.mgrid[0:h, 0:w]
        weave = (np.sin(xx * 2.2) * np.sin(yy * 2.2)) * 0.5
        a *= (1 + 0.05 * weave[..., None] + 0.05 * n1[..., None])
        r = np.clip(r + 0.08 * weave + 0.05 * n1, 0, 1)
    else:
        a *= (1 + 0.018 * n1[..., None] + 0.03 * n2[..., None])
        r = np.clip(r + 0.06 * n2 + 0.02 * n1, 0, 1)
    g = random.Random(seed)
    if part == 'spine':
        # rubbed head and tail: lighter, rougher
        prof = np.zeros(h, np.float32)
        k = int(h * 0.012) + 2
        prof[:k] = np.linspace(1, 0, k) ** 2; prof[-k:] = np.linspace(0, 1, k) ** 2
        wear = 0.10 if kind in ('pb', 'mm') else 0.05
        a = a + (255 - a) * (wear * prof[:, None, None]); r = np.clip(r + 0.25 * prof[:, None], 0, 1)
        if kind in ('pb', 'mm') and b['T'] > 12 and g.random() < 0.75:  # reading creases: thin pale lines along the spine
            for _ in range(g.randint(2, 6)):
                x0 = g.uniform(0.15, 0.85) * w; y0 = g.uniform(0.05, 0.5) * h; y1 = y0 + g.uniform(0.08, 0.35) * h
                wob = g.uniform(-0.015, 0.015) * w
                ys = np.arange(int(y0), min(h, int(y1)))
                xs = (x0 + wob * (ys - y0) / max(1, y1 - y0)).astype(int)
                for dx, s in ((0, 0.13 if lum(rgb(b['bg'])) < 90 else 0.2), (1, 0.04)):
                    xi = np.clip(xs + dx, 0, w - 1); a[ys, xi] = a[ys, xi] + (255 - a[ys, xi]) * s
                    r[ys, xi] = np.clip(r[ys, xi] + 0.3 * s, 0, 1)
    if kind == 'dj':  # dust jacket: a couple of tiny chips/creases at the head
        for _ in range(g.randint(0, 2)):
            x0 = int(g.uniform(0.1, 0.9) * w); ln = int(g.uniform(0.01, 0.025) * h)
            a[0:ln, max(0, x0 - 1):x0 + 1] = a[0:ln, max(0, x0 - 1):x0 + 1] * 0.9 + 255 * 0.1
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), r

ROUGH = {'pb': 0.52, 'mm': 0.6, 'dj': 0.38, 'hc': 0.5, 'tb': 0.3, 'own': 0.72}

# ------------------------------------------------------------------ spine templates (drawn landscape: x = head -> tail)

def pub_short(p):
    return {'The MIT Press': 'MIT PRESS', 'Cambridge University Press': 'CAMBRIDGE', 'Oxford University Press': 'OXFORD',
            'Princeton University Press': 'PRINCETON', 'University of Chicago Press': 'CHICAGO', 'Farrar, Straus and Giroux': 'FSG',
            'Vintage International': 'VINTAGE', 'Vintage Classics': 'VINTAGE', 'Penguin Classics': 'PENGUIN CLASSICS', 'Penguin Books': 'PENGUIN',
            'Ballantine Books': 'BALLANTINE', 'Alfred A. Knopf': 'KNOPF', 'Bantam Spectra': 'SPECTRA', 'Broadway Books': 'BROADWAY',
            'Modern Library': 'MODERN LIBRARY', 'Harper Perennial': 'HARPER PERENNIAL', 'Harper Business': 'HARPER BUSINESS', 'Crown Business': 'CROWN',
            'W. W. Norton': 'NORTON', 'W. H. Freeman': 'FREEMAN', 'Firefly Books': 'FIREFLY', 'Hachette Books': 'HACHETTE', 'William Morrow': 'MORROW',
            'Metropolitan Books': 'METROPOLITAN', 'Lioncrest Publishing': 'LIONCREST', 'North Point Press': 'NORTH POINT', 'Centerline Press': 'CENTERLINE',
            'Human Kinetics': 'HUMAN KINETICS', 'Mariner Books': 'MARINER', 'Athena Scientific': 'ATHENA SCIENTIFIC', 'Publish or Perish': 'PUBLISH OR PERISH',
            'Rob Fitzpatrick': '', 'Stripe Press': 'STRIPE PRESS', 'Tor Books': 'TOR', 'Addison-Wesley': 'ADDISON-WESLEY', 'Wolters Kluwer': 'WOLTERS KLUWER',
            'Elsevier': 'ELSEVIER', 'McGraw Hill': 'McGRAW HILL', 'McGraw-Hill': 'McGRAW-HILL', 'Hyperion': 'HYPERION', 'Scribner': 'SCRIBNER',
            'Basic Books': 'BASIC BOOKS', 'Springer': 'SPRINGER', 'Wiley': 'WILEY', 'Pearson': 'PEARSON', 'VeloPress': 'VELOPRESS', 'Bantam': 'BANTAM',
            "O'Reilly": "O'REILLY", 'Vintage': 'VINTAGE', 'Ace': 'ACE'}.get(p, p.upper())

def ed_label(b):
    e = b['ed']
    if not e: return ''
    if e.isdigit():
        n = int(e); suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
        return f'{n}{suf} Edition'
    return e

def pub_mark(canvas, mask, b, x0, x1, S, fg, acc, fsmall, horizontal):
    """Publisher imprint in the tail zone [x0, x1]: a small horizontal block (reads upright) or a run along the spine."""
    p = pub_short(b['publisher'])
    if not p: return
    L = x1 - x0
    if horizontal:
        words = p.split(' ')
        lines = [' '.join(words)] if len(p) <= 9 else ([' '.join(words[:len(words) // 2]), ' '.join(words[len(words) // 2:])] if len(words) > 1 else [p])
        lh = min(S * 0.17, L * 0.9 / (len(lines) + 0.3))
        blk = Image.new('RGBA', (int(S), int(L)), (0, 0, 0, 0))
        y = (L - lh * len(lines) * 1.25) / 2 + lh * 0.6
        for ln in lines:
            f = fit(ln, fsmall, S * 0.78, lh)
            paste_text(blk, None, ln, f, fg, S / 2, y, track=0.06); y += lh * 1.25
        blk = blk.rotate(90, expand=True)  # so it reads upright after the final clockwise turn
        canvas.alpha_composite(blk, (int(x0), 0))
    else:
        f = fit(p, fsmall, L * 0.9, S * 0.26)
        paste_text(canvas, mask, p, f, fg, (x0 + x1) / 2, S / 2, track=0.08)

def draw_spine(b, L, S):
    """Return RGBA landscape spine (L x S), and a foil mask."""
    g = random.Random(seed_of(b['id']))
    bg, fg, acc = rgb(b['bg']), rgb(b['fg']), rgb(b['acc'])
    im = Image.new('RGBA', (L, S), bg + (255,)); d = ImageDraw.Draw(im)
    mask = Image.new('L', (L, S), 0)
    foil = b['id'] in FOIL
    ft, fa, fs = g.choice(TPL_FONTS[b['tpl']])
    title = b['spine_title']; author = b['spine_author']; tpl = b['tpl']
    m = L * 0.045
    Smm = b['T']; horiz_pub = Smm >= 17
    tail = L * (0.13 if horiz_pub else 0.18)
    ttl = title.upper() if tpl in ('textbook', 'block', 'minimal', 'band') and len(title) < 34 else title
    if tpl == 'trade':
        au = author.upper() if g.random() < 0.6 else author
        fa_ = fit(au, fa, L * 0.24, S * 0.30)
        aw, _ = paste_text(im, mask, au, fa_, acc if lum(acc) - lum(bg) > 60 or lum(bg) - lum(acc) > 60 else fg, m, S / 2, track=0.08 if au.isupper() else 0, anchor='l')
        x0 = m + aw + L * 0.05; x1 = L - tail - L * 0.03
        f = fit(ttl, ft, x1 - x0, S * 0.56)
        paste_text(im, mask, ttl, f, fg, (x0 + x1) / 2, S / 2, foil=foil)
        pub_mark(im, mask, b, L - tail, L - m * 0.5, S, fg, acc, fs, horiz_pub)
    elif tpl == 'block':
        bl = L * 0.24
        d.rectangle([0, 0, bl, S], fill=acc)
        au = author.upper()
        f = fit(au, fa, bl * 0.84, S * 0.30); paste_text(im, mask, au, f, bg if abs(lum(bg) - lum(acc)) > 60 else fg, bl / 2, S / 2, track=0.1)
        x0, x1 = bl + L * 0.05, L - tail - L * 0.03
        f = fit(ttl, ft, x1 - x0, S * 0.62); paste_text(im, mask, ttl, f, fg, (x0 + x1) / 2, S / 2)
        pub_mark(im, mask, b, L - tail, L - m * 0.5, S, fg, acc, fs, horiz_pub)
    elif tpl == 'band':
        bw = max(2, L * 0.012)
        for x in (L * 0.06, L - tail - L * 0.015):
            d.rectangle([x, 0, x + bw, S], fill=acc)
        d.rectangle([0, 0, L * 0.06 - bw, S], fill=acc)
        x0 = L * 0.06 + bw + L * 0.04; x1 = L - tail - L * 0.05
        if b['ed'] and S > 20:
            el = ed_label(b).upper()
        else: el = ''
        aw_max = (x1 - x0) * 0.30
        au = author
        fA = fit(au, fa, aw_max, S * 0.28)
        aw, _ = paste_text(im, mask, au, fA, fg if lum(fg) != lum(bg) else acc, x1, S / 2, anchor='r')
        f = fit(ttl, ft, (x1 - x0) - aw - L * 0.04, S * 0.5)
        paste_text(im, mask, ttl, f, fg, x0, S / 2, anchor='l', foil=foil)
        if el:
            fE = fit(el, fs, L * 0.05, S * 0.18)
        pub_mark(im, mask, b, L - tail, L - m * 0.5, S, fg, acc, fs, horiz_pub)
    elif tpl == 'minimal':
        au = author.upper() if g.random() < 0.5 else author
        sep = L * 0.035
        f = fit(ttl, ft, L * 0.55, S * 0.5)
        tw, _ = paste_text(im, mask, ttl, f, fg, m * 1.4, S / 2, anchor='l')
        fA = fit(au, fa, L - tail - (m * 1.4 + tw + sep) - L * 0.03, S * 0.36)
        paste_text(im, mask, au, fA, acc if abs(lum(acc) - lum(bg)) > 50 else fg, m * 1.4 + tw + sep, S / 2, anchor='l', track=0.05 if au.isupper() else 0)
        pub_mark(im, mask, b, L - tail, L - m * 0.5, S, fg, acc, fs, horiz_pub)
    elif tpl == 'classic':
        lw = max(1, int(S * 0.04))
        for x in (L * 0.05, L * 0.05 + lw * 3, L - tail - L * 0.02, L - tail - L * 0.02 - lw * 3):
            d.rectangle([x, S * 0.12, x + lw, S * 0.88], fill=acc)
        x0, x1 = L * 0.05 + lw * 6, L - tail - L * 0.02 - lw * 6
        au = author
        fA = fit(au, fa, (x1 - x0) * 0.32, S * 0.40)
        aw, _ = paste_text(im, mask, au, fA, fg, x1 - L * 0.01, S / 2, anchor='r')
        ttlc = title.upper() if len(title) < 26 else title
        f = fit_track(ttlc, ft, (x1 - x0) - aw - L * 0.06, S * 0.42, 0.06 if ttlc.isupper() else 0)
        paste_text(im, mask, ttlc, f, fg, x0 + L * 0.02, S / 2, anchor='l', track=0.06 if ttlc.isupper() else 0, foil=foil)
        pub_mark(im, mask, b, L - tail, L - m * 0.5, S, fg, acc, fs, horiz_pub)
    elif tpl == 'textbook':
        # head: edition badge on an accent band; body: big bold title + author line; tail: publisher block
        hb = L * 0.15
        d.rectangle([0, 0, hb, S], fill=acc)
        if b['ed']:
            blk = Image.new('RGBA', (S, int(hb)), (0, 0, 0, 0)); bd = ImageDraw.Draw(blk)
            rr = min(S, hb) * 0.36; cx, cy = S / 2, hb / 2
            bd.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=bg)
            n = b['ed']; lab = n + ('e' if n.isdigit() else '')
            f = fit(lab, fs, rr * 1.3, rr * 0.9); paste_text(blk, None, lab, f, fg if lum(fg) != lum(bg) else acc, cx, cy)
            im.alpha_composite(blk.rotate(90, expand=True), (0, 0))
        tb = L * 0.16
        d.rectangle([L - tb, 0, L, S], fill=mix(bg, (0, 0, 0), 0.35) if lum(bg) > 60 else mix(bg, (255, 255, 255), 0.12))
        x0, x1 = hb + L * 0.035, L - tb - L * 0.03
        words = ttl.split(' ')
        two = S > L * 0.16 and len(ttl) > 14
        if two:
            # split title into 2 balanced lines
            best = None
            for i in range(1, len(words)):
                a1, a2 = ' '.join(words[:i]), ' '.join(words[i:]); sc = abs(len(a1) - len(a2))
                if best is None or sc < best[0]: best = (sc, a1, a2)
            l1, l2 = best[1], best[2]
            fsz = min(fit(l1, ft, x1 - x0, S * 0.27).size, fit(l2, ft, x1 - x0, S * 0.27).size)
            f = font(ft, fsz)
            paste_text(im, mask, l1, f, fg, x0, S * 0.25, anchor='l', foil=foil)
            paste_text(im, mask, l2, f, fg, x0, S * 0.53, anchor='l', foil=foil)
            fA = fit(author, fa, x1 - x0, S * 0.13); paste_text(im, mask, author, fA, acc if abs(lum(acc) - lum(bg)) > 50 else fg, x0, S * 0.8, anchor='l')
        else:
            f = fit(ttl, ft, x1 - x0, S * 0.42)
            paste_text(im, mask, ttl, f, fg, x0, S * 0.38, anchor='l', foil=foil)
            fA = fit(author, fa, x1 - x0, S * 0.2); paste_text(im, mask, author, fA, acc if abs(lum(acc) - lum(bg)) > 50 else fg, x0, S * 0.76, anchor='l')
        pub_mark(im, mask, b, L - tb, L - m * 0.3, S, (255, 255, 255), acc, fs, True)
    elif tpl == 'stack':
        # horizontal lines at the head (reads upright), big title along the spine, volume numeral, authors at the tail
        head = Image.new('RGBA', (S, int(L * 0.30)), (0, 0, 0, 0)); hd = ImageDraw.Draw(head)
        lw = max(1, int(S * 0.025))
        hd.rectangle([S * 0.1, L * 0.02, S * 0.9, L * 0.02 + lw], fill=fg); hd.rectangle([S * 0.1, L * 0.28 - lw, S * 0.9, L * 0.28], fill=fg)
        if b['vol']:
            lines = ['THE FEYNMAN', 'LECTURES ON', 'PHYSICS']
            y = L * 0.045
            for ln in lines:
                f = fit(ln, fs, S * 0.76, L * 0.022); paste_text(head, None, ln, f, fg, S / 2, y + L * 0.012); y += L * 0.03
            f = fit(b['vol'], ft, S * 0.7, L * 0.12); paste_text(head, None, b['vol'], f, fg, S / 2, L * 0.2)
            hm = head.split()[3]; head = head.rotate(90, expand=True); im.alpha_composite(head, (0, 0))
            mask.paste(255, (0, 0), head.split()[3])
            au = 'FEYNMAN · LEIGHTON · SANDS'
            f = fit(au, fa, L * 0.44, S * 0.2); paste_text(im, mask, au, f, fg, L * 0.6, S / 2, track=0.1, foil=True)
            vt = {'I': 'MAINLY MECHANICS, RADIATION, AND HEAT', 'II': 'MAINLY ELECTROMAGNETISM AND MATTER', 'III': 'QUANTUM MECHANICS'}[b['vol']]
        else:
            ttlu = title.upper()
            f = fit_track(ttlu, ft, L * 0.42, S * 0.42, 0.18); paste_text(im, mask, ttlu, f, fg, L * 0.08, S / 2, track=0.18, anchor='l', foil=foil)
            au = author.split(' ')[-1].upper()
            blk = Image.new('RGBA', (S, int(L * 0.12)), (0, 0, 0, 0))
            f = fit(au, fa, S * 0.8, L * 0.035); paste_text(blk, None, au, f, fg, S / 2, L * 0.06, track=0.1)
            blk = blk.rotate(90, expand=True); im.alpha_composite(blk, (int(L * 0.6), 0)); mask.paste(255, (int(L * 0.6), 0), blk.split()[3])
        pub_mark(im, mask, b, L * 0.86, L - m * 0.4, S, fg, acc, fs, True)
        if foil:  # the horizontal elements are foil too
            pass
    elif tpl == 'springer':
        hb = L * 0.085
        d.rectangle([0, 0, hb, S], fill=acc)
        au = author
        fA = fit(au, fa, L * 0.3, S * 0.3)
        aw, _ = paste_text(im, mask, au, fA, acc, hb + L * 0.03, S / 2, anchor='l')
        x0 = hb + L * 0.03 + aw + L * 0.04; x1 = L - L * 0.14
        f = fit(title, ft, x1 - x0, S * 0.42); paste_text(im, mask, title, f, acc, x0, S / 2, anchor='l')
        if b['ed']:
            e = ed_label(b)
            blk = Image.new('RGBA', (S, int(L * 0.11)), (0, 0, 0, 0))
            f = fit(e.split(' ')[0], fs, S * 0.7, L * 0.03); paste_text(blk, None, e.split(' ')[0], f, acc, S / 2, L * 0.055)
            im.alpha_composite(blk.rotate(90, expand=True), (int(L - L * 0.125), 0))
    elif tpl == 'own':
        d.rectangle([L * 0.05, S * 0.2, L * 0.05 + 2, S * 0.8], fill=acc)
        f = fit(title, ft, L * 0.6, S * 0.3)
        paste_text(im, mask, title, f, fg, L * 0.09, S / 2, anchor='l', track=0.04)
    return im, mask

# ------------------------------------------------------------------ covers (drawn upright: x = spine -> fore-edge, y = head -> tail)

def wrap(text, f, max_w):
    words = text.split(' '); lines = []; cur = ''
    for w_ in words:
        t = (cur + ' ' + w_).strip()
        if f.getlength(t) <= max_w or not cur: cur = t
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def motif(d, im, b, W, H, acc, fg, g):
    cat = b['cat']
    if cat in ('space',):
        for _ in range(int(W * H / 900)):
            x, y = g.uniform(0, W), g.uniform(0, H); r = g.choice([0.6, 0.8, 1.0, 1.4])
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(fg, (255, 255, 255), 0.4))
        r = W * g.uniform(0.32, 0.45); cx, cy = W * g.uniform(0.45, 0.7), H * g.uniform(0.5, 0.62)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=acc, width=max(2, int(W * 0.006)))
        d.ellipse([cx - r * 1.5, cy - r * 0.35, cx + r * 1.5, cy + r * 0.35], outline=mix(acc, fg, 0.3), width=max(1, int(W * 0.003)))
    elif cat in ('physics',):
        for k in range(5):
            pts = [(x, H * 0.62 + math.sin(x / W * math.pi * (2 + k)) * H * 0.04 * (k + 1) / 2) for x in np.linspace(W * 0.1, W * 0.9, 80)]
            d.line(pts, fill=acc, width=max(1, int(W * 0.004)))
    elif cat == 'maths':
        a, bb_ = W * 0.62, W * 0.62 / 1.618; x0, y0 = W * 0.19, H * 0.48
        for _ in range(7):
            d.rectangle([x0, y0, x0 + a, y0 + bb_], outline=acc, width=max(1, int(W * 0.004)))
            a, bb_ = bb_, a - bb_
            x0 += bb_ if False else 0
        cx, cy, r = W * 0.5, H * 0.66, W * 0.25
        d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=fg, width=max(1, int(W * 0.004)))
    elif cat == 'code':
        y = H * 0.5
        while y < H * 0.82:
            ind = g.choice([0, 0, 1, 2]) * W * 0.06; ln = g.uniform(0.15, 0.55) * W
            d.rounded_rectangle([W * 0.12 + ind, y, W * 0.12 + ind + ln, y + H * 0.012], radius=3, fill=mix(acc, (255, 255, 255) if lum(acc) < 128 else (0, 0, 0), g.uniform(0, 0.4)))
            y += H * 0.028
    elif cat in ('bio', 'onc', 'med'):
        for _ in range(g.randint(4, 8)):
            r = W * g.uniform(0.04, 0.16); cx, cy = W * g.uniform(0.15, 0.85), H * g.uniform(0.5, 0.85)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=acc, width=max(1, int(W * 0.005)))
            d.ellipse([cx - r * 0.3, cy - r * 0.3, cx + r * 0.3, cy + r * 0.3], fill=acc)
    elif cat == 'startup':
        d.ellipse([W * 0.3, H * 0.5, W * 0.7, H * 0.5 + W * 0.4], outline=acc, width=max(3, int(W * 0.02)))
    elif cat == 'sport':
        for k in range(6):
            y = H * 0.55 + k * H * 0.05
            d.line([(0, y), (W, y - W * 0.25)], fill=acc, width=max(1, int(W * 0.006)))
    else:
        d.rectangle([W * 0.07, H * 0.05, W * 0.93, H * 0.95], outline=acc, width=max(1, int(W * 0.004)))

def draw_cover(b, W, H):
    g = random.Random(seed_of(b['id'] + 'c'))
    bg, fg, acc = rgb(b['bg']), rgb(b['fg']), rgb(b['acc'])
    im = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(im)
    mask = Image.new('L', (W, H), 0)
    ft, fa, fs = g.choice(TPL_FONTS[b['tpl']])
    if b['kind'] == 'own':
        f = fit('PROOF COPY — NOT FOR SALE', 'mono', W * 0.8, H * 0.03); paste_text(im, None, 'PROOF COPY — NOT FOR SALE', f, (90, 90, 90), W / 2, H * 0.1)
        f = fit(b['title'].upper(), 'mono_b', W * 0.7, H * 0.06); paste_text(im, None, b['title'].upper(), f, fg, W / 2, H * 0.4)
        return im, mask
    motif(d, im, b, W, H, acc, fg, g)
    title = b['title']
    lines = wrap(title.upper() if b['tpl'] in ('block', 'textbook', 'minimal') else title, font(ft, int(W * 0.13)), W * 0.8)
    sz = int(W * 0.13)
    while sz > 8:
        f = font(ft, sz); lines = wrap(title.upper() if b['tpl'] in ('block', 'textbook', 'minimal') else title, f, W * 0.82)
        if len(lines) * sz * 1.1 < H * 0.32 and max(f.getlength(l) for l in lines) <= W * 0.84: break
        sz -= 2
    y = H * 0.14
    for ln in lines:
        paste_text(im, mask, ln, f, fg, W / 2, y + sz * 0.5, foil=b['id'] in FOIL); y += sz * 1.12
    if b['sub']:
        fsub = font(fa, max(8, int(sz * 0.32)))
        for ln in wrap(b['sub'], fsub, W * 0.76):
            paste_text(im, None, ln, fsub, mix(fg, bg, 0.2), W / 2, y + fsub.size * 0.7); y += fsub.size * 1.3
    if b['vol']:
        fv = font(ft, int(W * 0.22)); paste_text(im, mask, b['vol'], fv, fg, W / 2, H * 0.55, foil=True)
    au = b['authors'] if len(b['authors']) < 40 else b['author']
    au = au.split(' (')[0]
    fA = fit(au.upper(), fa, W * 0.8, H * 0.035)
    paste_text(im, None, au.upper(), fA, fg if b['cat'] not in ('space',) else mix(fg, acc, 0.3), W / 2, H * 0.9, track=0.1)
    e = ed_label(b)
    if e:
        fE = fit(e.upper(), fs, W * 0.5, H * 0.02); paste_text(im, None, e.upper(), fE, mix(fg, bg, 0.25), W / 2, H * 0.94, track=0.12)
    return im, mask

def draw_back(b, W, H):
    g = random.Random(seed_of(b['id'] + 'b'))
    bg, fg = rgb(b['bg']), rgb(b['fg'])
    im = Image.new('RGBA', (W, H), bg + (255,)); d = ImageDraw.Draw(im)
    tc = mix(bg, fg, 0.55)
    y = H * 0.14
    for _ in range(g.randint(7, 14)):
        ln = W * g.uniform(0.55, 0.78)
        d.rectangle([W * 0.12, y, W * 0.12 + ln, y + max(1, H * 0.006)], fill=tc); y += H * 0.02
    # barcode box (random bars, no digits)
    bx, by, bw, bh = W * 0.6, H * 0.8, W * 0.3, H * 0.1
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 250, 248))
    x = bx + bw * 0.08
    while x < bx + bw * 0.92:
        wd = g.choice([1, 1, 2, 3]) * max(1, bw / 110)
        d.rectangle([x, by + bh * 0.1, x + wd, by + bh * 0.78], fill=(20, 20, 20)); x += wd + g.choice([1, 2, 3]) * max(1, bw / 110)
    return im

# ------------------------------------------------------------------ packing

def shelf_pack(items, size, pad):
    """items: list of (key, w, h). Returns {key: (x, y, w, h)} or None if they do not fit."""
    order = sorted(items, key=lambda t: -t[2]); out = {}; x = pad; y = pad; rowh = 0
    for k, w, h in order:
        if w + 2 * pad > size or h + 2 * pad > size: return None
        if x + w + pad > size: x = pad; y += rowh + pad; rowh = 0
        if y + h + pad > size: return None
        out[k] = (x, y, w, h); x += w + pad; rowh = max(rowh, h)
    return out

def best_density(fn, size, pad, lo=0.2, hi=4.0):
    for _ in range(30):
        mid = (lo + hi) / 2
        if shelf_pack(fn(mid), size, pad): lo = mid
        else: hi = mid
    return lo, shelf_pack(fn(lo), size, pad)

def spine_len_mm(b):
    T = b['T']
    if b['kind'] in ('hc', 'tb', 'dj'):
        bulge = 0.12 * T; return T + 2.6 * bulge * bulge / T + 4  # arc + a little wrap onto the joints
    return T + 1.5

SS = 3  # supersampling for type

def build(group, ids, size=2048, csize=2048, mr_out=1024):
    pad = 6
    GB = [BY_ID[i] for i in ids]
    # ---- spine atlas (plus a swatch strip for flags/bookmarks/edges)
    def spine_items(dens):
        it = [(b['id'], int(math.ceil(spine_len_mm(b) * dens)), int(math.ceil(b['H'] * dens))) for b in GB]
        it.append(('__swatch', 160, 160)); return it
    dens, pk = best_density(spine_items, size, pad, hi=8.0)
    print(group, 'spine density px/mm', round(dens, 3))
    atlas = Image.new('RGB', (size, size), (128, 128, 128)); rmap = np.full((size, size), 0.5, np.float32); mmap = np.zeros((size, size), np.float32)
    meta = {'size': size, 'spine_density': dens, 'spine': {}, 'cover': {}, 'back': {}}
    for b in GB:
        x, y, w, h = pk[b['id']]
        L, S = h * SS, w * SS
        im, mask = draw_spine(b, L, S)
        im = im.rotate(-90, expand=True).resize((w, h), Image.LANCZOS).convert('RGB')
        mask = mask.rotate(-90, expand=True).resize((w, h), Image.LANCZOS)
        im, r = finish(im, b, 'spine', ROUGH[b['kind']], seed_of(b['id']))
        mk = np.asarray(mask, np.float32) / 255.0
        r = r * (1 - mk) + 0.22 * mk
        atlas.paste(im, (x, y)); rmap[y:y + h, x:x + w] = r; mmap[y:y + h, x:x + w] = mk * 0.95
        # bleed: extend the tile's edge pixels into the padding so mip levels do not pick up grey
        meta['spine'][b['id']] = [x / size, y / size, w / size, h / size]
    # swatches: 4x4 solid colours used for bookmarks, flags, edges
    sx, sy, sw, sh = pk['__swatch']
    SW = ['#f5d742', '#ff7a59', '#4fc3f7', '#8bc34a', '#e84b6a', '#f4f1ea', '#1d1d1d', '#c9a45c', '#d8432b', '#2f6db3', '#6b8f71', '#b8644a',
          '#e9e0cc', '#333a44', '#9aa3ad', '#ffffff']
    meta['swatch'] = {}
    for i, c in enumerate(SW):
        cx, cy = sx + (i % 4) * 40, sy + (i // 4) * 40
        atlas.paste(rgb(c), (cx, cy, cx + 40, cy + 40)); rmap[cy:cy + 40, cx:cx + 40] = 0.55
        meta['swatch'][c] = [(cx + 20) / size, (cy + 20) / size]
    bleed(atlas, pk, pad)
    atlas.save(f'{OUT}/{group}_spines.png'); atlas.save(f'{OUT}/{group}_spines.jpg', quality=89, optimize=True)
    save_mr(rmap, mmap, f'{OUT}/{group}_spines_mr', size, mr_out)

    # ---- cover atlas: fronts (weighted), backs (low)
    def cover_items(dens):
        it = []
        for b in GB:
            k = COVER_HI.get(b['id'], 1.0)
            it.append(('F' + b['id'], int(b['D'] * dens * k), int(b['H'] * dens * k)))
            it.append(('K' + b['id'], int(b['D'] * dens * 0.45), int(b['H'] * dens * 0.45)))
        return it
    cd, cp = best_density(cover_items, csize, pad, hi=8.0)
    print(group, 'cover density px/mm', round(cd, 3))
    cat_ = Image.new('RGB', (csize, csize), (128, 128, 128)); crm = np.full((csize, csize), 0.5, np.float32); cmm = np.zeros((csize, csize), np.float32)
    for b in GB:
        x, y, w, h = cp['F' + b['id']]
        im, mask = draw_cover(b, w * 2, h * 2)
        im = im.resize((w, h), Image.LANCZOS).convert('RGB'); mask = mask.resize((w, h), Image.LANCZOS)
        im, r = finish(im, b, 'cover', ROUGH[b['kind']], seed_of(b['id']) + 5)
        mk = np.asarray(mask, np.float32) / 255.0 if b['id'] in FOIL else np.zeros((h, w), np.float32)
        cat_.paste(im, (x, y)); crm[y:y + h, x:x + w] = r * (1 - mk) + 0.22 * mk; cmm[y:y + h, x:x + w] = mk * 0.95
        meta['cover'][b['id']] = [x / csize, y / csize, w / csize, h / csize]
        x, y, w, h = cp['K' + b['id']]
        im = draw_back(b, w * 2, h * 2).resize((w, h), Image.LANCZOS).convert('RGB')
        im, r = finish(im, b, 'cover', ROUGH[b['kind']], seed_of(b['id']) + 9)
        cat_.paste(im, (x, y)); crm[y:y + h, x:x + w] = r
        meta['back'][b['id']] = [x / csize, y / csize, w / csize, h / csize]
    bleed(cat_, cp, pad)
    cat_.save(f'{OUT}/{group}_covers.png'); cat_.save(f'{OUT}/{group}_covers.jpg', quality=86, optimize=True)
    save_mr(crm, cmm, f'{OUT}/{group}_covers_mr', csize, mr_out // 2)
    meta['cover_density'] = cd
    json.dump(meta, open(f'{OUT}/{group}_atlas.json', 'w'), indent=1)

def bleed(img, pk, pad):
    """Copy each tile's border outwards by `pad` px (avoids grey seams at mip levels)."""
    a = np.asarray(img).copy()
    for k, (x, y, w, h) in pk.items():
        x, y = int(x), int(y)
        for i in range(1, pad):
            if y - i >= 0: a[y - i, x:x + w] = a[y, x:x + w]
            if y + h - 1 + i < a.shape[0]: a[y + h - 1 + i, x:x + w] = a[y + h - 1, x:x + w]
        for i in range(1, pad):
            if x - i >= 0: a[max(0, y - pad + 1):y + h + pad - 1, x - i] = a[max(0, y - pad + 1):y + h + pad - 1, x]
            if x + w - 1 + i < a.shape[1]: a[max(0, y - pad + 1):y + h + pad - 1, x + w - 1 + i] = a[max(0, y - pad + 1):y + h + pad - 1, x + w - 1]
    img.paste(Image.fromarray(a))

def save_mr(r, m, path, size, out=1024):
    size = r.shape[0]
    arr = np.zeros((size, size, 3), np.uint8)
    arr[..., 0] = 255; arr[..., 1] = np.clip(r * 255, 0, 255); arr[..., 2] = np.clip(m * 255, 0, 255)
    Image.fromarray(arr).resize((out, out), Image.LANCZOS).save(path + '.jpg', quality=88)

# ------------------------------------------------------------------ paper edges and oak

def paper():
    """Page edges: left half white stock, right half cream stock. Pages run along u; v crosses the page stack (1 row ~ 0.12 mm, repeats)."""
    W, H = 512, 512; g = np.random.default_rng(3)
    img = np.zeros((H, W, 3), np.float32)
    for half, base in ((0, (240, 238, 232)), (1, (234, 224, 202))):
        v = 1 + g.normal(0, 0.03, H)
        gaps = g.random(H) < 0.2; v[gaps] *= 0.88
        sig = g.random(H) < 0.012; v[sig] *= 0.78
        col = np.array(base, np.float32)[None, None, :] * v[:, None, None]
        along = 1 + 0.025 * (noise(W // 2, H, 25, 11 + half) - 0.5)
        img[:, half * W // 2:(half + 1) * W // 2] = col * along[..., None]
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{OUT}/paper.jpg', quality=90)

def oak():
    """Light oak veneer, flat-sawn (cathedral figure), grain along u. 1024 x 1024 covering 1.0 m (u) x 0.5 m (v)."""
    W = H = 1024; g = np.random.default_rng(21)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    warp = (noise(W, H, 220, 1) - 0.5) * 70 + (noise(W, H, 70, 2) - 0.5) * 16
    # cathedral: elongated ellipses around a pith far off the board, two figures along the length
    kk = 0.26 * (1 + 0.25 * (noise(W, H, 300, 5) - 0.5))
    dist = np.sqrt(((yy - 1180) + warp) ** 2 + ((xx - 470) * kk) ** 2)
    # irregular ring period (narrow and wide years)
    per = 15 + 9 * noise(W, H, 400, 6)
    phase = dist / per
    fr = phase - np.floor(phase)
    late = np.exp(-fr * 5.5) * 0.9 + np.exp(-(1 - fr) * 22) * 0.5       # dark latewood edge fading into earlywood
    late *= 0.75 + 0.5 * noise(W, H, 50, 7)
    streak = noise(W, H, 2, 4)
    streak = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).resize((W // 40, H), Image.BILINEAR).resize((W, H), Image.BICUBIC), np.float32) / 255
    pr = (g.random((H, W // 8)) < 0.05).astype(np.float32) * (0.4 + 0.6 * (1 - fr[:, ::8]))
    pores = np.asarray(Image.fromarray((pr * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32) / 255
    base = np.array([206, 172, 128], np.float32); dark = np.array([150, 110, 70], np.float32)
    t = np.clip(0.42 * late + 0.22 * (streak - 0.5) + 0.35 * pores, 0, 1)
    col = base[None, None] * (1 - t[..., None]) + dark[None, None] * t[..., None]
    col *= (1 + 0.07 * (noise(W, H, 260, 9) - 0.5) + 0.03 * (noise(W, H, 20, 10) - 0.5))[..., None]
    Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(f'{OUT}/oak_col.jpg', quality=90)
    r = 0.52 + 0.14 * late + 0.12 * pores
    arr = np.zeros((H, W, 3), np.uint8); arr[..., 0] = 255; arr[..., 1] = np.clip(r * 255, 0, 255)
    Image.fromarray(arr).resize((512, 512), Image.LANCZOS).save(f'{OUT}/oak_mr.jpg', quality=90)
    hgt = -(0.5 * late + 1.2 * pores)
    dx = np.roll(hgt, -1, 1) - np.roll(hgt, 1, 1); dy = np.roll(hgt, -1, 0) - np.roll(hgt, 1, 0)
    nx, ny = -dx * 0.6, -dy * 0.6; nz = np.ones_like(nx); ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / ln, ny / ln, nz / ln], -1) * 0.5 + 0.5
    Image.fromarray((n * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f'{OUT}/oak_nrm.jpg', quality=92)

if __name__ == '__main__':
    from layout_spec import BOOKSHELF, WALL_A, WALL_B, DESK
    def ids_of(els): return [i for e in els if e[0] in ('up', 'stack') for i in e[1]] + [i for e in els if e[0] == 'ontop' for i in e[2]] + [e[1] for e in els if e[0] in ('lean', 'face')]
    shelf = [i for k in BOOKSHELF for i in ids_of(BOOKSHELF[k])]
    if 'oak' in sys.argv: oak(); sys.exit()
    build('shelf', shelf, 2048, 2048, 1024)
    build('walla', ids_of(WALL_A), 1024, 1024, 512)
    build('wallb', ids_of(WALL_B), 1024, 1024, 512)
    build('desk', DESK, 1024, 1024, 512)
    paper(); oak()
    print('done')
