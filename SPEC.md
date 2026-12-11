# 3D Portfolio Room: shared spec for every object agent

Read this whole file before touching Blender. Every agent builds ONE object to this spec.

## The project
A scroll-driven 3D portfolio website (Three.js + GSAP later). Scene: a young Nepali man (20) coding at 2 AM in his small bedroom. One wall is missing like a movie set; stairs go down from the open side. Every object stands for one of his real accomplishments, so it must be recognisable and believable at a glance.

Concept shots (the art direction, look at the ones for your object): `/home/oz/project-oz/refs/`
- 01 behind the head, 02 laptop lid stickers, 03 desk close-up (cube, flatworm jar, chess), 04 whiteboard,
  05 telescope + window, 06 bookshelf + dresser + bike, 07 cut-away room + stairs (THE layout reference),
  11 future city outside the window. (08 and 10 are rejected versions, ignore them.)

## Target look: realistic, not stylized
The concept shots are stylized, but the build is REALISTIC PBR, like a well-lit film set: real proportions, real materials, real wear. Think a Pixar-quality set dressed by a props department, rendered as photoreal. Lighting is warm desk lamp (about 3000K) against cool blue window light.

## Tools
- Blender 5.0.1 headless: run scripts with `python your_script.py` (it is `import bpy`, no GUI). Write your build as a reproducible script `build.py` in your object folder.
- Shared preview renderer: `/home/oz/project-oz/tools/preview.py` (`render_previews(objs, out_dir)`, `export_glb(objs, path)`). Use it so every object is judged under the same light. Do not change it; copy and adapt in your own folder if you must.
- Machine: 2 CPU cores, 7 GB RAM, shared by ~12 agents. Keep test renders small (the tool uses 640x360, 48 samples, 1 thread). Never render above 960x540 or 96 samples. Don't run more than one render at a time yourself.
- Python packages: pip/uv work (`VIRTUAL_ENV=/home/oz/bl uv pip install X`). PIL is available in system python3 for generating textures.

## Network: what you can and cannot reach
- REACHABLE: github.com / raw.githubusercontent.com (git clone, sparse checkout), PyPI, npm.
- BLOCKED (do not retry, do not look for mirrors of these): polyhaven, ambientcg, sketchfab, kenney, quaternius, makehumancommunity.org, blenderkit, rcsb. If a host is refused, move on.
- Already cloned, use these first:
  - `/home/oz/project-oz/assets_cache/threejs/examples/models/gltf/` (three.js repo, MIT/CC models): CarbonFrameBike.glb, AnisotropyBarnLamp.glb, SheenChair.glb, coffeeMug.glb (has a three.js logo, replace it), LeePerrySmith/ (3D-scanned real male head, CC-BY), facecap.glb (face with blendshapes), Michelle.glb, Xbot.glb, Soldier.glb, readyplayer.me.glb (rigged humans), steampunk_camera.glb, ...
  - `/home/oz/project-oz/assets_cache/khronos/` (KhronosGroup/glTF-Sample-Assets, sparse). Add folders with `cd .../khronos && git sparse-checkout add Models/<Name>`. Full list: `git ls-tree -d --name-only HEAD Models/`. Has ABeautifulGame (photoreal chess set), and many more (lamps, plants, bottles, etc).
- Other GitHub sources worth checking for your object: makehumancommunity/makehuman and makehumancommunity/mpfb2 (CC0 human base mesh and targets, if the data is in the repo), any repo that hosts CC0/CC-BY glTF or OBJ models. Check the LICENSE before using. Prefer CC0, then CC-BY (needs credit), then MIT. No "non-commercial" or unclear licenses.
- If nothing usable exists, MODEL IT in bpy. Most props here (cube, whiteboard, books, dresser, desk, stairs, window) are simple shapes where realism comes from bevels, proportions, materials and wear, not from a download.

## Units, orientation, budgets
- Meters, real-world scale. +Z up. Object origin at the bottom-center of its footprint (so it sits on the floor/desk at z=0).
- Apply all transforms before export. Name objects `obj_<name>_<part>`, materials `M_<name>_<part>`.
- Web budgets (it ships to a browser): hero props <= 40k triangles, small props <= 8k, the avatar <= 60k, the room shell <= 30k. Textures 1K by default, 2K only for hero surfaces (laptop lid, whiteboard, face). Use decimate/remesh if a downloaded asset is heavier.
- Textures you generate: save as PNG/JPG next to your build, pack them into the GLB on export.

## Anti-slop rules (the reason this file exists)
Slop = the generic look of default 3D: perfect edges, uniform plastic, floating objects, wrong scale, everything clean and centred. Avoid all of it:
1. Real dimensions. Look them up or use the table below. A wrong scale reads as fake instantly.
2. Bevel every hard edge (1 to 3 mm on furniture, 0.3 to 1 mm on small props). Nothing real has a perfect 90 degree edge; bevels catch the light.
3. Physically correct materials: metals metallic=1 with roughness 0.15 to 0.5; wood/paint/plastic metallic=0. Roughness is never a single flat value on a large surface: drive it with a subtle noise or grunge texture.
4. Imperfection with restraint: slight wear on edges and handles, fingerprints/smudges on glossy surfaces, faint dust on top faces, small asymmetry, objects rotated a few degrees off-axis. Subtle, not dirty.
5. Contact: things rest ON surfaces with no gap and no intersection. Check with a close-up render.
6. Skin, wax, paper, cloth, liquids: use the right shading (subsurface for skin, translucency for paper edges, sheen for fabric, transmission and IOR for glass and water).
7. No default grey material anywhere. No pure black (#000) or pure white (#FFF) albedo; real albedo sits roughly between 0.03 and 0.9.
8. Text and logos must be real and correct (see your object brief). No AI-gibberish text. Generate texture text with PIL using a real font.
9. Self-critique pass: after your first render, write down the 3 things that look most fake, fix them, render again. Repeat at least twice. Put the before/after notes in NOTES.md.
10. Compare your render side by side with the concept shot for your object. Shape language and colour should match the concept; realism should beat it.

## Reference dimensions (meters)
desk 1.2 x 0.6, top at 0.75 | desk chair seat 0.45 high | laptop 0.31 x 0.22 x 0.016, screen 14 inch | Rubik's cube 0.057 | coffee mug 0.095 tall | chessboard 0.40 square, king 0.09 tall (tournament size) | desk lamp arm reach 0.45 | whiteboard 1.2 x 0.9, bottom edge 0.9 above floor | telescope tube 0.9 long, 0.1 dia, tripod 1.2 | bookshelf 0.8 w x 0.3 d x 1.8 h | dresser 0.8 w x 0.45 d x 0.9 h | road bike 1.7 long, wheel 0.68 dia | bed 0.9 x 1.9, 0.45 high | room 3.6 x 3.2, ceiling 2.7 | stair step 0.28 deep x 0.18 rise x 0.9 wide | window 1.0 w x 1.2 h, sill at 0.9

## Deliverables (in `/home/oz/project-oz/objects/<your_name>/`)
- `build.py` (rebuilds the object from scratch, idempotent), `<name>.blend`, `<name>.glb`
- `preview_front.png`, `preview_34.png`, `preview_detail.png` from the shared renderer (final versions)
- `SOURCES.md`: every downloaded asset with URL, author, licence, and what credit is required
- `NOTES.md`: triangle count, texture sizes, what you fixed in the self-critique passes, and an honest list of what still looks weak
- Your final report back: 5 lines max, the paths above, triangle count, and the weakest part.
