# figure9: photoscan young man (Renderpeople "Manuel"), seated typing
- figure9.glb: 1.59 MiB, 23.4k tris, one skinned mesh, 89-bone Renderpeople skeleton (bones renamed Mixamo-style + `_9`, `head`/`neck_01` kept), one 2048 WEBP atlas. `typing` = animations[0] (120 f @30 fps). Origin = floor under hips, faces +Z in glTF, same seat as figure6 (HIP 0.625: +2 cm vs figure6, thighs were in the cushion). Drop-in for person.glb.txt / figure3.glb.txt; integrated in /home/agent/work/w_fig9 (renders web_*.png).
- Rebuild: `bvenv/bin/python -I pose9.py manuel.glb OUT.glb b` (pose6.py + bone map, fingertip ends rebuilt from rest offsets because the GLB's *_end joints import at the origin, head-up from rest frame, Manuel materials).
- Penetration check (vertex-in-prop, frames 1/7/31/61): only 4 mm into the chair cushion; desk, laptop, mouse, mug clear.
## Shortlist (Sketchfab, downloadable, licence checked via page/API)
1. Manuel Animated 001, Renderpeople, CC BY, 23k tris, rigged: real scan, ~20s, grey tee, ripped jeans, white sneakers, real-looking styled hair, no cap. CHOSEN.
2. Joe | Realistic Human, arjunpkrishna, CC BY, 53k: best CG face (sharp, ~25), but cargo shorts and NOT rigged (static T/A pose); downloaded + rendered (source_joe_vs_manuel.png), rejected.
3. Nathan Animated 003, Renderpeople, CC BY, 21k, rigged: same quality but bearded, looks ~30.
4. Handsome man in casual clothes, deep3dstudio, CC BY, 62k scan: shirt + jeans, ~30, static A-pose.
5. "Asdfgg A", songhebin, CC BY, 58k: this is the reference-style photoscan (pores, real face) but only a head-and-shoulders bust of a real, identifiable person, no body. Not usable as a seated figure.
## Honest limits
- Face reads in profile from the front-right camera (he looks down at the laptop); scan face is good but the 23k mesh gives a slightly soft jaw/ears up close.
- Hair is the scan's solid hair shell (no strands); from behind it reads OK (web_back.png) but a bit dense/flat.
- Hands: left fingers on the laptop keys; right hand rests flat over the mouse with fingers slightly splayed, not a tight mouse grip. Shoulders a bit hunched.
- Only valid for default staging (?fy=-32&ly=26), like figure6.
- Likeness/licence flag: real-person scan, CC BY (see LICENSE.txt). Credit Renderpeople in CREDITS.md.
