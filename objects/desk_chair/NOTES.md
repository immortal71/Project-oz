# desk_chair NOTES
- desk.glb: 1,052 tris (top + 4 legs + 4 aprons, joined, 2 materials). chair.glb: 1,624 tris (seat, 2 front legs, 2 raked rear posts, 3 stretchers, bent top rail, 5 tapered spindles, 1 material). Both well under 15k.
- Origins at bottom-centre, z=0 floor; desk top at 0.75 m, 30 mm thick, 4 mm 3-segment bevel; seat top at 0.45 m (dished 6 mm). Chair GLB exported at origin facing -Y; only the preview poses it pulled out and turned 172 deg.
- Textures (packed in GLB): T_desk_top_col/rough 1024x512 (planar UV, maps the 1.2x0.6 top exactly), T_desk_wood_* and T_chair_wood_* 1024x1024 (cube-projected UVs).
- Grain: wave (sin) bands distorted by fractal noise, 3 glued-up boards with different ring frequency/offset/tone, streaky pore noise. Done in numpy rather than Blender Wave/Noise nodes because procedural nodes do not survive GLB export.
- Desk top wear (in the texture): two paler, rougher forearm-wear patches near the front edge, two partial mug rings back right, 26 fine scratches, faint dust towards the back edge.

## Self-critique
Pass 1 (first texture + render): (1) grain looked like zebra stripes, too regular; (2) whole set pale, pinkish, washed out; (3) chair/leg grain too wavy and cartoonish on narrow parts.
Fixes: board-based grain with thin late-wood lines and tone variation per board; albedo darkened ~45% (light 0.26/0.13/0.055, dark 0.085/0.038/0.015 linear); 3x finer, straighter grain for legs/chair; cylinders 12 -> 16 sides.
Pass 2: grain now reads as wood and chair grain runs roughly lengthwise; still pale under the shared preview rig (its floor at albedo 0.16 also renders near white, so the rig is bright), in the room lighting it should read as warm mid-brown.

## Still weak (honest)
- Forearm wear, rings and scratches are subtle and barely visible at 480x270; need a close-up in the room to judge.
- Cube-projected UVs on legs/chair: grain direction is not guaranteed to run along every part; some faces show cross-grain.
- Chair is simple: top rail is a bent flat board, no seat-to-leg joinery detail, no edge wear on chair; seat is a box with a slight dish, not carved.
- No varnish clear-coat layer (roughness map only), no normal map, so grain has no tactile relief at grazing angles.
- Previews rendered at 480x270, 24 samples (shared-CPU limit), so they are noisy.
