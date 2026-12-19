# figure3 (figure sourcer) - notes
Delivered
- figure3.glb (3.87 MiB, 64k tris, textures 1024 face/top/trousers + 512 rest, JPEG q78): sthaarpit "Casual Male" (Sketchfab CC BY, RPM-format avatar).
  Seated on the chair (hips 0.555 m, thighs over the 0.46 m seat, feet flat), torso leaning to the laptop, wrists 0.80 m, fingertips on the keyboard (checked against obj_laptop_keyboard bbox).
  Clothes: navy knit long-sleeve (tinted from black), warm stone trousers, original off-white sneakers. Skin: SSS 0.12 in Blender (glTF drops it).
  Bones 'head' and 'neck_01' (renamed from Head_08/Neck_05). One clip 'typing' (3 s, 30 fps loop: breathing, head micro-move, finger taps).
  Hair: decimated to 50%, rigid on the 'head' bone (no skin weights) to fit the 4 MB budget. Teeth removed (mouth closed).
- figure3_alt.glb (2.9 MiB, 45k tris): "Indian Teenager" (South Asian look), same pose, polo tinted oat, jeans tinted stone. Painted hair (no hair mesh).
- Renders: figure3_close.png (Cycles 1440x900, 32 spl + denoise), figure3_hero.png (Hero camera, earlier hair LOD, same pose), figure3_overshoulder_lowres.png, figure3_alt_close_lowres.png (720x450).
- placement.json, LICENSE.txt, candidates.md, pose3.py (build) + render3.py (in bedroom.blend; replaces P_avatar children).

Honest verdict: DOES NOT reach the owner's photoscan bar.
- Close-up: hair is a jagged black helmet of cards; skin is game-avatar quality (no pores); arms are long and nearly straight (the keyboard sits 0.55-0.65 m in front of the seat point; moving the chair 8-10 cm toward the desk would let the elbows bend).
- From the Hero camera he reads well (young, navy top, light trousers, sneakers, hands on keys).
- Licence flag: both sources are Ready Player Me-format avatars re-uploaded as CC BY; RPM's own avatar licence was non-commercial. OK for a personal portfolio in my reading, not clearly OK commercially.
- All the scan-quality young men found (restore50, Kyb3r, OverseerThuror, goodrobot, 3dfarm) are real-person scans -> flagged, not used.
- Web not tested (no vite run); the glb loads in Blender with clip + bones.

If the owner wants the photoscan bar, Higgsfield generate_3d prompt (NOT run, paid):
"Photorealistic full-body 3D character, 20-year-old South Asian (Nepali) young man, slim build, short slightly messy black hair, light stubble,
natural skin with visible pores, wearing a fitted navy blue knit crew-neck sweater, light stone-beige chino trousers, clean white low-top sneakers,
neutral relaxed expression, A-pose with arms 30 degrees from body, standing straight, feet shoulder-width, evenly lit studio, plain grey background,
fictional person (not a real individual), game-ready topology, PBR textures, under 100k triangles."
Then: auto-rig (Mixamo-compatible) and run pose3.py with the bone names adjusted (Hips/Spine/Spine1/Spine2/Neck/Head/*UpLeg/*Leg/*Foot/*Arm/*ForeArm/*Hand*).
