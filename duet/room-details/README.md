# Room detail pass (v20 and v21)

The live viewer is a built three.js bundle. These fixes were made directly on that build, because the source for the build is not in this repo. Everything here can be copied back into the source later.

Live viewer version with these changes: `1797412829-b75f`.

## What changed

### Models (in `models/`, made by the scripts in `build/`)

| File | Change |
|---|---|
| `whiteboard.glb` | The bias/variance plot is corrected: test error is bias² + variance + noise, sits above both curves, and has a dashed line at its minimum. The β hat, the L1 diamond, the MITx box text and a matte ink finish are redone. |
| `w2_wall_clock.glb` | New face with Barlow numerals and no brand text, glass roughness 0.05. |
| `wall_calendar.glb` | The page hangs upright, the print is darker, and the normal map is softer. |
| `w2_wall_shelf_a_books.glb` | The face-out cover is now *An Introduction to Statistical Learning with Applications in Python*, and one spine is *Hands-On Machine Learning*. This replaces the duplicate *We Are Electric*. The covers are typographic designs drawn for this room, not scans. |

### Runtime fixes (`live-patch/tweaks.js`, loaded after the bundle)

- **R3 sticky notes:** the sheet that floated over the window glass is split into three curled notes on the wall left of the window.
- **R4 loose paper:** moved under the notepad so it no longer sticks out past the desk edge.
- **R8 desk props:**
  - The mug glaze is glossier, and the coffee is now a dark brown liquid.
  - Soft contact shadows under the mug, phone and chessboard, and behind the clock and calendar.
  - The pen moved 6 cm.
  - A USB-C cable runs from the laptop to the monitor.
- **R9 textures:** anisotropic filtering set to 8 on desktop and 4 on touch devices. Screen brightness is left as it was.
- **R10 wall:** the dark streak and two dots on the back-wall lightmap by the brass hook are painted out at load. A navy lanyard with a student card now hangs on the hook.
- **R11 (from the second review committee):**
  - The pinned training plan and room sketch were washed out, so their ink is darker and they get a soft wall shadow.
  - A black bookend plate sat in front of the face-out cover and looked like a missing texture. The plate is removed; its base stays.
  - The chess felt no longer glows green.
  - Small screens (720 px wide or less) skip the ambient-occlusion pass.
- The default view's field of view is 2% narrower, which trims a sliver at the right edge.

The chair and hoodie, backpack, telescope, lighting, layout and story framing are unchanged.

## Not done here

- **The character.** The new figure (Joe) is built and fitted in the other project's character thread. The fix list from its review is in that project's files.
- **Faint dashed lines in close-ups.** These show above the curtain rod at the window edges and along the whiteboard frame's right edge. They come from the ambient-occlusion pass and shadow sampling, and only show in close-ups.

## Before and after

`renders/before/` is the previous live version and `renders/after/` is the current one. Both use the same cameras.

## Rebuild

The scripts in `build/` read the previous model from the live build, draw the new texture with Pillow, and write it back with `glb.py`. Inputs and paths are at the top of each script.

## v22 (2026-12-16)

- Shelf books: Deep Work and Atomic Habits on the left wall shelf are now Man's Search for Meaning (Viktor E. Frankl) and Surrounded by Idiots (Thomas Erikson); Can't Hurt Me on the right shelf is now The Book of Five Rings (Miyamoto Musashi). Covers are original typographic designs, built by `build/books_v22.py`.
- Whiteboard: brighter, even light across the board with a soft falloff, a light clear coat, crisper ink.
- Headphones: moved from hanging over the training chart to the monitor's left corner, angled, with cleaner plastic, pads and metal.
- Sticky notes: the sheet had ended up on the window glass after a resize; three notes now sit on the wall left of the window, each with a slight curl, a lifted corner, paper grain and a soft shadow.
- Renders are in `renders/v22/`.
