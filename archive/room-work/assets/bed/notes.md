# bed2 notes (sourced bed)

What I did
- Searched Sketchfab (API), BlenderKit (public search API) and Poly Haven (API); see candidates.md. Downloaded the top 2 from Sketchfab via the owner's Chrome, staged them, imported both into bedroom.blend at P_bed (old bed hidden), rendered hero + close-up, picked "Messy bed 2.0" (thethieme, CC BY).
- Adaptation (scripts/adapt.py, reproducible): rotate so the backboard is at -X; scale mattress to 1.95 x 1.00 m (x0.98 length, x0.54 width, x0.92 height); origin bottom-centre of the mattress; Y up, front +Z.
- Fabrics: one shared 2048 neutral albedo (luminance of the original, hue removed), the original 2048 normal + ORM kept; 4 materials tinted via baseColorFactor: cover = sage #9DAA8B, throw/comforter = oat #D4C9B4, sheet #E6E1D6 and pillows #E9E4DA (warm white). Navy accent not used; for a navy throw set bed_comforter baseColorFactor to about [0.035,0.053,0.107,1].
- Frame + backboard shelves: original texture was flat anthracite with a flat normal, so replaced by a procedural light-oak grain (1024, generated here, no third-party texture) on world-scale box UVs (1 UV = 1 m, repeat), roughness 0.62.
- bed.glb 2.54 MB, 25,773 tris, 5 materials, 4 WebP textures (fabric albedo, normal and ORM at 2048; oak albedo at 1024). Not meshopt-compressed (left for the gltf-transform step; weld/simplify must not be run after a lightmap bake).
- Renders: r1_close.png, r1_hero.png (Cycles 24 spp + denoise, 1440x900, in bedroom.blend at the proposed placement).

Weak / unverified
- Width squeeze to 0.54: folds are narrower than real cloth; pillows are slim (~0.35 m). Not obvious from the hero cam, visible close up. A 1.2 m small double (x0.65) would look more natural if the layout allows.
- The duvet drapes 0.36 m past the foot onto the floor and collides with the school bag at (0.30,-1.02): move the bag (placement.json).
- The backboard has two small box shelves and two side "nightstand" trays from the Nordli design; the front tray sticks out ~0.15 m beyond the bed side.
- The pillow/sheet albedo carries the original woven checker pattern (looks like waffle cotton); acceptable but not plain percale.
- Oak grain is procedural and box-projected: reads as oak veneer at hero distance, a bit uniform at close range. No lightmap UV1 yet (technical_artist plan).
- Not checked in the web viewer (three.js); baseColorFactor tints rely on standard glTF behaviour.
