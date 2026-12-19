# lighting2 notes (renders: r0 base, r1, r2, r3 = final)
Port 5191 viewer (vite.viewer.config.js). Patch: lighting2.patch (diff vs wBase; src/bake.js, src/daylight.js, viewer/viewer.js).

## Changed
- bake.js: `sunGain` shader patch on the lightmap: texels with luma 0.36-0.72 get up to +100% gain and a slight warm shift (sun patch brighter, whiter-warm). Query `?sg=`.
- bake.js: `insetFor` - UVs of wall triangles pulled in 1.2 texels (incircle offset) to avoid sampling island borders. Query `?inset=`.
- viewer.js: floor lightmap x1.18 (`?fl=`), GTAO blend 0.5 -> 0.7 (`?ao=`).
- viewer.js: `contactBlobs()` soft dark radial decals under every unbaked mesh vertex cluster near the floor (telescope feet, bike wheels). The baked floor ignores realtime shadows, so these props floated.
- daylight.js: window haze opacity 0.16 -> 0.035 (milky vertical band across the telescope legs in base; target has none).
- viewer.js: back wall: dropped 8 stray one-sided faces at x=-0.2/0.8 (above lintel / below sill) and widened the lintel quad 2 cm each side with the same lightmap UVs to cover the T-junction.

## Still wrong
- Thin vertical light lines above the window are NOT fully fixed. r3: left line fainter, right line still dashed. Diagnosis: not GTAO, not bloom, not scene.background (magenta test), not a thin proxy triangle, not the lightmap seam (inset made no change). It is geometry at the quad seams x=-0.2 / 0.8, y 2.1-2.7 (lintel quad vs full-height quads); something cream shows through, probably the outer wall face or thickness layer. Next try: rebake not needed; instead merge/reweld the w_back quads in the glb, or cover with a sage strip in front of the wall, or find what lies behind with a depth-peeling debug.
- Sun patch is still more orange and less crisp than render3 (target: whiter, hard mullion shadows). Floor texture/colour is orange vs target's pale oak: that is a palette/material issue, left alone. A real fix for crispness is a rebake with a larger atlas region for the floor patch or a smaller sun angle; not done.
- Contact blobs are subtle; bike still reads lighter at the wheel contact than render3. Sun shadow softness: PCFSoftShadowMap ignores `shadow.radius` in three r170, so `radius` edits do nothing; not changed.
- Prop fill (telescope, bike, laptop, whiteboard) not retuned; they looked acceptable.

## Unverified
- Only rendered in SwiftShader at 1440x900; real GPU timing/look not checked. Blob decals not checked from other camera angles (the fixed ground y=0.006 and bounds are for the hero view). The sunGain thresholds were chosen by eye, not from measured lightmap histograms.
