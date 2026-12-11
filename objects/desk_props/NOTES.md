# Desk props notes
Run: `python textures.py && python build.py render <items> [group]`

Triangles: rubiks_cube 5644 (26 cubies + 54 stickers), specimen_jar 4320 (glass, water, worm, label), coffee_mug 2320, sticky_notes 1608, pen_cup 1036.
Textures: 1024 max (cube scuff roughness 1K, body rough 512, worm albedo 1024x640, glass smudge rough 1024x512, label 640x256, notes 1K each, pen-cup wood 1024x512, mug inner 1024x512, mug outer/glaze 512, coffee 512). All image-based so they export to GLB.

Cube: cubie_x_y_z uses three.js axes (x=R red, y=U white, z=F green). Each cubie's origin is the cube centre (location (0,0,0.0285) under obj_rubikscube_root which sits at the desk). scramble.json documents moves, axes, layer rule and angles; build.py apply_moves() is the reference implementation (preview_scrambled.png).

## Self-critique pass 1 (after first renders)
1. Jar: the worm sat too low (cut off at the frame bottom of the detail shot) and the tape label sat between camera and worm. Fixed: worm raised to mid-water (z 52 mm), label moved 50 deg around the jar.
2. Cube: AgX view transform washes the yellow/white stickers towards cream; the colours are right in the GLB (sRGB values), left as is for consistency with the shared renderer.
3. Pipeline: python refs to collections went stale after glTF import/export (Blender 5 ops); now re-fetched by name.

## Pass 2
Jar re-rendered: worm now mid-frame and the Y fork reads. Group shot: notes were cut off by the frame and the jar crowded the cube; re-laid out. Mug: coffee sits at 2/3 height (63 mm) but the shared 3/4 camera is too low to see into the mug, so it looks empty in previews; geometry verified in the GLB. Hard deadline (03:37, 2 cores for 12 agents) meant 480x270/24spp and no further passes.

## Still weak (honest)
- Planarian is small in the detail render; two-headedness reads only at close range. Needs a dedicated close-up camera.
- Cube sticker colours look desaturated under AgX; scuffs are roughness-only (no normal map).
- Mug, notes and pen cup got only one render, no critique iteration.
- Group preview desk plane shows no wood grain (UVs on the temp plane); mug glaze speckle is a bit strong.

## Envelope (envelope.glb, added Dec 2026)
Sealed cream C5 envelope (229 x 162 mm, 0.28 mm paper, 4,572 tris, textures 1024x724 body + 512x256 flap + 512 rough). Rebuild only this item: `DP_ARGS="envonly render" python build.py` (textures.py regenerates the textures; a plain run rebuilds everything incl. the envelope).
Hierarchy (glTF): obj_envelope_body (root, origin bottom-centre of the footprint, paper min z = 0) > obj_envelope_flap (origin = pivot ON the fold, local (0, +0.081, ~0.5 mm) in body space, hinge axis = local X) > obj_envelope_seal (red wax, child of the flap so it travels). Open: rotate the flap about its X axis, about -140 deg (negative = up and away from the viewer at layout rot 0; preview_open.png shows -140). Flap-side up; printed round postmark "FALL 2027" ("POST" on top) bottom-right on the body, below the flap edge. No school name anywhere.
Paper is slightly bent (cupped across the width, saddle twist, one lifted corner), flap tip lifts ~3 mm. Layout entry "envelope" in room/layout.json: pos (-0.45, 1.30, 0.75), rot_z 86, in the gap between mug and jar at the right end of the desk.
Self-critique: (1) first render seal read pale pink (wax too light + glossy) -> darker base, rougher, less coat, still looks slightly washed under the AgX preview light; (2) paper first near white -> cream albedo 0.70/0.62/0.46; (3) postmark first faint grey, ink strengthened and dropout reduced.
Weak: wax seal has a plain concentric emboss (no monogram, deliberately), no address text on the front (front face is plain paper, only seen if flipped), paper edge translucency not modelled.
