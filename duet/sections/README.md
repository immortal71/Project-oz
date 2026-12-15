# Object-to-section map

Which object in the room opens which portfolio section, with the hover hint,
camera move, info box outline and reveal animation for each.

## Files

| File | What it is |
|---|---|
| `sections.md` | The map: 8 core sections (they count toward "explored x/8") and 8 secondary objects, each with hover text (6 words max), camera target / position / distance / fov / duration, info box outline and reveal animation. Ends with open questions for the owner. |
| `sections.json` | The same mapping in JSON for wiring the clicks in `web/src/main.js` or `web/viewer/viewer.js`. |
| `README.md`, `LICENSE.txt` | This file and the licence note. |

No models, textures or images, so there are no sizes, triangle counts or
preview PNG for this folder.

## Core mapping at a glance

1. Laptop screen: Projects (OpenOncology)
2. Research notebook at the jar spot: Research (bioelectricity)
3. Chessboard: Problem solving
4. Whiteboard: Learning (maths and data science)
5. Bookshelf: Reading
6. Boxing gloves in the wardrobe: Discipline / About
7. Medal on the wardrobe back panel: Achievements
8. Sealed envelope on the desk: Contact

The window keeps the future city view (as in `CONTENT.md`), so Contact sits on
the envelope instead.

## Sources

- Section text: `CONTENT.md` and `web/src/content.js` only.
- Object names and positions: `objects/room/layout.json`, `web/src/room.js`,
  `web/viewer/viewer.js`, `web/src/main.js` (the `STOPS` array) and the node
  names inside the GLBs in `objects/`.
