# Technical artist review (lead team)

## 1. Bake pipeline: honest assessment
The proxy-triangle matcher (src/bake.js, TOL 3 cm) is the main source of "cheap" artefacts. all1.png shows dark translucent rectangles on the floor under the rug, the chair and the sun patch. The rug is under 3 cm above the floor, so floor triangles grab its UVs. The window seam lines, the inset and lintel hacks and the proxy self-shadow share one fault: UVs are guessed at runtime, not authored. The proxies also cost 2.15 MB and load-time matching.
**Recommendation:** export lightmap UVs as glTF TEXCOORD_1 from Blender.
1. In bake_lightmaps2.py, keep the `lightmap` UV layer on the full-resolution meshes (no proxy decimation for shipped meshes). Use Lightmap Pack or Smart UV with a 4 px margin.
2. Bake, then export every baked object as a GLB with UV0 (albedo) and UV1 (lightmap). The .blend still has the old bed and wardrobe: put the web models in it first.
3. Run gltf-transform with meshopt only. Do not weld or simplify after the bake, because that destroys UV1.
4. In bake.js, replace matching with `m.lightMap = atlas; m.lightMap.channel = 1` (three r170 supports this). Delete proxies, TOL, insetFor and the lintel patch.

## 2. Integration risks (wAll was merged by hand)
- tools/bake_lightmaps.py is identical to bake_lightmaps2.py. Keep one copy.
- The `bed` atlas plus proxy_bed.bin (1 MB) is still shipped, but the viewer now excludes the bed from baking. That is dead weight.
- person.glb was overwritten by the figure. avatar.glb is still unused.
- main.js has `fitWardrobe` disabled (models2), so the wardrobe doors and training gear are dead code.
- Grading, lighting2 (sunGain, fl, ao, contactBlobs) and materials all push floor and wall brightness. They were tuned separately, so their effects stack (floor x1.18, sunGain and brighter albedo).
- Freeze the URL-parameter values as constants.

**Branch plan** (portfolio-3d, local commits only; nothing is pushed until the owner approves):
1. `bake: lightmap pipeline + assets`
2. `materials: oak/plaster/rug/linen textures`
3. `models: bed, wardrobe, figure` (with CREDITS)
4. `lighting: daylight haze, floor, contact`
5. `viewer: grading + composition`
6. `perf: drop .txt/unused GLBs, decimate`

Render after each commit.

## 3. Re-bake triggers
A change to the bed, the wardrobe or the figure moves occluders. Re-bake the **shell** (floor contact shadow, wall bounce, sun patch) and the **furn** atlas (desk and chair near the figure). Bake the figure as an occluder only; it stays realtime-lit because it is animated. Bake the bed and wardrobe themselves into furn once they come from the .blend. Moving a small prop (bag, bike) needs only a shell re-bake, or the contact blob as an interim fix.

## 4. Budget
- Decimate school_bag to about 8k tris (ratio 0.065) and road_bike to 40k or fewer at 512 px.
- Downscale chess and book textures to 512.
- Stop writing the .txt base64 copies into public/ (scripts/assets.mjs:45). That saves 22 MB in dist. Remove the 5 unused GLBs.
- Use KTX2 (ETC1S for albedo, UASTC for normals) to cut GPU memory from about 750 MB to about 150 MB. Use meshopt for geometry.
- Ship lightmaps as KTX2 or WebP at 2048, with a 1024 set for mobile.
- **Mobile:** DPR 1.25, no GTAO or bloom (grade pass only), no realtime shadows (the bake covers them), half-resolution lightmaps.

## 5. Main scroll site parity
main.js has no bake and no composer. Move the viewer's setup into a shared `src/look.js` imported by both entry points: applyBake, the composer (GTAO, bloom, grade), the exposure and tint constants, and contactBlobs. Gate it on a quality tier (desktop full, mobile lite), and turn off night-rig shadow casting (perf item 2).

## 6. Regression checklist (every round)
- Viewer hero at 1440x900, 16:10, 16:9 and 390x844: `?` defaults, `?bake=0`, and the night view.
- Main site scroll stops 00 to 13 at 1280x720 and in portrait.
- Diff against blender/render3.png using the grading 9-region script. Target mean delta ≤ 9.
- Check for no floor patches, seams, floating props or black books.
- Console: zero errors or warnings (capture with Playwright `page.on('console')` and `pageerror`). bakeStats should show skipped = expected only.
- `npm run build`: dist under 25 MB, first load under 16 MB. Report draw calls and tris from perf/tools/probe.mjs.
- Do one real-GPU check; SwiftShader alone is not a sign-off.
