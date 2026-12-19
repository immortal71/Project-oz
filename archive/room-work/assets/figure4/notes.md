# figure4 (figure upgrade of figure3): notes

## Delivered
- figure4.glb: 3.36 MiB (3,519,108 bytes), about 41k tris. Same source as figure3 (sthaarpit "Casual Male", CC BY, RPM format).
  - Bones `head` and `neck_01` are kept. The single clip is now really named `typing`: figure3's export had silently called it "Animation".
  - Same seat point and rotation as figure3: placement.json is copied unchanged.
- Build scripts: pose4.py (pose, materials, export), tex4.py (texture edits from the source maps) and render4.py (Cycles close-ups in bedroom.blend).
  - Rebuild: `bvenv/bin/python -I tex4.py`, then `python -I pose4.py casual_male.glb OUT.glb b`.
- Renders:
  - Cycles 1440x900, 32 spl + denoise: after_face, after_hands, after_close, after_hero. before_face and before_hands use the same cameras with figure3.
  - Web viewer (SwiftShader, 1440x900): web_desk_side (integrate2 camera `?cam=0.6,0.75,1.1,-0.85,0.95,0.7,45`), web_face, web_hands, web_hero. before_web_desk_side.png is integrate2/final_desk_side.png.
- Working copy: /home/agent/work/w_fig4, a copy of w_pub2.
  - person.glb.txt and figure3.glb.txt are replaced with base64 of figure4.glb, in both web/public/models and web/dist-viewer/models.
  - No code changes: the viewer still loads figure3.glb.txt as the avatar.

## Changes vs figure3
- **Hair:** the decimated hair-card "helmet" was the single worst element, so I removed it. He now has a short buzz cut, which is already painted on the scalp of the head texture (scalp lightly darkened). With the helmet gone the head reads as a real young man and not an avatar. It also saved about 1 MB.
- **Face:**
  - Albedo: the chin and upper-lip stubble is lifted 75% toward skin tone, so he reads younger. Added warmth on the cheeks, nose and ears, low-frequency skin blotching and an unsharp-mask pass.
  - Normal map: 1024, with fine pore noise added (only where there is no hair).
  - SSS weight 0.12 -> 0.2. glTF drops SSS, so this only affects Cycles.
- **Hands:**
  - Fingers are re-curled per finger: the ring and pinky curl more, with a slight splay and a relaxed thumb. The fingertips are solved onto the key tops (z 0.772 vs keyboard 0.768).
  - The wrists hover 5 cm above the palm rest, not on it.
  - Hands moved inward to the home row, and the arms no longer reach straight out.
- **Arms/posture:** hips moved 5 cm forward on the seat and the spine leans a little more. The elbows now bend about 85 deg (they were close to straight).
- **Sweater:**
  - New navy heathered albedo.
  - Procedural stockinette knit (V-column) normal at 1536, merged with the source fold normals at 1.4x. The knit reads at close range in both Cycles and the web.
- **Trousers/shoes:** unchanged (stone tint, source creases).

## Honest limits
- **Still not photoscan quality.** The source face texture is 1024 for the whole head, so the face itself gets only about 450 px. Detail cannot be invented beyond that: the pores are procedural noise, not real skin.
- **Age:** he reads early-to-mid 20s, not clearly 20, because the source face has an adult jaw and stubble on the jaw sides is still visible. The neck is long, which is the source anatomy.
- **Hair:** the buzz cut fixes the helmet, but the hair is only paint. The scalp reads slightly grey under the cool window light in Cycles (after_close). A volumetric short-hair shell was not attempted.
- **Clothing:**
  - There is no new geometry for folds. The folds at the elbows and torso come only from the source normal map, and the silhouette is still the avatar's smooth body-hugging shell.
  - The trouser creases were not improved.
- **Face up close:** the viewer's avatar camera comment says "always look from behind: the face is not ready". The face is now presentable in close-ups (web_face), but I left that code alone.
- **Licence:** the Ready Player Me-format flag from figure3 still applies (see LICENSE.txt).
- **Not checked:** the night view, a real GPU, the scroll site (main.js).
