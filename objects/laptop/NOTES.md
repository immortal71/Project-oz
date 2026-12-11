# Laptop notes

- Triangles: 12,456 total (keyboard 8.3k, lid 572, base 572, stickers ~2.2k). Budget 40k.
- Textures: screen.png 1920x1200 (emissive), stickers.png 2048 atlas, keys.png 2048x1024 (keycap legends), 1K ORM maps (alu_base, alu_lid, screen/bezel smudges, sticker gloss noise), grille.png 512 tile.
- Hierarchy: obj_laptop_base (children: keyboard, keyboard_well, trackpad, speaker_L/R, feet, hinge). obj_laptop_lid has its origin on the hinge axis (0, 0.1075, 0.0106); rotation_euler.x = -110 deg is open, 0 is closed. Children of the lid: bezel, screen, webcam, and 8 stickers obj_laptop_sticker_{openoncology,cornucopia,pymc,multiqc,cbioportal,python,himalaya,gitforce}.
- The lid rotation is deliberately left unapplied (it is the animation pivot); everything else has identity transforms.
- Rebuild: `python build.py` (calls gen_textures.py with system python3). `--norender` skips renders.

## Self-critique pass 1 (pass0_lid_back.png -> pass1/)
1. Stickers sat in isolated spots, nothing overlapped, looked placed by a program. Moved Python over the Cornucopia sticker and the Kathmandu sticker over cBioPortal (stacked 0.22 mm).
2. Peeling corner on git push --force was invisible. Doubled the lift curve (about 5 mm at the corner).
3. Lid-back camera too far; moved closer so the stickers read.

## Self-critique pass 2 (pass1/ -> final previews)
1. Screen washed out and low contrast under AgX: emission 2.2 -> 1.3.
2. (not fixed, time) OpenOncology DNA mark was redrawn before pass 1 (helix frequency was too high and wordmark clipped).

## Still weak (honest)
- Peeling corner is still barely readable at preview distance; needs a close-up camera check.
- Keyboard has no real cut-outs in the deck: keys sit on a dark plate, so up close the deck/key relationship reads flat.
- Bead-blast is roughness noise only (no normal map); aluminium looks a bit plasticky-smooth in the 3/4 shot.
- Hinge is a plain barrel; real hinge cover detail and lid/base gap shadow are simplified.
- Smudges are subtle blobs, not fingerprint ridges.
- Two critique passes only (hard deadline).

## Logo fix (2026-12-11)
- OpenOncology sticker now uses the real logo from immortal71/OpenOncology (TrackMark bold + Wordmark where the l is the violet bar), dark tone as shipped in the site nav and app icon, on an 80x22 mm die-cut sticker with white border. The old DNA-helix mark was invented. The repo's shipped accent is violet #3D2C8D / #A99CF0; teal #0F6E56 exists only as an option in /lab/brand. To switch, change TONES in make_oo_logo.py.
- cBioPortal now from the official 2024 SVG (brand_assets/cBioPortalLogo2024.zip), no longer soft.
- GLB exported with WebP textures (q90): 3.78 MB -> 1.02 MB. Needs EXT_texture_webp (three.js GLTFLoader supports it).
- Rebuild only textures + GLB + lid shot: `build.py --lidonly` (lid shot now 640x360, 32 samples).
