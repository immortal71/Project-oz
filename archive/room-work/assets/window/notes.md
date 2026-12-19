# Window, glazing, curtain, outside view (role: window)
## Delivered
- window_assembly.glb (1,460 tris): matte black aluminium frame 45 mm face, fixed lite + closed casement sash (38 mm stiles, black gaskets, glazing beads), double glazing (2x4 mm sheets, 12 mm visible spacer), black lever handle, honed limestone-look sill (projects 5 cm into the room, 3 mm bevel). Frame is set 8 cm back in the 15 cm wall = real reveal.
- window_curtain.glb (27.8k tris): sheer linen panel, arc-length-conserving fold mesh (about 1.9x fullness, folds converge and deepen at the tieback, soft at the hem), heading tape + hem bands as a second more opaque material, black 25 mm rod, 9 rings, 3 brackets, ball finials, double-wrap rope tieback and tail to a black wall hook at z=1.10.
- window_outside_view.glb (386 tris): backdrop cylinder R 7 m, +-38 deg, 2048x1024 emissive texture, sky skirt, ground disc at z=-1.5 (so the 35 deg hero camera sees terrain not void). Texture is procedural (src/backdrop.py): sky gradient + clouds, three layered Himalayan-ish ridges with snow and atmospheric haze, forested hills, terraces, a hill town with flat/pitched roofs, water tanks, prayer flags, foreground canopy.
- window_lightpane.glb: emissive quad in the opening for a light shaft / haze cone.
- placement.json: single shared origin (0.3, 0, -1.6); lists the room.glb meshes to hide.
- Renders (Cycles, AgX): render_close.png, render_hero_zoom.png (hero camera angle, zoomed on the window), render_hero.png (full hero, if present).
- src/: scripts that regenerate everything (python build_window.py --export).
## Weak / honest
- The outside view is a stylised illustration, not photographic. It reads fine at window size but is not GTA-grade; a real HDRI/photo plate (blocked here) would beat it. Foreground canopy is flat-looking circles; mountains are soft/hazy and a little cloud-like.
- Curtain: folds are a single-valued procedural surface (not a cloth sim), so the tieback bundle reads as a twisted column rather than a true bunched tube; no fold self-collision. 27.8k tris is heavy for web (decimate or lower NS/NZ in build_window.py to about 12k).
- Glass reflection is subtle (Cycles glass; exported GLB uses alpha 0.14 plus env reflection, needs an envMap in three.js to look like glass).
- No volumetric shaft is rendered; the lightpane is only provided. Sun colour/strength in my renders is a test rig, not the lighting director's.
- Could not verify: three.js appearance (alpha sorting of sheer vs glass vs lightpane), rod finial vs bookshelf clearance in the web layout (7 cm margin by numbers only).

## IMPORTANT integration requirement (found in the hero render)
window_outside_view.glb must NOT be visible from outside the room: from the 35 deg cutaway camera the backdrop cylinder and ground disc show around and above the walls (first hero render proved it). It must render only through the glazing. In three.js use a stencil portal: (1) draw a colour-write-off mask mesh with the lightpane/opening quad (stencilWrite, stencilRef 1, stencilZPass Replace, depthTest true, renderOrder 1) after the opaque scene; (2) draw the backdrop + ground with stencilFunc Equal ref 1, depthTest false, renderOrder 2; (3) glass, sheer curtain, lightpane after (renderOrder 3+). My Cycles renders emulate it by showing the backdrop only to transmission rays (render.py). renders: render_hero.png shows the correct result.
Also: glass/backdrop/ground castShadow=false so the sun reaches the floor.
Final renders were 24-48 spp + OIDN, so they are slightly soft; hero is small by nature (window about 150 px wide at 1440x900).
