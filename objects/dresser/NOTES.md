# Dresser notes
- Triangles: 14,700 total (budget 30k). Textures: wood_dark/wood_light 1024^2, bib 800x600, packed in GLB.
- Front faces +Y; drawers obj_dresser_drawer_1..3 (1 = top) have pivot at front-bottom-center and slide along +Y; GLB has them CLOSED.
  All contents are parented to their drawer. Previews are rendered with the dresser turned 180 deg (shared camera looks from -Y) and drawers open.
- Extra checks: preview_contents.png (top-down, all open), preview_drawer2.png (shoes/bib/medal).
## Self-critique pass 1
1. Wood far too pale/washed (looked like birch veneer) -> darker texture, less coat.
2. Shared camera saw the back of the dresser -> rotate for preview only.
3. Contents invisible -> added top-down contents render; gloves read as pawns (metaball threshold too high, shapes shrank).
## Pass 2
1. Gloves: lowered metaball threshold, fattened fist and cuff, removed neck, thumb bigger -> now reads as a red boxing mitt with white cuff strap.
2. Bib was upside-down and covered the shoes -> rotated 180, moved to heel area.
3. Hand wraps enlarged.
## Still weak (honest)
- Running shoes read only as blue slabs on white soles from above; laces barely visible, no clear collar opening. Bib slightly intersects shoe uppers.
- Wood grain runs vertically on drawer fronts (cube UVs), no edge wear, no roughness map; leather has no crease normal map.
- Goggles/cap/towel are basic primitives; medal ribbon flat strips.
