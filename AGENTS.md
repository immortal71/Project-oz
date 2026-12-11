# 3D portfolio room: handoff for the coding agent

Owner: Aashish "Rudra" Kharel (GitHub immortal71). Commit only as him. No AI co-author, contributor or attribution lines anywhere, and do not use AI product names in files or commit messages.

## Paths
This repo root is the project root. Build scripts were written with the absolute root `/home/oz/project-oz` and `python` meaning a Python 3.11 env with `bpy` (Blender 5.x) installed. Replace `/home/oz/project-oz` with this repo's local path (or make the scripts use a path relative to their own file) before running them.

## Private files not in this public repo
The owner's face photos (`refs/face/`) are kept out of the public repo. They are in the local copy at `C:\Users\TES\Documents\portfolio-3d` (unpack it with `unpack.bat` there; they end up in `portfolio3d\refs\face\`). Copy that folder into `refs/face/` locally and keep it in `.gitignore`.

## Layout
- `SPEC.md`: shared rules for every 3D object (scale, budgets, anti-slop rules, deliverables). Read first.
- `CONTENT.md`: every fact the site may say. Do not invent others. Never mention GPA, University of the People, IIT Madras, or any co-founder.
- `objects/<name>/`: one folder per object, each with `build.py` (Blender bpy script), `.blend`, `.glb`, previews, `NOTES.md` (honest weak points), `SOURCES.md` (licences).
- `objects/room/layout.json`: world positions for every object (+Z up, meters). glTF is Y-up: pos_gltf = (x, z, -y).
- `tools/preview.py`, `tools/assemble.py`: shared preview renderer and full-room assembly/render.
- `refs/`: concept art (01..11) and `refs/face/` (owner's photos; private, do not publish elsewhere).
- `web/`: the site (Vite + three.js r170 + GSAP). `npm install`, then `npm run assets` (re-imports and compresses objects/*/*.glb into web/public/models), `npm run dev` or `npm run build`.
  Stubs to replace: `web/src/views/starView.js` and `web/src/views/cityView.js` (interface: `create*View({renderer, container})` -> `{open, close, update(dt), dispose, scene, camera}`). The owner has these two files from Duet.
- Blender scripts were run with Blender 5.0.1 (`pip install bpy` on Python 3.11 works headless). Install Blender 5.x or the bpy wheel to rebuild objects.

## Live preview
A private hosted copy exists at the owner's the hosting site artifact "Aashish Kharel, 2 AM in Kathmandu". Its models load from asset URLs listed in `web/public/data/model_urls.json`; for local runs delete that file so models load from `web/public/models/`.

## Open work, in priority order
1. Avatar face: the code-modelled head does not look like him. Plan: generate a textured 3D head from `refs/face/front_curly_hair.jpg` with an image-to-3D model (Hunyuan3D / TRELLIS on Hugging Face), then fit it onto `objects/avatar` (keep the curly hair, rig and hoodie). Until then the site keeps camera angles that hide the face.
2. Add to the site: `objects/desk_props/envelope.glb` (layout key `envelope`), the pennant hook and arcade marquee are already in room.glb.
3. Drop in the Duet `starView.js` / `cityView.js`.
4. Polish list from each objects/*/NOTES.md (chess ebony too light under preview light, worm hard to see in jar, bike derailleurs basic, tread texture repeats).
5. Confirm with the owner how to word the Michael Levin relationship (CONTENT.md currently says "inspired by").
