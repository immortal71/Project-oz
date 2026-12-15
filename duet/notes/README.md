# Handwritten notes and sticky notes

Paper textures for the desk and wall of the room: four handwritten pages and a
tileable paper-grain normal map. Flat textures for planes or decals, so there are
no meshes and no triangle counts.

![preview](preview.png)

## Files

| File | Size | What it is |
|---|---|---|
| `notes_a_bigo_cheatsheet.png` | 1024 x 1024 RGBA | Lined A5 page (148 x 210 mm), blue ballpoint: "Big-O cheat sheet", complexity list, one crossed-out line with the correction, a merge sort split/merge diagram with arrows |
| `notes_b_training_plan_pencil.png` | 1024 x 1024 RGBA | Dot-grid A5 page in pencil: weekly running and boxing plan, tick boxes, circled goal, faint erased mark |
| `notes_c_sticky_notes.png` | 1024 x 1024 RGBA | Three 76 mm sticky notes (yellow, sage, pink), short to-do lists in black marker |
| `notes_d_room_sketch_graph_paper.png` | 1024 x 1024 RGBA | Graph paper (5 mm grid) torn along the top and left edges, fineliner floor plan of the room with bed, desk, chair, shelf, window, door swing and dimensions |
| `paper_grain_normal.png` | 1024 x 1024 RGB | Tileable paper-grain normal map |
| `preview.png` | 1536 x 1024 | All five on a wood-tone backdrop, for review only |
| `generate_notes.py` | | The script that makes every image above |
| `FONTS.md`, `LICENSE.txt` | | Fonts and licences |

## How to use them

- Alpha is 0 outside the paper. The colour of clear pixels is filled with the
  nearby paper colour, so mipmaps don't draw a dark fringe. In three.js use
  `transparent: true` or, cheaper, `alphaTest: 0.5`.
- Pages (a), (b) and (d) sit upright and centred, so the paper fills the middle
  of the texture. For a plane that matches the paper exactly, set the plane to
  the paper's aspect and crop the UVs (fractions of the image, measured from the
  top-left corner; flip v for three.js, where v = 0 is the bottom):
  - (a) and (b): A5, paper spans x 0.162 to 0.836, y 0.021 to 0.978 (0.148 x 0.210 m in the room).
  - (d): x 0.068 to 0.938 (tear on the left), y 0.050 to 0.958 (tear on the top), about 0.18 x 0.19 m.
- (c) holds three notes, each slightly turned. Crop UVs per note (pixels, top-left origin):
  yellow about x 30 to 460, y 35 to 465; sage about x 530 to 950, y 45 to 465;
  pink about x 280 to 690, y 540 to 950. Each note is 0.076 m square.
- The colour maps are sRGB. Set `texture.colorSpace = THREE.SRGBColorSpace`.
- `paper_grain_normal.png` is linear data, OpenGL / three.js convention (green = +Y).
  It tiles, so set `wrapS = wrapT = RepeatWrapping`. Repeat about 3 times across an
  A5 page, `normalScale` around 0.3 to 0.6. It works on all four notes.
- Suggested roughness: 0.85 to 0.9 for the paper, a little lower (0.6) only if you
  ever add a separate ink roughness for the ballpoint.

## How the hand look is made

Each letter is drawn on its own with a small random turn, a small up/down bob,
a size change of a few percent and its own ink strength. Lines, boxes, arrows
and circles are resampled and wobbled, with width and ink that vary along the
stroke and tapered ends. Ballpoint fades with slow "pressure" noise; pencil also
skips the paper's grain valleys; marker is near-solid. Paper has procedural
grain, fibres and slightly darker edges. Everything is drawn at 2048 px and
scaled to 1024 for clean edges.

The notes hold no real names, emails or personal details.

## Rebuild

```
pip install pillow numpy
# download the fonts as described in FONTS.md, then
python generate_notes.py path/to/fonts .
```

Seeds are fixed, so the output is the same each run.
