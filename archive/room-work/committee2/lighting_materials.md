# Lighting & Materials (committee 2, v27): 7/10
Rig untouched (AgX, exposure 0.9, baked walls + realtime props). Sampled sRGB in room_story_v22: desk paper 174 (brightest white), sage wall 140-150, whiteboard 144 (still grey), coffee 83 (grey).

**1. Posters must sit in the baked wall. BLOCKER yes**
- Unlit realtime planes on a lightmapped wall will glow and look flat.
- Texture: real JPG, 2048 px long edge, `SRGBColorSpace`, anisotropy 16, mipmaps.
- Material: `MeshStandardMaterial`, roughness 0.85, metalness 0, envMapIntensity 0.25.
- No glass: the story camera views the left wall at a grazing angle and would catch window glare.
- Grade: `color = #e6e3dc`. Poster white must read 165-180 in the story shot, never above 185.
- Frame: matte black aluminium #1c1c1e, 12 mm face, 20 mm deep, roughness 0.5, metalness 0.3.
- Shadow: multiply decal, frame +4 cm per side, offset 8 mm down and 5 mm away from the window, ~20 mm blur, opacity 0.35, polygonOffset -1.
- Placement:
  - Quote poster: left wall above the headboard, centre 1.55 m, 50x70 cm. Source: unsplash.com, search "quote typography poster" (Unsplash licence).
  - Prints: back wall left of the shelf, centre 1.50 m, 30x40 cm.

**2. Coffee is a grey disc (x 1000, y 640). BLOCKER yes**
- `MeshPhysicalMaterial` #2a160c, roughness 0.04, ior 1.33, envMapIntensity 1.0.
- 2 mm crema ring #6b4528. Surface 1.2 cm below the rim.

**3. No contact shadows under desk props. BLOCKER yes**
- 256 px radial-gradient decals, 0.5 mm above the desk, depthWrite false, shifted 1 cm away from the window:
  - mug: 11 cm at 0.45, plus a 9 cm core at 0.6
  - phone: 9x17.5 cm at 0.4
  - chess board: +3 cm per side at 0.35
  - laptop: 34x25 cm at 0.3

**4. Prop materials. BLOCKER no**
- Mug glaze: roughness 0.25, clearcoat 1, clearcoatRoughness 0.1, envMapIntensity 0.8. Unglazed 4 mm foot at roughness 0.8.
- Phone: back roughness 0.35, rim metalness 1 / roughness 0.3, screen roughness 0.05.
- Laptop: #c8c9cc, metalness 1, roughness 0.35. Keys roughness 0.6.
- Chess pieces: clearcoat 0.5, roughness 0.3.
- Pen: roughness 0.4. Move it 6 cm left.

**5. USB-C cable laptop to monitor. BLOCKER no**
- TubeGeometry, radius 2 mm, CatmullRom curve with 3-4 cm sag and 10 cm lying flat on the desk.
- #1a1a1a, roughness 0.6. Connectors metalness 1, roughness 0.3.
- 6 mm shadow strip under it at 0.3.

**6. Wall artifacts (room_shelf_clock_v22). BLOCKER no**
- Clock: no wall shadow. Add a 1.5 cm decal down-left at 0.35.
- Hook: dark smudge at x 380-430, y 500-560. Replace with a 2 cm decal at 0.3.
- Dark crack line from x 500, y 640 to x 580, y 770: find the stray shadow-caster or lightmap seam and remove it.
- Whiteboard: raise to 175-185 in the story shot, roughness 0.15.
