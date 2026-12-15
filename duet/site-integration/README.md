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
- **Clickable objects.** Laptop, research notebook, Rubik's cube, whiteboard, bookshelf and both book shelves, wardrobe and bike open an info box with that object's section from `content.js` (no new copy was written). Chess still plays its move and the telescope and window still open their views. Hover shows a pointer. Picking tests bounding boxes first and only ray-casts the triangles of objects the ray passes near, so hover stays cheap.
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

`window.__room.select('laptop')` opens a box from code; `window.__room.objects` lists the clickable keys. The object to section map is `INFO` near the top of `main.js` (swap it for the one from `duet/sections` when that lands).

## Not checked yet

- **Screenshots.** No headless browser could be installed in the build machine used for this branch, so there are no screenshots or recording here. To make them on a machine with Chrome: `npm run build && npm run preview`, then `python tests/shots.py http://localhost:4173/` (edit its `OUT` path first).
- **60 fps on a mid laptop** is designed for (pixel-ratio fallback, box-first picking, no new passes) but not measured on real hardware.
- The viewer's post-processing (GTAO, bloom, colour grade) was not brought into the main site, because GTAO alone would cost the 60 fps target on mid laptops.
- `envelope.glb` is loaded by the viewer but still not placed on the main site (open item 2 in AGENTS.md).
