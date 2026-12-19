# Materials expert notes
Files: materials.patch (web/src/daylight.js only), assets/ (new binary textures -> web/public/tex/, 0.65 MB total), gen_textures.py (regenerates them), r1.png, r2.png (final).
Changes: oak floor = procedural chevron albedo/normal/roughness (0.1 m boards, paler honey oak, desaturated, per-plank tone, satin roughness ~0.6); plaster = mottling/trowel albedo map via planar world UVs (2 m tile); rug = oatmeal pile with border, ~0.6x old brightness, pile normal; bed linen weave albedo+normal; wardrobe/bookshelf/desk wood tint family pulled less orange, roughness 0.68-0.72. Lightmaps untouched (materials cloned by bake.js keep maps).
Caveat: baked materials drop realtime diffuse, so normal maps only affect specular; visible detail comes from albedo. Rug fringe not done (needs geometry). Wardrobe still slightly red.
Render: viewer via `vite -c vite.viewer.config.js`; use shot size 1080x675 (memory limit).
