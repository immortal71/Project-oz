# Duet work list (paste one task at a time)

## How every task delivers (paste this with each task)
Repo: github.com/immortal71/Project-oz. Start from branch `portfolio-3d` (NOT main).
Create your own branch named as given in the task (e.g. `duet/figure`). Put ALL files only in the folder given (e.g. `duet/figure/`). Do not edit any other file or folder, do not merge, do not touch `portfolio-3d`.
In that folder include: the files, a `README.md` (what it is, sizes, triangle counts, preview image), and `LICENSE.txt` (author, source URL, licence for every asset). Push the branch. Big files over 50 MB: use Git LFS or give a download link in README instead.

## Shared context (paste with each task)
3D portfolio website: a live, real-time three.js cutaway of a modern student bedroom for a ~20-year-old young man who codes, boxes and runs. Target look: "game-real interior" like GTA V/VI or The Last of Us, premium like a real-estate site. NOT cartoon, NOT low-poly, NOT stylised. Everything modern (post-2015), at a price a student would own. Palette: sage, oat, warm oak, stone, navy. Models: GLB, real-world metres, Y up, front +Z, origin bottom-centre, PBR textures (base colour, normal, roughness) max 1024 px (2048 for hero items). Licences: only CC0 / CC BY / royalty-free that allow a public website. Prefer downloading high-quality existing models and adapting them over building from scratch.

---
### 1. Photoreal young-man figure. Branch `duet/figure`, folder `duet/figure/`
Find and prepare a downloadable photoscan or near-photoscan man, about 20, casual student clothes (hoodie or knit top, jeans or chinos, sneakers), rigged or Mixamo-riggable, under ~60k triangles after decimation. Search Sketchfab (Downloadable + CC BY/CC0), Fab.com free, CGTrader free, RenderPeople free samples, BlenderKit free. Never an older man, never a cartoon or Ready-Player-Me style avatar. Our current one fails: hair looks like a black helmet, skin has no pores.
Deliver: `figure.glb` seated at a desk typing (hips ~0.55 m, hands ~0.80 m high), plus `candidates.md` ranking 3 to 5 options (URL, author, licence, tris, rig, texture res, honest verdict on hair and skin), plus a close-up preview PNG.

### 2. Photoreal bed with real bedding. Branch `duet/bed`, folder `duet/bed/`
The current bed looks cartoonish. Find a photoreal modern bed: simple oak or upholstered low frame, full/double size (about 1.4 x 2.0 m), with realistic bedding: rumpled duvet with real fabric folds, linen or cotton texture with visible weave in the normal map, two pillows, a throw blanket. Lived-in but tidy, like a real-estate photo. Colours sage / oat / white. Under ~50k triangles.
Deliver: `bed.glb`, a preview PNG under warm lamp light, `candidates.md` with the options you considered.

### 3. Modern laptop bag. Branch `duet/laptop-bag`, folder `duet/laptop-bag/`
Replace the current school-style bag with a modern laptop backpack or messenger a student would own (think Bellroy, Peak Design, Herschel style, but unbranded): clean lines, padded laptop sleeve, navy, charcoal or stone fabric, realistic fabric texture, zips and straps. Leaning against a desk, slightly slumped. Under ~20k triangles.
Deliver: `laptop_bag.glb`, a preview PNG.

### 4. Laptop screen showing real code. Branch `duet/laptop-screen`, folder `duet/laptop-screen/`
2048x1280 PNG: VS Code dark theme look-alike, a real, sensible TypeScript/three.js file (scene, camera, lights, GLTFLoader), syntax colours, line numbers, file tree (src/, scene/, assets/), terminal panel with `npm run dev` and a Vite "ready" message on localhost. No real names, emails or tokens. Slightly warm, not pure black.
Deliver: `screen.png` plus the HTML/CSS you rendered it from.

### 5. Handwritten notes and sticky notes. Branch `duet/notes`, folder `duet/notes/`
Four 1024x1024 PNGs (transparent outside the paper): (a) lined A5 page of study notes in blue ballpoint ("Big-O cheat sheet", small sorting diagram, arrows, one crossed-out line); (b) pencil weekly running + boxing plan; (c) three sticky notes (yellow, sage, pink) with short to-dos in marker; (d) torn graph-paper page with a hand-sketched room layout. Use free handwriting fonts (Caveat, Kalam, Shadows Into Light, OFL) with rotation and ink variation so it looks handwritten, plus faint paper grain.
Deliver: the PNGs, a paper-grain normal map, font list with licences.

### 6. Real chess position. Branch `duet/chess`, folder `duet/chess/`
Pick a famous mid-game position (e.g. Kasparov vs Topalov 1999, or a well-known Carlsen game) that looks natural left mid-game on a desk.
Deliver: `position.json` with game name, move number, FEN, a list of {piece, colour, square}, and 2 captured pieces of each colour lying beside the board.

### 7. Lighting reference board. Branch `duet/lighting-refs`, folder `duet/lighting-refs/`
10 to 15 links to photos of real modern student bedrooms and real-estate interiors at golden hour / evening (warm lamps + cool window light), plus 5 GTA V / GTA VI / The Last of Us Part II interior screenshots showing the game-real look. One line each on why the lighting works (key direction, warm/cool contrast, bounce, contact shadows, exposure).
Deliver: `refs.md` with links and notes, and a 5-bullet summary of lighting rules to copy.

---
Order of importance: 1 figure, 2 bed, 3 laptop bag, then 4 to 7. When a branch is pushed, Tell the project assistant and it will check it and merge it into the room.
