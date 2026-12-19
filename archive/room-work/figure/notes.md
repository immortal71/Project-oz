# figure notes
Verdict: candidate man_sitting.glb wins. Old person.glb (rendered eval_old_close.png) = bulky, near-black, stiff, hair a helmet.
Candidate raw (eval_candidate_close.png) = realistic proportions/face/hair but dark blazer blob, hands not on keys, 7 MB, 5 junk UV sets, IOR 1000.
Result: figure.glb (1.9 MB, textures 1024/512 JPEG q88, ~34k tris, 1 clip "Animation" 3 s loop typing + breathing, bones head/neck_01 kept for the cursor look).
Build: web/scripts/pose-man.py (Blender 5.3 module). Seated eye height ~1.17 m (scale 0.52). Oat knit tone top, stone trousers, off-white sneakers, chestnut hair.
Gotchas: download ships IOR 1000 (renders white under strong light) - fixed to 1.45; extra UV layers dropped; alpha-blend materials made opaque.
Known gaps: top texture keeps a shirt-collar pattern (tinted same oat, reads as a cream collar); hands are not finger-accurate on keys; from hero angle only back/3-4 head is seen. Hair mask is a rectangle in the UV atlas (no face bleed seen). Sneakers barely visible from hero.
Renders: r1.png hero (Cycles 48spl), r1_close.png desk close-up, eval_*.png comparisons. Web check: vite 5196 screenshot OK (animation + head/neck bones found), vite killed.
Placement: unchanged (rot 180, seat -0.86,0.68). Round 2 not needed; ideas: navy sweater variant by changing PALETTE['Topmat'].
