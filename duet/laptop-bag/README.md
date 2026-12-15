# Modern laptop backpack (duet/laptop-bag)

Replaces the school-style bag (`objects/school_bag`). An unbranded navy flap-top backpack of the
Herschel kind: nylon canvas body with fabric grain and soft sheen, charcoal webbing straps with
buckles, two zipped front pockets with gunmetal pulls, a padded back panel and a grab handle.
It stands on the floor with its back resting against a desk side, the empty top slumped a little.

![preview](preview.png)

![close-up](preview_closeup.png)

## Files

| File | What it is |
|---|---|
| `laptop_bag.glb` | The model, 2.7 MB, textures packed in |
| `preview.png` | 3/4 view, warm lamp key and cool window light |
| `preview_closeup.png` | Close-up of the fabric, buckles and zips |
| `build.py` | Rebuilds the GLB from the source model (Blender 5.x as a Python module) |
| `preview.py` | Renders the previews |
| `LICENSE.txt` | Author, source and licence |

## Numbers

- Triangles: **17,996** (source had 81,679). One mesh, one material `M_laptop_bag_fabric`.
- Size: 0.35 m wide x 0.45 m tall, 0.40 m front to back including the lean and the shoulder straps.
- Textures, 1024 x 1024 each: base colour (JPEG), metal/roughness (JPEG, G = roughness, B = metal),
  tangent normal (PNG). Uses `KHR_materials_sheen` for the fabric sheen (three.js supports it).
- glTF axes: Y up, metres, front of the bag faces +Z, origin at bottom centre.
- The lean is baked into the mesh: the back of the bag reaches z = -0.20 m (glTF), so place the
  bag with the desk side panel at about 0.20 m behind the bag's origin and it will rest against it.
  Two shoulder-strap ends lie flat on the floor behind the bag.

## Rebuild

```
pip install bpy==5.0.1 numpy   # Python 3.11
python build.py /path/to/scene.gltf ./out
python preview.py ./out/laptop_bag.glb ./out/preview.png 34
```

The source `scene.gltf` is the Sketchfab glTF download of the model named in `LICENSE.txt`.

## How it was chosen

Five free CC BY backpacks were compared: this mockup; "Professional Photo Backpack" (a real scan,
but it carries a camera-brand logo and is 398k triangles); a monogram leather backpack (designer
branding); "Red Backpack" (stylised, toy-like); and the Survival Guitar Backpack (old military look).
The mockup was the only one with modern clean lines, no branding and a plain texture made for
recolouring.

## Weak points (honest)

- The webbing straps and zip tapes look a little lumpy up close after the triangle cut.
- The fabric weave is too fine to show at 1024 px, so the grain reads as a soft canvas texture rather
  than individual threads. At room distance this is fine; for a close camera shot a 2048 normal map
  would help.
- It is a flap-top rucksack style. If you want the sleeker zip-around look (Bellroy or Peak Design),
  that needs a different source model.
- To merge, add the credit line from `LICENSE.txt` to the root `CREDITS.md`.
