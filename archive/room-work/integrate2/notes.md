# Integrate 2 (bed + figure swap): notes

Working copy: /home/agent/work/w_int2 (a copy of w_int; its git HEAD is a "baseline w_int" commit, so `git diff` there is the diff vs w_int).
Patch: integrate2.patch (text files only; `git apply --check` passes against /home/agent/work/w_int). It touches web/src/room.js, web/src/wave2.js, web/viewer/viewer.js, web/src/main.js and CREDITS.md.
Binary assets: assets/models/{bed_messy,figure3}.glb plus their .glb.txt base64 copies. They mirror web/public/models/, so copy them there.
Renders (viewer, SwiftShader, 1440x900):
- final_hero.png: the default hero camera.
- final_desk.png: the desk from behind the figure, `?cam=-0.2,-0.6,1.55,-0.85,1.1,0.85,45`.
- final_desk_side.png: the figure from the side, `?cam=0.6,0.75,1.1,-0.85,0.95,0.7,45`, to check the seat and hands.
- final_bed.png: the bed, `?cam=1.3,-2.6,1.6,-0.6,-0.9,0.4,50`.
- r1_*: the first pass, before the fixes.

## Changed
- **Bed:** platform_bed.glb is replaced by bed_messy.glb, which is assets/bed/bed.glb renamed so it does not collide with other w2_ files.
  - room.js: `NEW_FILES.bed = 'bed_messy.glb'`, `place('bed', ..., [-0.783, -1.055, 0])`, per placement.json. The backboard sits flush with the left wall.
  - The bed stays unbaked. The viewer's `eligible()` already excludes everything under roots.bed, so no code change was needed for that.
  - The old bed proxy atlas (bake_bed / proxy_bed) is still loaded but no mesh uses it.
- **Figure:** person.glb is replaced by figure3.glb, set as `avatar:` in both viewer.js and main.js.
  - It goes in at the same seat point and rotation, [-0.86, 0.68, 0] rot 180, so placement.json matched the existing code.
  - Bones `head` and `neck_01` are present, so main.js's cursor head and neck offset still find them. The `typing` clip is animations[0], so the existing mixer plays it.
  - Checked in the side render: he sits on the front half of the task-chair seat, his feet are flat on the floor and his hands are on the laptop keys.
  - From the hero and desk cameras he faces the laptop and his back reads cleanly (navy top, light trousers).
  - No scale or rotation change was needed.
- **Duffel:** moved from x 0.47 to x 0.95 (Blender), because the duvet drapes to x 0.55. It is now clear of the bed, on the floor.
- **Shoe mat and shoes:** moved 4 cm further out, from y -0.12 to -0.08, because the new bed's duvet side drapes to y -0.31.
- **Towel:** it was at z 0.45, buried inside the new duvet (cover top is z 0.55-0.58 there, measured by raycast). It now sits folded on top of the duvet at [-0.25, -1.0, 0.555].
- **Hoodie on the chair:** re-tinted from salmon pink to heather grey (#8a8f98) at load time, in wave2.js finishWave2.
  - The albedo is converted to grayscale and multiplied by the tint, so the knit detail survives.
  - Use `?hood=%23rrggbb` to try another tint.
  - The pink fought the sage duvet and the navy top.
- **CREDITS.md:** entries added for both CC BY sources, including the Ready Player Me licence flag on the figure.

## Still wrong / not done
- **Figure quality:** game-avatar level, below the photoscan bar (see figure3/notes.md).
  - The arms are long and almost straight to reach the keys.
  - Moving the chair closer would need a re-pose, because the hands are baked onto the keyboard position.
  - The hair is card-based. It reads fine from the back and hero, but is rough up close.
- **Licence:** the figure is a Ready Player Me-format avatar. Commercial use is not clearly allowed (flag carried over).
- **Bed:**
  - The front side tray of the backboard sticks out about 15 cm past the bed side, as noted by the asset author. It is visible in the bed close-up.
  - The bed is realtime-lit only, so it is slightly flatter than the baked shell.
  - The floor lightmap under and around it still holds the old platform bed's contact shadow. It mostly lines up, because the new bed covers more floor.
- **Shoe mat and shoes:** mostly hidden behind the bed from the hero camera (they sit in the gap between the bed and the desk rug). They are not intersecting, just not visible.
- **Hoodie:** the frayed hem from the cloth sim is still there. The grey reads a little shiny in the side view.
- **Scroll site:** main.js only had its avatar file swapped. The scroll site itself was not run or rendered. It also still lacks the wave-2 items in general (unchanged from integrate/notes.md).
- **Not checked:** the night view, portrait aspect, a real GPU.
- **Unchanged issues from integrate/notes.md:** the telescope hides most of the window, and the ghost of the chess poster is still baked in.
