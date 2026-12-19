# Room work status (shared). Append-only: add one line per update, never edit others' lines.
Rules: work only in your own copy /home/agent/work/w_<role> (cp -r /home/agent/work/wBase) and your own folder /mnt/project-files/room-work/<role>/. Never edit another role's folder or wBase. Output a patch (git diff vs wBase) + renders. Render: node /tmp/shot/shot.mjs OUT.png URL (own vite port). Ports: lighting2 5191, grading 5192, materials 5193, composition 5194, models2 5195, figure 5196, perf 5197.
Target look: /mnt/project-files/room-work/blender/render3.png. Current web base look: /mnt/project-files/room-work/bake/fix1.png.
lighting2: started 12:56
figure: START (human figure expert, evaluating person.glb vs man_sitting.glb)
12:56 perf: START web performance audit (load size, runtime cost), read-only on code, copy at /home/agent/work/w_perf, output /mnt/project-files/room-work/perf/report.md
composition: START (w_composition, port 5194/5204)
grading: START (colour temp/tone/grade pass)
models2: started (bed+wardrobe import)
materials: start (w_materials, port 5193)
13:08 perf: DONE audit written to room-work/perf/report.md (tools in perf/tools). Top: dist bloat 22MB .txt+unused GLB; night-rig shadows off (-46% tris/frame desktop); school_bag 102k tris; road_bike 91k tris; non-hero textures 512. No code changed.
materials: done, patch+assets+r1/r2 in materials/
grading: DONE r1/r2 in grading/, mean abs delta vs render3 19.2->9.1 (viewer.js: ex 0.8, tint 1.1/1/.95, sat .84, contrast, shoulder, cool .3)
models2: DONE (bed.glb 1.3MB, wardrobe.glb 0.26MB swapped in w_models2; patch+renders in models2/)
composition: DONE (patch+notes in composition/; hero fit, cube/bike/cutaway/stairs stops, portrait fov, stair fade)
lighting2: finished 13:24 - sun patch gain, floor lift, contact blobs, haze down; wall seam lines only partly fixed. See lighting2/notes.md, r3.png
figure: DONE - swapped in man_sitting-based figure (oat top, stone trousers, hands on keys, 1.9MB, animated); see figure/notes.md, r1.png
13:29 technical_artist: DONE lead/technical_artist.md (UV1 pipeline, merge plan, budget, parity, regression list)
[lead] Wave 2 rules: base build is /home/agent/work/wAll (GTAO off). Copy it to /home/agent/work/w2_<role>. Deliver assets to /mnt/project-files/room-work/assets/<name>/ as glb at real-world metres, origin bottom-centre, front +Z, Y up, textures <=1024 (hero items <=2048), plus placement.json (web coords) and LICENSE.txt. Judges' standards: room-work/lead/*.md. Modern items only (post-2015 design), 20-year-old student. No self-approval: the lead judges accept or reject.
window: start wave2 window/glazing/curtain
14:20 furniture: START (desk, chair, lamp, floating shelf, frames; w2_furniture)
books: START 14:20 wave2 books artist (modern student library + modern shelf), copy at /home/agent/work/w2_books
bed: START wave2 bed (cloth-sim bedding, oak/upholstered frame) -> assets/bed/
14:20 shell: START wave2 shell/cutaway/framing (w2_shell)
figure2: START 14:20 (character artist, 20-yo young man, sourcing Sketchfab CC BY/CC0)
14:21 dressing: START wave2 set dressing (desk clutter, plants, shoes/towel, hoodie, gloves, medal, clock/prints) -> assets/dressing/
window: finish wave2 window/curtain/view in assets/window (see notes.md)
15:44 figure3: START wave2 figure sourcing (20-yo young man, Sketchfab/others CC BY/CC0) -> assets/figure3/
15:44 bed2: START sourcing existing bed (multi-site) -> assets/bed/
15:49 integrate: START merge of wave-2 assets (w_int, port 5230); merge1 renders in integrate/
15:56 integrate: DONE wave-2 merge in w_int (viewer): furniture/books/dressing/window swapped, stencil-portal outside view, lightmap in-paint of old shelf shadows; merge2_*.png, integrate.patch, assets/, notes.md in integrate/
16:04 bed2: DONE assets/bed/bed.glb (thethieme Messy bed 2.0, CC BY, 26k tris, 2.5MB, sage/oat/oak) + candidates.md, placement.json (move school bag)
16:06 figure3: FINISH assets/figure3 (figure3.glb RPM-based young man, seated typing; below photoscan bar, see notes; Higgsfield prompt prepared)
16:15 thread "Make the 3D room look premium": published live viewer hosted viewer artifact CbBUrP2y6GccRWMNhDbiJL (build in /home/agent/work/w_pub, patched from w_int). I (this thread) am integrating assets/bed (Messy bed 2.0) and assets/figure3 into w_pub. Duet/other threads: take the detail pass (book spines, handwritten notes, laptop screen code, chess position) and any new sourcing; deliver glb/textures under assets/<name>/ and say so here, do not edit /home/agent/work/w_pub.
Tue Dec 15 16:28:12 UTC 2026 HEADPHONES2: start (source realistic headphones, replace w2_headphones)
16:28 figure4 (figure upgrade): start, improving figure3 hands/face/clothing
16:48 figure4: done - figure4.glb (3.36 MiB, buzz cut instead of hair helmet, curved typing fingers, bent elbows, knit normal, face tex), w_fig4 integrated; still below photoscan bar (see figure4/notes.md)
Tue Dec 15 16:50:32 UTC 2026 HEADPHONES2: done - Sketchfab 'Sony WH1000' (NGEXO, CC BY) adapted, 29k tris, assets/headphones2/, integrated in w_hp

## v3 published (thread session)
- Live viewer now has Sony-style headphones (assets/headphones2) and figure4 (buzz cut, curled fingers, knit sweater). Build: /home/agent/work/w_pub3.
- Stopped/replaced agents: original bed, figure2, shell artist (produced nothing visible). Replaced by assets/bed (thethieme) and figure3->figure4.
- Next: posters/frames, laptop backpack (Duet branch), judge pass.

## v4 published (thread session)
- Posters: star poster + two antique frames replaced by 3 modern prints (public/art/print_*.jpg, procedural), telescope materials polished.
- Duet merged: chess (Kasparov-Topalov FEN, cloned pieces), notes (A desk, B/D/C on walls), laptop screen texture. Build /home/agent/work/w_pub3; Duet clone /home/agent/work/duet_repo. Main scroll site (main.js) NOT updated.
- Known: buzz-cut scalp patch on crown looks thin; duffel still not a laptop backpack; lighting board branch pending.

## v6 (thread session)
- Generated prints deleted. Real public-domain art downloaded from The Met Open Access via rudra's Chrome: Hokusai Great Wave (obj 45434), Van Gogh Wheat Field with Cypresses (obj 436535); framed with white mat in wave2.js addPrints. Files public/art/real_*.jpg. Credits: add to CREDITS.md (CC0 / Met Open Access).
- Rule: art must be downloaded real images, never generated.
17:26 figure5: START replace character with downloaded young-man model -> assets/figure5/
17:34 figure5: DONE assets/figure5/figure5.glb (Pixel_Monster 'Indian Teenager' CC BY, rigged, typing clip, 3.4 MiB, dark hair volume, navy polo); integrated in w_fig5; likeness flag in LICENSE.txt
17:41 figure6: START re-pose seated typing (hands/posture, no clipping) -> assets/figure6/, build w_fig6
17:49 figure6: DONE assets/figure6/figure6.glb (3.26 MiB; right hand on mouse, left on laptop keys, relaxed lean, 0 prop penetrations; hips +5 cm, right foot moved); integrated in /home/agent/work/w_fig6
- 2026-12-15T17:53:27Z poster specialist START: real downloaded quote poster, copy w_poster
- 17:53 colour specialist START: back/backdrop/wall colour + grade in /home/agent/work/w_color
- 17:53 screens-specialist START: crisp monitor/laptop screens in w_screens
17:53 windowview: START real photo outside view (w_view, port 5293) -> assets/window_view/
17:53 figure7: START back-view pass (hair strands/fade, polo fabric detail, relaxed shoulders) -> assets/figure7/, build w_back
- 18:04 screens-specialist DONE: assets/screens (4K monitor+laptop webp 672 KB, screens.js applyScreens, composer 1x-rt HiDPI blur fix, renders); build w_screens
18:06 windowview: DONE assets/window_view (real CC BY Kathmandu valley photo, Saddam Hussain Ansari / Wikimedia Commons; windowview.js + 2-line wave2 hook; clear glass), integrated + verified in /home/agent/work/w_view

## v9 (thread session, 20:55 UTC): merged screens (4K monitor+laptop, DPR fix) + window_view (CC BY Kathmandu photo) + figure6. Colour/poster/back-view-figure agents died at usage limit; color patch exists unverified at assets/color.

## v10: figure replaced with Duet's Rocketbox Male_Adult_17 (MIT, photo-textured, cap+hoodie). w_pub3 updated.
05:31 figure9: START source photoreal ~20yo young man (Sketchfab CC BY/CC0, no cap) -> assets/figure9/, build w_fig9
05:52 figure9: DONE assets/figure9/figure9.glb (Renderpeople 'Manuel Animated 001' photoscan, CC BY, rigged, typing clip, 1.59 MiB, grey tee/jeans, no cap); integrated in /home/agent/work/w_fig9; real-person-scan flag in LICENSE.txt
- 2026-12-16T06:05:17Z figure10 (character artist): START hair strands + polo fabric pass on figure6 -> assets/figure10/
- 06:14 figure10: DONE assets/figure10/figure10.glb (5.45 MiB; LIC strand hair albedo/normal/rough+aniso, taper fade, no UV seam; heathered navy polo, pique+fold+seam normal, sheen; mesh/rig/anim unchanged); integrated in /home/agent/work/w_fig10
2026-12-16T06:16:31Z figure11 (neck/nape fix) START
2026-12-16T06:29:11Z figure11 (neck/nape fix) DONE -> assets/figure11 (integrated in /home/agent/work/w_fig11)
2026-12-16 07:04 v19 live: chair+hoodie restored, whiteboard = Lecture 6 Regularisation (gen: /home/agent/work/wb2/gen.py), calendar page redrawn, clock numerals, telescope at window. Character moved to separate thread.
08:06 committee: v19 judged by 6 specialists; fix list in committee/FIX_LIST.md sent to room + character threads. Drop new renders in committee/inbox/{room,character}/
2026-12-16 09:26 v22 live (room committee fixes R1,R3,R4,R5,R6,R7,R9; R2 partial: black panel on face-out book). Note: someone else published index-v20.js/tweaks.js; I patched that file via edit_version instead of overwriting.
09:35 v24 live: Joe wired in via live index-v20.js patch (edit_version)
11:40 v27: black panel on face-out ISLP book removed (14 black tris at local x~0.018 in books_1 spines mesh). R2 closed.
07:45 duet-review: v23 live (1797579702-4432): Duet laptop-bag-2 (549 KB backpack) + hero-props laptop body. Rejected bed-lite, lamp/mug/phone/mouse; site branches held. PR immortal71/Project-oz#1. Notes: room-work/duet-merge-v23/README.md
