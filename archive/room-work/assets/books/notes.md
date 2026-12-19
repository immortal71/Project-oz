# Books artist (wave 2): notes

## What I did
- **The old leather-bound "antique" books are gone.** I replaced them with a modern 20-year-old student's library of **107 real books**, plus the owner's two proof copies (109 in all). Every one has its real title, real author(s) and the real publisher of a modern edition. The full list, with shelf and position, is in `books_manifest.md`.
  - The topics follow the owner's interests: oncology, pharmacology and medicine; bioelectricity; maths and statistics; astronomy and physics; software, ML and open source; startups; running, triathlon and boxing; chess; philosophy; and novels.
- **Original type-only spines and covers.**
  - Each book has its own spine design. There are 9 publisher-style layouts: trade, block, band, minimal, classic, textbook (edition badge), stacked set (the 3-volume Feynman Lectures), yellow maths series, and proof copy.
  - 25 OFL fonts are used. Titles run top to bottom (US convention). Publisher names are plain type, horizontal when the spine is at least 17 mm wide. Text on the hardback sets is gold foil (metallic in the MR map).
  - No real cover art and no logos are reproduced.
  - Covers are visible on face-out, stacked and lying books: Cosmos is face-out, plus the stack tops and the desk stack. Back covers have blurb lines and a barcode box with no digits.
- **Real book geometry, procedural** (`source/build.py`), with per-kind parameters:
  - Hardcovers have 2.5 to 2.8 mm boards, 3 mm squares (overhang), a rounded spine (bulge of 13% of thickness, 10 segments), joint grooves, a concave fore-edge on the text block, and headbands.
  - Paperbacks have 0.5 mm covers with a flush text block and a slightly convex spine.
  - Page blocks use a page-edge texture with page-to-page variation and signature gaps: white stock for textbooks, cream for trade books.
  - Paperbacks have reading creases and every book has rubbed head and tail. Dust jackets are glossy and cloth cases are matte with a weave.
  - Some books have a paper bookmark or receipt sticking out of the top, and study books have neon sticky index flags.
- **Layout (5-shelf bookcase)**, intentionally varied, with gaps:
  - **Bottom:** medical and oncology tomes, plus a lying stack.
  - **Shelf 2:** maths, with a leaning Pólya and a lying GEB stack.
  - **Shelf 3:** code and ML, the owner's two proof copies (the `obj_bookshelf_ownbook_1/2` nodes are kept for the main.js slide-out), popular biology and oncology, startups, a black steel bookend, and a terracotta bud vase (the art director's terracotta pop).
  - **Shelf 4:** the Feynman set, astronomy and physics, chess, and a stack of landscape star atlases.
  - **Top shelf:** SF and novels, the philosophy paperbacks between bookends, and Cosmos face-out.
  - **On top of the bookcase:** a 3-book stack.
  - Some books lie flat across the top of upright rows, as students do.
- **Modern bookcase** replaces the dark vintage one.
  - Light flat-sawn oak veneer with cathedral figure (procedural albedo, roughness and normal), 19 mm boards with 1.2 mm bevels, a 3 mm shadow-line setback on the shelves, a recessed kick plinth and a warm-white back.
  - Size: 0.80 x 0.30 x 1.80 m (same footprint as before).
- **Two floating oak wall shelves** (600 x 220 x 28 mm) replace the pipe shelves.
  - **A, above the desk:** the "currently reading" set (probability, Ramsey theory, bioelectricity, pandas and Erdős) plus a lying Deep Work / Atomic Habits stack, and an empty `spot_plant_wallshelf_a` node for the plants artist.
  - **B, above the bike:** running, triathlon and boxing books, a leaning Why We Sleep, a pair of rolled red hand wraps, and a 10K finisher medal hanging over the front edge.
- **Desk stack:** Deep Learning, The Song of the Cell, Linear Algebra Done Right and Zero to One. Flags stick out of the head.

## Files
- **`bookshelf_modern.glb`:** 16,120 tris, 2.71 MB, 5 materials.
  - Spine atlas 2048 (2.08 px/mm, about 0.48 mm per texel), cover atlas 2048, MR maps 1024 and 512.
  - Oak 1024 albedo, with 512 roughness and normal maps. Paper 512.
- **`wall_shelf_a_books.glb`:** 1,940 tris, 0.73 MB.
- **`wall_shelf_b_books.glb`:** 6,392 tris, 0.83 MB.
- **`desk_book_stack.glb`:** 904 tris, 0.34 MB.
- **Totals:** 25.4k tris (budget 40k) and 4.6 MB for all four files. The main shelf alone is under 3 MB. Atlases are per file, so no file carries another file's books.
- `placement.json` gives web coordinates and a room.js snippet. `books_manifest.md` lists every book. `LICENSE.txt`: everything is original, and the fonts are OFL.
- `source/` holds the scripts to rebuild everything: `make_textures.py`, `build.py`, `render.py`, `books_data.py` and `layout_spec.py`. To rebuild, run `python3 make_textures.py && /home/agent/bvenv/bin/python build.py`.
- Cycles previews at 1440x900, 64 spp, AgX: `render_*.png`.
  - **hero:** the site's "Books" camera stop.
  - **spines:** an extreme close-up at 0.4 m.
  - **mid, low, top:** shelf close-ups.
  - **full:** the whole bookcase.
  - **wallA, wallB, desk:** the wall shelves and the desk stack.

## Integration notes
- The `obj_bookshelf_books` name is kept, so the viewer's "books are realtime-lit, not baked" rule and the emissive lift still apply.
- The `obj_bookshelf_ownbook_1/2` names and their bottom-centre origins are kept for main.js.
- The new wood material is `M_bkshelf_oak`, not `M_bookshelf_wood`. daylight.js multiplies `M_bookshelf_wood` by (1.85, 1.55, 1.3), which would turn light oak orange, so I deliberately left it untouched. If the lighting lead wants it in the wood family, add a gentle tint.
- The bookcase origin is the footprint centre. Place it at Blender y = 1.45 (web z = -1.45) so its back touches the wall. The old one was placed at y = 1.6 and sat 15 cm inside the wall. The new one therefore stands 15 cm further into the room. I checked that it does not hit the wardrobe or the window.
- Each GLB has its own atlases, so texture memory is about 2 x 2048² for the shelf plus small 1024 sets. If perf wants less, the shelf cover atlas can drop to 1024 with almost no visible loss (most covers are hidden).
- The books are not baked and are lit in realtime. On mobile the spines are mip-mapped. KTX2 and meshopt can be applied safely: there is no UV1 or lightmap dependency.

## What is weak / not verified (honest)
- **Not yet seen in the web build.** Only the Cycles previews were checked. The realtime look (three.js lighting, the viewer's emissive lift of 0.22 on books) still needs a lead pass.
- **The spines are slightly soft in the 0.4 m close-up.** At the site's Books stop (about 1.4 m) they are crisp and legible. A true macro shot would need two spine atlases (+0.8 MB).
- **Surfaces are clean.** There is no normal map on the books, so embossing, cloth grain relief and jacket scuffs come from albedo and roughness only. There is no dust and no colour fading by shelf height.
- **Physics is approximate.** Books lying across uneven rows rest on the tallest book without tilting. Bookend bases intersect the books standing on them by 1.6 mm (hidden).
- **Covers are simpler than the spines.** The motifs (orbits, cells, grids, code bars) are serviceable, but only Cosmos is shown at hero size.
- **The medal and hand wraps are low-detail props.** The medal is a plain bevelled disc with no relief, and the ribbon is a strip with a stripe.
- **Sizes and editions are representative but not measured.** Spine colours are my own, not the real editions' trade dress, by design (no copying).
- **The owner's two books are placeholders.** They are labelled "Manuscript I / II — Proof", because the real titles are unknown.
