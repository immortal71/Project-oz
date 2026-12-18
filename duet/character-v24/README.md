# Seated character and black-marker whiteboard (v24)

Merged into portfolio-3d on the owner's yes (18 Dec 2026). Not yet on the live viewer.

## Character

- **Source:** Microsoft Rocketbox avatar library, `Male_Adult_20` ([MIT licence](LICENSE-Rocketbox.md)), from
  <https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_20>.
  A photo-scanned, artist-made character: short hair, plain brown hoodie, jeans, dark shoes. No logos.
- **Pose:** a relaxed typing posture. Hips back in the seat, spine nearly upright (about 10 to 15 degrees of
  lean), shoulders down, upper arms close to the body, elbows bent about 100 degrees with forearms level,
  left hand resting low on the laptop keys with relaxed fingers, right hand on the mouse, head balanced over the shoulders, knees under the desk and feet flat.
  The chair and the hoodie on it sit 14 cm closer to the desk than before (a small fix in
  `../room-details/viewer/assets/tweaks.js`). Checked in Blender: no visible clipping into the desk, laptop or mouse, the
  lower back rests on the backrest, and the seat cushion sinks under the thighs by about 3 cm at its front edge.
- **File:** `avatar_v24.glb`, a static mesh (no rig, no animation), about 21,000 vertices after one level of
  smoothing, 2.9 MB. It is already in the viewer as `../room-details/viewer/models/avatar_v24.glb.txt`
  (base64 of the same file), in the viewer's own placement for the seated figure.

## Whiteboard

- Written in black marker only. The red, blue and green writing is gone, and the blue and red markers on the
  tray are now black markers too.
- Left side: a to-do list for the day with three items ticked and crossed out.
- Right side: "OpenOncology - this week", a short handwritten progress list with ticks, an arrow, a rough
  progress bar ("3 of 5 done") and what is next. No boxes, slogans or metrics.
- The writing has uneven letter sizes, a wandering baseline and slight tilt, like real marker.
- `board/make_board.py` draws the board (Kalam font, OFL) over a faint, wiped-board background.
  `board/pack.py` puts it into `../room-details/viewer/models/whiteboard.glb.txt` with a matching roughness map,
  so the ink is matte on the glossy board.

## Scripts

- `build/pose.py` reads `build/cfg.json` (run with `CHAIR_DY=0.14`), imports the Rocketbox FBX, poses the skeleton (spine lean, two-bone
  arm and leg solves, hand and finger curls) and checks clipping against the chair, desk and laptop.
- `build/export.py` applies the pose, smooths the mesh, builds the materials and writes the GLB in the viewer's
  local frame for the seat.
- `build/final.py` renders the views in `renders/`. Paths in the scripts point to the working folder they were
  run in. Change them before running again.

## Wall print

- Hubble's Pillars of Creation (2014, WFC3/UVIS) hangs above the bed, facing the desk, in the same oak frame and mat
  as the other prints (`../room-details/viewer/assets/prints.js`, image `art/print_pillars_2014.webp`).
  It replaced the 1995 WFPC2 image, whose black stepped corner looked like a printing fault.
  Credit: NASA, ESA, and the Hubble Heritage Team (STScI/AURA).

## Viewer snapshot

The viewer in `../room-details/viewer/` also picks up the rounded laptop and the lighter backpack (the same
files the live viewer uses) and the missing `art/print_cosmiccliffs.webp`.

## Renders

`renders/`: screenshots of the viewer itself: default view, side view, the board, the Pillars print and a wide view.
