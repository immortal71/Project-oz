# models2 notes
- bed.glb (1.3 MB, 29k tris): CyberFox upholstered bed. Source was a double (1.98 x 2.25 m, headboard at +X); scaled non-uniformly (x0.867 length, x0.55 width, x0.74 height) to 1.95 x 1.09 body (1.4 m with the duvet overhang) x 1.1 m high, rotated 180 deg so the headboard is at -X (against the left wall), origin bottom-centre. Textures 1024 px WebP; bedding recoloured sage (#c0ccb2), headboard/base oat (#d6ccbc) by luminance-preserving retint. Squeezing the width is a visible compromise (slim side rails); a uniform scale would give a 1.7 m wide double that does not fit.
- wardrobe.glb (256 KB, 6k tris): uniform x0.85 -> 1.06 w x 0.56 d x 1.94 h, front to +Z, warm white body, oak handles (no textures).
- Web copy: files swapped in as platform_bed.glb / wardrobe.glb (same keys in room.js, placement unchanged). main.js: fitWardrobe call commented out (new model has no door_L/door_R nodes and the shelf gear coordinates no longer apply), so door animation and training gear are disabled; openWardrobe stays a no-op. Not adapted, doors are single fused mesh.
- viewer/viewer.js: new bed/wardrobe excluded from applyBake (realtime lit). main.js does not use the bake.
- viewer/index.html did not frame correctly with a scripted camera in headless swiftshader; renders taken from the main site via a renderer.render camera override.
- CREDITS.md updated; LICENSE.txt has title/author/URL.
- Renders: r1.png (Cycles bed), r1_*_cycles.png (bedroom.blend, new models swapped for P_bed/P_wardrobe), r1_*_web.png.
- Round 1 only; no round 2 needed.
- Build scripts: /home/agent/work/m2tools/build.py, render.py. Patch excludes binaries.
