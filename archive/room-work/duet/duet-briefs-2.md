# Duet work list 2 (paste one task at a time)

## How every task delivers (paste with each task)
Repo: github.com/immortal71/Project-oz. Branch off `portfolio-3d` (NOT main). Use the branch and folder named in the task. Only touch that folder (tasks 10 and 12 may also edit the files they name). Do not merge, do not push to `portfolio-3d`. Include `README.md` (what, sizes, tris, preview PNG) and `LICENSE.txt` (author, URL, licence per asset). Push the branch. Time box: finish in 20 minutes; ship the best version you have rather than nothing.

## Shared context (paste with each task)
3D portfolio site: a live three.js cutaway of a modern student bedroom for a ~20-year-old young man who codes, boxes and runs. Look: "game-real interior" (GTA V/VI, The Last of Us), premium like a real-estate site. Not cartoon, not low-poly. Modern (post-2015), student price, palette sage / oat / warm oak / stone / navy. GLB, metres, Y up, front +Z, origin bottom-centre, PBR, textures max 1024 (2048 hero). Licences CC0 / CC BY / public domain only. Art and images must be real downloaded files, never AI-generated. Room viewer: `web/viewer/viewer.js`. Main scroll site: `web/src/main.js`, `web/index.html`, `web/src/style.css`.

Already being done elsewhere, SKIP: screens, outside window view, back wall colour/grade, quote poster, figure.

---
### 8. Compress the bed. Branch `duet/bed-lite`, folder `duet/bed-lite/`
The merged `duet/bed` GLB is 20.5 MB, too big for the web. Make `bed.glb` under 3 MB with no visible loss at room distance: Draco or meshopt geometry, KTX2/WebP or JPEG textures at 1024 (2048 base colour only if needed), decimate hidden underside, merge materials. Keep the fabric folds and weave normal. Deliver the GLB, before/after preview PNGs and a size/tri table.

### 9. Real laptop backpack. Branch `duet/laptop-bag-2`, folder `duet/laptop-bag-2/`
The room still shows a duffel. Deliver a downloaded, photoreal modern laptop BACKPACK (not duffel, not school bag): clean roll-top or zip-top, navy/charcoal/stone, padded straps, under 20k tris, under 1.5 MB, leaning against the desk leg. Deliver GLB, preview, `placement.json` (position near desk, web coords).

### 10. Hero prop detail pass. Branch `duet/hero-props`, folder `duet/hero-props/`
Upgrade the 5 props the camera sees closest on the desk: laptop body, mouse, mug, phone, desk lamp. For each, find a better CC0/CC BY model (Poly Haven, Sketchfab, BlenderKit free) or improve materials (bevels, roughness variation, fingerprints/smudge on screens, real logo-free detail). Each under 10k tris and 1 MB. Deliver GLBs plus a side-by-side preview sheet.

### 11. Game-UI info box spec. Branch `duet/ui-spec`, folder `duet/ui-spec/`
Design the info boxes that pop up when a visitor clicks an object (like a premium game HUD, e.g. GTA VI menus, Death Stranding, Forza). Deliver `ui-spec.md` + a working `infobox.html` demo: glassy panel style, corner brackets or clean frame, enter/exit animation (CSS only, under 300 ms), title, tag line, 2-3 bullet stats, a CTA button, close on Esc. Colours from the room palette. Must work on mobile.

### 12. Font pairing. Branch `duet/fonts`, folder `duet/fonts/`
Pick a display + body + mono trio of free web fonts (Google Fonts / OFL) that feel like a premium modern game UI, not generic. Give 3 options ranked, with a specimen HTML page showing headings, body text, numbers and code for each. Deliver `fonts.md` (names, licences, CSS import lines, sizes/weights for H1, H2, body, label, mono) and `specimen.html`.

### 13. Object-to-section map. Branch `duet/sections`, folder `duet/sections/`
Write `sections.md`: which room object opens which portfolio section (e.g. laptop = Projects, bookshelf = Reading/Skills, boxing gloves = Discipline/About, running medal = Achievements, chessboard = Problem solving, window = Contact, notes = Blog). For each: hover hint text (max 6 words), camera move (target, distance, duration), info box content outline, and the reveal animation. Read `CONTENT.md` and `SPEC.md` in the repo for the real section content.

### 14. Progress / score feel. Branch `duet/progress`, folder `duet/progress/`
Design a light game feel without being childish: "explored 3/8" counter, small unlock chime (CC0 sound, under 30 KB), a subtle checkmark on visited objects, and a finale (e.g. all found -> contact card unlocks). Deliver `progress.md` + `progress.js` (plain ES module, no dependencies, saves to localStorage, emits events) + the sound file with licence.

### 15. Put the room into the main scroll site. Branch `duet/site-integration`, may edit `web/src/main.js`, `web/index.html`, `web/src/style.css`, plus folder `duet/site-integration/`
Today the room lives only in `web/viewer/`. Make the main site load the room as its hero: lazy-load the viewer scene into the hero section, scroll drives the camera through stops, clicking objects opens the info box (use a simple placeholder box if task 11 isn't merged yet), keep 60 fps on a mid laptop, show a loading progress bar. Do not change `web/viewer/viewer.js` behaviour except to export what main.js needs. Deliver the branch plus `duet/site-integration/README.md` with how to run (`npm run dev`) and a screen recording or screenshots.

---
Order: 8, 9, 15, 11, 13, 12, 14, 10. Tell the project assistant when each branch is pushed; it will review and merge.
