# figure12 (Joe): drop-in replacement for figure6/figure11
- figure12.glb 4.5 MB. Same model space and placement as figure6 (placement.json copied): origin on floor under seat point, faces -Z (glTF), bones `head` + `neck_01`, clip `typing` = animations[0] (121 frames, 30 fps, figure6's loop retargeted).
- Hips are 6 cm further forward than figure6 so elbows bend ~100 deg. Hair material exported as BLEND: in three.js use alphaTest ~0.4 + alphaToCoverage (or hashed) to avoid sorting halos. Face uses COLOR_0 (vertex colour darkens the scalp under the hair): keep material.vertexColors true.
- Known limits: seat contact vs the real chair not checked (props in renders are placeholder boxes); small grey patch behind the right ear; shoulders still athletic; reads ~23-25.
- Rebuild: scripts/build_rig.py -> pose12.py -- $(cat frames.txt) anim.blend -> export12.py anim.blend figure12.glb (needs Joe glb + indian_teenager.glb + figure6.glb).

## Round 2 (16 Dec)
- Tee darkened to linear 0.19/0.18/0.155 (reads clearly darker than the desk).
- Brown irises, softer sclera. Wrist/shoulder seams welded (0.8 mm). Tee normal strength 0.35.
- Nape: the skin-coloured strip was polygons straddling the face/hair UV wrap (fixed by unwrapping them); the grey under-hair patch is faded to skin in the face texture.
- GLB: hair uses alpha blending/clip from the source; face material uses COLOR_0 (vertexColors) as a multiply for the scalp.

## Round 3 (16 Dec): lean build
- rudra: face OK, body too bulky. body_slim: torso width -13%, depth -15%, upper arms/deltoids -18% radius, forearms -8%; joints moved with the mesh.
- Neck: slimmed 15% and front tendons smoothed (neck_soften).

## Round 4 (16 Dec): natural proportions + relaxed posture
- Round-3 slimming over-corrected (narrow shoulders, stick arms). Now: width -3% (waist only effect), depth -10%, upper arms -10%, forearms -4%.
- Posture: spine reclined 9 deg, upper back rounded 7 deg, shoulders protracted 3.5 cm, hips 4 cm forward (was 6). Hands still IK'd to the keyboard.

## Round 5 (16 Dec)
- Tee: charcoal-grey heather texture (tee_heather.png, sRGB ~82/82/86, tiled x6 via KHR_texture_transform) instead of the flat light grey.
- Left hand: fingers extended over the keys instead of a loose fist.
