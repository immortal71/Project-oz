# Committee 2 fix list (v27, 16 Dec 2026 ~11:55 UTC). Merged from 5 judges in committee2/*.md
Scores: art director 7, props 6.5, realism 7.5, lighting/materials 7, devil's advocate 6.5.
Do NOT touch: chair+hoodie, backpack, telescope, whiteboard lecture, lighting rig, layout, character.
Every image must be a REAL downloaded free-licence file; record source URL + licence in CREDITS. Look at the image before hanging it.

## WAVE 1: walls (do first, publish as soon as W1+W2 are in)
W1 BLOCKER Quote poster: left wall above the headboard, centred on the bed, centre 1.50 m, 50x70 cm portrait, >=30 cm clear of the whiteboard. Content must be credible for a data-science student, charcoal on off-white: first try George Box "All models are wrong, but some are useful" or Feynman "What I cannot create, I do not understand" as a real free-licence typographic print/photo; else a calm typographic print from Unsplash (candidates: unsplash.com/photos/gD62YSirxaU, XDhke8ZQoZg, 983a7uWhdSs). Never: neon signs, Hustle/Grind/Dream Big, pink. Flat front-on crop, >=1500 px.
W2 BLOCKER Modern print: NASA/ESA/CSA/STScI JWST "Cosmic Cliffs" (Carina Nebula NIRCam, public domain via NASA/Wikimedia Commons), 70x50 cm landscape, right wall above the bike, centre 1.60-1.65 m. Pairs with the telescope.
W3 optional Second print: Georgia O'Keeffe "Blue and Green Music" (AIC 24306, public domain), 40x50 cm, beside the quote poster (8 cm gap, away from the whiteboard), group centred on the bed.
House style: slim oak frame 2 cm face (match desk), 5 cm white mat, NO glass. Paper MeshStandardMaterial roughness 0.85, metalness 0, envMapIntensity 0.25, SRGBColorSpace, anisotropy 16, 2048 px long edge, colour multiplier #e6e3dc so poster white reads 165-180 sRGB in the story shot (never >185). Contact shadow decal: frame +4 cm per side, 8 mm down, ~20 mm blur, opacity 0.35.
W4 BLOCKER Brass hook: delete the dark blob and the ~25 cm crack line from the hook down to the books (room_shelf_clock_v22, books_v27). Hang a lanyard/college ID on the hook.
W5 BLOCKER Delete the 2 thin vertical lines ceiling -> curtain rod ends (v18_room).

## WAVE 2: desk props (R8)
D1 BLOCKER Contact shadows: radial decals 0.5 mm above desk, depthWrite false: mug 11 cm @0.45 (+9 cm core @0.6), phone 9x17.5 cm @0.4, chess board +3 cm/side @0.35, laptop 34x25 cm @0.3, pen cup.
D2 BLOCKER Coffee: MeshPhysicalMaterial #2a160c roughness 0.04 ior 1.33, 2 mm ring #1a0f08 at the wall, surface 1.2 cm below rim. Mug glaze roughness 0.22-0.25, clearcoat 0.6-1, unglazed foot 4-6 mm #cbbfae roughness 0.8.
D3 BLOCKER Cables: USB-C laptop->monitor (tube r=2 mm #1a1a1a rough 0.6, 3-4 cm sag, plug boots), monitor power lead down the stand, laptop charger to a white power strip on the floor under the desk, white phone cable coiled by the phone.
D4 Pen: 6 cm left, 4 cm back, parallel to notebook, >=3 cm inside the edge.
D5 Chess board 1.5 cm thick, walnut/maple squares, more pieces mid-game.
D6 Headphones: slide 4 cm right so they don't cover the monitor screen.

## WAVE 3: lived-in (one pass, max 5 items)
L1 Wall switch/socket plate beside the desk (8x14 cm, centre 1.15 m) + 1-2 sockets at 0.30 m.
L2 Slippers/chappals by the bed; steel 1 L water bottle behind the mug; small bin under the desk.
L3 Folded fleece blanket at the bed foot replacing the beige slab (check it's not an approved item first).
L4 Check R5/R7 really shipped: lighting judge reads whiteboard at 144 sRGB (same as wall; target 175-185) and no clock wall shadow in v22 renders.
