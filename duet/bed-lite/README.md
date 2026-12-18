# Bed, web version

`bed.glb` here is the same bed as `duet/bed/bed.glb`, made small enough for the site. At room distance the two render the same (mean pixel difference under 1 of 255 in the 3/4 view below).

![Before and after at room distance](compare_room.png)

| Duvet fold up close | Linen weave at 30 cm |
|---|---|
| ![detail](compare_detail.png) | ![fabric](compare_fabric.png) |

Left is the original, right is this file, same lights and camera (`src/render_compare.py`, Cycles, 48 samples).

## Numbers
| | Before (`duet/bed`) | After (`duet/bed-lite`) |
|---|---|---|
| File size | 20.5 MB | 2.80 MB |
| Triangles | 36,756 | 36,690 |
| Materials | 5 | 4 |
| Textures | 15 (PNG and JPG, linen 2048, rest 1024) | 12 WebP (linen normal 2048, rest 1024) |
| Geometry | float32 | meshopt, quantized |

| Part | Before tris | After tris |
|---|---|---|
| obj_bed_frame | 2,056 | 2,008 |
| obj_bed_mattress | 300 | 282 |
| obj_bed_duvet | 20,768 | 20,768 |
| obj_bed_pillow_left | 2,700 | 2,700 |
| obj_bed_pillow_right | 2,700 | 2,700 |
| obj_bed_throw | 8,232 | 8,232 |

## What changed
- **Hidden faces removed:** downward-facing faces under 0.3 m on the frame and mattress (rail, leg and mattress bottoms). Only 66 triangles, because the original was already lean there. The fabric meshes are untouched, so every fold is the same.
- **Materials merged:** the fitted sheet and the pillows used identical cotton materials, now one material and one texture set.
- **Textures:** all converted to WebP. Base colour and roughness at 1024 (quality 82), oak, cotton and waffle normals at 1024 (quality 90). The linen normal stays at 2048 (quality 74), because at 1024 the duvet weave faded out in the 30 cm close-up. Base colour did not need 2048.
- **Geometry:** reordered for the vertex cache, positions quantized to 14 bits and normals to 10 bits, then meshopt compressed. UVs stay float because the weave tiles past the 0 to 1 range.
- Names, orientation, bounds, double-sided fabrics and sheen are unchanged: GLB, metres, Y up, foot of the bed faces +Z, origin bottom-centre.

## Loading it in three.js
The file needs `EXT_meshopt_compression` and `EXT_texture_webp`.
- Geometry: `MeshoptDecoder` (`three/examples/jsm/libs/meshopt_decoder.module.js`) with `loader.setMeshoptDecoder(MeshoptDecoder)`. `web/src/main.js` and `web/viewer/viewer.js` already do this.
- Textures: WebP is decoded by the browser, so no `KTX2Loader` is needed.
- No `DRACOLoader` is needed.

## Weak points
- At 30 cm the duvet base colour reads a touch lighter and flatter than the original, from the 1024 base colour and lossy WebP. Not visible at room distance.
- Textures are WebP, not KTX2, so they use full GPU memory (about 5.6 MB each at 1024). KTX2 would cut VRAM but needs the `toktx` tool and `KTX2Loader`.
- The mattress is still a full box; its bottom is gone but the slats under it are kept, so a low camera still sees the slats between the rails.

## Rebuild
```
cd tools-folder   # any folder with @gltf-transform/core, extensions and functions (v4), meshoptimizer and sharp installed
node duet/bed-lite/src/compress.mjs duet/bed/bed.glb duet/bed-lite/bed.glb
node duet/bed-lite/src/decode.mjs duet/bed-lite/bed.glb /tmp/bed_render.glb   # Blender cannot read meshopt
python duet/bed-lite/src/render_compare.py 48 960 540 preview,preview_detail,preview_fabric /tmp/bed_render.glb out/
```
Licence: [LICENSE.txt](LICENSE.txt).
