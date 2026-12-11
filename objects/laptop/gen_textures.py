"""Generate laptop textures with PIL (run with system python3). Outputs into tex/ plus layout JSON."""
import json, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

D = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(D, "tex"); os.makedirs(T, exist_ok=True)
R = os.path.join(D, "raster")
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
MONOB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SANS = "/usr/share/fonts/opentype/inter/Inter-Medium.otf"
SANSB = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
if not os.path.exists(SANSB): SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
if not os.path.exists(SANS): SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
random.seed(7); np.random.seed(7)
F = lambda p, s: ImageFont.truetype(p, s)

# ---------------------------------------------------------------- screen
CODE = '''from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from openoncology.evidence import EvidenceTier, load_civic, load_oncokb_levels
from openoncology.oncotree import TumorType, resolve_oncotree_code

TIER_WEIGHT = {
    EvidenceTier.FDA_APPROVED: 1.00,
    EvidenceTier.GUIDELINE: 0.85,
    EvidenceTier.CLINICAL_TRIAL: 0.60,
    EvidenceTier.PRECLINICAL: 0.25,
}


@dataclass
class Candidate:
    drug: str
    gene: str
    variant: str
    tier: EvidenceTier
    tumor_types: set[str] = field(default_factory=set)
    score: float = 0.0


def tumor_type_gate(cand: Candidate, tumor: TumorType) -> float:
    """Down-weight evidence that comes from a different tissue of origin."""
    if tumor.code in cand.tumor_types:
        return 1.0
    if tumor.parent in cand.tumor_types:
        return 0.7  # same OncoTree branch, e.g. LUAD -> NSCLC
    return 0.3 if cand.tier is EvidenceTier.FDA_APPROVED else 0.0


# Hit@3 = 0.975, MRR = 0.946 on 215-case holdout (eval/holdout_v3.py)
def rank_candidates(
    variants: pd.DataFrame,
    tumor_code: str,
    top_k: int = 10,
) -> list[Candidate]:
    tumor = resolve_oncotree_code(tumor_code)
    evidence = load_civic().merge(load_oncokb_levels(), how="outer")
    hits = variants.merge(evidence, on=["gene", "hgvs_p"], how="inner")

    ranked: list[Candidate] = []
    for row in hits.itertuples(index=False):
        cand = Candidate(row.drug, row.gene, row.hgvs_p,
                         EvidenceTier(row.level), set(row.tumor_types))
        gate = tumor_type_gate(cand, tumor)
        if gate == 0.0:
            continue
        vaf = np.clip(row.vaf, 0.05, 1.0)
        cand.score = TIER_WEIGHT[cand.tier] * gate * (0.8 + 0.2 * vaf)
        ranked.append(cand)

    ranked.sort(key=lambda c: (-c.score, c.drug))
    return _dedupe_by_drug(ranked)[:top_k]
'''
COL = {Token.Keyword: (198, 120, 221), Token.Keyword.Namespace: (198, 120, 221), Token.Name.Function: (97, 175, 239),
       Token.Name.Class: (229, 192, 123), Token.Name.Builtin: (86, 182, 194), Token.Name.Decorator: (209, 154, 102),
       Token.Literal.String: (152, 195, 121), Token.Literal.String.Doc: (152, 195, 121), Token.Literal.Number: (209, 154, 102),
       Token.Comment: (110, 118, 135), Token.Operator: (171, 178, 191), Token.Keyword.Constant: (209, 154, 102)}


def tcol(tt):
    while tt is not Token:
        if tt in COL: return COL[tt]
        tt = tt.parent
    return (200, 204, 212)


def screen():
    W, H = 1920, 1200
    im = Image.new("RGB", (W, H), (30, 33, 39)); d = ImageDraw.Draw(im)
    f = F(MONO, 21); fs = F(SANS, 17); fsb = F(SANSB, 15)
    d.rectangle([0, 0, W, 34], fill=(24, 26, 31)); d.text((W // 2 - 150, 8), "rank.py — openoncology", font=fs, fill=(150, 156, 168))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]): d.ellipse([14 + i * 24, 10, 28 + i * 24, 24], fill=c)
    d.rectangle([0, 34, 56, H - 28], fill=(36, 39, 46)); d.rectangle([56, 34, 360, H - 28], fill=(33, 37, 43))
    for i in range(5): d.rounded_rectangle([16, 60 + i * 56, 40, 84 + i * 56], 4, outline=(110, 116, 128), width=2)
    d.text((76, 46), "EXPLORER", font=fsb, fill=(150, 156, 168))
    tree = [(0, "v OPENONCOLOGY"), (1, "> .github"), (1, "> data"), (1, "> eval"), (1, "v openoncology"), (2, "__init__.py"), (2, "evidence.py"),
            (2, "oncotree.py"), (2, "v ranking"), (3, "__init__.py"), (3, "features.py"), (3, "rank.py"), (3, "dedupe.py"), (2, "vcf_io.py"),
            (1, "> tests"), (1, "pyproject.toml"), (1, "README.md"), (1, "LICENSE")]
    for i, (lvl, n) in enumerate(tree):
        y = 80 + i * 30
        if n == "rank.py": d.rectangle([56, y - 4, 360, y + 24], fill=(44, 49, 58))
        d.text((76 + lvl * 18, y), n, font=fs, fill=(215, 218, 224) if n == "rank.py" else (160, 166, 178))
    d.rectangle([360, 34, W, 74], fill=(33, 37, 43))
    d.rectangle([360, 34, 560, 74], fill=(30, 33, 39)); d.text((380, 45), "rank.py", font=fs, fill=(220, 223, 228))
    d.text((590, 45), "evidence.py", font=fs, fill=(130, 136, 148)); d.text((740, 45), "test_rank.py", font=fs, fill=(130, 136, 148))
    d.text((376, 80), "openoncology > ranking > rank.py > rank_candidates", font=F(SANS, 15), fill=(120, 126, 138))
    lines = CODE.split("\n"); start = 14; lh = 27; y0 = 106; ed_bottom = H - 28 - 250
    toks = list(lex(CODE, PythonLexer())); # rebuild per line
    linetoks = [[]]
    for tt, v in toks:
        parts = v.split("\n")
        for k, p in enumerate(parts):
            if k: linetoks.append([])
            if p: linetoks[-1].append((tt, p))
    cw = f.getlength("M")
    n = 0
    for li in range(start, len(linetoks)):
        y = y0 + n * lh
        if y > ed_bottom - lh: break
        if li == start + 25: d.rectangle([360, y - 3, W, y + lh - 4], fill=(40, 44, 52))
        d.text((380, y), f"{li + 1:>3}", font=f, fill=(85, 92, 105) if li != start + 25 else (200, 204, 212))
        x = 460
        for tt, v in linetoks[li]:
            d.text((x, y), v, font=f, fill=tcol(tt)); x += cw * len(v)
        if li == start + 25: d.rectangle([x, y, x + 2, y + lh - 6], fill=(82, 139, 255))
        n += 1
    # terminal
    ty = ed_bottom; d.rectangle([360, ty, W, H - 28], fill=(26, 28, 33)); d.line([360, ty, W, ty], fill=(60, 64, 72), width=2)
    d.text((380, ty + 10), "PROBLEMS    OUTPUT    TERMINAL", font=fsb, fill=(150, 156, 168))
    term = [("(oo) rudra@ktm:~/openoncology$ python -m eval.holdout_v3 --config configs/frozen.yaml", (152, 195, 121)),
            ("loaded 215 holdout cases (32 tumour types)", (190, 194, 202)),
            ("Hit@3 = 0.975   MRR = 0.946", (229, 192, 123)),
            ("(oo) rudra@ktm:~/openoncology$ pytest tests/ranking -q", (152, 195, 121)),
            ("........................................                       [100%]", (190, 194, 202)),
            ("(oo) rudra@ktm:~/openoncology$ ", (152, 195, 121))]
    for i, (t, c) in enumerate(term): d.text((380, ty + 44 + i * 30, ), t, font=f, fill=c)
    d.rectangle([380 + f.getlength(term[-1][0]), ty + 44 + 5 * 30, 392 + f.getlength(term[-1][0]), ty + 44 + 5 * 30 + 24], fill=(200, 204, 212))
    d.rectangle([0, H - 28, W, H], fill=(15, 110, 86))
    d.text((14, H - 23), "main*   Python 3.11.9 ('oo': venv)   Ln 40, Col 23   UTF-8   LF   02:14", font=F(SANS, 15), fill=(230, 240, 236))
    im.save(os.path.join(T, "screen.png"))


# ---------------------------------------------------------------- keyboard
U = 18.6; GAP = 2.4
ROWS = [
    ([("esc", 1.5)] + [(f"F{i}", (15 - 2.5) / 12) for i in range(1, 13)] + [("⏻", 1.0)], 0.55),
    ([("~\n`", 1), ("!\n1", 1), ("@\n2", 1), ("#\n3", 1), ("$\n4", 1), ("%\n5", 1), ("^\n6", 1), ("&\n7", 1), ("*\n8", 1), ("(\n9", 1), (")\n0", 1), ("_\n-", 1), ("+\n=", 1), ("delete", 2)], 1),
    ([("tab", 1.5)] + [(c, 1) for c in "QWERTYUIOP"] + [("{\n[", 1), ("}\n]", 1), ("|\n\\", 1.5)], 1),
    ([("caps lock", 1.75)] + [(c, 1) for c in "ASDFGHJKL"] + [(":\n;", 1), ('"\n\'', 1), ("return", 2.25)], 1),
    ([("shift", 2.25)] + [(c, 1) for c in "ZXCVBNM"] + [("<\n,", 1), (">\n.", 1), ("?\n/", 1), ("shift", 2.75)], 1),
    ([("fn", 1), ("ctrl", 1), ("alt", 1), ("super", 1.25), ("", 5.75), ("alt", 1.25), ("◀", 1), ("▲▼", 1), ("▶", 1)], 1),
]


def keyboard():
    keys = []; y = 0
    for row, h in ROWS:
        tot = sum(w for _, w in row); sc = 15 / tot; x = 0
        hh = h * U - GAP
        for lab, w in row:
            ww = w * sc * U - GAP
            if lab == "▲▼":
                keys.append(dict(label="▲", x=x, y=y, w=ww, h=(hh - 1.0) / 2))
                keys.append(dict(label="▼", x=x, y=y + (hh + 1.0) / 2, w=ww, h=(hh - 1.0) / 2))
            elif lab in ("◀", "▶"):
                keys.append(dict(label=lab, x=x, y=y + (hh + 1.0) / 2, w=ww, h=(hh - 1.0) / 2))
            else:
                keys.append(dict(label=lab, x=x, y=y, w=ww, h=hh))
            x += w * sc * U
        y += h * U
    KW, KH = 15 * U - GAP, y - GAP
    TW, TH = 2048, 1024; sx, sy = TW / KW, TH / KH
    im = Image.new("RGB", (TW, TH), (9, 9, 10)); d = ImageDraw.Draw(im)
    for k in keys:
        x0, y0 = k["x"] * sx, k["y"] * sy; w, h = k["w"] * sx, k["h"] * sy
        lab = k["label"]; col = (205, 207, 210)
        # stretch-compensated drawing: draw in a temporary square-ish image then resize
        px = 12  # px per mm in temp
        tmp = Image.new("RGB", (int(k["w"] * px), int(k["h"] * px)), (9, 9, 10)); td = ImageDraw.Draw(tmp)
        if len(lab) == 1 and lab.isalpha():
            fnt = F(SANS, 62); td.text((tmp.width / 2, tmp.height / 2), lab, font=fnt, fill=col, anchor="mm")
        elif "\n" in lab:
            a, b = lab.split("\n"); fnt = F(SANS, 46)
            td.text((tmp.width / 2, tmp.height * 0.30), a, font=fnt, fill=col, anchor="mm")
            td.text((tmp.width / 2, tmp.height * 0.70), b, font=fnt, fill=col, anchor="mm")
        elif lab in ("◀", "▶", "▲", "▼", "⏻"):
            fnt = F("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 40); td.text((tmp.width / 2, tmp.height / 2), lab, font=fnt, fill=col, anchor="mm")
        elif lab:
            fnt = F(SANS, 30 if k["h"] < 12 else 34)
            if k["h"] < 12: td.text((tmp.width / 2, tmp.height / 2), lab, font=fnt, fill=col, anchor="mm")
            else: td.text((16, tmp.height - 16), lab, font=fnt, fill=col, anchor="ld")
        im.paste(tmp.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS), (int(x0), int(y0)))
    im.save(os.path.join(T, "keys.png"))
    json.dump(dict(keys=keys, W=KW, H=KH), open(os.path.join(T, "keys.json"), "w"))


# ---------------------------------------------------------------- noise / smudges
def blur_noise(n, r):
    a = np.random.rand(n, n).astype(np.float32)
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255


def smudges(n, count, region):
    im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = region
    for _ in range(count):
        cx, cy = random.uniform(x0, x1) * n, random.uniform(y0, y1) * n
        rx, ry = random.uniform(0.012, 0.03) * n, random.uniform(0.008, 0.02) * n
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=random.randint(60, 140))
        for _ in range(3):  # little swipe streaks
            ang = random.uniform(0, math.pi); L = random.uniform(0.02, 0.06) * n
            d.line([cx, cy, cx + L * math.cos(ang), cy + L * math.sin(ang)], fill=random.randint(30, 80), width=int(n * 0.006))
    return np.asarray(im.filter(ImageFilter.GaussianBlur(n * 0.006))).astype(np.float32) / 255


def orm(name, base, amp, smud=None, n=1024, metal=1.0):
    r = base + amp * (blur_noise(n, 0.7) - 0.5) * 2 + amp * 0.6 * (blur_noise(n, 6) - 0.5) * 2
    if smud is not None: r = r * (1 - smud) + 0.14 * smud
    r = np.clip(r, 0.03, 1)
    out = np.stack([np.ones_like(r), r, np.full_like(r, metal)], -1)
    Image.fromarray((out * 255).astype(np.uint8)).save(os.path.join(T, name))


def misc():
    orm("alu_base_orm.png", 0.34, 0.05, smudges(1024, 9, (0.15, 0.62, 0.85, 0.95)))  # palm rest = front (v bottom)
    orm("alu_lid_orm.png", 0.34, 0.05, smudges(1024, 3, (0.1, 0.1, 0.9, 0.9)))
    orm("screen_orm.png", 0.05, 0.01, smudges(1024, 6, (0.1, 0.3, 0.9, 0.9)), metal=0.0)
    orm("sticker_orm.png", 0.28, 0.06, None, metal=0.0)
    # speaker grille tile
    g = Image.new("RGB", (512, 512), (178, 180, 183)); d = ImageDraw.Draw(g)
    for j in range(0, 512, 16):
        for i in range(0, 512, 16):
            o = 8 if (j // 16) % 2 else 0
            d.ellipse([i + o + 4, j + 4, i + o + 11, j + 11], fill=(14, 14, 15))
    g.save(os.path.join(T, "grille.png"))


# ---------------------------------------------------------------- stickers
PPM = 11
WHITE = (236, 235, 230)


def rr_poly(w, h, r, seg=6):
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg); pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def circ_poly(r, n=48):
    return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def canvas(w, h):
    return Image.new("RGB", (int(w * PPM), int(h * PPM)), WHITE)


def logo(path, maxw, maxh):
    im = Image.open(path).convert("RGBA"); s = min(maxw * PPM / im.width, maxh * PPM / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)


def paste_c(c, im, dx=0, dy=0):
    c.paste(im, (int(c.width / 2 - im.width / 2 + dx * PPM), int(c.height / 2 - im.height / 2 - dy * PPM)), im)


def contour(path, size, border):
    lg = logo(path, size, size)
    pad = int(border * PPM * 1.6)
    c = Image.new("RGBA", (lg.width + 2 * pad, lg.height + 2 * pad), (0, 0, 0, 0)); c.paste(lg, (pad, pad))
    a = c.split()[3].point(lambda v: 255 if v > 20 else 0).filter(ImageFilter.GaussianBlur(border * PPM * 0.55)).point(lambda v: 255 if v > 18 else 0)
    a = a.filter(ImageFilter.GaussianBlur(3)).point(lambda v: 255 if v > 128 else 0)
    out = Image.new("RGB", c.size, WHITE); out.paste(c, (0, 0), c)
    m = np.asarray(a) > 0; H, W = m.shape; ys, xs = np.nonzero(m); cx, cy = xs.mean(), ys.mean()
    pts = []
    for i in range(96):
        t = 2 * math.pi * i / 96; dx, dy = math.cos(t), -math.sin(t); rr = 0
        for s in np.arange(max(W, H), 0, -1.0):
            x, y = int(cx + dx * s), int(cy + dy * s)
            if 0 <= x < W and 0 <= y < H and m[y, x]: rr = s - 1.5; break
        pts.append(((cx + dx * rr - W / 2) / PPM, -(cy + dy * rr - H / 2) / PPM))
    return out, pts


def stickers():
    S = {}
    # OpenOncology: the real logo (TrackMark bold + Wordmark, dark tone as in the site nav / app icon),
    # rebuilt by make_oo_logo.py from immortal71/OpenOncology web/components/brand/marks.tsx
    w, h = 80, 22; c = canvas(w, h); d = ImageDraw.Draw(c)
    d.rounded_rectangle([2 * PPM, 2 * PPM, (w - 2) * PPM, (h - 2) * PPM], 3.6 * PPM, fill=(27, 22, 38))
    paste_c(c, logo(os.path.join(R, "openoncology_lockup_dark.png"), 66, 10))
    S["openoncology"] = (c, rr_poly(w, h, 5.5))
    # Cornucopia (contour cut)
    S["cornucopia"] = contour(os.path.join(R, "cornucopia.png"), 46, 2.6)
    # PyMC banner on rounded rect
    w, h = 60, 28; c = canvas(w, h); paste_c(c, logo(os.path.join(R, "pymc_banner.png"), 54, 24)); S["pymc"] = (c, rr_poly(w, h, 4))
    # MultiQC pill
    w, h = 72, 20; c = canvas(w, h); paste_c(c, logo(os.path.join(R, "multiqc.png"), 60, 12)); S["multiqc"] = (c, rr_poly(w, h, 9.9, 8))
    # cBioPortal
    w, h = 70, 22; c = canvas(w, h); paste_c(c, logo(os.path.join(R, "cbioportal_2024.png"), 64, 17)); S["cbioportal"] = (c, rr_poly(w, h, 3.5))
    # Python contour cut
    S["python"] = contour(os.path.join(R, "python.png"), 38, 2.6)
    # Himalaya circle
    r = 24; c = canvas(2 * r, 2 * r); d = ImageDraw.Draw(c); C = r * PPM; ri = (r - 1.8) * PPM
    for i in range(int(2 * ri)):
        t = i / (2 * ri); col = tuple(int(a + (b - a) * t) for a, b in zip((14, 24, 58), (64, 92, 150)))
        hw = math.sqrt(max(0, ri ** 2 - (i - ri) ** 2)); d.line([C - hw, C - ri + i, C + hw, C - ri + i], fill=col)
    for _ in range(40):
        x, y = random.uniform(-0.7, 0.7) * ri, random.uniform(-0.8, -0.1) * ri
        if x * x + y * y < ri * ri * 0.8: d.ellipse([C + x - 3, C + y - 3, C + x + 3, C + y + 3], fill=(235, 236, 240))
    mpts = [(-1.2, 0.45), (-0.75, 0.05), (-0.55, 0.18), (-0.25, -0.38), (-0.12, -0.2), (-0.02, -0.52), (0.1, -0.25), (0.3, -0.05), (0.55, -0.3), (1.2, 0.35), (1.2, 1.2), (-1.2, 1.2)]
    d.polygon([(C + x * ri, C + y * ri) for x, y in mpts], fill=(226, 232, 240))
    d.polygon([(C + x * ri, C + (y + 0.25) * ri) for x, y in mpts], fill=(46, 62, 96))
    mask = Image.new("L", c.size, 0); ImageDraw.Draw(mask).ellipse([C - ri, C - ri, C + ri, C + ri], fill=255)
    base = canvas(2 * r, 2 * r); base.paste(c, (0, 0), mask); c = base; d = ImageDraw.Draw(c)
    d.text((C, C + 0.62 * ri), "KATHMANDU", font=F(SANSB, int(4.2 * PPM)), fill=(240, 236, 226), anchor="mm")
    S["himalaya"] = (c, circ_poly(r - 0.15))
    # git push --force
    w, h = 64, 24; c = canvas(w, h); d = ImageDraw.Draw(c)
    d.rounded_rectangle([1.8 * PPM, 1.8 * PPM, (w - 1.8) * PPM, (h - 1.8) * PPM], 3 * PPM, fill=(32, 34, 38))
    d.text((5 * PPM, 9.5 * PPM), "$ git push --force", font=F(MONOB, int(5.0 * PPM)), fill=(120, 220, 140), anchor="lm")
    d.text((5 * PPM, 17 * PPM), "# what could go wrong?", font=F(MONO, int(3.2 * PPM)), fill=(150, 156, 168), anchor="lm")
    S["gitforce"] = (c, rr_poly(w, h, 4))
    # pack into 2048 atlas (shelf)
    A = 2048; atlas = Image.new("RGB", (A, A), WHITE); x = y = 0; sh = 0; meta = {}
    for name, (im, poly) in sorted(S.items(), key=lambda kv: -kv[1][0].height):
        if x + im.width > A: x = 0; y += sh + 8; sh = 0
        assert y + im.height <= A, "atlas overflow"
        atlas.paste(im, (x, y))
        meta[name] = dict(px=[x, y, im.width, im.height], wmm=im.width / PPM, hmm=im.height / PPM, poly=poly)
        x += im.width + 8; sh = max(sh, im.height)
    atlas.save(os.path.join(T, "stickers.png")); json.dump(meta, open(os.path.join(T, "stickers.json"), "w"))


if __name__ == "__main__":
    import subprocess; subprocess.run(["python3", os.path.join(D, "make_oo_logo.py"), "dark"], check=True)
    screen(); keyboard(); misc(); stickers(); print("ok")
