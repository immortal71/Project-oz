# Room shell + stairs: NOTES
Rebuild: `python3 texgen.py && python3 texgen2.py && python build.py` (writes room.blend, room.glb). Previews: render_prev.py (shared renderer, 480x270/24spp per coordinator), render_cut.py (preview_cutaway.png).
Triangles: 17,840 (room shell, floor, slab, window, sashes, curtain, bed, duvet, pillow, backpack, rug, calendar, 2 shelves + books, 8 steps, 3 step props). Budget 30k.
Textures: floor 2048x1820 (col/rgh/nrm), everything else 1024 or smaller (plaster, brick, 2 woods, rug, duvet plaid, weave normal, doc, label, cardboard, calendar, arcade screen 512x640, marquee 512x128).
Layout: layout.json (positions/rotations for all other objects, conventions inside) + empties ph_* in collection layout_placeholders.
Deviation: bookshelf sits in the back-right corner against the BACK wall (x 0.98..1.78), not the right wall; bookshelf 0.8 + dresser 0.8 + bike 1.7 = 3.3 m does not fit a 3.2 m wall. Dresser and bike are on the right wall.
Sashes: obj_room_sash_L / _R, origin on hinge axis; open inward with rot_z -80 / +80 deg.

## Self-critique pass 1 (after first cutaway render)
1. Left and back walls missing: EXACT boolean on the joined, overlapping wall boxes dropped faces. Fixed by building the back wall from 4 boxes around the window opening (no boolean).
2. Camera from front-right showed only the right wall's outside face. Moved to a near-frontal elevated camera like shot 07.
3. Interior too dark. Raised lamp/fill.
## Self-critique pass 2
1. Plaster too bright and white, read as clean CG. Darkened/warmed albedo (0.78,0.71,0.60).
2. Lamp point light blew out the back-left corner. Halved it, wider lens to fit the brick patch at the cut top.
3. Backpack read as pale mint plastic (white sheen on dark fabric). Removed sheen, darker olive-black.

## Still weak (honest)
- Brick patch is a flat plate with a normal map and a smooth, blob-shaped outline; no crumbly plaster edge and no recess. Weakest part.
- Duvet is a procedural sine-wrinkled grid, reads tidy rather than rumpled; no turned-back corner.
- Backpack is three beveled boxes (no straps visible, no zip pulls).
- Stair stringers are plain slabs; stairs don't fade into darkness by material (relies on scene lighting).
- Arcade cabinet is box-built, no classic side silhouette; window has no hinges hardware besides one handle.
- GLB is 26 MB because normal/roughness maps are uncompressed PNG; convert to KTX2/JPG or 512px in the web pipeline.
- No dust/wear on cut faces or skirting; walls have no corner AO beyond lighting.

## Revision 2 (owner feedback: real staircase, no broken wall, posters)
- Brick patch removed entirely (geometry, material). Walls: painted plaster with slight colour mottling (texgen2), roughness variation, normal strength cut 0.6 -> 0.22 (close-ups read as heavy stucco before). Alpha scuff decals above the headboard (obj_room_scuff_bed) and around the light switch (obj_room_scuff_switch). New obj_room_switch_plate (right wall by the stair head, 2 rockers) and obj_room_socket (left wall by the desk, 3-pin + switch). Skirting kept.
- Staircase: 10 steps step_01..step_10 (rise 0.175, going 0.27), each = solid wood tread (40 mm, rounded 20 mm nosing over the riser, foot-traffic wear + grime texture, flipped on alternate steps) + painted closed riser. Two closed wooden stringers, plastered RCC waist slab underneath, plastered side wall on the right, balustrade on the open x=0.10 side (boxed newel at the top, newel at the bottom, 18 square balusters, bevelled sloped handrail at 0.90 m). Lower terrazzo landing at z -1.925 whose texture fades to near-black, so the flight reads as going down to the floor below. Step props re-seated on the new tread heights (steps 1-3).
- Posters (PIL, original art, 1K JPG): neuron plate in a vintage anatomy-chart style (own line art; Wikimedia Gray's plates were blocked by the network) in an oak frame above the bed; "Breslau, 1912 · ...Qg3!!" chess diagram in a black aluminium frame above the dresser, position after 23...Qg3 verified by replaying the PGN with python-chess (FEN 5rk1/pp4pp/4p3/2R3Q1/3n4/6qr/P1P2PPP/5RK1 w, asserted in texgen2.py); dark star map "Look up. Then build." taped on the back wall with the bottom-right corner curled off the wall.
- Deviation: the stars poster is LEFT of the window (x -0.47), not between window and bookshelf: that gap is 0.18 m and the curtain hangs in it.
- GLB 26 MB -> 6.0 MB: normal maps 1K JPG, roughness 512 JPG source (the glTF exporter repacks roughness into PNG metallicRoughness, so that is what dominates now), floor colour 1K.
- Triangles now 21,480 (budget 30k).
Self-critique: (1) first stair render fine as a structure, but plaster in close-up looked like orange-peel stucco -> softened; (2) star poster constellation lines first joined random far stars -> nearest-neighbour chains; (3) neuron art overlapped the title -> shrunk/moved.
Still weak: tread grain repeats (same texture, only mirrored); the right plaster side wall has no skirting/handrail on the wall side; terrazzo chips are oversized; chess poster glass catches a strong highlight; poster curl is subtle at cutaway distance.

## Revision 3 (arcade marquee + pennant hook)
- Arcade cabinet (step_prop_arcade, name unchanged): new lit header strip on top, 0.14 x 0.05 m, reads "STANFORD CODE / IN PLACE 2026" (Press Start 2P, fonts/PressStart2P-Regular.ttf, OFL; cream pixel text with hard shadow on a cardinal-red backlit panel with yellow bulb border). Texture tex/arcade_marquee2.png 1024x366 from texgen3.py, emissive (strength 3.2, nearest filtering), material M_room_arcade_marquee_cip. The old METEOR DODGE strip is kept below it. Test render from 2 m (stairs bottom) reads clearly.
- obj_room_pennant_hook: brass wall bracket (round plate, 2 screws, 4 cm arm, upturned tip with knob) on the back wall at x -1.42, z 1.80 (above desk, left of shelf_A). Child obj_room_pennant_tag (22x33 mm kraft tag on twine loop, hand-lettered "soon", texture pennant_tag.png) and child empty obj_room_pennant_slot at world (-1.42, 1.5525, 1.8265) = top-centre of a future pennant (custom props pennant_max_size_m [0.32,0.12]). Details in layout.json room_items_built_by_room_agent.arcade_marquee / pennant_hook.
- Rebuild adds `python3 texgen3.py` after texgen2.py. room.glb 6.18 MB, 22,292 tris (budget 30k).
- Weak: marquee has no real light spill onto the cabinet (emissive only); hook is tiny at overview distance; tag wording "soon" is a placeholder, change in texgen3.py.
