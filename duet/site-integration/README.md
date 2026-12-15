# Site integration: the room as the main site's hero

Branch `duet/site-integration` (off `portfolio-3d`). Files changed: `web/index.html`, `web/src/main.js`, `web/src/style.css`. `web/viewer/viewer.js` is untouched: the main site and the viewer already build the same room from `web/src/room.js`, so main.js needed nothing exported from the viewer.

## Run

```
cd web
npm install
npm run assets      # builds web/public/models from objects/*/*.glb (gitignored, 14.9 MB)
npm run dev         # http://localhost:5173
npm run build       # dist/
```

## What changed

- **Lazy hero.** `index.html` now paints the hero (name + loading bar) with only a 2.5 KB script. The 3D chunk (three.js, GSAP, the scene, 765 KB / 219 KB gzip) is fetched with `import()` once the page has loaded and the browser is idle. `style.css` is linked from the HTML so the hero is styled before that chunk arrives. Browsers without WebGL 2 get a plain message instead of a blank screen.
- **Loading bar.** The bar fills by model bytes (weights from `public/data/manifest.json`), has `role="progressbar"` with `aria-valuenow`, and fades out when the scene is compiled.
- **Scroll camera stops.** Unchanged from `portfolio-3d`: the 14 stops in `STOPS` (main.js), GSAP ScrollTrigger scrub, snap to the nearest stop, arrow keys / PageUp / PageDown / number keys, and the right-hand stop rail.
- **The 8 objects that count** (from `duet/sections/sections.json`): laptop (Projects), research notebook (Research), chessboard (Problem solving, still plays its move too), whiteboard (Learning), bookshelf and both book shelves (Reading), wardrobe doors and boxing gear (Discipline), the medal inside the wardrobe (Achievements, reachable once the doors open at the wardrobe stop) and the envelope on the desk (Contact). The envelope is now loaded and placed on the main site. Bike and cube also open their stop text but do not count. Achievements and Contact reuse lines already in `content.js`; no new copy. Telescope and window still open their views.
- **Progress** (`duet/progress`): when `duet/progress/progress.js` is in the repo, main.js loads it with `import.meta.glob`, so this branch builds before that branch is merged. It uses the 8 ids above (not progress.js's placeholder list), mounts the "Explored n/8" counter and the check marks over found objects, and opens the Contact box when the last one is found. Tested by building and serving with that folder checked out.
- **Fonts** (`duet/fonts` option 1): Archivo Expanded for headings, Geist for body, Geist Mono for labels, linked from Google Fonts in `index.html`. The old `@fontsource` Literata and Barlow imports are gone from main.js (the packages are still in package.json, unused).
- **Placeholder info box.** A plain glass panel in the room palette (`#infobox`), 220 ms fade, closes on Esc, on its Close button, on a click on empty space, or when you scroll on to another stop. Bottom sheet on phones.
- **Frame budget.** Every second the loop checks average frame time. Over 18 ms it lowers the pixel ratio in 0.25 steps down to 1; after 3 seconds under 13 ms it steps back up. Current values are in `window.__room.perf`.

## Hook for the game-UI info box (duet/ui-spec)

Either replace the box:

```js
addEventListener('room:ready', () => {
  window.__room.setInfoBox({
    open(detail) { /* detail = { key, section, title, body: [..], links: [{label, href}] } */ },
    close() {},
  });
});
```

or keep the placeholder off for one click by listening to the cancelable event:

```js
addEventListener('room:select', (e) => { e.preventDefault(); myBox.show(e.detail); });
addEventListener('room:deselect', () => myBox.hide());
```

`window.__room.select('laptop')` opens a box from code; `window.__room.objects` lists the 8 ids and `window.__room.progress` is the progress object once loaded. The map is `SECTIONS` in `main.js`.

## Not checked yet

- **Screenshots.** No headless browser could be installed in the build machine used for this branch, so there are no screenshots or recording here. To make them on a machine with Chrome: `npm run build && npm run preview`, then `python tests/shots.py http://localhost:4173/` (edit its `OUT` path first).
- **60 fps on a mid laptop** is designed for (pixel-ratio fallback, box-first picking, no new passes) but not measured on real hardware.
- The viewer's post-processing (GTAO, bloom, colour grade) was not brought into the main site, because GTAO alone would cost the 60 fps target on mid laptops.
- In a production build the two chimes from `duet/progress/sounds/` are not copied into `dist/`, because progress.js builds their URLs at run time. Copy them to `web/public/sounds/` and pass `sounds` to `createProgress` at merge, or the counter works silently.
- The camera moves and reveal animations in sections.json (flap opening, medal swing, etc.) are not wired; clicks open the box at the current stop.
