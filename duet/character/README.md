# Seated character (v23 candidate)

Waiting on the owner's pick. Not merged into portfolio-3d and not on the live viewer.

## What it is

- **Source:** Microsoft Rocketbox avatar library, `Male_Adult_17` ([MIT licence](LICENSE-Rocketbox.md)), from <https://github.com/microsoft/Microsoft-Rocketbox>.
- **Look:** photo-scanned face, hands and clothes: cap, blue and grey zip hoodie, jeans, white sneakers. A brand logo on the hoodie's chest stripe is painted out (`textures/tx_body_c.jpg`).
- **Pose:** seated square to the desk on the task chair, leaning in slightly, both hands on the laptop keyboard with fingers resting on the keys.
- **File:** `avatar_v23.glb`, a static mesh (no rig, no animation), about 21,000 vertices after one level of smoothing, 2.9 MB. Metres, Y up.

## How it was made

- `build/rb_pose.py` imports the Rocketbox FBX and poses its skeleton to match the old seated figure's joints, turned 32° so he faces the desk squarely. Arms use a two-bone solve to place the wrists on the laptop palm rest. Fingers are curled onto the keys. The pelvis is set so the thighs rest on the seat (seat top 0.465 m).
- `build/rb_export.py` applies the pose, smooths the mesh, sets the head and body materials and writes the GLB.
- Paths in both scripts point to the working folder they were run in. Change them before running again.

## Putting it live

The live viewer loads `models/figure3.glb.txt` (base64 of a GLB). After the owner approves:

```
base64 -w0 avatar_v23.glb > ../room-details/viewer/models/figure3.glb.txt
```

The viewer's own placement (seat position and turn) stays as it is. The pose already accounts for it.

## Renders

`renders/`: side, back, front right, front left and hands, all in the room.
