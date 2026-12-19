# Lighting Director review (merged2/all1 vs blender/render3)

## 1. Score: 4/10
Measured as sRGB means on approximate matched regions:
- **Key/fill is inverted.** Sun patch 132 vs open floor 145 (render3: 185 vs 116). Target is about 1.6x.
- **Fill is washed out.** Walls and floor are +20-30 too bright. AAA interiors keep the sky fill at 1/4-1/6 of the sun.
- **No warm bounce** from the oak onto the lower walls and bed.
- **Sun too orange and soft.** It is 0xffe2b8 (about 4300K). Use 5600K and a 0.5° sun angle for crisp mullion shadows.
- **Missing:** window glow (the sky card reads as a painting), a light shaft (haze 0.035 is effectively off), window reflection on the floor, bloom on the pane, contact shadows under the props.
- **AO is broken** (see 2).

## 2. Dark floor rectangles: root cause
The cause is **GTAOPass**. contactBlobs, the lightmap and the shadow frustum are not involved. Tested on a scratch copy (/tmp/wLD); wAll was not touched.
- Rectangle persists with: `blobs=0`, `bake=0`, haze/avatar hidden, all shadow maps off, near=0.5, oak textures stripped, the floor swapped for a fresh tessellated plane.
- Rectangle disappears only with `gtao.enabled=false` (lead/ld_gtao_off_vs_on.png).
- GTAO `OUTPUT.AO` = 0 in a world-anchored quad (x -1.3..1.0, z -1.6..0) **with only obj_room_floor visible** (lead/ld_gtao_floor_only.png). So it is a GTAO depth-reconstruction failure on the far floor, not a scene object.
- Seen in SwiftShader. Not yet checked on a real GPU.
- Secondary: GTAOPass only hides points and lines, so the haze planes and blob quads enter its G-buffer.

**Fix:** in viewer.js, after `applyBake`, replace `gtao.blendIntensity = 0.7` with `gtao.enabled = false`. The bake already holds AO. If contact AO is wanted later, use N8AO with transparent meshes hidden during its depth pass.

## 3. Prioritised fixes
1. GTAO off. Sun/shade goes 132/145 → 178/146 immediately.
2. **Freeze layout, then rebake. The final bake must wait for the model swaps.** The shell lightmap still contains the old bed footprint (noise strip) and a rug hole (grey pad rectangle). Iterate the rig at 64 spp until then.
3. **Rebake setup:**
   - Nishita/HDRI sky (about 9000K) + sun at 5600K, angle 0.5°, about 40° elevation, so the patch lands mid-floor at render3 size.
   - Diffuse bounces 6, total 8. 1024 spp + OIDN.
   - **HDR storage** (RGBE PNG or KTX2 half) instead of 8-bit webp scaled to p99.7. The 8-bit encoding is what flattens the sun patch and forced the sunGain hack.
   - Floor gets its own 2048 atlas.
4. **Bike, telescope, laptop, bag:** don't lightmap them. Make them shadow-casting occluders in the floor/wall bake, so their contact shadows are baked. Give each a baked AO texture, and light them with realtime sun plus an env probe. Then delete contactBlobs.
5. Oak roughness about 0.35 + one static cube-camera probe, for a soft window reflection.
6. Emissive sky card at 3-4x, so bloom catches it. Haze about 0.08, excluded from AO.
7. Animated avatar only: realtime shadow via a `ShadowMaterial` patch around the desk.

## 4. Acceptance criteria
First, re-render render3 from the **new hero camera**. The cameras differ now, so pixel boxes are invalid. Then require:
- Mean abs RGB delta ≤ 8/255 per region (back wall, left wall, floor shade, floor back, rug, bed, wardrobe). Global ≤ 6.
- Sun patch luma ≥ 1.55x adjacent shade (render3 1.60, now 0.91). Patch R/B ≤ 1.30.
- Sun patch area (pixels with luma > 200) within ±15% of render3. Mullion edge 10-90% width ≤ 6 px at 1440x900.
- No region over 40x40 px that is >15 levels darker than its surroundings without a geometric occluder.
- Under the bike wheels and telescope feet: 25-40% darker than the floor 5 cm away.
- Lum std 40-44. No wall pixels > 250 outside the window.
