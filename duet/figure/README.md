# figure.glb: young man seated at the desk, typing

A rigged, photo-textured young man in a navy and oat zip hoodie, cap, jeans and white sneakers, posed sitting at a desk with his fingers on a laptop keyboard. Source: Microsoft Rocketbox avatar library, `Male_Adult_17` (MIT licence), re-coloured to the room palette, smoothed once and re-posed. The other options I compared are in `candidates.md`.

![close-up](preview_closeup.png)
![seated](preview_seated.png)
![hands](preview_hands.png)

The previews use stand-in boxes for the desk (top 0.75 m), chair (seat 0.45 m) and laptop; they are not in the GLB.

## Numbers

| | |
|---|---|
| File | `figure.glb`, 3.7 MB |
| Triangles | 31,116 (one mesh, 2 materials) |
| Skeleton | 80 bones (3ds Max Biped names, `Bip01 ...`), incl. 28 face bones (jaw, lips, eyelids, brows, eyes) |
| Textures | WEBP inside the GLB: head colour + normal 2048, body colour + normal 2048, head and body roughness 1024 |
| Animation | `Typing`, 2 s loop at 24 fps: finger taps on both hands and slow breathing. Optional; the rest pose already is the seated pose |

## Placement

- glTF: metres, Y up, the figure faces +Z.
- Origin: floor point under the hip joints (the centre of the chair seat).
- Hip joints at 0.55 m. Seat top expected at about 0.45 m.
- Middle fingertips on the key row at 0.785 m high, 0.555 m in front of the origin. Wrists at about 0.84 m, 0.40 m in front. Hands are 0.25 m apart (home row).
- Feet flat on the floor 0.47 m in front of the origin.
- In this repo's layout (`objects/room/layout.json`) that matches `avatar_seat`: put the origin at the seat point's x, y on the floor (z 0) and turn it 180 degrees so it faces the desk.

## three.js notes

- The GLB requires `EXT_texture_webp` (three.js r170 handles it).
- It is a `SkinnedMesh`. To play the loop: `mixer.clipAction(gltf.animations[0]).play()`.
- Materials are standard PBR (no sheen). Skin has no subsurface scattering; a small `envMapIntensity` (about 0.6 to 0.8) keeps it from looking plastic under the warm lamp.

## Honest weak points

1. He looks about 25 to 28, not 20 (the goatee does most of that).
2. His mouth rests slightly open, the library's neutral face. The jaw bone (`Bip01 MJaw`) is there if you want to close it.
3. Source mesh is low poly (7k triangles). One smoothing pass brings it to 31k, enough for the desk camera; fingers stay a little thick and ears simple.
4. Hands and clothes share one 2K atlas, so they are softer than the face in a very tight close-up.
5. Hair: almost all of it is under the cap; the sides and back are painted on the scalp. That avoids the helmet look of hair cards, but it means a version without the cap would need new hair.

## Rebuild

Needs Blender 5.x as a Python module (`pip install bpy`) and numpy (bundled with it).

```
git clone --depth 1 --filter=blob:none --no-checkout https://github.com/microsoft/Microsoft-Rocketbox rocketbox
cd rocketbox && git sparse-checkout set --no-cone '/Assets/Avatars/Adults/Male_Adult_17/' && git checkout && cd ..
python duet/figure/build/build.py -- --src rocketbox/Assets/Avatars/Adults/Male_Adult_17 --out <output folder>
python duet/figure/build/preview.py -- <output folder>/figure.glb <output folder> closeup,seated,hands
```

`build.py` writes the recoloured textures, `figure.glb`, a working `.blend` and `stats.txt`. Pose targets (hip height, wrist and fingertip targets) are constants at the top of the file.

Credits and licence: see `LICENSE.txt`.
