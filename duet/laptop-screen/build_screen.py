"""Build the laptop screen texture.

1. Reads src/scene/room.ts and syntax-colours it.
2. Writes screen.html (layout) next to screen.css (look).
3. Renders screen.html to screen.png at 2048x1280.

Needs: pip install weasyprint pymupdf pillow
Run:   python build_screen.py            (from any folder)
"""
import html
import io
import re
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
W, H = 2048, 1280
SUPERSAMPLE = 2  # render at 2x, then downsample for clean text edges

# ------------------------------------------------------------------ syntax colouring
KW_CONTROL = {"import", "export", "from", "await", "return", "if", "else", "as", "for", "of"}
KW_STORAGE = {"const", "let", "async", "function", "new", "true", "false", "null", "this", "typeof"}
TOKEN = re.compile(
    r"(?P<comment>//.*$)"
    r"|(?P<string>'[^']*')"
    r"|(?P<number>0x[0-9a-fA-F]+|\d+(?:\.\d+)?)"
    r"|(?P<ident>[A-Za-z_$][\w$]*)"
    r"|(?P<space>\s+)"
    r"|(?P<arrow>=>)"
    r"|(?P<punct>.)"
)
BRACKETS_OPEN, BRACKETS_CLOSE = "({[", ")}]"


def colour_line(line, depth):
    """Return (html, new_bracket_depth, minimap_runs)."""
    out, runs = [], []
    tokens = [(m.lastgroup, m.group()) for m in TOKEN.finditer(line)]
    col = 0
    for i, (kind, text) in enumerate(tokens):
        nxt = next((t for k, t in tokens[i + 1:] if k != "space"), "")
        prev = next((t for k, t in reversed(tokens[:i]) if k != "space"), "")
        cls = None
        if kind == "comment":
            cls = "c"
        elif kind == "string":
            cls = "s"
        elif kind == "number":
            cls = "n"
        elif kind == "ident":
            if text in KW_CONTROL:
                cls = "kc"
            elif text in KW_STORAGE:
                cls = "k"
            elif nxt == "(":
                cls = "f"
            elif text[0].isupper():
                cls = "t"
            elif prev == ".":
                cls = "p"
            else:
                cls = "v"
        elif kind == "arrow":
            cls = "k"
        elif kind == "punct" and text in BRACKETS_OPEN:
            cls = f"b{depth % 3}"
            depth += 1
        elif kind == "punct" and text in BRACKETS_CLOSE:
            depth -= 1
            cls = f"b{depth % 3}"
        esc = html.escape(text)
        out.append(f'<span class="{cls}">{esc}</span>' if cls else esc)
        if kind != "space":
            runs.append((col, len(text), cls or "o"))
        col += len(text)
    return "".join(out), depth, runs


# ------------------------------------------------------------------ small inline icons
def svg_uri(body, w=24, h=24, stroke="#8b8680", sw=1.6):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 24 24" '
           f'fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">'
           f"{body}</svg>")
    return "data:image/svg+xml;utf8," + quote(svg)


ICONS = {
    "files": '<path d="M14 3H7a1 1 0 0 0-1 1v13a1 1 0 0 0 1 1h10a1 1 0 0 0 1-1V7z"/><path d="M14 3v4h4"/><path d="M4 7v13a1 1 0 0 0 1 1h9"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15l5.5 5.5"/>',
    "git": '<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="8" r="2"/><path d="M6 7v10"/><path d="M18 10c0 4-6 3.5-11.5 7.5"/>',
    "run": '<path d="M7 4.5v15l12-7.5z"/>',
    "ext": '<rect x="4" y="4" width="7" height="7"/><rect x="4" y="13" width="7" height="7"/><rect x="13" y="13" width="7" height="7"/><rect x="14.5" y="2.5" width="7" height="7" transform="rotate(10 18 6)"/>',
    "account": '<circle cx="12" cy="8.5" r="4"/><path d="M4 21c1.5-4.5 4.5-6.5 8-6.5s6.5 2 8 6.5"/>',
    "gear": '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
    "down": '<path d="M6 9l6 6 6-6"/>',
    "right": '<path d="M9 6l6 6-6 6"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "trash": '<path d="M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13"/>',
    "dots": '<circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/>',
    "close": '<path d="M7 7l10 10M17 7L7 17"/>',
    "branch": '<circle cx="6" cy="5" r="2"/><circle cx="6" cy="19" r="2"/><circle cx="18" cy="7" r="2"/><path d="M6 7v10M18 9c0 4-6 4-11 8"/>',
    "split": '<rect x="3.5" y="4.5" width="17" height="15" rx="1"/><path d="M12 4.5v15"/>',
    "bell": '<path d="M6 16V11a6 6 0 0 1 12 0v5l1.5 2h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>',
    "back": '<path d="M15 6l-6 6 6 6"/>',
    "fwd": '<path d="M9 6l6 6-6 6"/>',
}


def icon(name, size=24, stroke="#8b8680", sw=1.6, cls="ic"):
    return f'<img class="{cls}" src="{svg_uri(ICONS[name], size, size, stroke, sw)}" width="{size}" height="{size}">'


# ------------------------------------------------------------------ explorer tree
# (depth, kind, name, decoration)   kind: d = open folder, D = closed folder, f = file
TREE = [
    (0, "D", ".vscode", ""),
    (0, "D", "node_modules", ""),
    (0, "D", "public", ""),
    (0, "d", "src", "dot"),
    (1, "d", "assets", ""),
    (2, "d", "models", ""),
    (3, "f", "desk.glb", ""),
    (3, "f", "laptop.glb", ""),
    (3, "f", "room.glb", ""),
    (2, "D", "textures", ""),
    (1, "d", "scene", "dot"),
    (2, "f", "camera.ts", ""),
    (2, "f", "lights.ts", "M"),
    (2, "f", "loaders.ts", ""),
    (2, "f", "room.ts", "M"),
    (1, "D", "ui", ""),
    (1, "f", "main.ts", ""),
    (1, "f", "style.css", ""),
    (1, "f", "vite-env.d.ts", ""),
    (0, "f", ".gitignore", ""),
    (0, "f", "index.html", ""),
    (0, "f", "package-lock.json", ""),
    (0, "f", "package.json", ""),
    (0, "f", "README.md", ""),
    (0, "f", "tsconfig.json", ""),
    (0, "f", "vite.config.ts", ""),
]
ACTIVE_FILE = ("scene", "room.ts")


def file_badge(name):
    ext = name.rsplit(".", 1)[-1]
    if name.endswith(".d.ts") or ext == "ts":
        return '<span class="fi ts">TS</span>'
    return {
        "glb": '<span class="fi glb">&#9650;</span>',
        "css": '<span class="fi css">#</span>',
        "json": '<span class="fi json">{}</span>',
        "html": '<span class="fi html">&lt;&gt;</span>',
        "md": '<span class="fi md">M&#8595;</span>',
        "gitignore": '<span class="fi git">&#9670;</span>',
    }.get(ext, '<span class="fi">&#8226;</span>')


def tree_html():
    rows = []
    parent_at = {}
    for depth, kind, name, deco in TREE:
        parent_at[depth] = name
        guides = "".join(f'<span class="guide" style="left:{34 + 22 * g}px"></span>' for g in range(depth))
        pad = 18 + 22 * depth
        if kind in "dD":
            chev = icon("down" if kind == "d" else "right", 20, "#9a958e", 1.8, "chev")
            label = f'{chev}<span class="nm">{name}</span>'
        else:
            label = f'<span class="chev-sp"></span>{file_badge(name)}<span class="nm">{name}</span>'
        classes = ["row"]
        if kind == "f" and (parent_at.get(depth - 1), name) == ACTIVE_FILE:
            classes.append("sel")
        if deco == "M":
            classes.append("mod")
            label += '<span class="deco">M</span>'
        elif deco == "dot":
            classes.append("mod")
            label += '<span class="deco dot">&#9679;</span>'
        if name in ("node_modules",):
            classes.append("ign")
        rows.append(f'<div class="{" ".join(classes)}" style="padding-left:{pad}px">{guides}{label}</div>')
    return "\n".join(rows)


# ------------------------------------------------------------------ terminal
TERMINAL = [
    '<span class="tdim">~/code/room-portfolio</span> <span class="tgit">main</span> <span class="tok">&#10095;</span> npm run dev',
    "",
    '<span class="tdim">&gt; room-portfolio@0.1.0 dev</span>',
    '<span class="tdim">&gt; vite</span>',
    "",
    "",
    '  <span class="tvite">VITE</span> <span class="tvgr">v5.4.11</span>  <span class="tdim">ready in</span> <span class="tb">412</span> <span class="tdim">ms</span>',
    "",
    '  <span class="tvgr">&#10140;</span>  <span class="tb">Local</span>:   <span class="turl">http://localhost:<span class="tb">5173</span>/</span>',
    '  <span class="tvgr">&#10140;</span>  <span class="tdim">Network</span><span class="tdim">: use </span><span class="tb">--host</span><span class="tdim"> to expose</span>',
    '  <span class="tvgr">&#10140;</span>  <span class="tdim">press </span><span class="tb">h + enter</span><span class="tdim"> to show help</span>',
    '<span class="tcur"></span>',
]

# ------------------------------------------------------------------ page
CURSOR_LINE, CURSOR_COL = 27, 58  # 1-based line, 0-based column of the caret
MODIFIED_LINES = range(18, 25)  # git gutter: changed lines (the lights block)
LINE_H = 27
CHAR_W = 10.8  # JetBrains Mono at 18px (0.6 em advance)
EDITOR_TOP = 46 + 50 + 34  # title bar + tabs + breadcrumbs
EDITOR_H = H - EDITOR_TOP - 290 - 36  # minus terminal panel and status bar


def minimap_svg(all_runs):
    colours = {"c": "#6a9955", "s": "#ce9178", "n": "#b5cea8", "kc": "#c586c0", "k": "#569cd6",
               "f": "#dcdcaa", "t": "#4ec9b0", "p": "#9cdcfe", "v": "#9cdcfe", "o": "#a8a49d",
               "b0": "#e0c46c", "b1": "#d08ad0", "b2": "#5aa6e8"}
    rects = []
    for ln, runs in enumerate(all_runs):
        y = 6 + ln * 5
        for col, length, cls in runs:
            x = 8 + col * 1.5
            if x >= 114:
                break
            length = min(length, (114 - x) / 1.5)
            rects.append(f'<rect x="{8 + col * 1.5:.1f}" y="{y}" width="{max(length * 1.5, 1.5):.1f}" '
                         f'height="3" fill="{colours.get(cls, "#a8a49d")}" opacity="0.7"/>')
    vis = 6 + 5 * min(len(all_runs), EDITOR_H // LINE_H)
    rects.insert(0, f'<rect x="0" y="0" width="120" height="{vis + 4}" fill="#ffffff" opacity="0.05"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="{EDITOR_H}" '
           f'viewBox="0 0 120 {EDITOR_H}">{"".join(rects)}</svg>')
    return "data:image/svg+xml;utf8," + quote(svg)


def build_html():
    src = (HERE / "src/scene/room.ts").read_text().rstrip("\n").split("\n")
    depth, code_rows, gutter_rows, all_runs = 0, [], [], []
    for i, line in enumerate(src, start=1):
        colored, depth, runs = colour_line(line, depth)
        all_runs.append(runs)
        cur = i == CURSOR_LINE
        indent = len(line) - len(line.lstrip(" "))
        guides = "".join(f'<span class="ig" style="left:{g * 2 * CHAR_W:.1f}px"></span>'
                         for g in range(indent // 2) if line.strip())
        caret = f'<span class="caret" style="left:{CURSOR_COL * CHAR_W:.1f}px"></span>' if cur else ""
        code_rows.append(f'<div class="ln{" cur" if cur else ""}">{guides}{caret}{colored or "&#8203;"}</div>')
        git = ' gitmod' if i in MODIFIED_LINES else ''
        gutter_rows.append(f'<div class="num{" cur" if cur else ""}{git}">{i}</div>')

    term = "\n".join(f'<div class="tl">{t or "&#8203;"}</div>' for t in TERMINAL)
    tabs = [("room.ts", True, True), ("lights.ts", False, True), ("main.ts", False, False),
            ("vite.config.ts", False, False)]
    tab_html = "".join(
        f'<div class="tab{" act" if a else ""}">{file_badge(n)}<span class="tn{" mod" if m else ""}">{n}</span>'
        f'{icon("close", 18, "#cfcac2" if a else "#6f6b65", 1.8, "tx") if a else ""}'
        f'{"<span class=" + chr(34) + "tdot" + chr(34) + ">&#9679;</span>" if (m and not a) else ""}</div>'
        for n, a, m in tabs)

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>room-portfolio editor screen</title>
<link rel="stylesheet" href="screen.css">
</head>
<body>
<div class="win">

  <div class="titlebar">
    <div class="menu"><span>File</span><span>Edit</span><span>Selection</span><span>View</span><span>Go</span><span>Run</span><span>Terminal</span><span>Help</span></div>
    <div class="navarrows">{icon("back", 20, "#8b8680")}{icon("fwd", 20, "#5d5a55")}</div>
    <div class="cmdcenter">{icon("search", 18, "#8b8680")}<span>room-portfolio</span></div>
    <div class="winctl"><span class="wc">&#8211;</span><span class="wc">&#9633;</span><span class="wc">&#10005;</span></div>
  </div>

  <div class="activity">
    <div class="act-ic on">{icon("files", 34, "#e6e1d9", 1.5)}</div>
    <div class="act-ic">{icon("search", 32, "#7f7a73", 1.6)}</div>
    <div class="act-ic">{icon("git", 32, "#7f7a73", 1.6)}<span class="badge">2</span></div>
    <div class="act-ic">{icon("run", 32, "#7f7a73", 1.6)}</div>
    <div class="act-ic">{icon("ext", 32, "#7f7a73", 1.6)}</div>
    <div class="act-bottom">
      <div class="act-ic">{icon("account", 32, "#7f7a73", 1.6)}</div>
      <div class="act-ic">{icon("gear", 32, "#7f7a73", 1.6)}</div>
    </div>
  </div>

  <div class="sidebar">
    <div class="sb-head"><span>EXPLORER</span>{icon("dots", 22, "#8b8680", 2.2, "sb-dots")}</div>
    <div class="sb-sec">{icon("down", 18, "#cfcac2", 2, "chev")}<b>ROOM-PORTFOLIO</b></div>
    <div class="tree">
{tree_html()}
    </div>
    <div class="sb-fold"><div class="sb-sec">{icon("right", 18, "#cfcac2", 2, "chev")}<b>OUTLINE</b></div>
    <div class="sb-sec">{icon("right", 18, "#cfcac2", 2, "chev")}<b>TIMELINE</b></div></div>
  </div>

  <div class="tabs">{tab_html}<div class="tab-tools">{icon("split", 20, "#8b8680")}{icon("dots", 20, "#8b8680", 2.2)}</div></div>
  <div class="crumbs"><span>src</span><i>&#8250;</i><span>scene</span><i>&#8250;</i>{file_badge("room.ts")}<span>room.ts</span><i>&#8250;</i><span class="cf">&#402;</span><span>createRoom</span></div>

  <div class="editor">
    <div class="gutter">
{chr(10).join(gutter_rows)}
    </div>
    <div class="code">
{chr(10).join(code_rows)}
    </div>
    <img class="minimap" src="{minimap_svg(all_runs)}" width="120" height="{EDITOR_H}">
    <div class="scroll-shadow"></div>
  </div>

  <div class="panel">
    <div class="ptabs">
      <span>PROBLEMS</span><span>OUTPUT</span><span>DEBUG CONSOLE</span><span class="on">TERMINAL</span><span>PORTS <em>1</em></span>
      <div class="ptools"><span class="shell">{icon("run", 16, "#8b8680")} node</span>{icon("plus", 20, "#8b8680")}{icon("split", 20, "#8b8680")}{icon("trash", 20, "#8b8680")}{icon("dots", 20, "#8b8680", 2.2)}</div>
    </div>
    <div class="term">
{term}
    </div>
  </div>

  <div class="status">
    <div class="st-left"><span class="remote">&#8693;</span><span>{icon("branch", 18, "#cfcac2")} main*</span><span>&#8635;</span><span>&#9746; 0 &#9888; 0</span><span>&#9673; 1</span></div>
    <div class="st-right"><span>Ln {CURSOR_LINE}, Col {CURSOR_COL + 1}</span><span>Spaces: 2</span><span>UTF-8</span><span>LF</span><span>{{ }} TypeScript</span><span>&#10003; Prettier</span><span>{icon("bell", 18, "#cfcac2")}</span></div>
  </div>

</div>
</body></html>
"""


def render(html_path, png_path):
    import pymupdf as fitz
    from PIL import Image
    from weasyprint import HTML

    pdf = HTML(filename=str(html_path), base_url=str(HERE)).write_pdf()
    doc = fitz.open(stream=pdf, filetype="pdf")
    page = doc[0]
    zoom = (W * SUPERSAMPLE) / page.rect.width
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
    img = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
    img = img.resize((W, H), Image.LANCZOS)
    img.save(png_path, optimize=True)
    return img.size


if __name__ == "__main__":
    out_html = HERE / "screen.html"
    out_html.write_text(build_html())
    size = render(out_html, HERE / "screen.png")
    print("wrote", out_html.name, "and screen.png", size)
