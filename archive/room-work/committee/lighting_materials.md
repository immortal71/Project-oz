# Lighting & Materials verdict (local only; room lighting untouched)

**Score: 6.5/10.** The room light is excellent. The weak points are local. The figure does not sit in the chair, the skin and hair read as plastic, and several small props are flat cards with no contact shadow or surface response. No new Joe renders were in committee/inbox/character/, so the character notes are based on the live figure (figure11). They still apply to Joe's integration.

## Ranked fixes

**1. Figure hovers above the seat. BLOCKER.** CHARACTER thread, S.
- What is wrong: in assets/figure11/after/side.png (x 640-840, y 540-600) the jeans rest on top of a perfectly flat cushion. There is no compression and no dark contact line, so the figure looks pasted on. The same thing shows in v19_story.png, where the seat edge meets the hips (x 600-700, y 790-830).
- Fix: lower the pelvis until the thighs intersect the cushion by 1-1.5 cm, or add a 1.5 cm morph or blendshape dent to the cushion under the thighs. Add a contact-AO decal under the thighs and buttocks: a blurred ellipse about 40x35 cm, multiply opacity 0.5. Also check that the feet touch the rug and add a soft AO blob of about 12 cm under each shoe.

**2. Hair is a glossy helmet with a hard nape edge. BLOCKER.** CHARACTER thread, M.
- What is wrong: in v19_story.png (head, x 745-860, y 275-400) the hair has one uniform sheen band and no strand breakup. It ends in a razor-sharp line against the neck skin, and figure11/after/back.png shows the same.
- Fix: use alpha-card hair (alphaHash or alphaToCoverage) with an anisotropic or Kajiya-style highlight, roughness 0.35-0.45, and two offset spec lobes. Add a 1-2 cm feathered alpha fade at the hairline and nape, and a soft AO darkening on the scalp and neck under the hair. Joe already has real hair, so verify these three points on his renders.

**3. Skin looks like vinyl. BLOCKER.** CHARACTER thread, M.
- What is wrong: the forearm and hand in the desk crop of v19_story.png (x 780-980, y 590-680) are one flat orange tone with a hard light-to-shadow edge (terminator), no pores and no redness at the knuckles or elbow. The back of the neck shows the same flat tone.
- Fix:
  - Material: MeshPhysicalMaterial with a roughness map in the 0.45-0.6 range, specularIntensity about 0.5, and a tiled micro-normal map (pores) at strength about 0.3.
  - Fake subsurface scattering: tint the shadow-side wrap toward #b0503c, or use the sheen colour #ff9a80 at 0.2.
  - Add a cavity or AO map for the knuckles and the elbow crease.
  - Fingers must visibly wrap the mouse.

**4. Navy shirt melts into the dark monitor.** CHARACTER thread, S.
- What is wrong: in v19_story.png the shoulder, head and screen silhouettes merge (x 760-870, y 300-420).
- Fix: add a character-only light (three.js layers, so the room is unaffected). Use a cool rim light of about 0.25x key intensity from upper back-right (window side) to pick out the ear, hair edge and shoulder seam.
- The polo also needs a fabric normal map (piqué knit at about 2 mm scale) and sheen 0.3 so it stops reading as smooth rubber.

**5. Whiteboard reads as grey matte card.** ROOM thread, S.
- What is wrong: v19_board_texture.png has a mid-grey (about #c9c9cb) baked base with a vignette. In v19_story.png and v19_whiteboard_calendar.png the board is darker than the wall and has no glare.
- Fix: rebake the base at about #eeeff1 with no vignette. Keep the ghost-erase text, which looks good.
- Material: roughness 0.12, clearcoat 1.0, clearcoatRoughness 0.08, envMapIntensity tuned so a soft window reflection shows on the right third. Marker ink stays matte, so add a roughness map with ink at 0.6.

**6. Clock and calendar float on the wall.** ROOM thread, S.
- What is wrong: v19_clock.png shows no wall shadow at all, a beige frame that reads as plastic, and no glass. In v19_whiteboard_calendar.png the calendar has no shadow under its bottom rail.
- Fix:
  - Clock: add a 1-2 cm soft offset shadow decal down-left at opacity 0.35. Add a glass disc with transmission or opacity 0.08, roughness 0.05 and a visible spec streak. Give the frame a wood-grain or brushed-copper roughness map.
  - Calendar: add a 5 mm drop shadow under the rails and a darker strip where the paper meets the wall.
  - Calendar digits are too faint: raise them to #222 at full opacity.

**7. Sticky notes and loose paper are zero-thickness planes.** ROOM thread, S.
- What is wrong: in v19_story.png the notes on the monitor (x 800-830, y 420-450; x 978-1016, y 450-490) and on the window frame (x 1285-1385, y 295-395) are perfectly flat with no shadow. The desk sheets at x 1030-1150, y 620-680 have no edge thickness.
- Fix: bend each note's bottom third 8-15° away from its surface and add a 3 mm contact shadow. Give the paper a 0.3 mm edge, roughness 0.9, and a faint paper-grain normal map.

**8. Desk props lack surface response and grounding.** ROOM thread, S.
- What is wrong (v19_story.png): the coffee in the mug (x 975-1020, y 630-690) is a flat black disc. The mug has no glaze highlight and only a faint base AO. The phone case is flat blue. The screen text is mushy, so it does not read as 4K. The monitor gives no glow on the wall behind it or on the figure's ear.
- Fix:
  - Coffee: #2a160c with roughness 0.05 and a small window spec dot.
  - Mug: clearcoat 0.6 for glaze, plus a 6 cm radial AO decal under it, and the same treatment for the phone and the chess board.
  - Screens: rebuild the textures at 2048 px or more, set anisotropy to max, and use emissiveIntensity of about 1.2 so the screens catch the existing bloom threshold.
  - Monitor glow: add a 40x25 cm additive blue-grey glow decal on the wall behind the monitor at opacity 0.12.

**Approved and untouched:** room lighting and layout, chair with grey hoodie, backpack, telescope.
