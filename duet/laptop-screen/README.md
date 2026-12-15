# Laptop screen texture

![screen preview](screen.png)

`screen.png` is the image for the laptop's display: a warm dark code editor showing a real three.js file, with a terminal running the Vite dev server.

- **Size:** 2048 x 1280 PNG, sRGB, about 0.6 MB. Same 16:10 shape as the current `objects/laptop` screen texture (1920 x 1200), so it drops onto the existing screen UVs without stretching.
- **Use:** emissive map on the laptop screen material (the current laptop build runs the screen at emission 1.3 under AgX). Set `colorSpace = THREE.SRGBColorSpace` when loading it in three.js.
- **Triangles:** none, it is a texture only.

## What is on screen

- Editor tab `src/scene/room.ts`, lines 1 to 30 visible: renderer setup, scene, a seated-eye-height `PerspectiveCamera`, a warm `SpotLight` desk lamp, a cool `DirectionalLight` window fill, a `HemisphereLight`, and `GLTFLoader` loading `/assets/models/room.glb`.
- The full file is in `src/scene/room.ts`. It passes `tsc --strict` against three r170 types, so anyone who zooms in sees code that actually works.
- Explorer tree with `src/`, `src/assets/models/`, `src/scene/`, git "modified" marks on `room.ts` and `lights.ts`, line numbers, git change bar, minimap, caret on line 27.
- Terminal: `npm run dev` and Vite's `ready in 412 ms` message with `http://localhost:5173/`.
- No real names, emails, usernames or tokens. The project is called `room-portfolio` on screen; the prompt shows only `~/code/room-portfolio main`.
- Colours are a warm charcoal (`#1f1d1a` editor, `#161512` chrome), not pure black, with a muted navy focus colour to sit with the room palette.

## Files

| File | What it is |
| --- | --- |
| `screen.png` | The texture (2048 x 1280). |
| `screen.html` | The page the PNG is rendered from (generated). |
| `screen.css` | All layout and colours. Edit this to restyle. |
| `build_screen.py` | Syntax-colours `src/scene/room.ts`, writes `screen.html`, renders `screen.png`. |
| `src/scene/room.ts` | The code shown on screen, complete. |
| `fonts/` | JetBrains Mono (code) and Inter (interface), both SIL OFL 1.1, with their licence texts. |

## Rebuild

```
pip install weasyprint pymupdf pillow
python build_screen.py
```

It renders at 2x and downsamples to 2048 x 1280 for clean text edges. To show different code, edit `src/scene/room.ts`; to move the caret or the git change bar, change `CURSOR_LINE`, `CURSOR_COL` and `MODIFIED_LINES` at the top of `build_screen.py`.

The look is a generic dark code editor. It has no product logo or brand name on it.
