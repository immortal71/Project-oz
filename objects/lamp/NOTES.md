# Desk lamp notes
- Triangles: 8,708 (budget 10k). Textures: 2 x 1024px PNG (brass basecolor with patina blotches + glTF ORM: G=roughness 0.25-0.45, B=metallic 1), packed in GLB.
- Hierarchy for web animation: obj_lamp_base -> obj_lamp_arm_lower (origin = base pivot) -> obj_lamp_arm_upper (origin = elbow) -> obj_lamp_shade (origin = head pivot) -> obj_lamp_bulb, obj_lamp_spotlight. Spring, felt pad and cable are children of the base. Rotate arm objects about local Y to articulate. The cable is static, so it will not follow the arms if animated.
- Size: base 16 cm diameter, shade 15.5 cm with rolled lip, head about 0.41 m up, reach about 0.3 m. Lamp reaches toward +X; the base is turned 4 degrees off-axis.
- Light: obj_lamp_spotlight (SPOT, 12 W, color about 2800K, 110 deg) exists in lamp.blend only. export_glb does not export lights, so the web build must add a three.js SpotLight at the shade. Bulb is emissive (strength 25) and does export.
- Crevice darkening uses an AO node (Blender only, not exported). Anisotropy 0.4 is Blender only.
## Self-critique
Pass 1: (a) shade pointed up and backwards (wrong rotation sign), (b) brass too saturated yellow-orange and too clean, (c) fabric cable rendered pale grey (curve had no UVs, sheen too high), spring nearly invisible; also 10.9k tris.
Pass 2: fixed shade to point down-forward, desaturated and aged the brass, made the patina broader, set the cable to a flat dark brown fabric, made the spring wire thicker, cut segments to 8.7k tris.
Pass 3: shade tilted further forward (-52 deg) to match the concept; cable darker and rougher.
## Still weak
- The cable has no woven texture (flat color plus sheen), and its path near the base looks a little arbitrary.
- The spring has no end hooks, so it floats beside the arm rods.
- Inside of the shade is plain off-white enamel with no bulb-heat discoloration. Patina reads as soft blotches, not real tarnish in crevices (the AO darkening is lost in GLB).
