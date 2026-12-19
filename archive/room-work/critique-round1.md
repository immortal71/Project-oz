# Critique round 1 (round3.png)

Ranked by impact.

**1. Cutaway/diorama geometry (worst).** Walls are paper-thin white slabs. The left wall has a bare cut edge and a floating wooden plinth under the bed. The foreground stair-style newel post and rail slice through the frame. The right wall is a sliver. Floor has no slab thickness, so it reads as a broken CAD export, not a staged set. Fix: give floor and walls real thickness (0.15-0.25 m box), a consistent skirting/cut-edge colour, one clean floor slab with a darker base plinth, and delete the stray railing and the bed's separate platform.

**2. Camera and framing.** High, close, wide-FOV three-quarter view: strong perspective distortion, bed and railing balloon in the foreground, wardrobe leans, and the crop cuts the bed, wardrobe and bike. Nothing sits in a deliberate composition. Fix: FOV 25-35 with the camera pulled back (isometric-ish, ~35 degree elevation, 45 degree azimuth), and fit the whole room with ~8% margin. Keep a 16:10 crop but centre the desk/window as focal point.

**3. Lighting and shadows.** Flat, overall-lit; only a faint sun patch on the floor. No contact shadows or AO, so every object floats (bag, bike, telescope, bed). Walls are evenly bright. Fix: one warm directional sun through the window with PCFSoft shadows (radius 4-6, mapSize 4096, normalBias 0.02), add GTAOPass or baked AO planes under furniture, drop ambient to ~0.3, and add a gentle hemisphere light. Let the sunlit patch clip.

**4. Materials and palette.** Mint wall plus beige herringbone plus dark brown plus navy is muddy and unrelated. Herringbone is high-contrast and large-scale, so it fights every object. Wardrobe is a black monolith; the bed greys are dead. Fix: restrict to 3 colours (warm off-white walls, one wood tone, one accent such as navy or sage). Lower floor texture contrast, scale texture up, add roughness variation. Lighten the wardrobe to the same wood family.

**5. Model quality and style consistency.** Style is mixed: stylised bed and pillows, semi-realistic bookshelf, a rigid CG human, a plain tube telescope. The human is the uncanny anchor: stiff, back-turned, mismatched lighting. Fix: swap in a matte, stylised seated figure (clay look per spec), or drop it. Replace the wardrobe and bike with simpler, rounded GLBs matching the bed.

**6. Scale and proportion.** Telescope is oversized and blocks the window; the window is small relative to the wall; the bookshelf is almost wardrobe-tall; the desk is tiny against the bed. Fix: scale telescope 0.7x and move it aside, enlarge the window ~1.4x, shorten the shelf.

**7. Clutter vs staging.** Whiteboard maths, poster, calendar, frame, two pipe shelves, chess, lamp, bag, bike: busy, with little breathing room, and the lit floor is empty. Fix: cut to 5-6 hero props, group them, put a rug under the bed corner, and keep the floor in front clear.

**8. Detail polish.** A wall socket sits on the left wall, the translucent window light shaft reads as a glitch, and the curtain is a flat sheet. Fix: remove the shaft plane (or use a soft additive volume), delete the socket, and add a gentle curtain fold.

## Top 5 changes
1. Rebuild walls/floor as thick slabs with a clean cutaway, and remove the foreground railing and the odd plinth.
2. Narrow the FOV to ~30 and reframe: farther camera, whole room visible, window/desk as focal point.
3. Single soft sun with shadows plus AO/contact shadows under every prop.
4. Cut the palette to 3 colours, with low-contrast, larger-scale floor texture and a lighter wardrobe.
5. Unify the models: replace the human, wardrobe and bike with a matching stylised set, rescale the telescope and window, and cut the clutter.
