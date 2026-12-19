# figure5: replacement character (notes)
- figure5.glb: 3.41 MiB, 44.6k tris, rigged, clip `typing` = animations[0]; bones `head`, `neck_01` (page drives them). Same seat/pose convention as figure4 (pose5.py is pose4.py with new textures). Placement unchanged.
- Source: "Indian Teenager" by Pixel_Monster, CC BY 4.0 (LICENSE.txt). Avaturn/RPM-style skeleton, so the figure4 posing code worked unchanged.
- Rebuild: `python3 -I tex5.py` (reads dumped textures in /home/agent/work/f5/tex), then `bvenv/bin/python -I pose5.py indian_teenager.glb OUT.glb b`.
- Candidates checked: denim-studio-portrait and casual-focus-on-the-phone are unrigged 270k-tri scans of people (crossed legs, no licence metadata, likely real-person likeness): rejected (rejected_*.png).
- Integrated in /home/agent/work/w_fig5 (person.glb.txt + figure3.glb.txt replaced in public and dist-viewer). Renders: face_closeup.png, blender_close.png (Cycles), web_story.png, web_desk_side.png.
## Limits
- Hair is a sculpted volume in the head mesh with a painted texture (no hair cards). Recoloured from grey to near-black; it reads as hair with volume, but is smooth/slightly shiny up close.
- Clothes: navy short-sleeve polo (tinted), not a knit sweater/hoodie; jeans; shoes are derby-shaped, tinted charcoal with white sole (not true sneakers).
- Face texture 1024 for the head; photo-derived, so likeness flag in LICENSE.txt.
- In the web default staging the right hand sits near the mug (desk re-staging differs from bedroom.blend), same as figure4.
