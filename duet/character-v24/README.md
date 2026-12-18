# Seated character and black-marker whiteboard (v24)

Waiting on the owner's yes. Not merged into portfolio-3d and not on the live viewer.

## Character

- **Source:** Microsoft Rocketbox avatar library, `Male_Adult_20` ([MIT licence](LICENSE-Rocketbox.md)), from
  <https://github.com/microsoft/Microsoft-Rocketbox/tree/master/Assets/Avatars/Adults/Male_Adult_20>.
  A photo-scanned, artist-made character: short hair, plain brown hoodie, jeans, dark shoes. No logos.
- **Pose:** seated at the desk on the task chair. Hips on the seat, lower back against the backrest, thighs level,
  knees under the desk, feet flat on the floor, elbows bent and fingertips resting on the laptop keys.
  Checked in Blender: no clipping into the desk, laptop or hoodie on the chair; the seat cushion sinks under the
  thighs by under 2 cm at its front edge.
- **File:** `avatar_v24.glb`, a static mesh (no rig, no animation), about 21,000 vertices after one level of
  smoothing, 2.9 MB. It is already in the viewer as `../room-details/viewer/models/figure3.glb.txt`
  (base64 of the same file), in the viewer's own placement for the seated figure.

## Whiteboard

- Written in black marker only. The red, blue and green writing is gone, and the blue and red markers on the
  tray are now black markers too.
- Left side: a to-do list for the day with three items ticked and crossed out. Right side: the OpenOncology
  pipeline (tumour DNA, variants, ranked drugs, matched trials) with its Hit@3 result, and a boxed line about
  why it exists.
- `board/make_board.py` draws the board (Kalam font, OFL) over a faint, wiped-board background.
  `board/pack.py` puts it into `../room-details/viewer/models/whiteboard.glb.txt` with a matching roughness map,
  so the ink is matte on the glossy board.

## Scripts

- `build/pose.py` reads `build/cfg.json`, imports the Rocketbox FBX, poses the skeleton (spine lean, two-bone
  arm and leg solves, hand and finger curls) and checks clipping against the chair, desk and laptop.
- `build/export.py` applies the pose, smooths the mesh, builds the materials and writes the GLB in the viewer's
  local frame for the seat.
- `build/final.py` renders the views in `renders/`. Paths in the scripts point to the working folder they were
  run in. Change them before running again.

## Renders

`renders/`: back, side, front three-quarter and the board.
