# Bed: modern double with real bedding

A low oak platform bed with lived-in but tidy bedding, built to replace
`objects/platform_bed` (which reads as cartoonish).

![Bed under a warm bedside lamp](preview.png)

| Close-up of the turned-down fold | Linen weave at 30 cm |
|---|---|
| ![detail](preview_detail.png) | ![fabric](preview_fabric.png) |

Front view: [preview_front.png](preview_front.png)

## What it is
- **Frame:** warm oak low platform, 1.48 x 2.06 m outer, rails 10 to 31 cm off the floor on recessed legs so it looks like it floats, 13 slats, two-board headboard 95 cm high. 2 to 4 mm bevels on every edge.
- **Mattress:** 1.40 x 2.00 x 0.20 m double, white cotton fitted sheet, top at 0.45 m (matches `layout.json`).
- **Duvet:** oat washed linen, cloth-simulated (drapes over the sides and foot, buckles at the corners), turned down at the head with a soft rolled edge, 3 cm hem.
- **Pillows:** two white cotton pillows (66 x 46 cm), inflated with a pressure cloth sim, leaning on the headboard at slightly different angles.
- **Throw:** sage waffle-weave throw draped across the foot and off the right side.

## Numbers
| Part | Triangles |
|---|---|
| obj_bed_frame | 2,056 |
| obj_bed_mattress | 300 |
| obj_bed_duvet | 20,768 |
| obj_bed_pillow_left | 2,700 |
| obj_bed_pillow_right | 2,700 |
| obj_bed_throw | 8,232 |
| **Total** | **36,756** |

- `bed.glb`: 20.5 MB, textures embedded (no LFS needed).
- Textures: linen 2048 px (hero), cotton, waffle and oak 1024 px. Each has base colour (JPG), normal (PNG) and roughness (in G). Weave is in every fabric normal map: linen about 1.2 mm per thread with slubs, cotton percale finer, waffle 1.2 cm cells.
- Materials use glTF sheen (`KHR_materials_sheen`) on the fabrics and are double-sided so the turned-down duvet shows its underside.

## Orientation
GLB, metres, Y up, front (foot of the bed) faces +Z, origin at the bottom-centre of the frame.
Bounds: x -0.83 to 0.85 (the throw hangs off +x), y 0 to 0.97, z -1.08 (back of headboard) to 1.13 (duvet overhang at the foot). All nodes have identity transforms.

## Rebuild
Needs Python 3.11 with the `bpy` wheel (Blender 5.0.1), numpy and Pillow.
```
python src/textures.py   # writes tex/ (seeded, so it is repeatable)
python src/build.py      # cloth sims, writes bed.glb, bed.blend, stats.txt (about 2 min)
python src/render.py 160 960 540   # previews under a warm bedside lamp
```
`tex/` is not committed (the GLB already embeds it); run `src/textures.py` before opening `bed.blend`.

## Weak points (honest)
- The weave is procedural, so up close it is more regular than a photo-scanned linen.
- The pillows have no piping or seam detail.
- The duvet has no inner baffles, so it is a touch flatter than a thick down duvet.

Options considered: [candidates.md](candidates.md). Licence: [LICENSE.txt](LICENSE.txt).
