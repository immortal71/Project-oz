# Committee fix list (v19, 2026-12-16). Merged from 6 judges in committee/*.md
Scores: art director 7, character 5, detail 7, realism 7.5, lighting/materials 6.5, devil's advocate 6.5.
Verdict: the room is done. The character is the only real blocker. Do NOT touch: chair + draped hoodie (no moving/rotating it to fit the figure; fit the figure to the chair), backpack, telescope, lighting rig, room layout, story camera framing.

## CHARACTER thread (Joe). Gate before Joe replaces the live figure; judged in the v19 story camera (1440x900) + one side orbit
C1 BLOCKER Seat contact: pelvis centred on seat (<=3 cm sideways), back <=8 cm from backrest, thighs press 1-1.5 cm into cushion, no clipping into hoodie; feet flat on the rug. (Live figure floats ~20 cm in front of backrest.)
C2 BLOCKER Typing pose: elbows 95-110 deg near ribs, 8-12 deg forward lean, shoulders dropped, head 10-15 deg down; fingertips touching keycaps, right palm on mouse.
C3 BLOCKER Hair: broken strand silhouette at crown/temples, nape fades over 1-1.5 cm (no hard cut, no helmet), hashed alpha / alpha-to-coverage, no halos against monitor or window.
C4 BLOCKER Age ~20: no moustache or heavy stubble, softer jaw, neck narrower than head (~0.75x head depth), slim build (shoulders 2.0-2.2x head width, no gym arms).
C5 BLOCKER Skin: roughness 0.45-0.6 map, pore normal ~0.3, SSS/red shadow tint, knuckle/ear/elbow redness, albedo saturation ~15% lower to match the room grade.
C6 BLOCKER Tee value: oat tee must stay >=25% darker than the light desk top (heathered oat/stone, not cream) or he merges with the desk. Knit normal + folds at waist/lower back; jeans bunch at knee/hip.
C7 Shoes: socks or house slippers (Kathmandu homes are shoes-off), or low trainers matching the ones by the bed. Never brown work shoes.
C8 Performance: load <= v19 +15 MB, fps within 10% of v19.
Rule: if Joe misses C1-C3, keep the v19 figure, fix only its seat contact, and don't ship Joe.

## ROOM thread (small detail pass; all S unless noted)
R1 BLOCKER Whiteboard bias/variance plot is wrong: red test-error must be bias^2 + variance + noise, above both curves everywhere (e.g. starts ~1.0, min ~0.45, ends ~1.05); dashed best-lambda line at red's minimum.
R2 BLOCKER Books: duplicate "We Are Electric" (spine + face-out, and the face-out has a black lower half). Replace face-out with a real full-cover scan of "An Introduction to Statistical Learning (Python ed.)" or "Hands-On Machine Learning"; replace "Bioelectricity" spine with an ML title. Every spine title readable at 1440 px.
R3 BLOCKER Sticky notes on window/monitor are ~64 px mush: 512 px textures, dark ink, 2-3 short lines, anisotropy 16, slight rotation and curl, 3 mm contact shadow.
R4 BLOCKER Loose paper under the notebook sticks ~4 cm past the desk edge flat: pull it 2 cm inside the edge.
R5 Whiteboard material + handwriting: base #eeeff1 no vignette, gloss (roughness ~0.15-0.2, clearcoat) with a soft window highlight, ink matte; jitter baselines/glyphs, vary ghost opacity 4-12%; beta-hat on the boxed result; add red loss-contour ellipses touching the L1 diamond at a vertex; box text "MITx 6.86x - Stats & Data Science MicroMasters". (M)
R6 Calendar: "2026" and weekday row to 60-70% ink, digits #222, note words readable or removed, crumple normal halved, 5 mm drop shadow under the rail.
R7 Clock: numerals #1A1A1A, glass disc (roughness 0.05), remove "KATHMANDU quartz" text, soft 1-2 cm wall shadow.
R8 Desk props: coffee surface glossy dark brown, mug glaze, soft contact shadows under mug/phone/chess board; pen under the forearm moved ~6 cm left (re-check after Joe's arm pose); USB-C cable laptop->monitor.
R9 Screens: anisotropy 16, emissive ~1.2 so code reads crisp in the story shot.
R10 Nice-to-have: hang boxing gloves or a lanyard on the empty brass hook (and fix the shadow blob above it); remove the thin vertical lines ceiling->curtain rod in the whole-room view; trim the telescope sliver at the right edge of the story shot by cropping 2% (telescope itself stays).
