# Integrate (wave 2 merge): notes

Working copy: /home/agent/work/w_int (base wAll). Patch: integrate.patch (git diff vs wAll; applies cleanly with `git apply` from the repo root). It adds a new file, web/src/wave2.js, and edits web/viewer/viewer.js.
Binary assets: assets/web/public/models/w2_*.glb plus their .glb.txt base64 copies (30 models, 86 MB including the .txt copies). Copy this folder into the repo root.
Renders (viewer, SwiftShader, 1440x900):
- merge1_*: the first working merge.
- merge2_*: after the fixes.
- Close-ups use the new debug URL parameter `?cam=x,y,z,tx,ty,tz,fov`, in Blender coordinates.

## Merged (viewer page only)
Each item below follows its placement.json. All the new items are realtime-lit and excluded from the bake (`isWave2` in eligible()). They get the same ambient lift as the books: albedo used as emission at 0.22, which you can adjust with `?w2l=`.
- **Furniture:** desk_modern, task_chair, led_task_lamp, frame_lorenz and frame_moon.
  - The frames replace obj_room_poster_neuron and obj_room_poster_chess in room.glb, which are now hidden.
  - The lampSpot and the RectAreaLight `shade` were moved under the new LED head.
- **Books:** bookshelf_modern, and wall_shelf_a_books and wall_shelf_b_books, which include their own oak boards. These replace the pipe shelves and booksA/booksB.
- **Dressing:** monitor_arm with monitor, mouse, mug, notepad, phone, sticky_notes, succulent, headphones, hoodie (on the chair), shoe_mat, shoe, shoe_L, duffel (replaces school_bag), towel, plant_fiddle, plant_pothos, boxing_gloves and wall_clock.
- **Window:** window_assembly, window_curtain, window_outside_view and window_lightpane, all on the shared origin.
  - Hidden in room.glb: window_frame, sash_*, curtain and curtain_rod.
  - The old canvas sky card is hidden.
  - The outside view renders through a **stencil portal**. The lightpane writes stencil 1 and the backdrop draws only where stencil is 1. The composer render target now has `stencilBuffer: true`. As a result, the backdrop never shows outside the walls.
  - The glass is a transparent MeshPhysicalMaterial at opacity 0.12 that casts no shadow. The sheer curtain is double-sided with depthWrite off and casts no shadow.
- **No longer loaded:** desk.glb, walnut_chair, lamp.glb, coffee_mug, bookshelf.glb, envelope, the old sticky_notes, wall_shelf, shelf_books_a/b, school_bag and research_notebook.

## Fixes after merge1 (the 3 worst problems)
1. **Baked shadows of the removed pipe shelves** showed as two black flange blots plus a shadow cone under shelf A on the back wall, and the same blots under shelf B on the right wall.
   - Fix: `inpaintWall()` in wave2.js repaints those rectangles of the shell lightmap at load time. Each texel is interpolated from the clean wall to its left and right at the same height.
   - This is a stop-gap. A shell re-bake is the real fix.
2. **The shoe mat and shoes were half under the bed.** Their placement assumed the old, narrower bed. They were moved 19 cm out, to Blender y -0.12.
3. **The boxing gloves overlapped the end of shelf B**, the hanging medal and the light switch. They were moved 17 cm toward the front, to Blender y -1.27.

## NOT merged
- **desk_book_stack.glb:** its footprint collides with dressing's notepad, phone and mouse, which were placed for the same free strip at the right of the desk. There is no free spot on the desk.
- **dressing/finisher_medal (on the bike handlebar):** wall_shelf_b_books already hangs a 10K medal on shelf B, so two medals would be redundant.
- **furniture/floating_shelf_oak.glb:** the books' wall shelves already include an identical oak board.
- **main.js (the scroll site):** not touched. It still loads the vintage models. It needs the same placeWave2/finishWave2 calls plus the stencil render target, and the slide-out ownbook names have to be checked (the new bookshelf keeps obj_bookshelf_ownbook_1/2).
- **No re-bake:** the floor and walls still carry baked contact shadows of the old desk, chair and bookshelf. These sit close to where the new items stand, so they mostly line up.
- **Telescope, calendar and whiteboard** are unchanged. The telescope sits in front of the window and hides most of the new window in the hero view.

## Remaining visible problems
- A faint ghost rectangle of the old chess poster is baked into the right wall around the new moon frame. It is visible only in the close-up and hidden by the wardrobe in the hero view. Re-bake to remove it.
- The window glass reads as no glass: there is no reflection. The outside view is a stylised illustration (see window/notes.md) and looks flat in the hero view.
- The hoodie on the chair is salmon pink and has a frayed, shredded hem edge from the cloth sim.
- The new items are realtime-lit only, so their floor contact depends on contactBlobs and they look a little flatter than the baked shell.
- The thin vertical seam lines on the back wall above the window still show (an existing issue).
- The fiddle-leaf fig in the back-right corner is almost fully hidden behind the wardrobe.
- Not checked: the night view (`DAY=false`), portrait aspect, real GPU, performance. About 25 MB of GLB is added, plus the .txt copies; the curtain alone is 27.8k tris.
