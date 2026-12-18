# Laptop backpack, web version (duet/laptop-bag-2)

Replaces the bag the room shows today (`school_bag.glb`, placed by the foot of the bed) with the navy
laptop backpack from `duet/laptop-bag`, compressed for the web and placed leaning against the desk's
front right leg.

![preview](preview.jpg)

## Why the same backpack

The brief asked for a roll-top or zip-top modern backpack, free to download, CC0 / CC BY / public domain.
The free CC BY models on Sketchfab need an account to download, the free ones on CGTrader need an
account and use a royalty-free licence (not CC), and the other hits were paid or AI-generated. Nothing
better could be downloaded without signing up, so this reuses the backpack from the earlier pass (an
unbranded navy flap-top with padded straps, CC BY) and makes it fit the web budget.

## Files

| File | What it is |
|---|---|
| `laptop_bag.glb` | The model for the site, 549 KB |
| `preview.jpg` | Render leaning on a desk leg built to the room desk's real sizes |
| `placement.json` | Where it goes: room layout coords and three.js coords, plus the two-line `room.js` change |
| `preview.py` | Renders the preview (Blender 5.x as a Python module) |
| `LICENSE.txt` | Author, source and licence |

## Numbers

| | duet/laptop-bag | this branch |
|---|---|---|
| Size | 2.7 MB | **549 KB** |
| Triangles | 17,996 | 17,996 (no further cut) |
| Textures | 1024 JPEG, JPEG, PNG | 1024 WebP x 3 (base colour, metal/roughness, normal) |
| Geometry | plain | meshopt + quantized |
| Size in metres | 0.35 W x 0.45 H x 0.40 D | same |

- glTF: Y up, metres, front +Z, origin bottom centre. The lean is baked in: the top of the back reaches
  0.20 m behind the origin, so the origin sits 0.20 m in front of whatever it leans on.
- Keeps `KHR_materials_sheen` for the fabric. Needs `EXT_meshopt_compression` (the viewer already calls
  `loader.setMeshoptDecoder`) and `EXT_texture_webp` (three.js r170 reads it in all current browsers).

## Placement

Desk is at layout `[-0.95, 1.29, 0]`, 1.2 x 0.6 m, legs 50 mm square inset 35 mm, so the front right
leg's outer face is at x = -0.385. The bag stands just right of the desk, facing +X (into the room), its
back resting on that leg, under the 35 mm overhang of the top. In `web/src/room.js`:

```js
bag: 'laptop_bag.glb',                                   // in NEW_FILES
place('bag', gltfs.bag, [-0.183, 1.05, 0], 90);          // in placeNewModels, against the desk's front right leg
```

Then `npm run assets` so the GLB lands in `web/public/models`. The chair at `[-0.86, 0.66]` stays clear.

## Rebuild

```
npx @gltf-transform/cli optimize ../laptop-bag/laptop_bag.glb laptop_bag.glb \
  --compress meshopt --texture-compress webp --texture-size 1024 --simplify false --join false
```

## Weak points (honest)

- It is a flap-top with buckles, not the roll-top or zip-top the brief wanted.
- Under the preview's lights the navy reads a little light, closer to slate blue. If it looks the same in
  the room, darken the base colour about 20% in `room.js` (`material.color.multiplyScalar(0.8)`).
- The preview's desk is a stand-in box model at the real sizes, not the textured desk.
- Webbing and zip tapes are a little lumpy up close (from the earlier triangle cut).
- To merge, add the credit line from `LICENSE.txt` to the root `CREDITS.md`.
