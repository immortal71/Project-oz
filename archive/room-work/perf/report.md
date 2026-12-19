# Web performance audit (folder: perf, read-only on code)

Scope: three.js site in `web/` (copy at /home/agent/work/w_perf, no source edits; test outputs in /home/agent/work/perf_tools). Budget: 25 MB (SPEC.md). Measurements: `npm run build` (prod), a headless Chromium probe on the dev server (swiftshader, counts are deterministic, timings are not), and runtime injection experiments that change only the in-memory scene. Frame numbers are averages over 15 to 30 frames at the opening camera position, not at every scroll stop.

## 1. Budget status

| Measure | Size | Verdict |
|---|---|---|
| First-load download (24 GLB + bake + data + JS + CSS + used fonts) | about 16.2 MB (15.6 MB with gzip JS) | Under 25 MB |
| Deployed `dist/` as built today | 41 MB | Over 25 MB |
| `public/` total | 40.7 MB | Over 25 MB |
| Dist without the 30 `.txt` copies and the 5 unused GLBs | about 15.6 MB | Under 25 MB |

Breakdown of the 16 MB first load:
- 24 GLBs loaded by `src/main.js` (`FILES`) and `src/room.js` (`NEW_FILES`): 11.52 MB. Textures are 67.7% of those bytes.
- Bake: 3 lightmap WebP (1.59 MB) + `proxy.bin` (1.15 MB) + `proxy_bed.bin` (1.00 MB), about 3.7 MB.
- JS: `index-*.js` 766 KB raw, 220 KB gzip. CSS 17 KB. Fonts 0.13 MB (woff2 subset actually requested).
- `data/*.json`: 12 KB.

Not downloaded by the site, but shipped in `dist/`:
- `public/models/*.glb.txt` (25 files, 22.06 MB in total with `env/night.hdr.txt`). These are base64 copies written by `web/scripts/assets.mjs` (line 45) for `viewer/viewer.js` only.
- Unused GLBs: `envelope.glb`, `chair.glb`, `specimen_jar.glb`, `bike.glb`, `avatar.glb` (3.36 MB). No code path references them. `main.js` loads `person.glb` and `room.js` loads `road_bike.glb`.
- Both `.woff` and `.woff2` fonts are emitted (0.35 MB + 0.31 MB). Modern browsers only fetch the woff2.

## 2. Compression check

- Geometry: meshopt is in use on every GLB (`EXT_meshopt_compression`, `MeshoptDecoder` registered in `main.js` line 124). Quantization is on.
- Textures: WebP only (`EXT_texture_webp`). No KTX2 (`KHR_texture_basisu` absent everywhere).
- Draco: not used (no `KHR_draco_mesh_compression` anywhere, no DRACOLoader in `src/`).
- Bake data: raw float `.bin`, no compression.
- Important caveat: WebP cuts download size but is decoded to RGBA on the GPU, so it does nothing for GPU memory. Header-based estimate: the 159 textures in the loaded GLBs need about 750 MB of GPU memory (1.33x for mips). That is the largest mobile risk in the project.

## 3. Big models (triangles and size)

| File | Tris | Size | Notes |
|---|---|---|---|
| school_bag.glb | 101,824 | 435 KB | No textures. Over the small-prop budget (8k) by 12x. |
| road_bike.glb | 91,265 | 1.71 MB | 13 textures at 1024. Hero budget is 40k. |
| platform_bed.glb | 32,199 | 305 KB | 3 textures at 1024. Over the small-prop budget. |
| room.glb | 22,292 | 2.96 MB | Shell, within the 30k budget. |
| chess.glb | 18,312 | 1.47 MB | 29 textures at 1024 (about 152 MB GPU estimate). |
| dresser.glb | 12,794 | 205 KB | Within budget. |
| laptop.glb | 12,456 | 430 KB | Hero, 2K textures, as allowed. |
| telescope.glb | 12,672 | 101 KB | Within budget. |
| person.glb (avatar) | 15,111 | 482 KB | Within the 60k avatar budget. |

## 4. Runtime cost (measured, desktop 960x540, DPR 1)

Baseline, opening camera:
- 1,696 draw calls per frame and 1.60 M triangles per frame.
- 390 visible shadow casters, 4 shadow-casting lights.

Cumulative experiments (runtime only):

| Step | Draw calls/frame | Triangles/frame |
|---|---|---|
| Baseline | 1,696 | 1,604,350 |
| Night-rig shadows off (zero-intensity lights still render shadow maps) | 1,013 | 873,528 |
| + bag hidden | 1,010 | 669,992 |
| + bike hidden | 992 | 487,395 |
| + contact shadow off (changes the look, not free) | 631 | 305,540 |

Mobile (390x844, DPR 3 capped to 1.5), baseline: 220 draw calls per frame and 103k triangles per frame, 30 casters, 2 shadow passes (lamp spot 512 and sun 1024). No post-processing: there is no EffectComposer, bloom, SSAO or similar in `src/`. The cost is one AgX tone-mapping shader and a one-time PMREM environment.

## 5. Top 8 savings, ranked

Impact is measured or estimated as noted. Items 1 to 4 are zero visual change or verified asset changes.

1. **Remove the 30 `.txt` base64 copies and 5 unused GLBs from `dist/`.** Saves 22.06 MB + 3.36 MB of deployed size, no change in download. This is the only item that brings dist under 25 MB. Change the writer in `web/scripts/assets.mjs` (line 45, `fs.writeFileSync(\`${dst}.txt\` ...)`) to write into `web/viewer/` instead of `public/`, and run `rm web/public/models/{envelope,chair,specimen_jar,bike,avatar}.glb* web/public/env/night.hdr.txt` (after moving the `.txt` files into the viewer folder). Also drop the `.woff` fallbacks.

2. **Turn off shadow casting on the night-rig lights when DAY is on.** `daylight()` sets every existing light to intensity 0, but `lampSpot` (1024, or 512 on mobile) and `windowLight` (1024) keep `castShadow = true`, so three.js still renders their shadow maps. Measured: 1,696 to 1,013 draw calls per frame (-40%) and 1.60 M to 0.87 M triangles per frame (-46%). Zero visual change because the intensity is already 0. Exact change in `web/src/daylight.js`, line 'scene.traverse((o) => { if (o.isLight) o.intensity = 0; });':
   ```js
   scene.traverse((o) => { if (o.isLight) { o.intensity = 0; o.castShadow = false; } });
   ```
   (The traverse runs before the new sun and contact lights are added, so they are not affected.)

3. **Decimate school_bag.glb (101,824 tris, untextured).** Test run gave 10,173 tris and 70 KB (from 435 KB). Target is 8k, so use ratio 0.065. Measured per frame: about 200k triangles removed (bag hidden: 873k to 670k). Command (CLI is already a devDependency):
   ```
   node web/node_modules/@gltf-transform/cli/bin/cli.js optimize objects/<bag>/school_bag.glb bag.glb --simplify true --weld true --simplify-ratio 0.065 --simplify-error 0.01 --compress meshopt --texture-compress webp
   ```
   Then copy into `public/models/` and verify it visually against the render.

4. **Decimate road_bike.glb (91,265 tris, 1.71 MB).** Test run at ratio 0.45 and error 0.005 gave 52,903 tris and 1.01 MB. To reach the 40k hero budget, use ratio 0.35 or error 0.01. Measured per frame: about 183k triangles removed (bike hidden: 670k to 487k). Command:
   ```
   node web/node_modules/@gltf-transform/cli/bin/cli.js optimize objects/<bike>/road_bike.glb bike.glb --simplify true --weld true --simplify-ratio 0.35 --simplify-error 0.01 --compress meshopt --texture-compress webp --texture-size 512
   ```
   Estimated download saving 0.7 MB, GPU textures from about 72 MB to about 18 MB.

5. **Downscale non-hero textures from 1024 to 512.** Chess (29 textures, about 152 MB GPU estimate), shelf_books_a and shelf_books_b (12 textures each, about 67 MB each), and the bike. In `scripts/assets.mjs`, the size is `BIG.has(f) ? '2048' : '1024'`. Add a SMALL set at 512 for these files, e.g. `--texture-size 512`. Test run on chess: 1.47 MB to 0.86 MB. Estimated: about 2 MB of download and about 450 MB of GPU memory. Caveat: the test chess output showed a triangle count that did not match the original (27.5k vs 18.3k). Not investigated. Verify chess geometry before using it.

6. **Compress the bake proxies.** `proxy.bin` (1.15 MB) and `proxy_bed.bin` (1.00 MB) are raw float data loaded at runtime by `src/bake.js` (`loadProxy`). Two options: (a) serve `.bin` and `.json` with brotli or gzip, expected about -40 to -50%, roughly 1 MB saved, with no code change; (b) quantize positions, normals and UVs to Float16 or Int16 in `tools/bake_lightmaps.py` (about -50%). Option (a) first.

7. **Lower the shadow map and pixel-ratio cost on desktop.** Sun shadow is 2048 (`daylight.js` line 82) and covers 8.8 m, so it is about 8.6 mm per texel at 1024 vs 4.3 mm at 2048. Dropping to 1024 saves about 12 MB of depth buffer and roughly a quarter of the sun pass fill cost. The pixel ratio cap is 1.75 on desktop (`main.js` line 39). At 1440x900 on a DPR 2 screen, the 1.75 cap renders about 2520x1575 (3.97 M pixels), vs about 2.03 M pixels at a 1.25 cap. Dynamic resolution (drop to 1.25 when frame time is above budget) is the safer version. Not measured for fill cost, so treat as an estimate and verify visually.

8. **Move colour textures to KTX2 (Basis) if mobile GPU memory is a problem.** The loaded GLBs need about 750 MB of GPU memory from WebP textures (estimate, header-based). KTX2 with UASTC or ETC1S on the colour maps would cut that roughly 4 to 6 times. This is a larger tooling change (toktx plus `KHR_texture_basisu` and `KTX2Loader`). Draco is not worth it: 68% of GLB bytes are textures, and the geometry is already meshopt-quantized.

Also noted (not ranked): the main loop calls `renderer.render` every frame even when the scene is static (`main.js` line 745). A dirty-flag skip would save battery on mobile. The production build loads 17 files from `data/model_urls.json` (hosted `/_blob/` copies), not from `public/models`. Those hosted sizes could not be checked here, so the 16 MB figure assumes the local files match.

## 6. Commands used

- Triangle, texture and extension stats: `python3 -I /home/agent/work/perf_tools/glbstat.py <files>` (copy in `perf/tools/glbstat.py`).
- Runtime probes: `node perf/tools/probe.mjs <label> <w> <h> d|m` and `node perf/tools/exp.mjs <w> <h> d` (need `vite --port 5197` in a copy of wBase/web; playwright at /opt/node22).
- Prod build: `npx vite build --outDir <dir>` in the copy (`dist` total 41 MB, JS 766 KB raw / 220 KB gzip).

## Memory note

No memory was read or used for this task.
