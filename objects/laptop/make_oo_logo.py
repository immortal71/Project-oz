"""Rebuild the real OpenOncology logo (TrackMark 'bold' + Wordmark) as a PNG, following
immortal71/OpenOncology web/components/brand/marks.tsx and web/components/ui/logo-animated.tsx exactly:
- mark: 32x32 viewBox, three pill rects, the tall 'spike' in the accent colour
- wordmark: IBM Plex Sans 600, letter-spacing -0.03em, the 'l' of Oncology replaced by an accent bar
  (0.1em wide, 0.96em tall, radius 0.05em, margins 0.04em / 0.05em, bottom on the baseline)
- lockup: mark 22px + gap 8px + wordmark 16px (so mark = 1.375em, gap = 0.5em), flex items-center
Tone 'dark' (site nav default, app icon): ink #EDEBE4, accent #A99CF0. Run with system python3."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

D = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(D, "fonts", "IBMPlexSans-600.ttf")
TONES = {"dark": ("#EDEBE4", "#A99CF0"), "light": ("#1B1626", "#3D2C8D")}
BOLD = [(2, 13.5, 13, 5, False), (17.5, 5, 5, 22, True), (25, 13.5, 5, 5, False)]


def hexc(h):
    h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def lockup(S=400, tone="dark"):
    ink, acc = (hexc(c) for c in TONES[tone])
    f = ImageFont.truetype(FONT, S)
    asc, desc = f.getmetrics()  # px at size S
    ls = -0.03 * S
    markpx = 1.375 * S; gap = 0.5 * S
    # wordmark horizontal layout
    runs = []; x = 0.0
    for seg in ("OpenOnco",):
        for i, ch in enumerate(seg):
            runs.append((x + f.getlength(seg[:i]) + i * ls, ch))
        x += f.getlength(seg) + len(seg) * ls
    x += 0.04 * S; bar = (x, 0.1 * S); x += 0.1 * S + 0.05 * S
    for i, ch in enumerate("ogy"):
        runs.append((x + f.getlength("ogy"[:i]) + i * ls, ch))
    x += f.getlength("ogy") + 3 * ls
    wordw = x
    # line box (line-height 1): baseline from top of line box
    base_in_line = (S - (asc + desc)) / 2 + asc
    pad = int(0.1 * S)
    W = int(markpx + gap + wordw + 2 * pad); H = int(max(markpx, S * 1.1) + 2 * pad)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cy = H / 2
    # mark (centered vertically)
    u = markpx / 32; mx0, my0 = pad, cy - markpx / 2
    for rx, ry, rw, rh, spike in BOLD:
        r = min(rw, rh) / 2 * u
        d.rounded_rectangle([mx0 + rx * u, my0 + ry * u, mx0 + (rx + rw) * u, my0 + (ry + rh) * u], r, fill=acc if spike else ink)
    # wordmark
    wx0 = pad + markpx + gap; top = cy - S / 2; baseline = top + base_in_line
    for xx, ch in runs:
        d.text((wx0 + xx, baseline), ch, font=f, fill=ink, anchor="ls")
    bx, bw = bar
    d.rounded_rectangle([wx0 + bx, baseline - 0.96 * S, wx0 + bx + bw, baseline], 0.05 * S, fill=acc)
    return im.crop(im.getbbox())


if __name__ == "__main__":
    tone = sys.argv[1] if len(sys.argv) > 1 else "dark"
    out = os.path.join(D, "raster", f"openoncology_lockup_{tone}.png")
    lockup(400, tone).save(out); print(out)
