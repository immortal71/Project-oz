# Hero desk props detail pass

The five desk props the camera sees closest, as glTF binary (metres, Y up, PBR, WebP textures,
needs `EXT_texture_webp`, which three.js GLTFLoader supports). Preview: `preview_sheet.png`
(left: what `portfolio-3d` has today, right: this branch, same camera and light).

| File | Replaces | Tris before | Tris after | Size |
|---|---|---|---|---|
| `laptop_body.glb` | `objects/laptop/laptop.glb` | 12,456 | 7,719 | 828 KB |
| `desk_lamp.glb` | `objects/lamp/lamp.glb` | 8,708 | 8,988 | 328 KB |
| `coffee_mug.glb` | `objects/desk_props/coffee_mug.glb` | 2,320 | 7,454 | 224 KB |
| `phone.glb` | new (no phone in the repo) | - | 1,768 | 89 KB |
| `mouse.glb` | new (no mouse in the repo) | - | 3,176 | 154 KB |

All five are under 10k triangles and under 1 MB.

## What changed
- **Laptop body:** base and lid now have rounded, hardened-normal edges (1.1 mm bevel) instead of
  hard box corners. Keyboard decimated from 8.3k to about 4k tris (keys keep their shape at desk
  distance), which brings the whole laptop under the 10k budget. Fingerprint smudges and finer
  bead-blast variation baked into the aluminium roughness; palm smudges on the trackpad.
  Node names, the lid hinge pivot, the screen and all stickers are unchanged, so `viewer.js`
  and the screen work keep working.
- **Desk lamp:** brass roughness now has fine grain, broad wear and handling marks; the fabric
  cable has a woven roughness pattern; the spring has end hooks (it used to float). Hierarchy
  and pivots unchanged, so the arm animation still works.
- **Coffee mug:** body and inner wall subdivided once and reduced again (smoother rim and handle,
  no faceting); glaze roughness has variation and a couple of handling smudges.
- **Phone (new):** 147.6 x 71.6 x 7.9 mm, rounded corners, metal frame with side buttons, navy
  matte glass back with a two-lens camera bump, black screen glass with fingerprint smudges in
  the roughness. No brand logo. Origin bottom-centre, lies face up, top of the phone toward -Z.
  Node `obj_phone_body` with child `obj_phone_screen` (swap in an emissive material to light it).
- **Mouse (new):** 118 x 64 x 40 mm, matte charcoal shell with speckle roughness, button split
  line and seam, rubber scroll wheel as its own node (`obj_mouse_wheel`, spin about its local X),
  PTFE feet. No logo. Origin bottom-centre, buttons toward +Z.

Layout keys for the phone and mouse are not in `objects/room/layout.json` yet; their desk spots
still need choosing against the laptop, mug and camera stops.

## Rebuild
`python scripts/build.py <repo root> <output dir>` reads the three current GLBs from `objects/`
and writes all five GLBs; `python scripts/render.py <glb> <png>` renders one preview. Both need
Blender 5.x as a Python module (`pip install bpy`, tested with 5.1.2).

## Honest weak points
- No downloaded model replaced these: the Poly Haven API was not reachable from the machine this
  ran on, so every change is modelling and material work, not a swap.
- Smudges and bead-blast are roughness only, no normal maps.
- The mouse is a deformed sphere: fine at desk distance, plain up close.
- The phone has no speaker grille or ports on the bottom edge.
- The mug's base geometry is MIT (three.js sample), see LICENSE.txt.
