# figure6: re-posed figure5 (seated typing, no prop clipping)
- figure6.glb: 3.26 MiB, 44.6k tris, same mesh/textures as figure5; clip `typing` = animations[0] (120 frames @30fps, 4 s loop); bones `head`, `neck_01` kept.
- Rebuild: `node dump6.mjs 'http://localhost:PORT/index.html' props_web.obj` (dumps the web-STAGED desk/laptop/mouse/mug/chair in Blender coords), then `bvenv/bin/python -I pose6.py indian_teenager.glb OUT.glb b`. render6.py renders OUT_check.blend (Cycles).
- Posed against the web default staging (seat yaw 180-32=148 deg, laptop +26): with that staging the laptop is 28 cm to his LEFT and the mouse straight ahead, so: right hand on the mouse, left hand on the right half of the laptop keyboard, torso twisted ~11 deg toward the laptop, head aimed at the laptop screen (6 deg err). Relaxed spine curve, shoulders dropped, elbows low beside the torso (L ~85 deg, R ~48 deg bend), forearms near desk height.
- Placement: same seat point and rotation. Hips raised 5 cm (HIP z 0.555 -> 0.605 in model space) because the seat cushion swallowed the thighs; right foot moved 4 cm inward/9 cm back (toe/knee hit the desk leg).
- Loop: breathing (spine/shoulders), left index/middle/ring taps (lifting direction verified), one right-index click, one slow head tilt.
- Check: skinned body verts vs every prop (ray-parity inside test) at frames 1/7/31/61: 0 penetrations (desk, laptop, mouse, mug, chair).
## Limits
- Only valid for the default staging (?fy=-32&ly=26); with ?fy=0 the hands will not land on laptop/mouse.
- He perches on the front half of the seat; back is not touching the backrest. Spine still reads a bit straight from the side.
- Vertex test only (edge crossings and arm-vs-torso self-intersection checked visually, none seen). Right fingers overhang the mouse front slightly; left wrist slightly hovered.
