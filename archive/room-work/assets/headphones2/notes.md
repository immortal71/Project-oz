# Headphones 2 (replaces the "cloth-looking" w2_headphones)

## What I did
- Searched Sketchfab (owner's Chrome, API search, downloadable, CC BY/CC0, <400k faces). Shortlist (all CC BY 4.0):
  1. **Sony WH1000** by NGEXO, 34,052 tris, untextured, XM4-style closed-back ANC over-ear. https://sketchfab.com/3d-models/sony-wh1000-56c14e85298c431580176f5e66786442  <- CHOSEN
  2. Over-ear wireless headphones by jahan.s, 34,136 tris, white/silver. https://sketchfab.com/3d-models/over-ear-wireless-headphones-65042d4bb87a438887d8e455ddb061e5
  3. Sony WH-1000XM4 Black (uid 18e9aa47...), 365,320 tris, glb 30 MB (too heavy; needs 12x decimation).
  4. Sony WH-CH700N (uid 2fa68107...), 13,434 tris, navy.
  5. Wireless Headphones (uid c5271140...), 9,120 tris, black.
- Downloaded #1 only. #2 failed: after the first download Chrome blocked further automatic downloads from sketchfab.com
  (multiple-downloads permission). I did not change that browser setting. So only one candidate was rendered in Cycles, not two.
- Adapted (hp_adapt.py): joined to one mesh, scaled x1.20 to 0.185 m outer width (0.201 m tall), cups along the web Z axis
  (one cup in front of the monitor, one behind), origin at the inner top of the headband, decimated to 29,284 tris,
  re-authored materials: matte soft-touch black shell (rough 0.72), black protein-leather cushions (0.55), dark gunmetal hinges,
  copper slider rings (XM4 look). No textures (none in the source), GLB 0.84 MB.
- Rendered in Cycles in bedroom.blend with the dressing desk set (hp_scene.py): closeup_cycles.png.
- Integrated in /home/agent/work/w_hp (copy of w_pub2): replaced web/public/models/w2_headphones.glb.txt, moved x in
  web/src/wave2.js from -0.625 to -0.64. Viewer renders: web_closeup.png (?cam=-0.36,1.08,1.36,-0.62,1.455,1.20,30)
  and web_desk.png (?cam=-0.2,-0.6,1.55,-0.85,1.1,0.85,45). Note: the viewer ?cam takes Blender-style coords (x, y, z with Z up).

## Weak / not verified
- Embossed SONY wordmark on the cups (trademark; see LICENSE.txt). Readable in the close-up only.
- No normal/roughness texture detail (leather grain, soft-touch micro texture): it reads clean and product-like, slightly CG at macro distance.
- Cups hang rigidly in the "worn" pose (cushion gap 4.2 cm) with ~1.5 cm air to the 1.1 cm panel; real ones would swivel flat/tilt slightly. Not visible at desk distance.
- No cable. Second candidate not compared (download blocked).
