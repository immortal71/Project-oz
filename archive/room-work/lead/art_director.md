# Art Director verdict: merged2/all1.png

## 1. Score: 4/10 (render3 Cycles: 5, merged1: 3.5)
A lit SketchUp model, not AAA/archviz:
- **Diorama look.** Thin white card walls, no floor slab, grey void, and the stair newel and boxes poke in from the bottom edge.
- **Fake lighting.** The sun patch sits inside a dark translucent rectangle (reads as a decal), and the chair rug is a second dark box. No window glow or sky fill, no value falloff on the walls.
- **Wrong focal point.** The white telescope and wardrobe out-shine the person at the desk.
- **Vintage, which the brief forbids.** Brown casement window, leather-bound book wall, pipe shelf, brass banker lamp, spindle chair, gilt frame. A 1970s study.
- **Dead props.** Slab duvet, squeezed bed, herringbone at 2x real scale, nothing lived-in.

## 2. Top 10 problems (ranked)
1. **Framing/shell.** Use 0.2 m walls with a dark charcoal cut cap, a 0.25 m floor slab and a soft shadow-catcher plinth. Drop the stairwell from the hero. *Owner: shell/cutaway artist.*
2. **Value structure.** Walls -15%. Sun-lit floor and desk in the top 10% of values. Wardrobe and telescope at mid value. *Owner: lighting lead + grading.*
3. **Sun patch / light shaft.** Kill the dark rectangle. Crisp mullion shadows, a faint volumetric shaft, sky fill with ceiling bounce. *Owner: light-shaft artist.*
4. **Focal hierarchy.** The desk is the hero: warm lamp pool, monitor glow, rim on the figure. Telescope 0.75x, beside the window. *Owner: set dresser.*
5. **Vintage purge.** Slim aluminium window, oak-and-white shelf (about 40% modern paperbacks, objects, gaps), matte black task lamp, modern task chair. *Owner: furniture artist.*
6. **Colour script.** Oat walls, pale oak, sage on the bed only, one terracotta pop. Cool 6500K shadows against a 4500K sun. *Owner: colour/grading.*
7. **Floor.** Real-scale chevron (70x450 mm), low contrast, roughness breakup, bevel AO, dark corners. *Owner: floor material artist.*
8. **Soft goods.** True-width bed, wrinkled duvet, knit throw, 2 pillows and a cushion. Wool rug with pile. Folded linen curtains. *Owner: soft goods.*
9. **Storytelling density.** Headphones, monitor arm, 2 plants, sticky notes on the whiteboard, a mid-game chess position, hoodie on the chair, sneakers by the bed. *Owner: desk clutter + set dressing.*
10. **Human.** He reads bald and beige and gets lost. Ad-style figure: dark knit, defined hair, 3/4 profile toward the camera, hand on the mouse. *Owner: character artist.*

## 3. Quality bar (acceptance)
- **Shell:** no visible card edges, and the cut caps are a single dark colour.
- **Lighting:** a squint test shows 3 value zones. Contact AO everywhere. Hard mullion lines with soft penumbra. No rectangular artefacts.
- **Colour:** at most 4 hue families, and the warm/cool split is measurable.
- **Materials:** roughness variation on every surface, real-world scale (checker test).
- **Props:** post-2015 design only, nothing antique.
- **Focal:** a blur test lands on the desk and person first.
- **Human:** passes as a stock-photo model at 50% zoom.
- **Perf:** under 15 MB, 60 fps desktop, 30 fps mid-range mobile.

## 4. Swarm roles (20)
1. **Shell/cutaway artist.** Thick walls, caps, plinth.
2. **Floor material artist.** Real-scale oak chevron.
3. **Wall finish artist.** Plaster variation, skirting.
4. **Window and glazing.** Modern frame, glass (*source an HDRI backplate*).
5. **Curtain/textile sim.** Linen sheer (*generate via Blender cloth sim*).
6. **Light-shaft/sun specialist.** Patch, shaft, bounce.
7. **Interior practicals.** Lamp pool, monitor glow.
8. **Bedding/soft goods.** Duvet, throw (*cloth sim*).
9. **Rug artist.** Wool pile (*source Poly Haven/Quixel*).
10. **Furniture modernisation.** Desk, chair, shelf (*source CC0 models*).
11. **Bookshelf curator.** Modern spines, gaps (*generate textures*).
12. **Desk clutter.** Monitor, headphones, mug.
13. **Whiteboard and chess keeper.** Readable board, live game.
14. **Plants.** 2 to 3 plants (*source scans*).
15. **Wall art/graphics.** Modern prints.
16. **Character artist.** Ad-quality figure (*source a scanned human*).
17. **Character pose/animation.** 3/4 pose, typing loop.
18. **Bike and gear.** Low-poly matte bike.
19. **Colour grader.** LUT, white balance.
20. **Camera/composition.** Hero and mobile framing.

Each role owns its own devil's advocate. The art director arbitrates conflicts.
